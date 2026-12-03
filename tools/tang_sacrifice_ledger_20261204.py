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
    found = []
    if day_num:
        info = lunar_day_info(year, month, day_num, leap)
        if info:
            ld, solar, jdn, gz_calc = info
            rec["by_day_number"] = {
                "lunar_day": ld, "solar": solar, "jdn": jdn, "gz_calc": gz_calc,
                "gz_match": gz_calc in (gz, gz_alt) if gz_alt else gz_calc == gz,
            }
            found.append(gz_calc)
    # 月内按干支查找（可与日号互证）
    for cand in [gz] + ([gz_alt] if gz_alt else []):
        info = find_in_lunar_month(year, month, leap, cand)
        if info:
            ld, solar, jdn, gz_calc = info
            found.append({
                "claimed_gz": cand, "lunar_day": ld, "solar": solar, "jdn": jdn,
            })
    rec["gz_found"] = found
    if found:
        rec["date_status"] = "found"
    elif day_num and rec.get("by_day_number"):
        rec["date_status"] = "day_number_only"
    else:
        rec["date_status"] = "gz_not_in_month"
    # d 列独立重算：声明干支或其异文是否在三十五神在日
    gz_all = [g for g in (gz, gz_alt) if g]
    d_calc = "√" if any(g in SHENZAI_35 for g in gz_all) else "×"
    rec["d_recalc"] = d_calc
    rec["d_matches_paper"] = (d_calc == d) if d in ("√", "×") else None
    return rec


ROWS = [audit_event(e) for e in EVENTS_RAW]

# 汇总
from collections import Counter
match_counts = {k: Counter(r["paper_matches"][k] for r in ROWS) for k in "abcd"}
status_counts = Counter(r["date_status"] for r in ROWS)
d_agree = sum(1 for r in ROWS if r["d_matches_paper"])
d_total = sum(1 for r in ROWS if r["d_matches_paper"] is not None)
gz_found = sum(1 for r in ROWS if r["date_status"] == "found")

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
        "gz_found": gz_found,
        "paper_match_counts": {k: dict(v) for k, v in match_counts.items()},
        "d_recalc_agree": {"ok": d_agree, "n": d_total,
                           "rate": round(d_agree / d_total, 4) if d_total else None},
    },
    "conclusions": [
        "《唐会要》的 79/45/34 关系是 79 总祭、34 择日、45 刻定；45 为差额，不是另一处‘四十五祭’原文。",
        "论文表三只有十个月有择日事项（缺三、六月），不能按十二月平均分配。",
        "表四 51 条事件已逐条带页码、年号、月、日号、干支、星命月、异文与论文 a/b/c/d 匹配列。",
        "d 列可由《历事明原》三十五神在日独立重算；a/b/c 缺原始日表，暂不能独立重算。",
        "若干条目论文已注‘本月无某干支’；本次用 sxtwl 逐月查找可把这些条目单列，不与正常纪日混算。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=str)
    print("events", len(ROWS), "status", dict(status_counts))
    print("paper match counts", {k: dict(v) for k, v in match_counts.items()})
    print("d recalc agree", d_agree, "/", d_total)
    for r in ROWS[:8]:
        print(r["page"], r["event"], r["year"], r["lunar_month"], r["claimed_gz"],
              r["date_status"], r["d_recalc"], r["paper_matches"]["d"])
    print("wrote", OUT)
