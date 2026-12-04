# -*- coding: utf-8 -*-
"""
唐代国家祭祀择日事件级日录 v0.1 · 2026-12-04

数据来源（既有研究，不是本项目新发现）：
  吴羽《唐宋曆日祭祀吉日鋪注的變化與適用範圍——以「神在」日為中心的探討》
  《中央研究院歷史語言研究所集刊》92本2分（2021?），表三 pp.420，表四 pp.421-423。
  本地 PDF：research/原典库/吴羽_唐代祭祀择日.pdf
  提取文本：research/原典库/吴羽_唐代祭祀择日_全文.txt
  《唐会要》卷二三：每年大中小祀都七十祭；旧制凡七十九祭，三十四祭准礼但言时月，
  太卜署至时择日（吴羽据雷闻表列出表三）。

本脚本：
  1. 把表三、表四转为事件级 JSON，保留页码、原始纪日、异文与论文匹配列；
  2. 对每条纪日做独立农历核验：在所述年月内查找声明干支；
  3. 用《历事明原》三十五神在日重新计算 d 列，与论文 d 列对照；
  4. a/b/c 三列只复录论文结果；缺原始日表，不能独立重算（明确标注）。

输出：research/tang_sacrifice_events_20261204.json
"""

import json
import os

import sxtwl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "tang_sacrifice_events_20261204.json")

STEMS = list("甲乙丙丁戊己庚辛壬癸")
BRANCHES = list("子丑寅卯辰巳午未申酉戌亥")

SHENZAI_35 = [
    "甲子", "乙丑", "丁卯", "戊辰", "辛未", "壬申", "癸酉", "甲戌", "丁丑", "己卯",
    "庚辰", "壬午", "甲申", "乙酉", "丙戌", "丁亥", "己丑", "辛卯", "甲午", "乙未",
    "丙申", "丁酉", "乙巳", "丙午", "丁未", "戊申", "己酉", "庚戌", "乙卯", "丙辰",
    "丁巳", "戊午", "己未", "辛酉", "癸亥",
]
assert len(SHENZAI_35) == 35


def gz_text(day):
    gz = day.getDayGZ()
    return STEMS[gz.tg] + BRANCHES[gz.dz]


def gregorian_to_jdn(y, m, d):
    a = (14 - m) // 12
    y2 = y + 4800 - a
    m2 = m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - y2 // 100 + y2 // 400 - 32045


def find_in_lunar_month(year, month, leap, gz):
    """在农历某月逐日查找声明干支；返回 (lunar_day, solar, jdn, gz) 或 None。"""
    for d in range(1, 31):
        try:
            day = sxtwl.fromLunar(year, month, d, leap)
        except Exception:
            continue
        # 某些版本对超界日期返回下月，需检查回读月份
        try:
            if int(day.getLunarMonth()) != month or bool(day.isLunarLeap()) != bool(leap):
                continue
        except Exception:
            pass
        if gz_text(day) == gz:
            sy, sm, sd = int(day.getSolarYear()), int(day.getSolarMonth()), int(day.getSolarDay())
            return d, (sy, sm, sd), gregorian_to_jdn(sy, sm, sd), gz_text(day)
    return None


def lunar_day_info(year, month, day_num, leap):
    try:
        day = sxtwl.fromLunar(year, month, day_num, leap)
    except Exception:
        return None
    sy, sm, sd = int(day.getSolarYear()), int(day.getSolarMonth()), int(day.getSolarDay())
    return day_num, (sy, sm, sd), gregorian_to_jdn(sy, sm, sd), gz_text(day)


