"""May 2020 discharge, two deposition rules and one hypothetical 1 kg Cu input."""
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "04_code"))
import transport

OLD = transport.exchange
U_CRIT = .78


def stop_above_threshold(c, bed, dt, u, h, ws, kr, kd, koff):
    # Identical sediment and metal update, except for this settling switch.
    OLD(c, bed, dt, u, h, 0. if u > U_CRIT else ws, kr, kd, koff)


def main():
    data = pd.read_csv(HERE.parent / "sensors/may2020.csv", parse_dates=["utc", "local"])
    times = pd.date_range("2020-05-18", periods=480, freq="15min")
    assert data.local.tolist() == times.tolist() and data.zone.eq("MDT").all()
    assert data.utc.sub(data.local).eq(pd.Timedelta(hours=6)).all()
    q = data.Q.to_numpy()
    assert np.isfinite(q).all() and q.min() > 0
    summary, diff, history = [], [], []
    for n in (40, 80, 160, 320, 640):
        base, z = transport.simulate(q, "legacy", n=n)
        # Substitute the exchange function in this process only, restoring it on exit.
        with patch.object(transport, "exchange", stop_above_threshold):
            test, v = transport.simulate(q, "stop_high", n=n)
        assert transport.exchange is OLD
        high = q/base["area"] > U_CRIT
        np.testing.assert_array_equal(z.input_kg, v.input_kg)
        if base["above_threshold_h"] != high.sum()/4 or not high.any():
            raise ValueError("Check velocity threshold against the frozen discharge window")
        first = int(np.flatnonzero(high)[0])
        np.testing.assert_array_equal(z.iloc[:first, 1:], v.iloc[:first, 1:])
        for row, series in ((base, z), (test, v)):
            assert row["stability"] <= .75 and row["max_abs_err_kg"] < 1e-10
            row["input_kg"] = series.input_kg.iat[-1]
            row["export_before_first_high_kg"] = series.output_kg.iat[first-1]
            row["export_from_first_high_kg"] = row["exported"]-row["export_before_first_high_kg"]
            row["peak_from_first_high_ug_L"] = series.out_ugL.iloc[first:].max()
            row["threshold_Q_m3_s"] = U_CRIT*row["area"]
            row["high_ws_m_s"] = row["ws"] if row is base else 0.
            row["max_relative_sed_error"] = row["max_abs_sederr_kg"]/(
                row["sed_input_kg"] + .04*21000*row["area"])
            summary.append(row)
            series.insert(0, "n", n)
            series.insert(1, "local_end_MDT", times+pd.Timedelta(minutes=15))
            series.insert(2, "above_threshold", high)
            if n == 640:
                history.append(series)
        diff.append(dict(n=n, dt_s=base["dt"], delta_export_kg=test["exported"]-base["exported"],
                         delta_bed_kg=test["bed"]-base["bed"],
                         delta_water_kg=test["water"]-base["water"]))
    compare = pd.DataFrame(diff)
    compare["change_vs_coarser_kg"] = compare.delta_export_kg.diff()
    compare["deviation_from_finest_kg"] = compare.delta_export_kg-compare.delta_export_kg.iat[-1]
    np.testing.assert_allclose(compare[["delta_export_kg", "delta_bed_kg", "delta_water_kg"]].sum(axis=1),
                               0., rtol=0., atol=1e-10)
    result = pd.DataFrame(summary)
    for filename, frame in (("summary", result), ("grid", compare),
                            ("series_n640", pd.concat(history, ignore_index=True))):
        frame.to_csv(HERE / (filename+".csv"), index=False, float_format="%.15g")
    print("First high interval, local MDT", times[first], "maximum Q", q.max())
    print(compare.to_string(index=False))
    print(result.iloc[-2:].T.to_string())
    print("Max mass errors", result[["max_abs_err_kg", "max_relative_sed_error"]].max().to_dict())


if __name__ == "__main__":
    main()
