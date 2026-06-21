#!/usr/bin/env python3
"""Fetch recent items from any RSS/Atom feeds defined in companies.json.

This is the cheap, reproducible half of ingest. Companies with an `rss` URL get
pulled here; companies without one are left for the skill to handle via search.
Stdlib only — no pip installs.

Usage:
    python3 scripts/fetch_rss.py [--days 7] [--companies companies.json]

Writes output/this_week_rss.json: a list of
    {company, tier, title, summary, url, published}
for items published within the window, plus a coverage report on stderr so a
silent fetch failure can never masquerade as "nothing was announced".
"""
import argparse
import json
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def parse_date(text):
    """Best-effort parse of RSS (RFC-822) or Atom (ISO-8601) dates."""
    if not text:
        return None
    text = text.strip()
    try:
        dt = parsedate_to_datetime(text)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except (TypeError, ValueError, IndexError):
        pass
    try:
        cleaned = text.replace("Z", "+00:00")
        dt = datetime.fromisoformat(cleaned)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except ValueError:
        return None


def strip_ns(tag):
    return tag.split("}", 1)[-1] if "}" in tag else tag


def text_of(el):
    return (el.text or "").strip() if el is not None else ""


def find_child(parent, name):
    for child in parent:
        if strip_ns(child.tag) == name:
            return child
    return None


def fetch_feed(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "weekly-competitor-news/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def parse_items(raw):
    """Return list of (title, url, summary, published_str) for RSS or Atom."""
    root = ET.fromstring(raw)
    items = []
    # RSS: channel/item ; Atom: feed/entry
    nodes = []
    for el in root.iter():
        if strip_ns(el.tag) in ("item", "entry"):
            nodes.append(el)
    for node in nodes:
        title = text_of(find_child(node, "title"))
        # link: RSS has <link>text</link>; Atom has <link href="..."/>
        url = ""
        link = find_child(node, "link")
        if link is not None:
            url = text_of(link) or link.attrib.get("href", "")
        summary = text_of(find_child(node, "description")) or \
            text_of(find_child(node, "summary")) or \
            text_of(find_child(node, "content"))
        published = text_of(find_child(node, "pubDate")) or \
            text_of(find_child(node, "published")) or \
            text_of(find_child(node, "updated"))
        items.append((title, url, summary[:500], published))
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--companies", default=os.path.join(ROOT, "config", "companies.json"))
    args = ap.parse_args()

    if not os.path.exists(args.companies):
        print(f"No watchlist found at {args.companies} — run skill setup first "
              "(it creates config/companies.json), or copy one from examples/.",
              file=sys.stderr)
        sys.exit(0)

    with open(args.companies, encoding="utf-8") as f:
        companies = json.load(f)["companies"]

    cutoff = datetime.now(timezone.utc) - timedelta(days=args.days)
    results = []
    with_rss = [c for c in companies if c.get("rss")]
    no_rss = [c["name"] for c in companies if not c.get("rss")]
    failed = []
    empty = []

    for c in with_rss:
        try:
            raw = fetch_feed(c["rss"])
            items = parse_items(raw)
        except Exception as e:  # noqa: BLE001 - report, never crash the run
            failed.append(f"{c['name']} ({e})")
            continue
        kept = 0
        for title, url, summary, pub in items:
            dt = parse_date(pub)
            if dt is not None and dt < cutoff:
                continue  # outside window; undated items are kept and flagged
            results.append({
                "company": c["name"],
                "tier": c.get("tier", ""),
                "title": title,
                "summary": summary,
                "url": url,
                "published": pub or "(undated)",
            })
            kept += 1
        if kept == 0:
            empty.append(c["name"])

    out_dir = os.path.join(ROOT, "output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "this_week_rss.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    # Coverage report to stderr — the skill must surface this to the human.
    print(f"RSS ingest: {len(results)} items from {len(with_rss) - len(failed) - len(empty)} feeds", file=sys.stderr)
    print(f"Wrote {out_path}", file=sys.stderr)
    if empty:
        print(f"Feeds with nothing in window: {', '.join(empty)}", file=sys.stderr)
    if failed:
        print(f"Feeds that FAILED to fetch: {', '.join(failed)}", file=sys.stderr)
    if no_rss:
        print(f"No RSS configured ({len(no_rss)}) — handle via search: {', '.join(no_rss)}", file=sys.stderr)


if __name__ == "__main__":
    main()
