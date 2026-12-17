# Fig. 8: share of storage's saving kept against battery availability. Usage: python make_fig8.py failure_rate.csv fig8_availability.png
import sys, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size":9,"axes.spines.top":False,"axes.spines.right":False,"legend.frameon":False,"savefig.dpi":400,"savefig.bbox":"tight"})
d=pd.read_csv(sys.argv[1])
g=d.groupby(['mtbf_years','med']).agg(av=('avail','median'),k=('kept','median'),lo=('kept',lambda x:x.quantile(.25)),hi=('kept',lambda x:x.quantile(.75))).reset_index()
fig,ax=plt.subplots(figsize=(3.5,3.2)); ax.plot([0.2,1],[20,100],color="#888888",lw=1,ls="--")
for y,mk,col,lab,ms in ((0.5,"s","#B35C00","every 6 months",7.5),(1.0,"o","#1F5FA8","every year",6),(2.0,"^","#2E7D4F","every 2 years",4.5)):
    x=g[g.mtbf_years==y]; ax.errorbar(x.av,x.k,yerr=[x.k-x.lo,x.hi-x.k],fmt=mk,color=col,mfc="none",mew=1.2,ms=ms,lw=1,capsize=2,label=lab)
ax.set_xlabel("Battery availability"); ax.set_ylabel("Share of storage's fuel saving kept (%)"); ax.set_xlim(0.2,1.0); ax.set_ylim(20,100)
ax.legend(title="One failure",loc="upper left"); ax.set_title("Saving kept follows availability",loc="left"); fig.savefig(sys.argv[2])
