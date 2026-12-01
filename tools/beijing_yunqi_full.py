# -*- coding: utf-8 -*-
# Beijing GHCN 54511: full reproducible Yun-Qi (Liu Qi) vs temperature study.
# Aggregates DAILY data to the 6 Yun-Qi steps per Yun-Qi year, removes step climatology
# and long-term trend, then compares models with year-cluster bootstrap (handles autocorrelation).
import urllib.request, json, math
import numpy as np
from scipy import stats
from collections import defaultdict

URL="https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/CHM00054511.dly"
try:
    raw=urllib.request.urlopen(URL,timeout=120).read().decode("ascii","ignore")
    src="fetched"
except Exception:
    raw=open("research/ghcn_54511.dly","r",encoding="ascii").read(); src="local"

# ---- parse daily TMAX/TMIN ----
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

# ---- Yun-Qi year and 6-step assignment (boundaries: DaHan start, ~4 solar terms/step) ----
# Gregorian approx boundary dates: DaHan Jan20, ChunFen Mar20, XiaoMan May21, DaShu Jul23, QiuFen Sep23, XiaoXue Nov22.
def step_of(m,d):
    if (m,d)<(3,20): return 1
    if (m,d)<(5,21): return 2
    if (m,d)<(7,23): return 3
    if (m,d)<(9,23): return 4
    if (m,d)<(11,22): return 5
    return 6
def assign(y,m,d):
    if (m,d)<(1,20): return (y-1,6)   # before DaHan belongs to previous Yun-Qi year, step 6
    return (y,step_of(m,d))
acc=defaultdict(list)
for y,m,d,t in days:
    yy,st=assign(y,m,d); acc[(yy,st)].append(t)
samples=[]  # (yunyear, step, meanT, ndays)
for (yy,st),ts in acc.items():
    if len(ts)>=40: samples.append((yy,st,float(np.mean(ts)),len(ts)))
samples.sort()
print("source=%s  raw daily obs=%d  step-samples=%d"%(src,len(days),len(samples)))

# ---- Yun-Qi attributes ----
# C order: [jueyin, shaoyin, taiyin, shaoyang, yangming, taiyang]
def gz(y): return (y-1984)%12,(y-1984)%10
def sitian(z): return [1,2,3,4,5,0][z%6]
def guest_of(yy,st):
    z,t=gz(yy); s=sitian(z); return (s+st-3)%6
def taiguo_of(yy):
    z,t=gz(yy); return 1 if t in (0,2,4,6,8) else 0  # yang stem = tai-guo(太过)
GQNAME=["jueyin","shaoyin","taiyin","shaoyang","yangming","taiyang"]

Y=np.array([s[2] for s in samples]); step=np.array([s[1] for s in samples]); year=np.array([s[0] for s in samples],float)
gq=np.array([guest_of(s[0],s[1]) for s in samples]); tai=np.array([taiguo_of(s[0]) for s in samples])
n=len(Y)
print("analysis Yun-Qi years: %d..%d ; per-step counts: %s"%(int(min(year)),int(max(year)),{k:int((step==k).sum()) for k in range(1,7)}))

def dummies(x):
    cats=sorted(set(x.tolist()))
    if len(cats)<2: return np.zeros((len(x),0)),cats
    return np.column_stack([(x==c).astype(float) for c in cats[:-1]]),cats
Sd,_=dummies(step); Gd,_=dummies(gq)
one=np.ones((n,1))
def fit(X,y=Y):
    co=np.linalg.lstsq(X,y,rcond=None)[0]; r=y-X@co; sse=float(r@r); k=X.shape[1]
    aic=n*math.log(sse/n)+2*k; return co,sse,aic,k,r
X0=np.column_stack([one,Sd])
X1=np.column_stack([one,Sd,year])
X2=np.column_stack([one,Sd,year,Gd])
X3=np.column_stack([one,Sd,year,tai])
X4=np.column_stack([one,Sd,year,Gd,tai])
models={"M0 step":{"X":X0},"M1 step+year":{"X":X1},"M2 +keqi":{"X":X2},"M3 +taiguo":{"X":X3},"M4 +keqi+taiguo":{"X":X4}}
print("\n== model comparison (AIC; lower better) ==")
res={}
for name,mo in models.items():
    co,sse,aic,k,r=fit(mo["X"]); res[name]=(co,sse,aic,k,r); print("  %-16s k=%d sse=%.2f AIC=%.2f"%(name,k,sse,aic))
co1,_,_,_,r1=res["M1 step+year"]
print("long-term trend slope via M1: %.4f C/yr"%co1[6])  # intercept +5 stepdum -> year at index 6
def Ftest(Xr,Xf):
    _,s0,_,k0,_=fit(Xr); _,s1,_,k1,_=fit(Xf)
    df1=k1-k0; df2=n-k1; F=((s0-s1)/df1)/(s1/df2); p=stats.f.sf(F,df1,df2); return F,p,df1,df2,s0,s1
print("\n== nested F-tests (naive iid) ==")
Fg,pg,d1,d2,s0,s1=Ftest(X1,X2); print("  keqi beyond step+year: F(%d,%d)=%.3f p=%.4f  R2gain=%.4f"%(d1,d2,Fg,pg,(s0-s1)/s0))
Ft,pt,d1,d2,s0,s1=Ftest(X1,X3); print("  taiguo beyond step+year: F(%d,%d)=%.3f p=%.4f  R2gain=%.4f"%(d1,d2,Ft,pt,(s0-s1)/s0))
Fb,pb,d1,d2,s0,s1=Ftest(X1,X4); print("  both beyond step+year:  F(%d,%d)=%.3f p=%.4f"%(d1,d2,Fb,pb))

