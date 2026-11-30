# -*- coding: utf-8 -*-
"""年月日干支关系 × 历史事件正负/动荡 的可重复关联实证（一次性研究脚本，不并入主流程）。

规则依据 Codex 术数学原典研究（codex-research/10、11、09 等）：
- 六合 L(b)=(1-b)%12；对位/六冲 O(b)=(b+6)%12；六害 H(b)=(7-b)%12，且 H=O∘L=L∘O（派生，不独立）。
- 支相刑有向：子→卯→子，丑→戌→未→丑，寅→巳→申→寅，辰午酉亥自刑；一对可重叠多种关系。
- 三合(申子辰水/亥卯未木/寅午戌火/巳酉丑金)源自《淮南子》生壮死，非独立神煞。
- 五合(天干)：甲己乙庚丙辛丁壬戊癸 = (s+5)%10；化气另表，与"干本属"分离。
- 相生(+1)/相胜(+2) ring；"子救母"由生克派生。
- 季节休王：时令主行为王，+1相，-1休，-2囚，+2死（输入=时令/月令）。
原典明确不给"命理→政治事件"的对应规则，故本脚本只检验可检验的形式关系与结局是否有关联，不赋吉凶。

口径纪律：年采用立春年(与节气月一致，子平口径)，另以公历年做敏感性对照；仅取"日精度单点、
月=节气月 computed_exact、已评分"事件；区间起点日不作为全过程代表。结果用置换检验+Benjamini-Hochberg，
并显式报告规则冗余与档案密度分层。
"""
import json, os, random
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = json.load(open(os.path.join(ROOT, "events.sample.json"), encoding="utf-8"))
EV = D["events"]
td = json.load(open(os.path.join(ROOT, "research", "three_dim_extended.json"), encoding="utf-8"))["events"]
TURB = {e["id"]: e["turbulence"] for e in td}

BR = "子丑寅卯辰巳午未申酉戌亥"
ST = "甲乙丙丁戊己庚辛壬癸"
bI = {c: i for i, c in enumerate(BR)}
sI = {c: i for i, c in enumerate(ST)}
# 五行：0木1火2土3金4水
ST_EL = {"甲":0,"乙":0,"丙":1,"丁":1,"戊":2,"己":2,"庚":3,"辛":3,"壬":4,"癸":4}
BR_EL = {"子":4,"丑":2,"寅":0,"卯":0,"辰":2,"巳":1,"午":1,"未":2,"申":3,"酉":3,"戌":2,"亥":4}

def O(b): return (b+6)%12
def L(b): return (1-b)%12
def H(b): return (7-b)%12
XING = {bI["子"]:bI["卯"],bI["卯"]:bI["子"],bI["丑"]:bI["戌"],bI["戌"]:bI["未"],bI["未"]:bI["丑"],
        bI["寅"]:bI["巳"],bI["巳"]:bI["申"],bI["申"]:bI["寅"],bI["辰"]:bI["辰"],bI["午"]:bI["午"],bI["酉"]:bI["酉"],bI["亥"]:bI["亥"]}
SANHE = {"申子辰":"水","亥卯未":"木","寅午戌":"火","巳酉丑":"金"}
SANHE_IDX = {frozenset(bI[c] for c in k):v for k,v in SANHE.items()}
SEASON_EL = {bI["寅"]:0,bI["卯"]:0,bI["巳"]:1,bI["午"]:1,bI["申"]:3,bI["酉"]:3,bI["亥"]:4,bI["子"]:4,
             bI["辰"]:2,bI["未"]:2,bI["戌"]:2,bI["丑"]:2}  # 辰未戌丑归土(季夏王在未; 异说从略)
def sheng(a): return (a+1)%5
def ke(a): return (a+2)%5      # a 克 ke(a)
def wx_status(day_el, season_main):  # 王0 相1 休-1 囚-2 死2 —— 返回得令/失令
    if day_el==season_main: return "王"
    if day_el==sheng(season_main): return "相"
    if sheng(day_el)==season_main: return "休"
    if ke(day_el)==season_main: return "囚"
    if ke(season_main)==day_el: return "死"
    return "?"
def sanhe_group(*brs):
    s=set(brs)
    for k in SANHE_IDX:
        if s<=set(k) and len(s&set(k))>=2: 
            return SANHE_IDX[k] if s<=set(k) else None
    return None

def parse2(p):
    if not p or len(p)<2: return None
    return (sI.get(p[0]), bI.get(p[1]))  # (stem_idx, branch_idx)

