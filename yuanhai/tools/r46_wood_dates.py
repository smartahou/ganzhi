"""A615 木局的岁运交集。python -B -m yuanhai.tools.r46_wood_dates"""
import json
from collections import Counter, defaultdict
from datetime import date
from functools import lru_cache
from itertools import product
from pathlib import Path

if __name__ == "__main__" and not __package__:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from yuanhai.engine import calendar as cal, dayun, heju, shishen_profile
from yuanhai.tools.r43_calendar import YEAR_DAYS

J, Z = cal.JIAZI, cal.ZHI
BRANCHES = "辰戌丑未巳午"
MISSING = {"亥": "卯", "卯": "亥"}
WOOD = set("亥卯未")


def charts():
    """壬癸日无甲乙戊己透出。未藏己，另须有辰戌巳之一藏戊。"""
    for yi, year in enumerate(J):
        if year[1] not in BRANCHES or year[0] in "甲乙戊己":
            continue
        for di, day in enumerate(J):
            if day[1] not in BRANCHES or day[0] not in "壬癸":
                continue
            for m, h in product(BRANCHES, repeat=2):
                branches = {year[1], m, day[1], h}
                if "未" not in branches or not branches.intersection("辰戌巳"):
                    continue
                month = J[(12 * yi + 2 + (Z.index(m) - 2) % 12) % 60]
                hour = J[(12 * di + Z.index(h)) % 60]
                if month[0] not in "甲乙戊己" and hour[0] not in "甲乙戊己":
                    yield year, month, day, hour


@lru_cache(maxsize=1024)
def _terms(y, m):
    # 本题六种月支的序号正好是公历交节月份；丑月须用次年一月。
    terms = cal.jie_list(y, m, 16, back=24, fwd=32)
    i, = (i for i, (_, k, _) in enumerate(terms) if cal.JIE_TO_BRANCH[k] == m)
    return tuple({"name": cal.JQ_NAMES[k], "jd": jd} for _, k, jd in terms[i:i + 2])


def _births(p):
    m, hour = Z.index(p[1][1]), 2 * Z.index(p[3][1])
    y0 = 850 + (J.index(p[0]) - J.index(cal.year_ganzhi_of_astro_year(850))) % 60
    for y in range(y0, 1620, 60):
        prev, nxt = _terms(y + int(m == 1), m)
        # 相邻两节不足六十日，至多有一个目标日。先按日同余定位，再用时刻判节界。
        first = int(prev["jd"] + 0.5)
        jdn = first + (J.index(p[2]) - J.index(cal.day_ganzhi_by_jdn(first))) % 60
        jd = jdn - 0.5 + hour / 24
        if prev["jd"] <= jd < nxt["jd"]:
            ctx = {"year_gz": p[0], "month_gz": p[1], "jd_birth": jd,
                   "jie_ctx": {"prev_jie": prev, "next_jie": nxt}}
            yield cal.greg_from_jdn(jdn), hour, ctx


_lichun = lru_cache(maxsize=1024)(cal._lichun_jd_of_year)


def _events(jd, step):
    """十年运内只核验与运支互补的流年。左闭右开，首尾不足一年照计。"""
    lo, hi = (jd + step[k] * YEAR_DAYS for k in ("start_age", "end_age"))
    target = MISSING[step["ganzhi"][1]]
    first = cal.greg_from_jdn(int(lo + 0.5))[0] - 1
    last = cal.greg_from_jdn(int(hi + 0.5))[0]
    for y in range(first, last + 1):
        gz = cal.year_ganzhi_of_astro_year(y)
        if gz[1] != target:
            continue
        start, end = _lichun(y), _lichun(y + 1)
        duration = min(hi, end) - max(lo, start)
        if duration > 0:
            yield y, gz, duration, lo <= start and end <= hi


def _groups(p, luck, year):
    six = (*p, luck, year)
    stems, branches = {g[0] for g in six}, {g[1] for g in six}
    clashes = [pair for pair in heju.LIUCHONG if branches.issuperset(pair)]
    intact = not any(WOOD.intersection(pair) for pair in clashes)
    yield "全部"
    yield luck[1] + "运" + year[1] + "年"
    yield "木局三支无冲" if intact else "木局三支受冲"
    if stems.intersection("甲乙"):
        return
    yield "无甲乙透"
    if intact:
        yield "无甲乙透且木局三支无冲"
    if clashes:
        return
    yield "无甲乙透且六支无冲"
    if not stems.intersection("戊己"):
        yield "无甲乙戊己透且六支无冲"
        if not any(pair <= stems for pair in shishen_profile.WUHE) and not any(
                branches.issuperset(pair) for pair in heju.LIUHE):
            yield "再排天干五合地支六合"


def run():
    corpus = json.loads((Path(__file__).resolve().parents[1] / "data/corpus.json").read_text(encoding="utf8"))
    text, = (p["text"] for c in corpus["chapters"] for p in c["paragraphs"] if p["id"] == "YH-009-P019")
    if "官杀暗藏于中为多" not in text or "与三合木局亦好" not in text:
        raise ValueError("A615 文字有变，须重新核读")
    counts, rows, seen = Counter(), defaultdict(Counter), defaultdict(set)
    best = None
    for p in charts():
        counts["原局"] += 1
        for birth, hour, ctx in _births(p):
            counts["假设生日时刻"] += 1
            for gender in ("M", "F"):
                seq = dayun.dayun_full(ctx, *birth, hour, 0, gender, count=8)
                for step in seq["steps"]:
                    luck = step["ganzhi"]
                    if luck[1] not in MISSING:
                        continue
                    counts["亥或卯运"] += 1
                    for y, gz, days, full in _events(ctx["jd_birth"], step):
                        for group in _groups(p, luck, gz):
                            seen[group].add(p)
                            row = rows[group]
                            row["相交段"] += 1
                            row["整年"] += int(full)
                            row["合计天数"] += days
                            if group == "再排天干五合地支六合" and (not best or days > best["天数"]):
                                best = {"四柱": list(p), "日期": date(*birth).isoformat(), "时": hour,
                                        "假设性别": gender, "方向": seq["start"]["direction"],
                                        "大运": step, "立春年": y, "流年": gz, "天数": days, "整年": full}
    for group, row in rows.items():
        row["原局数"] = len(seen[group])
        row["合计天数"] = round(row["合计天数"], 3)
    if best:
        best["天数"] = round(best["天数"], 6)
    return {"来源": "A615 YH-009-P019", "筛选": dict(counts), "分组": dict(rows), "最严组最长交集": best,
            "口径": "出生干支年850至1619，推算格里历北京时取时支中点，顺逆各八运。"
                  "三日折一岁，起运岁数保留三位小数，365.2422日为年。立春分年，按交运时刻截取。"
                  "原局无甲乙戊己透，分组再查原局与运年六柱。木局三支无冲仅排冲亥卯未，六支无冲另排其余六冲。"
                  "天数跨不同假设累计，分组有交叉。最严组仍未排刑害等，不判实际化木、制杀或吉凶。"}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
