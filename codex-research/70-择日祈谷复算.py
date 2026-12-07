"""用嘉庆四年事前谕旨复算祈谷，与《实录》和《协纪》正月铺注对读。"""

import argparse
import json
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from adapter_sxwnl import GAN, ZHI, day_from_greg, gz_name, jdn_from_gregorian
import sxtwl


ONE_DAY = timedelta(days=1)
TEN_DAYS = timedelta(days=10)
EARLIEST_YEAR = 1645
LATEST_YEAR = 2200
ARCHIVE = "https://zh.wikisource.org/zh-hans/仁宗睿皇帝實錄/卷{}"
ORDER = "建除满平定执破危成收开闭"
# 卷十的生成与裁决均只用到本轮涉及的条目。其余日的完整铺注待核。
MONTH_ONE_GODS = {"月破": "申", "月厌": "戌", "月刑": "巳", "月害": "巳",
                  "劫煞": "亥", "灾煞": "子", "月煞": "丑", "往亡": "寅"}
# 年、当地农历正月内的日干支、卷号。用适配器和廖氏月朔还原日数。
OBSERVED = {
    1796: ("辛酉", 1),
    1806: ("辛酉", 156), 1807: ("辛亥", 173), 1808: ("辛亥", 191),
    1809: ("辛未", 206), 1810: ("辛酉", 224), 1811: ("辛未", 238),
    1812: ("辛巳", 253), 1813: ("辛巳", 265),
}


def calendar_year(year):
    start = date(year, 1, 15)
    dates = [start + n * ONE_DAY for n in range(66)]
    calendar = {d: day_from_greg(d.year, d.month, d.day) for d in dates}
    terms = {
        c.getJieQi(): (d, c.getJieQiJD())
        for d, c in calendar.items() if c.hasJieQi()
    }
    new_year = next(d for d, c in calendar.items()
                    if c.getLunarMonth() == 1 and c.getLunarDay() == 1)
    xin_days = []
    for d, c in calendar.items():
        jdn = jdn_from_gregorian(d.year, d.month, d.day)
        index = (jdn + 49) % 60
        gz = c.getDayGZ()
        assert (gz.tg, gz.dz) == (index % 10, index % 12), (d, gz_name(index))
        if gz.tg == GAN.index("辛"):
            xin_days.append(d)
    spring, spring_jd = terms[3]
    awakening, _ = terms[5]
    return calendar, new_year, xin_days, spring, spring_jd, awakening


def month_one(gz):
    branch = gz[1]
    labels = [name for name, day_branch in MONTH_ONE_GODS.items() if branch == day_branch]
    if gz[0] == "辛":
        labels.append("月德合")
    if gz in ("庚申", "辛酉"):
        labels.append("四废")
    if gz == "辛酉":
        labels.append("三阴")
    return {
        "建除": ORDER[(ZHI.index(branch) - ZHI.index("寅")) % 12],
        "相关神煞": labels,
        "铺注": "诸事不宜" if gz == "辛酉" else None,
    }


def calc(year):
    cal, new, xin, spring, spring_jd, awakening = calendar_year(year)
    first_after = next(d for d in xin if d > spring)
    first_lunar = next(d for d in xin if d >= new)
    lower = new + 3 * ONE_DAY
    strict = next(d for d in xin if d >= lower and d > spring)
    inclusive = next(d for d in xin if d >= lower and d >= spring)
    day4_only = next(d for d in xin if d >= lower)
    one_deferral = first_after if first_after >= lower else first_after + TEN_DAYS
    skipped = (strict - first_after).days // 10
    assert strict == max(day4_only, first_after)
    assert (strict - max(lower, spring + ONE_DAY)).days in range(10)
    assert strict.year == year and cal[strict].getLunarMonth() == 1

    def summary(d):
        c = cal[d]
        gz = c.getDayGZ()
        zi = GAN[gz.tg] + ZHI[gz.dz]
        return {
            "公历": d.isoformat(),
            "农历月": c.getLunarMonth(),
            "农历日": c.getLunarDay(),
            "干支": zi,
            "节月": ZHI[c.getMonthGZ().dz],
            "相对立春日": (d - spring).days,
            "寅月检项": month_one(zi) if spring < d < awakening else None,
        }

    spring_time = sxtwl.JD2DD(spring_jd)
    results = {
        "公元年": year,
        "正月朔": summary(new),
        "立春": summary(spring),
        "立春现代历算时分": "{:02d}:{:02d}".format(int(spring_time.h), int(spring_time.m)),
        "惊蛰": summary(awakening),
        "纯上辛": summary(first_lunar),
        "只避初一至初三": summary(day4_only),
        "立春后仅递延一次": summary(one_deferral),
        "初四后含立春当天": summary(inclusive),
        "初四起严格晚于立春日": summary(strict),
        "严格制跳过春后辛日数": skipped,
        "同日同为辛": spring in xin,
        "初七保留祭期": cal[strict].getLunarDay() == 7,
        "候选日": [summary(d) for d in xin if min(new, spring) - TEN_DAYS <= d <= strict + TEN_DAYS],
    }
    if year in OBSERVED:
        observed_gz, volume = OBSERVED[year]
        observed = next(d for d in xin if d >= new and cal[d].getLunarMonth() == 1
                        and ZHI[cal[d].getDayGZ().dz] == observed_gz[1])
        results["实录"] = {"日期": summary(observed), "卷": volume, "原文": ARCHIVE.format(volume),
                        "早于谕旨": year < 1800}
    return results


