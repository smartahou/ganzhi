# -*- coding: utf-8 -*-
"""刑德 2023 再考：366 历、甲子朔立春、6n 关系、上朔/节上朔、大小游（2026-12-06，批次 r5）

依据：高洁、程少轩《马王堆帛书〈刑德〉、〈阴阳五行〉诸篇历法与神煞再考》，
《中央研究院历史语言研究所集刊》94.4（2023）：783-816。
PDF：data/pdf/gao_cheng_2023_xingde.pdf；文本：data/pdf/gao_cheng_2023_xingde.txt。

本脚本只做可复算的算术：
1) 60 年立春、年首上朔、节上朔、凶、冬至/夏至干支；
2) ChatGPT 的 6n 关系及其推论；
3) 大游 12/4/5/60 状态；
4) 小游 60 日 10 步序列；
5) 196/197 BCE 实际上朔修正；
6) 2016/2023 同异分类。

不把理想 366 历的恒等式直接推广到实际历史历日。
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "xingde_2023_recheck_20261206.json")
G = "甲乙丙丁戊己庚辛壬癸"
B = "子丑寅卯辰巳午未申酉戌亥"
IDX = {G[i % 10] + B[i % 12]: i for i in range(60)}
JIAZI = [G[i % 10] + B[i % 12] for i in range(60)]
DE_CYCLE = ["东方木", "西方金", "南方火", "北方水", "中央土"]
XING_CYCLE = ["北方水", "东方木", "西方金", "南方火"]
# 24 节气在 366 日年中的累计日（立春=0；15.25 日/节气，取整）
TERM_OFFSETS = {name: int(round(i * 15.25)) for i, name in enumerate([
    "立春", "雨水", "惊蛰", "春分", "清明", "谷雨", "立夏", "小满", "芒种", "夏至",
    "小暑", "大暑", "立秋", "处暑", "白露", "秋分", "寒露", "霜降", "立冬", "小雪",
    "大雪", "冬至", "小寒", "大寒"])}
JIE = ["立春", "清明", "芒种", "立秋", "寒露", "大雪"]
# 小游 10 步（每 6 日）从帛书文本提取的宫位序列
XIAOYOU = [
    {"day": "丙午", "palace": "南宫"},
    {"day": "壬子", "palace": "东北宫"},
    {"day": "戊午", "palace": "中宫"},
    {"day": "甲子", "palace": "东南宫"},
    {"day": "庚午", "palace": "西宫"},
    {"day": "丙子", "palace": "西南宫"},
    {"day": "壬午", "palace": "北宫"},
    {"day": "戊子", "palace": "中柱北市"},
    {"day": "甲午", "palace": "东宫"},
    {"day": "庚子", "palace": "西北宫"},
]


def gz(i):
    return JIAZI[i % 60]


def year_rows():
    rows = []
    for n in range(60):
        li = (6 * n) % 60
        ss = (6 * n - 1) % 60
        jie = [(6 * n - 1 + k) % 60 for k in range(6)]
        xiong = [(6 * n - 1 + 11 + k) % 60 for k in range(6)]
        rows.append({
            "n": n, "year": JIAZI[n], "de_gong": DE_CYCLE[n % 5],
            "li_chun": gz(li), "li_chun_idx": li,
            "shang_shuo": gz(ss), "shang_shuo_idx": ss,
            "jie_shang_shuo": [gz(x) for x in jie],
            "xiong": [gz(x) for x in xiong],
            "dong_zhi": gz(6 * n + TERM_OFFSETS["冬至"]),
            "xia_zhi": gz(6 * n + TERM_OFFSETS["夏至"]),
            "taiyin": JIAZI[n], "xing": XING_CYCLE[n % 4], "de": DE_CYCLE[n % 5],
        })
    return rows


def main():
    rows = year_rows()
    # 6n 性质
    li_idx = [r["li_chun_idx"] for r in rows]
    period10 = len({(6 * n) % 60 for n in range(60)}) == 6  # 60 年内有 6 个不同值? 6n mod60 有 10 个值
    distinct = sorted(set(li_idx))
    branches = sorted(set(B[i % 12] for i in li_idx))
    # 6n mod60 的不同值 = 10 个（0,6,...,54），周期 10
    sixn = {
        "distinct_values": distinct,
        "n_distinct": len(distinct),
        "period_years": 10,
        "branches": branches,
        "branch_rule": "n 偶→子；n 奇→午",
        "de_gong_by_day_stem": "德宫 = n mod5；6n mod10 决定 n mod5，故理想模型中德宫由立春/迁徙日天干决定。",
        "redundancy": "立春日（周期10）与德宫（周期5）不独立；太阴12、刑4 提供额外相位；联合仍为60年。",
        "math_reason": "366 ≡ 6 (mod 60)；甲子年甲子朔立春 => 第 n 年立春/迁徙日 = 6n mod60。"
    }
    # 冬至/夏至分支
    dz_branches = sorted(set(r["dong_zhi"][-1] for r in rows))
    xz_branches = sorted(set(r["xia_zhi"][-1] for r in rows))
    # 60 年表验证：与 2023 表二/表三前 10 行人工核对
    expected_li = ["甲子", "庚午", "丙子", "壬午", "戊子", "甲午", "庚子", "丙午", "壬子", "戊午"]
    expected_ss = ["癸亥", "己巳", "乙亥", "辛巳", "丁亥", "癸巳", "己亥", "乙巳", "辛亥", "丁巳"]
    check_li = [r["li_chun"] for r in rows[:10]] == expected_li
    check_ss = [r["shang_shuo"] for r in rows[:10]] == expected_ss
    # 节上朔表四验证（甲子..癸酉 10 行）
    expected_jie = [
        ["癸亥", "甲子", "乙丑", "丙寅", "丁卯", "戊辰"],
        ["己巳", "庚午", "辛未", "壬申", "癸酉", "甲戌"],
        ["乙亥", "丙子", "丁丑", "戊寅", "己卯", "庚辰"],
        ["辛巳", "壬午", "癸未", "甲申", "乙酉", "丙戌"],
        ["丁亥", "戊子", "己丑", "庚寅", "辛卯", "壬辰"],
        ["癸巳", "甲午", "乙未", "丙申", "丁酉", "戊戌"],
        ["己亥", "庚子", "辛丑", "壬寅", "癸卯", "甲辰"],
        ["乙巳", "丙午", "丁未", "戊申", "己酉", "庚戌"],
        ["辛亥", "壬子", "癸丑", "甲寅", "乙卯", "丙辰"],
        ["丁巳", "戊午", "己未", "庚申", "辛酉", "壬戌"],
    ]
    check_jie = [r["jie_shang_shuo"] for r in rows[:10]] == expected_jie
    # 凶表五验证前 10 行
    expected_xiong = [
        ["甲戌", "乙亥", "丙子", "丁丑", "戊寅", "己卯"],
        ["庚辰", "辛巳", "壬午", "癸未", "甲申", "乙酉"],
        ["丙戌", "丁亥", "戊子", "己丑", "庚寅", "辛卯"],
        ["壬辰", "癸巳", "甲午", "乙未", "丙申", "丁酉"],
        ["戊戌", "己亥", "庚子", "辛丑", "壬寅", "癸卯"],
        ["甲辰", "乙巳", "丙午", "丁未", "戊申", "己酉"],
        ["庚戌", "辛亥", "壬子", "癸丑", "甲寅", "乙卯"],
        ["丙辰", "丁巳", "戊午", "己未", "庚申", "辛酉"],
        ["壬戌", "癸亥", "甲子", "乙丑", "丙寅", "丁卯"],
        ["戊辰", "己巳", "庚午", "辛未", "壬申", "癸酉"],
    ]
    check_xiong = [r["xiong"] for r in rows[:10]] == expected_xiong
    # 小游 60 日验证
    xy = []
    for k, item in enumerate(XIAOYOU):
        base = IDX[item["day"]]
        xy.append({"step": k, "day": item["day"], "idx": base,
                   "palace": item["palace"],
                   "next_delta": (IDX[XIAOYOU[(k + 1) % 10]["day"]] - base) % 60})
    xy_60 = all(x["next_delta"] == 6 for x in xy[:-1]) and xy[-1]["next_delta"] == 6
    # 实际历法：196/197 BCE 上朔
    actual = []
    for year_bce, li, ss, note in [
        (-196, "丙午", "乙巳", "立春前一日乙巳，恰为亥/巳，取乙巳"),
        (-197, "辛丑", "己亥", "立春前一日庚子非亥/巳，取前二日己亥"),
    ]:
        actual.append({"year_bce": year_bce, "li_chun": li, "li_idx": IDX[li],
                       "shang_shuo": ss, "ss_idx": IDX[ss],
                       "delta": (IDX[ss] - IDX[li]) % 60, "note": note})
    # 2016 vs 2023
    comparison = [
        {"topic": "366 日编纂历", "y2016": "提出编纂使用历法 366 日", "y2023": "沿用；明确历元与上朔",
         "status": "相同"},
        {"topic": "6n 表", "y2016": "子午干支=德迁徙日；后七日推断 196/209",
         "y2023": "子午干支=立春日；6n 是 366 历的数学结果", "status": "数值同、解释修订"},
        {"topic": "位春", "y2016": "未定/异说", "y2023": "读为立春", "status": "2023 修订"},
        {"topic": "上朔", "y2016": "春分后七日起算的第一个亥/巳（气上朔）",
         "y2023": "立春前一日；其他为节上朔（清明/芒种/立秋/寒露/大雪前一日）", "status": "2023 修订"},
        {"topic": "小游周期", "y2016": "6/61/60，lcm 3660 日", "y2023": "小游 60 日循环；批评 66 日说",
         "status": "2023 强调 60 日"},
        {"topic": "196/209 推断", "y2016": "后七日适配 200–193，底本约前196，起源或前209",
         "y2023": "用前196实际上朔乙巳解释帛书；上朔起源具体时间不明，未保留前209说", "status": "2023 修正/收回"},
        {"topic": "太岁超辰", "y2016": "未重点讨论", "y2023": "论证秦末至太初无超辰；太初十五月不分两年",
         "status": "2023 新增"},
        {"topic": "实际历法修正", "y2016": "用 0.75 日/年误差调整德迁徙规则",
         "y2023": "上朔改为实际立春前最近亥/巳；年内重复年首上朔", "status": "修订"}
    ]
    out = {
        "meta": {"date": "2026-12-06", "batch": "20261206_r5",
                 "source": "高洁、程少轩 2023，《集刊》94.4：783-816",
                 "pdf": "data/pdf/gao_cheng_2023_xingde.pdf",
                 "scope": "366 历、甲子朔立春、6n、上朔/节上朔、大小游、实际修正；不把理想恒等式推广到实际历日。",
                 "warning": "60 年表是公式生成并与论文表抽样核对；不是 60 次独立原典验证。"},
        "epoch": "甲子年正月甲子朔立春；岁实 366 日",
        "year_rows": rows,
        "checks": {
            "li_chun_10_ok": check_li, "shang_shuo_10_ok": check_ss,
            "jie_shang_shuo_10_ok": check_jie, "xiong_10_ok": check_xiong,
            "xiaoyou_6day_ok": xy_60,
            "dong_zhi_branches": dz_branches, "xia_zhi_branches": xz_branches,
            "n_rows": len(rows)
        },
        "sixn": sixn,
        "xiaoyou": xy,
        "actual_calendar": actual,
        "comparison_2016_2023": comparison,
        "findings": [
            "366 ≡ 6 (mod60)，甲子年甲子朔立春 => 第 n 年立春日 = 6n mod60；周期 10；地支只子/午。",
            "6n 关系是 366 历的数学必然，不是原典独立规定的德迁徙规则；2023 把它解释为立春日。",
            "德宫 = n mod5；6n mod10 决定 n mod5，故理想模型中德宫可由立春日天干决定；这是模型冗余，不等于原典规则。",
            "上朔 = 立春前一日 = 6n−1；节上朔 = 上朔 + 0..5（六个节，61 日间隔）；凶 = 上朔 + 11 + k（约晚 12 日，含首日）。",
            "冬至/夏至在 366 历中分别为 6n+320/6n+137；地支只申/寅与巳/亥。",
            "大游：太阴12、刑4、德5，lcm=60；小游：10 步×6 日=60 日，不是 66 日。",
            "实际历法下 6n 失效：前196 丙午立春→乙巳上朔；前197 辛丑立春→己亥（前二日，因庚子非亥/巳）。",
            "2016 的 6n/366/8年6日被 2023 保留；子午=德迁徙、上朔=春分后七日、196/209 推断被修订或收回。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("checks", out["checks"])
    print("sixn", sixn)
    print("actual", actual)
    print("xiaoyou 60", xy_60)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
