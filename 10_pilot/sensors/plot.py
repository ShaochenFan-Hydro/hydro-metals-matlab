"""Create the two figures from frozen observations and model scores."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib import font_manager as fm
from match import BASE

fonts={f.name for f in fm.fontManager.ttflist}
font=next((f for f in ['Microsoft YaHei','Noto Sans CJK SC','SimHei','PingFang SC'] if f in fonts),None)
if font is None:
    print("PLOT_SKIPPED: no compatible CJK font")
    raise SystemExit(0)
navy='#14354A'
blue='#246B9E'
green='#0B8179'
orange='#B75221'
muted='#476375'
grid='#DCE6EA'
plt.rcParams.update({'font.family':font,'axes.unicode_minus':False,'text.color':navy,
                     'xtick.color':muted,'ytick.color':muted,'axes.labelcolor':navy,
                     'font.size':11,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.spines.left':False,'axes.edgecolor':grid,'xtick.major.size':0,'ytick.major.size':0})

def event():
    w=pd.read_csv(BASE/'may2020.csv',parse_dates=['local'])
    a=pd.read_csv(BASE/'paired.csv')
    z=a[(a.name=='Deer Lodge') & a.date.between('2020-05-18','2020-05-22')].copy()
    z['local']=pd.to_datetime(z.date+' '+z.time)
    assert len(z)==3 and len(w)==480 and w[['T','Q']].notna().all().all()
    tp=w.local[w['T'].idxmax()]
    qp=w.local[w.Q.idxmax()]
    assert (qp-tp)==pd.Timedelta(hours=6.5)
    fig,axs=plt.subplots(3,1,figsize=(11,7.25),sharex=True)
    fig.subplots_adjust(left=.10,right=.96,bottom=.14,top=.812,hspace=.31)
    fig.text(.039,.935,'Deer Lodge  |  浊度达峰后 6.5 小时，流量首次达到最大值',fontsize=18,weight='bold')
    fig.text(.04,.877,'2020 年 5 月 18–22 日     /     上两图为每 15 分钟的仪器记录，下图为三次全水样铜实测值',color=muted,fontsize=11.5)
    for ax,col,unit,clr,mark,lim in zip(axs[:2],['Q','T'],['流量  m³/s','浊度  FNU'],[blue,green],[qp,tp],[(0,36),(0,182)]):
        ax.set_ylim(lim)
        ax.plot(w.local,w[col],color=clr,lw=1.8)
        ax.fill_between(w.local,w[col],0,color=clr,alpha=.07)
        ax.text(.006,.92,unit,transform=ax.transAxes,color=clr,weight='bold',va='top')
        mx=w[col].max()
        ax.scatter(mark,mx,s=49,color=clr,edgecolor='white',zorder=5)
        ax.annotate(mark.strftime('%m/%d %H:%M')+'    '+f'{mx:.1f}',(mark,mx),xytext=(13,3),
                    textcoords='offset points',color=clr,weight='bold',fontsize=10)
        ax.axvspan(tp,qp,color='#2F5367',alpha=.085)
    ax=axs[2]
    ax.set_ylim(0,460)
    ax.set_yticks([0,100,200,300,400])
    ax.text(.006,.94,'全水样铜  µg/L',transform=ax.transAxes,color=orange,weight='bold',va='top')
    ax.scatter(z.local,z.U,color=orange,edgecolor='white',zorder=5,s=86)
    for r in z.itertuples():
        ax.annotate(f'{r.U:.0f}',(r.local,r.U),xytext=(0,10),textcoords='offset points',
                    ha='center',fontsize=12,color=orange,weight='bold')
    ax.set_xlim(w.local.iloc[0],w.local.iloc[-1]+pd.Timedelta(minutes=15))
    ax.xaxis.set_major_locator(mdates.DayLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
    for ax in axs:
        ax.grid(axis='y',color=grid,linewidth=.7)
        ax.set_axisbelow(True)
        ax.tick_params(pad=6,labelsize=10)
        for dt in z.local: ax.axvline(dt,color=orange,ls=(0,(3,4)),alpha=.54,lw=.9)
    fig.text(.04,.028,'橙色虚线为采样时刻，无法确定铜峰时间。流量在 5 月 21 日 13:30 再次达到同一最大值。   |   USGS 12324200   ·   MDT',color=muted,fontsize=10)
    fig.savefig(BASE/'event.png',dpi=155,facecolor='white')
    plt.close(fig)

def performance():
    df=pd.read_csv(BASE/'metrics.csv').query("clock=='nearest' and target=='U' and window=='2021-24'")
    fig=plt.figure(figsize=(11,7.8))
    fig.text(.042,.932,'实测悬沙的作用因站点而异',weight='bold',fontsize=21)
    fig.text(.043,.877,'全水样铜的平均绝对误差（µg/L）   /   越小越好   /   每行各模型使用相同的训练和测试样本',color=muted)
    for family,top,height,title,keys in [
        ('flow',.744,.315,'四站流量对照    ·    2021–2024 水年',['Q','SSC','QS']),
        ('sensor',.283,.165,'有同步浊度的样本    ·    2022–2024 水年',['Q','SSC','T'])]:
        ax=fig.add_axes([.235,top-height,.725,height])
        tab=df[df.family==family].pivot(index=['name','n'],columns='model',values='MAE')
        order=['Galen','Deer Lodge','Garrison','Missoula'] if family=='flow' else ['Deer Lodge','Garrison']
        tab=tab.reindex(order,level='name')
        fig.text(.044,top+.043,title,weight='bold',fontsize=13)
        ax.set_xlim(0,26 if family=='sensor' else 17.5)
        ax.set_ylim(-.55,len(tab)-.45)
        ax.set_yticks(np.arange(len(tab)),[f'{s}   ({n})' for s,n in tab.index])
        ax.tick_params(axis='y',pad=13)
        ax.spines['bottom'].set_visible(False)
        ax.tick_params(axis='x',bottom=False,labelbottom=False)
        ax.invert_yaxis()
        for j,(k,label,clr) in enumerate(zip(keys,['流量','悬沙','流量 + 悬沙' if family=='flow' else '浊度'],[blue,green,orange])):
            fig.text(.59+j*.12,top+.043,'■  '+label,color=clr,fontsize=11)
            y=np.arange(len(tab))+(j-1)*.286
            ax.barh(y,tab[k],height=.212,color=clr)
            for yy,val in zip(y,tab[k]):
                ax.text(val+.18,yy,f'{val:.2f}',va='center',fontsize=9.6,color=clr,weight='bold')
        for y in np.arange(.5,len(tab)-.5):ax.axhline(y,color=grid,lw=.8)
    fig.text(.044,.04,'括号内为测试样本数。两组各自拟合，样本有重叠，不能把两组误差直接相减。   |   USGS Clark Fork',color=muted,fontsize=10)
    fig.savefig(BASE/'errors.png',dpi=150,facecolor='white')
    plt.close(fig)
if __name__=='__main__':
    event()
    performance()