def independent_new_year(results):
    table = ROOT / "_tools" / "cc_months.jsonl"
    years = {row["公元年"] for row in results if "实录" in row}
    cny = {}
    with table.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if row["y"] in years:
                cny[row["y"]] = date(*row["starts"][0]).isoformat()
    assert set(cny) == years
    return cny


def model_counts(year_rows):
    history = [r for r in year_rows if "实录" in r and not r["实录"]["早于谕旨"]]
    models = ("纯上辛", "只避初一至初三", "立春后仅递延一次", "初四后含立春当天", "初四起严格晚于立春日")
    model_hits = {
        model: [r["公元年"] for r in history if r[model] == r["实录"]["日期"]]
        for model in models
    }
    absences = [r["公元年"] for r in history
                if r["实录"]["日期"]["寅月检项"] and r["实录"]["日期"]["寅月检项"]["铺注"]]
    return {"史例数": len(history), "命中年": model_hits, "错误排除年（三阴列为祈谷硬忌）": absences}


def calculate(start, end):
    rows = [calc(y) for y in range(start, end + 1)]
    cny = independent_new_year(rows)
    for r in rows:
        y = r["公元年"]
        if y in cny:
            assert cny[y] == r["正月朔"]["公历"], (y, cny[y], r["正月朔"])
            r["实录"]["廖氏朔日"] = cny[y]

    slots = {gz_name(i): month_one(gz_name(i)) for i in range(60)}
    xin_slots = {name: fields for name, fields in slots.items() if name.startswith("辛")}
    assert len(xin_slots) == 6
    assert all(not {"月破", "月厌", "灾煞", "往亡"}.intersection(slot["相关神煞"])
               for slot in xin_slots.values())
    assert [name for name, slot in xin_slots.items() if slot["铺注"]] == ["辛酉"]
    def common_predicate(r):
        row = r["初四起严格晚于立春日"]
        return row["寅月检项"] and row["寅月检项"]["铺注"]

    stats = {
        "年份数": len(rows),
        "逐日核验干支的历日数": len(rows) * 66,
        "跳过首批辛日数频次": dict(sorted(Counter(r["严格制跳过春后辛日数"] for r in rows).items())),
        "立春当天与严格次日口径分歧年": [r["公元年"] for r in rows
                                  if r["初四后含立春当天"] != r["初四起严格晚于立春日"]],
        "严格制史日落入惊蛰当日或之后年": [r["公元年"] for r in rows
                                       if r["初四起严格晚于立春日"]["公历"] >= r["惊蛰"]["公历"]],
        "严格制初七年数": sum(r["初七保留祭期"] for r in rows),
        "严格制春后最长等待日数": max(r["初四起严格晚于立春日"]["相对立春日"] for r in rows),
        "严格制投影三阴冲突年": [r["公元年"] for r in rows if common_predicate(r)],
    }
    return {"年份窗口": [start, end], "统计": stats, "寅月六辛": xin_slots,
            "实录比对": model_counts(rows), "逐年": rows}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--start", type=int, default=EARLIEST_YEAR)
    ap.add_argument("--end", type=int, default=LATEST_YEAR)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    if not EARLIEST_YEAR <= args.start <= args.end <= LATEST_YEAR:
        ap.error("使用 1645 至 2200 年之间的连续区间")
    result = calculate(args.start, args.end)
    if args.output:
        with args.output.open("w", encoding="utf-8", newline="\n") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
            f.write("\n")
    stats = dict(result["统计"])
    for title, value in list(stats.items()):
        if isinstance(value, list):
            stats[title] = {"个数": len(value), "前五": value[:5]}
    print(json.dumps({"统计": stats, "实录比对": result["实录比对"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
