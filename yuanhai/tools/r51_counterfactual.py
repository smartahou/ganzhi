"""读完卷中前后例后提出的反事实。只作开发，不计入封存试验成绩。"""
import json
from .r44_audit import _births
from .r51_freeze import DOCS
from .r9_external_strength import calendar_consistent
from yuanhai.engine import continuity,dayun

OUT = DOCS / "r51_counterfactual.json"
PERIODS = ("癸丑","壬子")


def _record(p):
    if not calendar_consistent(p) or not any(set(PERIODS) <= set(dayun.dayun_sequence(p[1], f, 12))
                                             for f in (True,False)):
        raise ValueError("干支或运序无法成立")
    date,hour,_ = next(_births(p))
    natal = continuity.inspect(p)["假设"]["保留"]["五行"]["水"]
    roots = natal["根"]
    phases = {}
    for d in PERIODS:
        state = continuity.inspect(p,d)
        # 此处只考察支中水根是否能保留，绝非有根就应判顺。
        after = state["假设"]["保留"]["五行"]["水"]["根"]
        stress = state["假设"]["冲失"]["五行"]["水"]["根"]
        phases[d] = {"合看水根":after, "原局基础":roots, "运带来":[s for s in after if s not in roots],
                     "若冲支退出仍在":stress, "残留原根":[s for s in stress if s in roots],
                     "金水最少撤位":continuity.capacities(state)["金水"]}
    return {"四柱":p, "历法示例非人物生日":[*date,hour],"原局":natal,
            "假说":{"一根即可":bool(roots), "年癸坐水根":any(r.startswith("年支") for r in roots),
                  "至少两支有水根":len(roots)>=2,
                  "两运都有原根经得住冲":all(row["残留原根"] for row in phases.values())},
            "运":phases}


def run():
    rows = []
    for y in ("癸未","癸丑"):
        for d in ("甲午","甲辰"):
            row = _record([y,"丁巳",d,"庚午"])
            row["原注水运"] = {("癸未","甲午"):"受损", ("癸丑","甲辰"):"得利"}.get((y,d))
            rows.append(row)
    near = [_record([y,"戊午","丙午","壬辰"]) for y in ("癸丑","癸巳")]
    # 两组材料的评价对象不同，仅在第二组内部列举哪项提议可被单个新例区分。
    tests = {}
    for row in rows:
        if row["原注水运"] is not None:
            continue
        proposals = row["假说"]
        tests[" ".join(row["四柱"])] = {k:[name for name, value in proposals.items() if value==sign]
                               for k,sign in (("认为可接水",True),("认为不可接水",False))}
    return {"说明":"同一水运遇到不同原局，检验原有条件与当运新来条件是否可互换。"
                   "两条缺文组合只证明能排历。成对比较的方向与作者对整组水运的评价分开。",
            "来源":"《滴天髓阐微》电子本第85、114、116–117页，仅核电子本。",
            "另例运来才有根": _record(["癸未","丁巳","丙午","癸巳"]),
            "只换年支":near, "交叉替换年日支":rows, "缺文处预测":tests}


if __name__ == "__main__":
    OUT.write_bytes((json.dumps(run(),ensure_ascii=False,indent=1)+"\n").encode("utf8"))
