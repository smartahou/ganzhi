# -*- coding: utf-8 -*-
"""历法层：JDN/干支换算 + 节气（sxtwl）。

纪律：
- JDN 干支算法沿用主项目 tools/ganzhi.py（已自检：(JDN+49)%60，0=甲子，JDN2451545=2000-01-01=戊午）。
- 节气时刻由 sxtwl（寿星天文历）提供；getJieQiJD 的时刻与 JD2DD 输出为北京时间。
- 输入口径：外部传入的 (y, m, d) 一律视为「推算格里历」（与主项目一致）；
  sxtwl 输入为「历史历」（1582-10-15 前儒略历），本层负责经 JDN 作唯一转换。
- 四柱判界：年界=立春（按节气时刻，非整日）；月界=十二节（非中气）；
  日界默认子初换日（23:00 起为次日，通行口径，非《渊海子平》原文，报告中须标注）。
- R6 分离纪律：子初换日只改日柱/时柱，绝不改真实出生天文时刻 jd_birth；
  立春/节气判界与起运一律依真实 (y,m,d,hour,minute)，避免 23:xx 出生者月柱/起运漂移。
"""
import sxtwl

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
JIAZI = [GAN[i % 10] + ZHI[i % 12] for i in range(60)]

# sxtwl 节气索引: 0冬至 1小寒 2大寒 3立春 4雨水 5惊蛰 6春分 7清明 8谷雨 9立夏
# 10小满 11芒种 12夏至 13小暑 14大暑 15立秋 16处暑 17白露 18秋分 19寒露
# 20霜降 21立冬 22小雪 23大雪
JQ_NAMES = ["冬至", "小寒", "大寒", "立春", "雨水", "惊蛰", "春分", "清明", "谷雨", "立夏",
            "小满", "芒种", "夏至", "小暑", "大暑", "立秋", "处暑", "白露", "秋分", "寒露",
            "霜降", "立冬", "小雪", "大雪"]
JIE_INDEX = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23]  # 十二「节」= 月界
JIE_TO_BRANCH = {3: 2, 5: 3, 7: 4, 9: 5, 11: 6, 13: 7, 15: 8, 17: 9, 19: 10, 21: 11, 23: 0, 1: 1}
# 立春→寅(2)，惊蛰→卯(3)……大雪→子(0)，小寒→丑(1)

GREGORIAN_SWITCH = (1582, 10, 15)


# ---------------------------------------------------------------- JDN（沿用主项目算法）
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


def hist_to_jdn(y, m, d):
    if (y, m, d) >= GREGORIAN_SWITCH:
        return jdn_from_gregorian(y, m, d)
    return jdn_from_julian(y, m, d)


def jdn_to_hist(jdn):
    if jdn >= jdn_from_gregorian(*GREGORIAN_SWITCH):
        return greg_from_jdn(jdn)
    return julian_from_jdn(jdn)


def day_ganzhi_by_jdn(jdn):
    return JIAZI[(jdn + 49) % 60]


def year_ganzhi_of_astro_year(astro_year):
    return JIAZI[(astro_year - 4) % 60]


# ---------------------------------------------------------------- sxtwl 桥
def day_obj(y, m, d):
    """推算格里历 (y,m,d) -> sxtwl Day（内部转换为历史历）。"""
    jdn = jdn_from_gregorian(y, m, d)
    hy, hm, hd = jdn_to_hist(jdn)
    return sxtwl.fromSolar(hy, hm, hd), jdn


def jie_list(y0, m0, d0, back=40, fwd=80, include_qi=False):
    """以给定日为中心扫描 ±back/fwd 天，返回 [(jdn, jq_index, jd_instant)] 默认仅含十二节，include_qi 时同时取中气。"""
    d, jdn0 = day_obj(y0, m0, d0)
    out = []
    # 向前
    cur = d
    j = jdn0
    for _ in range(back):
        cur = cur.before(1)
        j -= 1
        if cur.hasJieQi():
            k = int(cur.getJieQi())
            if include_qi or k in JIE_INDEX:
                out.append((j, k, float(cur.getJieQiJD())))
    # 中心日本身
    if d.hasJieQi():
        k = int(d.getJieQi())
        if include_qi or k in JIE_INDEX:
            out.append((jdn0, k, float(d.getJieQiJD())))
    cur = d
    j = jdn0
    for _ in range(fwd):
        cur = cur.after(1)
        j += 1
        if cur.hasJieQi():
            k = int(cur.getJieQi())
            if include_qi or k in JIE_INDEX:
                out.append((j, k, float(cur.getJieQiJD())))
    out.sort(key=lambda t: t[2])
    return out


def _civil_to_jd(y, m, d, hour, minute):
    """北京时间民用时刻 -> JD（与 sxtwl getJieQiJD 同尺度：JD 整数界为北京时正午）。

    注：输入为推算格里历；sxtwl 以历史历计，故先经 JDN 转为历史历再构造 Time。
    """
    hy, hm, hd = jdn_to_hist(jdn_from_gregorian(y, m, d))
    t = sxtwl.Time()
    t.Y = hy
    t.M = hm
    t.D = hd
    t.h = hour
    t.m = minute
    t.s = 0
    return float(sxtwl.toJD(t))


def _lichun_jd_of_year(year):
    """该公历年立春（jq index 3）时刻的 JD；扫描 2 月上中旬。"""
    d, _ = day_obj(year, 2, 1)
    cur = d
    for _ in range(15):
        if cur.hasJieQi() and int(cur.getJieQi()) == 3:
            return float(cur.getJieQiJD())
        cur = cur.after(1)
    raise ValueError("立春扫描失败: {}".format(year))


