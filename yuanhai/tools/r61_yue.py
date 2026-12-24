"""R61　已知姓名的名例复排。候选只说明条件成立，不生成职业或生死断语。"""
import json
from pathlib import Path
import sys

from yuanhai.engine import calendar as cal, canggan, dayun, experimental_r17
from yuanhai.tools.r55_freeze import DOCS, write

KB = DOCS.parent / "kb"
POSITIONS = "年月日时"
HORSE = dict(zip("申子辰寅午戌巳酉丑亥卯未", "寅寅寅申申申亥亥亥巳巳巳"))
STAR = dict(zip("申子辰寅午戌巳酉丑亥卯未", "子子子午午午酉酉酉卯卯卯"))
BLADE = dict(zip(cal.GAN, "卯寅午巳午巳酉申子亥"))  # 邵书纸114，含阴干
BIRTH = (1103, 3, 31)  # 推算格里历
KEYS = ("year_gz", "month_gz", "day_gz", "hour_gz")


def positions(p):
    """只看所给三柱或四柱，保留谁查谁。将星不能以日支自查。"""
    if len(p) not in (3, 4) or any(x not in cal.JIAZI for x in p):
        raise ValueError("需要年月日或年月日时")
    branches = [x[1] for x in p]

    def hits(table):
        return [POSITIONS[i] + "取" + POSITIONS[j] for i in (0, 2)
                for j, b in enumerate(branches) if i != j and table[branches[i]] == b]

    horse, star = hits(HORSE), hits(STAR)
    blade = [POSITIONS[i] for i, b in enumerate(branches) if b == BLADE[p[2][0]]]
    hour = any(x.endswith("时") for x in horse) if len(p) == 4 else None
    return {"驿马": horse, "将星": star, "羊刃": blade,
            "将刃同位": [s for s in blade if any(x.endswith(s) for x in star)],
            "时马": hour, "时马且剑锋金日": hour and p[2] in ("壬申", "癸酉"),
            "时马且寅": hour and branches[3] == "寅"}


def named_overlap(p):
    """在原文中核对四柱连写，禁止用现代解读或判词反向构建题面。"""
    records = json.loads((KB / "passages/vol00_foundation.json").read_bytes())["records"]
    needle = "【" + "，".join(p) + "】"
    return [{"篇": r["id"], "原文序": n, "署名": line.split(needle, 1)[1].split("：")[0]}
            for r in records for n, line in enumerate(r["original_text"], 1)
            if needle in line and "：" in line.split(needle, 1)[1]]


def birth(d, h=10, minute=0, sex="M"):
    solar = dict(zip(("y", "m", "d", "hour", "minute"), (*d, h, minute)))
    b = cal.pillars_from_datetime(*d, h, minute)
    full = dayun.dayun_full(b, *d, h, minute, sex, 7)
    return [b[k] for k in KEYS], solar, full


def compatible_dates(p):
    """本案卯月巳时。三月一日起60天覆盖整个节月，甲子只出现一次。"""
    if p[1][1] != "卯" or p[3][1] != "巳":
        raise ValueError("仅供本例的节月区间")
    for y in range(900, 1988):
        if cal.year_ganzhi_of_astro_year(y) != p[0]:
            continue
        j = cal.jdn_from_gregorian(y, 3, 1)
        k = cal.JIAZI.index(p[2]) - cal.JIAZI.index(cal.day_ganzhi_by_jdn(j))
        d = cal.greg_from_jdn(j + k % 60)
        pillars, solar, full = birth(d)
        if pillars != list(p):
            continue
        step, ctx = dayun.annual_context(solar, full["steps"], y+38)
        # 不用来人点出的年龄。先找全周期冲月之年，再检查是否同时由运补成三合。
        primary, overlap = [], []
        for n in range(1, 61):
            if cal.year_ganzhi_of_astro_year(y+n-1)[1] != "酉":
                continue
            main, ac = dayun.annual_context(solar, full["steps"], y+n-1)
            if main and main["ganzhi"][1] == "亥":
                primary.append(n)
            if any(s["大运"][1] == "亥" for s in ac["运段"]):
                overlap.append(n)
        yield {"日期": list(d), "起运周岁": full["start"]["start_age_years"],
               "虚39岁交集": [s["大运"] for s in ctx["运段"]], "交集最长": step["ganzhi"],
               "合冲取主运": primary, "合冲取任意交集": overlap}


