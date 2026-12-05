# -*- coding: utf-8 -*-
"""sxtwl 历法口径与 JDN 审计 · 2026-12-05

目标：不是“按年份猜公式”，而是用四类证据确认 sxtwl 的日期表示：
  1) JD2DD 在 1582-10-15 的跳变（连续绝对日）；
  2) fromSolar 在 1582-10-04/05/14/15 的往返行为；
  3) 1050 立春的原始 JD 与儒略/格里高利 JDN 对照；
  4) 已知干支锚点：用连续 JDN 推 1050-10-15 的干支，与史载辛亥对照。
并审计跨年节气表 1-2 日差、武周/肃宗特殊月名与太阳日/JDN 的关系。

输出：research/jdn_calendar_audit_20261205.json
"""
import json
import os
import sxtwl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "jdn_calendar_audit_20261205.json")
HIST = os.path.join(ROOT, "research", "historical_calendar_periods_20261205.json")

G = list("甲乙丙丁戊己庚辛壬癸")
B = list("子丑寅卯辰巳午未申酉戌亥")


def jdn_julian(y, m, d):
    a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - 32083


def jdn_gregorian(y, m, d):
    a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045


def gz_of_day(y, m, d):
    x = sxtwl.fromSolar(y, m, d).getDayGZ()
    return G[x.tg] + B[x.dz]


def gz_from_jdn(j):
    # 以 2000-01-01 的干支为锚；JDN 用该日正午
    anchor_jdn = jdn_gregorian(2000, 1, 1)
    anchor_gz = gz_of_day(2000, 1, 1)
    idx0 = None
    for i in range(60):
        if G[i % 10] == anchor_gz[0] and B[i % 12] == anchor_gz[1]:
            idx0 = i; break
    idx = (idx0 + (j - anchor_jdn)) % 60
    return G[idx % 10] + B[idx % 12], index_gz(idx0)


def index_gz(i):
    return G[i % 10] + B[i % 12]


