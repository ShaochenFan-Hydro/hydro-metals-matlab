"""Clark Fork paired errors. Python 3.10+, standard library, no network or refitting."""
import argparse
import csv
import math
from collections import defaultdict
from datetime import date
from itertools import product
from pathlib import Path
from statistics import mean, median

OUT = Path(__file__).resolve().parent
SENSORS = OUT.parents[1] / "10_pilot" / "sensors"
STATIONS = ("Deer Lodge", "Garrison")
YEARS = (2022, 2023, 2024)
METHODS = ("refit", "published")
# Ellison et al. (2023), Tables 8 and 9. Used only to check existing predictions.
REFERENCE = {
    "Deer Lodge": {"SSC": (1.277, .764, 1.035), "T": (1.877, .810, 1.062)},
    "Garrison": {"SSC": (1.111, .816, 1.013), "T": (1.039, 1.030, 1.013)},
}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(name, rows):
    with (OUT / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def group(rows, field):
    blocks = defaultdict(list)
    for r in rows:
        blocks[r[field]].append(r)
    return blocks


def average(rows, field):
    return mean(r[field] for r in rows)


def typical(rows, field):
    return median(float(r[field]) for r in rows) if rows else None


def keyed(rows):
    by_id = {(r["site"], r["id"]): r for r in rows}
    assert len(rows) == len(by_id)
    return by_id


def load_samples(folder):
    obs = [r for r in read(folder / "paired.csv")
           if r["name"] in STATIONS and 2021 <= int(r["wy"]) <= 2024]
    predictions = [r for r in read(folder / "predictions.csv")
                   if r["clock"] == "nearest" and r["family"] == "sensor" and r["target"] == "U"]
    available = keyed([r for r in obs if r["Q"] and r["T"]])
    forecasts = keyed(predictions)
    assert len(keyed(obs)) == 58 and len(available) == 35 and available.keys() == forecasts.keys()
    coverage = []
    for station, yr in product(STATIONS, (2021, *YEARS)):
        rows = [r for r in obs if r["name"] == station and int(r["wy"]) == yr]
        kept = [r for r in rows if (r["site"], r["id"]) in available]
        missing = [r for r in rows if (r["site"], r["id"]) not in available]
        coverage.append(dict(station=station, wy=yr, n_U_F_SSC=len(rows), matched=len(kept),
                             missing_Q=sum(not r["Q"] for r in rows), missing_T=sum(not r["T"] for r in rows),
                             median_U_kept=typical(kept,"U"), median_U_missing=typical(missing,"U")))
    # Round starts follow gaps of more than one day. Never join across water years.
    rounds = {}
    previous = None
    for stamp in sorted({r["date"] for r in predictions}):
        d = date.fromisoformat(stamp)
        wy = d.year + int(d.month >= 10)
        if previous is None or (d - previous).days > 1 or wy != last_wy:
            start = stamp
        rounds[stamp] = start
        last_wy, previous = wy, d
    assert len(rounds) == 21 and len(set(rounds.values())) == 20
    errors = []
    for k, r in forecasts.items():
        a = available[k]
        stamp = date.fromisoformat(a["date"])
        assert all(a[f] == r[f] for f in ("date","time","name","wy"))
        assert all(math.isclose(float(a[f]), float(r[f])) for f in ("Q","SSC","T"))
        assert stamp.year + int(stamp.month >= 10) == int(r["wy"]) in YEARS
        assert abs(float(a["T_offset_min"])) <= 7.5 and abs(float(a["Q_offset_min"])) <= 7.5
        u = float(a["U"])
        assert math.isclose(u, float(r["obs"])) and u > 0
        for method in METHODS:
            prefix = "p_" if method == "refit" else "p_published_"
            item = dict(method=method, station=a["name"], site=a["site"], wy=int(a["wy"]),
                        date=a["date"], time=a["time"], round_start=rounds[a["date"]], id=a["id"],
                        U=u, SSC=float(a["SSC"]), T=float(a["T"]))
            for term in ("SSC", "T"):
                pred = float(r[prefix + term])
                assert math.isfinite(pred) and pred > 0
                if method == "published":
                    b0, b1, bcf = REFERENCE[a["name"]][term]
                    assert math.isclose(pred, math.exp(b0) * item[term]**b1 * bcf, rel_tol=1e-10)
                item["pred_" + term] = pred
                item["ae_" + term] = abs(pred - u)
                item["ale_" + term] = abs(math.log(pred / u))
            item["d"] = item["ae_T"] - item["ae_SSC"]
            item["dlog"] = item["ale_T"] - item["ale_SSC"]
            errors.append(item)
    return coverage, errors


def summaries(errors):
    scores, drops = [], []
    for method, station in product(METHODS, (*STATIONS, "both")):
        full = [r for r in errors if r["method"] == method and station in (r["station"],"both")]
        for yr in (*YEARS, "all"):
            rows = [r for r in full if yr in (r["wy"],"all")]
            key = dict(method=method, station=station, wy=yr, n=len(rows))
            score = dict(**key, dates=len(group(rows,"date")), rounds=len(group(rows,"round_start")),
                         MAE_SSC=average(rows,"ae_SSC"), MAE_T=average(rows,"ae_T"),
                         MALE_SSC=average(rows,"ale_SSC"), MALE_T=average(rows,"ale_T"))
            for metric in ("d","dlog"):
                delta = [r[metric] for r in rows]
                score[metric] = mean(delta)
                score[metric+"_median"] = median(delta)
                score[metric+"_wins"] = sum(x > 0 for x in delta)
                score[metric+"_net_share"] = sum(delta) / sum(r[metric] for r in full)
                for unit in ("id","date","round_start","wy"):
                    blocks = group(rows,unit)
                    if len(blocks) < 2:
                        continue
                    changes = []
                    for value, block in sorted(blocks.items()):
                        retained = [r for r in rows if r[unit] != value]
                        after = average(retained,metric)
                        changes.append(dict(**key,metric=metric,unit=unit,omitted=value,
                                            omitted_dates="|".join(sorted(group(block,"date"))),
                                            removed_n=len(block),before=mean(delta),after=after,
                                            abs_shift=abs(after-mean(delta)), sign_flip=after*mean(delta)<0))
                    max_shift = max(c["abs_shift"] for c in changes)
                    for c in changes:
                        c["most_influential"] = c["abs_shift"] == max_shift
                    drops.extend(changes)
            scores.append(score)
    return scores, drops


def weighted(rows, fields, metric):
    """Each level is averaged inside its parent. Empty cells are never imputed."""
    if not fields:
        return average(rows,metric)
    return mean(weighted(sub,fields[1:],metric) for sub in group(rows,fields[0]).values())


def balance(errors):
    balances, resamples = [], []
    schemes = {"sample":(), "station":("station",), "year":("wy",),
               "station_year":("station","wy"), "date":("date",), "round":("round_start",),
               "year_round":("wy","round_start")}
    for method, station in product(METHODS, (*STATIONS,"both")):
        data = [r for r in errors if r["method"] == method and station in (r["station"],"both")]
        for scheme, fields in schemes.items():
            if station != "both" and scheme not in ("sample","year"):
                continue
            row = dict(method=method, station=station, scheme=scheme, n=len(data))
            for metric in ("ae_SSC","ae_T","ale_SSC","ale_T","d","dlog"):
                row[metric] = weighted(data,fields,metric)
            balances.append(row)
        # One draw selects a whole water year at both sites. Repeated draws count repeatedly.
        yearly = group(data,"wy")
        assert set(yearly) == set(YEARS)
        for draw in product(YEARS,repeat=len(YEARS)):
            row = dict(method=method,station=station,years="|".join(map(str,draw)),
                       distinct_years=len(set(draw)), n=sum(len(yearly[y]) for y in draw))
            for metric in ("d","dlog"):
                row[metric+"_station_year"] = mean(weighted(yearly[y],("station",),metric) for y in draw)
                row[metric+"_sample"] = mean(r[metric] for y in draw for r in yearly[y])
            resamples.append(row)
    return balances, resamples


def main(folder):
    coverage, errors = load_samples(folder)
    scores, drops = summaries(errors)
    balances, resamples = balance(errors)
    for row in scores:
        assert math.isclose(row["MAE_T"]-row["MAE_SSC"],row["d"],abs_tol=1e-10)
        assert math.isclose(row["MALE_T"]-row["MALE_SSC"],row["dlog"],abs_tol=1e-10)
    for row in balances:
        if row["scheme"] != "station_year":
            continue
        draws = [r for r in resamples if r["method"] == row["method"] and r["station"] == row["station"]]
        assert len(draws) == 27
        for metric in ("d","dlog"):
            assert math.isclose(average(draws,metric+"_station_year"),row[metric],abs_tol=1e-10)
    assert len({r["id"] for r in errors}) == 35
    for name, rows in [("coverage",coverage),("paired_errors",errors),("summary",scores),
                       ("deletions",drops),("balance",balances),("year_draws",resamples)]:
        save(name,rows)
    for row in scores:
        print(row["method"],row["station"],row["wy"],row["n"],
              *(round(row[f],5) for f in ("MAE_SSC","MAE_T","d","dlog","d_wins","dlog_wins","d_net_share")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir",type=Path,default=SENSORS,help="Folder with paired.csv and predictions.csv")
    main(parser.parse_args().input_dir)