def age_scan(p, solar, steps):
    """对本例按阴男逆排，按年比较由宽到窄的描述。主运外另列交界。"""
    if p[:3] != ["癸未", "乙卯", "甲子"] or dayun.direction(p[0][0], "M")[0] != -1:
        raise ValueError("只拆解本案甲日、卯刃、年未")
    small = dayun.dayun_sequence(p[3], False, 60)
    buckets = {}
    pairs = []
    split = []

    for n, x in enumerate(small, 1):
        step, ctx = dayun.annual_context(solar, steps, solar["y"]+n-1)
        y = ctx["流年"]
        if y[0] == "辛":
            pairs.append([n, y, x])
        ds = [s["大运"] for s in ctx["运段"]]
        if len(ds) > 1:
            split.append([n, ds, step["ganzhi"]])
        main = step["ganzhi"] if step else None
        clash = y[1] == "酉"
        stems = set(x[0]+y[0]+(main or "")[:1])
        double = main and main[0] == y[0] == "辛"
        co = any(d[0] == y[0] == "辛" for d in ds)
        triple = main and main[1] == "亥"  # 原局年未月卯，要求亥由运提供
        r17 = experimental_r17.luck_verdict(p, main, y)["方向"] if step else ""
        for label, flag in [
            ("有大运", step), ("R17方向含凶", "凶" in r17),
            ("年支冲卯", clash), ("运补三合且年冲卯", triple and clash),
            ("运补三合且年冲卯且两辛", triple and clash and double),
            ("流年辛", y[0] == "辛"), ("流年辛且小运庚", y[0] == "辛" and x[0] == "庚"),
            ("运岁小运明干同时有庚辛", main and {"庚", "辛"} <= stems),
            ("运岁两辛", double), ("运岁两辛且小运庚", double and x[0] == "庚"),
            ("任一运段与流年两辛且小运庚", co and x[0] == "庚"),
            ("再限年酉时藏庚", co and x[0] == "庚" and clash and "庚" in canggan.members_of(p[3][1])),
        ]:
            buckets.setdefault(label, [])
            if flag:
                buckets[label].append(n)
    return {"虚岁": buckets, "各辛年及小运": pairs, "交运岁及主运": split}


def history(record, p):
    """按史书的月和日干支反查，不用年号直接拼接公历年月日。"""
    year = record["年"]
    rows = []
    for j in range(cal.jdn_from_gregorian(year, 1, 1), cal.jdn_from_gregorian(year+1, 3, 1)):
        d = cal.greg_from_jdn(j)
        day, _ = cal.day_obj(*d)
        if day.getLunarYear() != year or day.isLunarLeap():
            continue
        key = [day.getLunarMonth(), cal.day_ganzhi_by_jdn(j)]
        for m, gz, event in record["条目"]:
            if key == [m, gz]:
                y = cal.pillars_from_datetime(*d, 12)["year_gz"]
                rows.append({"事件": event, "农历月日": [m, day.getLunarDay()], "日": gz,
                             "推算格里历": list(d), "儒略历": list(cal.julian_from_jdn(j)), "年": y})
    if [r["事件"] for r in rows] != [r[2] for r in record["条目"]]:
        raise ValueError("史日不能唯一复原")
    samples = []
    for h, minute in ((9, 0), (10, 0), (10, 59)):
        b, solar, full = birth(BIRTH, h, minute)
        if b != p:
            raise ValueError("所给时刻不能复原命书四柱")
        steps = full["steps"]
        change = cal._civil_to_jd(*BIRTH, h, minute) + 365.2422 * steps[3]["start_age"]
        jd0 = cal._lichun_jd_of_year(year)
        if not jd0 < change < cal._lichun_jd_of_year(year+1):
            raise ValueError("交运在年外")
        samples.append({"时分": [h, minute], "距前节日": full["start"]["days"],
                        "起运周岁": full["start"]["start_age_years"],
                        "第四步起日": list(cal.greg_from_jdn(int(change+0.5))),
                        "运段": dayun.annual_context(solar, steps, year)[1]["运段"]})
    return {"史日复排": rows, "巳时三点": samples}


def run():
    panel = json.loads((KB / "supplemental/readings_r61.json").read_bytes())
    charts = panel["案例"]
    p = charts[0]["四柱"]
    b, solar, full = birth(BIRTH)
    day, j = cal.day_obj(*BIRTH)
    if b != p:
        raise ValueError("生日校验失败")
    alt = list(compatible_dates(p))
    return {
        "说明": "已揭名的复盘。虚岁1至60是一个干支轮次，身后仅用于检查周期。立春年内取交集最长运步，另列跨运结果。",
        "基础卷原文同盘": named_overlap(p),
        "各盘位置": {row["id"]: positions(row["四柱"]) for row in charts},
        "只留年月日": positions(p[:3]),
        "历法假设": "男逆，巳时中点10时，按距节连续折算。公元900至1987年仅作日期歧义示例。",
        "同盘候选": alt,
        "家传年月日核算": {"推算格里历": list(BIRTH), "儒略历": list(cal.julian_from_jdn(j)),
                    "农历": [day.getLunarYear(), day.getLunarMonth(), day.getLunarDay()]},
        "逐岁": age_scan(p, solar, full["steps"]),
        "史日与交运": history(panel["史日"], p),
    }


if __name__ == "__main__":
    result = run()
    write(Path(sys.argv[1]) if len(sys.argv) > 1 else DOCS / "r61_results.json", result)
    print(result["逐岁"]["虚岁"])
