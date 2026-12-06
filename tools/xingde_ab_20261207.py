# -*- coding: utf-8 -*-
"""刑德 A/B 两型的同宫/相遇数学（2026-12-07，批次 r6）

A 型：刑 4 年、德 5 年，共同木宫起始；同宫条件 n mod4 = n mod5。
B 型：刑德沿同一五行相胜环反向运行；研究相遇时间/位置、五岁复并於土、初始相位多解、中宫节点。

只做数学条件推论，不把模型结论当原典明文。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "xingde_ab_20261207.json")

# A：正确宫序 木、金、火、水；德第五宫为土
A4 = ["木", "金", "火", "水"]
A5 = ["木", "金", "火", "水", "土"]
# B：五行相胜环 木→土→水→火→金→木
RING = ["木", "土", "水", "火", "金"]
INV2 = 3  # 2*3=6≡1 mod5


def a_table():
    rows = []
    for n in range(40):
        j = A4[n % 4]
        d = A5[n % 5]
        rows.append({"n": n, "xing": j, "de": d, "meet": j == d})
    # 同宫年
    meet_years = [r["n"] for r in rows if r["meet"]]
    # 连续段
    runs = []
    start = prev = meet_years[0]
    for y in meet_years[1:]:
        if y == prev + 1:
            prev = y
        else:
            runs.append((start, prev))
            start = prev = y
    runs.append((start, prev))
    return rows, meet_years, runs


def b_enum():
    rows = []
    for a in range(5):
        for b in range(5):
            # 刑 a+n, 德 b-n; meet: a+n = b-n => 2n = b-a => n=(b-a)*3 mod5
            n_meet = ((b - a) * INV2) % 5
            pos = (a + n_meet) % 5
            rows.append({"xing0": RING[a], "de0": RING[b],
                         "meet_time_mod5": n_meet, "meet_pos": RING[pos],
                         "meet_at_tu": RING[pos] == "土"})
    tu = [r for r in rows if r["meet_at_tu"]]
    # 同宫起始
    same = [r for r in rows if r["xing0"] == r["de0"]]
    return rows, tu, same


def main():
    a_rows, meet_years, runs = a_table()
    b_rows, tu, same = b_enum()
    # 中宫禁止：A 型刑不入中；B 型土为普通节点
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r6",
                 "scope": "A/B 两型同宫/相遇的数学条件；不把模型当原典明文。",
                 "source_note": "A 型引 2023 文所引《刑德》‘太阴在甲子，刑德合东方宫，常徙所不胜，合四岁而离，离十六岁而复合；刑不得入中宫，而徙于木’。B 型引 2023 文所述放马滩/银雀山型‘刑徙所胜，德徙所不胜，合于中央土宫，五岁而复并於土’。",
                 "warning": "宫序/起始相位是模型假设；原典版本可能不同。"},
        "A": {
            "order_xing": A4, "order_de": A5,
            "condition": "n mod4 = n mod5 = r, r∈{0,1,2,3}",
            "meet_years_0_39": meet_years,
            "meet_runs": runs,
            "period": 20,
            "meet_count_per_period": 4,
            "apart_years": 16,
            "meet_palaces": [A4[r] for r in range(4)],
            "proof": "n mod4=n mod5=r<4 ⇔ n≡r mod20；每个20年周期有4个连续同宫年，余16年分离。",
            "table_0_19": a_rows[:20],
            "text_relation": "与‘合四岁而离，离十六岁而复合’一致；但这依赖共同宫序与木宫起始。"
        },
        "B": {
            "ring": RING,
            "motion": "刑 +1 年；德 −1 年（同一相胜环反向）",
            "meet_period_years": 5,
            "meet_formula": "n≡(b−a)·3 mod5；会合宫=(a+b)·3 mod5",
            "n_initial_pairs": len(b_rows),
            "n_meet_at_tu": len(tu),
            "meet_at_tu_pairs": tu,
            "same_start_pairs": same,
            "tu_condition": "会合于土 ⇔ a+b≡2 mod5（土 index=1）；共5组初始相位，不是唯一。",
            "both_start_mu": "a=b=木(0) ⇒ 会合宫=木，不是土；若原文要求五岁复并於土，则‘同起于木’不成立。",
            "both_start_tu": "a=b=土(1) ⇒ 会合宫=土；这是最简解，但不是唯一。",
            "central_node": "B 型土为普通节点；若土被禁止，5 环断成路径，相遇位置/周期改变。",
            "all_pairs": b_rows
        },
        "early_wuxing_labels": {
            "义保专制困": "本轮未在所据文本中找到可核验的定义；不把它们映射为生克/相胜的有向关系。需要原始条文后再建关系类型。",
            "status": "unresolved"
        },
        "findings": [
            "A 型同宫条件等价于 n≡0,1,2,3 mod20；4年合、16年离、20年周期；与‘合四岁离十六岁’一致。",
            "A 型的会合宫在木火金水四宫依次出现（按共同宫序）；‘合东方宫’对应起始，不是每年都在东。",
            "B 型反向运行必每5年相遇；会合宫由初始相位和决定，不唯一。",
            "若要求五岁复并於土，则 a+b≡2 mod5，共5组初始相位；仅凭‘复并於土’不能反推唯一初始相位。",
            "若刑德同起于木，则 B 型会合于木，不是土；与‘复并於土’冲突。",
            "中央土作为普通节点（B）还是禁止节点（A）改变可达状态与会合位置；不能把两型混为一个模型。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("A meet", meet_years, "runs", runs)
    print("B tu pairs", len(tu), tu)
    print("same start", same)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
