# -*- coding: utf-8 -*-
import struct, json, math, datetime
import numpy as np
raw=open("research/mada/Archigos_4.1.dta","rb").read(); EK='<'
a=raw.find(b"<variable_types>")+len("<variable_types>"); b=raw.find(b"</variable_types>"); K=(b-a)//2
inn=raw.find(b"<N>")+3; N=struct.unpack(EK+'i',raw[inn:inn+4])[0]
types=[struct.unpack(EK+'H',raw[a+2*i:a+2*i+2])[0] for i in range(K)]
vn=raw.find(b"<varnames>")+len("<varnames>"); names=[raw[vn+i*129:vn+i*129+129].split(b"\x00")[0].decode('latin-1') for i in range(K)]
def width(t):
    if 1<=t<=2045: return t
    if t==32768: return 8
    return {65530:1,65529:2,65528:4,65527:4,65526:8}[t]
ws=[width(t) for t in types]; RL=sum(ws); dat=raw.find(b"<data>")+len("<data>")
idx={nm:i for i,nm in enumerate(names)}
def col(nm):
    i=idx[nm]; off=dat+sum(ws[:i]); w=ws[i]; t=types[i]; out=[]
    for r in range(N):
        p=off+r*RL
        if 1<=t<=2045: out.append(raw[p:p+w].split(b"\x00")[0].decode('latin-1'))
        elif t==32768: out.append(None)
        else:
            fmt={65530:'b',65529:'h',65528:'i',65527:'f',65526:'d'}[t]; out.append(struct.unpack(EK+fmt,raw[p:p+w])[0])
    return out
obsid=col("obsid"); start=col("startdate"); end=col("enddate"); exit_=col("exit")
A={obsid[i]:(start[i],end[i],exit_[i]) for i in range(N)}
roster=json.load(open("codex-research/E-ZT01覆盖与名册.json",encoding="utf-8"))
def add_years(ds,yr):
    y,m,d=map(int,ds.split("-")); 
    try: return datetime.date(y+yr,m,d)
    except: return datetime.date(y+yr,2,28)
competing={"Regular","Natural Death","Retired Due to Ill Health","Foreign"}; unknown={"Unknown","Suicide"}
def outcome(m):
    oid=m["id"]
    if oid not in A: return None
    sd,ed,ex=A[oid]
    if not sd: return None
    def todate(s):
        try: return datetime.date(*map(int,s.split("-")))
        except: return None
    if ex in unknown: return None
    edd=todate(ed) if ed else None; d5=add_years(sd,5)
    if edd is None or ex=="Still in Office" or edd>d5: return 0
    if ex=="Irregular": return 1
    if ex in competing: return 0
    return None
cal=roster["members"]["calibration"]; hol=roster["members"]["holdout"]
# country dummies from calibration scorable
seen=sorted(set(m["state"] for m in cal)); ref=seen[0]; cdum=seen[1:]
def feat(m, with_gate, with_steps):
    T=m["elapsed_days"]/365.2425; t1=T/5; t2=t1*t1
    C=m["pre_shock_10y_regular"]; cmis=1.0 if C is None else 0.0; Cv=(C if C is not None else 0)/3.0
    f=[1.0,t1,t2,Cv,cmis]
    lam=[0,1,1,1,1]
    for c in cdum:
        f.append(1.0 if m["state"]==c else 0.0); lam.append(5)
    if with_gate: f.append(1.0 if m["regular_steps"]>=2 else 0.0); lam.append(1)
    if with_steps: f.append(math.log2(m["regular_steps"]) if m["regular_steps"]>=1 else 0.0); lam.append(1)
    return f,lam
def dataset(ms,gate,steps):
    X=[];Y=[];keep=[]
    for m in ms:
        y=outcome(m)
        if y is None: continue
        f,lam=feat(m,gate,steps); X.append(f); Y.append(y); keep.append(m)
    return np.array(X),np.array(Y,float),lam,keep
def fit(X,y,lam,it=100):
    n,p=X.shape; lam=np.array(lam); beta=np.zeros(p)
    for _ in range(it):
        eta=X@beta; mu=1/(1+np.exp(-eta)); w=np.clip(mu*(1-mu),1e-6,None)
        H=X.T@(X*w[:,None])+np.diag(lam); g=X.T@(y-mu)-lam*beta
        try: step=np.linalg.solve(H,g)
        except: break
        beta+=step
        if np.max(np.abs(step))<1e-9: break
    return beta
def pred(X,b): return 1/(1+np.exp(-np.clip(X@b,-30,30)))
Xc,yc,lam,_=dataset(cal,False,False)
Xh,yh,lamh,keep=dataset(hol,False,False)
res={}
for nm,(gate,steps) in [("B_time",(False,False)),("M_gate",(True,False)),("M_steps",(False,True))]:
    Xc_,yc_,lam_,_=dataset(cal,gate,steps); Xh_,yh_,_,_=dataset(hol,gate,steps)
    b=fit(Xc_,yc_,lam_)
    pc=pred(Xc_,b); ph=pred(Xh_,b)
    br_c=np.mean((pc-yc_)**2); br_h=np.mean((ph-yh_)**2)
    ll_h=-np.mean(yh_*np.log(np.clip(ph,1e-6,1-1e-6))+(1-yh_)*np.log(np.clip(1-ph,1e-6,1-1e-6)))
    res[nm]={"brier_calib":br_c,"brier_holdout":br_h,"logloss_holdout":ll_h,"beta":b}
    print("%-8s Brier_calib=%.4f Brier_holdout=%.4f logloss_holdout=%.4f"%(nm,br_c,br_h,ll_h))
