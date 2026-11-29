# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, "tools")
import adapter_sxwnl as A

def show(y, m, leap, label):
    rows = A.lunar_month_days(y, m, leap)
    print("== %s : 农历%d年%s月 (%s ~ %s) ==" % (
        label, y, ("闰" if leap else "") + str(m),
        rows[0][4] if rows else "?", rows[-1][4] if rows else "?"))
    for dd, g, jdn, hist, greg in rows:
        print("   %2d日 %s  %04d-%02d-%02d (历史历%s)" % (dd, g, greg[0], greg[1], greg[2], hist))

# 隋灭陈：开皇九年正月甲申
print(">>> 隋灭陈 开皇九年正月，寻甲申")
for dd, g, jdn, hist, greg in A.lunar_month_days(589, 1, False):
    if g == "甲申":
        print("   甲申 = 正月%d日 = 推算格里 %04d-%02d-%02d (历史历%s)" % (dd, greg[0], greg[1], greg[2], hist))

print()
# 澶渊之盟：景德元年十二月（农历年1004月12），查初七丙戌、十二辛卯
print(">>> 澶渊之盟 景德元年十二月（农历1004-12）")
for dd, g, jdn, hist, greg in A.lunar_month_days(1004, 12, False):
    if dd in (7, 12) or g in ("丙戌", "辛卯"):
        print("   十二月初%d (%s) = 推算格里 %04d-%02d-%02d" % (dd, g, greg[0], greg[1], greg[2]))

print()
show(880, 12, False, "黄巢入长安 广明元年十二月（农历880-12）")
