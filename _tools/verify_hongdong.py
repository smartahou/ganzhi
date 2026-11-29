# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, "tools")
import adapter_sxwnl as A
from ganzhi import julian_to_proleptic_gregorian, julian_to_jdn, day_ganzhi_by_jdn, gregorian_to_jdn

# 大德七年八月，寻辛卯
rows = A.lunar_month_days(1303, 8, False)
print("大德七年八月范围:", rows[0][4], "~", rows[-1][4])
for dd, g, jdn, hist, greg in rows:
    if g == "辛卯":
        # hist 是历史历(儒略), greg 是推算格里
        print("辛卯 = 八月%d日 | 历史历(儒略)%s | 推算格里%s | JDN=%d" % (dd, hist, greg, jdn))

# 用户给的：儒略1303-09-17 -> 推算格里1303-09-25, JDN2197238, 辛卯
jy, jm, jd = 1303, 9, 17
jdn = julian_to_jdn(jy, jm, jd)
gy, gm, gd = julian_to_proleptic_gregorian(jy, jm, jd)
g, _ = day_ganzhi_by_jdn(jdn)
print("儒略1303-09-17 -> JDN=%d -> 推算格里%04d-%02d-%02d，日干支=%s" % (jdn, gy, gm, gd, g))
print("JDN 2197238 衔接日干支:", day_ganzhi_by_jdn(2197238)[0])
# 推算格里1303-09-25 的 JDN 与干支
gjdn = gregorian_to_jdn(1303, 9, 25)
print("推算格里1303-09-25 -> JDN=%d 干支=%s" % (gjdn, day_ganzhi_by_jdn(gjdn)[0]))
