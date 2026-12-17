"""Load-shape robustness test (Section 3.5, Table 5). Annual energy of each community is unchanged; only the shape is replaced.
Cases: synthetic base; Chugach seasonal + daily shape; the same with its daily deviations stretched so that the winter peak/trough
ratio equals 1.54 or 1.70, the ratios READ FROM CHARTS of two village plants (Noatak, Shungnak), not metered data.
Usage: python run_shape_test.py  (after run_model.py has fetched its inputs) -> shape_test.csv"""
from run_model import *
CH=pd.read_csv(H+'/chugach_shape.csv',index_col=0); MF=CH.month_factor.values; DAY=CH.drop(columns='month_factor').values
tl=T-pd.Timedelta(hours=9); HR,TM=tl.hour.values,tl.month.values; WIN=[11,0,1]
ratio=lambda d:d[WIN].mean(0).max()/d[WIN].mean(0).min()
def stretch(target):
    lo,hi=1.,4.
    for _ in range(50):
        f=(lo+hi)/2
        if ratio(1+f*(DAY-1))<target: lo=f
        else: hi=f
    return 1+f*(DAY-1)
CASES={'synthetic':None,'chugach':DAY,'chart_1.54':stretch(1.54),'chart_1.70':stretch(1.70)}
HS=[0]+[x/2 for x in range(2,17)]
def main2():
    I=inputs(); S=shapes(); e=list(EU.index); pk=np.array([I[c]['pk'] for c in e]); reg=np.polyfit(np.log(SC.inst_kw[e].values/pk),np.log(EU.smallest_kw.values.astype(float)/pk),1); W=np.isin(TM,[12,1,2])
    def one(c):
        i=I[c]; m,pk=i['mean'],i['pk']; P=pv(c); L0,_=load(S.loc[c].values,m,i['lf'])
        if c in EU.index: U=[float(x) for x in str(EU.units_kw[c]).split(',')]
        else: s=float(np.exp(np.polyval(reg,np.log(SC.inst_kw[c]/pk)))); U=[s*pk]*min(6,max(2,int(np.ceil(1.6/s))+1))
        out=[]
        for nm,d in CASES.items():
            if d is None: L=L0
            else: x=MF[mo-1]*d[TM-1,HR]*(1+noise); L=np.ascontiguousarray(x/x.mean()*m)
            b=max((L.sum()/i['kpg']-sim(L,P*0,0,0,0,U,0.)[0])/L.sum(),.02); base=sim(L,P,0,0,0,U,b)[0]; w=np.bincount(HR[W],L[W])/np.bincount(HR[W]); wr=w.max()/w.min()
            for r in(1,2,3):
                for h in HS:
                    if r==1 and h: continue
                    x=sim(L,P,r*m,h*m,pk if h else 0,U,b); g=(base-x[0])/19
                    out.append(dict(community=c,case=nm,pv=r,storage_h=h,winter_ratio=w.max()/w.min(),save=100*(1-x[0]/base),be=(APV*r*m+AB*h*m)/g if g>0 else np.inf))
        return out
    with ThreadPoolExecutor(8) as X: t=pd.DataFrame([r for q in X.map(one,C) for r in q])
    t.round(4).to_csv('shape_test.csv',index=False); s=t[t.storage_h>0]; k=['community','case','pv']
    best=s.loc[s.groupby(k).be.idxmin()].set_index(k).storage_h; top=s[s.storage_h==8].set_index(k).save; z=s.join(top.rename('top'),on=k); h95=z[z.save>=.95*z.top].groupby(k).storage_h.min()
    print('winter peak/trough',t.groupby('case').winter_ratio.median().round(2).to_dict())
    for r,h in((1,0),(2,2),(3,4)):
        q=t[(t.pv==r)&(t.storage_h==h)].pivot(index='community',columns='case',values='save'); dd=q.sub(q['synthetic'],axis=0); print(f'PV {r}x + {h} h: median',q.median().round(2).to_dict(),'| change, median',dd.median().round(2).to_dict(),'| min',dd.min().round(2).to_dict(),'| max',dd.max().round(2).to_dict())
    for nm,v in(('least-cost h (1-8)',best),('h for 95% of the 8 h saving',h95)):
        for r in(2,3):
            q=v.xs(r,level='pv').unstack('case'); print(nm,f'PV {r}x median',q.median().to_dict(),'mean',q.mean().round(2).to_dict(),'| max shift',q.sub(q['synthetic'],axis=0).abs().max().to_dict(),'| n changed >0.5 h',(q.sub(q['synthetic'],axis=0).abs()>.5).sum().to_dict(),'| n at 1 h',(q==1).sum().to_dict())
if __name__=='__main__': main2()
