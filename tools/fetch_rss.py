#!/usr/bin/env python3
"""
Fetch and normalize recent items from a list of RSS feeds.

Usage:
    python tools/fetch_rss.py [--feeds tools/feeds.json] [--hours 24] [--output .tmp/articles.json]

Input:
    A JSON file with the shape {"feeds": [{"name": str, "url": str}, ...]}

Output:
    A JSON file (default .tmp/articles.json) with a flat list of normalized items:
    [{"source": str, "title": str, "link": str, "published": ISO8601 str or null, "summary": str}, ...]
    sorted newest first. Also prints a one-line summary to stdout.

Notes:
    - A single failing/unreachable feed is skipped with a warning on stderr; it does not
      abort the whole run.
    - Items with no parsable publish date are always included (can't filter by --hours),
      and are sorted after dated items.
"""
import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import feedparser


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--feeds", default="tools/feeds.json", help="Path to feeds config JSON")
    parser.add_argument("--hours", type=float, default=24, help="Only include items published within this many hours")
    parser.add_argument("--output", default=".tmp/articles.json", help="Path to write normalized JSON output")
    return parser.parse_args()


def entry_published(entry):
    for key in ("published_parsed", "updated_parsed"):
        value = getattr(entry, key, None)
        if value:
            return datetime(*value[:6], tzinfo=timezone.utc)
    return None


def fetch_feed(name, url, cutoff):
    parsed = feedparser.parse(url)
    if parsed.bozo and not parsed.entries:
        raise RuntimeError(str(parsed.bozo_exception))

    items = []
    for entry in parsed.entries:
        published = entry_published(entry)
        if published is not None and published < cutoff:
            continue
        items.append({
            "source": name,
            "title": entry.get("title", "").strip(),
            "link": entry.get("link", "").strip(),
            "published": published.isoformat() if published else None,
            "summary": entry.get("summary", "").strip(),
        })
    return items


def main():
    args = parse_args()
    feeds_path = Path(args.feeds)
    config = json.loads(feeds_path.read_text())
    cutoff = datetime.now(timezone.utc) - timedelta(hours=args.hours)

    all_items = []
    failures = []
    for feed in config["feeds"]:
        try:
            all_items.extend(fetch_feed(feed["name"], feed["url"], cutoff))
        except Exception as exc:
            failures.append(feed["name"])
            print(f"warning: failed to fetch '{feed['name']}': {exc}", file=sys.stderr)

    all_items.sort(key=lambda item: item["published"] or "", reverse=True)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(all_items, indent=2))

    print(f"fetched {len(all_items)} items from {len(config['feeds']) - len(failures)}/{len(config['feeds'])} feeds -> {output_path}")
    if failures:
        print(f"skipped feeds: {', '.join(failures)}", file=sys.stderr)


if __name__ == "__main__":
    main()
