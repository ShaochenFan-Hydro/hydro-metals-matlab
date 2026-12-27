"""Vector figures. Captions and interpretation in the report."""
from observations import ROOT,OUT
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as dates
from matplotlib.ticker import ScalarFormatter
import pandas as pd
import numpy as np

mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,
    'axes.edgecolor':'#b8c9cc','axes.labelcolor':'#284355','axes.titleweight':600,'axes.titlecolor':'#162f43',
    'xtick.color':'#39536a','ytick.color':'#39536a','xtick.major.size':2,'ytick.major.size':2,
    'grid.color':'#e3ebef','grid.linewidth':.65,'axes.axisbelow':True,'svg.hashsalt':'water',
    'svg.fonttype':'path','legend.frameon':False,'legend.fontsize':8})
ink='#18364c';teal='#087f78';rust='#cc592a';blue='#457ab6';grey='#71869a'
dest=OUT/'figures';dest.mkdir(exist_ok=True)
def read(name):return pd.read_csv(OUT/(name+'.csv'))
def axes(n=2,h=3.05):
    return plt.subplots(1,n,figsize=(8.3,h),layout='constrained')
def end(fig,name):
    for ax in fig.axes:ax.grid(axis='y')
    fig.savefig(dest/(name+'.svg'),metadata={'Date':None})
    plt.close(fig)
def logstyle(ax):
    ax.set_xscale('log');ax.set_yscale('log')
    for a in (ax.xaxis,ax.yaxis):a.set_major_formatter(ScalarFormatter())
    ax.minorticks_off()

fig,axs=axes()
d=read('us_pairs');d=d[d.site==12324200]
for ax,x,xl,title in zip(axs,['Q','SSC'],['Instantaneous flow (m³/s)','Suspended sediment (mg/L)'],['A   Discharge','B   Suspended sediment']):
    for tag,sub,col,marker in [('2016–18',d[d.wy<=2018],grey,'o'),('2019–20',d[d.wy.between(2019,2020)],teal,'s'),('2023',d[d.wy==2023],rust,'^')]:
        ax.scatter(sub[x],sub.U,s=30,c=col,marker=marker,edgecolor='white',linewidth=.55,label=tag)
    logstyle(ax);ax.set_xlabel(xl);ax.set_ylabel('Whole-water Cu (µg/L)')
    ax.set_title(title,loc='left');ax.legend(loc='upper left')
end(fig,'deer')
fig,(a,b)=axes(h=2.85)
d=read('hk_sites').dropna(subset=['gain']).sort_values('gain')
a.bar(np.arange(1,len(d)+1),d.gain,color=np.where(d.gain>0,teal,rust))
a.axhline(0,c=ink,lw=.7)
a.set(xlabel='Site rank (48 stations)',ylabel='NLL(Q) − NLL(Q, SS)')
a.set_title('A   Held-out gain per station',loc='left')
v=read('hk_year_resampling');b.hist(v.median_gain,bins=30,color=blue)
b.axvline(0,c=rust,lw=1.2,ls='--');b.axvline(d.gain.median(),c=teal,lw=1.5)
b.set(xlabel='Median gain across sites',ylabel='Resampled year sequences')
b.set_title('B   Sensitivity to five test years',loc='left')
end(fig,'hongkong')
fig,(a,b)=axes(h=2.85)
d=pd.read_csv(ROOT/'03_data/atlas/processed/pearl_2017.csv')
for layer,col,m in [('Surface',teal,'o'),('Bottom',rust,'^')]:
    s=d[d.layer==layer];a.scatter(s.salinity_psu,s.cu_d_ugL,s=30,color=col,marker=m,label=layer)
for st,g in d[d.station.str.startswith('L')].groupby('station'):
    a.plot(g.salinity_psu,g.cu_d_ugL,lw=.7,color=grey,zorder=0)
    a.annotate(st,(g.salinity_psu.iloc[-1],g.cu_d_ugL.iloc[-1]),xytext=(0,6),textcoords='offset points')
a.set_xlabel('Salinity');a.set_ylabel('Filtered Cu (µg/L)');a.set_title('A   Pearl River estuary, May 2017',loc='left');a.legend()
for x,k,col in [(1,'cd',blue),(2,'cu',teal),(3,'pb',rust)]:
    v=d[k+'_Rreact_Lkg'].dropna().sort_values()
    b.scatter(x+.09*np.sin(np.arange(len(v))*13.2),v,s=15,color=col,alpha=.68)
    b.plot([x-.17,x+.17],[v.median()]*2,c=ink,lw=2)
