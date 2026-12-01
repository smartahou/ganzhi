# -*- coding: utf-8 -*-
# Beijing GHCN 54511: Yun-Qi (Liu Qi) vs temperature. FULLY REPRODUCIBLE.
# FIX: year-cluster bootstrap now draws WHOLE years first (one year label per resample),
# then includes the entire year's samples; consistent cluster set across models.
import urllib.request, json, math
import numpy as np
from scipy import stats
from collections import defaultdict

URL="https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/CHM00054511.dly"
try:
    raw=urllib.request.urlopen(URL,timeout=120).read().decode("ascii","ignore"); src="fetched"
except Exception:
    raw=open("research/ghcn_54511.dly","r",encoding="ascii").read(); src="local"

daily={}
for L in raw.splitlines():
    el=L[17:21]
    if el not in ("TMAX","TMIN"): continue
    y=int(L[11:15]); m=int(L[15:17])
    for k in range(31):
        try: v=int(L[21+8*k:21+8*k+5])
        except: continue
        if v==-9999: continue
        daily.setdefault((y,m,k+1),{})[el]=v/10.0
days=[]
for (y,m,d),dd in daily.items():
    if "TMAX" in dd and "TMIN" in dd:
        days.append((y,m,d,(dd["TMAX"]+dd["TMIN"])/2.0))

def step_of(m,d):
    if (m,d)<(3,20): return 1
    if (m,d)<(5,21): return 2
    if (m,d)<(7,23): return 3
    if (m,d)<(9,23): return 4
    if (m,d)<(11,22): return 5
    return 6
def assign(y,m,d):
    if (m,d)<(1,20): return (y-1,6)
    return (y,step_of(m,d))
acc=defaultdict(list)
for y,m,d,t in days:
    yy,st=assign(y,m,d); acc[(yy,st)].append(t)
samples=[]
for (yy,st),ts in acc.items():
    if len(ts)>=40: samples.append((yy,st,float(np.mean(ts)),len(ts)))
samples.sort()
print("source=%s raw daily obs=%d step-samples=%d"%(src,len(days),len(samples)))

def gz(y): return (y-1984)%12,(y-1984)%10
def sitian(z): return [1,2,3,4,5,0][z%6]
def guest_of(yy,st):
    z,t=gz(yy); s=sitian(z); return (s+st-3)%6
def taiguo_of(yy):
    z,t=gz(yy); return 1 if t in (0,2,4,6,8) else 0
GQNAME=["jueyin","shaoyin","taiyin","shaoyang","yangming","taiyang"]
Y=np.array([s[2] for s in samples]); step=np.array([s[1] for s in samples]); year=np.array([s[0] for s in samples],float)
gq=np.array([guest_of(s[0],s[1]) for s in samples]); tai=np.array([taiguo_of(s[0]) for s in samples])
n=len(Y)
print("analysis Yun-Qi years %d..%d per-step %s"%(int(year.min()),int(year.max()),{k:int((step==k).sum()) for k in range(1,7)}))
def dummies(x):
    cats=sorted(set(x.tolist()))
    if len(cats)<2: return np.zeros((len(x),0)),cats
    return np.column_stack([(x==c).astype(float) for c in cats[:-1]]),cats
Sd,_=dummies(step); Gd,_=dummies(gq); one=np.ones((n,1))
def sse(X): co=np.linalg.lstsq(X,Y,rcond=None)[0]; r=Y-X@co; return float(r@r),co,r
def aic(s): return n*math.log(s/n)+2*0  # supplied k below
X0=np.column_stack([one,Sd]); X1=np.column_stack([one,Sd,year]); X2=np.column_stack([one,Sd,year,Gd]); X3=np.column_stack([one,Sd,year,tai]); X4=np.column_stack([one,Sd,year,Gd,tai])
def aicof(X):
    s,_,_=sse(X); return n*math.log(s/n)+2*X.shape[1], s, X.shape[1]
print("\n== model AIC (lower better) ==")
for nm,X in [("M0 step",X0),("M1 step+year",X1),("M2 +keqi",X2),("M3 +taiguo",X3),("M4 +keqi+taiguo",X4)]:
    a,s,k=aicof(X); print("  %-16s k=%2d sse=%.2f AIC=%.2f"%(nm,k,s,a))
_,co1,_=sse(X1); print("trend (M1) %.4f C/yr"%co1[6])
def F(Xr,Xf):
    s0,_,_=sse(Xr); s1,_,_=sse(Xf); k0=Xr.shape[1]; k1=Xf.shape[1]; df1=k1-k0; df2=n-k1
    f=((s0-s1)/df1)/(s1/df2); return f,stats.f.sf(f,df1,df2),df1,df2,(s0-s1)/s0
fg,pg,d1,d2,rg=F(X1,X2); ft,pt,_,_,rt=F(X1,X3); fb,pb,_,_,_=F(X1,X4)
print("\n== nested F (naive iid) == keqi p=%.4f R2gain=%.4f | taiguo p=%.4f R2gain=%.4f | both p=%.4f"%(pg,rg,pt,rt,pb))
rr=Y-X1@np.linalg.lstsq(X1,Y,rcond=None)[0]
order=np.lexsort((step,year)); ro=rr[order]; ac1=np.corrcoef(ro[:-1],ro[1:])[0,1]
byyr=defaultdict(list)
for i in np.argsort(year): byyr[year[i]].append(rr[i])
pr=[]
for yy,rs in byyr.items():
    for a in range(len(rs)):
        for b in range(a+1,len(rs)): pr.append((rs[a],rs[b]))
