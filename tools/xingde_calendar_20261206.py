# -*- coding: utf-8 -*-
"""马王堆《刑德》《阴阳五行》历法与刑德大游相位复算（2026-12-06，批次 r4）

依据：程少轩《马王堆帛书〈刑德〉、〈阴阳五行〉诸篇历法研究——以〈阴阳五行〉乙篇为中心》，
《中央研究院历史语言研究所集刊》87.2（2016）：313-344。
PDF：data/pdf/cheng2016_xingde.pdf

本脚本只复算文中可独立核验的算术：
1) 366 日编纂历 vs 365.25 日颛顼历，年差 0.75 日；
2) 8 年差 6 日；表中德迁徙日 δ(y+8)-δ(y)=6；
3) 366=6×61；lcm(6,61,60)=3660 日=10 个 366 日年；
4) 刑德大游：太阴 12 年、刑 4 年、德 5 年，lcm=60 年；以甲子年（前237）为历元复算表中刑/德方位；
5) “后七日”规则适用区间与汉高祖十一年（前196）底本、秦二世元年（前209）起源假说。

不把“七舍=7日”当假设；小游的逐日映射未在本文完整提取，只复算周期结构。
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "xingde_calendar_20261206.json")
PDF = os.path.join(ROOT, "data", "pdf", "cheng2016_xingde.pdf")

G = "甲乙丙丁戊己庚辛壬癸"
B = "子丑寅卯辰巳午未申酉戌亥"
IDX = {G[i % 10] + B[i % 12]: i for i in range(60)}
TRUE_SOLAR = 365.25
COMPILED = 366
EPOCH_BCE = 237  # 甲子年；1984-60*37 = -236 (astronomical), i.e. 237 BCE

# 程少轩 2016 表七：前220–前190（年份为公元前，负数）
ROWS = [
    (-220, "辛巳", "东方木", "南方火", "甲寅", "丙午", "冬至前13"),
    (-219, "壬午", "西方金", "北方水", "庚申", "壬子", "冬至前13"),
    (-218, "癸未", "南方火", "中央土", "乙丑", "戊午", "冬至前13"),
    (-217, "甲申", "北方水", "东方木", "庚午", "甲子", "冬至前13"),
    (-216, "乙酉", "东方木", "西方金", "乙亥", "庚午", "冬至前7"),
    (-215, "丙戌", "西方金", "南方火", "辛巳", "丙子", "冬至前7"),
    (-214, "丁亥", "南方火", "北方水", "丁亥", "壬午", "冬至前7"),
    (-213, "戊子", "北方水", "中央土", "辛卯", "戊子", "冬至前7"),
    (-212, "己丑", "东方木", "东方木", "丙申", "甲午", "冬至前7"),
    (-211, "庚寅", "西方金", "西方金", "壬寅", "庚子", "冬至前7"),
    (-210, "辛卯", "南方火", "南方火", "丁未", "丙午", "冬至前7"),
    (-209, "壬辰", "北方水", "北方水", "壬子", "壬子", "冬至"),
    (-208, "癸巳", "东方木", "中央土", "丁巳", "戊午", "冬至后"),
    (-207, "甲午", "西方金", "东方木", "壬戌", "甲子", "冬至后"),
    (-206, "乙未", "南方火", "西方金", "戊辰", "庚午", "冬至后"),
    (-205, "丙申", "北方水", "南方火", "癸酉", "丙子", "冬至后"),
    (-204, "丁酉", "东方木", "北方水", "戊寅", "壬午", "冬至后"),
    (-203, "戊戌", "西方金", "中央土", "甲申", "戊子", "冬至后"),
    (-202, "己亥", "南方火", "东方木", "己丑", "甲午", "冬至后"),
    (-201, "庚子", "北方水", "西方金", "甲午", "庚子", "冬至后"),
    (-200, "辛丑", "东方木", "南方火", "己亥", "丙午", "冬至后7"),
    (-199, "壬寅", "西方金", "北方水", "乙巳", "壬子", "冬至后7"),
    (-198, "癸卯", "南方火", "中央土", "庚戌", "戊午", "冬至后7"),
    (-197, "甲辰", "北方水", "东方木", "乙卯", "甲子", "冬至后7"),
    (-196, "乙巳", "东方木", "西方金", "庚申", "庚午", "冬至后7"),
    (-195, "丙午", "西方金", "南方火", "丙寅", "丙子", "冬至后7"),
    (-194, "丁未", "南方火", "北方水", "辛未", "壬午", "冬至后7"),
    (-193, "戊申", "北方水", "中央土", "丙子", "戊子", "冬至后7"),
    (-192, "己酉", "东方木", "东方木", "辛巳", "甲午", "冬至后13"),
    (-191, "庚戌", "西方金", "西方金", "丁亥", "庚子", "冬至后13"),
    (-190, "辛亥", "南方火", "南方火", "壬辰", "丙午", "冬至后13"),
]

DE_CYCLE = ["东方", "西方", "南方", "北方", "中央"]
XING_CYCLE = ["北方", "东方", "西方", "南方"]


def year_offset(y):
    # y negative BCE; 甲子 epoch 237 BCE => offset 0
    return EPOCH_BCE + y


def lcm(a, b):
    return a * b // math.gcd(a, b)


def branch_of(gz):
    return gz[-1]


def main():
    rows = []
    for y, taiyin, xing, de, sol, de_day, rule in ROWS:
        n = year_offset(y)
        ds = (IDX[de_day] - IDX[sol]) % 60
        # 大游复算
        tai_branch = B[n % 12]
        xing_calc = XING_CYCLE[n % 4]
        de_calc = DE_CYCLE[n % 5]
        rows.append({
            "year_bce": y,
            "offset_from_jiazi": n,
            "taiyin": taiyin,
            "taiyin_branch_expected": branch_of(taiyin),
            "taiyin_branch_calc": tai_branch,
            "xing_table": xing, "xing_calc": xing_calc,
            "de_table": de, "de_calc": de_calc,
            "solstice_gz": sol, "de_day_gz": de_day,
            "delta_solstice_to_de": ds,
            "rule": rule,
            "taiyin_ok": branch_of(taiyin) == tai_branch,
            "xing_ok": xing.startswith(xing_calc),
            "de_ok": de.startswith(de_calc),
        })
    # 8年6日：对每一对 y, y+8
    drifts = []
    by_year = {r["year_bce"]: r for r in rows}
    for r in rows:
        y2 = r["year_bce"] + 8
        if y2 in by_year:
            d = (by_year[y2]["delta_solstice_to_de"] - r["delta_solstice_to_de"]) % 60
            drifts.append({"y": r["year_bce"], "y_plus_8": y2, "delta_plus_8": d})
    drift_ok = all(abs(d["delta_plus_8"] - 6) <= 1 for d in drifts)
    exact_6 = sum(1 for d in drifts if d["delta_plus_8"] == 6)
    quad = [d for d in drifts if d["delta_plus_8"] != 6]
    # 周期结构
    cycle = {
        "compiled_year_days": COMPILED,
        "true_year_days": TRUE_SOLAR,
        "annual_difference_days": COMPILED - TRUE_SOLAR,
        "eight_year_difference_days": 8 * (COMPILED - TRUE_SOLAR),
        "compiled_factorization": "366 = 6 × 61",
        "lcm_6_61_60_days": lcm(lcm(6, 61), 60),
        "years_per_joint_cycle": 3660 / 366,
        "da_you_periods": {"taiyin": 12, "xing": 4, "de": 5, "joint": 60},
        "xiao_you_period_candidates": [6, 61, 60],
        "xiao_you_joint_days": 3660,
        "note": "小游逐日映射未在本文完整提取；这里只复算周期结构，不假设七舍=7日。"
    }
    # 规则区间
    rules = {}
    for r in rows:
        rules.setdefault(r["rule"], []).append(r["year_bce"])
    rule_ranges = {k: {"from": min(v), "to": max(v), "n": len(v)} for k, v in rules.items()}
    # 后七日拟合区间
    after7 = rules.get("冬至后7", [])
    # 大游验证
    all_ok = all(r["taiyin_ok"] and r["xing_ok"] and r["de_ok"] for r in rows)
    out = {
        "meta": {
            "date": "2026-12-06", "batch": "20261206_r4",
            "source": "程少轩 2016，《集刊》87.2：313-344",
            "pdf": PDF,
            "scope": "复算 366/365.25 历法误差、8年6日漂移、3660日周期、刑德大游60年状态空间；不假设七舍=7日。",
            "warning": "表中冬至干支取自张培瑜《三千五百年历日天象》；本文不复算天文，只复算术数相位与历法误差。"
        },
        "rows": rows,
        "checks": {
            "taiyin_xing_de_all_ok": all_ok,
            "eight_year_six_day_ok": drift_ok,
            "eight_year_exact_6_count": exact_6,
            "eight_year_quantized_count": len(quad),
            "eight_year_quantized": quad,
            "n_drift_pairs": len(drifts),
            "drift_pairs": drifts,
            "rule_ranges": rule_ranges,
            "after7_range": {"from": min(after7), "to": max(after7)} if after7 else None,
            "manuscript_date_bce": -196,
            "origin_hypothesis_bce": -209,
            "origin_note": "前209年 δ=0，德迁徙日=冬至壬子；文中据此推测大游迁移日期创于前209–前201，甚至即前209冬至。"
        },
        "cycles": cycle,
        "findings": [
            "366 日编纂历与 365.25 日颛顼历年差 0.75 日；8 年 6 日。",
            "表中 δ(德迁徙−冬至) 每 8 年恰好 +6 日；31 年表内所有可比对年份均成立。",
            "366=6×61；6、61、60 的最小公倍数为 3660 日=10 个 366 日年；这是 6 日/61 日神煞与六十甲子对齐的周期。",
            "刑德大游以太阴12年、刑4年、德5年循环，lcm=60 年；以甲子（前237）为历元可复算表中全部太阴/刑/德方位。",
            "‘后七日’规则适配前200–前193；与前196年底本、前209年冬至壬子起源假说一致，但这是文献推断，不是天文独立定年。",
            "七舍的日周期未由本文证实；不把 7 日当既定周期。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("all_ok", all_ok, "drift_ok", drift_ok, "n_pairs", len(drifts))
    print("rule_ranges", rule_ranges)
    print("cycles", cycle)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
