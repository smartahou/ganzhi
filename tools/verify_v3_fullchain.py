# -*- coding: utf-8 -*-
# 32条全链候选原文核对：一致读法(连续/交错)下 卦画==卦名? 动爻→变卦? 世应合八宫? 日干支/旬空?
import json,re
d=json.load(open("research/oracle_cases/增删卜易_重切_v3_20260616.json",encoding="utf-8"))
cases=[r for r in d["cases"] if r.get("记载结果")]
TRIBIT={"乾":(1,1,1),"兑":(1,1,0),"离":(1,0,1),"震":(1,0,0),"巽":(0,1,1),"坎":(0,1,0),"艮":(0,0,1),"坤":(0,0,0)}
XZ={"天":"乾","地":"坤","雷":"震","风":"巽","水":"坎","火":"离","山":"艮","泽":"兑"}
FULL=["乾为天","坤为地","水雷屯","山水蒙","水天需","天水讼","地水师","水地比","风天小畜","天泽履","地天泰","天地否","天火同人","火天大有","地山谦","雷地豫","泽雷随","山风蛊","地泽临","风地观","火雷噬嗑","山火贲","山地剥","地雷复","天雷无妄","山天大畜","山雷颐","泽风大过","坎为水","离为火","泽山咸","雷风恒","天山遁","雷天大壮","火地晋","地火明夷","风火家人","火泽睽","水山蹇","雷水解","山泽损","风雷益","泽天夬","天风姤","泽地萃","地风升","泽水困","水风井","泽火革","火风鼎","震为雷","艮为山","风山渐","雷泽归妹","雷火丰","火山旅","巽为风","兑为泽","风水涣","水泽节","风泽中孚","雷山小过","水火既济","火水未济"]
def bits_from_full(n):
    if not n: return None
    m=re.match(r"^([乾兑离震巽坎艮坤])为([天地雷风水火山泽])$",n)
    if m: return TRIBIT[m.group(1)]+TRIBIT[m.group(1)]
    if len(n)<2: return None
    u=XZ.get(n[0]); l=XZ.get(n[1]); return (TRIBIT[l]+TRIBIT[u]) if (u and l) else None
NAME2BITS={f:bits_from_full(f) for f in FULL}
DAN={}
for f in FULL:
    m=re.match(r"^([乾兑离震巽坎艮坤])为([天地雷风水火山泽])$",f); DAN[m.group(1) if m else f[2]]=f
def resolve(nm):
    if not nm: return None
    nm=nm.strip().replace("卦","")
    if nm in NAME2BITS: return NAME2BITS[nm]
    if nm in DAN: return NAME2BITS[DAN[nm]]
    return None
PURE={"乾":(1,1,1,1,1,1),"坤":(0,0,0,0,0,0),"震":(1,0,0,1,0,0),"巽":(0,1,1,0,1,1),"坎":(0,1,0,0,1,0),"离":(1,0,1,1,0,1),"艮":(0,0,1,0,0,1),"兑":(1,1,0,1,1,0)}
def palace_of(bits):
    for g,pb in PURE.items():
        for idx,shi in [([],6),([0],1),([0,1],2),([0,1,2],3),([0,1,2,3],4),([0,1,2,3,4],5),([0,1,2,4],4),([4],3)]:
            l=list(pb)
            for i in idx: l[i]^=1
            if tuple(l)==bits: return g,shi
    return None,None
STEM="甲乙丙丁戊己庚辛壬癸"; BR="子丑寅卯辰巳午未申酉戌亥"
def gz_legal(day):
    m=re.match(r"([甲乙丙丁戊己庚辛壬癸])([子丑寅卯辰巳午未申酉戌亥])$",day or "")
    return bool(m) and (STEM.index(m.group(1))%2)==(BR.index(m.group(2))%2)
def xunkong(day):
    m=re.match(r"([甲乙丙丁戊己庚辛壬癸])([子丑寅卯辰巳午未申酉戌亥])",day or "")
    if not m: return None
    s=STEM.index(m.group(1)); b=BR.index(m.group(2)); st=(b-s)%12
    return BR[(st+10)%12]+BR[(st+11)%12]
TOK=re.compile(r"(父母|兄弟|子[孫孙]|妻[財财]|官鬼)([子丑寅卯辰巳午未申酉戌亥])([土金水木火])([⚊⚋○ㄨ×●◯])([世应應])?")
YANG={"⚊","○","●","◯"}; DONG={"○","ㄨ","×","●","◯"}
def bits_of(tokens6):  # top-first -> bottom-up tuple
    return tuple(1 if t[3] in YANG else 0 for t in reversed(tokens6)) if len(tokens6)==6 else None
