# -*- coding: utf-8 -*-
"""
宋代择日专题数据 v0.1 · 2026-12-05

来源：吴羽论文表五（pp.424-428）及正文；《宋会要辑稿》《宋史》《续资治通鉴长编》。
重点：明堂“九月辛日”的可行集；原定日/改期日/权停；神在日(a/b)与主凶神煞。

输出：research/song_sacrifice_events_20261205.json
"""

import json
import os
import sxtwl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "song_sacrifice_events_20261205.json")

STEMS = list("甲乙丙丁戊己庚辛壬癸")
BRANCHES = list("子丑寅卯辰巳午未申酉戌亥")
SHENZAI_35 = [
    "甲子", "乙丑", "丁卯", "戊辰", "辛未", "壬申", "癸酉", "甲戌", "丁丑", "己卯",
    "庚辰", "壬午", "甲申", "乙酉", "丙戌", "丁亥", "己丑", "辛卯", "甲午", "乙未",
    "丙申", "丁酉", "乙巳", "丙午", "丁未", "戊申", "己酉", "庚戌", "乙卯", "丙辰",
    "丁巳", "戊午", "己未", "辛酉", "癸亥",
]


def gz(day):
    g = day.getDayGZ()
    return STEMS[g.tg] + BRANCHES[g.dz]


def jdn(y, m, d):
    a = (14 - m) // 12
    y2 = y + 4800 - a
    m2 = m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - y2 // 100 + y2 // 400 - 32045


def month_days(year, month, leap=False):
    out = []
    for d in range(1, 31):
        try:
            day = sxtwl.fromLunar(year, month, d, leap)
        except Exception:
            continue
        if int(day.getLunarMonth()) != month:
            continue
        sy, sm, sd = int(day.getSolarYear()), int(day.getSolarMonth()), int(day.getSolarDay())
        out.append({"lunar_day": d, "gz": gz(day), "solar": [sy, sm, sd],
                    "jdn": jdn(sy, sm, sd),
                    "shenzai_b": gz(day) in SHENZAI_35})
    return out


def find_day(year, month, gz_text, leap=False):
    for r in month_days(year, month, leap):
        if r["gz"] == gz_text:
            return r
    return None


# 表五关键事件（页码/星命月/a/b/黄黑道/主凶神煞均按论文）
EVENTS = [
    {
        "id": "SONG-1006-ZHENG",
        "year": 1006, "era": "景德三年", "month": 1, "leap": False,
        "event": "正月孟享",
        "planned_gz": "乙卯", "planned_day": 12,
        "actual_gz": "辛酉", "actual_day": 18,
        "cancelled": False, "reason": "先选十二日乙卯，后改十八日辛酉；原因史未明",
        "ritual": "孟享太庙；月内择日",
        "source": "《宋会要辑稿》礼17之30；吴羽表五 p.424",
        "paper_a": "√", "paper_b": "√", "huanghei": "黑道",
        "main_shensha": "乙卯重折、辛酉征冲",
        "reliability": "具体日期与干支明载",
    },
    {
        "id": "SONG-1007-QI",
        "year": 1007, "era": "景德四年", "month": 7, "leap": False,
        "event": "孟秋飨太庙",
        "planned_gz": "辛未", "planned_day": 9,
        "actual_gz": None, "actual_day": None,
        "cancelled": True, "reason": "因故权停；原因史未明",
        "ritual": "孟秋飨太庙；月内择日",
        "source": "《宋会要辑稿》礼17之30-31；吴羽表五 p.425",
        "paper_a": "×", "paper_b": "√", "huanghei": "黄道",
        "main_shensha": "月煞",
        "reliability": "原定日期明载，实际未行",
    },
    {
        "id": "SONG-1050-MT",
        "year": 1050, "era": "皇祐二年", "month": 9, "leap": False,
        "event": "季秋大享明堂",
        "planned_gz": None, "planned_day": None,
        "actual_gz": "辛亥", "actual_day": 27,
        "cancelled": False, "reason": "礼官议郊用辛；通礼祠明堂亦用辛；司天择日得辛亥",
        "ritual": "九月辛日",
        "source": "《续资治通鉴长编》卷一六八；吴羽 p.423-424",
        "paper_a": "×", "paper_b": "×", "huanghei": None,
        "main_shensha": "非神在日",
        "reliability": "诏书与日期明载；九月二十七",
    },
    {
        "id": "SONG-1182-MT",
        "year": 1182, "era": "淳熙九年", "month": 9, "leap": False,
        "event": "季秋大享明堂",
        "planned_gz": None, "planned_day": None,
        "actual_gz": "辛巳", "actual_day": None,
        "cancelled": False, "reason": "九月辛日择吉；非神在日",
        "ritual": "九月辛日",
        "source": "《宋史》卷三五《孝宗》；吴羽 p.424",
        "paper_a": "×", "paper_b": "×", "huanghei": None,
        "main_shensha": "非神在日",
        "reliability": "干支明载，日号未载",
    },
    {
        "id": "SONG-1188-MT",
        "year": 1188, "era": "淳熙十五年", "month": 9, "leap": False,
        "event": "季秋大享明堂",
        "planned_gz": None, "planned_day": None,
        "actual_gz": "辛丑", "actual_day": None,
        "cancelled": False, "reason": "九月辛日择吉；非神在日",
        "ritual": "九月辛日",
        "source": "《宋史》卷三五《孝宗》；吴羽 p.424",
        "paper_a": "×", "paper_b": "×", "huanghei": None,
        "main_shensha": "非神在日",
        "reliability": "干支明载，日号未载",
    },
    {
        "id": "SONG-1188-04",
        "year": 1188, "era": "淳熙十五年", "month": 4, "leap": False,
        "event": "孟夏荐飨太庙、别庙",
        "planned_gz": "壬辰", "planned_day": 26,
        "actual_gz": None, "actual_day": None,
        "cancelled": True, "reason": "拟四月二十六日壬辰，因故权停；原因史未明",
        "ritual": "孟夏荐飨；月内择日",
        "source": "《宋会要辑稿》礼17之41；吴羽表五 p.428",
        "paper_a": "×", "paper_b": "×", "huanghei": "黄道",
        "main_shensha": "月煞、毁败",
        "reliability": "拟日明载，实际未行",
    },
    {
        "id": "SONG-1189-04",
        "year": 1189, "era": "淳熙十六年", "month": 4, "leap": False,
        "event": "有事于太庙",
        "planned_gz": None, "planned_day": None,
        "actual_gz": "丙寅", "actual_day": 6,
        "cancelled": False, "reason": "实际行礼",
        "ritual": "孟夏荐飨；月内择日",
        "source": "《宋史》卷三六《光宗》；吴羽表五 p.428",
        "paper_a": "×", "paper_b": "×", "huanghei": "黄道",
        "main_shensha": "血忌",
        "reliability": "日期干支明载",
    },
    {
        "id": "SONG-1194-12",
        "year": 1194, "era": "绍熙五年", "month": 12, "leap": False,
        "event": "祔孝宗神主于太庙",
        "planned_gz": None, "planned_day": None,
        "actual_gz": "甲戌", "actual_day": 18,
        "cancelled": False, "reason": "祔庙行礼",
        "ritual": "祔庙；月内择日",
        "source": "《宋史》卷三五《孝宗》；吴羽表五 p.428",
        "paper_a": "√", "paper_b": "√", "huanghei": "黄道",
        "main_shensha": "受死",
        "reliability": "日期干支明载",
    },
]

