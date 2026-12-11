"""Validate a documentary plan before assembling it in Videosly.

Usage:
    python plan_check.py plan.json [--target-seconds S] [--allow-missing-files]
"""

from __future__ import annotations
import sys

if sys.version_info < (3, 9):
    sys.exit("This script needs Python 3.9 or newer.")

import argparse
from collections import Counter
import json
import math
from pathlib import Path, PureWindowsPath
import re
from textwrap import shorten

try:
    from PIL import Image
except ImportError:
    sys.exit("plan_check.py needs Pillow. Install it with: python3 -m pip install \"Pillow>=10.0\" (inside a virtual environment).")


CANVAS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}
MIX = {"wikipedia": (40, 60), "card": (15, 30), "videosly": (20, 40)}
CARD_TYPES = {"title", "chapter", "date", "name", "quote", "stat", "document", "timeline", "map-label", "credits"}
WORDS = re.compile(r"[^\W_]+(?:[’'-][^\W_]+)*")
TEXT_ELEMENTS = (
    r"(?:signs?\s+(?:that\s+)?read(?:s|ing)?|title[\s-]+cards?|text|letters?|lettering|words?|"
    r"writ(?:ing|ten)|logos?|headlines?|captions?|typograph(?:y|ic)|say(?:s|ing)?)"
)
TEXT_REQUEST = re.compile(rf"\b{TEXT_ELEMENTS}\b", re.IGNORECASE)
NO_TEXT_ITEM = rf"(?:(?:any|visible|legible|readable|printed)\s+)*{TEXT_ELEMENTS}\b"
NO_TEXT = re.compile(
    rf"\b(?:no|without)\s+{NO_TEXT_ITEM}(?:\s+(?:and|or)\s+{NO_TEXT_ITEM})*",
    re.IGNORECASE,
)
TEXT_EXCEPTION = re.compile(rf"\b(?:no|without)\s+{NO_TEXT_ITEM}\s*,?\s+(?:except|apart from|other than)\b", re.IGNORECASE)
ARCHIVAL_LOOK = re.compile(r"\b(?:archival|historical photo(?:graph)?s?|period photo(?:graph)?s?|vintage photo(?:graph)?s?)\b", re.IGNORECASE)
SVG = "image/svg+xml"
QUOTED_WORDS = re.compile(r'''["“«][^"”»\n]*\w[^"”»\n]*["”»]|‘[^’\n]*\w[^’\n]*’|(?<!\w)'(?=[^'\n]*\w)(?:[^'\n]|(?<=\w)'(?=\w))*?'(?!\w)''')


def requests_text(caption):
    positive = NO_TEXT.sub(" ", caption)
    return bool(TEXT_REQUEST.search(positive) or QUOTED_WORDS.search(positive) or TEXT_EXCEPTION.search(caption))


def missing_files_issue(message, errors, warnings, allow_missing):
    if allow_missing:
        warnings.append(message)
    else:
        errors.append(message)


def check_file(value, folder, canvas, allow_missing, errors, warnings):
    """Check one local picture file. Return True when the file exists."""
    if value is None or isinstance(value, str) and not value.strip():
        missing_files_issue("Missing file path", errors, warnings, allow_missing)
        return False
    if not isinstance(value, str):
        errors.append("File must be a relative path")
        return False
    path = Path(value)
    windows_path = PureWindowsPath(value)
    if path.is_absolute() or windows_path.root or windows_path.drive:
        errors.append("File must be relative to the plan")
        return False
    file = folder / path
    try:
        if not file.is_file():
            missing_files_issue(f"File not found: {value}", errors, warnings, allow_missing)
            return False
        with Image.open(file) as image:
            width, height = image.size
            if canvas and image.size != canvas:
                errors.append(f"Wrong canvas size {width}×{height} (expected {canvas[0]}×{canvas[1]})")
            if max(width, height) < 800:
                errors.append("Image is under 800 px on its long side")
            image.verify()
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        errors.append(f"File is not a readable image: {value}")
    return True


