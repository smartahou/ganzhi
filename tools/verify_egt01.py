# -*- coding: utf-8 -*-
"""E-GT01（可计算部分）：卷六九四 阳遁21–36局的『规则侧』两读法对照。
- 基线：只按助势+旺相放行（简化读法）。
- 综合：按各将发/关囚/同宫/对冲/双禁的许可编码。
目的：诊断综合规则是否区别于基线；并如实标注『原书断语未在本地/外网不可达』，
故 E-GT01 的『文本复现符合率』与『现实预测能力』均未完成，二者分别待补。
"""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
T=json.load(open(os.path.join(ROOT,"codex-research","太乙岁局复核数据.json"),encoding="utf-8"))
rows=T["卷三立成对照"]["行"]
TAB={r[0]:{"太乙宫":r[1],"主算":r[5],"客算":r[6],"主大将":r[7],"主参将":r[8],"客大将":r[9],"客参将":r[10]} for r in rows}
ZHUZHU={1,3,4,8}; QI={1:"休",9:"休",2:"囚",7:"囚",3:"相",8:"相",4:"王",6:"死"}
OPP={1:9,9:1,2:8,8:2,3:7,7:3,4:6,6:4}
def can_act(d,side):
    g=d["主大将"] if side=="主" else d["客大将"]; tg=d["主大将"]; kg=d["客大将"]
    if g not in QI: return False
    if g==d["太乙宫"]: return False
    if QI[g] in ("囚","死"): return False
    if side=="客" and OPP.get(d["太乙宫"])==g: return False
    if tg==kg and tg!=5: return False
    return True
def baseline(d):
    favor="主" if d["太乙宫"] in ZHUZHU else "客"
    g=d["主大将"] if favor=="主" else d["客大将"]
    ok = (g in QI) and (QI[g] not in ("囚","死"))
    return f"{favor}大举" if ok else f"{favor}守"
def comprehensive(d):
    m=can_act(d,"主"); k=can_act(d,"客")
    if not m and not k: return "双方不宜/守"
    if m and not k: return "主局部可用,客守"
    if k and not m: return "客局部可用,主守"
    return "双方可动/需比算"
def run():
    out=[]; diff=0; n=0
    for Q in range(21,37):
        if Q not in TAB: continue
        d=TAB[Q]; n+=1
        b=baseline(d); c=comprehensive(d)
        # 粗判分歧：基线给的"某方大举" vs 综合给"该方受限/守"
        same = (b.split("大举")[0] in c and "大举" in b and "局部" not in c and "守" not in c) or (b.endswith("守") and ("守" in c))
        out.append({"局":Q,"太乙宫":d["太乙宫"],"助":("主" if d["太乙宫"] in ZHUZHU else "客"),
                    "主将":d["主大将"],"客将":d["客大将"],"主气":QI.get(d["主大将"]),"客气":QI.get(d["客大将"]),
                    "基线":b,"综合":c,"两读法不同":b!=c})
        if b!=c: diff+=1
    print(f"局21–36 共 {n} 局; 基线≠综合 的局数 = {diff} ({diff/n:.0%})" if n else "无数据")
    for r in out:
        print(" Q%-2d 宫%d 助%s 主将%d(%s) 客将%d(%s) | 基线=%-6s 综合=%-14s %s"%(
            r["局"],r["太乙宫"],r["助"],r["主将"],r["主气"],r["客将"],r["客气"],r["基线"],r["综合"],
            "≠" if r["两读法不同"] else "="))
    res={"说明":"E-GT01规则侧对照(无原书断语):比较简化基线vs综合读法在21–36局的许可差异。",
         "局数":n,"基线≠综合局数":diff,"差异率":round(diff/n,3) if n else None,
         "文本复现状态":"未完成(本地无21–36局原书断语,外网不可达)",
         "现实预测能力状态":"另见E-TY03(已做):胜负≈50%,宜忌仅方向提示","逐局":out}
    json.dump(res,open(os.path.join(ROOT,"research","E-GT01规则侧对照.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
if __name__=="__main__": run()
