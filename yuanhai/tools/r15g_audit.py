# -*- coding: utf-8 -*-
"""R15g: 弃财就杀刚柔 readings on the frozen 从格 endpoint panels.
J1 (阴阳) falsified by explicit verses; J2 (从神成局之刚柔) scored as
nominations only. All panels are seen development material."""
import json
from collections import Counter
from yuanhai.engine import paipan, experimental_r16 as r16
from yuanhai.tools import r13b_audit as base, r13ab_audit as ab, r13ag_audit as ag
from yuanhai.tools.r9_external_strength import calendar_consistent

PANELS=("kb/supplemental/follow_challenge_r13p.json",
        "kb/supplemental/wealth_mode_challenge_r13s.json")

def expect(label):
    if label=="从杀":return {"从杀"}
    if label=="从财":return {"从财"}
    if label=="非从杀":return {"非从"}
    return {"非从"}  # 任财/财旺承受受阻: 不作从格提名

def classify(j2):
    if j2 in ("从财提名",):return "从财"
    if j2 in ("弃财就杀提名",):return "从杀"
    if j2=="两从争（从财忌杀，YH-042-P015）":return "两从争"
    if j2.startswith("不适用"):return "不适用"
    return "欠定"

def run():
    known=ab.known()
    for path in (ab.PATH,ag.PATH):
        known|={tuple(x["pillars"]) for x in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"] if calendar_consistent(x["pillars"])}
    dist=Counter();rows=[];cases=[]
    for p in sorted(known):
        c=paipan.build_chart_from_pillars(p)
        v=r16.double_follow(c)
        dist[v["J2"]]+=1
        rows.append({"四柱":list(p),"J2":v["J2"],"财":v["财刚柔"]["标签"],"杀":v["杀刚柔"]["标签"],
                     "无根":v["无根"]})
    score=Counter();details=[]
    for panel in PANELS:
        d=json.loads((base.ROOT/panel).read_text(encoding="utf8"))
        for case in d["cases"]:
            p=case["pillars"]
            if not calendar_consistent(p):
                details.append({**case,"形式一致":False});continue
            c=paipan.build_chart_from_pillars(p)
            v=r16.double_follow(c)
            got_a,got_m=classify(v["J2"]),classify(v["J2_M"])
            want=expect(case["label"])
            def verdict(got):
                return ("吻合" if got in want else
                        "弃权" if got in ("欠定","两从争","不适用") else "冲突")
            score[case["label"]+":A:"+verdict(got_a)]+=1
            score[case["label"]+":M:"+verdict(got_m)]+=1
            details.append({**case,"J2":v["J2"],"J2_M":v["J2_M"],
                            "分类A":got_a,"分类M":got_m,"判定A":verdict(got_a),"判定M":verdict(got_m),
                            "财":v["财刚柔"],"杀":v["杀刚柔"],"无根":v["无根"]})
    # J1 quantitative falsification on the same panels.
    j1=Counter();j1rows=[]
    for panel in PANELS:
        d=json.loads((base.ROOT/panel).read_text(encoding="utf8"))
        for case in d["cases"]:
            p=case["pillars"]
            if not calendar_consistent(p):continue
            stem=p[2][0];yin=stem in "乙丁己辛癸"
            labeled_from=case["label"] in ("从杀","从财")
            j1["J1预测从" if yin else "J1预测不从"]+=1
            ok=(yin==labeled_from)
            j1["吻合" if ok else "反例"]+=1
            j1rows.append({"id":case["id"],"日干":stem,"阴干":yin,"标签":case["label"],
                           "J1判定":"吻合" if ok else "反例"})
    return {"去重":len(known),"J2分布":dict(dist),"逐盘":rows,
            "端点评分":dict(score),"端点明细":details,"J1":dict(j1),"J1逐例":j1rows,
            "依据":["YH-041-P001–P016","YH-042-P001–P015","YH-033-P039"],
            "限制":"J1以日干阴阳判从否，被丙/庚/戊阳干明文反例及乙阴非从端点否证（见逐例）；J2为原创操作化，仅提名，不裁成从；任财/承受受阻端点按非从格比较但二者语义不同；全部已见开发，非独立验证。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R15G_AUDIT_SAVED "+str(out))
