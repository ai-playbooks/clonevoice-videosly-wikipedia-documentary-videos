"""Send a local file to a Videosly upload URL or list a plan's local assets.

Usage:
    python upload_to_videosly.py --url URL --file PATH [--content-type MIME]
    python upload_to_videosly.py --list plan.json
"""

from __future__ import annotations
import sys

if sys.version_info < (3, 9):
    sys.exit("This script needs Python 3.9 or newer.")

import argparse
import json
import mimetypes
import os
from pathlib import Path, PureWindowsPath
from urllib.parse import urlsplit

try:
    import requests
except ImportError:
    sys.exit("upload_to_videosly.py needs requests. Install it with: python3 -m pip install \"requests>=2.28\" (inside a virtual environment).")


class UploadParser(argparse.ArgumentParser):
    def error(self, message):
        if message.startswith("unrecognized arguments:"):
            message = "unrecognized arguments. See --help for the upload and list forms."
        super().error(message)


def mime_type(filename):
    return mimetypes.guess_type(filename)[0] or "application/octet-stream"


def list_assets(plan_file):
    plan_file = plan_file.resolve()
    plan = json.loads(plan_file.read_text(encoding="utf-8"))
    assets = []
    for segment in plan["segments"]:
        for picture in segment["pictures"]:
            route = picture["route"]
            if route not in {"wikipedia", "card"}:
                continue
            relative = picture.get("file")
            exists = False
            filename = size = None
            if relative:
                path = Path(relative)
                windows_path = PureWindowsPath(relative)
                if path.is_absolute() or windows_path.root or windows_path.drive:
                    raise ValueError(f"Picture {picture['n']} file must be relative to the plan")
                path = plan_file.parent / path
                filename = path.name
                try:
                    exists = path.is_file()
                    if exists:
                        size = path.stat().st_size
                except FileNotFoundError:
                    exists = False
            asset = {
                "n": picture["n"], "passage": segment["passage"], "route": route,
                "file": relative, "filename": filename, "mimeType": mime_type(filename) if filename else None,
                "size": size, "exists": exists,
            }
            if "media" in picture:
                asset["media"] = picture["media"]
            assets.append(asset)
    return assets


def put_file(url, path, content_type):
    try:
        parsed = urlsplit(url)
        host = parsed.hostname
    except ValueError:
        host = None
    if not host or parsed.scheme not in {"https", "http"} or parsed.username is not None:
        print("upload_to_videosly: supply an HTTP(S) upload URL without user credentials", file=sys.stderr)
        return 1

    try:
        with path.open("rb") as source:
            size = os.fstat(source.fileno()).st_size
            headers = {"Content-Type": content_type or mime_type(path.name)}
            with requests.put(
                url, data=source if size else b"", headers=headers,
                timeout=(15, 60), allow_redirects=False, stream=True,
            ) as response:
                status = response.status_code
    except requests.RequestException as exc:
        print(json.dumps({"host": host, "status": None, "ok": False, "bytes": size}))
        print(f"upload_to_videosly: PUT failed ({type(exc).__name__})", file=sys.stderr)
        return 1
    except OSError:
        print("upload_to_videosly: could not read the upload file", file=sys.stderr)
        return 1
    ok = 200 <= status < 300
    print(json.dumps({"host": host, "status": status, "ok": ok, "bytes": size}))
    return 0 if ok else 1


def main():
    parser = UploadParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--url", help="upload URL returned by Videosly")
    mode.add_argument("--list", type=Path, metavar="PLAN", help="list local picture files without uploading")
    parser.add_argument("--file", type=Path)
    parser.add_argument("--content-type", help="override the MIME type guessed from the filename")
    args = parser.parse_args()
    if args.list is not None:
        if args.file is not None or args.content_type is not None:
            parser.error("--file and --content-type require --url")
        try:
            print(json.dumps(list_assets(args.list), indent=2, ensure_ascii=False))
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
            print(f"upload_to_videosly: {exc}", file=sys.stderr)
            return 1
        return 0
    if args.file is None:
        parser.error("--url requires --file")
    return put_file(args.url, args.file, args.content_type)


if __name__ == "__main__":
    raise SystemExit(main())
