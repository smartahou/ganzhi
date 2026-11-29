# -*- coding: utf-8 -*-
"""
历史干支实验室 - 基础校验工具 (零依赖, Python 3.7+)

功能:
1. 推算格里历 / 儒略历 的儒略日序 (JDN)
2. 由连续日序推算日干支 (模60)
3. 推算年干支 (天文学年份编号, 公元4年=甲子)
4. 内置交叉核验: 以《资治通鉴》记载的「农历日期 + 干支 + 公历」对照表
   验证日序算法 (公元622-643年, 共26组), 以及武则天改元(690年)的一则
   儒略历换算案例
5. 校验 events.sample.json: 日期合法性、干支一致性、重复事件、评级规则

用法:
    python tools/ganzhi.py               # 运行全部自检 + 校验样本
    python tools/ganzhi.py --selftest    # 只运行算法自检
    python tools/ganzhi.py --json out.json  # 校验并把报告写入文件
"""

import json
import sys
import os

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
ZODIAC = "鼠牛虎兔龙蛇马羊猴鸡狗猪"


# ---------------------------------------------------------------- 历法基础

def gregorian_to_jdn(y, m, d):
    """推算格里历日期 -> 儒略日序(正午)。年份为天文学编号(前1年=-0? 注意: 1 BC = 0)。"""
    a = (14 - m) // 12
    y2 = y + 4800 - a
    m2 = m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - y2 // 100 + y2 // 400 - 32045


def julian_to_jdn(y, m, d):
    """推算儒略历日期 -> 儒略日序(正午)。用于核对古代史料换算。"""
    a = (14 - m) // 12
    y2 = y + 4800 - a
    m2 = m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - 32083


def julian_to_proleptic_gregorian(y, m, d):
    """儒略历日期 -> 推算格里历日期。
    1582-10-15 之前，中文史料/工具书中的“公历”多数为儒略历。
    经本项目用《通鉴》干支记载核验（见 TONGJIAN_PAIRS），
    626 年一组日期须按儒略历理解才能与干支吻合。
    """
    return jdn_to_gregorian(julian_to_jdn(y, m, d))


