# -*- coding: utf-8 -*-
"""E-GT01 完整复核：卷六九四 阳遁21–36局，64行(16局×4将)。
统一判断主体(该将)、亲任/委办、行动规模(大/限/守)、阶段；
对 两个结局口径 分别评估 基线A(只看旺相) 与 约束B(发+关掩)：
  - any  = 有主动许可(含委办): 许可∈{大,限}
  - self = 本人亲出(不含委办): 许可=大 或 (限且亲)
报告 覆盖率 与 整体准确率(正确/64)，不以弃判后准确率代替整体。
不改主库。
"""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
D=json.load(open(os.path.join(ROOT,"codex-research","太乙成局留出核验数据.json"),encoding="utf-8"))
WANG={"旺","相"}; FEI={"休","囚","死"}
def wei(duan):  # 委办: 由他人执行
    return any(k in duan for k in ["遣","自己不出","不亲征"])
rows=[]
for ju in D["局"]:
    for i,zi in enumerate(D["各将顺序"]):
        qi,fa,rel,per,line,duan=ju["各将"][i]
        rows.append({"局":ju["号"],"将":zi,"气":qi,"发":fa,"关系":rel,"许可":per,"行":line,"断":duan,
                     "委":wei(duan)})
N=len(rows)
def outcome(r, mode):
    if r["许可"]=="未定": return None
    if mode=="any": return r["许可"] in ("大","限")
    # self
    if r["许可"]=="大": return True
    if r["许可"]=="限": return not r["委"]
    return False  # 守
def pred_A(r):
    if r["气"] in WANG: return True
    if r["气"] in FEI: return False
    return None
def pred_B(r):
    # 先判明示居囚或受掩 -> 无
    if r["气"]=="囚" and (r["关系"]=="" or "囚" in r["关系"]): 
        pass
    if ("掩" in (r["关系"] or "")): return False
    if r["气"]=="囚" and r["关系"] in ("","囚"): return False
    # 明示旺/相 且 明示发 且 无关迫挟格 -> 有
    if r["气"] in WANG and r["发"]==1 and not any(k in (r["关系"] or "") for k in ["关","迫","挟","格"]):
        return True
    # 余项: 明示非旺相 且 未发 且 无冲突 -> 无
    if r["气"] in FEI and r["发"]==0 and not any(k in (r["关系"] or "") for k in ["关","迫","挟","格","掩","囚"]):
        return False
    return None
def evaluate(mode):
    out={}
    for name,pf in [("A",pred_A),("B",pred_B)]:
        cov=0; corr=0; fp=0; fn=0; ab=0
        for r in rows:
            y=outcome(r,mode); p=pf(r)
            if y is None: continue
            if p is None: ab+=1; continue
            cov+=1
            if p==y: corr+=1
            elif p and not y: fp+=1
            else: fn+=1
        out[name]={"覆盖":cov,"正确":corr,"覆盖准确率":round(corr/cov,3) if cov else None,
                   "整体准确率(正确/64)":round(corr/N,3),"假阳":fp,"假阴":fn,"弃判":ab}
    # 共同可判(两版都有预测)
    both=0; ca=0; cb=0
    for r in rows:
        y=outcome(r,mode)
        if y is None: continue
        pa=pred_A(r); pb=pred_B(r)
        if pa is None or pb is None: continue
        both+=1; ca+= (pa==y); cb+= (pb==y)
    out["共同可判"]={"行":both,"A正确":ca,"B正确":cb}
    return out
res={"说明":"E-GT01完整复核,64行;区分 any(含委办) 与 self(本人亲出) 两结局;报告覆盖与整体准确。",
     "N":N,"各局委办行":[{"局":r["局"],"将":r["将"],"许可":r["许可"],"断":r["断"]} for r in rows if r["委"]],
     "any":evaluate("any"),"self":evaluate("self")}
json.dump(res,open(os.path.join(ROOT,"research","E-GT01完整复核.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("N=",N,"委办行:",[(r["局"],r["将"]) for r in rows if r["委"]])
for mode in ["any","self"]:
    print(f"\n== 结局口径 {mode} ==")
    for k in ["A","B"]:
        v=res[mode][k]; print(f"  {k}: 覆盖{v['覆盖']}/64 正确{v['正确']} 覆盖准确率{v['覆盖准确率']} 整体{v['整体准确率(正确/64)']} 假阳{v['假阳']} 假阴{v['假阴']} 弃判{v['弃判']}")
    v=res[mode]["共同可判"]; print(f"  共同可判{v['行']}行: A正确{v['A正确']} B正确{v['B正确']}")