def load(subset_ancient_only=False, year_field="year_lichun"):
    rows=[]
    for e in EV:
        z=e["ganzhi"]
        if e["gregorian"]["precision"]!="day": continue
        if z.get("month_certainty")!="computed_exact": continue
        if e["evaluation"].get("score") is None: continue
        y=parse2(z.get(year_field)); m=parse2(z.get("month")); d=parse2(z.get("day"))
        if not (y and m and d): continue
        if subset_ancient_only and e["period"] in ("当代","民国","清"): continue
        rows.append({"id":e["id"],"period":e["period"],"cat":e["category"],
                     "score":e["evaluation"]["score"],"sign":(1 if e["evaluation"]["score"]>0 else (-1 if e["evaluation"]["score"]<0 else 0)),
                     "turb":TURB.get(e["id"]),
                     "Y":y,"M":m,"D":d})
    return rows

# ---- 关系布尔与标签 ----
def rel_flags(r):
    ys,yb=r["Y"]; ms,mb=r["M"]; ds,db=r["D"]
    f={}
    f["日年冲(O)"]= (O(db)==yb)
    f["日月冲(O)"]= (O(db)==mb)
    f["日年合(L)"]= (L(db)==yb)
    f["日月合(L)"]= (L(db)==mb)
    f["日月害(H)"]= (H(db)==mb)
    f["日月刑"]= (XING.get(db)==mb) or (XING.get(mb)==db) or (db==mb and XING.get(db)==db)
    f["日年刑"]= (XING.get(db)==yb) or (XING.get(yb)==db) or (db==yb and XING.get(db)==db)
    f["年月冲(O)"]= (O(mb)==yb)
    f["日月三合"]= (db!=mb and sanhe_group(db,mb) is not None)
    f["三柱三合"]= (sanhe_group(db,mb,yb) is not None)
    f["日支克月支"]= (ke(BR_EL[BR[db]])==BR_EL[BR[mb]])
    f["日干克年干"]= (ke(ST_EL[ST[ds]])==ST_EL[ST[ys]])
    f["日干年干五合"]= ((ds+5)%10==ys)
    st=wx_status(ST_EL[ST[ds]], SEASON_EL[mb])
    f["日干得令(王相)"]= st in ("王","相")
    f["日干失令(囚死)"]= st in ("囚","死")
    return f, st

def summarize(rows, label):
    n=len(rows)
    flags=[rel_flags(r)[0] for r in rows]
    signs=[r["sign"] for r in rows]
    negs=[1 if r["sign"]<0 else 0 for r in rows]
    turb_idx=[i for i in range(n) if rows[i]["turb"] is not None]
    turbs=[rows[i]["turb"] for i in turb_idx]
    base_neg=sum(negs)/n
    base_meansign=sum(signs)/n
    base_turb=(sum(turbs)/len(turbs)) if turbs else None
    out={}
    random.seed(20260616)
    def diff_from_sum(s,k,total):  # mean(with)-mean(without)
        nw=sum(1 for x in s); n_=k
        sw=sum(s)
        return sw/k - (total-sw)/(n-k)
    def perm_test(vals, boolv, B=3000):
        idx_all=list(range(n)); k=sum(boolv)
        tot=sum(vals)
        obs=sum(vals[i] for i in range(n) if boolv[i])/k - sum(vals[i] for i in range(n) if not boolv[i])/(n-k)
        cnt=0
        for _ in range(B):
            chosen=random.sample(idx_all,k)
            sw=sum(vals[i] for i in chosen)
            d=sw/k-(tot-sw)/(n-k)
            if abs(d)>=abs(obs)-1e-12: cnt+=1
        return obs,(cnt+1)/(B+1)
    keys=list(flags[0].keys())
    for key in keys:
        bv=[flags[i][key] for i in range(n)]
        nw=sum(bv)
        if nw<8 or (n-nw)<8:
            out[key]={"n_with":nw,"note":"组过小(<8)不检验"}; continue
        dm,pm=perm_test(signs,bv)
        dn,pn=perm_test(negs,bv)
        mean_with=sum(signs[i] for i in range(n) if bv[i])/nw
        mean_without=sum(signs[i] for i in range(n) if not bv[i])/(n-nw)
        neg_with=sum(negs[i] for i in range(n) if bv[i])/nw
        neg_without=sum(negs[i] for i in range(n) if not bv[i])/(n-nw)
        rec={"n_with":nw,"n_without":n-nw,
             "mean_sign_with":round(mean_with,3),"mean_sign_without":round(mean_without,3),
             "diff_sign":round(dm,3),"p_sign":round(pm,4),
             "neg_with":round(neg_with,3),"neg_without":round(neg_without,3),
             "diff_neg":round(dn,3),"p_neg":round(pn,4)}
        # 动荡（仅含 turbulence 的子集）
        sub=[i for i in turb_idx]
        if len(sub)>=20:
            bv2=[flags[i][key] for i in sub]; vals2=[rows[i]["turb"] for i in sub]
            if sum(bv2)>=8 and (len(sub)-sum(bv2))>=8:
                # 子集置换（复用简单版）
                kk=sum(bv2); nn=len(sub)
                obs2=sum(vals2[j] for j in range(nn) if bv2[j])/kk - sum(vals2[j] for j in range(nn) if not bv2[j])/(nn-kk)
                cnt=0
                for _ in range(2000):
                    ch=random.sample(range(nn),kk); sw=sum(vals2[j] for j in ch)
                    d=sw/kk-(sum(vals2)-sw)/(nn-kk)
                    if abs(d)>=abs(obs2)-1e-12: cnt+=1
                rec["diff_turb"]=round(obs2,3); rec["p_turb"]=round((cnt+1)/2001,4)
        out[key]=rec
    return {"label":label,"n":n,"base_neg":round(base_neg,3),"base_meansign":round(base_meansign,3),
            "base_turb":round(base_turb,3) if base_turb is not None else None,"hyp":out}

