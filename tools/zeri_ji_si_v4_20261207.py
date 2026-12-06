# -*- coding: utf-8 -*-
"""择日·祭祀 事项裁决 v4 · 2026-12-07 (r8, 真实日期)

原则（用户 r8）：
 - 真正的原典裁决，不是"先B后C通用优先级"。
 - 事项范围过滤；逐对解除条件；月破祭祀豁免（不待德）；四废等不可由普通德神解除；
   宜忌并存；未知 vs 默认许可 区分。
 - 既有原典已证：月破对祭祀豁免、不待德，**不得**再写成"祭祀月破必须遇德才解"。

原典（《协纪辨方书》卷10 月破条）：
 "按月破為月建之衝又為月建氣絶之地故所忌如此德神臨此失力不能為福故與併猶忌
  若祭祀覃恩等事則不以衝絶為嫌故遇有宜用之神則不忌不待與德神併也
  若值災煞或值月刑則其凶尤甚故必與德神併而後不忌祭祀覃恩等事否則諸事皆忌也
  若值災煞又值月厭則隂氣尤毒故雖與德神併而仍諸事皆忌也"
解读（祭祀覃恩类）：
 (1) 月破单独 → 祭祀不以冲绝为嫌，遇宜用之神即不忌，**不待德**（scope 豁免）。
 (2) 月破 + 灾煞 或 月刑 → 凶尤甚，**必须与德并**才不忌；否则诸事皆忌。
 (3) 月破 + 灾煞 + 月厌 → 虽与德并 仍诸事皆忌（不可解）。

四废（用户明示 + 协纪体系）：百事不宜，**普通德神不解**。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "zeri_ji_si_v4_20261207.json")

# 祭祀事项范围：哪些凶神「在范围」，哪些「出范围」（出范围=scope filter 直接不忌）
JI_SI_SCOPE = {
    "天吏": "OUT",   # 协纪：天吏所理清单不含祭祀/安葬（adjudication warning 亦记）
}
# 普通德神（可解一部分凶，但不解四废）
DE_SHEN = {"天德", "月德", "天赦", "月德合", "天愿"}
# 「与德并」中「德」取 天德/月德（核心解神）


def adjudicate(day):
    """day: dict of 神煞 flags，True=该日值此神煞。matter 固定祭祀。"""
    reasons = []
    dispositions = {}  # 每个凶神的处置：忌/豁免/待定/出范围
    unknown = []

    has = lambda k: bool(day.get(k))
    de = [s for s in DE_SHEN if has(s)]
    core_de = [s for s in ("天德", "月德") if has(s)]

    # ---------- 1. 事项范围过滤 ----------
    out_of_scope = []
    for k, tag in JI_SI_SCOPE.items():
        if has(k) and tag == "OUT":
            dispositions[k] = "出范围(祭祀不忌)"
            out_of_scope.append(k)
            reasons.append(f"{k}: 祭祀不在其理事范围，直接不忌")

    # ---------- 2. 四废：不可由普通德神解除 ----------
    sixi_bad = False
    if has("四废"):
        sixi_bad = True
        dispositions["四废"] = "忌(德不解)"
        reasons.append("四废: 百事不宜，普通德神不解" + (f"（虽有{'/'.join(de)}）" if de else ""))

    # ---------- 3. 月破 · 祭祀专条（逐对） ----------
    if has("月破"):
        zai = has("灾煞"); xing = has("月刑"); yan = has("月厌")
        if zai and yan:
            dispositions["月破"] = "忌(灾煞+月厌,虽德不解)"
            reasons.append("月破+灾煞+月厌: 阴气尤毒，虽与德并仍忌（不可解）")
            sixi_bad = True  # 记为硬忌
        elif zai or xing:
            if core_de:
                dispositions["月破"] = "解(灾/刑+德并)"
                reasons.append(f"月破+{'灾煞' if zai else '月刑'}: 凶尤甚，与{core_de[0]}并→祭祀不忌")
            else:
                dispositions["月破"] = "忌(灾/刑需德,今无德)"
                reasons.append("月破+灾/刑: 需与德并方不忌，今无德→诸事皆忌")
                sixi_bad = True
        else:
            dispositions["月破"] = "豁免(祭祀不待德)"
            reasons.append("月破: 祭祀覃恩不以冲绝为嫌，遇宜神即不忌，不待德")

    # ---------- 4. 逐对解除（月害/月厌 等，仅德可解者）----------
    for k in ("月害", "月厌", "月煞", "大时", "游祸"):
        if has(k) and k not in dispositions:
            if core_de:
                dispositions[k] = "解(德)"
                reasons.append(f"{k}: 与{core_de[0]}并→解")
            else:
                dispositions[k] = "忌(无德)"
                reasons.append(f"{k}: 无德→忌")

    # ---------- 5. 宜神（并存，不覆盖忌）----------
    yi = [s for s in ("天德", "月德", "天赦", "天愿", "三合", "六合", "成", "开", "母仓") if has(s)]

    # ---------- 6. 综合裁决（宜忌并存 + 未知 vs 默认许可）----------
    hard_bad = sixi_bad or any(v.startswith("忌") for v in dispositions.values())
    any_ji = [k for k, v in dispositions.items() if v.startswith("忌")]
    any_jie = [k for k, v in dispositions.items() if v.startswith(("解", "豁免"))]
    # 不可解之忌（四废/月破+灾+厌 等）→ 绝对忌，压过一切宜
    hard_ji = [k for k, v in dispositions.items()
               if v.startswith("忌") and ("不解" in v or "不可解" in v or "德不" in v)]

    if hard_ji:
        verdict = "忌(不可解)"
    elif any_ji and yi:
        verdict = "混(宜忌并存)"
    elif any_ji:
        verdict = "忌"
    elif yi:
        verdict = "可"
    elif any_jie:
        verdict = "可(豁免/解后无余忌)"
    else:
        # 没有任何规则命中 → 未知，不默认许可
        verdict = "未知"
        unknown.append("无神煞命中，默认不给许可")

    return {"matter": "祭祀", "day": day, "verdict": verdict,
            "dispositions": dispositions, "yi": yi, "de": de,
            "out_of_scope": out_of_scope, "reasons": reasons,
            "unknown": unknown,
            "note": "德不解四废；月破祭祀豁免不待德；月破+灾/刑需德；月破+灾+厌不可解；宜忌并存；无命中=未知。"}


def main():
    tests = [
        ("T1 月破单独", {"月破": True}),                                   # 期望: 可(豁免不待德)
        ("T2 月破+天德", {"月破": True, "天德": True}),                    # 可
        ("T3 月破+月刑(无德)", {"月破": True, "月刑": True}),              # 忌(需德)
        ("T4 月破+月刑+天德", {"月破": True, "月刑": True, "天德": True}), # 解→不忌
        ("T5 月破+灾煞+月厌+天德", {"月破": True, "灾煞": True, "月厌": True, "天德": True}),  # 忌(不可解)
        ("T6 四废+天德", {"四废": True, "天德": True}),                    # 忌(德不解四废)
        ("T7 月破+月害(无德)", {"月破": True, "月害": True}),              # 月害无德→忌
        ("T8 天吏(出范围)", {"天吏": True, "天德": True}),                 # 天吏出范围;有德→ 可
        ("T9 无神煞", {}),                                                 # 未知(不默认可)
        ("T10 三合+成", {"三合": True, "成": True}),                       # 可
    ]
    out = []
    for name, day in tests:
        r = adjudicate(day)
        r["name"] = name
        out.append(r)
        print(f"{name:<22} → {r['verdict']:<22} disp={r['dispositions']}")
    json.dump({"meta": {"date": "2026-12-07", "batch": "20261207_r8",
                        "source": "《协纪辨方书》卷10 月破条(祭祀覃恩);四废德不解;事项范围过滤。",
                        "scope": "仅祭祀；逐对；月破豁免不待德；四废不可解；宜忌并存；未知不默认许可。"},
               "tests": out}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
