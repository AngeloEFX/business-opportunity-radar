#!/usr/bin/env python3
"""Collect public RSS/Atom entries into provenance-preserving JSONL.

Uses only the Python standard library. This collects feed metadata, not full articles.
"""
import argparse
import hashlib
import json
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

USER_AGENT = "BusinessOpportunityRadar/0.1 (+https://github.com/AngeloEFX/business-opportunity-radar)"

def local_name(tag):
    return tag.rsplit("}", 1)[-1].lower()

def child_text(node, names):
    for child in list(node):
        if local_name(child.tag) in names:
            return " ".join("".join(child.itertext()).split())
    return ""

def entry_link(node):
    for child in list(node):
        if local_name(child.tag) == "link":
            href = child.attrib.get("href")
            if href:
                return href.strip()
            if child.text and child.text.strip():
                return child.text.strip()
    return ""

def parse_feed(xml_bytes, feed_url):
    root = ET.fromstring(xml_bytes)
    entries = []
    for node in root.iter():
        if local_name(node.tag) not in ("item", "entry"):
            continue
        title = child_text(node, {"title"})
        link = entry_link(node)
        summary = child_text(node, {"description", "summary", "content", "encoded"})
        published = child_text(node, {"pubdate", "published", "updated", "date"})
        if not title and not link:
            continue
        key = link or (title + "|" + published)
        uid = hashlib.sha256(key.encode("utf-8")).hexdigest()
        entries.append({
            "id": uid,
            "title": title,
            "url": link,
            "summary": summary[:4000],
            "published_at": published,
            "source_url": feed_url,
            "source_type": "rss_atom",
            "collected_at": datetime.now(timezone.utc).isoformat(),
            "evidence_status": "unreviewed"
        })
    return entries

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--feeds", required=True, help="JSON file containing an array of feed URLs")
    parser.add_argument("--out", default="data/raw/rss.jsonl")
    parser.add_argument("--delay", type=float, default=1.0, help="Seconds between requests")
    args = parser.parse_args()

    feed_urls = json.loads(Path(args.feeds).read_text(encoding="utf-8"))
    if not isinstance(feed_urls, list):
        raise SystemExit("The feeds file must contain a JSON array of URLs.")

    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    if output.exists():
        for line in output.read_text(encoding="utf-8").splitlines():
            try:
                seen.add(json.loads(line).get("id"))
            except json.JSONDecodeError:
                continue

    added = 0
    for url in feed_urls:
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=25) as response:
                entries = parse_feed(response.read(), url)
            with output.open("a", encoding="utf-8") as handle:
                for entry in entries:
                    if entry["id"] not in seen:
                        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
                        seen.add(entry["id"])
                        added += 1
            print(f"OK {url}: {len(entries)} entries")
        except Exception as exc:
            print(f"ERROR {url}: {type(exc).__name__}: {exc}")
        time.sleep(max(0, args.delay))
    print(f"Added {added} new records to {output}")

if __name__ == "__main__":
    main()