def pillars_from_datetime(y, m, d, hour, minute=0, late_zi_shift=True):
    """四柱计算。年界按立春时刻、月界按节时刻、日界子初换日（可关）。

    关键纪律（R6 修复）：子初换日只改「日柱归属」与「时柱」，**绝不改实际出生天文时刻**。
    - jd_birth 一律由真实 (y,m,d,hour,minute) 计算，用于立春/节气判界、起运；
    - 日柱仅在 23:00 后按子初换日顺延一日（通行口径）；
    - 时支由真实 hour 得（23 时即子时），时干随（换日后之）日干起五鼠遁。
    这样 23:xx 出生者的年柱/月柱/起运仍依真实时刻，不因换日而漂移。

    返回 dict: {year_gz, month_gz, day_gz, hour_gz, ..., jdn, jd_birth, jie_ctx, notes}
    """
    notes = []
    # 真实出生天文时刻（用于节气判界与起运）
    jd_birth = _civil_to_jd(y, m, d, hour, minute)

    # 日柱归属：子初换日时顺延一日（仅影响日柱/时干，不影响 jd_birth）
    shift_day = (hour >= 23 and late_zi_shift)
    if shift_day:
        jdn = jdn_from_gregorian(y, m, d) + 1
        sy, sm, sd = greg_from_jdn(jdn)
        notes.append("出生时刻在 23:00 后，按子初换日计翌日 {} 起日柱，属通行口径（非原文规定）；"
                     "年/月柱与起运仍依真实出生时刻。".format(
                         "{}-{:02d}-{:02d}".format(sy, sm, sd)))
    else:
        jdn = jdn_from_gregorian(y, m, d)

    # 节气扫描围绕真实日期
    terms = jie_list(y, m, d, include_qi=True)
    jies = [t for t in terms if t[1] in JIE_INDEX]
    prev_jie = next((t for t in reversed(jies) if t[2] <= jd_birth), None)
    next_jie = next((t for t in jies if t[2] > jd_birth), None)
    if prev_jie is None or next_jie is None:
        raise ValueError("未找到相邻两个节")
    # 先按节锁定月份，再取其中气。日柱换日与取整后的显示时间都不参与比较。
    mid = next((t for t in terms if t[1] not in JIE_INDEX and prev_jie[2] < t[2] < next_jie[2]), None)
    zhongqi = None if mid is None else {
        "name": JQ_NAMES[mid[1]], "datetime": _jd_desc(mid[2]), "after": jd_birth >= mid[2], "jd": mid[2]}

    # 年：以立春时刻为界（用真实 jd_birth）
    lc_this = _lichun_jd_of_year(y)
    astro_year = y if jd_birth >= lc_this else y - 1
    year_gz = year_ganzhi_of_astro_year(astro_year)

    # 月：最近一个节（用真实 jd_birth）
    mk = prev_jie[1]
    month_branch = JIE_TO_BRANCH[mk]
    year_stem_idx = GAN.index(year_gz[0])
    # 五虎遁（通行排盘法）：寅月天干
    wuhu = {0: 2, 5: 2, 1: 4, 6: 4, 2: 6, 7: 6, 3: 8, 8: 8, 4: 0, 9: 0}
    yin_stem = wuhu[year_stem_idx]
    offset = (month_branch - 2) % 12
    month_stem = (yin_stem + offset) % 10
    month_gz = GAN[month_stem] + ZHI[month_branch]

    day_gz = day_ganzhi_by_jdn(jdn)

    # 时：真实 hour 定时支（23 时即子），时干随（换日后之）日干起五鼠遁
    hour_branch = ((hour + 1) % 24) // 2
    day_stem_idx = GAN.index(day_gz[0])
    wushu = {0: 0, 5: 0, 1: 2, 6: 2, 2: 4, 7: 4, 3: 6, 8: 6, 4: 8, 9: 8}
    zi_stem = wushu[day_stem_idx]
    hour_stem = (zi_stem + hour_branch) % 10
    hour_gz = GAN[hour_stem] + ZHI[hour_branch]

    return {
        "year_gz": year_gz,
        "month_gz": month_gz,
        "day_gz": day_gz,
        "hour_gz": hour_gz,
        "jdn": jdn,
        "jd_birth": jd_birth,
        "jie_ctx": {
            "birth_jd": jd_birth,
            "zhongqi": zhongqi,
            "prev_jie": {"name": JQ_NAMES[prev_jie[1]], "jd": prev_jie[2],
                         "datetime": _jd_desc(prev_jie[2])},
            "next_jie": None if next_jie is None else {
                "name": JQ_NAMES[next_jie[1]], "jd": next_jie[2],
                "datetime": _jd_desc(next_jie[2])},
        },
        "conventions": {
            "year_boundary": "立春（按节气时刻）",
            "month_boundary": "十二节（按节气时刻）",
            "day_boundary": "子初换日（23:00）" if late_zi_shift else "零时换日",
            "month_stem": "五虎遁（算法见明本 M 卷一论年上起月法）",
            "hour_stem": "五鼠遁（算法见明本 M 卷一论日上起时法）",
            "timezone": "北京时间（未作地方时差修正）",
        },
        "notes": notes,
    }


def _jd_desc(jd):
    t = sxtwl.JD2DD(jd)
    return "{}-{:02d}-{:02d} {:02d}:{:02d}".format(int(t.Y), int(t.M), int(t.D), int(t.h), int(t.m))


def liunian_ganzhi(year):
    """流年干支（标称：以立春为界的年干支，按年份索引）。"""
    return year_ganzhi_of_astro_year(year)
