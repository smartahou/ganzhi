# -*- coding: utf-8 -*-
"""R13b full audit on historical inputs, with labels isolated from inference."""
from collections import Counter
import json
from pathlib import Path
from yuanhai.engine import (paipan, shishen_profile, phase_effects, tuiyan,
                            use_candidates, alternative_use, route_dependencies, experimental_r13 as exp)
from yuanhai.tools import r12a_joint_audit as prior, r12d_quality_audit as q, r12e_strength_audit as s
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT=Path(__file__).resolve().parents[1]
SOURCES=prior.BASE+(("R11x",prior.EXTRA),("R12d",q.PATH),("R12e",s.PATH))
def graph(p,dy=None,yr=None):
    c=paipan.build_chart_from_pillars(p)
    return c,phase_effects.phase_graph(c,shishen_profile.build_profile(c),dy,yr)
def run():
    seen=set()
    groups=Counter()
    strict=Counter()
    missing=Counter()
    single=Counter()
    single_cases=Counter()
    models={m:Counter() for m in exp.MODELS}
    splits={m:{"已见开发":Counter(),"历史准留出":Counter()} for m in exp.MODELS}
    x1=Counter()
    x2=Counter()
    projections={}
    for group,path in SOURCES:
        for case in json.loads((ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=case["pillars"]
            if not all(p) or tuple(p) in seen or path==q.PATH and not calendar_consistent(p):
                continue
            seen.add(tuple(p))
            groups[path]+=1
            split="历史准留出" if path=="holdout/r5/manifest.json" else "已见开发"
            c,g=graph(p)
            chain={v["step"]:v["finding"] for v in tuiyan.build_chain(p)["chain"]}
            f=chain["旺衰·强弱分层"]
            gg=chain["取格候选"]
            u=chain["用神·去留"]["取用方案比较"]
            strict.update({"有格候选":bool(gg["格候选集"]),
                           "自主旺衰":f["旺衰证据"]["综合旺衰"]!="欠定",
                           "自主成破":gg["实际成破"]!="欠定",
                           "自主用神":u["实际用神"]!="欠定",
                           "完整六格路线盘":any(v["满足路线数"]>0 for v in u["六格路线汇总"].values())})
            old,new=use_candidates.compare(g),alternative_use.inspect(g)
            deps=route_dependencies.inspect(old,new)
            strict["局部路线"]+=len(deps)
            kinds=set()
            for d in deps:
                atoms=d["所有候选缺失事实"]
                strict["涉及实际作用路线"]+=any(a[0]=="边" for a in atoms)
                if d["最少缺失事实数"]==1:
                    atom=d["一个最短假设证书"][0]
                    k=atom[3] if atom[0]=="边" else str(atom[-2])
                    single[k]+=1
                    kinds.add(k)
            single_cases.update(kinds)
            strict["单事实路线盘"]+=bool(kinds)
            prediction=exp.infer(c,g)
            local=exp.local_route_projection(g,old,new,prediction)
            x1[prediction["旺衰"]["结果"]]+=1
            x2[prediction["格局"]["试选"]]+=1
            for name,m in prediction["模型"].items():
                rec={"财生官:"+m["财生官"]:1,"财生杀:"+m["财生杀"]:1,
                     "局部至少一族证明":bool(local[name]["局部族证明"]),
                     "官族局部证明":any(x["族"]=="官" and x["关系"]=="财生官" for x in local[name]["局部族证明"]),
                     "实验用神试选":local[name]["实验用神试选"]!="欠定"}
                models[name].update(rec)
                splits[name][split].update(rec)
            # Post-hoc storage only; inference takes four pillars, not the ID.
            projections[case["id"]]=(prediction,local)
    challenge={}
    for ident in ("R11U-01","R11U-02","R11U-03","R12D-01","C-YH-006","C-YH-007","C-YH-008"):
        pred,local=projections[ident]
        challenge[ident]={m:{"财生官":v["财生官"],"财生杀":v["财生杀"],
                             "官族局部证明":any(x["族"]=="官" for x in local[m]["局部族证明"])}
                          for m,v in pred["模型"].items()}
    stages=[]
    for dy,yr in ((None,None),("癸亥",None),("癸亥","庚申")):
        c,g=graph("己卯 丁卯 丙辰 壬辰".split(),dy,yr)
        stages.append({"岁运":[dy,yr],"财克印":{m:r["财克印"] for m,r in exp.infer(c,g)["模型"].items()}})
    # Other two original textual positive group comparisons, not new independent cases.
    print_damage={}
    for ident,p in (("A758","癸未 乙卯 甲子 己巳"),("A1022","庚子 戊寅 戊子 丁巳")):
        c,g=graph(p.split())
        print_damage[ident]={m:{t:r[t] for t in ("财克印","财生杀")} for m,r in exp.infer(c,g)["模型"].items()}
    return {"样本":len(seen),"来源去重":groups,"严格":strict,"单事实类型":single,
            "单事实类型盘":single_cases,"实验":models,"实验分组":splits,"X1旺衰":x1,
            "X2格局试选":x2,"挑战":challenge,"阶段":stages,"财破印":print_damage,
            "限制":"全部历史已见/准留出；无真正独立样本。实验整体有效投影是存在假设，不是逐边证明或用神准确率。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
