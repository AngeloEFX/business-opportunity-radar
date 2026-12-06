#!/usr/bin/env python3
"""Create a compact inventory of JSONL research data and its provenance."""
import argparse
import json
from collections import Counter
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsonl_file")
    args = parser.parse_args()
    path = Path(args.jsonl_file)
    total = 0
    statuses = Counter()
    sources = Counter()
    malformed = 0

    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            total += 1
            statuses[row.get("evidence_status", "unspecified")] += 1
            source = row.get("source_name") or row.get("source_url") or row.get("source_type") or "unknown"
            sources[source] += 1
        except json.JSONDecodeError:
            malformed += 1

    print(f"File: {path}")
    print(f"Valid records: {total}")
    print(f"Malformed lines: {malformed}")
    print("\nEvidence status:")
    for name, count in statuses.most_common():
        print(f"  {name}: {count}")
    print("\nSources:")
    for name, count in sources.most_common():
        print(f"  {name}: {count}")

if __name__ == "__main__":
    main()
