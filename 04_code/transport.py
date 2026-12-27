"""Finite volume benchmark: USGS inflow, not a calibrated field reconstruction.
All internal units SI (s, m, kg). Bed stores per overlying water volume.
"""
from observations import RAW,OUT,CFS
import numpy as np
import pandas as pd

def event():
    ts=pd.date_range('2019-04-06','2019-04-09 08:45',freq='15min')
    a=pd.DataFrame(index=ts)
    for site,label in [('12324200','DL'),('12324400','GA')]:
        f=pd.read_csv(RAW/(site+'_2019.rdb'),comment='#',sep='\t',dtype=str).iloc[1:]
        assert f.tz_cd.eq('MDT').all() and f.site_no.eq(site).all()
        f.index=pd.to_datetime(f.datetime)
        for k,n,unit in [('00060','Q',CFS),('63680','FNU',1)]:
            c=next(i for i in f if i.endswith('_'+k))
            a[label+'_'+n]=f[c].astype(float).where(f[c+'_cd'].eq('A'))*unit
    assert not a.isna().any().any()
    a.to_csv(OUT/'event_measured.csv',index_label='time_MDT')
    return a

def advance(c,inlet,q,area,dx,dt,disp):
    # Advective input at the first face; zero dispersive flux at open ends.
    flux=np.empty((3,c.shape[1]+1))
    flux[:,0]=q*inlet
    flux[:,1:]=q*c
    flux[:,1:-1]-=(area*disp/dx)*(c[:,1:]-c[:,:-1])
    c+=dt/(area*dx)*(flux[:,:-1]-flux[:,1:])
    return dt*flux[:,-1]

def exchange(c,bed,dt,u,h,ws,kr,kd,koff):
    # c = [SSC, dissolved Cu, sorbed Cu]; bed = [sediment, Cu].
    # Closed exact linear partition step for frozen SSC; no metal destruction.
    s,d,p=c
    a=kd*s
    diff=(a*d-p)/(1+a)*(-np.expm1(-koff*(1+a)*dt))
    d-=diff;p+=diff
    # Independent settling and excess-shear remobilization, bounded by stores.
    fs=-np.expm1(-ws/h*dt)
    fr=-np.expm1(-kr*max((u/.78)**2-1.,0.)*dt)
    for w,b in [(s,bed[0]),(p,bed[1])]:
        net=fs*w-fr*b
        w-=net;b+=net

def simulate(qvec,name,n=80,ws=2e-5,kr=2e-5,kd=150.,koff=5e-5,area=36.,disp=25.,h=1.2,unit_test=False):
    dx=21000/n; vol=area*dx
    steps=int(np.ceil(900*(max(qvec)/area/dx+2*disp/dx**2)/.75))
    dt=900/steps
    c=np.zeros((3,n));bed=np.zeros((2,n))
    c[0]=.04
    sed0=c[0].sum()*vol
    history=[];m_in=m_out=s_in=s_out=0.
    for j,q in enumerate(qvec):
        hr=j/4
        # Prescribed 1 kg, 12 h, rectangular total-Cu flux. 30% dissolved.
        rate=(1/(12*3600)) if 24<=hr<36 else 0.
        inlet=np.array([.04+(.08 if rate>0 else 0.),.3*rate/q,.7*rate/q])
        export=np.zeros(3)
        for _ in range(steps):
            export+=advance(c,inlet,q,area,dx,dt,disp)
            if ws or kr or koff: exchange(c,bed,dt,q/area,h,ws,kr,kd,koff)
        m_in+=rate*900;m_out+=export[1]+export[2]
        s_in+=inlet[0]*q*900;s_out+=export[0]
        water=c[1:].sum()*vol; bottom=bed[1].sum()*vol
        err=m_in-m_out-water-bottom
        sederr=sed0+s_in-s_out-vol*(c[0]+bed[0]).sum()
        assert min(c.min(),bed.min())>=-1e-15
        history.append([name,hr+.25,q,rate*1e6/q,export[1]*1e6/(q*900),export[2]*1e6/(q*900),
                        export[0]*1000/(q*900),m_in,m_out,water,bottom,err,sederr])
    z=pd.DataFrame(history,columns=['case','end_h','Q','Cu_in_ugL','F_out_ugL','P_out_ugL','SSC_out_mgL',
                                  'input_kg','output_kg','water_kg','bed_kg','residual_kg','sed_residual_kg'])
    z['out_ugL']=z.F_out_ugL+z.P_out_ugL
    assert abs(m_in-1)<1e-12 and z.residual_kg.abs().max()<1e-10 and z.sed_residual_kg.abs().max()/(sed0+s_in)<1e-10
    res=dict(case=name,n=n,dt=dt,ws=ws,kr=kr,kd=kd,koff=koff,area=area,disp=disp,depth=h,
             above_threshold_h=(qvec/area>.78).sum()*.25,water_input_m3=qvec.sum()*900,sed_input_kg=s_in,
             exported=m_out,water=water,bed=bottom,peak_ugL=z.out_ugL.max(),peak_bed_kg=z.bed_kg.max(),
             peak_h=z.end_h[z.out_ugL.idxmax()],centroid_h=np.average(z.end_h-.125,weights=z.out_ugL*z.Q),
             max_abs_err_kg=z.residual_kg.abs().max(),max_abs_sederr_kg=z.sed_residual_kg.abs().max(),
             stability=dt*(max(qvec)/area/dx+2*disp/dx**2))
    if unit_test:
        assert abs(res['centroid_h']-(30+21000*area/q/3600))<0.05 and abs(m_out-1)<1e-9
    return res,z

def main():
    a=event(); q=a.DL_Q.values
    print('maxima, first occurrence (MDT)',a.idxmax().to_dict())
    # No flow rescaling. Daily means preserve water volume within each block.
    smooth=a.DL_Q.groupby(a.index.date).transform('mean').values
    assert np.isclose(smooth.sum(),q.sum())
    cases={'passive':dict(ws=0,kr=0,koff=0),'settling':dict(kr=0),'base':{},
           'dailyQ':{},'dailyQ_no_resusp':dict(kr=0),'slow_exchange':dict(koff=5e-6),'fast_exchange':dict(koff=5e-4),
           'low_Kd':dict(kd=15),'high_Kd':dict(kd=1500),'fast_settle':dict(ws=1e-4),
           'small_area':dict(area=28.),'large_area':dict(area=45.),
           'coarse':dict(n=40),'fine':dict(n=160),'finer':dict(n=320),
           'analytic':dict(ws=0,kr=0,koff=0,disp=0,unit_test=True)}
    R=[];Z=[]
    for name,kw in cases.items():
        qv=smooth if name.startswith('dailyQ') else (np.full_like(q,28.) if name=='analytic' else q)
        r,z=simulate(qv,name,**kw);R.append(r);Z.append(z)
    pd.concat(Z).to_csv(OUT/'transport_series.csv',index=False)
    pd.DataFrame(R).to_csv(OUT/'transport_check.csv',index=False)
    print(pd.DataFrame(R)[['case','exported','bed','peak_ugL','peak_h','centroid_h','max_abs_err_kg']].round(6))

if __name__=='__main__': main()

