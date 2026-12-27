"""Optional re-download. Never replace the verified raw snapshot."""
import argparse
import csv
import hashlib
from pathlib import Path
import time
import urllib.request

BASE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="*", help="Names from sources.csv. Default: all")
    parser.add_argument("--check",action="store_true",help="Verify raw files locally only")
    args = parser.parse_args()
    with (BASE / "sources.csv").open(encoding="utf-8-sig", newline="") as f:
        entries = {e["file"]: e for e in csv.DictReader(f)}
    if set(args.file) - entries.keys():
        parser.error("Use file names listed in sources.csv")
    folder = BASE/"raw" if args.check else BASE/"refetch"
    if not args.check:
        folder.mkdir(exist_ok=True)
    failures = []
    for key in args.file or entries:
        e = entries[key]
        target = folder/key
        if args.check or target.exists():
            payload = target.read_bytes()
        else:
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(e["url"], timeout=35) as r:
                        payload = r.read()
                    if len(payload) < 500 or (key.endswith(".csv") and b"<html" in payload[:512].lower()):
                        raise ValueError("Non-data response")
                    target.write_bytes(payload)
                    break
                except (OSError,ValueError) as err:
                    print(key,err)
                    time.sleep(attempt+1)
            else:
                failures.append(key)
                continue
        digest = hashlib.sha256(payload).hexdigest()
        match = digest == e["sha256"]
        print(key, "MATCH" if match else "CHANGED", digest)
        if not match:
            failures.append(key)
    if failures:
        raise SystemExit("Different or unavailable, inspect separately: " + ", ".join(failures))


if __name__ == "__main__":
    main()
