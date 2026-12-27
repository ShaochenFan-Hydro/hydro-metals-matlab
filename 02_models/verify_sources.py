"""Check local snapshots offline, or re-fetch missing locked inputs with --fetch."""
import argparse
import hashlib
import io
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def retrieve(url):
    import requests
    for attempt in range(3):
        try:
            with requests.get(url, timeout=(20,120)) as response:
                response.raise_for_status()
                return response.content
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def verify(fetch=False):
    records = json.loads((ROOT / "sources.lock.json").read_text(encoding="utf-8"))
    for record in records:
        path = ROOT / record["path"]
        if not path.is_file() and not fetch:
            raise FileNotFoundError(f"{path} missing, use --fetch")
        data = path.read_bytes() if path.is_file() else retrieve(record["url"])
        if len(data) != record["bytes"] or hashlib.sha256(data).hexdigest() != record["sha256"]:
            raise ValueError(f"Unexpected SHA-256: {path.name}. Review upstream version/ZIP metadata.")
        if path.suffix in (".zip", ".whl"):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                if z.testzip() is not None or record["commit"] not in z.namelist()[0]:
                    raise ValueError(f"Bad archive or revision: {path.name}")
                for item in z.infolist():
                    if item.file_size < 200 and z.read(item).startswith(b"version https://git-lfs.github.com"):
                        raise ValueError(f"Unresolved LFS pointer: {item.filename}")
        elif path.suffix == ".pdf" and not data.startswith(b"%PDF"):
            raise ValueError(f"Not a PDF: {path.name}")
        if not path.is_file():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as dest:
                dest.write(data)
        print("OK", record["path"])
    for source, member in [("PHREEQC/phreeqc3-v3.8.6.zip", "doc/NOTICE.TXT"),
                           ("SWATplus/swatplus-62.0.1.zip", "LICENSE")]:
        with zipfile.ZipFile(ROOT / source) as z:
            expected = z.read(z.namelist()[0] + member)
        path = (ROOT / source).with_name(Path(member).name)
        if fetch and not path.exists():
            with path.open("xb") as dest:
                dest.write(expected)
        if path.read_bytes() != expected:
            raise ValueError(f"License mismatch: {path}")
    print(len(records), "locked files verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true", help="Re-fetch missing files only. Does not replace files.")
    verify(parser.parse_args().fetch)
