"""Render local documentary cards on procedurally textured paper.

Usage:
    python make_cards.py --plan plan.json [--only N] [--preview]

Card fields (a trailing ? marks an optional field):
    title      {text, sub?}
    chapter    {number?, text}
    date       {text, sub?}
    name       {name, role?, years?}
    quote      {text, who?, year?}
    stat       {value, label, sub?}
    document   {heading, lines[], underline?}  Underline one exact phrase in a line.
    timeline   {points: [{date, text}]}         Include three to six points.
    map-label  {place, coords?, sub?}
    credits    {heading?, lines[]}
"""

from __future__ import annotations

import sys

if sys.version_info < (3, 9):
    sys.exit("This script needs Python 3.9 or newer.")

import argparse
from dataclasses import dataclass
from functools import lru_cache
import json
import math
from pathlib import Path, PureWindowsPath
import random
import re
from tempfile import NamedTemporaryFile
import unicodedata

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps
except ImportError:
    sys.exit("make_cards.py needs Pillow. Install it with: python3 -m pip install \"Pillow>=10.0\" (inside a virtual environment).")


CANVAS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}
INK = "#33251c"
SUBTLE_INK = "#6b5240"
RED = "#d0312d"
MAC_FONTS = Path("/System/Library/Fonts/Supplemental")
WINDOWS_FONTS = Path("C:/Windows/Fonts")
LINUX_FONTS = Path("/usr/share/fonts")
FONT_NAMES = {
    "serif": (
        "Georgia.ttf", "Baskerville.ttc", "Times New Roman.ttf",
        "georgia.ttf", "times.ttf", "DejaVuSerif.ttf", "LiberationSerif-Regular.ttf",
    ),
    "mono": (
        "AmericanTypewriter.ttc", "American Typewriter.ttc", "Courier New.ttf",
        "cour.ttf", "LiberationMono-Regular.ttf", "FreeMono.ttf", "DejaVuSansMono.ttf",
    ),
}
STYLES = {
    "title": ("serif", 0.116, INK),
    "heading": ("serif", 0.081, INK),
    "value": ("serif", 0.166, INK),
    "quote": ("serif", 0.070, INK),
    "body": ("mono", 0.044, INK),
    "label": ("mono", 0.051, INK),
    "detail": ("mono", 0.034, SUBTLE_INK),
    "date": ("mono", 0.040, INK),
}


@dataclass(frozen=True)
class Row:
    text: str
    style: str
    gap: float = 0
    indent: bool = False
    dot: bool = False
    underline: str = ""


@dataclass(frozen=True)
class TextLine:
    text: str
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont
    colour: str
    origin: tuple[int, int]
    bounds: tuple[int, int, int, int]
    dot: bool
    underline: tuple[int, int] | None


@lru_cache(maxsize=None)
def font_paths(family):
    """Every installed candidate font for a family, preferred first; the other family is the last resort."""
    paths = []
    names = FONT_NAMES[family] + tuple(n for f, ns in FONT_NAMES.items() if f != family for n in ns)
    for name in names:
        for folder in (MAC_FONTS, WINDOWS_FONTS, LINUX_FONTS):
            if not folder.is_dir():
                continue
            path = next(folder.rglob(name), None) if folder == LINUX_FONTS else folder / name
            if path is not None and path.is_file() and path not in paths:
                paths.append(path)
    return tuple(paths)


@lru_cache(maxsize=256)
def load_font(path, size):
    if path is not None:
        try:
            return ImageFont.truetype(str(path), size)
        except OSError:
            pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def glyph_bitmap(font, text):
    image = Image.new("L", (160, 160))
    ImageDraw.Draw(image).text((40, 40), text, font=font, fill=255)
    return image.tobytes()


@lru_cache(maxsize=None)
def covers(path, char):
    """True when the font at path has a real glyph for char (not the empty-box .notdef glyph)."""
    if char.isspace() or unicodedata.category(char) in {"Cc", "Cf", "Mn", "Me"}:
        return True
    font = load_font(path, 48)
    if not isinstance(font, ImageFont.FreeTypeFont):
        return True  # bitmap default font: cannot test coverage
    drawn = glyph_bitmap(font, char)
    notdef = glyph_bitmap(font, "\U0010FFFD")
    return any(drawn) and drawn != notdef


