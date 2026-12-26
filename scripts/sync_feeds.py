#!/usr/bin/env python3
import pathlib
import sys
import urllib.request
import xml.etree.ElementTree as ET

FEEDS = {
    "feeds/kiro-changelog.xml": "https://kiro.dev/changelog/feed.rss",
    "feeds/kiro-blog.xml": "https://kiro.dev/blog/feed.rss",
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/rss+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def fetch_and_validate(url: str) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as resp:
        if resp.status != 200:
            raise RuntimeError(f"Unexpected HTTP status {resp.status} for {url}")
        data = resp.read()
    root = ET.fromstring(data)
    tag = root.tag.lower()
    if not (tag.endswith("rss") or tag.endswith("feed")):
        raise RuntimeError(f"Unexpected root XML tag {root.tag!r} for {url}")
    items = root.findall("./channel/item") or root.findall("{http://www.w3.org/2005/Atom}entry")
    if not items:
        raise RuntimeError(f"No items found in feed {url}")
    return data


def main() -> int:
    failures = 0
    for out_rel, url in FEEDS.items():
        try:
            data = fetch_and_validate(url)
            out_path = pathlib.Path(out_rel)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            old_data = out_path.read_bytes() if out_path.exists() else None
            if old_data != data:
                out_path.write_bytes(data)
                print(f"[UPDATED] {out_rel} ({len(data)} bytes) <- {url}")
            else:
                print(f"[UNCHANGED] {out_rel} ({len(data)} bytes) <- {url}")
        except Exception as exc:
            failures += 1
            print(f"[ERROR] {out_rel} <- {url}: {exc}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
