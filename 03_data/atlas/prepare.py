"""Reconstruct Hong Kong EPD and Pearl River Estuary observations offline (stdlib)."""
import csv
import hashlib
from collections import defaultdict
from datetime import date, timedelta
import json
from math import radians, sin, cos, asin, sqrt
from html.parser import HTMLParser
from math import isfinite
from pathlib import Path
from statistics import median

BASE = Path(__file__).resolve().parent
RAW = BASE / "raw"
OUT = BASE / "processed"
YEARS = range(2010, 2026)
METALS = dict(cu="Copper", zn="Zinc", pb="Lead", cd="Cadmium",
              ni="Nickel", cr="Chromium", hg="Mercury")
COLS = {"q_m3s": "Flow (m³/s)", "ss_mgL": "Suspended solids (mg/L)",
        **{k+"_ugL": v+" (μg/L)" for k, v in METALS.items()},
        "ph": "pH", "salinity_psu": "Salinity (psu)", "turbidity_ntu": "Turbidity (NTU)",
        "toc_mgL": "Total Organic Carbon (mg/L)"}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def write_csv(name, rows):
    rows = list(rows)
    with (OUT / name).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def value(s):
    s = s.strip()
    if s in ("", "null"):
        return None, None
    x = float(s[1:] if s.startswith("<") else s)
    if not isfinite(x) or x < 0:
        raise ValueError(s)
    return (None, x) if s.startswith("<") else (x, None)


def river():
    rows, keys = [], set()
    stations, years = defaultdict(list), defaultdict(list)
    for year in YEARS:
        for r in read_csv(RAW / f"river-{year}.csv"):
            key = (r["Station"], r["Dates"], r["Sample No"])
            assert key not in keys and date.fromisoformat(key[1]).year == year
            keys.add(key)
            row = dict(station=key[0], river=r["River"], date=key[1],
                       zone=r["Water Control Zone"], sample_id=key[2])
            row["flag_negative_turbidity"] = int(float(r[COLS["turbidity_ntu"]]) < 0)
            for k, col in COLS.items():
                if k == "turbidity_ntu" and row["flag_negative_turbidity"]:
                    row[k], row[k + "_lt"] = None, None
                else:
                    row[k], row[k + "_lt"] = value(r[col])
            rows.append(row)
            stations[key[0]].append(row)
            years[year].append(row)
    rows.sort(key=lambda r: (r["station"], r["date"], r["sample_id"]))
    write_csv("hk_river.csv", rows)

    def stats(group, items):
        pos = [r for r in items if (r["q_m3s"] or 0) > 0]
        paired = [r for r in pos if (r["ss_mgL"] or 0) > 0]
        for m in METALS:
            k = m + "_ugL"
            detected = sum(r[k] is not None for r in items)
            limited = sum(r[k + "_lt"] is not None for r in items)
            exact = [r for r in paired if (r[k] or 0) > 0]
            yield dict(group=group, river=items[0]["river"] if group in stations else "",
                       metal=m, n=len(items), exact=detected, left=limited,
                       missing=len(items)-detected-limited, q_positive=len(pos),
                       q_zero=sum(r["q_m3s"] == 0 for r in items),
                       q_missing=sum(r["q_m3s"] is None for r in items),
                       ss_left=sum(r["ss_mgL_lt"] is not None for r in items),
                       q_ss_positive=len(paired), q_ss_metal_positive=len(exact),
                       q_ss_metal_left=sum(r[k+"_lt"] is not None for r in paired),
                       years_positive=len({r["date"][:4] for r in exact}),
                       first=min((r["date"] for r in exact), default=""),
                       last=max((r["date"] for r in exact), default=""))

    write_csv("hk_summary.csv", stats("all", rows))
    write_csv("hk_by_station.csv", (r for g in sorted(stations) for r in stats(g, stations[g])))
    write_csv("hk_by_year.csv", (r for g in YEARS for r in stats(g, years[g])))
    print(f"EPD river: {len(rows)} station-date-sample keys, {len(stations)} stations")


def marine():
    rows = list(read_csv(RAW / "marine-2024.csv"))
    assert not any(name in col for name in METALS.values() for col in rows[0])
    summary = []
    for depth in ["All"] + sorted({r["Depth"] for r in rows}):
        sub = [r for r in rows if depth == "All" or r["Depth"] == depth]
        d = dict(depth=depth, n=len(sub), stations=len({r["Station"] for r in sub}))
        for k, c in (("ss", "Suspended Solids (mg/L)"), ("salinity", "Salinity (psu)"),
                     ("turbidity", "Turbidity (NTU)")):
            d[k+"_exact"] = sum(value(r[c])[0] is not None for r in sub)
            d[k+"_left"] = sum(value(r[c])[1] is not None for r in sub)
        summary.append(d)
    write_csv("hk_marine_summary.csv", summary)


