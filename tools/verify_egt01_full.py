# -*- coding: utf-8 -*-
"""E-GT01 完整复核（订正版，与报告一致）。
卷六九四 阳遁21–36局，64行(16局×4将)。统一判断主体/亲任·委办/规模/阶段。
关键区分（据 Codex 37/41 批权威口径）：
  - 王/旺：气名“王”“旺”均归旺类；与“相”同为旺相。WANG={王,旺,相}。
  - 囚气 vs 居囚：气名“囚”是囚气(一种气)，不是居囚；居囚＝关系(宫上)带“囚”。B 的“明示居囚→无”只认关系“囚”，不认气“囚”。
  - 施掩 vs 受掩：受掩＝关系带“掩”且非“掩主/掩客”(本将受掩)；施掩＝“掩主/掩客”(向外掩他)，不计入受掩。
基线 A 只看旺相；约束 B 先判居囚/受掩→无，再旺相且发且无关迫挟格→有，余项非旺相未发无冲突→无，其余弃判。
两结局口径：any=有主动许可(含委办,大+限)；self=本人亲出(大 或 亲限)。
本脚本已逐行手验复现第37批：A 31/57、B 26/29、B错例=30/34/36客大等、弃判35(含13有)。不改主库。
"""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
D=json.load(open(os.path.join(ROOT,"codex-research","太乙成局留出核验数据.json"),encoding="utf-8"))
WANG={"王","旺","相"}; FEI={"休","囚","死"}
CONF=("关","迫","挟","格")
def rel(r): return r.get("关系") or ""
def juqiu(r): return "囚" in rel(r)                         # 居囚(宫上)，非气名囚
def shouyan(r):                                             # 受掩(非掩主/掩客)
    s=rel(r); return ("掩" in s) and ("掩主" not in s) and ("掩客" not in s)
def conflict(r): return any(k in rel(r) for k in CONF)
def wei(r):  # 委办：由他人执行
    return any(k in r["断"] for k in ["遣","自己不出","不亲征"])
rows=[]
for ju in D["局"]:
    for i,zi in enumerate(D["各将顺序"]):
        qi,fa,rl,per,line,duan=ju["各将"][i]
        rows.append({"局":ju["号"],"将":zi,"气":qi,"发":fa,"关系":rl,"许可":per,"断":duan,"委":wei({"断":duan})})
N=len(rows)
def outcome(r,mode):
    if r["许可"]=="未定": return None
    if mode=="any": return r["许可"] in ("大","限")
    if r["许可"]=="大": return True
    if r["许可"]=="限": return not r["委"]   # self: 委办不计本人亲出
    return False
def pred_A(r):
    if r["气"] in WANG: return True
    if r["气"] in FEI: return False
    return None
def pred_B(r):
    if juqiu(r) or shouyan(r): return False                 # 居囚 或 受掩 → 无
    if r["气"] in WANG and r["发"]==1 and not conflict(r): return True   # 旺相且发且无关迫挟格 → 有
    if r["气"] in FEI and r["发"]==0 and not conflict(r): return False   # 非旺相未发无冲突 → 无
    return None                                              # 其余弃判
def evaluate(mode):
    o={}
    for name,pf in [("A",pred_A),("B",pred_B)]:
        cov=corr=fp=fn=ab=0
        for r in rows:
            y=outcome(r,mode); p=pf(r)
            if y is None: continue
            if p is None: ab+=1; continue
            cov+=1
            if p==y: corr+=1
            elif p and not y: fp+=1
            else: fn+=1
        o[name]={"覆盖":cov,"正确":corr,"覆盖准确率":round(corr/cov,3) if cov else None,
                 "整体准确率(正确/64)":round(corr/N,3),"假阳":fp,"假阴":fn,"弃判":ab}
    both=ca=cb=0
    for r in rows:
        y=outcome(r,mode)
        if y is None: continue
        pa,pb=pred_A(r),pred_B(r)
        if pa is None or pb is None: continue
        both+=1; ca+=(pa==y); cb+=(pb==y)
    o["共同可判"]={"行":both,"A正确":ca,"B正确":cb}
    return o
res={"说明":"E-GT01订正版:王归旺;居囚=关系囚(非气囚);受掩=关系掩且非掩主/掩客;any/self两口径;报覆盖与整体。",
     "N":N,"WANG":sorted(WANG),"FEI":sorted(FEI),
     "委办行":[{"局":r["局"],"将":r["将"],"断":r["断"]} for r in rows if r["委"]],
     "any":evaluate("any"),"self":evaluate("self")}
json.dump(res,open(os.path.join(ROOT,"research","E-GT01完整复核.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
if __name__=="__main__":
    print("N=",N,"委办:",[(r["局"],r["将"]) for r in rows if r["委"]])
    for mode in ["any","self"]:
        print(f"\n== {mode} ==")
        for k in ["A","B"]:
            v=res[mode][k]; print(f"  {k}: 覆盖{v['覆盖']}/64 正确{v['正确']} 覆盖准确{v['覆盖准确率']} 整体{v['整体准确率(正确/64)']} 假阳{v['假阳']} 假阴{v['假阴']} 弃判{v['弃判']}")
        v=res[mode]["共同可判"]; print(f"  共同{v['行']}: A正确{v['A正确']} B正确{v['B正确']}")
