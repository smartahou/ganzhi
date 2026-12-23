"""A145 单字校读实验。锁定运、岁、月，不读取结局，不写回底本。

python -B -m yuanhai.tools.r43_calendar
静态筛选不依赖历表。只在安装 sxtwl 时以项目历法核验假设时刻。
"""
import json
import re
from datetime import date
from importlib.util import find_spec
from pathlib import Path

SOURCE = "YH-004-P032"
GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
CYCLE = [GAN[i % 10] + ZHI[i % 12] for i in range(60)]
YEAR_DAYS = 365.2422


def _source():
    path = Path(__file__).resolve().parents[1] / "data/corpus.json"
    corpus = json.loads(path.read_text(encoding="utf8"))
    text, = (p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]
             if p["id"] == SOURCE)
    match = re.search(r"【(..，..，..，..)】：运行(..)，(..)年。.*?其年(..)月", text)
    if not match:
        raise ValueError("A145 四柱或运岁月锚点变化，须重新校读")
    pillars, luck, year, month = match.groups()
    return pillars.replace("，", ""), luck, year, month


def _month(year, branch):
    # 甲年丙寅起，乙年戊寅起，每年推进十二柱。
    return CYCLE[(12 * CYCLE.index(year) + 2 + (ZHI.index(branch) - 2) % 12) % 60]


def _edits(pillars):
    for i, old in enumerate(pillars):
        for new in (ZHI if i % 2 else GAN):
            if new != old:
                yield pillars[:i] + new + pillars[i + 1:]


def _screen(pillars, luck, year):
    natal, month, day, hour = (pillars[i:i + 2] for i in range(0, 8, 2))
    if any(gz not in CYCLE for gz in (natal, month, day, hour)):
        return {"pillars": pillars, "valid": False}
    expected = _month(natal, month[1])
    expected_hour = CYCLE[(12 * CYCLE.index(day) + ZHI.index(hour[1])) % 60]
    offset = (CYCLE.index(year) - CYCLE.index(natal)) % 60
    steps, worlds = {}, []
    for sign, direction in ((1, "顺"), (-1, "逆")):
        step = (sign * (CYCLE.index(luck) - CYCLE.index(month))) % 60
        if not 1 <= step <= 12:
            continue
        steps[direction] = step
        male = (CYCLE.index(natal) % 2 == 0) == (sign == 1)
        # 起运放宽到 0–11 周岁，干支年差放宽 ±1 年，只作必要条件筛除。
        # 第十二运最晚 131 岁结束，须考察所有能落入窗口的六十年轮次。
        for delta in range(offset, 133, 60):
            if delta + 1 > (step - 1) * 10 and delta - 1 < step * 10 + 11:
                worlds.append({"direction": direction, "gender": "M" if male else "F",
                               "step": step, "delta": delta})
    return {"pillars": pillars, "valid": month == expected and hour == expected_hour,
            "expected_month": expected, "steps": steps, "year_offset": offset, "worlds": worlds}


def _dates(pillars, world, luck, year, month):
    from yuanhai.engine import calendar as cal, dayun

    for y in range(850, 1620):
        if cal.year_ganzhi_of_astro_year(y) != pillars[:2]:
            continue
        for jdn in range(cal.jdn_from_gregorian(y, 1, 1), cal.jdn_from_gregorian(y + 1, 1, 1)):
            if cal.day_ganzhi_by_jdn(jdn) != pillars[4:6]:
                continue
            birth = cal.greg_from_jdn(jdn)
            ctx = cal.pillars_from_datetime(*birth, 10)
            if "".join(ctx[k + "_gz"] for k in ("year", "month", "day", "hour")) != pillars:
                continue
            step = dayun.dayun_full(ctx, *birth, 10, 0, world["gender"], count=12)["steps"][world["step"] - 1]
            # 6 月 20 日仅用于定位午月。比较整个节月与大运的半开区间。
            event_year = y + world["delta"]
            event = cal.pillars_from_datetime(event_year, 6, 20, 10)
            if (step["ganzhi"], event["year_gz"], event["month_gz"]) != (luck, year, month):
                raise ValueError("岁序筛选与历表不符")
            prev, nxt = (event["jie_ctx"][k] for k in ("prev_jie", "next_jie"))
            if (prev["name"], nxt["name"]) != ("芒种", "小暑"):
                raise ValueError("甲午月节界异常")
            a, b = ((term["jd"] - ctx["jd_birth"]) / YEAR_DAYS for term in (prev, nxt))
            lo, hi = step["start_age"], step["end_age"]
            days = max(0.0, min(b, hi) - max(a, lo)) * YEAR_DAYS
            yield {"birth": date(*birth).isoformat(), "event_year": event_year,
                   "step_age": [lo, hi], "month_age": [round(a, 6), round(b, 6)],
                   "overlap_days": round(days, 5), "full_month": lo <= a and b <= hi}


def run():
    pillars, luck, year, month = _source()
    if _month(year, month[1]) != month:
        raise ValueError("事件年、月不符合五虎遁")
    edits = [_screen(p, luck, year) for p in _edits(pillars)]
    valid = [row for row in edits if row["valid"]]
    candidates = [row for row in valid if row["worlds"]]
    available = find_spec("sxtwl") is not None
    rows = []
    if available:
        for row in candidates:
            for world in row["worlds"]:
                rows.extend(_dates(row["pillars"], world, luck, year, month))
    return {
        "source_id": SOURCE, "fixed": [luck, year, month],
        "original": _screen(pillars, luck, year), "single_edits": len(edits),
        "valid_edits": valid, "candidates": [r["pillars"] for r in candidates],
        "scope": "仅改原局一字，顺逆各十二运，起运0至11岁，干支年差±1岁。校读假说不改底本，不证史实。",
        "calendar": {
            "available": available, "rows": rows,
            "assumptions": "假设出生年850–1619，推算格里历北京时间10:00，依节三日一岁，365.2422日/年。",
            "overlaps": sum(r["overlap_days"] > 0 for r in rows) if available else None,
            "full_months": sum(r["full_month"] for r in rows) if available else None,
        },
    }


if __name__ == "__main__":
    if not __package__:
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    print(json.dumps(run(), ensure_ascii=False, indent=2))
