# -*- coding: utf-8 -*-
"""批量预览：对 curated 列表，按史载农历年+月，用 sxtwl 逆向算出推算格里历区间，人工核对后再落库。"""
import sys
sys.path.insert(0, "tools")
import adapter_sxwnl as A

# (事件ID, 名称, 农历年, 起月, 止月或None, 闰, 史载原文, 拟精度)
CURATED = [
    ("EVT-0065", "刘备称帝", 221, 4, None, False, "章武元年四月", "month"),
    ("EVT-0067", "孙权称帝", 229, 4, None, False, "黄龙元年四月", "month"),
    ("EVT-0074", "隋灭陈", 589, 1, None, False, "开皇九年正月", "month"),
    ("EVT-0077", "澶渊之盟", 1004, 12, None, False, "景德元年十二月", "month"),
    ("EVT-0080", "采石之战", 1161, 11, None, False, "绍兴三十一年十一月", "month"),
    ("EVT-0082", "临安降元", 1276, 1, None, False, "德祐二年正月", "month"),
    ("EVT-0085", "迁都北京", 1421, 1, None, False, "永乐十九年正月", "month"),
    ("EVT-0199", "改国号大清", 1636, 4, None, False, "崇德元年四月", "month"),
    ("EVT-0166", "神龙政变", 705, 1, None, False, "神龙元年正月", "month"),
    ("EVT-0168", "两税法推行", 780, 1, None, False, "建中元年正月", "month"),
    ("EVT-0171", "甘露之变", 835, 11, None, False, "太和九年十一月", "month"),
    ("EVT-0172", "黄巢入长安", 880, 12, None, False, "广明元年十二月", "month"),
    ("EVT-0173", "后唐灭后梁", 923, 10, None, False, "同光元年十月", "month"),
    ("EVT-0179", "西夏建立", 1038, 10, None, False, "宝元元年十月", "month"),
    ("EVT-0180", "金朝建立", 1115, 1, None, False, "政和五年正月", "month"),
    ("EVT-0183", "郾城大捷", 1140, 7, None, False, "绍兴十年七月", "month"),
    ("EVT-0184", "野狐岭之战", 1211, 8, None, False, "太祖六年八月", "month"),
    ("EVT-0185", "蒙古攻占中都", 1215, 5, None, False, "太祖十年五月", "month"),
    ("EVT-0190", "红巾军起义", 1351, 5, None, False, "至正十一年五月", "month"),
    ("EVT-0192", "朱元璋灭张士诚", 1367, 9, None, False, "至正二十七年九月", "month"),
    ("EVT-0193", "胡惟庸案", 1380, 1, None, False, "洪武十三年正月", "month"),
    ("EVT-0196", "庚戌之变", 1550, 8, None, False, "嘉靖二十九年八月", "month"),
    ("EVT-0198", "萨尔浒之战", 1619, 2, 3, False, "万历四十七年二月至三月", "range"),
    ("EVT-0240", "洪洞大地震", 1303, 8, None, False, "大德七年八月", "month"),
    ("EVT-0243", "宋神宗即位", 1067, 1, None, False, "治平四年正月", "month"),
    ("EVT-0247", "孝宗即位", 1487, 8, None, False, "成化二十三年八月", "month"),
    ("EVT-0225", "黄河铜瓦厢决口", 1855, 6, None, False, "咸丰五年六月", "month"),
    ("EVT-0226", "黄河郑州决口", 1887, 7, None, False, "光绪十三年七月", "month"),
    # 日精度（史载具体日序 / 干支日）
    ("EVT-0242", "郯城大地震", 1668, 6, None, False, "康熙七年六月十七日", "day+17"),
    ("EVT-0248", "乾隆帝去世", 1799, 1, None, False, "嘉庆四年正月初三", "day+3"),
]

print("%-9s %-12s %-22s %-26s %s" % ("ID", "名称", "史载", "推算格里历区间/日", "天"))
for eid, name, ly, m0, m1, leap, txt, mode in CURATED:
    if mode.startswith("day+"):
        d = int(mode.split("+")[1])
        hit = None
        for dd, g, jdn, hist, greg in A.lunar_month_days(ly, m0, leap):
            if dd == d:
                hit = (greg, g); break
        print("%-9s %-12s %-22s %s (干支%s) [day]" % (eid, name, txt, hit[0] if hit else None, hit[1] if hit else "?"))
    else:
        r0 = A.lunar_month_greg_range(ly, m0, leap)
        if m1 and m1 != m0:
            r1 = A.lunar_month_greg_range(ly, m1, leap)
            if r0 and r1:
                print("%-9s %-12s %-22s %s ~ %s [range %d月]" % (eid, name, txt, r0[0], r1[1], m1 - m0 + 1))
            else:
                print("%-9s %-12s %-22s 计算失败" % (eid, name, txt))
        else:
            if r0:
                print("%-9s %-12s %-22s %s ~ %s (%d天) [month]" % (eid, name, txt, r0[0], r0[1], r0[2]))
            else:
                print("%-9s %-12s %-22s 计算失败" % (eid, name, txt))
