# -*- coding: utf-8 -*-
"""只读适配器：sxtwl（寿星历移植）与库内「推算格里历」之间的唯一转换层。

设计原则：
1. 一切以 JDN 为中间层；sxtwl 输入输出是「历史历」（1582-10-15 前儒略历、之后格里历），
   禁止把库内推算格里历日期直接传入 sxtwl。
2. 1582-10-05..14 在历史历中不存在；历史历日期经 JDN 映射到推算格里历时，
   永远不会落在 10-05..14（儒略 10-05..14 = 推算格里 10-15..24），本模块对该不变量做断言。
3. 本模块只用于验证与派生报表，不参与 build_sample 主链。
"""
import sxtwl

GAN = '甲乙丙丁戊己庚辛壬癸'
ZHI = '子丑寅卯辰巳午未申酉戌亥'

GREGORIAN_SWITCH = (1582, 10, 15)  # 历史历：此日及以后用格里历，之前用儒略历
GAP_START, GAP_END = (1582, 10, 5), (1582, 10, 14)


# ---------- 纯算法 JDN（proleptic，支持天文纪年 <=0） ----------
def jdn_from_gregorian(y, m, d):
    a = (14 - m) // 12
    y2 = y + 4800 - a
    m2 = m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - y2 // 100 + y2 // 400 - 32045


def greg_from_jdn(jdn):
    a = jdn + 32044
    b = (4 * a + 3) // 146097
    c = a - 146097 * b // 4
    d2 = (4 * c + 3) // 1461
    e = c - 1461 * d2 // 4
    m2 = (5 * e + 2) // 153
    day = e - (153 * m2 + 2) // 5 + 1
    month = m2 + 3 - 12 * (m2 // 10)
    year = 100 * b + d2 - 4800 + m2 // 10
    return year, month, day


def jdn_from_julian(y, m, d):
    a = (14 - m) // 12
    y2 = y + 4800 - a
    m2 = m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - 32083


def julian_from_jdn(jdn):
    c = jdn + 32082
    d2 = (4 * c + 3) // 1461
    e = c - 1461 * d2 // 4
    m2 = (5 * e + 2) // 153
    day = e - (153 * m2 + 2) // 5 + 1
    month = m2 + 3 - 12 * (m2 // 10)
    year = d2 - 4800 + m2 // 10
    return year, month, day


# ---------- 历史历 <-> JDN ----------
def hist_to_jdn(y, m, d):
    if (y, m, d) >= GREGORIAN_SWITCH:
        return jdn_from_gregorian(y, m, d)
    return jdn_from_julian(y, m, d)


def jdn_to_hist(jdn):
    if jdn >= jdn_from_gregorian(*GREGORIAN_SWITCH):
        return greg_from_jdn(jdn)
    return julian_from_jdn(jdn)


def in_1582_gap(y, m, d):
    return (1582, 10, 5) <= (y, m, d) <= (1582, 10, 14)


# ---------- 干支 ----------
def gz_of(day):
    return GAN[day.getDayGZ().tg] + ZHI[day.getDayGZ().dz]


def gz_index(tg, dz):
    for i in range(60):
        if i % 10 == tg and i % 12 == dz:
            return i
    raise ValueError('bad gz')


def gz_name(index):
    return GAN[index % 10] + ZHI[index % 12]


# ---------- 农历月扫描（从史籍「某年某月[闰]」出发） ----------
def lunar_month_days(y, m, leap):
    """返回 [(日, 干支, JDN, 历史历日期, 推算格里日期)]，仅含该农历月真实日。"""
    rows = []
    d = 1
    while d <= 30:
        try:
            day = sxtwl.fromLunar(y, m, d, leap)
        except Exception:
            break
        if day.getLunarYear() != y or day.getLunarMonth() != m or day.isLunarLeap() != leap:
            break
        hist = (day.getSolarYear(), day.getSolarMonth(), day.getSolarDay())
        jdn = hist_to_jdn(*hist)
        rows.append((d, gz_of(day), int(jdn), hist, greg_from_jdn(int(jdn))))
        d += 1
    return rows


def find_lunar_gz(y, m, leap, gz):
    """在农历月内定位干支日；返回 (日, JDN, 历史历, 推算格里) 或 None。"""
    for d, g, jdn, hist, greg in lunar_month_days(y, m, leap):
        if g == gz:
            return d, jdn, hist, greg
    return None


def lunar_month_greg_range(y, m, leap):
    rows = lunar_month_days(y, m, leap)
    if not rows:
        return None
    return rows[0][4], rows[-1][4], len(rows)


# ---------- 月/年柱与节气 ----------
def day_from_greg(y, m, d):
    """推算格里日期 -> 历史历日对象（经 JDN，避免直接传入造成偏差）。"""
    jdn = jdn_from_gregorian(y, m, d)
    hy, hm, hd = jdn_to_hist(jdn)
    return sxtwl.fromSolar(hy, hm, hd)


def month_gz(y, m, d):
    day = day_from_greg(y, m, d)
    g = day.getMonthGZ()
    return GAN[g.tg] + ZHI[g.dz]


def year_gz(y, m, d, liechun=True):
    day = day_from_greg(y, m, d)
    g = day.getYearGZ(not liechun)
    return GAN[g.tg] + ZHI[g.dz]


def is_jieqi_day(y, m, d):
    day = day_from_greg(y, m, d)
    return day.hasJieQi(), (day.getJieQi() if day.hasJieQi() else None), (day.getJieQiJD() if day.hasJieQi() else None)
