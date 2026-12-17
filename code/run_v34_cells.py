# v3.4 addition (2026-12-14): operating constraints. Run in the same session as run_v32_cells.py (needs C59, e59, base_of, M, W).
# cc -O3 -shared -fPIC -o dispatch_ops.so dispatch_ops.c
import ctypes
lib6=ctypes.CDLL(W+'/dispatch_ops.so')
def sim6(L,P,r,E,Pb,U,b,minrun=1,rsv=0.,resh=1.,a=.007,fmn=.30):
    o=(ctypes.c_double*8)(); u=np.array(U,dtype=float)
    lib6.sim6(ctypes.c_int(M.N),L.ctypes.data_as(M.DP),P.ctypes.data_as(M.DP),ctypes.c_double(r),M.ON.ctypes.data_as(M.UP),M.ONF.ctypes.data_as(M.DP),ctypes.c_int(len(u)),u.ctypes.data_as(M.DP),
              ctypes.c_double(fmn),ctypes.c_double(E),ctypes.c_double(Pb),ctypes.c_double(.949),ctypes.c_double(.949),ctypes.c_double(resh),ctypes.c_double(a),ctypes.c_double(b),ctypes.c_int(minrun),ctypes.c_double(rsv),o); return list(o)
OPT=(('1x/0h',(1,0)),('2x/2h',(2,2)),('3x/4h',(3,4)),('3x/0h',(3,0)))
# name, minimum run time (h), spinning reserve as a fraction of PV output (no storage), stored reserve before diesel-off (h of load)
CASES=[('base',1,0.,1.),('minrun2',2,0.,1.),('minrun4',4,0.,1.),('minrun6',6,0.,1.),('reserve2h',1,0.,2.),('minrun4_reserve2h',4,0.,2.),('spin50',1,.5,1.),('spin100',1,1.,1.)]
def ops(c):
    i,pk,m,P,L,U,b,base=base_of(c); out=[]
    for o,(r,h) in OPT:
        y=M.sim(L,P,r*m,h*m,pk if h else 0,U,b)
        for nm,mr,rs,rh in CASES:
            if h==0 and not nm.startswith(('base','spin')): continue
            if h>0 and nm.startswith('spin'): continue
            x=sim6(L,P,r*m,h*m,pk if h else 0,U,b,mr,rs,rh)
            if nm=='base': assert abs(x[0]-y[0])<1e-6*max(1,y[0])   # base case equals sim4
            out.append(dict(community=c,opt=o,case=nm,save=100*(1-x[0]/base),gal_saved=(base-x[0])/19,base_gal=base/19,off_h=x[2]/19,starts=x[5]/19,share_runs_1h=100*x[6]/x[5] if x[5] else np.nan,under_h=x[4]/19,s=min(U)/pk,has_list=c in e59))
    return out
with ThreadPoolExecutor(2) as X: RO=pd.DataFrame([r for q in X.map(ops,C59) for r in q])
RO.to_csv('operating_constraints.csv',index=False)
