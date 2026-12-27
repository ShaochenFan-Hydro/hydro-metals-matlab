"""Test the local 1-D exchange process in a closed column. No TELEMAC executable needed.

Run from the project root: python -B -X utf8 10_pilot/mechanism/column.py
The five variables are SSC [kg/m3], bed sediment [kg/m2], dissolved and
suspended Cu [mg/m3 = ug/L], and bed Cu [mg/m2]. Depth is fixed in each run.
"""
from pathlib import Path
import sys
import hashlib
import json

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "04_code"), str(ROOT / "02_models/checks")]
from transport import exchange

DEPTHS = (0.5, 1.2, 3.0)
LEVELS = (5, 40, 150)  # initial mg/L
WS, KR, KD, KOFF = 2e-5, 2e-5, 150., 5e-5
U0 = 100.  # ug/L, chosen for convenient percentages
STAGES = ((0, 12), (12, 18), (18, 24))
CASES = ("quiet", "pause", "pulse", "legacy")


def rates(case, start):
    """Effective settling velocity [m/s] and bed return rate [1/s].

    During a pulse the erosion threshold ratio is 2, and the deposition
    threshold is at most the erosion threshold. Otherwise shear is zero.
    """
    if case not in CASES:
        raise ValueError(case)
    if start != 12 or case == "quiet":
        return WS, 0.
    return (WS if case == "legacy" else 0.), (0. if case == "pause" else KR)


def source(y, h, w, r, kd=KD, k=KOFF):
    """Continuous single-site exchange and two bed fluxes, no decay or transport."""
    s, b, d, p, m = y
    f = w*s - r*b   # kg/m2/s, positive toward bed
    g = w*p - r*m   # mg/m2/s, same sign
    j = k*(kd*s*d - p)
    return np.array([-f/h, f, -j, j-g/h, g])


def solve(y, h, w, r, hours, kd=KD, k=KOFF):
    t = 3600*np.arange(4*hours+1)/4
    sol = solve_ivp(lambda _, v: source(v, h, w, r, kd, k), (0., t[-1]), y,
                    method="DOP853", t_eval=t, rtol=1e-11, atol=1e-14)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.y.T


def initial(ssc):
    return np.array([ssc/1000, 0., U0*.3, U0*.7, 0.])


