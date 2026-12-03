# -*- coding: utf-8 -*-
"""
择日四废：真实节气季的日数分布 · 2026-12-04

用 sxtwl 的定气节气（立春/立夏/立秋/立冬）而非任意 90 日窗口，
统计 2000–2030 年每季/每年四废日数，检验“每季二日”的通说。
不判吉凶；不做事件相关。
输出：research/zeri_realcalendar_20261204.json
"""

import json
import os
from collections import Counter, defaultdict

import sxtwl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "zeri_realcalendar_20261204.json")

STEMS = list("甲乙丙丁戊己庚辛壬癸")
BRANCHES = list("子丑寅卯辰巳午未申酉戌亥")
JIAZI = [STEMS[n % 10] + BRANCHES[n % 12] for n in range(60)]
SI_FEI = {
    "春": {"庚申", "辛酉"},
    "夏": {"壬子", "癸亥"},
    "秋": {"甲寅", "乙卯"},
    "冬": {"丙午", "丁巳"},
}
# sxtwl jqIndex: 3 立春, 9 立夏, 15 立秋, 21 立冬
TERM_INDEX = {"春": 3, "夏": 9, "秋": 15, "冬": 21}


def terms_for_year(y):
    out = {}
    for q in sxtwl.getJieQiByYear(y):
        # 该列表会跨到下一年立春；每个 jqIndex 只取第一次出现，避免 2027 立春覆盖 2026 立春
        if q.jqIndex not in out:
            out[q.jqIndex] = q.jd
    return out


def jd_to_date(jd):
    t = sxtwl.JD2DD(jd)
    return int(t.Y), int(t.M), int(t.D)


def day_gz(y, m, d):
    gz = sxtwl.fromSolar(y, m, d).getDayGZ()
    return STEMS[gz.tg] + BRANCHES[gz.dz]


def season_start(y, season):
    terms = terms_for_year(y)
    return terms[TERM_INDEX[season]]


def compute_season(y, season):
    """返回 [start, next_start) 的四废日列表与日数。"""
    start = season_start(y, season)
    order = ["春", "夏", "秋", "冬"]
    idx = order.index(season)
    if idx == 3:
        end = season_start(y + 1, "春")
    else:
        end = season_start(y, order[idx + 1])
    start_day = int(start)
    end_day = int(end)
    days = []
    for jd in range(start_day, end_day):
        yy, mm, dd = jd_to_date(jd)
        gz = day_gz(yy, mm, dd)
        if gz in SI_FEI[season]:
            days.append({"date": f"{yy:04d}-{mm:02d}-{dd:02d}", "ganzhi": gz})
    return {
        "year": y, "season": season,
        "start_jd": start, "end_jd": end,
        "start_date": jd_to_date(start), "end_date": jd_to_date(end),
        "n_days": end_day - start_day,
        "n_sifei": len(days),
        "sifei_days": days,
    }


ROWS = []
for y in range(2000, 2031):
    for season in ["春", "夏", "秋", "冬"]:
        ROWS.append(compute_season(y, season))

SEASON_COUNTS = Counter(r["n_sifei"] for r in ROWS)
YEAR_COUNTS = Counter()
for y in range(2000, 2031):
    YEAR_COUNTS[sum(r["n_sifei"] for r in ROWS if r["year"] == y)] += 1

# 与实际季节长度
LENGTH_COUNTS = Counter(r["n_days"] for r in ROWS)

# 2026 年样例
SAMPLE_2026 = [r for r in ROWS if r["year"] == 2026]

# 与“任意90日窗口”对照：每季两个干支在90日窗口内的分布（旧结果）
OLD_90 = {
    "春": {2: 29, 3: 2, 4: 29},
    "夏": {2: 19, 3: 22, 4: 19},
    "秋": {2: 29, 3: 2, 4: 29},
    "冬": {2: 19, 3: 22, 4: 19},
}

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "真实定气节气季的四废日数；2000–2030；不判吉凶，不做事件相关。",
        "method": "sxtwl.getJieQiByYear 定气；立春/立夏/立秋/立冬为季界；逐日干支匹配四废表。",
    },
    "table": {k: sorted(v) for k, v in SI_FEI.items()},
    "rows": ROWS,
    "season_counts": dict(sorted(SEASON_COUNTS.items())),
    "year_counts": dict(sorted(YEAR_COUNTS.items())),
    "season_length_counts": dict(sorted(LENGTH_COUNTS.items())),
    "sample_2026": SAMPLE_2026,
    "old_90_day_window": OLD_90,
    "conclusions": [
        "四废日数按真实节气季统计，不是固定‘每季二日’；每季可为 2/3/4 日，年度可为 12/13/14 日。",
        "任意 90 日窗口的分布与真实节气季分布不同；不能用 90 日窗口代替真实季节。",
        "季节长度本身随定气变化（约 88–94 日），故四废日数由‘两个干支 × 季节长度/60 相位’共同决定。",
        "四废依节气季，不依农历朔望月；闰月不增加季节。",
        "本统计只做历法/集合计数，不判吉凶，不做历史事件相关。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    print("season counts", dict(sorted(SEASON_COUNTS.items())))
    print("year counts", dict(sorted(YEAR_COUNTS.items())))
    print("season length", dict(sorted(LENGTH_COUNTS.items())))
    print("2026")
    for r in SAMPLE_2026:
        print(" ", r["season"], r["start_date"], r["end_date"], r["n_days"],
              r["n_sifei"], [x["date"] + " " + x["ganzhi"] for x in r["sifei_days"]])
    print("wrote", OUT)
