# -*- coding: utf-8 -*-
"""早期五行·刑德 B 型初始相位与土宫地位检验 · 2026-12-17 (r7)

用户第 III 项要点：
 - A 型原文是“刑不得入中宫”，而非“刑德都不入中宫”；德可入土，刑被排除。
 - B 型“五岁而复并於土”：检验是否以土宫为共同起点。

五行相胜：水胜火、火胜金、金胜木、木胜土、土胜水。
  所胜=我克；所不胜=克我。
A 型：刑德皆徙“所不胜”(克我)；德可入土，刑遇土不入而回木 → lcm(4,5)=20。
B 型：刑徙“所胜”(我克)，德徙“所不胜”(克我)；两者 5 年含土，五岁复并於土。

本脚本计算 B 型在两种起例下的逐年宫位，看哪一个起例能让“复并於土”成立。

输出：research/xingde_wuxing_b_phase_20261217.json
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "xingde_wuxing_b_phase_20261217.json")

KE = {"水": "火", "火": "金", "金": "木", "木": "土", "土": "水"}   # 我克(所胜)


def ke_wo(w):           # 克我(所不胜)：反查 KE
    for a, b in KE.items():
        if b == w:
            return a
    raise KeyError(w)


def chain(start, step, n=5):
    """step=KE 表示徙所胜(我克)；step=ke_wo 表示徙所不胜(克我)。返回 n+1 个宫位(含起点与回到点)。"""
    seq = [start]
    cur = start
    for _ in range(n):
        nxt = KE[cur] if step == "suosheng" else ke_wo(cur)
        cur = nxt
        seq.append(cur)
    return seq


def b_type(start):
    de = chain(start, "busheng")   # 德徙所不胜(克我)
    xg = chain(start, "suosheng")  # 刑徙所胜(我克)
    rows = []
    for y in range(len(de)):
        rows.append({"year": y, "de": de[y], "xing": xg[y],
                     "same": de[y] == xg[y]})
    return {"start": start, "de_chain": de, "xing_chain": xg, "rows": rows,
            "rejoin_at_year5": de[5] == xg[5], "rejoin_palace": de[5] if de[5] == xg[5] else None}


def a_type():
    # 德徙所不胜(5年)，刑徙所不胜但遇土不入(4年，跳土)
    de = ["木"]; xg = ["木"]
    de_chain, xg_chain = chain("木", "busheng", 5), ["木"]
    # 刑：木→金→火→水→(遇土不入)→回木
    cur = "木"
    xg4 = [cur]
    while True:
        nxt = ke_wo(cur)
        if nxt == "土":       # 刑不得入中宫 → 跳回木
            nxt = "木"
        xg4.append(nxt)
        cur = nxt
        if cur == "木" and len(xg4) > 1:
            break
    return {"de": de_chain, "xing": xg4}


def main():
    b_tu = b_type("土")
    b_mu = b_type("木")
    a = a_type()

    payload = {
        "meta": {
            "date": "2026-12-17", "batch": "20261217_r7",
            "fact": "所胜=我克，所不胜=克我(关系词，非能力判断)。",
            "warning": "土宫'刑主动克伐、德受制而化'是 E4 比较性解释，非原典明文。",
        },
        "wuxing_ke": KE,
        "A_type": {
            "rule": "刑德皆徙所不胜；德入土(5年)，刑不得入中宫而回木(4年)",
            "de_chain": a["de"], "xing_chain": a["xing"],
            "lcm": 20,
            "note": "A型原文: '刑不得入中宫而徙于木'——只是刑不入土，德可入土。",
        },
        "B_type_start_TU": b_tu,
        "B_type_start_MU": b_mu,
        "resolution": {
            "question": "B型是否以土宫为共同起点?",
            "logic": ("刑、德各为 5 年闭环，必在其起点每 5 年重合并。"
                      "'五岁而复并於土' 指定合并处=土，故共同起点只能是土。"),
            "start_TU_year5": {"de": b_tu["de_chain"][5], "xing": b_tu["xing_chain"][5],
                               "rejoin": b_tu["rejoin_palace"]},
            "start_MU_year5": {"de": b_mu["de_chain"][5], "xing": b_mu["xing_chain"][5],
                               "rejoin": b_mu["rejoin_palace"]},
            "verdict": "仅'起于土'能让二者第 5 年并於土；'起于木'会让二者并於木，与原文'并於土'矛盾。故 B 型初相=土。",
        },
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=str)

    print("A 型 德:", e(a["de"]), "| 刑:", e(a["xing"]), "| lcm=20")
    print("\nB 型 起于土:")
    for r in b_tu["rows"]:
        print(f"  年{r['year']}: 德{r['de']} 刑{r['xing']}  {'<并>' if r['same'] else ''}")
    print("  第5年并於:", b_tu["rejoin_palace"])
    print("\nB 型 起于木:")
    for r in b_mu["rows"]:
        print(f"  年{r['year']}: 德{r['de']} 刑{r['xing']}  {'<并>' if r['same'] else ''}")
    print("  第5年并於:", b_mu["rejoin_palace"])
    print("\n判定:", payload["resolution"]["verdict"])
    print("wrote", OUT)


def e(seq):
    return "→".join(seq)


if __name__ == "__main__":
    main()