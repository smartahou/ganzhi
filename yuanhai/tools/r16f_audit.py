# -*- coding: utf-8 -*-
"""R16f: C1a/C1b 分歧盘端点落位（8 盘 → 3 文本端点 + 5 留白）。

复用 R15j 的 C1a/C1b 预测口径与 R15k 的 8 分歧盘清单。
预登记判定规则：
- 相关端点（relevance=直接/部分）：按 R15j judge 计分。
- 轴外端点（relevance=轴外）：C1a/C1b 均记弃权，但另记「结构侧」供观察（不充证据）。
"""
import json
from collections import Counter
from yuanhai.engine import paipan
from yuanhai.tools import r13b_audit as base, r15j_audit as j15, r15f_audit as f15

def predict_both(pillars):
    c = paipan.build_chart_from_pillars(pillars)
    x = f15.predict(pillars)
    mp = {m: x[m]["月支本气印偏正"] for m in ("H11", "H13")}
    mp1 = mp["H11"] if mp["H11"] == mp["H13"] else "欠定"
    w = j15.visible_wealth(c)
    wealth_sign = w > 0
    a, b = j15.predict_models({"outcome": "富贵"}, mp1, wealth_sign)
    # predict_models only uses case for month_print/wealth; outcome not used inside C1a/C1b
    return {"月印偏正": mp1, "原局财显": w, "C1a": a, "C1b": b}

def run():
    panel = json.loads((base.ROOT / "kb/supplemental/print_polarity_r16f.json").read_text(encoding="utf8"))
    rows = []
    score = {"C1a": Counter(), "C1b": Counter()}
    for case in panel["cases"]:
        p = predict_both(case["pillars"])
        outcome = case["outcome"]
        axis = case["relevance"].split("：")[0]
        for name, pred in (("C1a", p["C1a"]), ("C1b", p["C1b"])):
            if axis == "轴外":
                verdict = "弃权（轴外）"
            elif pred == "欠定":
                verdict = "弃权"
            elif (pred == "吉" and outcome == "吉") or (pred == "凶" and outcome == "负"):
                verdict = "吻合"
            else:
                verdict = "冲突"
            score[name][verdict] += 1
            rows.append({"id": case["id"], "locator": case["locator"], "pillars": case["pillars"],
                         "轴": axis, "文本结果": outcome, "预测模型": name, "预测": pred,
                         "判定": verdict,
                         **{k: v for k, v in p.items() if k not in ("C1a", "C1b")}})
    # 8 分歧盘全清单：预测与文本可得性
    dis = json.loads((base.ROOT / "docs/r15k_results.json").read_text(encoding="utf8"))["分歧盘"]
    by_id = {tuple(case["pillars"]): case["id"] for case in panel["cases"]}
    dis_rows = []
    for d in dis:
        p4 = tuple(d["四柱"])
        pr = predict_both(list(p4))
        dis_rows.append({"四柱": d["四柱"], "文本端点": by_id.get(p4),
                         "月印偏正": pr["月印偏正"], "原局财显": pr["原局财显"],
                         "C1a": pr["C1a"], "C1b": pr["C1b"]})
    return {
        "端点行": rows,
        "评分（相关端点+轴外弃权）": {k: dict(v) for k, v in score.items()},
        "分歧盘全清单": dis_rows,
        "依据": ["YH-007-P037 身与财俱旺…宜乎巨富贵",
                 "YH-009-P017 壬戊二字俱旺，所以贵也（偏印月+财丁/巳）",
                 "YH-007-P008 名利都无成（印局剋食+食伤剋官）",
                 "YH-033-P038 弃印就财明偏正（C1a 锚）"],
        "判读": "8 个 C1a/C1b 分歧盘中仅 3 盘有原文断语：P037（既有锚）与 YH-009-P017 为吉，"
                "L401 为负但原文归因于印局剋食/食伤剋官且巳酉合化财入印，属印财轴外。"
                "按预登记相关口径：C1a 增 1 吻合（P037 复计见 R15J）→ 共 6 吻合 0 冲突 1 轴外弃权；"
                "C1b 在 YH-009-P017 冲突、在 L401 仅轴外结构吻合 → 共 4 吻合 2 冲突 1 弃权加 1 轴外。"
                "C1a 优势扩大但新增判别端点仅 1 条且已见、相关性为部分（杀旺合财主线），不升格。"
                "关键修正：『分歧盘均有文本可检』不成立——5/8 留白，这是前瞻检验的真实空位。",
        "限制": "端点少且已见；YH-009-P017 的吉原文主线是杀与身旺，财不是破印之财；"
                "L401 的轴外弃权规则是预登记口径（不以他轴断语给印财判分）；"
                "不改 C1a 优先假说地位之外的任何冻结层；财显=透干或本气，巳中丙计、申中壬不误计。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R16F_AUDIT_SAVED " + str(out))
