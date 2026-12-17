"""v2.4 driver. Run after: exec(open('setup23.py').read()); exec(open('sens23.py').read())
Produces S1_v24.csv, table4_v24.csv, table5_v24.csv, mc_v24.csv, ident_v24.csv, unit_sweep_v24.csv, calibration_v24.csv."""
import zlib
DROP=['Akiachak','Saint Paul','Newtok']; C59=[c for c in C if c not in DROP]
e59=[c for c in e if c not in DROP]; pkv=np.array([I0[x]['pk'] for x in e59])
REG=np.polyfit(np.log(SC.inst_kw[e59].values/pkv),np.log(EU.smallest_kw[e59].values.astype(float)/pkv),1)
S,cov=shapes_fixed(C59)                                   # month-length and fuel-row corrected shapes
base=runall(C59); base.to_csv('S1_v24.csv',index=False)   # options incl. 3x/0h, existing and +60% unit
lst=[c for c in C59 if c in EU.index]; ex=base[base.units=='existing']
a=ex[(ex.opt=='1x/0h')&ex.community.isin(lst)]; big=sorted(a[a.s>=1-1e-9].community)
t5=runsens(C59,S); t5.to_csv('table5_long_v24.csv',index=False)            # Table 5 cases
sw={f:pd.DataFrame([r for c in big for r in run(c,opts={'none':(0,0),'1x/0h':(1,0)},unit_frac=f)]).query("units=='small'").pivot_table(index='community',columns='opt',values='save')['1x/0h'] for f in(.4,.5,.6,.7,.8)}
pd.DataFrame(sw).to_csv('unit_sweep_v24.csv')
HM=730.0
def avail(rng,med,clock):
    a=np.ones(M.N,np.uint8); t=rng.exponential(8760.0)
    while t<M.N:
        d=med*HM*np.exp(0.8*rng.standard_normal()); a[int(t):int(min(M.N,t+d))]=0
        t=(t+d if clock=='operating' else t)+rng.exponential(8760.0)
    return a
def mc_fixed(c,meds=(1,3,6,12,24),nrep=100):
    i,pk,m,P,L,k=setup(c); U,_=units_for(c,pk)
    b=max((L.sum()/i['kpg']-M.sim(L,P*0,0,0,0,U,0.)[0])/L.sum(),.02); base_=M.sim(L,P,0,0,0,U,b)[0]
    rng=np.random.default_rng(zlib.crc32(c.encode())); out=[]
    for n,Wl in(('existing',U),('small',U if min(U)<=.6*pk+1e-9 else [.6*pk]+U)):
        for o,(r,h) in (('2x/2h',(2,2)),('3x/4h',(3,4))):
            out.append(dict(community=c,units=n,opt=o,clock='none',med=0,save=100*(1-M.sim(L,P,r*m,h*m,pk,Wl,b)[0]/base_),avail=1.0))
            for cl in('operating','calendar'):
                for md in meds:
                    sv=[];av=[]
                    for _ in range(nrep):
                        a_=avail(rng,md,cl); sv.append(100*(1-M.sim(L,P,r*m,h*m,pk,Wl,b,av=a_)[0]/base_)); av.append(a_.mean())
                    out.append(dict(community=c,units=n,opt=o,clock=cl,med=md,save=np.mean(sv),avail=np.mean(av),q10=np.percentile(sv,10),q90=np.percentile(sv,90)))
    return out
with ThreadPoolExecutor(8) as X: pd.DataFrame([r for q in X.map(mc_fixed,C59) for r in q]).to_csv('mc_v24.csv',index=False)
