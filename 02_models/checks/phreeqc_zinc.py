"""Adapt USGS example 8 to IPhreeqc, compare with release ex8.sel and check Zn balance."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "checks" / "results"
SOURCE = ROOT / "PHREEQC" / "phreeqc3-v3.8.6.zip"
WHEEL = ROOT / "PHREEQC" / "phreeqc-1.1.1-cp310-cp310-win_amd64.whl"


def lock(path):
    records = json.loads((ROOT / "sources.lock.json").read_text())
    record = next(row for row in records if row["path"] == path.relative_to(ROOT).as_posix())
    if hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
        raise ValueError(f"Unexpected hash for {path}")


def setup():
    # Extract the pinned wheel only for the child process. No permanent Python installation.
    if sys.platform != "win32" or sys.version_info[:2] != (3, 10) or sys.maxsize < 2**32:
        raise SystemExit("Use CPython 3.10 x64 on Windows or install phreeqc==1.1.1 and pass --installed")
    lock(WHEEL)
    with tempfile.TemporaryDirectory(dir=ROOT / "checks") as td:
        with ZipFile(WHEEL) as z:
            z.extractall(td)
        subprocess.run([sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--local", td],
                       check=True, cwd=td)


def solution(example, soln, ph):
    # Reuse the released constants, solution and site inventory, without generating include files.
    surface = example[:example.index("SOLUTION 1")]
    conditions = example.split("SOLUTION " + str(soln) + "\n", 1)[1].split("SELECTED_OUTPUT", 1)[0]
    return surface + f"""SOLUTION {soln}
{conditions}
END
PHASES
 Fix_H+
 H+ = H+
 log_k 0.0
END
SELECTED_OUTPUT
 -reset false
 -high_precision true
 -pH true
 -water true
 -totals Zn
 -molalities Zn+2 Hfo_wOZn+ Hfo_sOZn+
 -charge_balance true
USE solution {soln}
USE surface 1
EQUILIBRIUM_PHASES 1
 Fix_H+ {-ph:.2f} NaOH 10.0
END
"""


def run():
    from phreeqc import Phreeqc
    lock(SOURCE)
    with ZipFile(SOURCE) as z:
        def read(member):
            return z.read(z.namelist()[0] + member).decode("latin1").replace("\r\n", "\n")
        example = read("examples/ex8")
        database = read("database/phreeqc.dat")
        reference = [line.split() for line in read("examples/ex8.sel").strip().splitlines()]
    columns = reference.pop(0)
    if len(reference) != 26:
        raise RuntimeError("Wrong number of release reference rows")
    rows = []
    for values in reference:
        ref = dict(zip(columns, values))
        soln, ph = int(ref["soln"]), float(ref["pH"])
        initial = {1: 1e-7, 2: 1e-4}[soln]  # mol for 1 kg initial water
        model = Phreeqc()
        version = model.GetVersionString()
        if not version.startswith("3.8.6-17100"):
            raise RuntimeError(version)
        if model.LoadDatabaseString(database) or model.RunString(solution(example, soln, ph)):
            raise RuntimeError(model.GetErrorString())
        if model.GetWarningString().strip():
            raise RuntimeError(model.GetWarningString())
        raw = model.GetSelectedOutput()
        if len(raw["pH"]) != 1 or abs(raw["pH"][0] - ph) > 1e-7:
            raise ValueError("Unexpected pH")
        free, weak, strong = [raw[k + "(mol/kgw)"][0] for k in ("m_Zn+2", "m_Hfo_wOZn+", "m_Hfo_sOZn+")]
        water_kg, dissolved = raw["mass_H2O"][0], raw["Zn(mol/kgw)"][0]
        rho = (weak + strong) * water_kg / initial
        residual = abs((weak + strong + dissolved) * water_kg / initial - 1)
        max_error = max(abs(v / float(ref[k]) - 1) for k, v in zip(
            ("m_Zn+2", "m_Hfo_wOZn+", "m_Hfo_sOZn+"), (free, weak, strong)))
        rows.append(dict(solution=soln, pH=ph, Zn_initial_mol=initial, water_kg=water_kg,
                         Zn_aqueous_mol_kgw=dissolved, Zn_free_ion_mol_kgw=free,
                         Zn_weak_sites_mol_kgw=weak, Zn_strong_sites_mol_kgw=strong,
                         sorbed_fraction=rho, abs_relative_balance_error=residual,
                         max_relative_species_error_vs_ex8_sel=max_error,
                         charge_balance_eq=raw["charge(eq)"][0]))
    balance = max(r["abs_relative_balance_error"] for r in rows)
    max_diff = max(r["max_relative_species_error_vs_ex8_sel"] for r in rows)
    summary = {"engine": version, "reference": "phreeqc3 v3.8.6 examples/ex8.sel",
               "n_conditions": len(rows), "n_species_comparisons": 3 * len(rows),
               "max_relative_reference_error": max_diff, "max_relative_mass_error": balance}
    print(summary)
    if balance > 1e-7 or max_diff > 1e-4:
        raise ValueError("Failed comparison to published distribution or mass test")
    OUT.mkdir(exist_ok=True)
    with (OUT / "phreeqc_zinc.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (OUT / "phreeqc_check.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--local"]:
        sys.path.insert(0, sys.argv[2])
        run()
    elif sys.argv[1:] == ["--installed"]:
        run()
    else:
        setup()
