# -*- coding: utf-8 -*-
"""sxtwl 逆向转换自检：农历（年/月[闰]/日[+干支]）→ 推算格里历，对已知锚点核验。"""
import sys
sys.path.insert(0, "tools")
import adapter_sxwnl as A

CASES = [
    # (描述, 农历年, 农历月, 闰, 农历日, 干支, 期望推算格里日期, 来源)
    ("王莽建新·初始元年十一月廿五戊辰", 8, 11, 0, 25, "戊辰", (8, 1, 12), "《汉书·王莽传》"),
    ("东汉建立·建武元年六月己未", 25, 6, 0, None, "己未", (25, 8, 3), "《后汉书·光武帝纪》"),
    ("司马炎代魏·咸熙二年十二月丙寅", 265, 12, 0, None, "丙寅", (266, 2, 8), "《晋书·武帝纪》"),
    ("郯城大地震·康熙七年六月十七日", 1668, 6, 0, 17, None, (1668, 7, 25), "《清史稿》"),
    ("乾隆帝驾崩·嘉庆四年正月初三", 1799, 1, 0, 3, None, (1799, 2, 7), "《清史稿》"),
]

ok = True
for desc, y, m, leap, d, gz, expect, src in CASES:
    # 先算该农历月的公历区间
    rng = A.lunar_month_greg_range(y, m, leap)
    hit = None
    if d is not None:
        rows = A.lunar_month_days(y, m, leap)
        for dd, g, jdn, hist, greg in rows:
            if dd == d:
                hit = (greg, g)
                break
    elif gz is not None:
        found = A.find_lunar_gz(y, m, leap, gz)
        if found:
            dd, jdn, hist, greg = found
            hit = (greg, gz)
    line = "%-32s 农历%d年%s月%s -> %s (期望 %s) [%s]" % (
        desc, y, "闰" if leap else "", m if d is None else "%d%s" % (d, (" (" + gz + ")" if gz else "")),
        (hit[0] if hit else None), expect, src)
    if rng:
        line += " | 该月公历区间: %s ~ %s (%d天)" % (rng[0], rng[1], rng[2])
    print(line)
    if hit and hit[0] != expect:
        ok = False
        print("   !! 不匹配: 实得 %s" % (hit[0],))
print("\n全部通过" if ok else "\n存在不匹配，请复核")
