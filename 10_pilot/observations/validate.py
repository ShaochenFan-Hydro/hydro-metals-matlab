"""Read archived Clark Fork observations. No network, no changes to source data."""
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
BASE = OUT.parents[1]
DATA = BASE / "03_data" / "clark"
RAW = DATA / "raw"
OLD = BASE / "05_results"
DL = "12324200"
SITES = {"12323800":"Galen", DL:"Deer Lodge", "12324400":"Garrison", "12340500":"Missoula"}
CFS = 0.028316846592
UNITS = {"00060":"ft3/s", "00061":"ft3/s", "01042":"ug/l", "01040":"ug/l", "80154":"mg/l"}
FIELDS = {"00060":"Q_day_cfs", "00061":"Q_inst_cfs", "01042":"U", "01040":"F", "80154":"SSC"}
LABELS = {
    "ActivityIdentifier":"id", "ActivityStartDate":"date", "ActivityStartTime/Time":"time",
    "ActivityStartTime/TimeZoneCode":"zone", "USGSPCode":"code", "ActivityMediaName":"media",
    "ActivityTypeCode":"type", "MonitoringLocationIdentifier":"station", "ResultValueTypeName":"kind",
    "ResultStatusIdentifier":"status", "ResultMeasureValue":"value", "MeasureQualifierCode":"flag",
    "ResultDetectionConditionText":"detection", "ResultMeasure/MeasureUnitCode":"unit",
    "ResultSampleFractionText":"fraction", "ResultAnalyticalMethod/MethodIdentifier":"method",
    "ResultAnalyticalMethod/MethodName":"method_name", "LaboratoryName":"lab",
    "StatisticalBaseCode":"statistic", "ResultTimeBasisText":"duration",
    "HydrologicCondition":"condition", "SampleCollectionMethod/MethodName":"collection"
}


def water_year(dates):
    d = pd.to_datetime(dates)
    return d.dt.year + d.dt.month.ge(10)


def save(frame, name):
    frame.to_csv(OUT / (name + ".csv"), index=False, encoding="utf-8-sig")


def check_sources():
    index = {row["file"]:row["sha256"] for row in json.loads((DATA / "sources.json").read_text("utf8"))}
    files = [s + ".zip" for s in SITES] + ["q.rdb", "FY23_Clark_Fork_Water_Quality_Data.csv",
                                           "FY23_Clark_Fork_Metadata.xml"]
    for name in files:
        assert hashlib.sha256((RAW / name).read_bytes()).hexdigest() == index["raw/" + name], name
    units = {a.findtext("attrlabl"):a.findtext(".//attrunit")
             for a in ET.parse(RAW / files[-1]).iter("attr")}
    assert units["Discharge"].startswith("cubic feet per second")
    assert units["Copper_wf"].startswith("micrograms per liter") and units["Copper_wf"] == units["Copper_wu"]
    assert units["Suspended_Sediment_Concentration"].startswith("milligrams per liter")