def trajectory(h, ssc, case, dt=None):
    """DOP853 reference, or actual 1-D operator in a single fixed-volume cell."""
    y = initial(ssc)
    if dt is None:
        blocks = [y[None, :]]
        for a, z in STAGES:
            block = solve(blocks[-1][-1], h, *rates(case, a), z-a)
            blocks.append(block[1:])
        return np.vstack(blocks)
    if dt <= 0 or 900 % dt:
        raise ValueError("dt must be a positive integer divisor of 900 seconds")
    # Convert mg to kg and bed masses per area to equivalents per volume.
    c = np.array([[y[0]], [y[2]*1e-6], [y[3]*1e-6]])
    bed = np.array([[y[1]/h], [y[4]*1e-6/h]])
    rows = [y]
    for a, z in STAGES:
        w, r = rates(case, a)
        u = .78*np.sqrt(2) if r else 0.
        for _ in range(4*(z-a)):
            for _ in range(900//dt):
                exchange(c, bed, dt, u, h, w, KR, KD, KOFF)
            rows.append([c[0, 0], bed[0, 0]*h, c[1, 0]*1e6,
                         c[2, 0]*1e6, bed[1, 0]*1e6*h])
    return np.array(rows)


def archive_check():
    """Recheck all three archives when present. Never run an external engine."""
    folder = ROOT / "08_matlab/telemac/telemac-v9.1.2/examples/waqtel/waq2d_micropol"
    hashes = {
        "sed": "5a8765647327a2c5feac5df2a4573e0b3100405e82015075c1587a35ba2b0b94",
        "sorp": "9b27c004cbf642d1c0010ac761f3e9aa147f2d6230729fce0db953a78ab31059",
        "sed_sorp": "100d1cc670887db5f36c6193b18af700b64b381f50f64ed278af854d71d6cc68",
    }
    paths = {case: folder / f"f2d_waq2d_micropol_{case}.slf" for case in hashes}
    missing = [case for case, path in paths.items() if not path.is_file()]
    if missing:
        # Keep the frozen results intact, including the original numerical precision.
        cache = HERE / "archive.csv"
        digest = hashlib.sha256(cache.read_bytes().replace(b"\r\n",b"\n")).hexdigest()
        if digest != "28a7a0b7538f265a89a0c9333fcbaaf258ef5640f07a81463797bf2455b95206":
            raise ValueError("The reference table differs from the archived revision.")
        table = pd.read_csv(cache)
        assert len(table)==15 and table.nodes.eq(159).all() and table.max_abs_error.max()<1e-7
        return table, dict(status="skipped", reason="missing SERAFIN files", missing_cases=missing,
                           table_sha256_lf=digest, table_verified=True, engine_executed=False)
    from waqtel_reference import last_frame
    fields = ("SUSPENDED LOAD", "BED SEDIMENTS", "MICRO POLLUTANT",
              "ABS. SUSP. LOAD.", "ABSORB. BED SED.")
    out = []
    for case, file in paths.items():
        raw = file.read_bytes()
        if hashlib.sha256(raw).hexdigest() != hashes[case]:
            raise ValueError(f"Unexpected v9.1.2 reference file: {file.name}")
        t, data, frames = last_frame(raw)
        h = np.array(data["WATER DEPTH"])
        np.testing.assert_allclose(h, 1., rtol=0., atol=1e-6)
        if t % 3600 or t <= 0 or len(h) != 159:
            raise ValueError("Unexpected reference time or mesh")
        y = np.array([1., 0., float(case == "sorp"), float(case == "sed_sorp"), 0.])
        w = 0. if case == "sorp" else 4e-7
        for _ in range(int(t/3600)):
            y += 3600 * source(y, 1., w, 0., 1., 2.5e-7)
        for i, key in enumerate(fields):
            x = np.asarray(data[key])
            err = np.max(abs(x-y[i]))
            np.testing.assert_allclose(x, y[i], rtol=0., atol=1e-7)
            out.append(dict(case=case, field=key, nodes=len(x), frames=frames,
                            t_s=t, archive_mean=x.mean(), euler=y[i], max_abs_error=err))
    return pd.DataFrame(out), dict(status="passed", frame_sha256=hashes, engine_executed=False)


def exact_checks():
    """Five closed-form solutions, checked at all 15 min output times."""
    t = np.arange(49)*900
    out = []
    for h in DEPTHS:
        s, _, d, p, _ = initial(40)
        a = KD*s
        fall = np.exp(-WS*t/h)
        rise = np.exp(-KR*t)
        lam = WS/h+KR
        both = KR/lam + (1-KR/lam)*np.exp(-lam*t)
        d_t = U0/(1+a) + (d-U0/(1+a))*np.exp(-KOFF*(1+a)*t)
        one = np.ones_like(t, dtype=float)
        # At initial partition equilibrium, p and s settle at the same rate.
        # j stays zero for all t even with the sorption process active.
        for name, w, r, k, exact in (
            ("settling", WS, 0., 0., [s*fall, h*s*(1-fall), d*one, p*fall, h*p*(1-fall)]),
            ("partition", 0., 0., KOFF, [s*one, 0*one, d_t, U0-d_t, 0*one]),
            ("erosion", 0., KR, 0., [s*(1-rise), h*s*rise, d*one, p*(1-rise), h*p*rise]),
            ("equilibrium_settling", WS, 0., KOFF,
             [s*fall, h*s*(1-fall), d*one, a*d*fall, h*a*d*(1-fall)]),
            ("simultaneous_bed_exchange", WS, KR, KOFF,
             [s*both, h*s*(1-both), d*one, a*d*both, h*a*d*(1-both)]),
        ):
            ref = np.array(exact).T
            num = solve(ref[0], h, w, r, 12, k=k)
            cu = ref[0, 2:4].sum()+ref[0, 4]/h
            scale = [s, h*s, cu, cu, h*cu]
            err = np.max(abs((num-ref)/scale))
            if not err < 1e-9:
                raise ArithmeticError((name, h, err))
            out.append(dict(check=name, depth_m=h, n_times=len(t), max_scaled_error=err))
    return pd.DataFrame(out)


def cases():
    rows, checks = [], []
    for h in DEPTHS:
        for ssc in LEVELS:
            for case in CASES:
                y = trajectory(h, ssc, case)
                s, b, d, p, m = y.T
                sed_err = abs((h*s+b)/(h*s[0])-1)
                cu_err = abs((h*(d+p)+m)/(h*U0)-1)
                if y.min() < -1e-12 or max(cu_err.max(), sed_err.max()) > 1e-10:
                    raise ArithmeticError((h, ssc, case))
                rows.append(pd.DataFrame(dict(
                    case=case, depth_m=h, SSC0_mg_L=ssc, time_h=np.arange(len(y))/4,
                    SSC_mg_L=1000*s, bed_sed_kg_m2=b, dissolved_ug_L=d, suspended_ug_L=p,
                    water_ug_L=d+p, bed_cu_mg_m2=m, bed_cu_pct=100*m/(h*U0),
                    sediment_rel_error=sed_err, cu_rel_error=cu_err)))
                if h == 1.2 and ssc == 40:
                    prev = np.inf
                    for dt in (180, 90, 45, 15):
                        trial = trajectory(h, ssc, case, dt)
                        scale = np.array([s[0], s[0]*h, U0, U0, U0*h])
                        err = np.max(abs((trial-y)/scale))
                        if not (trial.min() >= 0 and err < prev and err < 0.01):
                            raise ArithmeticError((case, dt, err))
                        prev = err
                        checks.append(dict(case=case, dt_s=dt, max_scaled_error=err,
                                           end_bed_pct=100*trial[-1, 4]/(U0*h),
                                           ref_end_bed_pct=100*m[-1]/(U0*h)))
    return pd.concat(rows, ignore_index=True), pd.DataFrame(checks)


def plot(series):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    fonts = {f.name for f in font_manager.fontManager.ttflist}
    font = next((f for f in ("Microsoft YaHei", "Noto Sans CJK SC", "SimHei") if f in fonts), None)
    if not font:
        print("PLOT_SKIPPED: no compatible CJK font")
        return
    navy, teal, amber, gray = "#17314a", "#047565", "#bb501f", "#516878"
    plt.rcParams.update({"font.family": font, "font.size": 10, "text.color": navy,
                         "axes.labelcolor": gray, "xtick.color": gray, "ytick.color": gray,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.spines.left": False, "axes.edgecolor": "#b8c9d0"})
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.4, 5.55), gridspec_kw={"width_ratios":[1.4,1]})
    fig.subplots_adjust(left=.055, bottom=.235, top=.78, right=.975, wspace=.18)
    fig.text(.035, .91, "高剪切期能否继续沉降，会改变河床留存的铜量", fontsize=18, weight="bold")
    fig.text(.035, .848, "封闭水柱模拟   /   纵轴为床层铜占初始铜总量的比例（%）   /   初始水中总铜 100 µg/L", color=gray)
    for panel in (ax, bx):
        panel.grid(axis="y", color="#e2e9ed", linewidth=.8)
        panel.set_axisbelow(True)
        panel.set(ylim=(0, 88), yticks=np.arange(0, 81, 20))
        panel.tick_params(length=0, pad=6)
    ax.set_title("A    水深 1.2 m，初始悬沙 40 mg/L", loc="left", pad=10, fontsize=11, weight="bold")
    ax.axvspan(12, 18, color="#edf1f4", zorder=0)
    ax.text(15, 77, "扰动时段", ha="center", color=gray, fontsize=9)
    group = series[series.depth_m.eq(1.2) & series.SSC0_mg_L.eq(40)]
    for case, label, color, style in (("quiet", "持续静置", gray, "--"),
                                      ("legacy", "回输并沉降", amber, "-"),
                                      ("pulse", "回输且停止沉降", teal, "-")):
        x = group[group.case.eq(case)]
        ax.plot(x.time_h, x.bed_cu_pct, color=color, lw=2.2, ls=style, label=label)
        y = x.loc[x.time_h.eq(18), "bed_cu_pct"].item()
        ax.scatter(18, y, color=color, s=23, zorder=4)
        ax.text(17.5, y+(2 if case != "pulse" else -6.5), f"{y:.1f}%", ha="right",
                color=color, fontsize=9.5, weight="bold")
    ax.set(xlim=(0, 24), xticks=np.arange(0, 25, 3), xlabel="时间（h）")
    ax.legend(loc="lower left", bbox_to_anchor=(0, -.35), ncol=3, frameon=False,
              columnspacing=1.15, handlelength=2, borderaxespad=0, fontsize=9.5)
    bx.set_title("B    静置 12 h 后的床层铜占比", loc="left", pad=10, fontsize=11, weight="bold")
    subset = series[series.case.eq("quiet") & series.time_h.eq(12)]
    for j, (level, color) in enumerate(zip(LEVELS, ("#82a7bb", navy, teal))):
        heights = subset[subset.SSC0_mg_L.eq(level)].sort_values("depth_m").bed_cu_pct
        bars = bx.bar(np.arange(3)+(j-1)*.25, heights, color=color, width=.22, label=f"{level} mg/L")
        bx.bar_label(bars, fmt="%.1f", fontsize=8.5, padding=2, color=color)
    bx.set(xticks=np.arange(3), xticklabels=["0.5", "1.2", "3.0"], xlabel="水深（m）")
    bx.legend(loc="lower center", bbox_to_anchor=(.5, -.35), ncol=3, frameon=False,
              columnspacing=1, handlelength=1, borderaxespad=0, fontsize=9.5)
    fig.text(.035, .025, "两图共用假设参数。A 图的两种回输情景仅在 12–18 h 的沉降设定上有差异。B 图图例为初始悬沙浓度。", color=gray, fontsize=9)
    fig.savefig(HERE / "column.png", dpi=160)
    plt.close(fig)


def main():
    archived, reference = archive_check()
    print("TELEMAC_REFERENCE=" + json.dumps(reference))
    if reference["status"] == "passed":
        archived.to_csv(HERE / "archive.csv", index=False, float_format="%.12g")
    exact = exact_checks()
    series, convergence = cases()
    table = series[series.time_h.isin([12, 18, 24])]
    for name, df in (("exact", exact), ("convergence", convergence),
                     ("series", series), ("summary", table)):
        df.to_csv(HERE / (name+".csv"), index=False, float_format="%.12g")
    print("Archived nodes, max normalized absolute error", archived.max_abs_error.max())
    print("Analytic, max scaled error", exact.max_scaled_error.max())
    print("Budget errors", series[["sediment_rel_error", "cu_rel_error"]].max().to_dict())
    print(convergence.groupby("dt_s").max_scaled_error.max().to_string())
    print(table[table.SSC0_mg_L.eq(40)].pivot_table(index=["depth_m", "case"],
          columns="time_h", values="bed_cu_pct").round(3).to_string())
    print(table[table.case.eq("pulse")].pivot_table(index=["depth_m", "SSC0_mg_L"],
          columns="time_h", values="bed_cu_pct").round(3).to_string())
    plot(series)


if __name__ == "__main__":
    main()
