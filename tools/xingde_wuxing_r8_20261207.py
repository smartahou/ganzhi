# -*- coding: utf-8 -*-
"""刑德·五行 r8 修正版 · 2026-12-07 (真实日期)

用户 r8 修正：
 (1) A 型应为 木→金→火→水 四方运行，德再入土。（xingde_ab_20261207.json 的"木火金水"序列作废）
 (2) B 型"五岁复并於土"只确定"周期性会合于土"；要得"初相皆土"还需额外规定
     (a) 共同起始 且 (b) 该起始正是会合时刻。故初相=土是**条件推论**，非已考证历史起例。

原典（《淮南子·天文训》 ctext 天文訓 n3075）：
 "太陰在甲子，刑德合東宮，常徙所不勝，合四歲而離，離十六歲而複合。
  所以離者，刑不得入中宮，而徙於木。"
 → A 型只"刑不得入中宫"，德可入土。

五行相胜：水胜火、火胜金、金胜木、木胜土、土胜水。
 所胜=我克；所不胜=克我。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "xingde_wuxing_r8_20261207.json")

KE = {"水": "火", "火": "金", "金": "木", "木": "土", "土": "水"}  # 我克(所胜)


def ke_wo(w):  # 克我(所不胜)
    for a, b in KE.items():
        if b == w:
            return a


def walk(start, mode, n):
    seq = [start]
    cur = start
    for _ in range(n):
        cur = KE[cur] if mode == "suosheng" else ke_wo(cur)
        seq.append(cur)
    return seq


def a_type():
    # 德徙所不胜(克我)，可入土：木→金→火→水→土→木
    de = walk("木", "busheng", 5)
    # 刑徙所不胜，但遇土不入中宫而回木：木→金→火→水→(土跳)→木
    xg = []; cur = "木"; xg.append(cur)
    while True:
        nxt = ke_wo(cur)
        if nxt == "土":
            nxt = "木"           # 刑不得入中宫→回木
        xg.append(nxt); cur = nxt
        if cur == "木" and len(xg) > 1:
            break
    return {"de": de, "xing": xg,
            "de_four_corners": de[:4], "xing_four_corners": xg[:4],
            "note": "A型四方运行=木→金→火→水；德再入土(第5步)=土。"}


def b_type(start):
    de = walk(start, "busheng", 5)  # 德徙所不胜
    xg = walk(start, "suosheng", 5)  # 刑徙所胜
    rows = [{"year": y, "de": de[y], "xing": xg[y], "same": de[y] == xg[y]}
            for y in range(6)]
    return {"start": start, "de_chain": de, "xing_chain": xg, "rows": rows,
            "rejoin_palace_year5": de[5] if de[5] == xg[5] else None}


def main():
    a = a_type()
    starts = {s: b_type(s) for s in ["土", "木", "金", "火", "水"]}
    # 哪些起点能让"第5年并於土"
    tu_starts = [s for s, v in starts.items() if v["rejoin_palace_year5"] == "土"]
    payload = {
        "meta": {
            "date": "2026-12-07", "batch": "20261207_r8",
            "source": "《淮南子·天文训》(ctext 天文訓 n3075/n3072)",
            "correction": "A型木金火水(土)；xingde_ab 的木火金水作废。B型初相=土降为条件推论。",
        },
        "wuxing_ke": KE,
        "A_type": a,
        "B_type_by_start": starts,
        "B_type_resolution": {
            "fact": "两链皆5年闭环，必在起点每5年重合并；'五岁复并於土'指定合并处=土。",
            "conditional": "要得'初相皆土'，需额外规定(a)共同起始、(b)起始即为会合时刻；缺此则为条件推论。",
            "starts_yielding_tu_rejoin": tu_starts,
            "verdict": "仅'同起于土'使第5年并於土；同起于木则并於木(与原文冲突)。但这只排除'同起于木'，"
                       "若二者非共同起始，则不必然初相皆土——故不是已考证的唯一起例。",
        },
        "huainanzi_yibao_zhuanzhi_kun": {
            "quote": "水生木，木生火，火生土，土生金，金生水。子生母曰義，母生子曰保，"
                     "子母相得曰專，母勝子曰制，子勝母曰困。",
            "application": "以勝擊殺，勝而無報；以專從事，而有功；以義行理，名立而不墮；"
                           "以保畜養，萬物蕃昌；以困舉事，破滅死亡。",
            "note": "五关系直接用于'击殺/从事/行理/畜養/举事'——是行动与实际判断的语法，非仅抽象分类；"
                    "语境是相生母子，不是刑德方向。",
        },
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=str)

    print("A型 德:", "→".join(a["de"]), "| 刑:", "→".join(a["xing"]))
    print("  A型四方:", "→".join(a["de_four_corners"]), "(德再入土)")
    print("B型 起于土 第5年并:", starts["土"]["rejoin_palace_year5"])
    print("B型 起于木 第5年并:", starts["木"]["rejoin_palace_year5"])
    print("能使第5年并於土的起点:", tu_starts)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