def extract(site):
    d = pd.read_csv(RAW / (site+".zip"), dtype=str, usecols=list(LABELS)).rename(columns=LABELS)
    assert set(d.station) == {"USGS-"+site}
    d = d[d.date.between("2015-10-01","2022-09-30") & d.code.isin(UNITS)].copy()
    d["site"] = site
    d["wy"] = water_year(d.date)
    d["value"] = pd.to_numeric(d.value,errors="coerce")
    d["routine"] = d.media.eq("Water") & d.type.eq("Sample-Routine")
    d["valid"] = (d.routine & d.kind.eq("Actual") & d.status.eq("Accepted")
                  & d.flag.isna() & d.detection.isna() & d.unit.eq(d.code.map(UNITS)) & d.value.gt(0))
    v = d[d.valid].copy()
    assert not v.duplicated(["id","code"]).any()
    keys = ["id","date","time","zone"]
    assert not v[keys].drop_duplicates().duplicated("id").any()
    for code, label in [("01042","Recoverable"), ("01040","Dissolved"), ("80154","Suspended")]:
        assert v.loc[v.code.eq(code),"fraction"].eq(label).all()
    day = v[v.code.eq("00060")]
    assert day.statistic.eq("Mean").all() and day.duration.eq("1 Day").all()
    wide = v.pivot(index=keys,columns="code",values="value").reindex(columns=FIELDS).rename(columns=FIELDS)
    wide = wide.dropna(subset=["U","F","SSC"]).reset_index()
    wide = wide.merge(v.loc[v.code.eq("01042"), ["id","site","wy","condition","collection"]],
                      on="id", validate="1:1")
    wide["name"] = SITES[site]
    wide["Q_day_m3s"] = wide.Q_day_cfs*CFS
    wide["Q_inst_m3s"] = wide.Q_inst_cfs*CFS
    wide["U_lt_F"] = wide.U.lt(wide.F)
    assert not wide.duplicated(["date","time"]).any() and wide[keys].notna().all().all()
    assert not (wide.Q_day_cfs.notna() & wide.Q_inst_cfs.notna()).any()
    select = v[v.id.isin(wide.id)].copy()
    for code, method in [("01042","PLM77"), ("01040","PLM10"), ("80154","SED16")]:
        assert select.loc[select.code.eq(code),"method"].eq(method).all()
    select["period"] = pd.cut(select.wy, [2015,2018,2020,2022], labels=["2016-18","2019-20","2021-22"])
    fields = ["site","period","code","unit","fraction","statistic","duration","method","method_name","lab"]
    methods = select.groupby(fields,observed=True,dropna=False).size().reset_index(name="n")
    quality = []
    for wy, a in d[d.wy.ge(2021)].groupby("wy"):
        r = a[a.code.eq("01042")]
        samples = wide[wide.wy.eq(wy)]
        quality.append(dict(site=site, name=SITES[site], wy=wy, U_raw=len(r),
                            U_replicate=r.type.eq("Quality Control Sample-Field Replicate").sum(),
                            U_routine=r.routine.sum(), U_valid=r.valid.sum(), U_F_SSC=len(samples),
                            Q_00061=samples.Q_inst_cfs.count(), Q_00060=samples.Q_day_cfs.count(),
                            U_lt_F=samples.U_lt_F.sum(), duplicate_codes=a[a.valid].duplicated(["id","code"]).sum()))
    return wide, methods, pd.DataFrame(quality), d[d.wy.ge(2021)]


def new_data():
    check_sources()
    groups = list(zip(*(extract(s) for s in SITES)))
    complete, methods, counts, audit = (pd.concat(g, ignore_index=True) for g in groups)
    assert complete.id.is_unique
    complete = complete.sort_values(["site","date","time"])
    fresh = complete[complete.wy.ge(2021)].copy()
    assert len(fresh)==54 and fresh.Q_day_cfs.count()==36 and fresh.Q_inst_cfs.count()==0
    save(fresh, "pairs_2021_22")
    audit["used_in_triples"] = audit.valid & audit.id.isin(fresh.id)
    save(audit.sort_values(["site","date","time","code"]), "screening_2021_22")
    save(methods, "methods")
    save(counts, "counts")
    return complete


def load_old(name):
    return pd.read_csv(OLD / ("us_"+name+".csv"), dtype={"site":str, "training_site":str,
                                                         "fit":str,"flow_code":str})


def compare(a, b, cols):
    assert a.id.is_unique and b.id.is_unique and set(a.id)==set(b.id)
    a, b = a.set_index("id").sort_index(), b.set_index("id").sort_index()
    np.testing.assert_allclose(a[cols].values, b[cols].values, rtol=1e-10, atol=1e-10)