@lru_cache(maxsize=None)
def font_for(family, text):
    """First candidate font that draws every character in text; error if none does."""
    paths = font_paths(family)
    if not paths:
        return None
    missing = None
    for path in paths:
        gaps = [char for char in dict.fromkeys(text) if not covers(path, char)]
        if not gaps:
            return path
        if missing is None:
            missing = gaps
    names = ", ".join(f"{char!r} (U+{ord(char):04X})" for char in missing)
    raise ValueError(f"No installed font can draw {names} in {text!r}. Replace the character or install a font that has it")


def font_at(family, size, text=""):
    return load_font(font_for(family, text), size)


def value_text(value, description):
    if isinstance(value, (str, int, float)) and not isinstance(value, bool):
        return str(value)
    raise ValueError(f"{description} must be text or a number")


def field(card, key, required=False, default=""):
    value = card.get(key, default)
    if value is None and not required:
        return ""
    text = value_text(value, key)
    if required and not text.strip():
        raise ValueError(f"Card requires {key}")
    return text


def card_rows(card):
    kind = card.get("type")
    if kind in {"title", "date", "map-label"}:
        key = "place" if kind == "map-label" else "text"
        rows = [Row(field(card, key, required=True), "title")]
        if kind == "map-label":
            # Wikipedia writes coordinates with prime marks, which many typewriter fonts lack.
            coords = field(card, "coords").replace("\u2032", "'").replace("\u2033", '"')
            rows.append(Row(coords, "label", 0.018))
        rows.append(Row(field(card, "sub"), "detail", 0.018))
        return rows
    if kind == "chapter":
        return [
            Row(field(card, "number"), "label"),
            Row(field(card, "text", required=True), "title", 0.022),
        ]
    if kind == "name":
        return [
            Row(field(card, "name", required=True), "title"),
            Row(field(card, "role"), "label", 0.021),
            Row(field(card, "years"), "detail", 0.015),
        ]
    if kind == "quote":
        text = field(card, "text", required=True)
        byline = " · ".join(filter(None, (field(card, "who"), field(card, "year"))))
        return [Row(text, "quote"), Row(byline, "detail", 0.040)]
    if kind == "stat":
        return [
            Row(field(card, "value", required=True), "value"),
            Row(field(card, "label", required=True), "label", 0.020),
            Row(field(card, "sub"), "detail", 0.016),
        ]
    if kind in {"document", "credits"}:
        heading = field(card, "heading", required=kind == "document", default="Credits" if kind == "credits" else "")
        values = card.get("lines")
        if not isinstance(values, list) or not values:
            raise ValueError(f"{kind} requires a non-empty lines list")
        lines = [value_text(value, "Line") for value in values]
        underline = field(card, "underline") if kind == "document" else ""
        index = next((i for i, line in enumerate(lines) if underline and underline in line), None)
        if underline and index is None:
            raise ValueError("Document underline must exactly match a phrase in one line")
        rows = [Row(heading, "heading")]
        for i, line in enumerate(lines):
            if line.strip():
                rows.append(Row(line, "body", 0.034 if i == 0 else 0.014, underline=underline if i == index else ""))
        if len(rows) == 1:
            raise ValueError(f"{kind} requires at least one non-empty line")
        return rows
    if kind == "timeline":
        points = card.get("points")
        if not isinstance(points, list) or not 3 <= len(points) <= 6:
            raise ValueError("Timeline requires three to six points")
        rows = []
        for point in points:
            if not isinstance(point, dict):
                raise ValueError("Each timeline point requires date and text")
            rows.append(Row(field(point, "date", required=True), "date", 0.029, indent=True, dot=True))
            rows.append(Row(field(point, "text", required=True), "body", 0.011, indent=True))
        return rows
    raise ValueError(f"Unknown card type: {kind!r}")


def wrap_text(text, font, max_width):
    spans = []
    offset = 0
    for paragraph in text.split("\n"):
        start = end = None
        for word in re.finditer(r"\S+", paragraph):
            if start is None:
                start = word.start()
            left, _, right, _ = font.getbbox(paragraph[start:word.end()])
            if right - left > max_width and end is not None:
                spans.append((offset + start, offset + end))
                start = word.start()
                left, _, right, _ = font.getbbox(word.group())
            if right - left > max_width:
                return None
            end = word.end()
        spans.append((offset + start, offset + end) if start is not None else (offset, offset))
        offset += len(paragraph) + 1
    return spans


