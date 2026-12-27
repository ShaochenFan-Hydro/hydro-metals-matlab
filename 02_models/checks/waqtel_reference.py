"""Re-read TELEMAC's binary reference results. No TELEMAC executable invoked.
The two limiting cases have analytical solutions only for the stated uniform 1-m lake.
"""
from pathlib import Path
from zipfile import ZipFile
from math import exp, fsum
from io import BytesIO
from struct import unpack
import csv

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "checks" / "results"
INPUT = ROOT / "TELEMAC" / "waq2d_micropol.zip"


def last_frame(data):
    # Minimal reader for the supplied big-endian, single-precision SERAFIN files.
    f = BytesIO(data)

    def block():
        n, = unpack(">i", f.read(4))
        payload = f.read(n)
        if n != unpack(">i", f.read(4))[0]:
            raise ValueError("Broken Fortran record")
        return payload

    if block()[72:].strip() != b"SERAFIN":
        raise ValueError("Unexpected format")
    nvar = sum(unpack(">ii", block()))
    labels = [block()[:16].decode("ascii").strip() for _ in range(nvar)]
    if unpack(">10i", block())[-1]:
        block()
    _, nodes, _, _ = unpack(">4i", block())
    for _ in range(4):  # connectivity, boundary numbering, x, y
        block()
    frames = 0
    while f.tell() < len(data):
        t, = unpack(">f", block())
        fields = {name: unpack(f">{nodes}f", block()) for name in labels}
        frames += 1
    return t, fields, frames


def main():
    rows = []
    with ZipFile(INPUT) as z:
        for case in ("sed", "sorp", "sed_sorp"):
            filename = "f2d_waq2d_micropol_" + case + ".slf"
            key = next(k for k in z.namelist() if k.endswith("/" + filename))
            t, fields, frames = last_frame(z.read(key))
            h, ss, sf, c, css, csf = [fields[name] for name in (
                "WATER DEPTH", "SUSPENDED LOAD", "BED SEDIMENTS",
                "MICRO POLLUTANT", "ABS. SUSP. LOAD.", "ABSORB. BED SED.")]
            if max(abs(v - 1) for v in h) > 1e-5:
                raise ValueError("Expected uniform 1 m case")
            # H=1 m. No erosion, no external sources, initial SS=1.
            # 'sed' has no pollutant. The other two have a unit initial inventory.
            sediment_error = max(abs(a*b + d - 1) for a, b, d in zip(h, ss, sf))
            inventory = 0 if case == "sed" else 1
            metal_error = max(abs(a*(b+d) + e - inventory) for a, b, d, e in zip(h, c, css, csf))
            exact, deviation = "", ""
            if case == "sed":
                exact = exp(-4e-7*t)
                deviation = max(abs(v - exact) for v in ss)
            if case == "sorp":
                exact = 0.5 + 0.5*exp(-5e-7*t)
                deviation = max(abs(v - exact) for v in c)
            row = dict(case=case, t_seconds=t, saved_frames=frames, nodes=len(h),
                       max_sediment_error=sediment_error, max_metal_error=metal_error,
                       analytic_SS_or_C=exact, max_abs_analytic_error=deviation)
            for name, vals in zip(("SS", "SF", "C", "CSS", "CSF"), (ss, sf, c, css, csf)):
                row["node_mean_" + name] = fsum(vals)/len(vals)
            rows.append(row)
            print(row)
    if any(max(r["max_sediment_error"], r["max_metal_error"]) > 1e-5 or
           (r["max_abs_analytic_error"] or 0) > 1e-3 for r in rows):
        raise ValueError("Reference exceeds the analysis tolerances")
    OUT.mkdir(exist_ok=True)
    with (OUT / "waqtel_reference.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
