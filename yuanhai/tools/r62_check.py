"""R62 用正式即位、亲政两个时间锚检验预先保存的关系，另读应局。"""
from pathlib import Path
import sys

from yuanhai.engine import appointment as app, calendar as cal, dayun, shishen
from yuanhai.tools.r55_freeze import DOCS, read, write

# 推算格里历生日。事件取实际立春年的索引。顺治亲政正月十二在立春前。
COURT = (
    ("顺治", ((1638, 3, 15),), 1643, 1650),
    ("康熙", ((1654, 5, 4),), 1661, 1667),
    ("嘉庆", ((1760, 11, 13),), 1796, 1799),
    ("同治", ((1856, 4, 27),), 1861, 1873),
    ("光绪", ((1871, 8, 12), (1871, 8, 14)), 1875, 1887),
)
JOBS = {"名位": "官印", "主事": "制杀", "另看主事": "印与食伤", "官杀看名": "岁见官杀", "官杀看事": "岁见官杀"}
LU = dict(zip(cal.GAN, "寅卯巳午巳午申酉亥子"))
HOURS = dict(zip(("顺治", "康熙", "嘉庆", "同治", "光绪"), "戌巳丑未子"))


def setup(date, hour):
    solar = dict(zip(("y", "m", "d", "hour", "minute"), (*date, hour, 0)))
    b = cal.pillars_from_datetime(*date, hour)
    pillars = [b[k+"_gz"] for k in ("year", "month", "day", "hour")]
    steps = dayun.dayun_full(b, *date, hour, 0, "M", 10)["steps"]
    return pillars, solar, steps


def luck_at(solar, steps, y):
    step, _ = dayun.annual_context(solar, steps, y)
    return step["ganzhi"] if step else None


def judge(frames, a, b):
    """题面只交两帧给 select，正确方向在选完后比。"""
    pair = {y: frames[y] for y in (a, b)}
    picks, local = {}, {}
    for job, rule in JOBS.items():
        key = a if job in ("名位", "官杀看名") else b
        pick = app.select(pair, rule)
        picks[job] = "同" if pick == key else "弃" if pick is None else "反"
        subset = {y: frames[y] for y in (key-1, key, key+1)}
        local[job] = "是" if app.select(subset, rule) == key else "否"
    return picks, local


def court_case(dates, a, b):
    runs = []
    years = sorted({key+i for key in (a, b) for i in (-1, 0, 1)})
    for date in dates:
        group = {"生日": list(date), "时柱": [], "主运": [],
                 "加运": {}, "不加运": {}, "加运邻年": {}, "不加运邻年": {}}
        for hour in range(0, 24, 2):
            p, solar, steps = setup(date, hour)
            group["前三柱"] = p[:3]
            group["时柱"].append(p[3])
            luck = {y: luck_at(solar, steps, y) for y in years}
            group["主运"].append([luck[a], luck[b]])
            for mode in ("加运", "不加运"):
                frames = {y: app.marks(p, cal.year_ganzhi_of_astro_year(y),
                                       luck[y] if mode == "加运" else None) for y in years}
                pair, near = judge(frames, a, b)
                for key, scores in ((mode, pair), (mode+"邻年", near)):
                    for job, grade in scores.items():
                        group[key][job] = group[key].get(job, "") + grade
        runs.append(group)

    verdict = {}
    for mode in ("加运", "不加运", "加运邻年", "不加运邻年"):
        verdict[mode] = {}
        for job in JOBS:
            grades = set("".join(r[mode][job] for r in runs))
            verdict[mode][job] = next(iter(grades)) if len(grades) == 1 else "不齐"
    return {"名与事": [a, b], "逐时": runs, "一致性": verdict}


def echo(pillars, branch):
    """读陆氏应局的第一步。重见原支后，找原来谁坐在上面，谁以它为禄。"""
    day = pillars[2][0]
    rows = []
    for label, gz in zip("年月日时", pillars):
        if gz[1] == branch:
            who = [pos + g[0] for pos, g in zip("年月日时", pillars) if LU[g[0]] == branch]
            rows.append({"位置": label, "原柱": gz, "禄主": who,
                         "上坐": "日主" if label == "日" else shishen.ten_god(day, gz[0])["name"]})
    return rows


def lu_case(p):
    # 书中虚岁，整步十年，后五年按运支。只标范围，不用生平倒选年。
    rows = []
    for i, luck in enumerate(dayun.dayun_sequence(p[1], True, 2)):
        ages = list(range(6+10*i, 11+10*i))
        rows.append({"整运": luck, "后五岁": ages, "对应立春年": [1653+n for n in ages],
                     "重见": echo(p, luck[1])})
    return rows


def archive_reading(name, dates, a, b):
    """另读实录。光绪两说中的廿八日见《德宗实录》，对应第二个日期。"""
    date = dates[-1]
    t = cal.ZHI.index(HOURS[name])
    p, solar, steps = setup(date, 2*t)
    nodes = []
    years = (a, b, 1669) if name == "康熙" else (a, b)
    for year in years:
        luck = luck_at(solar, steps, year)
        frame = app.marks(p, cal.year_ganzhi_of_astro_year(year), luck)
        nodes.append({"年": year, "运": luck, "信号": [k for k in app.METHODS if frame[k]],
                      "整运重见原支": echo(p, luck[1]) if luck else []})
    return {"生日": list(date), "四柱": p, "节点": nodes}


def event(d):
    """查有日可考的事件，取当地历日中午。未落在交节当日。"""
    b = cal.pillars_from_datetime(*d, 12)
    day, j = cal.day_obj(*d)
    return {"日期": list(d), "农历": [day.getLunarYear(), day.getLunarMonth(), day.getLunarDay()],
            "日": cal.day_ganzhi_by_jdn(j), "年": b["year_gz"]}


def run():
    inputs = {k: text.split() for k, text, _ in read("r62_panel.json")}
    series = {name: court_case(dates, a, b) for name, dates, a, b in COURT}
    audit = {"顺治亲政": (1651, 2, 1), "康熙登极": (1661, 2, 7), "嘉庆受禅": (1796, 2, 9),
             "嘉庆亲政": (1799, 2, 7), "同治亲政": (1873, 2, 23), "光绪入继": (1875, 1, 12),
             "光绪登极": (1875, 2, 25), "光绪亲政": (1887, 2, 7), "徐注任命": (1938, 12, 23),
             "陆138辞职": (1987, 1, 16)}
    dates = {key: event(d) for key, d in audit.items()}
    p = inputs["陆5"]
    actual = dates["陆138辞职"]["年"]
    return {
        "读表": "逐时按子至亥排列，同与反针对史载两节点，弃含两年都有或都无，邻年是指本年独有。光绪两种生日需同时成立。",
        "史日": dates, "双年": series,
        "另按实录时支": {c[0]: archive_reading(*c) for c in COURT},
        "另按入继年对照": court_case(COURT[-1][1], 1874, 1887)["一致性"],
        "康熙书载后半运": lu_case(p),
        "陆138辞职按实际日期": {"不加运": app.marks(inputs["陆138"], actual),
                               "加运": app.marks(inputs["陆138"], actual, "庚辰")},
        "李汉魂转录核查": [setup((1895, 11, 23), h)[0] for h in (8, 10, 12)],
        "邵三按阳男顺排虚61小运": dayun.dayun_sequence(inputs["邵三"][3], True, 61)[-1],
    }


if __name__ == "__main__":
    write(Path(sys.argv[1]) if len(sys.argv)>1 else DOCS/"r62_results.json", run())
