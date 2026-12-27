"""Run a shortened official SWAT+ HRU example and extract daily runoff and sediment for HRU 1."""
from pathlib import Path
from zipfile import ZipFile
import tempfile
import subprocess
import hashlib
import datetime as dt
import sys
import csv
import json
import re

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "checks" / "results"
BIN = ROOT / "SWATplus" / "swatplus-62.0.1-gnu-win_amd64-Rel.zip"
SRC = ROOT / "SWATplus" / "swatplus-62.0.1.zip"


def prepare(folder):
    for path in (BIN, SRC):
        records = json.loads((ROOT / "sources.lock.json").read_text())
        record = next(rec for rec in records if rec["path"] == path.relative_to(ROOT).as_posix())
        if hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError(f"File integrity check failed: {path.name}")
    with ZipFile(BIN) as z:
        exe = folder / (BIN.stem + ".exe")
        exe.write_bytes(z.read(exe.name))
    with ZipFile(SRC) as z:
        for member in z.namelist():
            if "/refdata/Ames_sub1/" not in member or member.endswith("/"):
                continue
            name = member.split("/refdata/Ames_sub1/")[1]
            if "/" in name or name.endswith((".txt", ".out", ".fin")) or name.startswith("fort."):
                continue
            data = z.read(member)
            if name in ("time.sim", "print.prt"):
                data = data.replace(b"2020", b"1979")
            if name == "print.prt":
                data = re.sub(rb"(hru_ls +)n", rb"\1y", data)
                # Suppress the unrelated carbon, nitrogen and plant output tables.
                data = re.sub(rb"(?m)^(hru_(?:cb(?:_vars)?|nb|pw)) +[^\r\n]+",
                              rb"\1               n             n             n             n", data)
            (folder / name).write_bytes(data)
    return exe


def records(path):
    with path.open(encoding="ascii", errors="replace") as f:
        next(f)
        names = next(f).split()
        print(path.name, names)
        next(f)
        rows = []
        for line in f:
            d = dict(zip(names, line.split()))
            if d and d["unit"] == "1" and d["yr"] == "1979":
                rows.append(d)
    if len(rows) != 365:
        raise ValueError(f"Incomplete 1979 series: {len(rows)}")
    return rows


def main():
    if sys.platform != "win32" or sys.maxsize < 2**32:
        raise SystemExit("The pinned SWAT+ release executable requires 64-bit Windows.")
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT / "checks") as td:
        folder = Path(td).resolve()
        exe = prepare(folder)
        proc = subprocess.run([str(exe)], cwd=folder, input=b"\n", timeout=240,
                              capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        text = (proc.stdout + proc.stderr).decode("ascii", errors="replace")
        lines = text.replace("\r", "").splitlines()
        print("\n".join(lines[:5] + lines[-6:]))
        if proc.returncode != 0 or not (folder / "success.fin").exists():
            raise RuntimeError(f"SWAT+ failed, code {proc.returncode}. {text[-1200:]}")
        wb = records(folder / "hru_wb_day.txt")
        ls = records(folder / "hru_ls_day.txt")
        rows = []
        for i, (w, s) in enumerate(zip(wb, ls), 1):
            date = dt.date(1979, 1, 1) + dt.timedelta(days=i-1)
            for record in (w, s):
                if [int(record[k]) for k in ("jday", "mon", "day")] != [i, date.month, date.day]:
                    raise ValueError("Water-sediment time alignment failed")
            rows.append(dict(date=date.isoformat(), hru=1, precip_mm=float(w["precip"]),
                             surq_gen_mm=float(w["surq_gen"]), surq_cont_mm=float(w["surq_cont"]),
                             sedyld_t_ha=float(s["sedyld"])))
        summary = {col: sum(r[col] for r in rows) for col in list(rows[0])[2:]}
        print(summary)
        with (OUT / "swat_hru1_1979.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        log = ["\n".join(lines[:9] + ["[...]"] + lines[-10:]), (folder / "success.fin").read_text(errors="replace"),
               json.dumps(summary, indent=2)]
        for f in ("time.sim", "print.prt"):
            log.append((folder / f).read_bytes().decode("ascii").replace("\r", ""))
        (OUT / "swat_run.txt").write_text("\n".join(log).replace("\r", ""), encoding="utf-8")


if __name__ == "__main__":
    main()