def measure(rows, size, scale):
    width, height = size
    unit = min(size) * scale / 100
    left = math.ceil(width * .08)
    top = math.ceil(height * .08)
    right = width - left
    bottom = height - top
    rule_height = max(2, round(unit * .004))
    y = rule_height + max(5, round(unit * .042))
    lines = []
    for row in rows:
        if not row.text.strip():
            continue
        if lines:
            y += round(unit * row.gap)
        family, proportion, colour = STYLES[row.style]
        font = font_at(family, max(1, round(unit * proportion)), row.text)
        x = left + (max(6, round(unit * .035)) if row.indent else 0)
        spans = wrap_text(row.text, font, right - x)
        if spans is None:
            return None
        phrase_start = row.text.find(row.underline) if row.underline else -1
        phrase_end = phrase_start + len(row.underline)
        for index, (start, end) in enumerate(spans):
            text = row.text[start:end]
            x0, y0, x1, y1 = font.getbbox(text)
            box = (x, y, x + x1 - x0, y + y1 - y0)
            underline = None
            if phrase_start >= 0 and start < phrase_end and end > phrase_start:
                origin_x = x - x0
                underline = (
                    max(x, round(origin_x + font.getlength(text[:max(0, phrase_start - start)]))),
                    min(box[2], round(origin_x + font.getlength(text[:phrase_end - start]))),
                )
            lines.append(TextLine(text, font, colour, (x - x0, y - y0), box, row.dot and index == 0, underline))
            extra = max(3, round(unit * .009)) if underline else 0
            y += max(y1 - y0 + extra + 1, math.ceil(getattr(font, "size", 11) * 1.22))
            if y > bottom - top:
                return None
    return lines, top + (bottom - top - y) // 2, rule_height, unit


def fit_rows(rows, size):
    best = None
    low, high = 1, 100
    while low <= high:
        scale = (low + high) // 2
        layout = measure(rows, size, scale)
        if layout is None:
            high = scale - 1
        else:
            best = layout
            low = scale + 1
    if best is None:
        raise ValueError("Card text cannot fit the safe area. Shorten the content.")
    return best


