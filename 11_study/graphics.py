"""Vector figures and web previews. Coordinates are measured values unless specified."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE=Path(__file__).resolve().parent
OUT=HERE/'figures'
OUT.mkdir(exist_ok=True)
ink='#152f41'
teal='#007965'
ochre='#be501a'
steel='#3165a1'
grey='#607687'
pale='#d5e0e5'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9.25,'axes.titlesize':10,
    'axes.titleweight':'bold','axes.spines.right':False,'axes.spines.top':False,
    'axes.labelcolor':ink,'axes.edgecolor':grey,'axes.titlecolor':ink,'axes.linewidth':.6,
    'xtick.color':ink,'ytick.color':ink,'text.color':ink,'axes.axisbelow':True,
    'xtick.major.size':3,'ytick.major.size':3,'svg.hashsalt':'CF2','pdf.fonttype':42})
def save(fig,stem):
    fig.savefig(OUT/(stem+'.svg'),metadata={'Date':None})
    fig.savefig(OUT/(stem+'.png'),dpi=240)
    plt.close(fig)

def pairs(u):
    fig,(a,b)=plt.subplots(1,2,figsize=(7.55,3.48),gridspec_kw={'width_ratios':[1.04,1]})
    fig.subplots_adjust(left=.12,right=.976,bottom=.27,top=.855,wspace=.29)
    a.set_title('a   Paired predictions',loc='left',pad=9)
    b.set_title('b   Error by station and year',loc='left',pad=9)
    a.set(xlabel='Measured Cu (µg/L)',ylabel='Estimated Cu (µg/L)',xscale='log',yscale='log',
          xlim=(2.1,270),ylim=(2.1,270))
    a.plot([2.1,270],[2.1,270],color=grey,lw=.9,ls='--')
    a.vlines(u.U,u.p_T,u.p_SSC,lw=.72,color='#a5b6bd',alpha=.76,zorder=1)
    h=[]
    for col,marker,color,label in [('p_T','^',ochre,'Turbidity'),('p_SSC','o',teal,'Measured SSC')]:
        h.append(a.scatter(u.U,u[col],s=25,marker=marker,edgecolors='white',linewidth=.45,color=color,label=label,zorder=3))
    for axis in [a.xaxis,a.yaxis]:
        axis.set_major_locator(mpl.ticker.FixedLocator([3,10,30,100,200]))
        axis.set_major_formatter(mpl.ticker.ScalarFormatter())
        axis.set_minor_locator(mpl.ticker.NullLocator())
    a.grid(color=pale,lw=.5)
    z=pd.read_csv(HERE/'inference/summary.csv',dtype={'wy':str})
    z=z[(z.method=='refit')&(z.wy!='all')&(z.station!='both')].sort_values(['station','wy'])
    y=np.array([6,5,4,2,1,0])
    b.axhspan(3,7,color='#f1f6f7')
    b.hlines(y,z.MAE_SSC,z.MAE_T,color='#8c9fa8',lw=1.)
    b.scatter(z.MAE_T,y,s=39,marker='^',color=ochre,zorder=3)
    b.scatter(z.MAE_SSC,y,s=32,marker='o',color=teal,zorder=3)
    b.set(yticks=y,yticklabels=list(z.wy),ylim=(-.6,7),xlim=(0,52),xlabel='Mean absolute error (µg/L)')
    b.text(1.2,6.55,'Deer Lodge',weight='bold',fontsize=8.5)
    b.text(1.2,2.54,'Garrison',weight='bold',fontsize=8.5)
    b.grid(axis='x',color=pale,lw=.6)
    fig.legend(handles=h+[Line2D([],[],lw=1,ls='--',color=grey,label='1:1 line')],ncol=3,
               loc='lower center',bbox_to_anchor=(.53,.005),frameon=False)
    save(fig,'fig1_pairs')

def transfer(u):
    fig,axes=plt.subplots(1,2,figsize=(7.55,3.48))
    fig.subplots_adjust(left=.094,right=.985,top=.857,bottom=.263,wspace=.31)
    for i,(x,y,title,xlabel,ylabel) in enumerate([
            ('SSC','S_hat','a   Turbidity → SSC','Measured SSC (mg/L)','Estimated SSC (mg/L)'),
            ('U','measured','b   Measured SSC → Cu','Measured Cu (µg/L)','Estimated Cu (µg/L)')]):
        ax=axes[i]
        ax.set_title(title,loc='left',pad=9)
        ax.set(xscale='log',yscale='log',xlabel=xlabel,ylabel=ylabel,xlim=(1.35,270),ylim=(.8,290))
        xx=np.array([1.35,270])
        ax.fill_between(xx,xx/2,xx*2,color='#e9f1f4')
        ax.plot(xx,xx,color=grey,lw=.85,ls='--')
        for st,sym in [('Deer Lodge','o'),('Garrison','^')]:
            for group,color in [('remaining',steel),('AprJun23',ochre)]:
                z=u[(u.name==st)&(u.window==group)]
                ax.scatter(z[x],z[y],marker=sym,s=35 if group=='AprJun23' else 29,color=color,
                           zorder=4 if group=='AprJun23' else 3,alpha=.93,edgecolor='white',linewidth=.55)
        for axis in (ax.xaxis,ax.yaxis):
            axis.set_major_locator(mpl.ticker.FixedLocator([2,5,10,30,100,200]))
            axis.set_major_formatter(mpl.ticker.ScalarFormatter())
            axis.set_minor_locator(mpl.ticker.NullLocator())
        ax.grid(color=pale,lw=.45)
    fig.legend(handles=[Line2D([],[],color=c,marker=m,lw=0,label=lab,markersize=6) for c,m,lab in
        [(ink,'o','Deer Lodge'),(ink,'^','Garrison'),(ochre,'s','Apr–Jun 2023'),(steel,'s','Other samples')]],
        loc='lower center',ncol=4,frameon=False,columnspacing=1.35,handletextpad=.25)
    save(fig,'fig2_transfer')

def grain():
    x=pd.read_csv(HERE/'diagnosis/particles.csv')
    x=x[x.month.between(4,6)].copy()
    fig,axes=plt.subplots(1,2,figsize=(7.55,3.25))
    fig.subplots_adjust(left=.089,right=.98,bottom=.245,top=.85,wspace=.31)
    for ax,title,metric,label in zip(axes,['a   Fine fraction','b   Optical response per fine mass'],
            ['fine_pct','T_per_fine'],['Mass below 62.5 µm (%)','Turbidity / fine SSC (FNU L/mg)']):
        ax.set_title(title,loc='left',pad=8)
        for j,st in enumerate(['Deer Lodge','Garrison']):
            s=x[x.name==st]
            for k,(wy,c) in enumerate([([2019,2020],grey),([2022],steel),([2023],ochre),([2024],teal)]):
                vals=s[s.wy.isin(wy)][metric].sort_values()
                pos=j*5+k
                xx=pos+np.linspace(-.19,.19,len(vals))
                ax.scatter(xx,vals,color=c,s=21,alpha=.8,linewidth=.6,edgecolor='white')
                ax.hlines(vals.median(),pos-.34,pos+.34,lw=1.6,color=ink,zorder=5)
        ax.axvline(4,color=pale,lw=.7)
        ax.set(ylabel=label,xticks=[1.5,6.5],xticklabels=['Deer Lodge','Garrison'],xlim=(-.65,8.65))
        ax.grid(axis='y',color=pale,lw=.55)
        if metric=='fine_pct':ax.set_ylim(0,105)
        else:ax.set_ylim(0,ax.get_ylim()[1]*1.06)
    fig.legend(handles=[Line2D([],[],marker='o',lw=0,markersize=5,color=c,label=l)
            for c,l in [(grey,'2019–20'),(steel,'2022'),(ochre,'2023'),(teal,'2024')]]+
            [Line2D([],[],lw=1.5,color=ink,label='Median')],loc='lower center',ncol=5,frameon=False,
            columnspacing=1,handletextpad=.25)
    save(fig,'fig3_particles')

def main():
    d=pd.read_csv(HERE/'results/transfer_rows.csv')
    pairs(d)
    transfer(d)
    grain()

if __name__=='__main__':
    main()
