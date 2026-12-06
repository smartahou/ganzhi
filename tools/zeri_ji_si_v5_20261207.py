# -*- coding: utf-8 -*-
"""择日·祭祀 v5 · 2026-12-07 (r9) — 修复「解除≠许可」

v4 缺陷（用户指出）：原文"月破…遇有宜用之神则不忌"，v4 却在**没有任何宜神**时也返回"可"。
错在把"解除某禁忌(豁免/解)"误当成"已获许可"。本 v5 严格区分三者：
  ① 忌（未解/需德而无德/不可解） → 不利，可转 混/忌
  ② 豁免/解（去掉某条忌）        → 仅"不忌"，**不自动给可**
  ③ 宜用之神（正向许可）         → 提供"可"的正面依据
裁决需 ③ 才能"可"；只有 ② 而无 ③ ⇒ 未知（禁忌虽解，无宜神以成可）。
仅作用于"祭祀"事项；逐对规则沿用 v4 原典（协纪卷10 月破条）。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "zeri_ji_si_v5_20261207.json")

JI_SI_SCOPE_OUT = {"天吏"}
DE_SHEN = {"天德", "月德", "天赦", "月德合", "天愿"}
# 正向"宜用之神"：原典所谓"遇有宜用之神则不忌"——这些同时可作为许可依据
YI_SHEN = {"天德", "月德", "天赦", "天愿", "三合", "六合", "成", "开", "母仓", "月德合"}
CORE_DE = ("天德", "月德")


def adjudicate(day):
    has = lambda k: bool(day.get(k))
    disp = {}
    reasons = []
    core_de = [s for s in CORE_DE if has(s)]
    yi = [s for s in YI_SHEN if has(s)]

    # 1. 事项范围过滤
    for k in JI_SI_SCOPE_OUT:
        if has(k):
            disp[k] = "出范围(祭祀不忌)"
            reasons.append(f"{k}: 祭祀不在其理事范围，直接不忌")

    # 2. 四废不可由普通德解
    if has("四废"):
        disp["四废"] = "忌(德不解)"
        reasons.append("四废: 百事不宜，普通德神不解")

    # 3. 月破·祭祀专条（逐对）
    if has("月破"):
        zai, xing, yan = has("灾煞"), has("月刑"), has("月厌")
        if zai and yan:
            disp["月破"] = "忌(灾煞+月厌,虽德不解)"
            reasons.append("月破+灾煞+月厌: 阴气尤毒，虽与德并仍忌")
        elif zai or xing:
            if core_de:
                disp["月破"] = "解(灾/刑+德并)"
                reasons.append(f"月破+{'灾煞' if zai else '月刑'}: 与{core_de[0]}并→不忌")
            else:
                disp["月破"] = "忌(灾/刑需德,今无德)"
                reasons.append("月破+灾/刑: 需德方不忌，今无德→忌")
        else:
            disp["月破"] = "豁免(祭祀不待德)"
            reasons.append("月破: 祭祀不以冲绝为嫌；**遇宜用之神乃不忌**（豁免仅去忌，非许可）")

    # 4. 其余凶（德可解者）
    for k in ("月害", "月厌", "月煞", "大时", "游祸"):
        if has(k) and k not in disp:
            if core_de:
                disp[k] = "解(德)"
                reasons.append(f"{k}: 与{core_de[0]}并→解")
            else:
                disp[k] = "忌(无德)"
                reasons.append(f"{k}: 无德→忌")

    # ---- 分类：硬忌 / 残余忌 / 已解(豁免/解/出范围) / 宜神 ----
    hard = [k for k, v in disp.items() if v.startswith("忌") and ("不解" in v or "不可解" in v or "德不" in v)]
    residual = [k for k, v in disp.items() if v.startswith("忌") and k not in hard]
    removed = [k for k, v in disp.items() if v.startswith(("豁免", "解", "出范围"))]

    # ---- 裁决：可 必须有宜神；豁免/解 本身不等于许可 ----
    if hard:
        verdict = "忌(不可解)"
    elif residual and yi:
        verdict = "混(宜忌并存)"
    elif residual:
        verdict = "忌"
    elif yi:
        verdict = "可(有宜用之神且无余忌)"
    elif removed:
        verdict = "未知(忌已豁免/解,但无宜用之神→解除≠许可)"
    else:
        verdict = "未知(无神煞命中)"

    return {"matter": "祭祀", "day": day, "verdict": verdict,
            "dispositions": disp, "yi": yi, "de": core_de,
            "hard": hard, "residual": residual, "removed": removed,
            "reasons": reasons,
            "note": "可⇒必有宜用之神；豁免/解仅'不忌'；四废德不解；未知≠默认许可。"}


def main():
    tests = [
        ("T1 月破单独(无宜神)", {"月破": True}, "未知"),          # ★ 修复目标
        ("T2 月破+天德", {"月破": True, "天德": True}, "可"),
        ("T3 月破+月刑(无德)", {"月破": True, "月刑": True}, "忌"),
        ("T4 月破+月刑+天德", {"月破": True, "月刑": True, "天德": True}, "可"),
        ("T5 月破+灾+厌+天德", {"月破": True, "灾煞": True, "月厌": True, "天德": True}, "忌(不可解)"),
        ("T6 四废+天德", {"四废": True, "天德": True}, "忌(不可解)"),
        ("T7 月破+月害(无德)", {"月破": True, "月害": True}, "忌"),
        ("T8 天吏+天德", {"天吏": True, "天德": True}, "可"),
        ("T9 无神煞", {}, "未知"),
        ("T10 三合+成", {"三合": True, "成": True}, "可"),
        ("T11 月破+三合(宜神)", {"月破": True, "三合": True}, "可"),  # 豁免+有宜神→可
        ("T12 月破+月厌(无德)", {"月破": True, "月厌": True}, "忌"),
    ]
    out = []
    ok_all = True
    for name, day, expect in tests:
        r = adjudicate(day)
        r["name"] = name
        r["expected_prefix"] = expect
        got_pass = r["verdict"] == expect or r["verdict"].startswith(expect)
        r["pass"] = got_pass
        ok_all = ok_all and got_pass
        out.append(r)
        flag = "OK " if got_pass else "XX "
        print(f"{flag}{name:<22} → {r['verdict']:<34} 期望 {expect}")
    print("全部通过:" , ok_all)
    json.dump({"meta": {"date": "2026-12-07", "batch": "20261207_r9",
                        "fix": "解除≠许可：可必有宜用之神；豁免/解仅不忌。",
                        "source": "协纪辨方书卷10月破条'遇有宜用之神则不忌';四废德不解。"},
               "all_pass": ok_all, "tests": out},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
