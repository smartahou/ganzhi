# -*- coding: utf-8 -*-
# E-ZX02: drought interruption -> next-year war. MADA JJA PDSI, 4 regions cos(lat) weighted. calib 1304-1603, valid 1604-1903.
import json, math
import numpy as np
# --- MADA ---
raw=np.genfromtxt("research/mada/jja-mada.txt",skip_header=1)
years=raw[:,0].astype(int); P=raw[:,1:]
xy=np.loadtxt("research/mada/jja-mada-xy.txt")   # cols: lon,lat
lon=xy[:,0]; lat=xy[:,1]
REG={"xian":(34.27,108.95),"chengdu":(30.66,104.06),"beijing":(39.90,116.41),"nanjing":(32.06,118.80)}
def region_series(lat0,lon0,rad=4.5):
    m=(np.abs(lat-lat0)<=rad)&(np.abs(lon-lon0)<=rad*1.4)
    idx=np.where(m)[0]
    if len(idx)==0:  # expand
        d=(lat-lat0)**2+(lon-lon0)**2; idx=np.argsort(d)[:3]
    w=np.cos(np.radians(lat[idx]))
    out={}
    for r,yy in enumerate(years):
        v=P[r,idx]; ok=v>-90
        if ok.sum()>=1:
            out[int(yy)]=float(np.sum(w[ok]*v[ok])/np.sum(w[ok]))
        else: out[int(yy)]=np.nan
    return out,len(idx)
regP={}; gridcount={}
for k,(a,b) in REG.items():
    s,n=region_series(a,b); regP[k]=s; gridcount[k]=n
print("grid pts per region:",gridcount)
# drought binary
def is_series(s,yrs):
    out={}
    for y in yrs:
        val=s.get(y,np.nan); out[y]= (val<=-1.0) if (val==val) else None
    return out
# --- war presence (same mapping as E-ZX01) ---
d=json.load(open("datasets/war/war.events.json",encoding="utf-8"))
def nearest(la,lo):
    best=None;bd=1e9
    for k,(a,b) in REG.items():
        dd=(la-a)**2+((lo-b)*0.85)**2
        if dd<bd: bd=dd;best=k
    return best
Y0,Y1=1300,1903
pres={k:{y:0 for y in range(Y0,Y1+1)} for k in REG}
for e in d["events"]:
    s=e.get("gregorian") or {}; st=s.get("start") or {}; yr=st.get("year")
    if not isinstance(yr,int): continue
    g=e.get("geo") or {}
    try: la=float(g.get("lat")); lo=float(g.get("lon"))
    except: continue
    if not(18<=la<=45 and 95<=lo<=126): continue
    if Y0<=yr<=Y1: pres[nearest(la,lo)][yr]=1
# --- build dataset: predict war_t from drought x=t-3,y=t-2,z=t-1 ; need 3 prior summers + prev_war ---
names=list(REG.keys())
drought={k:is_series(regP[k],range(Y0,Y1+1)) for k in names}
rows=[]
for k in names:
    for t in range(Y0+3,Y1+1):
        x=drought[k][t-3]; y=drought[k][t-2]; z=drought[k][t-1]
        if x is None or y is None or z is None: continue
        rows.append({"r":k,"t":t,"x":int(x),"y":int(y),"z":int(z),
                     "prev":pres[k][t-1],"war":pres[k][t],
                     "mx":regP[k][t-3],"my":regP[k][t-2],"mz":regP[k][t-1]})
print("dataset rows:",len(rows))
calib=[o for o in rows if 1304<=o["t"]<=1603]
valid=[o for o in rows if 1604<=o["t"]<=1903]
print("calib",len(calib),"valid",len(valid))
def fit(X,yv,lam=1e-3):
    n,p=X.shape; beta=np.zeros(p)
    for _ in range(80):
        eta=X@beta; mu=1/(1+np.exp(-eta)); w=np.clip(mu*(1-mu),1e-6,None)
        H=X.T@(X*w[:,None])+lam*np.eye(p); g=X.T@(yv-mu)-lam*beta
        try: step=np.linalg.solve(H,g)
        except: break
        beta+=step
        if np.max(np.abs(step))<1e-9: break
    return beta
def design(rows,feats):
    X=[]
    for o in rows:
        f=[1.0]
        for nm in feats: f.append(o[nm])
        f+=[1.0 if o["r"]=='chengdu' else 0.0,1.0 if o["r"]=='beijing' else 0.0,1.0 if o["r"]=='nanjing' else 0.0]
        X.append(f)
    return np.array(X),np.array([o["war"] for o in rows],float)
def logloss(X,b,y):
    eta=np.clip(X@b,-30,30); p=np.clip(1/(1+np.exp(-eta)),1e-6,1-1e-6)
    return -np.mean(y*np.log(p)+(1-y)*np.log(1-p))