def bh_fdr(pvals):  # 返回 q 值
    m=len(pvals); order=sorted(range(m),key=lambda i:pvals[i])
    q=[0]*m; prev=1.0
    for rank,idx in enumerate(reversed(order)):
        i=order[m-1-rank]
        val=min(prev,pvals[i]*m/(m-rank)); q[i]=val; prev=val
    return q

# ---- 规则冗余验证（六害派生、三合=生壮死、刑重叠） ----
def redundancy(rows):
    he_indep=0; he_total=0; examples=[]
    for r in rows:
        yb=r["Y"][1]; mb=r["M"][1]; db=r["D"][1]
        if db!=mb:
            he_total+=1
            h=(H(db)==mb); comp=(O(L(db))==mb)  # 合再对位
            if h==comp: he_indep+=1
            elif len(examples)<3: examples.append((db,mb))
    return {"日月对(day!=month)样本":he_total,"其中 H 与 O∘L 一致":he_indep,
            "一致率":(round(he_indep/he_total,3) if he_total else None)}

def main():
    results={}
    CONFLICT={"战争","政治","社会","灾害","外交"}
    def load_cat(cats=None, ancient=False, yf="year_lichun"):
        rr=load(subset_ancient_only=ancient, year_field=yf)
        if cats is not None: rr=[r for r in rr if r["cat"] in cats]
        return rr
    # 全样本（立春年/公历年 敏感性对照）
    for yf in ("year_lichun","year_gregorian"):
        rows=load(year_field=yf)
        if len(rows)>=24: results["全样本·年=%s"%yf]=summarize(rows,"全样本·年=%s"%yf)
    # 冲突灾异子样本（吉凶/动荡最相关类目）
    rows=load_cat(CONFLICT, yf="year_lichun")
    if len(rows)>=24: results["冲突灾异类·年=立春"]=summarize(rows,"冲突灾异类·年=立春")
    # 档案密度对照：清以前 vs 近现代（基础率，不强行检验稀有格）
    anc=load(subset_ancient_only=True, year_field="year_lichun")
    mod=[r for r in load(year_field="year_lichun") if r["period"] in ("当代","民国","清")]
    if len(anc)>=20: results["清以前(唐-明前)·年=立春"]=summarize(anc,"清以前·年=立春")
    if len(mod)>=20: results["近现代(清-当代)·年=立春"]=summarize(mod,"近现代·年=立春")
    # BH per 全样本立春
    for lab in ("全样本·年=year_lichun","冲突灾异类·年=立春"):
        full=results.get(lab)
        if full:
            keys=[k for k,v in full["hyp"].items() if "p_sign" in v]
            qs=bh_fdr([full["hyp"][k]["p_sign"] for k in keys])
            for k,q in zip(keys,qs): full["hyp"][k]["q_sign_BH"]=round(q,4)
    red=redundancy(load())
    results["_redundancy"]=red
    results["_meta"]={"样本筛选":"日精度+节气月computed_exact+已评分","置换次数":3000,"FDR":"Benjamini-Hochberg(on p_sign)","原典":"codex-research 10/11/09"}
    json.dump(results, open(os.path.join(ROOT,"research","年月日干支关系实证.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    for lab,res in results.items():
        if lab.startswith("_"): continue
        print("==",lab,"n=",res["n"],"base_neg=",res["base_neg"],"base_meansign=",res["base_meansign"],"base_turb=",res["base_turb"])
    print("冗余:",red)

if __name__=="__main__":
    main()
