"""Paired pulse experiment: equal incremental suspended solids & Cu flux, equal follow-up."""
import pandas as pd
import numpy as np
from timing import simulate, HERE

def main():
    q = pd.read_csv(HERE.parent/'sensors/may2020.csv').Q.to_numpy()
    assert len(q)==480 and np.isfinite(q).all() and (q>0).all()
    # Preserve the total additional sediment of the early fixed-concentration case.
    mass = .08*q[24*4:36*4].sum()*900
    flux = mass/(12*3600)
    rows=[]
    for n in [320,640]:
        for start in [24,70]:
            for rule in ['legacy','stop_high']:
                r,z = simulate(q,n,start,rule,extra_rate=flux)
                np.testing.assert_allclose(r['extra_sed_in_kg'],mass,rtol=1e-12)
                out,bed,water = [r[k+'_at_38h_after_kg'] for k in ['output','bed','water']]
                np.testing.assert_allclose(out+bed+water,1.,atol=1e-11,rtol=0.)
                rows.append(dict(n=n,start_h=start,case=rule,sed_add_kg_s=flux,
                                 sed_add_total_kg=mass,sed_total_120h_kg=r['total_sed_in_kg'],
                                 end_h=start+50,cu_in_g=1000.,out_g=out*1000,
                                 bed_g=bed*1000,water_g=water*1000,
                                 max_abs_err_kg=r['max_abs_err_kg']))
    x=pd.DataFrame(rows)
    assert x.sed_total_120h_kg.max()-x.sed_total_120h_kg.min()<1e-6
    y=x.pivot(index=['n','start_h'],columns='case',values='out_g')
    y['diff_g']=y.stop_high-y.legacy
    assert (y.loc[640].diff_g-y.loc[320].diff_g).abs().max()<.1
    x.to_csv(HERE/'controlled.csv',index=False)
    y.to_csv(HERE/'controlled_differences.csv')
    print(x[x.n==640].to_string(index=False))
    print(y)
if __name__=='__main__':
    main()
