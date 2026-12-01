# -*- coding: utf-8 -*-
# E-ZX01: 10yr x 12yr single-product coupling on war transition "prev-present -> present", regions=4.
# calib 424-1603, valid 1604-1903. Models: B0 base(prev+region+trend), ADD(jiazi additive), ADD+k1, PRODUCT(gamma*UV), FREE k1,k11.
import json, math
import numpy as np
d=json.load(open("datasets/war/war.events.json",encoding="utf-8"))
ev=d["events"]
REG={"xian":(34.27,108.95),"chengdu":(30.66,104.06),"beijing":(39.90,116.41),"nanjing":(32.06,118.80)}
names=list(REG.keys())
def nearest(lat,lon):
    best=None;bd=1e9
    for k,(a,b) in REG.items():
        dd=(lat-a)**2+((lon-b)*0.85)**2
        if dd<bd: bd=dd;best=k
    return best,bd
# build presence 424..1903
Y0,Y1=424,1903
pres={k:{y:0 for y in range(Y0,Y1+1)} for k in names}
n_used=0
for e in ev:
    g=e.get("gregorian") or {}; s=g.get("start") or {}; yr=s.get("year")
    if not isinstance(yr,int): 
        yz=(e.get("ganzhi") or {}).get("year")
        continue
    geo=e.get("geo") or {}; 
    try: lat=float(geo.get("lat")); lon=float(geo.get("lon"))
    except: continue
    if not(18<=lat<=45 and 95<=lon<=126): continue   # China-proper guard
    k,bd=nearest(lat,lon)
    if Y0<=yr<=Y1: pres[k][yr]=1; n_used+=1
print("war events used:",n_used)
def p6(t): return (t-1984)%60
def th(t): return 2*math.pi*p6(t)/60
K10=[6,12,18,24,30]; K12=[5,10,15,20,25]
def fourier_cols(k):
    cs,sn=[],[]
    for kk in k:
        if kk==30: cs.append(lambda t,kk=kk: math.cos(kk*th(t))); sn.append(lambda t:0.0)
        else:
            cs.append(lambda t,kk=kk: math.cos(kk*th(t))); sn.append(lambda t,kk=kk: math.sin(kk*th(t)))
    return cs,sn
def build(rows, extrafn):
    X=[]
    for (r,t,prev,y) in rows:
        f=[1.0, prev, 1.0 if r=='chengdu' else 0.0, 1.0 if r=='beijing' else 0.0, 1.0 if r=='nanjing' else 0.0,
           (t-1163)/480.0, ((t-1163)/480.0)**2]
        f.extend(extrafn(t))
        X.append(f)
    return np.array(X)
# additive generators
cs10,sn10=fourier_cols(K10); cs12,sn12=fourier_cols(K12)
addG=cs10+sn10+cs12+sn12
def gen_add(t):
    return [g(t) for g in addG]
def gen_k1(t): return [math.cos(th(t)),math.sin(th(t))]
def gen_k11(t): return [math.cos(11*th(t)),math.sin(11*th(t))]
def rows_for(yrs):
    R=[]
    for k in names:
        for t in yrs:
            if t-1<Y0: continue
            R.append((k,t,pres[k][t-1],pres[k][t]))
    return R
calib=rows_for(range(425,1604)); valid=rows_for(range(1604,1904))
def fit(X,y,lam=1e-3):
    n,p=X.shape; beta=np.zeros(p)
    for _ in range(60):
        eta=X@beta; mu=1/(1+np.exp(-eta)); w=np.clip(mu*(1-mu),1e-6,None)
        W=np.diag(w); H=X.T@W@X+lam*np.eye(p); g=X.T@(y-mu)-lam*beta
        try: step=np.linalg.solve(H,g)
        except: break
        beta+=step
        if np.max(np.abs(step))<1e-8: break
    return beta
def logloss(X,y,beta):
    eta=X@beta; eta=np.clip(eta,-30,30)
    p=1/(1+np.exp(-eta)); p=np.clip(p,1e-6,1-1e-6)
    return -np.mean(y*np.log(p)+(1-y)*np.log(1-p))
def model(rowsF,rowsH,extraF=None):
    # extraF callable(t)->list applied; fit calib, eval valid logloss
    Xc=build(rowsF, gen_add if extraF is None else extraF)
    Xv=build(rowsH, gen_add if extraF is None else extraF)
    yc=np.array([r[3] for r in rowsF],float); yv=np.array([r[3] for r in rowsH],float)
    b=fit(Xc,yc)
    return logloss(Xc,yc,b),logloss(Xv,yv,b),b