# (printed_page, event, year, era, month, leap, day_num, gz, gz_alt, xingming, a,b,c,d, note)
EVENTS_RAW = [
    (421, "祠華嶽", 619, "武德二年", 10, False, None, "甲子", None, "十一月", "×", "√", "×", "√", ""),
    (421, "祭元皇帝", 623, "武德六年", 4, False, None, "己未", None, "四月", "×", "×", "√", "√", ""),
    (421, "祭社稷", 626, "武德九年", 2, False, None, "戊寅", None, "二月", "×", "×", "×", "×", ""),
    (421, "享太廟", 629, "貞觀三年", 1, False, None, "戊午", None, "正月", "√", "√", "√", "√", ""),
    (421, "謝太廟", 643, "貞觀十七年", 4, False, 11, "戊辰", None, "三月", "×", "×", "√", "√", ""),
    (421, "祭北嶽（經過）", 645, "貞觀十九年", 3, False, None, "丁丑", None, "三月", "×", "×", "×", "√", ""),
    (421, "享太廟", 652, "永徽三年", 1, False, None, "丙子", None, "正月", "√", "√", "×", "×", ""),
    (421, "祭先蠶", 656, "顯慶元年", 3, False, None, "辛巳", None, "三月", "×", "√", "×", "×", ""),
    (421, "封禪", 666, "麟德三年", 1, False, None, "己巳", None, "正月", "√", "√", "×", "×", ""),
    (421, "幸老君廟", 666, "麟德三年", 2, False, None, "己未", None, "二月", "×", "×", "√", "√", ""),
    (421, "謁太廟", 666, "麟德三年", 4, False, None, "甲辰", None, "四月", "×", "×", "×", "×", ""),
    (421, "饗太廟", 668, "總章元年", 11, False, 19, "己亥", None, "十一月", "×", "√", "×", "×", ""),
    (421, "饗太廟", 677, "儀鳳二年", 1, False, 14, "戊寅", None, "正月", "×", "×", "×", "×", ""),
    (421, "謁少姨廟", 680, "調露二年", 2, False, None, "戊午", None, "二月", "×", "√", "√", "√", ""),
    (421, "禪少室山", 696, "萬歲登封元年", 12, False, None, "丁亥", None, "十二", "×", "√", "√", "√", "臘月"),
    (421, "謁太廟", 696, "萬歲登封元年", 12, False, None, "甲午", None, "十二", "×", "√", "√", "√", "臘月"),
    (422, "享明堂", 705, "神龍元年", 9, False, None, "壬午", None, "八月", "√", "×", "×", "√", ""),
    (422, "謁太廟", 705, "神龍元年", 11, False, None, "壬午", None, "十月", "×", "×", "×", "√", ""),
    (422, "謁太廟", 712, "先天元年", 10, False, None, "庚子", None, "十月", "×", "√", "×", "×", ""),
    (422, "祭驪山", 716, "開元四年", 2, False, None, "甲子", None, "二月", "√", "√", "×", "√", ""),
    (422, "謁太廟", 718, "開元六年", 11, False, 6, "丙申", None, "十月", "√", "√", "√", "√", ""),
    (422, "祀后土", 723, "開元十一年", 2, False, None, "壬子", None, "二月", "×", "√", "×", "×", ""),
    (422, "謁太廟九室", 723, "開元十一年", 8, False, 19, "壬子", None, "八月", "√", "√", "×", "×", ""),
    (422, "封禪祭天", 725, "開元十三年", 11, False, None, "庚寅", None, "十一月", "×", "×", "×", "×", ""),
    (422, "封禪祭皇地祇", 725, "開元十三年", 11, False, None, "辛卯", None, "十一月", "×", "√", "×", "√", ""),
    (422, "饗九廟", 729, "開元十七年", 11, False, None, "庚申", None, "十一月", "?", "?", "?", "?", "本月丁亥朔，無庚申"),
    (422, "祀后土", 732, "開元二十年", 11, False, None, "庚午", "庚申", "十一月", "√", "√", "×", "×", "本月無庚寅、庚午；據《通鑒》卷二一三當為庚申"),
    (422, "籍田祀先農", 735, "開元二十三年", 1, False, None, "乙亥", None, "正月", "×", "√", "×", "×", ""),
    (422, "祀玄元廟", 743, "天寶二年", 3, False, None, "壬午", None, "三月", "?", "?", "?", "?", "本月無壬午"),
    (422, "祀九宮貴神", 744, "天寶三載", 12, False, None, "癸丑", "甲寅", "十月或正月", "×", "×", "×", "×", "原注：癸丑（甲寅）"),
    (422, "謁太清宮", 749, "天寶八載", 6, True, None, "丙寅", None, "七月", "×", "×", "×", "×", "閏六月"),
    (422, "謁太清宮", 754, "天寶十三載", 2, False, None, "癸酉", None, "二月", "×", "√", "√", "√", ""),
    (422, "饗太廟", 754, "天寶十三載", 2, False, None, "甲戌", None, "二月", "×", "√", "√", "√", ""),
    (422, "祀九宮貴神", 758, "乾元元年", 6, False, None, "乙酉", None, "六月", "?", "?", "?", "?", "本月無乙酉"),
    (422, "祭神農", 759, "乾元二年", 1, False, None, "己卯", None, "正月", "×", "√", "√", "√", ""),
    (422, "祀先蠶", 759, "乾元二年", 3, False, None, "己巳", None, "三月", "×", "√", "√", "×", ""),
    (422, "祀九宮貴神", 759, "乾元二年", 1, False, None, "戊寅", "丁丑", "正月", "×", "×", "×", "√", "原注：戊寅（丁丑）"),
    (422, "祈雨", 785, "貞元元年", 5, False, None, "癸卯", None, "五月", "√", "√", "×", "×", ""),
    (422, "謁太廟", 785, "貞元元年", 10, False, 10, "壬申", None, "十月", "×", "√", "√", "√", ""),
    (422, "復祀司命等", 786, "貞元二年", 2, False, None, "甲申", None, "二月", "×", "√", "×", "√", ""),
    (422, "祀五龍壇", 786, "貞元二年", 6, False, None, "己酉", None, "六月", "?", "?", "?", "?", "本月無己酉"),
    (423, "禱祀宗廟，遍祈山川", 827, "大和元年", 6, False, None, "乙卯", None, "六月", "×", "√", "√", "√", ""),
    (423, "祀九宮貴神", 828, "大和二年", 7, False, 18, "壬寅", None, "八月", "×", "×", "×", "×", ""),
    (423, "因旱祠禱", 839, "開成四年", 6, False, None, "戊辰", None, "六月", "×", "×", "√", "√", ""),
    (423, "祀九宮貴神", 842, "會昌二年", 1, False, 13, "戊申", None, "正月", "×", "√", "×", "√", ""),
    (423, "祭宗廟", 874, "乾符元年", 11, False, None, "庚寅", None, "十一月（冬至）", "×", "×", "×", "×", ""),
    (423, "謁太廟", 888, "文德元年", 2, False, None, "庚寅", None, "正月", "×", "×", "×", "×", ""),
    (423, "饗行廟", 897, "乾寧四年", 2, False, None, "己未", None, "二月", "×", "×", "√", "√", ""),
    (423, "享太廟", 900, "光化三年", 4, False, None, "辛未", None, "四月", "×", "×", "×", "√", ""),
    (423, "享太廟", 901, "天復元年", 4, False, None, "甲戌", None, "四月", "×", "√", "√", "√", ""),
    (423, "享太廟", 904, "天祐元年", 4, True, None, "甲辰", None, "四月", "×", "×", "×", "×", "閏四月"),
]