def jdn_to_gregorian(jdn):
    """儒略日序 -> 格里历 (y, m, d)"""
    a = jdn + 32044
    b = (4 * a + 3) // 146097
    c = a - (146097 * b) // 4
    d2 = (4 * c + 3) // 1461
    e = c - (1461 * d2) // 4
    m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1
    month = m + 3 - 12 * (m // 10)
    year = 100 * b + d2 - 4800 + m // 10
    return year, month, day


def jdn_to_julian(jdn):
    """儒略日序 -> 儒略历 (y, m, d)"""
    c = jdn + 32082
    d2 = (4 * c + 3) // 1461
    e = c - (1461 * d2) // 4
    m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1
    month = m + 3 - 12 * (m // 10)
    year = d2 - 4800 + m // 10
    return year, month, day


def is_leap_gregorian(y):
    """推算格里历闰年规则(天文学年份, 0年为闰年)。"""
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def days_in_month(y, m):
    if m in (1, 3, 5, 7, 8, 10, 12):
        return 31
    if m in (4, 6, 9, 11):
        return 30
    return 29 if is_leap_gregorian(y) else 28


def date_is_valid(y, m, d):
    if not (1 <= m <= 12):
        return False
    return 1 <= d <= days_in_month(y, m)


# ---------------------------------------------------------------- 干支

def day_ganzhi_by_jdn(jdn):
    """JDN -> 日干支。基准: JDN 2451545 = 公元2000-01-01 = 戊午日。
    等价公式: 序号 = (JDN + 49) mod 60, 0 = 甲子。
    """
    idx = (jdn + 49) % 60
    return STEMS[idx % 10] + BRANCHES[idx % 12], idx

def day_ganzhi(y, m, d):
    return day_ganzhi_by_jdn(gregorian_to_jdn(y, m, d))


def year_ganzhi(astro_year):
    """年干支: 以公元4年(天文学编号4)为甲子年。
    序号 = (astro_year - 4) mod 60。
    注意: 年界按立春/正月, 本函数只解决"年"的干支, 不处理年界差异;
    跨年界附近的事件需人工确认。
    """
    idx = (astro_year - 4) % 60
    return STEMS[idx % 10] + BRANCHES[idx % 12], idx


def astro_year_from_label(label):
    """将 '前841' / '-840' / 626 等年份标签转为天文学年份。
    历史纪年无公元0年: 前1年 = 天文学 0 年。
    """
    s = str(label).strip()
    if s.startswith("前"):
        return 1 - int(s[1:])
    return int(s)


# ---------------------------------------------------------------- 自检数据
# 以下对照表来自 zh.wikipedia「玄武门之变」条目所引《资治通鉴》卷191/卷190等
# 原文的农历日期+干支，以及条目中给出的日期 (2026-11-24 抓取)。
# 关键发现: 这些条目给出的“公历”日期实为儒略历日期 —— 若直接当作格里历，
# 所有干支整整偏 3 日；按儒略历换算后 28 组全部吻合。这验证了本项目
# “先统一历法再算干支”的必要性。
# 每条: (儒略历年, 月, 日, 史料干支, 原始农历日期描述)
TONGJIAN_PAIRS = [
    (622, 12, 14, "甲申", "武德五年十一月初七甲申"),
    (624, 7, 14, "壬戌", "武德七年六月廿四壬戌"),
    (624, 7, 16, "甲子", "武德七年六月廿六甲子"),
    (624, 7, 21, "己巳", "武德七年七月初一己巳"),
    (624, 7, 25, "癸酉", "武德七年七月初五癸酉"),
    (624, 9, 9, "己未", "武德七年闰七月廿一己未"),
    (626, 6, 29, "丁巳", "武德九年六月初一丁巳"),
    (626, 7, 1, "己未", "武德九年六月初三己未"),
    (626, 7, 2, "庚申", "武德九年六月初四庚申"),
    (626, 7, 3, "辛酉", "武德九年六月初五辛酉"),
    (626, 7, 5, "癸亥", "武德九年六月初七癸亥"),
    (626, 7, 10, "戊辰", "武德九年六月十二戊辰"),
    (626, 7, 14, "壬申", "武德九年六月十六壬申"),
    (626, 7, 15, "癸酉", "武德九年六月十七癸酉"),
    (626, 7, 23, "辛巳", "武德九年六月廿五辛巳"),
    (626, 7, 27, "乙酉", "武德九年六月廿九乙酉"),
    (626, 7, 31, "己丑", "武德九年七月初三己丑"),
    (626, 8, 3, "壬辰", "武德九年七月初六壬辰"),
    (626, 8, 4, "癸巳", "武德九年七月初七癸巳"),
    (626, 8, 7, "丙申", "武德九年七月初十丙申"),
    (626, 8, 8, "丁酉", "武德九年七月十一丁酉"),
    (626, 9, 3, "癸亥", "武德九年八月初八癸亥"),
    (626, 9, 4, "甲子", "武德九年八月初九甲子"),
    (626, 10, 26, "丙辰", "武德九年十月初一丙辰"),
    (627, 1, 23, "乙酉", "贞观元年正月初一乙酉"),
    (640, 1, 5, "乙亥", "贞观十三年十二月初七乙亥"),
    (642, 7, 8, "庚寅", "贞观十六年六月初六庚寅"),
    (643, 3, 23, "戊申", "贞观十七年二月廿八戊申"),
]

# 690年武则天改元: 《旧唐书》载"九月九日壬午"，维基百科注: 该日期为儒略历690-10-16。
# 换算为推算格里历应为 690-10-19 (公元7世纪儒略历比格里历早 3 日)。
WU_ZE_TIAN = (690, 10, 16, "壬午", "旧唐书·则天皇后纪: 载初元年九月九日壬午 (儒略历)")


def run_selftest(verbose=True):
    failures = []
    if verbose:
        print("== 历法算法自检 ==")

    # 1. 已知 JDN 基准
    if gregorian_to_jdn(2000, 1, 1) != 2451545:
        failures.append("JDN 基准失败: 2000-01-01 != 2451545")
    if julian_to_jdn(2000, 1, 1) != 2451558:
        failures.append("儒略历 JDN 基准失败: 2000-01-01(Julian) != 2451558")
    if jdn_to_gregorian(2451545) != (2000, 1, 1):
        failures.append("JDN 反算失败")

    # 2. 历史换算: 儒略历 626-07-02 -> 推算格里历 626-07-05
    if julian_to_proleptic_gregorian(626, 7, 2) != (626, 7, 5):
        failures.append("626 年儒略->格里换算失败: 得 %r" % (julian_to_proleptic_gregorian(626, 7, 2),))
    if julian_to_proleptic_gregorian(690, 10, 16) != (690, 10, 19):
        failures.append("690 年儒略->格里换算失败: 得 %r" % (julian_to_proleptic_gregorian(690, 10, 16),))
    # 1582 年改历: 儒略历 10月4日次日为格里历 10月15日
    if julian_to_proleptic_gregorian(1582, 10, 4) != (1582, 10, 14):
        failures.append("1582 年改历边界换算失败")

    # 3. 《通鉴》干支对照 (按儒略历日期计算)
    bad = 0
    for y, m, d, expected, desc in TONGJIAN_PAIRS:
        got, _ = day_ganzhi_by_jdn(julian_to_jdn(y, m, d))
        if got != expected:
            bad += 1
            failures.append("干支不符: %s (儒略 %04d-%02d-%02d) 应为 %s 实得 %s" % (desc, y, m, d, expected, got))
    # 4. 武则天案例
    got, _ = day_ganzhi_by_jdn(julian_to_jdn(*WU_ZE_TIAN[:3]))
    if got != WU_ZE_TIAN[3]:
        bad += 1
        failures.append("武则天案例干支不符: 应为 %s 实得 %s" % (WU_ZE_TIAN[3], got))

    # 5. 年干支外部常识对照 (甲子184 / 甲午1894 / 戊戌1898 / 庚子1900 / 辛亥1911)
    year_checks = [(184, "甲子"), (1894, "甲午"), (1898, "戊戌"), (1900, "庚子"), (1911, "辛亥")]
    for y, expected in year_checks:
        got, _ = year_ganzhi(y)
        if got != expected:
            failures.append("年干支不符: %d 应为 %s 实得 %s" % (y, expected, got))
    # 公元前 841 年(天文学 -840)应为庚申
    got, _ = year_ganzhi(-840)
    if got != "庚申":
        failures.append("年干支不符: 前841 应为庚申 实得 %s" % got)

    if failures:
        print("自检失败 %d 项:" % len(failures))
        for f in failures:
            print("  - " + f)
        return False, {"tongjian_pairs": len(TONGJIAN_PAIRS), "failures": failures}

    if verbose:
        print("  通鉴干支对照 %d 组全部通过 (公元622-643年, 儒略历)" % len(TONGJIAN_PAIRS))
        print("  武则天改元(690年)儒略历换算+干支 通过")
        print("  1582 年改历边界换算通过 (儒略 10-04 -> 格里 10-14)")
        print("  年干支对照(184/1894/1898/1900/1911/前841) 通过")
        print("  日干支基准: 2000-01-01 = 戊午日, 1949-10-01 = 甲子日")
    return True, {"tongjian_pairs": len(TONGJIAN_PAIRS), "failures": []}


# ---------------------------------------------------------------- 样本校验

VALID_PRECISION = ("year", "month", "day", "range")
VALID_GRADES = ("A", "B", "C")
VALID_SCORES = (-2, -1, 0, 1, 2)


def _check_source_independence(sources):
    """两个来源若引用同一书名/同一网页, 视为同一证据来源。"""
    keys = []
    for s in sources:
        key = (s.get("work") or s.get("citation") or "").strip()
        if s.get("url"):
            key += "|" + s["url"]
        keys.append(key)
    return len(set(keys))


def validate_events(data, verbose=True):
    errors = []
    warnings = []
    events = data.get("events", [])
    ids = set()
    names = set()
    dup_names = []

    precision_count = {"year": 0, "month": 0, "day": 0, "range": 0}
    grade_count = {"A": 0, "B": 0, "C": 0}
    score_count = {-2: 0, -1: 0, 0: 0, 1: 0, 2: 0}
    precision_by_grade = {}
    day_precision_events = []
    conflicts = []

    for ev in events:
        eid = ev.get("id", "<no-id>")
        if eid in ids:
            errors.append("[%s] id 重复" % eid)
        ids.add(eid)

        name = ev.get("name", "")
        if name in names:
            dup_names.append(name)
        names.add(name)

        g = ev.get("gregorian", {})
        start = g.get("start", {})
        end = g.get("end")
        prec = g.get("precision")

        if prec not in VALID_PRECISION:
            errors.append("[%s] 非法精度: %r" % (eid, prec))
            continue
        precision_count[prec] += 1

        y = start.get("year")
        m = start.get("month")
        d = start.get("day")
        if not isinstance(y, int):
            errors.append("[%s] start.year 缺失或非整数" % eid)
            continue
        if prec == "month" and not isinstance(m, int):
            errors.append("[%s] 精度 month 需要 month" % eid)
            continue
        if prec == "day":
            if not isinstance(m, int):
                errors.append("[%s] 精度 day 需要 month" % eid)
                continue
            if not isinstance(d, int):
                errors.append("[%s] 精度 day 需要 day" % eid)
                continue
        if prec == "year" and (m is not None or d is not None):
            warnings.append("[%s] 精度为 year 但填了月/日" % eid)
        if isinstance(m, int) and isinstance(d, int):
            if not date_is_valid(y, m, d):
                errors.append("[%s] 非法公历日期 %04d-%02d-%02d" % (eid, y, m, d))
        elif isinstance(m, int) and not (1 <= m <= 12):
            errors.append("[%s] 非法月份 %r" % (eid, m))

        if end:
            ey, em, ed_ = end.get("year"), end.get("month"), end.get("day")
            if isinstance(ey, int) and isinstance(em, int) and isinstance(ed_, int):
                if not date_is_valid(ey, em, ed_):
                    errors.append("[%s] 非法结束日期 %04d-%02d-%02d" % (eid, ey, em, ed_))
                if (ey, em, ed_) < (y, m or 1, d or 1):
                    errors.append("[%s] 结束早于开始" % eid)

        # 干支一致性
        gz = ev.get("ganzhi", {})
        if gz.get("year_basis") == "lunar_year_source":
            # 农历年与公历年跨年不一致时, 以史料所记农历年为准(如清帝退位属辛亥年)
            pass
        else:
            exp_year, _ = year_ganzhi(y)
            if gz.get("year") != exp_year:
                # 月精度窗口跨公历年时年干支不唯一，留空不算错
                if not (gz.get("year") is None and gz.get("year_basis") == "window_cross_year"):
                    # 多年累计过程（如 1044—1057）不取单一年干支，留空并留痕不算错
                    if not (gz.get("year") is None and "不唯一" in (gz.get("year_note") or "")):
                        errors.append("[%s] 年干支不符: 字段 %r, 重算 %s (%d 年)" % (eid, gz.get("year"), exp_year, y))
        if isinstance(m, int) and isinstance(d, int) and gz.get("day") is not None:
            exp_day, _ = day_ganzhi(y, m, d)
            if gz.get("day") != exp_day:
                errors.append("[%s] 日干支不符: 字段 %r, 重算 %s (%04d-%02d-%02d)" % (eid, gz.get("day"), exp_day, y, m, d))
            if prec == "day":
                day_precision_events.append(eid)
        else:
            if prec == "day":
                day_precision_events.append(eid)
            if gz.get("day") is not None:
                warnings.append("[%s] 无精确日期却填写了日干支" % eid)

        # 评级
        grade = ev.get("evidence_grade")
        if grade not in VALID_GRADES:
            errors.append("[%s] 非法可信等级 %r" % (eid, grade))
        else:
            grade_count[grade] += 1
            key = "%s/%s" % (prec, grade)
            precision_by_grade[key] = precision_by_grade.get(key, 0) + 1

        if grade == "A":
            srcs = ev.get("sources", [])
            # 证据政策(2026-06-16 起)：A 级可由"≥2 条独立来源"满足，或由"≥1 条已核验的
            # 一手(primary)/权威(authority)记录"单独确证（一份直接且充分的权威原始记录即可）。
            has_verified_authoritative = any(
                (s.get("role") in ("primary", "authority")) and s.get("verified") for s in srcs)
            indep = _check_source_independence(srcs) if len(srcs) >= 2 else len(srcs)
            if not (indep >= 2 or has_verified_authoritative):
                errors.append("[%s] A 级需≥2条独立来源，或≥1条已核验的一手/权威来源" % eid)
            if not ev.get("verification", {}).get("checks"):
                errors.append("[%s] A 级缺少校验记录 verification.checks" % eid)
        if not ev.get("sources"):
            errors.append("[%s] 缺少来源" % eid)

        score = ev.get("evaluation", {}).get("score")
        # score=null 表示"未评价"（新增自动入库事件），合法；0 表示"实际评价为中性"
        if score is not None and score not in VALID_SCORES:
            errors.append("[%s] 非法评分 %r" % (eid, score))
        elif score is None:
            score_count.setdefault("null", 0)
            score_count["null"] += 1
        else:
            score_count[score] += 1

    report = {
        "total": len(events),
        "precision": precision_count,
        "grade": grade_count,
        "precision_by_grade": precision_by_grade,
        "score": {str(k): v for k, v in score_count.items()},
        "duplicate_names": dup_names,
        "day_precision_events": day_precision_events,
        "errors": errors,
        "warnings": warnings,
        "conflicts": conflicts,
    }

    if verbose:
        print("\n== 样本校验 ==")
        print("总条数: %d" % len(events))
        print("精度分布: " + ", ".join("%s=%d" % (k, v) for k, v in precision_count.items()))
        print("可信等级: " + ", ".join("%s=%d" % (k, v) for k, v in grade_count.items()))
        print("日精度事件数: %d" % len(day_precision_events))
        if dup_names:
            print("警告: 事件名重复: " + ", ".join(dup_names))
        if warnings:
            print("警告 %d 条:" % len(warnings))
            for w in warnings:
                print("  - " + w)
        if errors:
            print("错误 %d 条:" % len(errors))
            for e in errors:
                print("  - " + e)
        else:
            print("日期合法性 / 干支一致性 / 评级规则: 全部通过")

    return report


def main():
    args = sys.argv[1:]
    only_self = "--selftest" in args
    out_json = None
    if "--json" in args:
        out_json = args[args.index("--json") + 1]

    ok, _ = run_selftest(verbose=True)
    report = None
    if not only_self:
        data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "events.sample.json")
        if os.path.exists(data_path):
            with open(data_path, encoding="utf-8") as f:
                data = json.load(f)
            report = validate_events(data, verbose=True)
        else:
            print("\n未找到 events.sample.json, 跳过样本校验")

    if out_json and report:
        full = {"selftest_ok": ok, "validation": report}
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump(full, f, ensure_ascii=False, indent=2)
        print("\n报告已写入 " + out_json)

    return 0 if ok and (report is None or not report["errors"]) else 1


if __name__ == "__main__":
    sys.exit(main())