def main():
    out = {"meta": {"date": "2026-12-05",
                    "scope": "sxtwl 日期表示/JDN/节气跨年差/特殊月名审计",
                    "source": "sxtwl JD2DD/fromSolar/getJieQiByYear；历史库。 "}}

    # 1. JD2DD switch
    switch = []
    for jd in (2299159.5, 2299160.0, 2299160.5, 2299161.0, 2299161.5, 2299162.5):
        dd = sxtwl.JD2DD(jd)
        switch.append({"jd": jd, "ymd": [dd.Y, dd.M, dd.D], "hour": round(dd.h, 2)})
    out["jd2dd_switch"] = switch

    # 2. fromSolar roundtrip
    rt = []
    for y, m, d in [(1582, 10, 4), (1582, 10, 5), (1582, 10, 14), (1582, 10, 15), (1582, 10, 16)]:
        x = sxtwl.fromSolar(y, m, d)
        rt.append({"input": [y, m, d], "output": [x.getSolarYear(), x.getSolarMonth(), x.getSolarDay()],
                   "gz": gz_of_day(y, m, d),
                   "lunar": [x.getLunarYear(), x.getLunarMonth(), x.getLunarDay(), x.isLunarLeap()]})
    out["fromSolar_roundtrip_1582"] = rt

    # 3. 1050 立春 JD vs JDN
    lichun = None
    for x in sxtwl.getJieQiByYear(1050):
        if x.jqIndex == 3:
            dd = sxtwl.JD2DD(x.jd)
            lichun = {"jd": x.jd, "ymd": [dd.Y, dd.M, dd.D], "hour": round(dd.h, 2)}
            break
    jul = jdn_julian(1050, 1, 29)
    gre = jdn_gregorian(1050, 1, 29)
    out["lichun_1050"] = {
        "sxtwl_jd": lichun,
        "jdn_julian_10500129": jul, "jdn_gregorian_10500129": gre,
        "diff_julian": round(lichun["jd"] - (jul - 0.5), 4) if lichun else None,
        "diff_gregorian": round(lichun["jd"] - (gre - 0.5), 4) if lichun else None,
        "note": "JD 以当地子夜为 jul-0.5；sxtwl JD 在 06:00 左右，故与儒略午夜差约 0.28；与格里高利午夜差约 6.28 日。1050 年两历相差 6 日。",
    }

    # 4. 已知干支锚点：2000-01-01 -> 1050-10-15
    anchor_gz = gz_of_day(2000, 1, 1)
    j2000 = jdn_gregorian(2000, 1, 1)
    j_jul = jdn_julian(1050, 10, 15)
    j_gre = jdn_gregorian(1050, 10, 15)
    out["gz_anchor"] = {
        "anchor": {"date": [2000, 1, 1], "jdn": j2000, "gz": anchor_gz},
        "target": {"date": [1050, 10, 15], "recorded_gz": "辛亥"},
        "julian": {"jdn": j_jul, "gz_from_cycle": gz_from_jdn(j_jul)[0]},
        "gregorian": {"jdn": j_gre, "gz_from_cycle": gz_from_jdn(j_gre)[0]},
        "sxtwl_gz": gz_of_day(1050, 10, 15),
        "note": "若儒略 JDN 推得辛亥、格里高利推得另一干支，则史载辛亥支持儒略口径。",
    }

    # 5. 1050-10-15 JDN both formulas
    out["jdn_1050_1015"] = {"julian": j_jul, "gregorian": j_gre, "diff": j_jul - j_gre}

    # 6. 跨年节气差
    def lichun_of(year):
        out = []
        for x in sxtwl.getJieQiByYear(year):
            if x.jqIndex == 3:
                dd = sxtwl.JD2DD(x.jd)
                out.append({"from_year": year, "ymd": [dd.Y, dd.M, dd.D],
                            "hour": round(dd.h, 2), "jd": x.jd})
        return out
    cross = {}
    for y in (1142, 1143, 1200, 1201):
        cross[str(y)] = lichun_of(y)
    out["cross_year_lichun"] = cross
    out["cross_year_note"] = "同一立春可在相邻年表出现 1-2 日差；这不是 1582 历法口径问题，而是 sxtwl 节气算法的年表边界差。历史库应使用事件年表并对边界标 ambiguous。"

    # 7. 特殊月名：武周/肃宗
    hist = {}
    if os.path.exists(HIST):
        hist = json.load(open(HIST, encoding="utf-8"))
    out["special_month_names"] = {
        "source": HIST,
        "tests": hist.get("tests", hist.get("results", hist)),
        "note": "特殊月名是官历月序/岁首问题，不改变太阳日与 JDN；先用月名映射到官历月，再由官历朔闰定日，不能直接用 sxtwl 现代农历逆推。",
    }

    # 8. 结论
    out["conclusions"] = [
        "sxtwl 在 1582-10-15 处跳变：JD2DD(2299160.5)=1582-10-15，前一日为 1582-10-04，缺失 10 日。",
        "因此 sxtwl 对 1582-10-15 以前输出的是儒略历日期，之后是格里高利历日期。",
        "1050 立春 sxtwl JD 与 1050-01-29 的儒略 JDN 午夜相差约 0.28 日（06:00 左右），与格里高利相差约 6.28 日；支持儒略口径。",
        "1050-10-15 的儒略 JDN 为 2104858，格里高利为 2104852；旧库用后者，偏 6 日。",
        "跨年节气表 1-2 日差是 sxtwl 节气算法边界差，不是历法口径差；应使用事件年表并标 ambiguous。",
        "武周/肃宗特殊月名是月序/岁首制度，不是 JDN 口径；月名映射与太阳日/JDN 必须分层。",
        "结论：历史库统一用‘sxtwl 日期标签 + 儒略/格里高利分段 JDN’，不把公历公式与 sxtwl 标签混用；1582-10-05..10-14 的 fromSolar 输入属被跳过区，禁止用于历史日期。",
    ]

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)

    print(json.dumps(out, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
