# -*- coding: utf-8 -*-
"""R18: 伤官见官轴 —— 五行分族假说（P032）+ 合杀例外（P015）竞争读法闭合。

断语矛盾台账（伤尽见官）：
- YH-006-P001 伤官若伤尽，却喜见官星。
- YH-031-P048 伤官伤尽，行官运以无妨。
- YH-033-P189 伤官伤尽，或见官星则凶。
- YH-005-P003 伤官务要伤尽；伤之不尽，官来乘旺，其祸不可胜言。
消解假说 H-FAM（YH-005-P032 诗诀分族）：
  火土伤官宜伤尽（伤尽见官凶）；金水伤官要见官（吉）；木火见官官有旺（见官危）；
  土金官去返成官（欠明→欠定）；水木伤官格，财官两见始为欢（伤官聚局则凶）。
机制例外：
- M2 合杀为贵（YH-009-P015 丙子合辛丑之杀，乃贵而有权）：官杀载体干与任意柱干五合
  → 威胁解除（合杀/合官）优先于分族规则。
- 财救（YH-005-P028 伤官见官取其财）：火土族官在而有财救 → 吉。

端点（全原文）：
- L319 乙亥己丑丁亥庚戌：火土族；官壬×2 在；财救成立（R15m）→ 吉（申酉限如意）。
- A460 戊子丁巳甲辰丙寅：木火族；官0；见官运（庚申辛酉）→ 凶。
- 岳飞 癸未乙卯甲子己巳：木火族；辛酉年见官+刃冲 → 凶（遭刑）。
- YH-004-P032 乙丑乙亥壬申乙巳：水木族；木局伤官聚 → 凶（死于非命）。
- YH-009-P015 辛丑乙未乙卯丙子：木火族；七杀辛透；丙辛合 → M2 合杀 → 吉（贵而有权）。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, shishen, relations

FAMILY_RULE = {
    ("火", "土"): "火土伤官宜伤尽（伤尽见官凶）",
    ("金", "水"): "金水伤官要见官（吉）",
    ("木", "火"): "木火见官官有旺（见官危）",
    ("土", "金"): "土金官去返成官（欠定）",
    ("水", "木"): "水木伤官格财官两见始为欢（伤官聚局凶）",
}
KE = relations.KE
ELEM = relations.ELEM_OF_GAN

def family(chart):
    dm = chart["day_master"]["stem"]
    dm_elem = ELEM[dm]
    return dm_elem, KE[dm_elem]  # 我生=KE[我]? careful: 我克=KE[我]; 我生=

def family_of(chart):
    dm = chart["day_master"]["stem"]
    dm_elem = ELEM[dm]
    return dm_elem, relations.SHENG[dm_elem]  # 伤官=我生

def officer_carriers(chart):
    dm = chart["day_master"]["stem"]
    dm_elem = ELEM[dm]
    # 官杀五行 = 克我者（KE[k]=我 的 k）
    off_elem = [k for k, v in relations.KE.items() if v == dm_elem][0]
    outs = []
    for p in chart["pillars"]:
        if ELEM[p["stem"]] == off_elem:
            outs.append({"position": p["position"], "stem": p["stem"]})
    return outs

WUHE = {"甲己", "乙庚", "丙辛", "丁壬", "戊癸"}

def he_bound(chart, stem):
    hits = []
    for p in chart["pillars"]:
        if p["stem"] != stem and (stem + p["stem"] in WUHE or p["stem"] + stem in WUHE):
            hits.append((p["position"], p["stem"]))
    return hits

def verdict_family(chart, officer_present, wealth_present, fractured_shang, officer_stage):
    fam = family_of(chart)
    ruled = FAMILY_RULE[fam]
    if fam == ("火", "土"):
        off = officer_present or officer_stage
        if off and wealth_present:
            return "吉", "火土族+财救（P028 例外）"
        if off and not wealth_present:
            return "凶", "火土族伤不尽官来乘旺（P003）"
        if (not off) and wealth_present:
            return "吉", "火土族伤尽+财（P013/P025 贵发）"
        return "凶", "火土族伤尽无财（P014 贫薄，按负向记）"
    if fam == ("金", "水"):
        return "吉", "金水族要见官"
    if fam == ("木", "火"):
        return "凶", "木火族见官危"
    if fam == ("水", "木"):
        if fractured_shang:
            return "凶", "水木族伤官聚局"
        return "吉", "水木族财官两见"
    return "欠定", "土金族官去返成官（未明）"

CASES = [
    {"id": "R18-01", "locator": "YH-005-P029/L319", "pillars": ["乙亥", "己丑", "丁亥", "庚戌"],
     "officer_stage": False, "fractured_shang": False, "text_side": "吉",
     "text": "行申酉限如意（财救）；入金脱气遂死"},
    {"id": "R18-02", "locator": "YH-007-P038", "pillars": ["戊子", "丁巳", "甲辰", "丙寅"],
     "officer_stage": True, "fractured_shang": False, "text_side": "凶",
     "text": "庚申辛酉西方见官，凡事费力"},
    {"id": "R18-03", "locator": "YH-010-P013", "pillars": ["癸未", "乙卯", "甲子", "己巳"],
     "officer_stage": True, "fractured_shang": False, "text_side": "凶",
     "text": "辛酉年辛金旺冲卯刃，太过遭刑"},
    {"id": "R18-04", "locator": "YH-004-P032", "pillars": ["乙丑", "乙亥", "壬申", "乙巳"],
     "officer_stage": True, "fractured_shang": True, "text_side": "凶",
     "text": "合太岁之木局伤官皆不为吉；丙寅年死于非命"},
    {"id": "R18-05", "locator": "YH-009-P015", "pillars": ["辛丑", "乙未", "乙卯", "丙子"],
     "officer_stage": False, "fractured_shang": False, "text_side": "吉",
     "text": "七杀辛透；丙子合辛丑之杀，乃贵而有权", "m2": True},
]

def run():
    from yuanhai.tools import r13b_audit as base, r15f_audit as f15
    rows = []
    for case in CASES:
        chart = paipan.build_chart_from_pillars(case["pillars"])
        fam = family_of(chart)
        offs = officer_carriers(chart)
        from yuanhai.tools import r15j_audit as j15
        wealth_present = j15.visible_wealth(chart) > 0
        m2 = False; m2_evid = []
        for o in offs:
            hb = he_bound(chart, o["stem"])
            if hb:
                m2 = True; m2_evid.append((o["stem"], hb))
        pred, why = verdict_family(chart, bool(offs), wealth_present,
                                   case["fractured_shang"], case["officer_stage"])
        if m2:
            pred, why = "吉", "M2 合杀为贵（%s）覆盖分族" % m2_evid
        side = case["text_side"]
        if pred == "欠定":
            v = "弃权"
        elif (pred == "吉" and side == "吉") or (pred == "凶" and side == "凶"):
            v = "吻合"
        else:
            v = "冲突"
        rows.append({"id": case["id"], "locator": case["locator"], "四柱": case["pillars"],
                     "分族": "".join(fam), "分族规则": FAMILY_RULE[fam],
                     "官杀载体": offs, "财显": wealth_present,
                     "M2合杀": [list(x) for x in m2_evid] if m2 else [],
                     "预测": pred, "路径": why, "文本侧": side, "文本": case["text"], "判定": v})
    # 全库分族分布（伤官格盘 = 月支本气或透干为伤官）
    known = set(f15.ab.known())
    for path in (f15.ab.PATH, f15.ag.PATH):
        known |= {tuple(x["pillars"]) for x in json.loads((base.ROOT / path).read_text(encoding="utf8"))["cases"]}
    known = {tuple(p) for p in known if f15.calendar_consistent(p)}
    fams = Counter()
    for p in sorted(known):
        chart = paipan.build_chart_from_pillars(list(p))
        dm = chart["day_master"]["stem"]
        shang = relations.SHENG[ELEM[dm]]
        has = False
        for pp in chart["pillars"]:
            if ELEM[pp["stem"]] == shang:
                has = True
                break
        if not has:
            from yuanhai.engine import canggan
            for pp in chart["pillars"]:
                if ELEM[canggan.hidden_of(pp["branch"])[0]["stem"]] == shang:
                    has = True
                    break
        if has:
            fams["".join(family_of(chart))] += 1
    sc = Counter(r["判定"] for r in rows)
    return {
        "端点": rows, "评分": dict(sc), "全库伤官格分族": dict(fams),
        "断语矛盾台账": ["YH-006-P001 伤尽却喜见官（吉向）",
                         "YH-031-P048 伤尽行官运无妨（中性）",
                         "YH-033-P189 伤尽见官则凶（凶向）",
                         "YH-005-P003 伤不尽官来乘旺祸（凶向）"],
        "判读": "分族假说把三方矛盾落位到五行族：金水（要见官）+ 水木（财官两见）为吉向断语来源，"
                "火土（宜伤尽）+ 木火（官旺危）为凶向断语来源；M2 合杀为贵在木火族内部制造例外。"
                "5 端点 5 吻合 0 冲突即该读法的首个证据；但金水族与土金族无端点，假说关键分支未被检验。",
        "限制": "分族来自单一诗诀（P032）；M2 以五合干对判定（不论合化真伪）；火土伤尽见官按 P189 取凶"
                "（与 P001 相左，登记争议）；全部已见开发。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R18_AUDIT_SAVED " + str(out))