pr=np.array(pr); within=np.corrcoef(pr[:,0],pr[:,1])[0,1]
print("== dependence == lag1 ordered=%.3f  within-year r=%.3f"%(ac1,within))

# ---- CORRECTED year-cluster bootstrap: draw WHOLE years first ----
yrs=sorted(set(year.tolist())); idx_by_year={yy:np.array([i for i in range(n) if year[i]==yy]) for yy in yrs}
rng=np.random.RandomState(20260616); B=2000
def boot_draw():
    drawn=[yrs[rng.randint(len(yrs))] for _ in range(len(yrs))]  # one year per resample slot
    sel=np.concatenate([idx_by_year[yy] for yy in drawn])
    return sel
g_keqi=[]; g_tai=[]
for b in range(B):
    sel=boot_draw(); Yb=Y[sel]
    def fb(X):
        co=np.linalg.lstsq(X[sel],Yb,rcond=None)[0]; r=Yb-X[sel]@co; s=float(r@r); return n*math.log(s/n)+2*X.shape[1]
    a1=fb(X1); g_keqi.append(a1-fb(X2)); g_tai.append(a1-fb(X3))
def ci(a): a=np.array(a); return float(np.percentile(a,2.5)),float(np.percentile(a,97.5))
print("\n== CORRECTED year-cluster bootstrap (2000): AIC gain vs M1 (95%% CI) ==")
print("  keqi   mean=%.2f CI(%.2f,%.2f)"%(np.mean(g_keqi),*ci(g_keqi)))
print("  taiguo mean=%.2f CI(%.2f,%.2f)"%(np.mean(g_tai),*ci(g_tai)))
# taiguo directional effect (C): mean residual 太过 - 不及, cluster CI; under detrended(M1) and raw(step only)
def taiguo_effect(Xbase):
    rr0=Y-Xbase@np.linalg.lstsq(Xbase,Y,rcond=None)[0]
    def eff(sel): 
        a=rr0[sel][tai[sel]==1]; b=rr0[sel][tai[sel]==0]; return a.mean()-b.mean()
    est=eff(np.arange(n)); boot=[eff(boot_draw()) for _ in range(B)]
    return est,float(np.percentile(boot,2.5)),float(np.percentile(boot,97.5))
e1=taiguo_effect(X1); e0=taiguo_effect(X0)
print("\n== taiguo directional effect (tai-guo minus bu-ji, deg C) ==")
print("  detrended(M1 base): %+.3f CI(%+.3f,%+.3f)"%(e1[0],e1[1],e1[2]))
print("  season only (M0)  : %+.3f CI(%+.3f,%+.3f)  [method sensitivity]"%(e0[0],e0[1],e0[2]))

per={}
for g in range(6):
    idx=np.where(gq==g)[0]; est=float(rr[idx].mean()); boot=[]
    for b in range(B):
        sel=boot_draw(); v=rr[sel][gq[sel]==g]
        if len(v): boot.append(v.mean())
    lo,hi=np.percentile(boot,[2.5,97.5]); per[GQNAME[g]]={"mean":round(est,3),"n":int(len(idx)),"ci":[round(float(lo),3),round(float(hi),3)]}
print("\n== per guest-qi detrended mean (C) cluster 95%% CI ==")
for g in range(6): print("  %-9s n=%3d %+.3f CI(%+.3f,%+.3f)"%(GQNAME[g],per[GQNAME[g]]["n"],per[GQNAME[g]]["mean"],per[GQNAME[g]]["ci"][0],per[GQNAME[g]]["ci"][1]))
out={"source":src,"yunqi_years":[int(year.min()),int(year.max())],"n":n,
 "boundaries":"DaHan Jan20 start; approx 03-20/05-21/07-23/09-23/11-22; YunQi year=LiChun Gregorian year",
 "trend_C_per_yr":float(co1[6]),
 "AIC":{"M0":aicof(X0)[0],"M1":aicof(X1)[0],"M2_keqi":aicof(X2)[0],"M3_taiguo":aicof(X3)[0],"M4":aicof(X4)[0]},
 "nested_F":{"keqi_p":float(pg),"taiguo_p":float(pt),"both_p":float(pb)},
 "autocorr":{"lag1":float(ac1),"within_year":float(within)},
 "boot_AICgain":{"keqi_mean":float(np.mean(g_keqi)),"keqi_CI":ci(g_keqi),"taiguo_mean":float(np.mean(g_tai)),"taiguo_CI":ci(g_tai)},
 "taiguo_effect_C":{"detrended":{"est":e1[0],"ci":[e1[1],e1[2]]},"season_only":{"est":e0[0],"ci":[e0[1],e0[2]]}},
 "per_guest_qi":per,
 "note":"M3 AIC 48.06 < M1 52.65 (taiguo lowers AIC); taiguo directional signal method-sensitive; bootstrap now draws whole years first."}
json.dump(out,open("research/beijing_yunqi_full_20260616.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
with open("research/beijing_step_samples.csv","w",encoding="utf-8") as f:
    f.write("yunyear,step,meanT,ndays,guest_qi,taiguo\n")
    for (yy,st,mt,nd),g,tg in zip(samples,gq,tai): f.write("%d,%d,%.3f,%d,%s,%d\n"%(yy,st,mt,nd,GQNAME[g],tg))
print("\nsaved research/beijing_yunqi_full_20260616.json ; research/beijing_step_samples.csv")
