"""Query wow.export's text listfile or an exported DB2 table. Python 3."""
import argparse
import csv
import json
import os
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    files = modes.add_parser("find")
    files.add_argument("query", help="FileDataID or case-insensitive path fragment")
    files.add_argument("--listfile", type=Path)
    rows = modes.add_parser("rows")
    rows.add_argument("table", type=Path)
    rows.add_argument("query")
    rows.add_argument("--column", required=True)
    rows.add_argument("--exact", action="store_true")
    for mode in (files, rows):
        mode.add_argument("--limit", type=int, default=30)
    args = parser.parse_args()
    if args.limit < 1 or not args.query.strip():
        parser.error("Supply a nonempty query and positive limit")
    count = 0
    if args.mode == "find":
        source = args.listfile
        if source is None and os.environ.get("LOCALAPPDATA"):
            source = Path(os.environ["LOCALAPPDATA"]) / "wow.export/User Data/Default/casc/listfile/listfile.txt"
        if source is None or not source.is_file():
            parser.error("Text listfile unavailable. Supply --listfile or use the application file tree.")
        query = args.query.casefold().replace(chr(92), "/")
        with source.open(encoding="utf-8-sig") as stream:
            for line in stream:
                ident, sep, path = line.rstrip("\r\n").partition(";")
                if not sep or not ident.isdecimal():
                    continue
                match = ident == query if query.isdecimal() else query in path.casefold().replace(chr(92), "/")
                if match:
                    print(json.dumps({"FileDataID": int(ident), "path": path}, ensure_ascii=False))
                    count += 1
                    if count == args.limit:
                        break
    else:
        with args.table.open(encoding="utf-8-sig", newline="") as stream:
            sample = stream.read(16384)
            stream.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
            except csv.Error:
                dialect = csv.excel
            reader = csv.DictReader(stream, dialect=dialect)
            if args.column not in (reader.fieldnames or []):
                parser.error(f"Choose an existing column from {reader.fieldnames}")
            query = args.query.casefold()
            for row in reader:
                field = (row.get(args.column) or "").casefold()
                if (field == query if args.exact else query in field):
                    print(json.dumps(row, ensure_ascii=False))
                    count += 1
                    if count == args.limit:
                        break
    print(f"{count} returned (limit {args.limit})", file=sys.stderr)
    return 0 if count else 1


if __name__ == "__main__":
    sys.exit(main())