def check_original(pic, record, errors):
    """Wikipedia pictures are padded to the canvas, so check the Commons original recorded by fetch."""
    if not isinstance(record, dict):
        return
    if pic.get("source_title") and record.get("title") and pic["source_title"] != record["title"]:
        return  # stale credits entry from an earlier pick
    size = record.get("original_size")
    if not isinstance(size, list) or len(size) != 2 or not all(isinstance(v, (int, float)) for v in size):
        return
    is_svg = record.get("mime") == SVG or str(record.get("title", "")).lower().endswith(".svg")
    if not is_svg and 0 < max(size) < 800:
        errors.append(
            f"Commons original {record.get('title', '')} is {size[0]}×{size[1]}, under 800 px on its long side. "
            "Pick a larger file"
        )


def check_picture(pic, narration, folder, canvas, allow_missing, original=None):
    errors, warnings = [], []
    route = pic.get("route")
    if not isinstance(route, str) or route not in MIX:
        errors.append(f"Invalid or missing route: {route!r}")
    elif route == "videosly":
        caption = pic.get("caption")
        if not isinstance(caption, str) or not caption.strip():
            errors.append("Videosly picture requires a caption")
        elif requests_text(caption):
            errors.append("Videosly caption asks for text")
        elif ARCHIVAL_LOOK.search(caption):
            warnings.append("Videosly caption asks for an archival or period-photo look; use a clearly drawn style")
        if "media" in pic or "file" in pic:
            errors.append("Videosly picture must omit media and file")
    else:
        exists = check_file(pic.get("file"), folder, canvas, allow_missing, errors, warnings)
        if route == "wikipedia":
            if not isinstance(pic.get("credit"), str) or not pic["credit"].strip():
                message = "Wikipedia picture requires credit (wiki_images.py fetch fills it)"
                if exists:
                    errors.append(message)
                else:
                    missing_files_issue(message, errors, warnings, allow_missing)
            check_original(pic, original, errors)
        if route == "card":
            card = pic.get("card")
            kind = card.get("type") if isinstance(card, dict) else None
            if not isinstance(kind, str) or kind not in CARD_TYPES:
                errors.append(f"Missing or unknown card.type: {kind!r}")

    media = pic.get("media")
    if "media" in pic and (not isinstance(media, str) or not re.fullmatch(r"lib:[^\s:<>/]+", media)):
        errors.append("Media must use lib:<id>")
    cue = pic.get("cue")
    if not isinstance(cue, str) or not cue.strip():
        warnings.append("Missing cue")
    elif not re.search(r"(?<!\w)" + re.escape(cue.strip()) + r"(?!\w)", narration, flags=re.IGNORECASE):
        warnings.append(f"Cue not found in narration: {cue!r}")
    return errors, warnings


def print_table(rows):
    headings = ("Passage", "n", "Route", "File / caption", "Status")
    widths = (8, 5, 10, 61, 7)
    for row in [headings, *rows]:
        cells = [shorten(str(value), width=width, placeholder="…") for value, width in zip(row, widths)]
        print("  ".join(cell.ljust(width) for cell, width in zip(cells, widths)).rstrip())