TABLE3 = {
    "正月": ["薦獻太清宮", "享太廟", "祀九宮貴神"],
    "二月": ["祭五龍壇", "祭馬祖", "開冰井、祭司寒", "祭東冰井、西冰井", "享文敬太子、惠昭太子廟"],
    "四月": ["薦獻太清宮", "享太廟", "雩祀昊天上帝於圜丘（祀前二日告太宗一室）"],
    "五月": ["祭先收", "享文敬太子、惠昭太子廟"],
    "七月": ["薦獻太清宮", "享太廟"],
    "八月": ["祭馬祖", "享文敬太子、惠昭太子廟"],
    "九月": ["大享明堂（享前二日告憲宗一室）"],
    "十月": ["薦獻太清宮", "享太廟", "祭神州地祇於北郊（祭前二日告高祖一室）"],
    "十一月": ["貢覺人謁先師", "祭馬步", "享文敬太子、惠昭太子廟"],
    "十二月": ["太清宮奏祥瑞", "藏冰、祭司寒、東冰井、西冰井（並用同日）"],
}

# 《唐会要》卷23按月总数（节录）：著定日期+至时卜日
TANG_MONTHLY = {
    "正月": {"total": 12, "fixed": 9, "select": 3},
    "二月": {"total": 10, "fixed": 4, "select": 6},
    "三月": {"total": 0, "fixed": 0, "select": 0, "note": "节录无三月条"},
    "四月": {"total": 10, "fixed": 7, "select": 3},
    "五月": {"total": 4, "fixed": 2, "select": 2},
    "六月": {"total": 4, "fixed": 4, "select": 0},
    "七月": {"total": 8, "fixed": 6, "select": 2},
    "八月": {"total": 8, "fixed": 6, "select": 2},
    "九月": {"total": 2, "fixed": 1, "select": 1},
    "十月": {"total": 10, "fixed": 7, "select": 3},
    "十一月": {"total": 6, "fixed": 3, "select": 3},
    "十二月": {"total": 6, "fixed": 3, "select": 3},
}