def scenarios(d):
    # Keep the three original flow conventions separate from NWIS daily discharge.
    old, alt = load_old("pairs"), load_old("alt_00060")
    historic = d[d.wy.le(2020)]
    inc = historic.dropna(subset=["Q_inst_m3s"])
    avg = historic.dropna(subset=["Q_day_m3s"])
    save(historic[historic.Q_inst_m3s.isna() & historic.Q_day_m3s.isna()], "historical_unmatched")
    compare(inc.assign(Q=inc.Q_inst_m3s),old[old.wy.le(2020)],["Q","SSC","U","F"])
    compare(avg.assign(Q=avg.Q_day_m3s),alt,["Q","SSC","U","F"])
    assert not d[d.wy.ge(2021)].id.isin(pd.concat([old.id,alt.id])).any()
    # Cross-check the FY23 release independently of the existing output, retaining line IDs.
    fy = pd.read_csv(RAW / "FY23_Clark_Fork_Water_Quality_Data.csv", dtype={"Station_ID":str})
    fy = fy[fy.Station_ID.isin(SITES) & fy.Sample_Type.eq("Environmental")].copy()
    cols = ["Copper_wu","Copper_wf","Suspended_Sediment_Concentration"]
    fy = fy[fy[["RC_"+c for c in cols]].isna().all(axis=1)].rename(columns=dict(zip(cols,["U","F","SSC"])))
    fy["id"] = "FY23_line_" + (fy.index+2).astype(str)
    fy["Q"] = fy.Discharge * CFS
    compare(fy[fy[["Q","SSC","U","F"]].gt(0).all(axis=1)],old[old.wy.eq(2023)],["Q","SSC","U","F"])
    train = old[old.wy.le(2018)].copy()
    cases = []
    cols = ["site","id","date","time","zone","wy","Q","SSC","U","F"]
    def add(a,source):
        tmp = a[cols].copy()
        tmp["flow"] = source
        cases.append(tmp)
    test = d[d.wy.ge(2019)].copy()
    add(test[test.Q_inst_m3s.notna()].assign(Q=test.Q_inst_m3s), "WQP_00061")
    add(test[test.Q_day_m3s.notna()].assign(Q=test.Q_day_m3s), "WQP_00060")
    add(old[old.wy.eq(2023)], "FY23_Discharge")
    add(test[test.wy.ge(2021)].assign(Q=np.nan), "SSC_all")
    # A second proxy check uses one independent series for all DL dates, no WQP substitutions.
    daily = pd.read_csv(RAW/"q.rdb",sep="\t",comment="#",dtype=str).iloc[1:]
    assert set(daily.site_no)=={DL}
    q = daily.rename(columns={"datetime":"date","81874_00060_00003":"NWIS_day_cfs",
                              "81874_00060_00003_cd":"NWIS_flag"})
    same = test[test.site.eq(DL) & (test.wy.ge(2021) | test.Q_inst_m3s.notna())]
    cross = same.merge(q[["date","NWIS_day_cfs","NWIS_flag"]],on="date",
                                         how="left",validate="1:1")
    assert cross.NWIS_flag.str.startswith("A").fillna(False).all()
    cross["Q"] = cross.NWIS_day_cfs.astype(float)*CFS
    cross["day_minus_WQP_m3s"] = cross.Q - cross.Q_day_m3s.fillna(cross.Q_inst_m3s)
    save(cross, "deer_lodge_daily")
    add(cross, "NWIS_daily")
    test = pd.concat(cases,ignore_index=True)
    assert not test.duplicated(["flow","id"]).any()
    return train, test


MODELS = {"Q_only":["Q"], "S_only":["SSC"], "QS":["Q","SSC"], "season":["sin","cos"],
          "Q_season":["Q","sin","cos"], "QS_season":["Q","SSC","sin","cos"],
          "F_Q":["Q"], "F_QS":["Q","SSC"]}


def inputs(d):
    angle = 2*np.pi*(pd.to_datetime(d.date).dt.month-1)/12
    return pd.DataFrame({"one":1., "Q":np.log(d.Q), "SSC":np.log(d.SSC),
                         "sin":np.sin(angle), "cos":np.cos(angle)})


def predict(train, test):
    fixed = json.loads((OLD/"us_fits.json").read_text("utf8"))
    parts, coefficients = [], []
    for site, g in train.groupby("site"):
        h = test[test.site.eq(site)].copy()
        h["name"], h["n_train"] = SITES[site], len(g)
        h["train_median"] = g.U.median()
        a, b = inputs(g), inputs(h)
        for name, cols in MODELS.items():
            target = "F" if name.startswith("F_") else "U"
            names = ["one", *cols]
            beta, _, rank, _ = np.linalg.lstsq(a[names],np.log(g[target]),rcond=None)
            assert rank==len(names)
            if name in fixed[site]:
                np.testing.assert_allclose(beta, fixed[site][name], atol=1e-10, rtol=1e-10)
            coefficients.append(dict(site=site,name=SITES[site],model=name,target=target,n=len(g),
                                     **dict(zip(names,beta))))
            h[name] = np.exp(b[names].values @ beta)
        for v in ("Q","SSC"):
            h[v+"_extrap"] = (~h[v].between(g[v].min(),g[v].max())).astype("boolean").where(h[v].notna())
        parts.append(h)
    p = pd.concat(parts,ignore_index=True)
    orig = load_old("predictions")
    compare(p[p.flow.isin(["WQP_00061","FY23_Discharge"])],orig[orig.site.eq(orig.training_site)],
            ["Q_only","S_only","QS","F_Q","F_QS"])
    compare(p[p.flow.eq("WQP_00060") & p.wy.le(2020)],load_old("alt_00060"),
            ["Q_only","S_only","QS","F_Q","F_QS"])
    save(pd.DataFrame(coefficients), "coefficients")
    return p


