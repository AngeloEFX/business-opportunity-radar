#!/usr/bin/env python3
"""Normalize CSV exports from research tools into provenance-preserving JSONL."""
import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    parser.add_argument("--out", default="data/processed/imported.jsonl")
    parser.add_argument("--source-name", required=True, help="Tool or institution that produced the export")
    parser.add_argument("--source-url", default="", help="URL of the source or export documentation")
    parser.add_argument("--encoding", default="utf-8-sig")
    args = parser.parse_args()

    source = Path(args.csv_file)
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    collected_at = datetime.now(timezone.utc).isoformat()
    raw = source.read_bytes()
    file_hash = hashlib.sha256(raw).hexdigest()
    count = 0

    with source.open("r", encoding=args.encoding, newline="") as input_file:
        reader = csv.DictReader(input_file)
        if not reader.fieldnames:
            raise SystemExit("CSV has no header row.")
        with output.open("a", encoding="utf-8") as output_file:
            for row_number, row in enumerate(reader, start=2):
                clean = {str(k).strip(): (v.strip() if isinstance(v, str) else v)
                         for k, v in row.items() if k is not None}
                identity = json.dumps(clean, ensure_ascii=False, sort_keys=True)
                record_id = hashlib.sha256(
                    (file_hash + ":" + str(row_number) + ":" + identity).encode("utf-8")
                ).hexdigest()
                record = {
                    "id": record_id,
                    "data": clean,
                    "source_name": args.source_name,
                    "source_url": args.source_url,
                    "source_file": source.name,
                    "source_file_sha256": file_hash,
                    "source_row": row_number,
                    "collected_at": collected_at,
                    "evidence_status": "unreviewed"
                }
                output_file.write(json.dumps(record, ensure_ascii=False) + "\n")
                count += 1

    print(f"Imported {count} rows from {source} into {output}")

if __name__ == "__main__":
    main()