# Saturated cell model on calib: 7 cell dummies (ref 000) + region + prev
def cellidx(o): return o["x"]*4+o["y"]*2+o["z"]
def dcell(o,c): return 1.0 if cellidx(o)==c else 0.0
Xc=[]; yc=[]
CELLS=[1,2,3,4,5,6,7]  # exclude 000=0
for o in calib:
    f=[1.0]+[dcell(o,c) for c in CELLS]+[o["prev"]]+[1.0 if o["r"]=='chengdu' else 0.0,1.0 if o["r"]=='beijing' else 0.0,1.0 if o["r"]=='nanjing' else 0.0]
    Xc.append(f); yc.append(o["war"])
Xc=np.array(Xc); yc=np.array(yc,float); bsat=fit(Xc,yc)
coef={0:0.0}
for j,c in enumerate(CELLS): coef[c]=bsat[1+j]
def L(c): return coef[c]
Ic=L(3)-L(2)-L(1)+L(0)        # 011-010-001+000
Ig=L(5)-L(4)-L(1)+L(0)        # 101-100-001+000
print("\n== E-ZX02 saturated contrasts (calib) ==")
print("  I_c (011-010-001+000) = %.4f"%Ic)
print("  I_g (101-100-001+000) = %.4f"%Ig)
# Models holdout
def gen_ind(o): return [o["x"],o["y"],o["z"]]
def gen_consec(o): return [o["x"],o["y"],o["z"], 1.0 if(cellidx(o)==3) else 0.0]      # +gamma on 011
def gen_resid(o):  return [o["x"],o["y"],o["z"], 1.0 if(cellidx(o)==3) else 0.0, 1.0 if(cellidx(o)==5) else 0.0]  # 011,101
def gen_cont(o):  return [o["mx"],o["my"],o["mz"]]
def run(fn):
    def dm(rows):
        X=[];Y=[]
        for o in rows:
            f=[1.0]+fn(o)+[o["prev"],1.0 if o["r"]=='chengdu' else 0.0,1.0 if o["r"]=='beijing' else 0.0,1.0 if o["r"]=='nanjing' else 0.0]
            X.append(f);Y.append(o["war"])
        return np.array(X),np.array(Y,float)
    Xc,yc=dm(calib);Xv,yv=dm(valid); b=fit(Xc,yc)
    return logloss(Xc,b,yc),logloss(Xv,b,yv)
res={}
for nm,fn in [("M_ind",gen_ind),("M_consec",gen_consec),("M_resid",gen_resid),("M_cont",gen_cont)]:
    lc,lv=run(fn); res[nm]=(lc,lv)
print("\n== E-ZX02 holdout log-loss (calib->valid) ==")
for nm in ["M_ind","M_consec","M_resid","M_cont"]:
    lc,lv=res[nm]; print("  %-9s calib=%.4f valid=%.4f"%(nm,lc,lv))
# year-block bootstrap dlogloss M_consec - M_ind
yrs=sorted(set(o["t"] for o in valid)); idx_by={yy:[i for i,o in enumerate(valid) if o["t"]==yy] for yy in yrs}
def lvec(fn):
    def dm(rows):
        X=[];Y=[]
        for o in rows:
            f=[1.0]+fn(o)+[o["prev"],1.0 if o["r"]=='chengdu' else 0.0,1.0 if o["r"]=='beijing' else 0.0,1.0 if o["r"]=='nanjing' else 0.0]
            X.append(f);Y.append(o["war"])
        return np.array(X),np.array(Y,float)
    Xc,yc=dm(calib); Xv,yv=dm(valid); b=fit(Xc,yc)
    eta=np.clip(Xv@b,-30,30); p=np.clip(1/(1+np.exp(-eta)),1e-6,1-1e-6)
    return -(yv*np.log(p)+(1-yv)*np.log(1-p))
lC=lvec(gen_consec); lI=lvec(gen_ind); diff=lC-lI
rng=np.random.RandomState(20260616); bs=[]
for _ in range(2000):
    pick=[]
    for _ in range(len(yrs)): pick.extend(idx_by[yrs[rng.randint(len(yrs))]])
    bs.append(diff[pick].mean())
lo,hi=np.percentile(bs,[2.5,97.5])
print("\n  dLogLoss(M_consec - M_ind) = %.5f 95%%CI[%.5f,%.5f]"%(diff.mean(),lo,hi))
json.dump({"Ic":Ic,"Ig":Ig,"logloss":{k:{"calib":v[0],"valid":v[1]} for k,v in res.items()},
           "d_consec_minus_ind":{"mean":float(diff.mean()),"ci":[float(lo),float(hi)]},
           "n_calib":len(calib),"n_valid":len(valid),"grid":gridcount},
          open("research/E-ZX02_result_20260616.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("saved research/E-ZX02_result_20260616.json")