def summarize(p):
    # Paired differences. Positive values indicate smaller absolute error for the second model.
    contrasts = {"d_Q_QS":("Q_only","QS"), "d_Q_S":("Q_only","S_only"), "d_S_QS":("S_only","QS"),
                 "d_season_Q_QS":("Q_season","QS_season"), "d_F_Q_QS":("F_Q","F_QS"),
                 "d_season_S":("season","S_only"), "d_median_S":("train_median","S_only")}
    for col,(m1,m2) in contrasts.items():
        y = p.F if m1.startswith("F_") else p.U
        p[col] = (p[m1]-y).abs()-(p[m2]-y).abs()
    save(p, "predictions")
    scores, impacts = [], []
    for (site,flow), t in p.groupby(["site","flow"]):
        blocks = [(str(wy),g) for wy,g in t.groupby("wy")]
        for lo in [2019,2021]:
            g = t[t.wy.between(lo,lo+1)]
            if len(g):
                blocks.append((str(lo)+"-"+str(lo+1)[-2:],g))
        for period, g in blocks:
            key = dict(site=site,name=SITES[site],flow=flow,period=period,n=len(g),n_train=g.n_train.iloc[0])
            row = dict(**key,years=g.wy.nunique(),n_Q_extrap=g.Q_extrap.sum(min_count=1),
                       n_SSC_extrap=g.SSC_extrap.sum(),n_U_lt_F=g.U.lt(g.F).sum())
            for m in [*MODELS,"train_median"]:
                y = g.F if m.startswith("F_") else g.U
                row[m] = (g[m]-y).abs().mean()
            for col in contrasts:
                if g[col].isna().all():
                    continue
                assert g[col].notna().all()
                x = g[col]
                row[col] = x.mean()
                if len(g)<2:
                    continue
                drop = (x.sum()-x)/(len(g)-1)
                largest = x.abs().idxmax()
                impacts.append(dict(**key,contrast=col,gain=x.mean(),wins=x.gt(0).sum(),
                                    median_gain=x.median(),without_one_min=drop.min(),without_one_max=drop.max(),
                                    largest_id=g.at[largest,"id"],largest_date=g.at[largest,"date"],
                                    largest_signed_gain=x[largest],without_largest=drop[largest],
                                    largest_share_net=x[largest]/x.sum() if x.sum()!=0 else np.nan))
            scores.append(row)
    scores = pd.DataFrame(scores)
    # Original year-block seasonal baselines and DL single-test omission checks.
    orig = load_old("sensitivity")
    for r in orig[orig.subset.eq("all")].itertuples():
        row = scores[(scores.site==r.site) & (scores.period==("2019-20" if r.wy==2019 else "2023"))
                     & scores.flow.isin(["WQP_00061","FY23_Discharge"])]
        key = {"Q":"Q_only","SSC":"S_only","Q+SSC":"QS","Q+sin+cos":"Q_season",
               "Q+SSC+sin+cos":"QS_season"}[r.x]
        assert len(row)==1 and row.n.item()==r.n
        np.testing.assert_allclose(row[key].item(), r.MAE,atol=1e-10,rtol=1e-10)
    loo = load_old("leave_one_out")
    for r in loo[loo.role.eq("test")].itertuples():
        g = p[p.site.eq(DL) & p.flow.eq("WQP_00061" if r.start_wy==2019 else "FY23_Discharge")]
        np.testing.assert_allclose(g.loc[g.id.ne(r.omitted),"d_Q_QS"].mean(),r.dMAE,atol=1e-10,rtol=1e-10)
    save(scores,"mae")
    save(pd.DataFrame(impacts),"influence")
    sample = scores[scores.period.eq("2021-22")]
    print(sample[["name","flow","n","years","Q_only","S_only","QS","d_Q_QS","d_season_Q_QS",
                  "d_F_Q_QS","d_season_S"]].round(3).to_string(index=False))


if __name__ == "__main__":
    train, test = scenarios(new_data())
    summarize(predict(train, test))
