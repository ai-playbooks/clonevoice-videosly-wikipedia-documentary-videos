"""Search for, list and download documentary stills from Wikimedia Commons.

Usage:
    python wiki_images.py search "Great Stink 1858" [--limit 8] [--any-licence]
    python wiki_images.py article "Great Stink" [--limit N] [--any-licence]
    python wiki_images.py fetch --plan plan.json [--n N --pick "File:..."]
                                [--crop] [--any-licence] [--force]
"""

from __future__ import annotations
import sys

if sys.version_info < (3, 9):
    sys.exit("This script needs Python 3.9 or newer.")

import argparse
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path, PureWindowsPath
import re
from tempfile import NamedTemporaryFile
import time
import unicodedata
from urllib.parse import urljoin, urlsplit

try:
    from PIL import Image, ImageEnhance, ImageFilter, ImageOps
    import requests
except ImportError as exc:
    sys.exit(f"wiki_images.py needs requests and Pillow ({exc}). Install them with: "
             "python3 -m pip install \"requests>=2.28\" \"Pillow>=10.0\" (inside a virtual environment).")


COMMONS = "https://commons.wikimedia.org/w/api.php"
WIKIPEDIA = "https://en.wikipedia.org/w/api.php"
USER_AGENT = (
    "wikipedia-documentary-skill/0.1 "
    "(+https://github.com/ai-playbooks/clonevoice-videosly-wikipedia-documentary-videos)"
)
CANVAS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}
RASTER = {"image/jpeg", "image/png", "image/tiff", "image/webp"}
SVG = "image/svg+xml"
IMAGE_INFO = {"prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 1920}
LAST_REQUEST = None
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
BREAK_TAGS = {"br", "p", "div", "li", "td", "tr", "span", "bdi"}
HIDDEN_STYLE = re.compile(r"display\s*:\s*none", re.IGNORECASE)
PUBLIC_DOMAIN = re.compile(r"^(?:public domain\b|pd(?:[-\s]|$)|cc\s*0\b)")


class PlainText(HTMLParser):
    """Collect visible text; drop anything inside display:none or class="hidden" elements."""

    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in BREAK_TAGS:
            self.parts.append(" ")
        if tag in VOID_TAGS:
            return
        if self.hidden_depth:
            self.hidden_depth += 1
            return
        values = dict(attrs)
        style = values.get("style") or ""
        classes = (values.get("class") or "").split()
        if HIDDEN_STYLE.search(style) or "hidden" in classes:
            self.hidden_depth = 1

    def handle_startendtag(self, tag, attrs):
        if tag in BREAK_TAGS:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in BREAK_TAGS:
            self.parts.append(" ")
        if tag not in VOID_TAGS and self.hidden_depth:
            self.hidden_depth -= 1

    def handle_data(self, data):
        if not self.hidden_depth:
            self.parts.append(data)


def plain_text(html):
    parser = PlainText()
    parser.feed(html or "")
    parser.close()
    text = " ".join("".join(parser.parts).split())
    # Commons creator templates often repeat the name ("Unknown authorUnknown author").
    half = len(text) // 2
    if text and len(text) % 2 == 0 and text[:half] == text[half:]:
        text = text[:half].strip()
    words = text.split()
    if words and len(words) % 2 == 0 and words[:len(words) // 2] == words[len(words) // 2:]:
        text = " ".join(words[:len(words) // 2])
    return text


def is_public_domain(licence):
    return bool(PUBLIC_DOMAIN.match(" ".join((licence or "").casefold().split())))


def credit_line(item, change=None):
    """Attribution text. CC BY / BY-SA files get the licence link, file page and a change note."""
    licence = item["licence"] or "licence unknown"
    if is_public_domain(item["licence"]):
        return f"{item['author']}, {licence}, via Wikimedia Commons"
    link = f" ({item['licence_url']})" if item.get("licence_url") else ""
    line = f"{item['author']}, {licence}{link}, via Wikimedia Commons, {item['descriptionurl']}"
    return f"{line}; {change}" if change else line


def change_note(item, crop):
    steps = ["rasterised"] if item["mime"] == SVG else []
    steps.append("cropped" if crop else "resized and padded")
    return ", ".join(steps) + " for video"


def free_licence(value):
    value = " ".join(value.casefold().split())
    if re.search(r"\b(?:nc|nd|non[\s-]*commercial|no[\s-]*derivatives|fair use|all rights reserved)\b", value):
        return False
    return bool(
        re.match(r"^(?:public domain\b|pd(?:[-\s]|$)|cc\s*0\b)", value)
        or re.fullmatch(r"cc by(?:-sa)? \d+\.\d+(?: [a-z][a-z .'-]*)?", value)
    )


def retry_after(value):
    if not value:
        return 0
    try:
        return max(0, int(value))
    except ValueError:
        try:
            date = parsedate_to_datetime(value)
            return max(0, (date - datetime.now(timezone.utc)).total_seconds())
        except (TypeError, ValueError, OverflowError):
            return 0


def get(session, url, params=None, *, api_json=False):
    global LAST_REQUEST
    redirects = 0
    while True:
        for attempt in range(3):
            if LAST_REQUEST is not None:
                time.sleep(max(0, 1.0 - (time.monotonic() - LAST_REQUEST)))
            LAST_REQUEST = time.monotonic()
            delay = 60 * (2 ** attempt)
            try:
                response = session.get(url, params=params, timeout=(10, 60), allow_redirects=False)
            except (requests.ConnectionError, requests.Timeout, requests.exceptions.ChunkedEncodingError) as exc:
                failure = f"Network error ({type(exc).__name__}) contacting {url}"
            else:
                if response.is_redirect:
                    redirects += 1
                    if redirects > 5:
                        raise ValueError(f"Too many redirects from {url}")
                    url = urljoin(response.url, response.headers["Location"])
                    params = None
                    break
                status = response.status_code
                if 200 <= status < 300 and not api_json:
                    return response
                if 200 <= status < 300:
                    result = response.json()
                    code = result.get("error", {}).get("code")
                    if code not in {"maxlag", "cirrussearch-too-busy-error"}:
                        return result
                    failure = f"Wikimedia is busy ({code})"
                else:
                    failure = f"HTTP {status} from {url}"
                    if status != 429 and not 500 <= status < 600:
                        raise ValueError(failure)
                delay = max(delay, retry_after(response.headers.get("Retry-After")))
            if attempt == 2:
                raise ValueError(f"{failure} after 3 attempts")
            print(f"{failure}. Retrying in {delay:.0f} seconds.", file=sys.stderr, flush=True)
            time.sleep(delay)


def api(session, url, **params):
    result = get(
        session, url, {"action": "query", "format": "json", "formatversion": 2, "maxlag": 5, **params},
        api_json=True,
    )
    if "error" in result:
        error = result["error"]
        raise ValueError(f"Wikimedia API error ({error.get('code', 'unknown')}): {error.get('info', '')}")
    return result


def candidate(page):
    if page.get("missing") or not page.get("imageinfo"):
        return None
    info = page["imageinfo"][0]
    mime = info.get("mime")
    thumb = info.get("thumburl")
    raster_thumb = thumb and urlsplit(thumb).path.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
    if mime not in RASTER and (mime != SVG or not raster_thumb):
        return None
    metadata = info.get("extmetadata") or {}
    width, height = info.get("width", 0), info.get("height", 0)
    licence = plain_text(metadata.get("LicenseShortName", {}).get("value"))
    author = plain_text(metadata.get("Artist", {}).get("value")) or "Unknown author"
    result = {
        "title": page["title"],
        "descriptionurl": info["descriptionurl"],
        "width": width,
        "height": height,
        "licence": licence,
        "author": author,
        "thumb_url": thumb,
        "original_url": info["url"],
        "mime": mime,
        "licence_ok": free_licence(licence),
        "size_warning": (
            "Original is under 800 px on its long side" if mime != SVG and max(width, height) < 800 else None
        ),
        "thumb_width": info.get("thumbwidth", 0),
        "thumb_height": info.get("thumbheight", 0),
    }
    licence_url = plain_text(metadata.get("LicenseUrl", {}).get("value"))
    if licence_url:
        result["licence_url"] = licence_url
    result["credit"] = credit_line(result)
    notes = " ".join(
        plain_text(metadata.get(key, {}).get("value")) for key in ("Credit", "Restrictions", "UsageTerms")
    ).casefold()
    if "copyright claim" in notes or plain_text(metadata.get("Restrictions", {}).get("value")):
        result["restriction_note"] = (
            "File page carries a third-party copyright-claims note or a non-copyright restriction; "
            "prefer a clean copy"
        )
    return result


def search(session, query, limit, any_licence):
    results = []
    seen = set()
    continuation = {}
    while len(results) < limit:
        response = api(
            session, COMMONS, generator="search", gsrnamespace=6,
            # Only still images: book scans (DjVu/PDF), audio and video make the thumbnail request fail.
            gsrsearch=f"{query} filetype:bitmap|drawing",
            gsrlimit=min(max(limit, 12), 50), **IMAGE_INFO, **continuation,
        )
        pages = response.get("query", {}).get("pages", [])
        for page in sorted(pages, key=lambda page: page.get("index", 0)):
            item = candidate(page)
            if item and item["title"] not in seen and (any_licence or item["licence_ok"]):
                results.append(item)
                seen.add(item["title"])
        continuation = response.get("continue")
        if not continuation:
            break
    return results[:limit]


def commons_files(session, titles):
    for start in range(0, len(titles), 25):
        batch = titles[start:start + 25]
        continuation = {}
        by_title = {}
        aliases = {}
        while True:
            response = api(
                session, COMMONS, titles="|".join(batch), redirects=1,
                **IMAGE_INFO, **continuation,
            )
            query = response.get("query", {})
            for alias in query.get("normalized", []) + query.get("redirects", []):
                aliases[alias["from"]] = alias["to"]
            pending = False
            for page in query.get("pages", []):
                # The first imageinfo returned is the current version; a
                # continuation (iistart) only pages through older uploads.
                if page.get("title") in by_title:
                    continue
                item = candidate(page)
                if item:
                    by_title[item["title"]] = item
                elif not page.get("missing") and not page.get("invalid") and not page.get("imageinfo"):
                    pending = True
            continuation = response.get("continue")
            if not continuation or not pending:
                break
        for title in batch:
            visited = set()
            while title in aliases and title not in visited:
                visited.add(title)
                title = aliases[title]
            if title in by_title:
                yield by_title[title]


def article(session, title, limit, any_licence):
    titles = []
    continuation = {}
    while True:
        response = api(
            session, WIKIPEDIA, titles=title, redirects=1, prop="images", imlimit="max",
            **continuation,
        )
        for page in response.get("query", {}).get("pages", []):
            if page.get("missing") or page.get("invalid"):
                raise ValueError(f"Wikipedia article not found: {title}")
            titles.extend(image["title"] for image in page.get("images", []))
        continuation = response.get("continue")
        if not continuation:
            break
    results = []
    seen = set()
    for item in commons_files(session, list(dict.fromkeys(titles))):
        if item["mime"] == SVG and min(item["width"], item["height"]) < 300:
            continue
        if item["title"] not in seen and (any_licence or item["licence_ok"]):
            results.append(item)
            seen.add(item["title"])
            if len(results) == limit:
                break
    return results


def plan_path(folder, value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Picture file must be a non-empty relative path")
    path = Path(value)
    windows_path = PureWindowsPath(value)
    if path.is_absolute() or windows_path.drive or windows_path.root:
        raise ValueError(f"Picture file must be relative to the plan: {value}")
    output = (folder / path).resolve()
    if output == folder or not output.is_relative_to(folder):
        raise ValueError(f"Picture file must stay inside the plan folder: {value}")
    return output


def write_json(path, data):
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        temp_path = Path(stream.name)
        try:
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        except (OSError, TypeError, ValueError):
            stream.close()
            temp_path.unlink(missing_ok=True)
            raise
    try:
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)


def frame_image(image, size, crop):
    image = ImageOps.exif_transpose(image)
    if "A" in image.getbands() or "transparency" in image.info:
        rgba = image.convert("RGBA")
        image = Image.new("RGB", rgba.size, "white")
        image.paste(rgba, mask=rgba.getchannel("A"))
    else:
        image = image.convert("RGB")
    method = Image.Resampling.LANCZOS
    if crop:
        return ImageOps.fit(image, size, method=method)
    background = ImageOps.fit(image, size, method=method).filter(ImageFilter.GaussianBlur(28))
    background = ImageEnhance.Brightness(background).enhance(0.77)
    full = ImageOps.contain(image, size, method=method)
    background.paste(full, ((size[0] - full.width) // 2, (size[1] - full.height) // 2))
    return background


def download(session, item, size, crop):
    url = item["original_url"]
    thumb = item["thumb_url"]
    native_long_side = max(item["width"], item["height"])
    thumb_long_side = max(item["thumb_width"], item["thumb_height"])
    if thumb and (item["mime"] == SVG or min(native_long_side, thumb_long_side) >= 1600):
        url = thumb
    try:
        with Image.open(BytesIO(get(session, url).content)) as image:
            return frame_image(image, size, crop)
    except (OSError, Image.DecompressionBombError) as exc:
        raise ValueError(f"Could not read the image for {item['title']}: {exc}") from exc


def chosen_image(session, picture, args):
    """Return the Commons file to use. A --pick on the command line wins over a pick stored in the plan."""
    title = args.pick if args.pick is not None else picture.get("pick")
    if args.pick is None and title is not None:
        print(f"Using stored pick {title}", file=sys.stderr)
    if title is not None:
        if not isinstance(title, str) or not re.fullmatch(r"File:[^|\r\n]+", title, flags=re.IGNORECASE):
            raise ValueError("Pick must be a single Commons title beginning with File:")
        item = next(commons_files(session, [title]), None)
        if item is None:
            raise ValueError(f"Commons image not found or unsupported: {title}")
        if not item["licence_ok"] and not args.any_licence:
            raise ValueError(f"{title} has an unsupported licence: {item['licence'] or '(missing)'}")
        return item

    query = picture.get("query")
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Give this picture a Commons query or pick")
    results = search(session, query, 12, args.any_licence)
    if not results:
        raise ValueError(f"No eligible Commons image for {query!r}")
    large = [item for item in results if not item["size_warning"]]
    if not large:
        raise ValueError(
            f"Every free result for {query!r} is under 800 px on its long side. "
            "Search again or pick a file with --n <n> --pick"
        )
    return large[0]


def fetch(session, args):
    plan_file = args.plan.resolve()
    folder = plan_file.parent
    plan = json.loads(plan_file.read_text(encoding="utf-8"))
    size = CANVAS.get(plan.get("aspectRatio"))
    if size is None:
        raise ValueError("aspectRatio must be 16:9, 9:16 or 1:1")

    pictures = [
        (segment["passage"], picture)
        for segment in plan["segments"] for picture in segment["pictures"]
        if picture.get("route") == "wikipedia" and (args.n is None or picture.get("n") == args.n)
    ]
    if args.n is not None and len(pictures) != 1:
        raise ValueError(f"--n {args.n} must match exactly one Wikipedia picture")
    credits_file = folder / "credits.json"
    credits = {}
    if credits_file.exists():
        previous = json.loads(credits_file.read_text(encoding="utf-8"))
        if not isinstance(previous, list):
            raise ValueError("credits.json must contain a list")
        credits = {(credit["passage"], credit["n"]): credit for credit in previous}

    for passage, picture in pictures:
        number = picture["n"]
        try:
            filename = picture.get("file")
            if not filename:
                query = picture.get("query") or picture.get("pick") or args.pick or "image"
                ascii_query = unicodedata.normalize("NFKD", query).encode("ascii", "ignore").decode()
                slug = re.sub(r"[^a-z0-9]+", "-", ascii_query.lower()).strip("-")[:90].rstrip("-")
                filename = f"pics/{number:02d}_{slug or 'image'}.jpg"
            output = plan_path(folder, filename)
            if output.is_file() and not args.force:
                continue
            if output == plan_file or output == credits_file:
                raise ValueError("Picture file conflicts with plan.json or credits.json")
            if output.is_dir():
                raise ValueError(f"Picture file is a directory: {filename}")

            item = chosen_image(session, picture, args)
            if item["size_warning"]:
                print(f"{item['title']}: {item['size_warning']} (plan_check.py will report an error)", file=sys.stderr)
            if item.get("restriction_note"):
                print(f"{item['title']}: {item['restriction_note']}", file=sys.stderr)
            fit = picture.get("fit")
            if fit is not None and fit not in {"crop", "pad"}:
                raise ValueError('fit must be "crop" or "pad"')
            crop = fit == "crop" if fit else args.crop
            image = download(session, item, size, crop)
            credit_text = credit_line(item, change_note(item, crop))
            credit = {
                "n": number, "passage": passage, "title": item["title"],
                "file_page": item["descriptionurl"], "author": item["author"],
                "licence": item["licence"], "credit": credit_text,
                "original_size": [item["width"], item["height"]], "mime": item["mime"],
            }
            if "licence_url" in item:
                credit["licence_url"] = item["licence_url"]
            output.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(dir=output.parent, delete=False) as stream:
                temp_image = Path(stream.name)
            try:
                image.save(temp_image, format="JPEG", quality=90)
                credits[(passage, number)] = credit
                picture.update(file=filename, credit=credit_text, source_title=item["title"])
                if args.pick is not None:
                    picture["pick"] = args.pick
                write_json(credits_file, list(credits.values()))
                write_json(plan_file, plan)
                temp_image.replace(output)
            finally:
                temp_image.unlink(missing_ok=True)
            print(f"Saved {filename} ({item['title']})")
        except (OSError, ValueError, TypeError, KeyError) as exc:
            raise ValueError(f"Passage {passage}, picture {number}: {exc}") from exc


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    search_parser = commands.add_parser("search", help="search Wikimedia Commons")
    search_parser.add_argument("query")
    search_parser.add_argument("--limit", type=positive_int, default=8)
    article_parser = commands.add_parser("article", help="list Commons images from an English Wikipedia article")
    article_parser.add_argument("title")
    article_parser.add_argument("--limit", type=positive_int, help="maximum images to return (default: all)")
    fetch_parser = commands.add_parser("fetch", help="download and credit Wikipedia pictures in a plan")
    fetch_parser.add_argument("--plan", type=Path, required=True)
    fetch_parser.add_argument("--n", type=positive_int, help="select one Wikipedia picture by number")
    fetch_parser.add_argument(
        "--pick", help="Commons file title for --n; wins over a pick stored in the plan and is saved as the new pick",
    )
    fetch_parser.add_argument(
        "--crop", action="store_true",
        help='crop to fill the canvas instead of padding (a picture\'s own "fit": "crop"|"pad" wins)',
    )
    fetch_parser.add_argument("--force", action="store_true", help="replace existing picture files")
    for command in (search_parser, article_parser, fetch_parser):
        command.add_argument("--any-licence", action="store_true", help="include files outside the free-licence filter")
    args = parser.parse_args()
    if args.command == "fetch" and args.pick is not None and args.n is None:
        parser.error("--pick requires --n")

    try:
        with requests.Session() as session:
            session.headers["User-Agent"] = USER_AGENT
            if args.command == "fetch":
                fetch(session, args)
            else:
                if args.command == "search":
                    results = search(session, args.query, args.limit, args.any_licence)
                else:
                    results = article(session, args.title, args.limit, args.any_licence)
                print(json.dumps(results, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"wiki_images: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