# ---- autocorrelation of M1 residuals (ordered by year,step) ----
order=np.lexsort((step,year)); r=r1[order]
ac1=np.corrcoef(r[:-1],r[1:])[0,1]
# same-year across-step corr
byyear=defaultdict(list)
for i in np.argsort(year): byyear[year[i]].append(r1[i])
pair=[]; 
for yy,rs in byyear.items():
    for a in range(len(rs)):
        for b in range(a+1,len(rs)): pair.append((rs[a],rs[b]))
pair=np.array(pair); within=np.corrcoef(pair[:,0],pair[:,1])[0,1] if len(pair)>2 else float("nan")
print("\n== time-series dependence ==  lag-1 ACF(ordered step)=%.3f ; within-year across-step r=%.3f"%(ac1,within))

# ---- year-cluster bootstrap (handles autocorrelation/clustering) ----
yrs=sorted(set(year.tolist())); rng=np.random.RandomState(20260616)
B=1000; aicgain_keqi=[]; aicgain_tai=[]; kgroup={}
for b in range(B):
    sel=[]
    for _ in range(len(yrs)):
        sel.extend([i for i in range(n) if year[i]==yrs[rng.randint(len(yrs))]])
    sel=np.array(sel)
    Yb=Y[sel]
    def fitb(X): 
        co=np.linalg.lstsq(X[sel],Yb,rcond=None)[0]; rb=Yb-X[sel]@co; return float(rb@rb),X.shape[1]
    s0,_=fitb(X1); a0=n*math.log(s0/n)+2*X1.shape[1]
    s2,_=fitb(X2); a2=n*math.log(s2/n)+2*X2.shape[1]
    s3,_=fitb(X3); a3=n*math.log(s3/n)+2*X3.shape[1]
    aicgain_keqi.append(a0-a2); aicgain_tai.append(a0-a3)
def ci(a): 
    a=np.array(a); return float(np.percentile(a,2.5)),float(np.percentile(a,97.5))
lk=ci(aicgain_keqi); lt=ci(aicgain_tai)
print("\n== year-cluster bootstrap (1000) : AIC gain vs M1, 95%% CI ==")
print("  keqi   AICgain mean=%.2f CI(%.2f,%.2f)  (>0 favors keqi)"%(np.mean(aicgain_keqi),lk[0],lk[1]))
print("  taiguo AICgain mean=%.2f CI(%.2f,%.2f)  (>0 favors taiguo)"%(np.mean(aicgain_tai),lt[0],lt[1]))

# ---- per-keqi category detrended mean (M1 residual) with cluster-bootstrap CI ----
print("\n== per guest-qi detrended mean T residual (C) with year-cluster 95%% CI ==")
per={}
for g in range(6):
    idx=np.where(gq==g)[0]; est=float(r1[idx].mean())
    boot=[]
    for b in range(B):
        pick=[]
        for _ in range(len(yrs)): pick.extend([i for i in idx if year[i]==yrs[rng.randint(len(yrs))]])
        if pick: boot.append(r1[pick].mean())
    lo,hi=np.percentile(boot,[2.5,97.5]); per[GQNAME[g]]={"mean":round(est,3),"n":int(len(idx)),"ci":[round(float(lo),3),round(float(hi),3)]}
    print("  %-9s n=%3d mean=%+.3f CI(%+.3f,%+.3f)"%(GQNAME[g],len(idx),est,lo,hi))

out={"source":src,"yunqi_years":[int(min(year)),int(max(year))],"n_step_samples":n,
 "per_step_counts":{k:int((step==k).sum()) for k in range(1,7)},
 "boundaries":"DaHan Jan20 start; approx solar-term dates 03-20/05-21/07-23/09-23/11-22; Yun-Qi year=Gregorian year of LiChun",
 "trend_C_per_yr":float(co1[6]),
 "model_AIC":{k:round(res[k][2],3) for k in models},
 "nested_F":{"keqi":{"F":float(Fg),"p":float(pg)},"taiguo":{"F":float(Ft),"p":float(pt)},"both":{"F":float(Fb),"p":float(pb)}},
 "autocorr":{"lag1_ordered":float(ac1),"within_year_across_step":float(within)},
 "bootstrap":{"keqi_AICgain_mean":float(np.mean(aicgain_keqi)),"keqi_CI":lk,"taiguo_AICgain_mean":float(np.mean(aicgain_tai)),"taiguo_CI":lt},
 "per_guest_qi":per}
json.dump(out,open("research/beijing_yunqi_full_20260616.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
# save step samples
with open("research/beijing_step_samples.csv","w",encoding="utf-8") as f:
    f.write("yunyear,step,meanT,ndays,guest_qi,taiguo\n")
    for (yy,st,mt,nd),g,tg in zip(samples,gq,tai): f.write("%d,%d,%.3f,%d,%s,%d\n"%(yy,st,mt,nd,GQNAME[g],tg))
print("\nsaved research/beijing_yunqi_full_20260616.json ; research/beijing_step_samples.csv")