def paper(size, seed):
    width, height = size
    rng = random.Random(seed)
    pixels = [
        round(197 - 68 * min(1, math.hypot((x - 31.5) / 45, (y - 31.5) / 45) ** 1.7))
        for y in range(64) for x in range(64)
    ]
    gradient = Image.new("L", (64, 64))
    gradient.putdata(pixels)
    gradient = gradient.resize(size, Image.Resampling.BICUBIC)
    noise = Image.frombytes("L", size, rng.randbytes(width * height)).point([i // 5 for i in range(256)])
    grain = ImageChops.add(gradient, noise)
    background = Image.composite(Image.new("RGB", size, "#fbf0dc"), Image.new("RGB", size, "#d9be98"), grain)

    marks = Image.new("L", size)
    draw = ImageDraw.Draw(marks)
    for _ in range(7):
        x, y = rng.randrange(width), rng.randrange(height)
        radius = rng.randint(15, 74)
        draw.ellipse((x - radius, y - radius // 2, x + radius, y + radius // 2), fill=rng.randint(8, 21))
    marks = marks.filter(ImageFilter.GaussianBlur(18))
    draw = ImageDraw.Draw(marks)
    for _ in range(125):
        x, y = rng.randrange(width), rng.randrange(height)
        draw.line((x, y, x + rng.randint(2, 12), y + rng.randint(-2, 3)), fill=rng.randint(8, 25))
    return Image.composite(Image.new("RGB", size, "#aa865e"), background, marks)


def render(card, size, seed):
    lines, top, rule_height, unit = fit_rows(card_rows(card), size)
    image = paper(size, seed)
    draw = ImageDraw.Draw(image)
    left = math.ceil(size[0] * .08)
    draw.rectangle((left, top, left + round(unit * .083), top + rule_height - 1), fill=RED)
    for line in lines:
        x, y = line.origin
        draw.text((x, y + top), line.text, font=line.font, fill=line.colour)
        x0, y0, _, y1 = line.bounds
        if line.dot:
            radius = max(1, min(round(unit * .005), (x0 - left) // 2))
            cy = (y0 + y1) // 2 + top
            draw.ellipse((left, cy - radius, left + 2 * radius, cy + radius), fill=RED)
        if line.underline:
            x0, x1 = line.underline
            y = top + y1 + max(1, round(unit * .003))
            if x1 > x0:
                draw.line((x0, y, x1 - 1, y), fill=RED, width=max(1, round(unit * .003)))
    return image


def output_path(folder, value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Card requires a non-empty file path")
    path = Path(value)
    windows_path = PureWindowsPath(value)
    if path.is_absolute() or windows_path.drive or windows_path.root:
        raise ValueError("Card file must be relative to the plan")
    output = (folder / path).resolve()
    if output == folder or not output.is_relative_to(folder):
        raise ValueError("Card file must stay inside the plan folder")
    return output


def save_image(image, path, format, **options):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
    try:
        image.save(temporary, format=format, **options)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def preview_cards(cards, path, size):
    if not cards:
        raise ValueError("There are no rendered cards to preview")
    portrait = size[1] > size[0]
    columns = min(len(cards), 3 if portrait else 4)
    thumb_width = 168 if portrait else 272
    thumb_height = round(thumb_width * size[1] / size[0])
    padding, label_height = 16, 30
    rows = math.ceil(len(cards) / columns)
    cell_width, cell_height = thumb_width + padding, thumb_height + label_height + padding
    sheet = Image.new("RGB", (columns * cell_width + padding, rows * cell_height + padding), "#eee0c9")
    draw = ImageDraw.Draw(sheet)
    for i, (number, kind, file) in enumerate(cards):
        column, row = i % columns, i // columns
        x, y = padding + column * cell_width, padding + row * cell_height
        with Image.open(file) as image:
            thumb = ImageOps.contain(image.convert("RGB"), (thumb_width, thumb_height), Image.Resampling.LANCZOS)
            sheet.paste(thumb, (x, y))
        label = f"{number} · {kind}"
        try:
            font = font_at("mono", 17, label)
        except ValueError:
            label = f"{number} - {kind}"
            font = font_at("mono", 17, label)
        draw.text((x, y + thumb_height + 6), label, font=font, fill=INK)
    save_image(sheet, path, "JPEG", quality=90)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--only", type=int, metavar="N", help="render one card picture by number")
    parser.add_argument("--preview", action="store_true", help="write cards_contact.jpg beside the plan")
    args = parser.parse_args()
    try:
        plan_file = args.plan.resolve()
        plan = json.loads(plan_file.read_text(encoding="utf-8"))
        size = CANVAS.get(plan.get("aspectRatio"))
        if size is None:
            raise ValueError("aspectRatio must be 16:9, 9:16 or 1:1")
        cards = [
            (segment["passage"], picture)
            for segment in plan["segments"] for picture in segment["pictures"]
            if picture.get("route") == "card"
        ]
        selected = [(passage, pic) for passage, pic in cards if args.only is None or pic.get("n") == args.only]
        if args.only is not None and len(selected) != 1:
            raise ValueError(f"--only {args.only} must match exactly one card picture")
        preview_file = plan_file.parent / "cards_contact.jpg"
        for passage, picture in selected:
            number = picture["n"]
            try:
                card = picture.get("card")
                if not isinstance(card, dict):
                    raise ValueError("Card picture requires a card object")
                file = output_path(plan_file.parent, picture.get("file"))
                if file in {plan_file, preview_file, plan_file.parent / "credits.json"}:
                    raise ValueError("Card file conflicts with a plan, credits or preview file")
                save_image(render(card, size, f"{passage}/{number}/{card.get('type')}"), file, "PNG")
                print(f"Saved {picture['file']} ({card['type']})")
            except (ValueError, OSError, TypeError) as exc:
                raise ValueError(f"Passage {passage}, picture {number}: {exc}") from exc
        if args.preview:
            rendered = []
            for _, picture in cards:
                if picture.get("file") and isinstance(picture.get("card"), dict):
                    file = output_path(plan_file.parent, picture["file"])
                    if file.is_file():
                        rendered.append((picture["n"], picture["card"]["type"], file))
            preview_cards(rendered, preview_file, size)
            print(f"Saved {preview_file.name}")
    except (OSError, KeyError, TypeError, AttributeError, ValueError, Image.DecompressionBombError) as exc:
        print(f"make_cards: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