def audit_event(e):
    (page, event, year, era, month, leap, day_num, gz, gz_alt, xingming,
     a, b, c, d, note) = e
    rec = {
        "page": page, "event": event, "year": year, "era": era,
        "lunar_month": month, "leap": leap, "day_num": day_num,
        "claimed_gz": gz, "claimed_gz_alt": gz_alt,
        "xingming_month": xingming,
        "paper_matches": {"a": a, "b": b, "c": c, "d": d},
        "note": note,
    }
    # 1) 日号复算：只有日号存在且干支相符，才算“日号+干支”强核验
    by_day = None
    if day_num:
        info = lunar_day_info(year, month, day_num, leap)
        if info:
            ld, solar, jdn, gz_calc = info
            gz_match = gz_calc in (gz, gz_alt) if gz_alt else gz_calc == gz
            by_day = {
                "lunar_day": ld, "solar": solar, "jdn": jdn, "gz_calc": gz_calc,
                "gz_match": gz_match,
            }
    # 2) 月内按干支查找：只证明“存在相容日期”，不等于历史纪日已独立核实
    gz_search = []
    for cand in [gz] + ([gz_alt] if gz_alt else []):
        info = find_in_lunar_month(year, month, leap, cand)
        if info:
            ld, solar, jdn, gz_calc = info
            gz_search.append({
                "claimed_gz": cand, "lunar_day": ld, "solar": solar, "jdn": jdn,
            })
    rec["by_day_number"] = by_day
    rec["gz_search"] = gz_search
    if by_day:
        rec["date_status"] = "day_number_gz_match" if by_day["gz_match"] else "day_number_gz_conflict"
        rec["verification_level"] = "day_number+gz" if by_day["gz_match"] else "day_number_conflict"
    elif gz_search:
        rec["date_status"] = "gz_search_only"
        rec["verification_level"] = "month_search_only"
    else:
        rec["date_status"] = "gz_not_in_month"
        rec["verification_level"] = "unverified"
    # 3) d列分口径：主记载、异文、OR 分别报告
    d_primary = "√" if gz in SHENZAI_35 else "×"
    d_alt = ("√" if gz_alt in SHENZAI_35 else "×") if gz_alt else None
    d_or = "√" if (d_primary == "√" or d_alt == "√") else "×"
    rec["d_recalc"] = {
        "primary": d_primary, "alt": d_alt, "or": d_or, "paper": d,
        "paper_matches_primary": (d_primary == d) if d in ("√", "×") else None,
        "paper_matches_or": (d_or == d) if d in ("√", "×") else None,
        "from_day_number": ("√" if by_day["gz_calc"] in SHENZAI_35 else "×") if by_day else None,
    }
    # 4) 原始史源定位：论文表四为二手整理；逐条正史卷次待补，不伪造
    rec["source"] = {
        "secondary": f"吴羽表四 p.{page}；章群《唐代祠祭论稿》表（转引）",
        "primary": "待补（正史/会要卷次）",
        "source_status": "secondary_only_pending_primary",
        "paper_note": note,
    }
    return rec


ROWS = [audit_event(e) for e in EVENTS_RAW]

