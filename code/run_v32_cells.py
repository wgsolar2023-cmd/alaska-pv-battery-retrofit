# v3.2 additions (2026-12-14). Run after: exec(open('setup23.py').read()); exec(open('sens23.py').read())
# A: PV realisation sensitivity; B: battery failure-rate sensitivity; C: diesel start counts.
import zlib, ctypes
C59=[c for c in C if c not in('Akiachak','Saint Paul','Newtok')]; assert len(C59)==59
e59=[c for c in e if c in C59]; pkv=np.array([I0[x]['pk'] for x in e59])
REG=np.polyfit(np.log(SC.inst_kw[e59].values/pkv),np.log(EU.smallest_kw[e59].values.astype(float)/pkv),1)
S,cov=shapes_fixed(C59)        # as in run_v24_cells.py
def base_of(c):
    i,pk,m,P,L,k=setup(c); U,_=units_for(c,pk)
    b=max((L.sum()/i['kpg']-M.sim(L,P*0,0,0,0,U,0.)[0])/L.sum(),.02); return i,pk,m,P,L,U,b,M.sim(L,P,0,0,0,U,b)[0]
# ---- A
def real(c):
    i,pk,m,P,L,U,b,base=base_of(c); out=[]
    for q in (0.5,0.7,0.85,1.0):
        for o,(r,h) in (('1x/0h',(1,0)),('2x/2h',(2,2)),('3x/4h',(3,4))):
            x=M.sim(L,P*q,r*m,h*m,pk if h else 0,U,b)
            out.append(dict(community=c,realisation=q,opt=o,s=min(U)/pk,save=100*(1-x[0]/base),gal_saved=(base-x[0])/19,base_gal=base/19,price=i['price']))
    return out
with ThreadPoolExecutor(8) as X: RA=pd.DataFrame([r for q in X.map(real,C59) for r in q])
RA.to_csv('pv_realisation.csv',index=False)
# ---- B
HM=730.0
def avail2(rng,med,mtbf_h):
    a=np.ones(M.N,np.uint8); t=rng.exponential(mtbf_h)
    while t<M.N:
        d=med*HM*np.exp(0.8*rng.standard_normal()); a[int(t):int(min(M.N,t+d))]=0
        t=t+d+rng.exponential(mtbf_h)
    return a
def rate(c,nrep=100):
    i,pk,m,P,L,U,b,base=base_of(c); out=[]
    s0=100*(1-M.sim(L,P,3*m,0,0,U,b)[0]/base); s1=100*(1-M.sim(L,P,3*m,4*m,pk,U,b)[0]/base)
    for yrs in (0.5,1.0,2.0):
        rng=np.random.default_rng(zlib.crc32((c+'|mtbf%.1f'%yrs).encode()))
        for md in (1,3,6,12):
            sv=[];av=[]
            for _ in range(nrep):
                a_=avail2(rng,md,8760.0*yrs); sv.append(100*(1-M.sim(L,P,3*m,4*m,pk,U,b,av=a_)[0]/base)); av.append(a_.mean())
            out.append(dict(community=c,mtbf_years=yrs,med=md,save=np.mean(sv),avail=np.mean(av),save_no_storage=s0,save_full=s1,kept=100*(np.mean(sv)-s0)/(s1-s0) if s1>s0 else np.nan,s=min(U)/pk))
    return out
with ThreadPoolExecutor(8) as X: RB=pd.DataFrame([r for q in X.map(rate,C59) for r in q])
RB.to_csv('failure_rate.csv',index=False)
# ---- C
lib5=ctypes.CDLL(W+'/dispatch_starts.so')
def sim5(L,P,r,E,Pb,U,b,a=.007,fmn=.30):
    o=(ctypes.c_double*8)(); u=np.array(U,dtype=float)
    lib5.sim5(ctypes.c_int(M.N),L.ctypes.data_as(M.DP),P.ctypes.data_as(M.DP),ctypes.c_double(r),M.ON.ctypes.data_as(M.UP),M.ONF.ctypes.data_as(M.DP),ctypes.c_int(len(u)),u.ctypes.data_as(M.DP),
              ctypes.c_double(fmn),ctypes.c_double(E),ctypes.c_double(Pb),ctypes.c_double(.949),ctypes.c_double(.949),ctypes.c_double(1.),ctypes.c_double(a),ctypes.c_double(b),o); return list(o)
def starts(c):
    i,pk,m,P,L,U,b,base=base_of(c); out=[]
    for o,(r,h) in (('1x/0h',(1,0)),('2x/2h',(2,2)),('3x/4h',(3,4))):
        x=sim5(L,P,r*m,h*m,pk if h else 0,U,b); y=M.sim(L,P,r*m,h*m,pk if h else 0,U,b)
        assert abs(x[0]-y[0])<1e-6*max(1,y[0])
        out.append(dict(community=c,opt=o,off_h=x[2]/19,starts=x[5]/19,runs_1h=x[6]/19,share_runs_1h=100*x[6]/x[5] if x[5] else np.nan,combo_switch=x[7]/19,under_h=x[4]/19,s=min(U)/pk))
    return out
with ThreadPoolExecutor(8) as X: RC=pd.DataFrame([r for q in X.map(starts,C59) for r in q])
RC.to_csv('diesel_starts.csv',index=False)