# 明堂可行集：九月全部辛日
for e in EVENTS:
    if e["event"] == "季秋大享明堂":
        days = month_days(e["year"], e["month"], e["leap"])
        xin = [d for d in days if d["gz"].startswith("辛")]
        e["feasible_set"] = xin
        e["feasible_n"] = len(xin)
        e["actual_in_feasible"] = any(d["gz"] == e["actual_gz"] for d in xin)
        e["actual_day_calc"] = next((d["lunar_day"] for d in xin if d["gz"] == e["actual_gz"]), None)
        sz = [d["gz"] for d in xin if d["shenzai_b"]]
        e["feasible_shenzai_b"] = sz
        e["feasible_shenzai_b_n"] = len(sz)
        e["actual_shenzai_b"] = e["actual_gz"] in SHENZAI_35
        e["shenzai_rule_would_pick"] = sz[0] if sz else None
        e["actual_contradicts_shenzai"] = (not e["actual_shenzai_b"]) and bool(sz)
    else:
        e["feasible_set"] = None
        e["feasible_n"] = None
        e["actual_in_feasible"] = None

# 原定/实际日的单日核验（有干支者）
for e in EVENTS:
    checks = {}
    for key, gz_text in (("planned", e["planned_gz"]), ("actual", e["actual_gz"])):
        if not gz_text:
            continue
        r = find_day(e["year"], e["month"], gz_text, e["leap"])
        checks[key] = r
    e["day_checks"] = checks

PAYLOAD = {
    "meta": {
        "date": "2026-12-05",
        "source": "吴羽论文表五 pp.424-428；《宋会要辑稿》《宋史》《续资治通鉴长编》。",
        "scope": "宋代择日专题 v0.1；明堂九月辛日可行集；原定/改期/权停；神在日与主凶神煞。",
        "warning": "表五的 a/b 为论文判定；a（太平兴国三年）日表未取得，不能独立重算；b 可用35神在日复核。",
    },
    "events": EVENTS,
    "summary": {
        "n": len(EVENTS),
        "mingtang": [e["id"] for e in EVENTS if e["event"] == "季秋大享明堂"],
        "cancelled": [e["id"] for e in EVENTS if e["cancelled"]],
    },
    "conclusions": [
        "明堂礼制要求‘九月辛日’，可行集应只枚举九月辛日，而不是整月所有日期。",
        "1050九月辛日可行集=辛卯7、辛丑17、辛亥27；实际选辛亥27。1182可行集=辛未3、辛巳13、辛卯23；实际选辛巳13。1188可行集=辛丑8、辛亥18、辛酉28；实际选辛丑8。三例实际日均在可行集内。",
        "三例可行集都含至少一个《历事明原》35神在日：1050有辛卯、1182有辛未/辛卯、1188有辛酉；但实际都选了非神在日（辛亥/辛巳/辛丑）。这是事件级规则排除：神在日不是明堂画日的决定规则。",
        "1006正月孟享先选乙卯、后改辛酉；两日a/b均为神在日，且各有凶煞（重折/征冲），改期不能由神在日解释。",
        "1007七月原定辛未为b神在、a非神在，因故权停；原因史未明，不能反推规则。",
        "原定日与改期日可能同时满足神在规则；改期本身不证明某神煞发挥作用。",
        "表五多数条目只有实际日，没有原定日/可行集；目前只有明堂三例与两条权停适合事件级规则排除。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=str)
    for e in EVENTS:
        if e["event"] == "季秋大享明堂":
            print(e["id"], "feasible", e["feasible_n"], [d["gz"] + str(d["lunar_day"]) for d in e["feasible_set"]],
                  "actual", e["actual_gz"], e["actual_day_calc"], e["actual_in_feasible"])
    print("wrote", OUT)