# 汇总
from collections import Counter
match_counts = {k: Counter(r["paper_matches"][k] for r in ROWS) for k in "abcd"}
status_counts = Counter(r["date_status"] for r in ROWS)
level_counts = Counter(r["verification_level"] for r in ROWS)
d_primary_agree = sum(1 for r in ROWS if r["d_recalc"]["paper_matches_primary"])
d_or_agree = sum(1 for r in ROWS if r["d_recalc"]["paper_matches_or"])
d_total = sum(1 for r in ROWS if r["d_recalc"]["paper"] in ("√", "×"))
day_number_conflicts = [
    {"section": r["page"], "event": r["event"], "year": r["year"],
     "month": r["lunar_month"], "day_num": r["day_num"],
     "claimed": r["claimed_gz"], "alt": r["claimed_gz_alt"],
     "day_number_gz": r["by_day_number"]["gz_calc"],
     "day_number_d": r["d_recalc"]["from_day_number"],
     "paper_d": r["d_recalc"]["paper"]}
    for r in ROWS if r["date_status"] == "day_number_gz_conflict"
]
gz_search_only = [r for r in ROWS if r["date_status"] == "gz_search_only"]

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "source": "吳羽《唐宋曆日祭祀吉日鋪注的變化與適用範圍》表三 p.420、表四 pp.421-423；"
                  "《唐會要》卷二三；《曆事明原》卷二/卷五所引三十五神在日。",
        "scope": "事件级日录 v0.1；复录论文匹配列，不把论文结果当作本项目新发现。",
        "warning": "sxtwl 的农历/公历换算不是唐代官历唯一真值；本表只作独立核验与异文登记。",
    },
    "tang_huiyao_counts": {
        "quote": "貞元十五年十二月一日太常卿齊抗等奏：每年大中小祀都七十祭；"
                 "舊制每歲大中小祀凡七十九祭，皆尅定日辰，著為祀典，其與本文相當則祭，更不卜日；"
                 "三十四祭准禮但言時月，不定日辰，太卜署至時擇日。",
        "total_old": 79,
        "fixed_by_date": 45,
        "select_day": 34,
        "monthly_counts": TANG_MONTHLY,
        "monthly_sum": {"total": 80, "fixed": 52, "select": 28},
        "count_discrepancy": "节录按月总数相加为80（固定52+择日28），与原文79（45+34）不一致：总数多1，固定多7，择日少6。说明‘79=45+34’是原句算术，但按月分列的分组/计数口径并未复现45/34；在未解决并列神位、‘等’类、同日祭和条数脱漏前，不能把45/34当作逐事件精确分母。",
        "note": "79−34=45；‘45’是差额，不是原文另有‘四十五祭’字样。論文所引齊抗奏又作‘都七十祭’，与‘七十九祭’不是同一次统计口径，须分开。",
    },
    "song_huiyao_counts": {
        "quote": "國朝凡大中小祠歲一百七……著禮令用日五十九……有時月而無日者四十八……司天監於季前預擇之，謂之畫日。",
        "total": 107, "fixed_days": 59, "select_day": 48,
    },
    "table3": TABLE3,
    "table3_note": "表三只有十个月有择日事项；缺三月、六月。不能把十二个月平均外推。",
    "rule_data_availability": {
        "a_大唐阴阳书": "论文只给‘60日中约40日为祭祀吉日’及部分举例；未给完整40日表，不能独立重算a列。",
        "b_敦煌历日": "论文称剔除误注后集中于43个干支；未给逐日集合，且采用‘出现过一次即合’的宽口径，不能独立重算b列。",
        "c_太平兴国三年": "论文未附完整神在日表，不能独立重算c列。",
        "d_历事明原": "论文完整抄录三十五神在日，可独立重算；本表d列47/47复现。",
    },
    "shenzai_35": SHENZAI_35,
    "events": ROWS,
    "summary": {
        "n_events": len(ROWS),
        "date_status": dict(status_counts),
        "verification_level": dict(level_counts),
        "day_number_conflicts": day_number_conflicts,
        "gz_search_only": len(gz_search_only),
        "paper_match_counts": {k: dict(v) for k, v in match_counts.items()},
        "d_recalc_primary_agree": {"ok": d_primary_agree, "n": d_total,
                                   "rate": round(d_primary_agree / d_total, 4) if d_total else None},
        "d_recalc_or_agree": {"ok": d_or_agree, "n": d_total,
                              "rate": round(d_or_agree / d_total, 4) if d_total else None},
    },
    "tang_huiyao_variant": {
        "derived_total": 79,
        "derived_fixed": 45,
        "derived_select": 34,
        "derivation": "79−34=45；45是差额回推，不是原文句。",
        "variant_45_witness": "识典古籍系统本出现‘四十五祭’字样；本阶段未取得影印本/中华点校本对照。",
        "status": "差额推导与异本文句分开登记；异本待影校，不合并为同一原文。",
    },
    "statistics_caveats": [
        "a/c/d 的二项检验只是探索性描述：假设事件相互独立、日期近似均匀，未控制固定礼制、月份、时代和规则适用范围。",
        "事件存在聚集：同次仪式、连续祭祀、同一皇帝行程会使样本非独立；不能按47条独立同分布计算p值。",
        "不能把‘不显著’解释为古人随机择日；也不能把低于均匀基线直接解释为有意回避某规则。",
        "a/b/c缺完整逐日吉日表；d虽可复现，但其命中率接近随机基线，不能证明采用。",
    ],
    "song_events": [
        {"year": 1050, "era": "皇祐二年", "month": 9, "day_gz": "辛亥",
         "note": "《续资治通鉴长编》卷一六八：诏以季秋辛亥大飨明堂；九月二十七。",
         "shenzai_35": "辛亥" in SHENZAI_35, "source": "吴羽 p.423-424 引"},
        {"year": 1182, "era": "淳熙九年", "month": 9, "day_gz": "辛巳",
         "note": "季秋大享明堂；非神在日。", "shenzai_35": "辛巳" in SHENZAI_35,
         "source": "吴羽 p.424 引"},
        {"year": 1188, "era": "淳熙十五年", "month": 9, "day_gz": "辛丑",
         "note": "季秋大享明堂；非神在日。", "shenzai_35": "辛丑" in SHENZAI_35,
         "source": "吴羽 p.424 引"},
    ],
    "song_assessment": "宋会要107=59+48内部自洽，画日决策链清楚；但目前可抽出的明堂/太庙实例仍少，尚不足以做A类定量研究。",
    "conclusions": [
        "《唐会要》的 79/45/34 关系是 79 总祭、34 择日、45 刻定；45 为差额回推，与异本‘四十五祭’句分开登记，待影校。但按月分列相加为80（固定52+择日28），与原句79/45/34不一致，说明分组口径未复现，不能把45/34当逐事件精确分母。",
        "论文表三只有十个月有择日事项（缺三、六月），不能按十二月平均分配。",
        "表四 51 条事件已逐条带页码、年号、月、日号、干支、星命月、异文与论文 a/b/c/d 匹配列；每条另记二手来源，正史卷次待补。",
        "日号复算与月内干支搜索已分开：只有‘日号+干支相符’才是强核验；月内找到干支只证明存在相容日期，不等于历史纪日已独立核实。",
        "d 列按主记载、异文、OR 三种口径分别报告；论文 d 列与 OR 口径一致，不能把 OR 命中当作主记载命中。",
        "a/b/c 缺原始日表，暂不能独立重算；二项检验仅作探索性描述，未控制事件聚集、礼制固定与时代差异。",
        "若干条目论文已注‘本月无某干支’；本次用 sxtwl 逐月查找可把这些条目单列，不与正常纪日混算。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=str)
    print("events", len(ROWS), "status", dict(status_counts), "levels", dict(level_counts))
    print("paper match counts", {k: dict(v) for k, v in match_counts.items()})
    print("d agree primary", d_primary_agree, "/", d_total, "OR", d_or_agree, "/", d_total)
    print("day-number conflicts", len(day_number_conflicts), "gz-search-only", len(gz_search_only))
    for r in ROWS[:8]:
        print(r["page"], r["event"], r["year"], r["lunar_month"], r["claimed_gz"],
              r["date_status"], r["d_recalc"]["or"], r["paper_matches"]["d"])
    print("wrote", OUT)