# store holdout preds per model for bootstrap
def hold_preds(gate,steps):
    Xc_,yc_,lam_,_=dataset(cal,gate,steps); b=fit(Xc_,yc_,lam_)
    Xh_,yh_,_,kk=dataset(hol,gate,steps); return pred(Xh_,b),yh_,kk
pg,yh2,keepH=hold_preds(True,False); pbt,yh3,_=hold_preds(False,False); pst,yh4,_=hold_preds(False,True)
# country-block bootstrap for brier diffs
countries=np.array([m["state"] for m in keepH])
uc=sorted(set(countries)); cidx={c:[i for i,c2 in enumerate(countries) if c2==c] for c in uc}
rng=np.random.RandomState(20261202)
def bdiff(pa,pb):
    d=(pa-yh2)**2-(pb-yh2)**2; return d
d_gate_b=d_gate=(pg-yh2)**2-(pbt-yh2)**2
d_gate_steps=(pg-yh2)**2-(pst-yh2)**2
def boot(d):
    vals=[]
    for _ in range(2000):
        pick=[]
        for _ in range(len(uc)): pick.extend(cidx[uc[rng.randint(len(uc))]])
        vals.append(d[pick].mean())
    return np.percentile(vals,[2.5,97.5]),np.mean(vals)
(gb_lo,gb_hi),gb_m=boot(d_gate); (gs_lo,gs_hi),gs_m=boot(d_gate_steps)
print("\nBrier diff (M_gate - B_time) holdout = %.5f  95%%CI[%.5f,%.5f]"%(d_gate.mean(),gb_lo,gb_hi))
print("Brier diff (M_gate - M_steps) holdout = %.5f  95%%CI[%.5f,%.5f]"%(d_gate_steps.mean(),gs_lo,gs_hi))
print("M_gate gate coef = %.4f (expected negative)"%res["M_gate"]["beta"][ [i for i in range(len(res["M_gate"]["beta"]))][0] ] if False else "")
# extract gate coefficient index
# recompute gate coef position: base p = 5 + len(cdum); gate appended at that index
base_p=5+len(cdum)
print("M_gate gate coefficient =",round(res["M_gate"]["beta"][base_p],4),"  M_steps log2G coefficient =",round(res["M_steps"]["beta"][base_p],4))
# direction: common (country,band) cells, first vs later risk diff
from collections import defaultdict
cells=defaultdict(lambda:{"first":[],"later":[]})
for m in cal+hol:
    y=outcome(m)
    if y is None: continue
    key=(m["state"],m["elapsed_band"]); grp="first" if m["group"]=="first" else "later"
    cells[key][grp].append(y)
common=[(k,v) for k,v in cells.items() if v["first"] and v["later"]]
diffs=[np.mean(v["first"])-np.mean(v["later"]) for k,v in common]
print("\n共同(国家,历时带)单元数=%d 涉及国家=%d"%(len(common),len(set(k[0] for k,_ in common))))
print("首次减重复观测风险差 等权均值=%.4f (预期>0)"%np.mean(diffs))
# bootstrap direction by country
byc=defaultdict(list)
for (k,v),d in zip(common,diffs): byc[k[0]].append(d)
ucc=sorted(byc); 
def bootdir():
    vals=[]
    for _ in range(2000):
        pick=[]
        for _ in range(len(ucc)): 
            c=ucc[rng.randint(len(ucc))]; pick.extend(byc[c])
        vals.append(np.mean(pick))
    return np.percentile(vals,[2.5,97.5]),np.mean(vals)
(dlo,dhi),dm=bootdir()
print("方向差 国别块自助 95%%CI[%.4f,%.4f]"%(dlo,dhi))
# conclusion
supports = (gb_hi<0) and (res["M_gate"]["beta"][base_p]<0) and (dlo>0)
sep = (gs_hi<0)
print("\n== 判读 ==")
print("M_gate-B_time Brier差上端<0:",gb_hi<0," gate系数<0:",res["M_gate"]["beta"][base_p]<0," 方向差下端>0:",dlo>0)
print("区分阶跃vs逐步(M_gate-M_steps 上端<0):",sep)
print("总判:","支持" if (supports and sep) else ("支持(含步数信息未分离)" if supports else "未获支持/不可判"))
json.dump({"models":{k:{"brier_calib":v["brier_calib"],"brier_holdout":v["brier_holdout"],"logloss_holdout":v["logloss_holdout"]} for k,v in res.items()},
           "brier_diff_gate_minus_time":{"mean":float(d_gate.mean()),"ci":[float(gb_lo),float(gb_hi)]},
           "brier_diff_gate_minus_steps":{"mean":float(d_gate_steps.mean()),"ci":[float(gs_lo),float(gs_hi)]},
           "gate_coef":float(res["M_gate"]["beta"][base_p]),"steps_coef":float(res["M_steps"]["beta"][base_p]),
           "direction_diff":{"mean":float(np.mean(diffs)),"ci":[float(dlo),float(dhi)],"cells":len(common)}},
          open("research/E-ZT01_result_20260616.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("saved research/E-ZT01_result_20260616.json")