def load_credits(folder):
    """Read credits.json written by wiki_images.py fetch, keyed by (passage, n)."""
    file = folder / "credits.json"
    if not file.is_file():
        return {}
    try:
        records = json.loads(file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(records, list):
        return {}
    return {(r.get("passage"), r.get("n")): r for r in records if isinstance(r, dict)}


def validate(plan, folder, target_override, allow_missing):
    credits = load_credits(folder)
    rows = []
    errors = []
    warnings = []
    aspect = plan.get("aspectRatio")
    canvas = CANVAS.get(aspect) if isinstance(aspect, str) else None
    if canvas is None:
        errors.append(f"Unknown aspectRatio {aspect!r}. Expected 16:9, 9:16 or 1:1.")

    raw_target = target_override
    if raw_target is None:
        raw_target = plan.get("durationSec")
        if raw_target is None:
            raw_target = plan.get("targetSeconds")
    target = None
    if raw_target is not None:
        if isinstance(raw_target, (int, float)) and not isinstance(raw_target, bool) and math.isfinite(raw_target) and raw_target > 0:
            target = raw_target
        else:
            errors.append("Target duration must be a positive number of seconds.")

    counts = Counter()
    words = 0
    last_route, consecutive = None, 0
    seen_numbers = set()
    segments = plan.get("segments")
    if not isinstance(segments, list):
        errors.append("Plan must contain a segments list.")
        segments = []
    for index, segment in enumerate(segments, 1):
        if not isinstance(segment, dict):
            errors.append(f"Segment {index} must be an object.")
            continue
        passage = segment.get("passage", index)
        narration = segment.get("narration")
        if not isinstance(narration, str):
            errors.append(f"Passage {passage} must have narration text.")
            narration = ""
        words += len(WORDS.findall(narration))
        pictures = segment.get("pictures")
        if not isinstance(pictures, list):
            errors.append(f"Passage {passage} must have a pictures list.")
            continue
        for pic in pictures:
            if not isinstance(pic, dict):
                errors.append(f"Passage {passage} contains a picture that is not an object.")
                rows.append((passage, "—", "—", "—", "ERROR"))
                last_route, consecutive = None, 0
                continue
            number = pic.get("n")
            route = pic.get("route")
            picture_errors, picture_warnings = check_picture(
                pic, narration, folder, canvas, allow_missing, credits.get((passage, number)),
            )
            if type(number) is not int:
                picture_errors.append("Picture n must be an integer")
            elif number in seen_numbers:
                picture_errors.append(f"Duplicate picture n {number} (n must be unique across the whole plan)")
            else:
                seen_numbers.add(number)
            if isinstance(route, str) and route in MIX:
                counts[route] += 1
                consecutive = consecutive + 1 if route == last_route else 1
                last_route = route
                if consecutive == 3:
                    picture_warnings.append(f"Same route three times in a row ({route})")
            else:
                last_route, consecutive = None, 0
            identifier = f"Passage {passage}, picture {number if number is not None else '—'}"
            errors.extend(f"{identifier} — {problem}" for problem in picture_errors)
            warnings.extend(f"{identifier} — {problem}" for problem in picture_warnings)
            detail = pic.get("caption") if route == "videosly" else pic.get("file")
            status = "ERROR" if picture_errors else "WARN" if picture_warnings else "OK"
            rows.append((passage, number if number is not None else "—", route or "—", detail or "—", status))

    total = sum(counts.values())
    seconds_140, seconds_130 = words * 60 / 140, words * 60 / 130
    density = seconds_140 / len(rows) if rows else None
    mix = {route: 100 * counts[route] / total if total else 0 for route in MIX}
    if total and any(not low <= mix[route] <= high for route, (low, high) in MIX.items()):
        warnings.append("Route mix is outside the recommended bands (Wikipedia 40–60%, card 15–30%, Videosly 20–40%).")
    if target:
        over = [
            f"{wpm} wpm ({seconds:.1f}s)"
            for wpm, seconds in [(140, seconds_140), (130, seconds_130)]
            if seconds > target * 1.10
        ]
        if over:
            warnings.append(f"Estimated duration exceeds the {target:g}s target by over 10% at {' and '.join(over)}.")
    if density is not None:
        low, high = (4, 8) if (target if target is not None else seconds_140) <= 180 else (6, 12)
        if not low <= density <= high:
            warnings.append(f"Picture density is {density:.1f}s per picture at 140 wpm. Recommended range is {low}–{high}s.")

    print_table(rows)
    print(f"\nSummary — {len(rows)} pictures, {words} words, {len(errors)} errors, {len(warnings)} warnings")
    print(f"Estimated duration — {seconds_140:.1f}s at 140 wpm / {seconds_130:.1f}s at 130 wpm")
    if target is not None:
        print(f"Target duration — {target:g}s")
    if density is not None:
        print(f"Picture density — {density:.1f}s per picture at 140 wpm")
    if total:
        print("Route mix — " + ", ".join(f"{route} {fraction:.1f}%" for route, fraction in mix.items()))
    for error in errors:
        print(f"ERROR  {error}")
    for warning in warnings:
        print(f"WARN   {warning}")
    return 1 if errors else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plan", type=Path)
    parser.add_argument("--target-seconds", type=float, metavar="S")
    parser.add_argument("--allow-missing-files", action="store_true", help="report missing file paths and files as warnings")
    args = parser.parse_args()
    try:
        plan_file = args.plan.resolve()
        plan = json.loads(plan_file.read_text(encoding="utf-8"))
        if not isinstance(plan, dict):
            raise ValueError("Plan must be a JSON object")
        return validate(plan, plan_file.parent, args.target_seconds, args.allow_missing_files)
    except (OSError, ValueError) as exc:
        print(f"plan_check: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
