# -*- coding: utf-8 -*-
"""
唐宋特殊月份名与岁首转换 · 2026-12-05

原典：
  《旧唐书》卷6：载初元年（689）依周制建子月为正月，改永昌元年十一月为载初元年正月，
    十二月为腊月，改旧正月为一月；久视元年（700）十月复旧正朔，改一月为正月，
    正月依旧为十一月。
  《旧唐书》卷10：上元二年（761）九月壬午朔之后出现“建辰月庚辰朔”“建巳月庚戌朔”；
    宝应元年（762）“建巳月为四月，馀月并依常数，仍依旧以正月一日为岁首”。

本脚本只做“月份名→夏正/绝对月序”的登记与测试；不把现代逆推农历当唯一真值。

输出：research/historical_calendar_periods_20261205.json
"""

import json
import os
import sxtwl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "historical_calendar_periods_20261205.json")

S = "甲乙丙丁戊己庚辛壬癸"
B = "子丑寅卯辰巳午未申酉戌亥"


def gz(day):
    g = day.getDayGZ()
    return S[g.tg] + B[g.dz]


# 武周：建子为正月；旧正月为一月；其余二月..十月依次对应建卯..建亥
WUZHOU_MAP = {
    "正月": 11, "臘月": 12, "腊月": 12,
    "一月": 1, "二月": 2, "三月": 3, "四月": 4, "五月": 5,
    "六月": 6, "七月": 7, "八月": 8, "九月": 9, "十月": 10,
}

PERIODS = [
    {
        "id": "WUZHOU-689-700",
        "start_year": 689, "end_year": 700,
        "year_start_month": 11,  # 建子
        "month_map": WUZHOU_MAP,
        "source": "《旧唐书》卷6：载初元年正月/十二月为腊月/旧正月为一月；久视元年十月复旧。",
        "status": "documented; year-start changed at 载初元年, restored 久视元年十月",
    },
    {
        "id": "SUZONG-761-762",
        "start_year": 761, "end_year": 762,
        "year_start_month": None,  # 未由本段确定
        "month_map": {"建辰月": "unknown", "建巳月": "unknown"},
        "source": "《旧唐书》卷10：上元二年九月壬午朔后见建辰月庚辰朔、建巳月庚戌朔；宝应元年建巳月为四月，正月一日为岁首。",
        "status": "raw names documented; civil-month mapping unresolved without official 朔闰",
    },
]


def find_month_day(year, month, gz_text, leap=False):
    for d in range(1, 31):
        try:
            day = sxtwl.fromLunar(year, month, d, leap)
        except Exception:
            continue
        if int(day.getLunarMonth()) != month:
            continue
        if gz(day) == gz_text:
            return {"lunar_day": d, "gz": gz_text,
                    "solar": [int(day.getSolarYear()), int(day.getSolarMonth()), int(day.getSolarDay())]}
    return None


# 测试1：696 万岁登封元年腊月 = 夏12；丁亥/甲午
TEST_696 = {
    "period": "WUZHOU-689-700",
    "raw_month": "腊月",
    "mapped_xia_month": WUZHOU_MAP["腊月"],
    "year": 696,
    "finds": {
        "丁亥": find_month_day(696, 12, "丁亥"),
        "甲午": find_month_day(696, 12, "甲午"),
    },
    "source": "太乙秘书/唐会要系年：禅少室山、谒太庙在万岁登封元年腊月丁亥/甲午；"
              "本测试只验月份名→夏12及干支存在，不判史实。",
}

# 测试2：761 建辰月；旧唐书称九月壬午朔后建辰月庚辰朔
# sxtwl 761 九月朔=壬午；十月朔=壬子，与庚辰不符 → 简单月名替换失败
month_starts = {}
for m in (9, 10, 11):
    try:
        d = sxtwl.fromLunar(761, m, 1, False)
        month_starts[m] = {"gz": gz(d),
                           "solar": [int(d.getSolarYear()), int(d.getSolarMonth()), int(d.getSolarDay())]}
    except Exception:
        month_starts[m] = None

TEST_761 = {
    "period": "SUZONG-761-762",
    "raw_month": "建辰月",
    "claimed_start_gz": "庚辰",
    "sxtwl_month_starts": month_starts,
    "simple_alias_match": month_starts.get(10, {}).get("gz") == "庚辰",
    "conclusion": "sxtwl 761年十月朔为壬子，不是庚辰；‘建辰月’不能简单替换为夏10月。"
                  "需官历朔闰/独立纪日，不能以现代逆推判史籍错。",
}

# 测试3：643/677 日号-干支冲突（来自唐祭祀日录）
TEST_643_677 = {
    "643": {"event": "謝太廟", "claimed_gz": "戊辰", "day_num_gz": "庚寅",
            "status": "conflict", "note": "日号11与史载戊辰不符；官历/史源待核，不判史籍错。"},
    "677": {"event": "饗太廟", "claimed_gz": "戊寅", "day_num_gz": "丁丑",
            "status": "conflict", "note": "日号14与史载戊寅不符；官历/史源待核，不判史籍错。"},
}

PAYLOAD = {
    "meta": {
        "date": "2026-12-05",
        "scope": "唐宋特殊月份名与岁首转换登记；696腊月、761建辰月、643/677冲突测试。",
        "warning": "sxtwl是现代逆推，不是唐/武周/宋官历唯一真值；月份名不能只靠现代农历替换。",
    },
    "periods": PERIODS,
    "tests": {"696": TEST_696, "761": TEST_761, "643_677": TEST_643_677},
    "conclusions": [
        "武周689–700：建子月为正月、建丑为腊月、建寅为一月，其余二月..十月对应建卯..建亥；久视元年十月复旧。",
        "696腊月按武周映射为夏12；sxtwl 696年12月找到丁亥(19日)与甲午(26日)，与禅少室山/谒太庙干支相容。",
        "761建辰月不能简单映射为夏10：sxtwl该月朔为壬子，旧唐书作庚辰朔；说明特殊月名还牵涉官历朔闰/月序，需独立史料。",
        "643/677两条日号-干支冲突仍标conflict；现代历算不符不直接判史籍错误，须官历/独立纪日综合核验。",
        "岁首转换必须分‘原始史载年号/月名/历法制度/历史岁首/标准化建寅月序/绝对日期’六层登记，不能只存一个日期。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(TEST_696, ensure_ascii=False, indent=1))
    print(json.dumps(TEST_761, ensure_ascii=False, indent=1))
    print("wrote", OUT)
