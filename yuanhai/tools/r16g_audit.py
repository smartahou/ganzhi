# -*- coding: utf-8 -*-
"""R16g: C1a「有效财」限定 —— 财显载体与月支印的合化方向。

边界（R16f 发现）：L401 巳酉半合金局，财（火）合化成印（金）五行，失去破印语义；
P037 卯未半合木局，化神仍为财（木）五行，财性不损。故新口径：
- 财载体为透干 → 有效（丁合日主等情形记『合日主』仍有效，另注）。
- 财载体为支且与月支印形成六合/半三合、并且化神五行 ≠ 财五行 → 『合损』，不计有效财。
- 财载体为支但与月支无合，或化合神=财五行 → 有效。
检验：8 分歧盘 + R15j 5 端点重评分；C1a 用『有效财显』替代『财显』。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, canggan, shishen, relations
from yuanhai.tools import r13b_audit as base, r15f_audit as f15, r15j_audit as j15

LIUHE = {"子丑": "土", "寅亥": "木", "卯戌": "火", "辰酉": "金", "巳申": "水", "午未": "土"}
SANHE = [("申子辰", "水"), ("亥卯未", "木"), ("寅午戌", "火"), ("巳酉丑", "金")]
WUHE_STEMS = {"甲己", "乙庚", "丙辛", "丁壬", "戊癸"}

def he_hua(zhi_a, zhi_b):
    """Return transformation element if 六合/半三合 between the two branches, else None."""
    k1, k2 = zhi_a + zhi_b, zhi_b + zhi_a
    if k1 in LIUHE:
        return LIUHE[k1]
    for trio, elem in SANHE:
        if zhi_a in trio and zhi_b in trio and zhi_a != zhi_b:
            return elem
    return None

def wealth_carriers(chart):
    """List of {'lot':..., 'zhi' or 'stem':..., 'visible':bool} for 财 carriers (stem-transparent or 本气)."""
    dm = chart["day_master"]["stem"]
    cai_elem = relations.KE[relations.ELEM_OF_GAN[dm]]  # 我克者为财
    out = []
    for p in chart["pillars"]:
        if relations.ELEM_OF_GAN[p["stem"]] == cai_elem:
            out.append({"where": "stem", "position": p["position"], "stem": p["stem"]})
        for h in canggan.hidden_of(p["branch"]):
            if h["qi"] == "本气" and relations.ELEM_OF_GAN[h["stem"]] == cai_elem:
                out.append({"where": "hidden", "position": p["position"],
                            "stem": h["stem"], "zhi": p["branch"]})
    return out

def month_branch(chart):
    return chart["pillars"][1]["branch"]

def effective_wealth(chart):
    dm = chart["day_master"]["stem"]
    cai_elem = relations.KE[relations.ELEM_OF_GAN[dm]]
    mb = month_branch(chart)
    rows = []
    for w in wealth_carriers(chart):
        if w["where"] == "stem":
            # 干财：若与日主五合 → 合日主（仍计有效，另注）
            pair = w["stem"] + dm
            rows.append({**w, "有效": True,
                         "说明": "合日主（不计损）" if (pair in WUHE_STEMS or pair[::-1] in WUHE_STEMS) else "透干"})
            continue
        hua = he_hua(w["zhi"], mb)
        if hua is None:
            rows.append({**w, "有效": True, "说明": "支财与月支无合"})
        elif hua == cai_elem:
            rows.append({**w, "有效": True, "说明": "合化%s=财五行（财性不损）" % hua})
        else:
            rows.append({**w, "有效": False, "说明": "与月支合化%s≠财%s（合损）" % (hua, cai_elem)})
    return rows

def judge(pred, outcome):
    if pred == "欠定":
        return "弃权"
    if (pred == "吉" and outcome == "吉") or (pred == "凶" and outcome == "负"):
        return "吻合"
    return "冲突"

def run():
    # 1) R16f 8 分歧盘 + 有效财明细
    dis = json.loads((base.ROOT / "docs/r15k_results.json").read_text(encoding="utf8"))["分歧盘"]
    f_panel = json.loads((base.ROOT / "kb/supplemental/print_polarity_r16f.json").read_text(encoding="utf8"))
    f_out = {c["id"]: c for c in f_panel["cases"]}
    by_pillars = {tuple(c["pillars"]): c for c in f_panel["cases"]}
    rows = []
    for d in dis:
        p4 = d["四柱"]
        c = paipan.build_chart_from_pillars(list(p4))
        x = f15.predict(list(p4))
        mp = {m: x[m]["月支本气印偏正"] for m in ("H11", "H13")}
        mp1 = mp["H11"] if mp["H11"] == mp["H13"] else "欠定"
        rows.append({"四柱": p4, "月印偏正": mp1,
                     "财载体": effective_wealth(c),
                     "端点": by_pillars[tuple(p4)]["id"] if tuple(p4) in by_pillars else None})
    # 2) 重评分（C1a 有效财口径）
    score = {"C1a财显": Counter(), "C1a有效财": Counter()}
    detail = []
    for case in f_panel["cases"]:
        c = paipan.build_chart_from_pillars(case["pillars"])
        x = f15.predict(case["pillars"])
        mp = {m: x[m]["月支本气印偏正"] for m in ("H11", "H13")}
        mp1 = mp["H11"] if mp["H11"] == mp["H13"] else "欠定"
        nat = j15.visible_wealth(c)
        eff = sum(1 for r in effective_wealth(c) if r["有效"])
        axis_off = case["relevance"].split("：")[0] == "轴外"
        pred_old = j15.predict_models({"outcome": "富贵"}, mp1, nat > 0)[0]
        pred_new = j15.predict_models({"outcome": "富贵"}, mp1, eff > 0)[0]
        outcome = case["outcome"]
        detail.append({"id": case["id"], "轴": "轴外" if axis_off else "相关",
                       "财显": nat, "有效财": eff,
                       "C1a财显预测": pred_old, "C1a有效财预测": pred_new,
                       "仅结构判定(不分轴)": judge(pred_new, outcome)})
        for key, pred in (("C1a财显", pred_old), ("C1a有效财", pred_new)):
            verdict = "弃权（轴外）" if axis_off else judge(pred, outcome)
            score[key][verdict] += 1
    # 3) 全库：月印盘财载体合损分布 + S2 正组回查
    known = set(f15.ab.known())
    for path in (f15.ab.PATH, f15.ag.PATH):
        known |= {tuple(y["pillars"]) for y in json.loads((base.ROOT / path).read_text(encoding="utf8"))["cases"]}
    known = {tuple(p) for p in known if f15.calendar_consistent(p)}
    cov = Counter()
    s2pos = []
    for p in sorted(known):
        x = f15.predict(list(p))
        mp = {m: x[m]["月支本气印偏正"] for m in ("H11", "H13")}
        if mp["H11"] != mp["H13"]:
            continue
        if x["H11"]["S2"] == x["H13"]["S2"] == "实验提名财竞争":
            c = paipan.build_chart_from_pillars(list(p))
            rows_w = effective_wealth(c)
            s2pos.append({"四柱": list(p), "财载体": rows_w,
                          "有效数": sum(1 for r in rows_w if r["有效"])})
        if mp["H11"] not in ("正印", "偏印"):
            continue
        c = paipan.build_chart_from_pillars(list(p))
        ws = j15.visible_wealth(c)
        if ws == 0:
            continue
        rows_w = effective_wealth(c)
        eff = sum(1 for r in rows_w if r["有效"])
        cov[mp["H11"] + ":财显"] += 1
        cov[mp["H11"] + ":全部合损(有效0)"] += (eff == 0)
    return {
        "分歧盘有效财": rows,
        "重评分": {k: dict(v) for k, v in score.items()},
        "端点明细": detail,
        "全库": dict(cov),
        "S2正组回查": s2pos,
        "依据": ["YH-007-P008 巳酉合局为印綬（财化印，L401）",
                 "YH-007-P037 身与财俱旺（卯未合化木=财不损）",
                 "YH-009-P017 丁与壬合（财合日主，仍为用）"],
        "判读": "有效财口径把 L401 从『轴外弃权』提升为『结构合损弃权』（双理由一致），P037 保持有效，"
                "YH-009-P017 财干合日主仍有效。若重评分不产生新冲突，则 C1a 口径精化被端点集支持；"
                "全库合损率决定该限定是否影响 S2/S3 分组边界（不动冻结输出，仅登记）。",
        "限制": "合化判定为结构候选（无化神旺衰判定，不判真化）；半三合按同局两见即记，不论旺墓；"
                "财载体只取透干与本气（与 R15h 财显口径一致）；全部已见开发；不改冻结层。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R16G_AUDIT_SAVED " + str(out))
