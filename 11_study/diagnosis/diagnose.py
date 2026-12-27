"""Post-hoc, same-sample diagnostics. Read the frozen inputs, write only here."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SENSORS = ROOT / "10_pilot/sensors"
RAW = ROOT / "03_data/clark/raw"
sys.path.insert(0, str(SENSORS))
from match import record
from compare import PUBLISHED

SITES = [12324200, 12324400]
KEYS = ["site", "date", "time"]


def wqp(site):
    cols = ["ActivityIdentifier", "ActivityTypeCode", "MonitoringLocationIdentifier",
            "ActivityStartDate", "ActivityStartTime/Time", "ResultMeasure/MeasureUnitCode",
            "SampleCollectionMethod/MethodName", "ResultMeasureValue", "ResultStatusIdentifier",
            "ResultParticleSizeBasisText", "USGSPCode"]
    raw = pd.read_csv(RAW/f"{site}.zip", dtype=str, usecols=cols)
    t = raw[raw.ActivityTypeCode.eq("Sample-Routine") & raw.ResultStatusIdentifier.isin(["Accepted","Preliminary"])
            & raw.ActivityStartDate.ge("2018-10-01") & raw.USGSPCode.isin(["70331", "80154", "00063"])]
    assert t.MonitoringLocationIdentifier.eq("USGS-"+str(site)).all()
    p = t[t.USGSPCode.eq("70331")].copy()
    assert p["ResultParticleSizeBasisText"].eq("< 0.0625 mm").all()
    assert p["ResultMeasure/MeasureUnitCode"].eq("%").all()
    q = t[t.USGSPCode.ne("70331")].pivot(
        index="ActivityIdentifier", columns="USGSPCode", values="ResultMeasureValue").astype(float)
    p = p.join(q, on="ActivityIdentifier").rename(columns={
        "ActivityIdentifier":"wqp_id", "ActivityStartDate":"date", "ActivityStartTime/Time":"time",
        "ResultMeasureValue":"wqp_pct", "SampleCollectionMethod/MethodName":"method",
        "80154":"wqp_ssc", "00063":"points", "ResultStatusIdentifier":"wqp_status"})
    p["site"] = site
    p["wqp_pct"] = p.wqp_pct.astype(float)
    return p[KEYS+["wqp_id", "wqp_status", "wqp_pct", "method", "points", "wqp_ssc"]]


def paired():
    a = pd.read_csv(SENSORS/"paired.csv")
    a = a[a.site.isin(SITES)].dropna(subset=["Q","T","U","SSC"])
    a = a[KEYS+["name","id","utc","wy","month","Q","U","F","SSC","T","T_offset_min"]].copy()
    assert a.groupby(["name",a.wy.le(2020)]).size().to_dict() == {
        ("Deer Lodge",True):20, ("Garrison",True):17,
        ("Deer Lodge",False):16, ("Garrison",False):19}
    b = pd.concat([wqp(site) for site in SITES])
    a = a.merge(b, on=KEYS, how="left", validate="1:1")
    early = a.wy.le(2022)
    assert a.loc[early,"wqp_id"].eq(a.loc[early,"id"]).all()
    assert a.loc[early,"wqp_status"].eq("Accepted").all()
    found = a.wqp_pct.notna()
    np.testing.assert_allclose(a.loc[found,"SSC"],a.loc[found,"wqp_ssc"])
    # Ellison checks overlap only. Never append duplicate sample activities.
    e = pd.read_csv(SENSORS/"raw/Ellison_GrantKohrsWaterQualityDataSet.csv")
    e = e[e["Cu.total.ugL"].notna()].rename(columns={"Site.no":"site",
        "SSC.fines.pct":"ellison_pct", "SSC.mgL":"ellison_ssc", "Cu.total.ugL":"ellison_cu"})
    e["date"] = pd.to_datetime(e["Sample.dt"]).dt.strftime("%Y-%m-%d")
    e["time"] = pd.to_datetime(e["Sample.tm"],format="%H:%M").dt.strftime("%H:%M:%S")
    a = a.merge(e[KEYS+["ellison_pct","ellison_ssc","ellison_cu"]],on=KEYS,how="left",validate="1:1")
    hit = a.ellison_pct.notna()
    assert hit.sum()==36
    for x,y in [("ellison_pct","wqp_pct"),("ellison_ssc","SSC"),("ellison_cu","U")]:
        np.testing.assert_allclose(a.loc[hit,x],a.loc[hit,y])
    # WY23 and WY24 field readings come from environmental samples, never from lab NTRU.
    field = pd.read_csv(SENSORS/"field_check.csv")
    a = a.merge(field[KEYS+["id","Turbidity_Field","fine_pct","U_from_station","U_from_field",
                            "U_from_SSC"]], on=KEYS+["id"], how="left", validate="1:1")
    overlap = a.wqp_pct.notna() & a.fine_pct.notna()
    assert overlap.sum()==14 and a.loc[overlap,"wqp_status"].eq("Preliminary").all()
    np.testing.assert_allclose(a.loc[overlap,"wqp_pct"],a.loc[overlap,"fine_pct"])
    assert a.loc[a.wy.ge(2023),"fine_pct"].notna().all()
    a["fine_source"] = np.where(a.wy.ge(2023),"annual","WQP_70331")
    a["fine_pct"] = a.fine_pct.fillna(a.wqp_pct)
    assert a.fine_pct.between(0.01,100).all()
    a["fine_mg_L"] = a.SSC*a.fine_pct/100
    a["T_per_SSC"] = a["T"]/a.SSC
    a["T_per_fine"] = a["T"]/a.fine_mg_L
    a["field_per_fine"] = a.Turbidity_Field/a.fine_mg_L
    a["U_per_SSC"] = a.U/a.SSC
    return a


def station_check(a):
    field = a.dropna(subset=["Turbidity_Field"]).copy()
    assert field.groupby("name").size().to_dict()=={"Deer Lodge":10, "Garrison":12}
    assert field.T_offset_min.eq(0).all()
    for (site, year), group in field.groupby(["site","wy"]):
        rec = record(str(site),year).set_index("utc")["T"].dropna()
        for i,r in group.iterrows():
            t = pd.Timestamp(r.utc)
            assert np.isclose(rec.loc[t],r["T"])
            w = rec.loc[t-pd.Timedelta(hours=1):t+pd.Timedelta(hours=1)]
            for col,val in [("n_1h",len(w)),("min_1h",w.min()),("max_1h",w.max())]:
                field.loc[i,col]=val
    field["outside_1h"] = ~field.Turbidity_Field.between(field.min_1h,field.max_1h)
    for s,coefs in PUBLISHED.items():
        pick = field.name.eq(s)
        for src,col,key in [("station","T","T"),("field","Turbidity_Field","T"),("SSC","SSC","SSC")]:
            aa,b,k = coefs[key]
            pred = np.exp(aa)*field.loc[pick,col]**b*k
            np.testing.assert_allclose(pred,field.loc[pick,"U_from_"+src])
            field.loc[pick,"error_"+src] = pred-field.loc[pick,"U"]
    return field


def summarize(a, field):
    groups, measures = [], []
    for station,d in a.groupby("name"):
        spring = d.month.between(4,6)
        by_period = [d.loc[spring & period,"SSC"] for period in (d.wy.le(2020),d.wy.eq(2023))]
        lo,hi = max(s.min() for s in by_period),min(s.max() for s in by_period)
        for label,yrs in [("2019-20",d.wy.le(2020))]+[(str(y),d.wy.eq(y)) for y in [2022,2023,2024]]:
            for tag,mask in [("all",yrs),("Apr-Jun",yrs&spring),
                             ("Apr-Jun_shared_SSC",yrs&spring&d.SSC.between(lo,hi)&~d.wy.isin([2022,2024]))]:
                sample = d[mask]
                if sample.empty:
                    continue
                cols = ["SSC","fine_pct","T_per_SSC","T_per_fine","field_per_fine","U_per_SSC"]
                groups.append(dict(name=station, water_years=label, subset=tag, n=len(sample),
                    dates=sample.date.nunique(), field_n=sample.Turbidity_Field.count(),
                    min_SSC=sample.SSC.min(),max_SSC=sample.SSC.max(),
                    **sample[cols].median().add_prefix("median_").to_dict()))
        f = field[field.name.eq(station)]
        for label,g in [("both",f),("omit_Aug16_2023",f[f.date.ne("2023-08-16")]),
                        ("WY23_Apr-Jun",f[f.wy.eq(2023)&f.month.between(4,6)]),
                        ("WY23_Apr-Jun_EWI",f[f.wy.eq(2023)&f.month.between(4,6)&f.method.eq("Equal width increment (ewi)")]),
                        ("WY24",f[f.wy.eq(2024)]),("full_1h",f[f.n_1h.eq(9)])]:
            r = dict(name=station, subset=label, n=len(g), outside_1h=g.outside_1h.sum())
            for source in ["station","field","SSC"]:
                e = g["error_"+source]
                r["MAE_"+source] = e.abs().mean()
                r["under_"+source] = (e<0).sum()
            r["sum_ae_station_minus_field"] = (g.error_station.abs()-g.error_field.abs()).sum()
            measures.append(r)
    return pd.DataFrame(groups),pd.DataFrame(measures)


if __name__ == "__main__":
    data = paired()
    field = station_check(data)
    medians, comparison = summarize(data,field)
    for name,df in [("particles",data),("season",medians),("instruments",field),("comparison",comparison)]:
        df.to_csv(HERE/(name+".csv"), index=False, float_format="%.12g")
    print(data.groupby(["name","wy"])[["wqp_pct","ellison_pct","fine_pct","Turbidity_Field"]].count())
    print(medians.round(4).to_string(index=False))
    print(comparison.round(4).to_string(index=False))
