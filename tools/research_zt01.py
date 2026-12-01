# -*- coding: utf-8 -*-
# E-ZT01 strict execution per frozen JSON. Parse Archigos dta, link 408 roster, code outcome vs 5y.
import struct, json, math, datetime
raw=open("research/mada/Archigos_4.1.dta","rb").read()
EK='<'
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
obsid=col("obsid"); ccode=col("ccode"); start=col("startdate"); end=col("enddate"); entry=col("entry"); exit_=col("exit")
A={obsid[i]:(ccode[i],start[i],end[i],entry[i],exit_[i]) for i in range(N)}
print("Archigos parsed N=%d; roster source_spells ok"%len(A))
roster=json.load(open("codex-research/E-ZT01覆盖与名册.json",encoding="utf-8"))
def add_years(ds,yr):
    y,m,d=map(int,ds.split("-")); y2=y+yr
    try: return datetime.date(y2,m,d)
    except: return datetime.date(y2,2,28)
competing={"Regular","Natural Death","Retired Due to Ill Health","Foreign"}
unknown={"Unknown","Suicide"}
def outcome(m):
    oid=m["id"]; 
    if oid not in A: return "NOMATCH"
    cc,sd,ed,en,ex=A[oid]
    if not sd: return "UNK"
    d5=add_years(sd,5)
    def todate(s):
        try: return datetime.date(*map(int,s.split("-")))
        except: return None
    edd=todate(ed) if ed else None
    if ex in unknown: return "UNK"
    if edd is None or ex=="Still in Office": return "SURVIVED"
    if edd>d5: return "SURVIVED"
    # exited within 5y
    if ex=="Irregular": return "POS"
    if ex in competing: return "NEG_COMPETING"
    return "UNK"
def build(window):
    ms=roster["members"][window]; rows=[]
    cnt={"POS":0,"NEG_COMPETING":0,"SURVIVED":0,"UNK":0,"NOMATCH":0}
    for m in ms:
        o=outcome(m); cnt[o]=cnt.get(o,0)+1
        rows.append((m,o))
    return rows,cnt
for w in ["calibration","holdout"]:
    rows,cnt=build(w); 
    print("\n[%s] members=%d  POS(不规则退出)=%d  NEG_COMPETING(竞争退出)=%d  SURVIVED(存续)=%d  UNK(未知)=%d  NOMATCH=%d"%(
       w,len(rows),cnt["POS"],cnt["NEG_COMPETING"],cnt["SURVIVED"],cnt["UNK"],cnt["NOMATCH"]))
    scorable=cnt["POS"]+cnt["NEG_COMPETING"]+cnt["SURVIVED"]
    print("   可评分=%d (正例率=%.3f)"%(scorable, cnt["POS"]/scorable if scorable else 0))
json.dump({w:build(w)[1] for w in ["calibration","holdout"]},open("research/E-ZT01_coverage_20260616.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("\nsaved research/E-ZT01_coverage_20260616.json")
