# v3.5 addition (2026-12-14): limit on diesel starts per 24 h block. Same session as run_v34_cells.py; dispatch_ops.c now also holds sim7.
import ctypes
lib7=ctypes.CDLL(W+'/dispatch_ops.so')
def sim7(L,P,r,E,Pb,U,b,minrun=1,rsv=0.,resh=1.,maxst=0,a=.007,fmn=.30):
    o=(ctypes.c_double*9)(); u=np.array(U,dtype=float)
    lib7.sim7(ctypes.c_int(M.N),L.ctypes.data_as(M.DP),P.ctypes.data_as(M.DP),ctypes.c_double(r),M.ON.ctypes.data_as(M.UP),M.ONF.ctypes.data_as(M.DP),ctypes.c_int(len(u)),u.ctypes.data_as(M.DP),
              ctypes.c_double(fmn),ctypes.c_double(E),ctypes.c_double(Pb),ctypes.c_double(.949),ctypes.c_double(.949),ctypes.c_double(resh),ctypes.c_double(a),ctypes.c_double(b),ctypes.c_int(minrun),ctypes.c_double(rsv),ctypes.c_int(maxst),o); return list(o)
def lim(c):
    i,pk,m,P,L,U,b,base=base_of(c); out=[]
    for o,(r,h) in (('2x/2h',(2,2)),('3x/4h',(3,4))):
        y=M.sim(L,P,r*m,h*m,pk,U,b)
        for nm,ms in (('base',0),('max4',4),('max2',2),('max1',1)):
            x=sim7(L,P,r*m,h*m,pk,U,b,maxst=ms)
            if nm=='base': assert abs(x[0]-y[0])<1e-6*max(1,y[0])   # no limit: equals sim4
            out.append(dict(community=c,opt=o,case=nm,save=100*(1-x[0]/base),gal_saved=(base-x[0])/19,base_gal=base/19,off_h=x[2]/19,starts=x[5]/19,starts_over_limit=x[8]/19,under_h=x[4]/19,s=min(U)/pk,has_list=c in e59))
    return out
with ThreadPoolExecutor(2) as X: RL=pd.DataFrame([r for q in X.map(lim,C59) for r in q])
RL.to_csv('start_limit.csv',index=False)
