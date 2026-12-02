# -*- coding: utf-8 -*-
"""独立六爻验证集：冻结模型评价、指标与消融。

流程隔离：
1. 只读输入文件，计算 M0—M4/H1；
2. 计算完成后才读答案文件；
3. 不根据答案修改模型或规则。

模型输出只有“吉 / 凶 / 弃判”，不是现实预测；样本小，不作统计显著性。
"""

import copy
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "六爻独立验证集_输入_20261203.json")
ANS = os.path.join(ROOT, "research", "六爻独立验证集_答案_20261203.json")
OUT = os.path.join(ROOT, "research", "oracle_eval_20261203.json")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def edge(inp, name, use_gate=True):
    e = inp["edges"][name]
    return bool(e["present"] and (e["gate"] if use_gate else True))


def relief(inp, use_gate=True, use_mediator=True):
    yt = edge(inp, "Y->T", use_gate)
    if not use_mediator:
        return yt
    ym = edge(inp, "Y->M", use_gate)
    mt = edge(inp, "M->T", use_gate)
    jm = edge(inp, "J->M", use_gate)
    return yt or (ym and mt and not jm)


def m0(inp):
    yt = inp["edges"]["Y->T"]["present"]
    jt = inp["edges"]["J->T"]["present"]
    if jt and not yt:
        return "凶"
    if yt and not jt:
        return "吉"
    return "弃判"


def m1(inp):
    t = inp["T"]["state"]
    j = edge(inp, "J->T")
    r = relief(inp)
    if t in ("旺", "相") and not j:
        return "吉"
    if t in ("休", "囚", "死") and j and not r:
        return "凶"
    if t in ("旺", "相") and j and r:
        return "吉"
    return "弃判"


def m2(inp):
    if relief(inp, use_gate=False):
        return "吉"
    if inp["edges"]["J->T"]["present"]:
        return "凶"
    return "弃判"


def m3(inp, no_gate=False, no_mediator=False):
    r = relief(inp, use_gate=not no_gate, use_mediator=not no_mediator)
    if r:
        return "吉"
    if edge(inp, "J->T", use_gate=not no_gate):
        return "凶"
    return "弃判"


def m4(inp, no_order=False):
    if not no_order and inp.get("D"):
        return "凶"
    return m3(inp)


def h1(inp):
    if inp.get("control_via_M") or inp.get("sanhe_pending"):
        return "弃判"
    j = edge(inp, "J->T")
    r = relief(inp)
    t = inp["T"]["state"]
    if j and not r:
        return "凶"
    if r:
        return "吉"
    if not j and t in ("旺", "相"):
        return "吉"
    return "弃判"


def relax_chong_empty(inp):
    out = copy.deepcopy(inp)
    for e in out["edges"].values():
        if not e["present"]:
            continue
        reason = e.get("reason", "")
        if "三合" in reason:
            continue
        if any(k in reason for k in ("冲", "破", "空", "合绊", "月合", "日合")):
            e["gate"] = True
    return out


def score(model_out, answer):
    if model_out == "弃判":
        return "弃判"
    return "正确" if model_out == answer else "错误"


def metrics(rows, model):
    judged = [r for r in rows if r["models"][model] != "弃判"]
    correct = [r for r in judged if r["judge"][model] == "正确"]
    wrong = [r for r in judged if r["judge"][model] == "错误"]
    return {
        "n": len(rows),
        "judged": len(judged),
        "correct": len(correct),
        "wrong": len(wrong),
        "abstain": len(rows) - len(judged),
        "coverage": round(len(judged) / len(rows), 3),
        "accuracy_judged": round(len(correct) / len(judged), 3) if judged else None,
    }


def main():
    data = load(SRC)
    cases = data["cases"]
    assert cases
    # 输入文件不得含答案字段。
    for c in cases:
        for k in ("text", "outcome", "verdict", "outcome_type"):
            assert k not in c, "输入文件混入答案字段 %s" % k

    # 先计算，不读答案。
    computed = []
    for c in cases:
        inp = c["h1_input"]
        computed.append({
            "id": c["id"],
            "models": {
                "M0": m0(inp), "M1": m1(inp), "M2": m2(inp),
                "M3": m3(inp), "M4": m4(inp), "H1": h1(inp),
            },
            "ablation": {
                "no_gate": m3(inp, no_gate=True),
                "no_mediator": m3(inp, no_mediator=True),
                "no_order": m4(inp, no_order=True),
                "no_chong_empty": m3(relax_chong_empty(inp)),
            },
        })

    # 计算完成后才读答案。
    ans = load(ANS)["answers"]
    aid = {a["id"]: a for a in ans}
    assert set(aid) == {c["id"] for c in cases}, "答案与输入 id 不一致"

    rows = []
    for c, comp in zip(cases, computed):
        a = aid[c["id"]]
        judge = {m: score(v, a["verdict"]) for m, v in comp["models"].items()}
        rows.append({
            "id": c["id"], "question": c["question"],
            "source": c["source"], "url": c["url"],
            "yongshen": c["yongshen"], "unknown": c["unknown"],
            "models": comp["models"], "ablation": comp["ablation"],
            "answer": {"verdict": a["verdict"], "outcome_type": a["outcome_type"],
                       "text": a["text"], "outcome": a["outcome"]},
            "judge": judge,
        })

    model_names = ["M0", "M1", "M2", "M3", "M4", "H1"]
    summary = {m: metrics(rows, m) for m in model_names}

    # 消融只统计“与完整 M3/M4 不同”的案例，不判对错优先。
    ablation_diff = {}
    for key in ("no_gate", "no_mediator", "no_order", "no_chong_empty"):
        changed = [r["id"] for r in rows if r["ablation"][key] != r["models"]["M3"]]
        ablation_diff[key] = changed

    result = {
        "meta": data["meta"],
        "model_rules": {
            "M0": "J直接克且无Y直接生→凶；Y直接生且无J直接克→吉；其余弃判",
            "M1": "用神旺相且J未生效→吉；休囚死且J生效且无救→凶；旺相且J生效但有救→吉；其余弃判",
            "M2": "结构有救应路径→吉；否则J结构存在→凶；否则弃判",
            "M3": "门控有效救应→吉；否则J门控生效→凶；否则弃判",
            "M4": "M3，但D直止→凶",
            "H1": "J生效且无救→凶；有救→吉；J未生效且用神旺相→吉；其余弃判；control_via_M/sanhe_pending 弃判",
        },
        "summary": summary,
        "ablation_diff": ablation_diff,
        "rows": rows,
        "limits": [
            "6 条案例、4 条可判；不能作统计显著性。",
            "主断吉凶二值化；OC-01 另有后续转折，已单列。",
            "H1 对 control_via_M（中介克忌）与 sanhe_pending（三合缺支）弃判，属模型覆盖不足。",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)

    print("独立六爻验证：%d 条，可判/覆盖/准确" % len(rows))
    for m in model_names:
        s = summary[m]
        print("  %s: 可判 %d/%d，正确 %d，错误 %d，弃判 %d，覆盖 %.2f，可判准确 %s" %
              (m, s["judged"], s["n"], s["correct"], s["wrong"], s["abstain"],
               s["coverage"], s["accuracy_judged"]))
    for k, v in ablation_diff.items():
        print("  消融 %s 改变案例：%s" % (k, ", ".join(v) if v else "无"))
    print("写入", OUT)


if __name__ == "__main__":
    main()