# baselines & models
def B0(t): return []
def ADD(t): return gen_add(t)
def ADDk1(t): return gen_add(t)+gen_k1(t)
def ADDk11(t): return gen_add(t)+gen_k11(t)
def FREE(t): return gen_add(t)+gen_k1(t)+gen_k11(t)
res={}
for nm,ef in [("B0",B0),("ADD",ADD),("ADD+k1",ADDk1),("ADD+k11",ADDk11),("FREE_k1k11",FREE)]:
    lc,lv,_=model(calib,valid,ef); res[nm]=(lc,lv)
# PRODUCT: fix U(k=6),V(k=5) from calib ADD fit, then add gamma*UV
badd=model(calib,valid,ADD)[2]
# locate additive coeff indices: build ADD columns: base(7) + addG order = cs10(5)+sn10(5)+cs12(5)+sn12(5)=20; k6 cos at idx 7+0, sin at 7+5; k5 cos at 7+10, sin at 7+15
A6c,A6s=badd[7+0],badd[7+5]; V5c,V5s=badd[7+10],badd[7+15]
# U=A cos(6th+a); represented as A6c*cos6+V? reconstruct amplitude/phase not needed; just compute U(t)=A6c*cos6th+A6s_using? additive U term = b*cos6th + b*sin6th? Actually with both cos&sin basis: U_est(t)=A6c*cos(6th)+A6s_sincoef*sin(6th) where we stored cs10 sin coefficient at 7+5? we must be careful: addG=cs10 then sn10 => cs10[k6] idx0, sn10[k6] idx5. coefficient of that column multiplies sin(6th). So U(t)=beta_cos6*cos6th + beta_sin6*sin6th. Similarly V(t)=beta_cos5*cos5th+beta_sin5*sin5th.
def U(t): return A6c*math.cos(6*th(t))+A6s*math.sin(6*th(t))
def V(t): return V5c*math.cos(5*th(t))+V5s*math.sin(5*th(t))
def PROD(t): return gen_add(t)+[U(t)*V(t)]
lc,lv,bp=model(calib,valid,PROD); res["PRODUCT"]=(lc,lv)
print("\n== E-ZX01 holdout log-loss (calib->valid 1604-1903, n_valid=%d) =="%len(valid))
for nm in ["B0","ADD","ADD+k1","ADD+k11","PRODUCT","FREE_k1k11"]:
    lc,lv=res[nm]; print("  %-10s calib=%.4f  valid=%.4f"%(nm,lc,lv))
# paired year-block bootstrap: dlogloss PRODUCT vs others on valid
ycols=[r[3] for r in valid]
def lossvec(rowsF,extraF):
    Xc=build(rowsF, gen_add if extraF is None else extraF); yc=np.array([r[3] for r in rowsF],float); b=fit(Xc,yc)
    Xv=build(valid, gen_add if extraF is None else extraF); yv=np.array([r[3] for r in valid],float)
    eta=np.clip(Xv@b,-30,30); p=np.clip(1/(1+np.exp(-eta)),1e-6,1-1e-6)
    ll=-(yv*np.log(p)+(1-yv)*np.log(1-p))
    return ll,b
llP,_=lossvec(calib,PROD)
for nm,ef in [("ADD",ADD),("ADD+k1",ADDk1),("FREE_k1k11",FREE)]:
    llO,_=lossvec(calib,ef)
    diff=llP-llO
    yrs=sorted(set(t for (_,t,_,_) in valid)); idx_by={yy:[i for i,(_,t,_,_) in enumerate(valid) if t==yy] for yy in yrs}
    rng=np.random.RandomState(20260616); bs=[]
    for _ in range(2000):
        pick=[]
        for _ in range(len(yrs)): pick.extend(idx_by[yrs[rng.randint(len(yrs))]])
        bs.append(diff[pick].mean())
    lo,hi=np.percentile(bs,[2.5,97.5])
    print("  dLogLoss(PRODUCT-%s)=%.5f  95%%CI[%.5f,%.5f]"%(nm,diff.mean(),lo,hi))
json.dump({k:{"calib":v[0],"valid":v[1]} for k,v in res.items()},open("research/E-ZX01_result_20260616.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("saved research/E-ZX01_result_20260616.json")
