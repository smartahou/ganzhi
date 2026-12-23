"""跨书实验的证据审计。读原注前两次封存，读后逐盘对齐，决不回写。"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import sys

from yuanhai.engine import continuity as model, dayun
from yuanhai.tools import r50_audit as old, r51_freeze as freeze, r51_limits, r51_compare

ROOT = freeze.ROOT
OUT = ROOT / "docs/r51_results.json"


def _summary(rows):
    total = {}
    for row in rows:
        for name, verdict in row["裁定"].items():
            total.setdefault(name, [0,0,0])["同冲弃".index(verdict)] += 1
    return {"盘": len(rows), "同冲弃": total}


def _check(rows, answers, familiar):
    if len(rows) != len(answers) or len(set(ref["id"] for ref in answers)) != len(rows):
        raise ValueError("数量或编号错位")
    kept, excluded = [], []
    seen = set(familiar)
    for fixed, ref in zip(rows, answers):
        p, key = tuple(ref["pillars"]), ref["id"]
        if p != tuple(fixed["四柱"]) or {ref["better"],ref["worse"]} != set(fixed["两运"]):
            raise ValueError("核对四柱与运对 " + key)
        seq = ref["sequence"]
        if p in seen:
            excluded.append([key,"既有同盘"])
            continue
        seen.add(p)
        if not old._sequence(p,seq) or not set(fixed["两运"]) <= set(seq):
            excluded.append([key,"运序不合"])
            continue
        if not all(ref[k] for k in ("url","chapter","quote","basis")):
            raise ValueError("缺少参照 " + key)
        a,b = ref["better"],ref["worse"]
        early = seq.index(a) < seq.index(b)
        scores = {k: "同" if v == a else "冲" if v == b else "弃" for k,v in fixed["偏取"].items()}
        scores.update({"恒选早":"同" if early else "冲","恒选晚":"冲" if early else "同"})
        left, right = (fixed["偏取"][k] for k in ("直接甲","直接乙"))
        stable = ("两次未定" if left == right == "欠定" else "两次同选" if left == right else
                  "一次未定" if "欠定" in (left,right) else "反向")
        kept.append({"编号":key, "序":fixed["序"], "优运":a, "另一运":b, "早运较好":early,
                     "顺序复读":stable, "裁定":scores})
    return kept, excluded


def _diagnose(pre, kept):
    out = []
    for row in kept:
        case = pre["原局与全运"][row["序"]-1]
        lead = case["原局试读"]["主张"]
        a,b = row["优运"],row["另一运"]
        x,y = case["各运"][a], case["各运"][b]
        possible = {e: freeze.decide(x,y,[e]) for e in model.LINKS}
        out.append({"编号": row["编号"], "原局选段": case["自动"], "试读主张": lead,
                    "优运撤位": x["最少撤位"][lead], "另一运撤位": y["最少撤位"][lead],
                    "五段分列":possible, "换段可反向":set(possible.values()) >= {1,-1},
                    "没有一段能排对": 1 not in possible.values()})
    return out


def _examples():
    # 这三条解释已读过原文，只作开发，不能充当自主命中。
    refs = {x["id"]:x for f in ("periods_r50","periods_r50_second")
            for x in old._read("kb/supplemental/" + f + ".json")}
    rows = {}
    for name,link in [("T03","水木"), ("U04","火土"), ("T09","水木")]:
        x = refs[name]
        p = x["pillars"]
        rows[name] = {"四柱":p,"指定":link,"自动": model.assess(p)["观察对象"],
                      "两运": {z:model.assess(p,z,link=link)["阶段"][-1]
                             for z in (x["better"],x["worse"])}}
    return rows


def _scan(pillars):
    ret = Counter()
    for p in pillars:
        chosen = model.assess(p)["观察对象"]
        ret["未能选段" if not chosen else "唯一" if len(chosen)==1 else "并列"] += 1
        for forward in (True,False):
            order = dayun.dayun_sequence(p[1], forward,12)
            scores = [model.capacities(model.inspect(p,gz)) for gz in order]
            for a,b in combinations(scores,2):
                ret["同序运对"] += 1
                signs = {model.order(a,b,[l]) for l in model.LINKS}
                ret["换段可反向"] += int({1,-1} <= signs)
                ret["五段均未分"] += int(signs == {0})
                ret["锁定自选可分"] += int(bool(model.order(a,b,chosen)))
    return ret


def _known(refs):
    total = Counter()
    cases = {}
    for key, rec in refs.items():
        a,b = rec["优运"], rec["另一运"]
        out = r51_compare.compare(rec["四柱"], a, b)
        chosen = out["先定关系偏取"]
        total["同" if chosen == a else "冲" if chosen == b else "弃"] += 1
        choices = {k:v["偏取"] for k,v in out["各段对照"].items()}
        total["事后能选到同向"] += int(a in choices.values())
        total["事后能说出相反两向"] += int(out["换关系能否翻转"])
        cases[key] = {"自动偏取":chosen, "各段偏取":choices}
    return {"已见不并入新例":total, "逐案":cases}


def run():
    pre = freeze.first()
    freeze._check("frozen",pre)
    decisions = freeze.second(pre)
    freeze._check("decisions",decisions)
    panel = [tuple(x["四柱"]) for x in old._read("docs/r24_results.json")["窗口"]]
    used = set(panel)
    for f in ("periods_r50","periods_r50_second","cross_book_r49"):
        used.update(tuple(r["pillars"]) for r in old._read("kb/supplemental/"+f+".json"))
    used.update(tuple(x["四柱"]) for x in old._read("docs/r49_results.json")["已见"]["盘"])
    used.add(tuple(old._read("docs/r49_results.json")["同盘异解"]["四柱"]))
    rows, dropped = _check(decisions, old._read("kb/supplemental/periods_r51.json"), used)
    # 揭晓后的取样敏感性。只比较同类事项，及单独剔除两运都在进阶的组。
    subsets = {"去跨事项": _summary([r for r in rows if r["编号"] != "V02"]),
               "同题且非两步连续进阶": _summary([r for r in rows if r["编号"] in ("V05","V06","V09","V10")])}
    limit = r51_limits.run()
    return {"旧题表达界": limit, "已见全组": _known(limit["逐盘"]), "开发指定不计分": _examples(),
            "新例":{"排除":dropped, "总体":_summary(rows), "优运在前":_summary([r for r in rows if r["早运较好"]]),
                   "优运在后":_summary([r for r in rows if not r["早运较好"]]),
                   "顺序复读":Counter(r["顺序复读"] for r in rows), "逐盘":rows,"事后分层":subsets,
                   "事后换段不计分":_diagnose(pre,rows)},
            "旧盘结构扫描": _scan(panel)}


if __name__ == "__main__":
    result = run()
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    out.write_bytes((json.dumps(result,ensure_ascii=False,indent=1)+"\n").encode("utf8"))
    print(result["新例"]["总体"],result["新例"]["排除"],result["旧盘结构扫描"])
