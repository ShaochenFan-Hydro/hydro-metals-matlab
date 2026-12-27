"""Shift the Cu and suspended-sediment pulse together. Run after run.py."""
import numpy as np
import pandas as pd
from run import HERE, U_CRIT, OLD, stop_above_threshold, transport


def simulate(qvec, n, start, rule, *, extra_rate=None):
    update = {"legacy": OLD, "stop_high": stop_above_threshold}[rule]
    area, disp, h = 36., 25., 1.2
    dx = 21000/n
    vol = area*dx
    sub = int(np.ceil(900*(max(qvec)/area/dx+2*disp/dx**2)/.75))
    dt = 900/sub
    c, bed = np.zeros((3,n)), np.zeros((2,n))
    c[0] = .04
    initial = c[0].sum()*vol
    input_cu = out = sed_in = sed_out = extra = 0.
    history = []
    for j, q in enumerate(qvec):
        on = start <= j/4 < start+12
        rate = 1/(12*3600) if on else 0.
        added = (.08 if extra_rate is None else extra_rate/q) if on else 0.
        inlet = np.array([.04+added, .3*rate/q, .7*rate/q])
        flow = np.zeros(3)
        for _ in range(sub):
            flow += transport.advance(c, inlet, q, area, dx, dt, disp)
            update(c, bed, dt, q/area, h, 2e-5, 2e-5, 150., 5e-5)
        assert min(c.min(), bed.min()) >= -1e-15
        input_cu += 900*rate
        out += flow[1]+flow[2]
        sed_in += inlet[0]*q*900
        extra += added*q*900
        sed_out += flow[0]
        water, bottom = c[1:].sum()*vol, bed[1].sum()*vol
        history.append(dict(n=n, case=rule, start_h=start, end_h=(j+1)/4,
                            input_kg=input_cu, output_kg=out, bed_kg=bottom, water_kg=water,
                            budget_error_kg=input_cu-out-bottom-water,
                            sed_error_kg=initial+sed_in-sed_out-vol*(c[0]+bed[0]).sum()))
    z = pd.DataFrame(history)
    assert abs(input_cu-1) < 1e-12 and z.budget_error_kg.abs().max() < 1e-10
    assert z.sed_error_kg.abs().max()/(initial+sed_in) < 1e-10
    # A common endpoint 38 h after pulse end, alongside the fixed calendar endpoint.
    matched = z[z.end_h.eq(start+12+38)].iloc[0]
    result = dict(n=n, dt_s=dt, start_h=start, end_pulse_h=start+12, case=rule,
                  post_pulse_h=len(qvec)/4-start-12, total_sed_in_kg=sed_in,
                  extra_sed_in_kg=extra, input_kg=input_cu, output_kg=out, bed_kg=bottom,
                  water_kg=water, output_at_38h_after_kg=matched.output_kg,
                  bed_at_38h_after_kg=matched.bed_kg, water_at_38h_after_kg=matched.water_kg,
                  max_abs_err_kg=z.budget_error_kg.abs().max(),
                  max_relative_sed_error=z.sed_error_kg.abs().max()/(initial+sed_in))
    return result, z


def main():
    obs = pd.read_csv(HERE.parent / "sensors/may2020.csv", parse_dates=["local"])
    assert obs.local.tolist() == pd.date_range("2020-05-18", periods=480, freq="15min").tolist()
    q = obs.Q.to_numpy()
    assert np.isfinite(q).all() and q.min() > 0
    assert np.flatnonzero(q/36>U_CRIT)[0] == 70*4 and (q[70*4:82*4]/36>U_CRIT).all()
    reference = pd.read_csv(HERE/"series_n640.csv")
    columns = ["end_h", "input_kg", "output_kg", "water_kg", "bed_kg"]
    rows, histories = [], []
    for n, start in [(640,24), (320,70), (640,70)]:
        for rule in ["legacy", "stop_high"]:
            result, series = simulate(q,n,start,rule)
            if start == 24:
                prior = reference.loc[reference.case.eq(rule), columns].to_numpy()
                np.testing.assert_allclose(series[columns].to_numpy(), prior, atol=1e-13, rtol=0.)
            rows.append(result)
            histories.append(series)
    frame = pd.DataFrame(rows)
    frame.to_csv(HERE/"timing.csv", index=False, float_format="%.15g")
    pd.concat(histories).to_csv(HERE/"timing_series.csv", index=False, float_format="%.15g")
    print(frame.to_string(index=False))


if __name__ == "__main__":
    main()