def rainfall():
    # HKO 2017 Summary of Meteorological Observations, Appendix A, DMS.
    gauges = {"TKL": ((22,31,43),(114,9,24)), "SEK": ((22,26,10),(114,5,5)),
              "SHA": ((22,24,9),(114,12,36))}
    link = {"GR1":"TKL", "KT1":"SEK", "TR19":"SHA"}
    def dec(d,m,s):
        return d + m/60 + s/3600
    def km(a,b):
        lat1,lon1,lat2,lon2 = map(radians, (*a,*b))
        u = sin((lat1-lat2)/2)**2 + cos(lat1)*cos(lat2)*sin((lon1-lon2)/2)**2
        return round(12742*asin(sqrt(u)), 3)
    geo = json.loads((RAW/"river-stations.json").read_bytes())
    assert geo["spatialReference"]["wkid"] == 4326 and not geo.get("exceededTransferLimit")
    pos, station_table = {}, []
    for feature in geo["features"]:
        a = feature["attributes"]
        name = a["A_Station"]
        assert name not in pos
        pos[name] = float(a["Latitude"]), float(a["Longitude"])
        station_table.append(dict(station=name, river=a["B_River_Eng"], river_zh=a["B_River_Cs"],
                                  lat_N=a["Latitude"], lon_E=a["Longitude"]))
    write_csv("hk_stations.csv", sorted(station_table, key=lambda r:r["station"]))
    rain, daily, pairs = {}, [], []
    for gauge in gauges:
        with (RAW/f"rain-{gauge}.csv").open(encoding="utf-8-sig",newline="") as f:
            for rec in csv.reader(f):
                if len(rec) != 5 or not rec[0].isdigit():
                    continue
                t = date(*map(int,rec[:3]))
                if not date(2009,12,25) <= t <= date(2025,12,31):
                    continue
                assert (gauge,t) not in rain and rec[4] in ("C","#","")
                val = float(rec[3]) if rec[4] == "C" and rec[3] != "***" else None
                rain[gauge,t] = val
                daily.append(dict(gauge=gauge,date=t.isoformat(),mm=val,flag=rec[4]))
    write_csv("hk_rain_daily.csv", daily)
    for row in read_csv(OUT/"hk_river.csv"):
        station = row["station"]
        if station not in link:
            continue
        g = link[station]
        t = date.fromisoformat(row["date"])
        r = dict(station=station,date=row["date"],sample_id=row["sample_id"],gauge=g,
                 distance_km=km(pos[station], [dec(*v) for v in gauges[g]]))
        for n in (1,3,7):
            x = [rain.get((g,t-timedelta(days=i))) for i in range(1,n+1)]
            r[f"rain_{n}d_mm"] = None if None in x else round(sum(x),3)
        pairs.append(r)
    write_csv("hk_rain_pairs.csv", pairs)


class Tables(HTMLParser):
    """Extract body cells, including empty cells in the archived Frontiers tables."""
    def __init__(self):
        super().__init__()
        self.tables, self.body, self.cell = [], False, False

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append([])
        elif tag == "tbody":
            self.body = True
        elif tag == "tr" and self.body:
            self.tables[-1].append([])
        elif tag == "td" and self.body:
            self.cell, self.parts = True, []

    def handle_data(self, s):
        if self.cell:
            self.parts.append(s)

    def handle_endtag(self, tag):
        if tag == "td" and self.cell:
            self.tables[-1][-1].append("".join(self.parts).strip())
            self.cell = False
        elif tag == "tbody":
            self.body = False


def pearl():
    parser = Tables()
    parser.feed((RAW / "fmars.2021.689890.full").read_text(encoding="utf-8"))
    a, b = parser.tables[0], parser.tables[2]
    assert len(a) == len(b) == 24 and a[0][1] == b[0][1] == "L1"
    rows = []
    for i, (h, z) in enumerate(zip(a, b)):
        assert len(h) == 11 and len(z) == 10
        for cells, prev, n in [(h, a[i-1], 4), (z, b[i-1], 2)]:
            for j in range(n):
                if not cells[j] and i > 0:
                    cells[j] = prev[j]
        assert h[:2] == z[:2] and h[4] == z[2] and h[4] in ("Surface", "Bottom")
        r = dict(location=h[0], station=h[1], layer=h[4], lon_E=h[2], lat_N=h[3],
                 salinity_psu=h[5], ph=h[6], ss_mgL=h[7],
                 flag_HE_HM_surface=int(h[1] in {"HE", "HM"} and h[4] == "Surface"))
        for m, j in (("cu", 3), ("cd", 5), ("pb", 7)):
            r[m+"_d_ugL"] = z[j]
            r[m+"_reactive_ugg"] = None if z[j+1] == "NA" else z[j+1]
            ratio, concentration = None, None
            if z[j+1] != "NA":
                ratio = round(1000*float(z[j+1])/float(z[j]), 6)
                concentration = round(float(z[j+1])*float(h[7])/1000, 8)
            r[m+"_Rreact_Lkg"] = ratio
            r[m+"_reactive_ugL"] = concentration
        rows.append(r)
    assert len({(r["station"],r["layer"]) for r in rows}) == 24
    assert {r["station"] for r in rows if r["cu_reactive_ugg"] is None} == {"HM","MD","L3","L4"}
    write_csv("pearl_2017.csv", rows)
    summaries = []
    for exclude in (False, True):
        for m in ["cu","cd","pb"]:
            sub = [r for r in rows if not (exclude and r["flag_HE_HM_surface"])]
            k = m+"_Rreact_Lkg"
            x = [r[k] for r in sub if r[k] is not None]
            summaries.append(dict(metal=m, exclude_HE_HM_surface=int(exclude), n_diss=len(sub),
                                  n_paired=len(x), min_R=min(x), median_R=median(x), max_R=max(x)))
    write_csv("pearl_ratios.csv", summaries)
    print("Pearl River Estuary: 24 station-layer keys, 20 paired observations per element")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for row in read_csv(BASE/"sources.csv"):
        f = RAW / row["file"]
        if hashlib.sha256(f.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"Unexpected raw file hash: {f}")
    river()
    marine()
    rainfall()
    pearl()