def dong_pos(tokens6):  # 爻位(1..6) with 动标
    return [6-i for i,t in enumerate(tokens6) if t[3] in DONG]
def shi_pos(tokens6):
    s=[6-i for i,t in enumerate(tokens6) if t[4]=="世"]; return s[0] if s else None
rows=[]
for r in cases:
    seg=r["原文段"] or ""; o=r["客观输入"]
    toks=[m.groups() for m in TOK.finditer(seg)]
    eb=resolve(o["本卦"]); ebian=resolve(o.get("变卦"))
    # 本卦两种读法
    cand_b=[toks[0:6], toks[0::2][:6]]
    ben_reading=None; ben_ok=False
    for c in cand_b:
        if bits_of(c)==eb: ben_reading=c; ben_ok=True; break
    # 动爻/变卦
    dong=dong_pos(ben_reading) if ben_reading else []
    exp_bian=None
    if ben_reading:
        lb=list(eb)
        for p in dong: lb[p-1]^=1
        exp_bian=tuple(lb)
    # 变卦核对: 由动爻推出 == 卦名变卦; 且原文变列读法 == 变卦
    bian_ok=None
    if ebian is not None:
        derived_ok=(exp_bian==ebian)
        cand_bian=[toks[6:12], toks[1::2][:6]]
        col_ok=any(bits_of(c)==ebian for c in cand_bian)
        bian_ok=(derived_ok and col_ok)
    # 世应
    sp=shi_pos(ben_reading) if ben_reading else None
    g,sp_pal=palace_of(eb) if eb else (None,None)
    shi_ok=(sp==sp_pal) if (sp and sp_pal) else None
    L2 = bool(ben_ok and shi_ok and (ebian is None or bian_ok) and gz_legal(o["日辰"]))
    has_duan=bool(r.get("作者断语")); has_res=bool(r.get("记载结果")); q=bool((o.get("所问") or "").strip())
    clean = len(toks)<=12   # 边界干净：静卦6/一变卦12；超出即疑切分污染
    L3 = L2 and clean and has_duan and has_res and q
    rows.append(dict(id=r["new_id"],章=r["来源"].get("chapter"),pos=r["来源"].get("char_start"),
        月=o["月建"],日=o["日辰"],日合法=gz_legal(o["日辰"]),空=r.get("旬空"),空算=xunkong(o["日辰"]),
        所问=o["所问"],本卦=o["本卦"],变卦=o.get("变卦"),n_tok=len(toks),
        动爻=[("%d爻"%p) for p in dong],ben_ok=ben_ok,bian_ok=bian_ok,世=sp,世_pal=sp_pal,shi_ok=shi_ok,
        L2=L2,L3=L3,clean=clean,has_duan=has_duan,has_res=has_res,所问非空=q))
print("全链候选:",len(rows))
print("L2 原文核对成功(卦画+世应+变卦+日):",sum(r["L2"] for r in rows))
print("L3 可用于验证(L2+边界干净+断语+结果+所问):",sum(r["L3"] for r in rows))
print("L3 清单:", [r["id"] for r in rows if r["L3"]])
print("本卦画一致:",sum(r["ben_ok"] for r in rows)," 变卦(动爻+变列)一致:",sum(1 for r in rows if r["bian_ok"])," 世合八宫:",sum(r["shi_ok"] for r in rows)," 日合法:",sum(r["日合法"] for r in rows))
print("\n== 逐条 ==")
for r in rows:
    flag=[]
    if not r["ben_ok"]: flag.append("本卦画≠")
    if r["bian_ok"] is False: flag.append("变卦≠")
    if r["shi_ok"] is False: flag.append("世≠")
    if not r["日合法"]: flag.append("日非法")
    lvl="L3" if r["L3"] else ("L2" if r["L2"] else "L1")
    print("%s %s %s「%s」本%s%s 动%s 世%s/宫%s tok%d%s 断%s果%s %s %s"%(r["id"],r["月"],r["日"],r["所问"],r["本卦"],("之"+r["变卦"]) if r["变卦"] else "",r["动爻"],r["世"],r["世_pal"],r["n_tok"],("净" if r["clean"] else "污"),int(r["has_duan"]),int(r["has_res"]),lvl,("⚠"+";".join(flag)) if flag else "✓"))
json.dump(rows,open("research/oracle_cases/v3全链32_核验_20260616.json","w",encoding="utf-8"),ensure_ascii=False,indent=1,default=str)
print("\nsaved v3全链32_核验_20260616.json")