b.set_yscale('log');b.set_ylabel('Reactive / filtered ratio (L/kg)');b.set_xticks([1,2,3],['Cd','Cu','Pb'])
b.set_title('B   Paired extractions (20 each)',loc='left');b.set_xlim(.5,3.5)
end(fig,'pearl')
# Synthetic daily boundary counterexample. Q in m3/s, C0 = 1 ug/L.
fig,(a,b)=axes(h=2.75)
for q,col,name in [(np.full(24,10.),teal,'Constant'),(np.repeat([5.,15.],12),rust,'Two stages')]:
    hours=np.arange(25)
    a.step(hours,np.r_[q,q[-1]],where='post',color=col,lw=1.6,label=name)
    mass=np.r_[0,np.cumsum(q*q/10*3600*1e-6)]
    b.plot(hours,mass,color=col,lw=1.8,label=name)
    assert abs(q.sum()*3600-864000)<1e-7
    assert abs(mass[-1]-(.864 if name=='Constant' else 1.08))<1e-9
a.set(xlabel='Time (h)',ylabel='Flow (m³/s)',ylim=(0,19))
a.legend(loc='lower right',ncol=2)
a.set_title('A   Same daily volume',loc='left')
b.set(xlabel='Time (h)',ylabel='Cumulative input (kg)')
b.legend()
b.set_title('B   Assumed input rate proportional to Q²',loc='left')
end(fig,'boundary')

fig,(a,b)=axes(h=2.7)
d=read('event_measured');hours=np.arange(len(d))*.25
for k,col,tag in [('DL',teal,'Deer Lodge'),('GA',rust,'Garrison')]:
    for ax,v in [(a,'Q'),(b,'FNU')]:
        y=d[k+'_'+v];ax.plot(hours,y,c=col,lw=1.2,label=tag)
        ax.scatter(hours[y.idxmax()],y.max(),color=col,s=20)
        ax.set_xlabel('Hours from 6 Apr 2019, 00:00 MDT')
a.set_title('A   Discharge (m³/s)',loc='left');b.set_title('B   Turbidity (FNU)',loc='left');a.legend();b.legend()
end(fig,'event')
fig,(a,b)=axes(h=2.85)
d=read('transport_series')
for key,col,name,ls in [('passive',grey,'Passive','-'),('base',teal,'Exchange + bed','-'),('dailyQ',rust,'Smoothed Q','--')]:
    s=d[d['case']==key]
    a.plot(s.end_h,s.out_ugL,c=col,lw=1.6,label=name,ls=ls)
    b.plot(s.end_h,s.output_kg,c=col,lw=1.6,label=name,ls=ls)
a.set(xlabel='Elapsed hours',ylabel='Outlet Cu (µg/L)',xlim=(24,81));a.legend()
b.set(xlabel='Elapsed hours',ylabel='Cumulative export (kg)',xlim=(24,81));b.legend(loc='lower right')
a.set_title('A   Hypothetical 1 kg pulse',loc='left');b.set_title('B   Export past 21 km',loc='left')
end(fig,'model')
fig,(a,b)=axes(h=2.7)
r=pd.read_csv(ROOT/'02_models/checks/results/phreeqc_zinc.csv')
for (init,g),col in zip(r.groupby('Zn_initial_mol'),[teal,rust]):
    a.plot(g.pH,100*g.sorbed_fraction,'o-',ms=3,c=col,lw=1.5,label=f'{init:.0e} mol')
a.set(xlabel='pH',ylabel='Sorbed Zn (%)');a.legend();a.set_title('A   PHREEQC / metal loading',loc='left')
z=read('transport_check').set_index('case').loc[['fast_settle','large_area','high_Kd','base','low_Kd','small_area']]
b.barh(['Faster settling','Larger area','Higher Kd','Base','Lower Kd','Smaller area'],z.exported,color=[grey,grey,grey,teal,grey,grey])
b.set(xlabel='Export by hour 81 (kg)',xlim=(0,1));b.set_title('B   River test / one change each',loc='left')
end(fig,'sensitivity')

