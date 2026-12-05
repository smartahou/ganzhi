# -*- coding: utf-8 -*-
"""择日裁决程序 v0.1：协纪五类事项 + 吉神解凶/专忌 · 2026-12-05

不是“吉凶评分”。输入为真实日期、节气月、日干支；输出为五类事项在三个规则版本下的
“可/不可”判定，并给出触发的宜神/忌神。规则来源：
  - 《钦定协纪辨方书》卷11“用事”各事项宜/忌神煞表；
  - 卷10“宜忌”德神解凶、专忌条文（天德/月德/天德合/月德合/天赦/天愿能解诸凶；
    往亡、八专、四忌四穷、土府/土符/地囊/归忌/血忌与德合并犹忌）；
  - 吴羽表二（月煞等月令神煞表）。

实现是“部分模型”：只纳入可稳定生成、且有明文的神煞；未纳入项在 omissions 中列出。
三个版本：
  strict：任一忌神即拒；有宜神才可。
  dejie ：德神可解“可解忌”（月建/月煞/月害/月厌/四废/五墓）；月破/往亡/八专/土府/土符/地囊为专忌。
  zhuanji：只拒专忌，不要求宜神（最宽）。

输出：research/zeri_adjudicator_20261205.json
"""
import json
import os
import sxtwl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "zeri_adjudicator_20261205.json")
CORPUS = os.path.join(ROOT, "research", "tang_song_zeri_corpus_20261205.json")

B = list("子丑寅卯辰巳午未申酉戌亥")
G = list("甲乙丙丁戊己庚辛壬癸")
ZHI_WX = {"寅": "木", "卯": "木", "巳": "火", "午": "火", "申": "金", "酉": "金",
          "亥": "水", "子": "水", "辰": "土", "戌": "土", "丑": "土", "未": "土"}
GAN_WX = {"甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土", "己": "土",
          "庚": "金", "辛": "金", "壬": "水", "癸": "水"}
GAN_YANG = {"甲": 1, "乙": 0, "丙": 1, "丁": 0, "戊": 1, "己": 0, "庚": 1, "辛": 0, "壬": 1, "癸": 0}
JIANCHU = ["建", "除", "满", "平", "定", "执", "破", "危", "成", "收", "开", "闭"]

# 月煞表（吴羽表二，正月..十二月）
YUESHA = list("丑戌未辰丑戌未辰丑戌未辰")
# 月厌：正月戌逆行
YUEYAN = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0, 11]
# 六害
LIUHAI = {"子": "未", "丑": "午", "寅": "巳", "卯": "辰", "辰": "卯", "巳": "寅",
          "午": "丑", "未": "子", "申": "亥", "酉": "戌", "戌": "酉", "亥": "申"}
# 往亡（正月..十二月）
WANGWANG = ["寅", "巳", "申", "亥", "卯", "午", "酉", "子", "辰", "未", "戌", "丑"]
# 四废：季 -> (干,支) 对
SIFEI = {0: {("庚", "申"), ("辛", "酉")}, 1: {("壬", "子"), ("癸", "亥")},
         2: {("甲", "寅"), ("乙", "卯")}, 3: {("丙", "午"), ("丁", "巳")}}
# 五墓：季 -> 干支
WUMU = {0: "乙未", 1: "丙戌", 2: "辛丑", 3: "壬辰"}
# 天德（月支->干或支）
TIANDE = {"寅": "丁", "卯": "申", "辰": "壬", "巳": "辛", "午": "亥", "未": "甲",
          "申": "癸", "酉": "寅", "戌": "丙", "亥": "乙", "子": "巳", "丑": "庚"}
YUEDE = {"寅": "丙", "午": "丙", "戌": "丙", "申": "壬", "子": "壬", "辰": "壬",
         "亥": "甲", "卯": "甲", "未": "甲", "巳": "庚", "酉": "庚", "丑": "庚"}
HE5 = {"甲": "己", "己": "甲", "乙": "庚", "庚": "乙", "丙": "辛", "辛": "丙",
       "丁": "壬", "壬": "丁", "戊": "癸", "癸": "戊"}
TIANSHE = {"春": "戊寅", "夏": "甲午", "秋": "戊申", "冬": "甲子"}
TIANYUAN = {1: "乙亥", 2: "甲戌", 3: "乙酉", 4: "丙申", 5: "丁未", 6: "戊午",
            7: "己巳", 8: "庚辰", 9: "辛卯", 10: "壬寅", 11: "癸丑", 12: "甲子"}
YUEEN = ["丙", "丁", "庚", "己", "戊", "辛", "壬", "癸", "庚", "乙", "甲", "辛"]
SIXIANG = [set("丙丁"), set("戊己"), set("庚辛"), set("壬癸"), set("甲乙"), set("丙丁"),
           set("戊己"), set("庚辛"), set("壬癸"), set("甲乙"), set("丙丁"), set("戊己")]
# 顺序须与月支索引 mod 4 对齐：0=申子辰,1=巳酉丑,2=寅午戌,3=亥卯未
SANHE = [{"申", "子", "辰"}, {"巳", "酉", "丑"}, {"寅", "午", "戌"}, {"亥", "卯", "未"}]
LIUHE = {"子": "丑", "丑": "子", "寅": "亥", "亥": "寅", "卯": "戌", "戌": "卯",
         "辰": "酉", "酉": "辰", "巳": "申", "申": "巳", "午": "未", "未": "午"}
TIANXI = {"春": "戌", "夏": "丑", "秋": "辰", "冬": "未"}
MUCHANG = {"春": set("亥子"), "夏": set("寅卯"), "秋": set("巳午"), "冬": set("申酉")}


def jdn(y, m, d):
    if (y, m, d) >= (1582, 10, 15):
        a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
        return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045
    a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - 32083


TERM_NAME = {0: "冬至", 1: "小寒", 2: "大寒", 3: "立春", 4: "雨水", 5: "惊蛰",
             6: "春分", 7: "清明", 8: "谷雨", 9: "立夏", 10: "小满", 11: "芒种",
             12: "夏至", 13: "小暑", 14: "大暑", 15: "立秋", 16: "处暑", 17: "白露",
             18: "秋分", 19: "寒露", 20: "霜降", 21: "立冬", 22: "小雪", 23: "大雪"}
JIE_BRANCH = {3: 2, 5: 3, 7: 4, 9: 5, 11: 6, 13: 7, 15: 8, 17: 9, 19: 10, 21: 11, 23: 0, 1: 1}


def terms(year):
    out = []
    for y in (year - 1, year, year + 1):
        for x in sxtwl.getJieQiByYear(y):
            if x.jqIndex not in JIE_BRANCH:
                continue
            dd = sxtwl.JD2DD(x.jd)
            out.append((jdn(int(dd.Y), int(dd.M), int(dd.D)), JIE_BRANCH[x.jqIndex], TERM_NAME[x.jqIndex]))
    return sorted(set(out))


def month_branch(y, m, d):
    j = jdn(y, m, d)
    prev = None
    for rec in terms(y):
        if rec[0] <= j:
            prev = rec
        else:
            break
    return prev[1] if prev else None


def season_index(mb):
    # 春=寅卯辰(2,3,4), 夏=5,6,7, 秋=8,9,10, 冬=11,0,1
    if mb in (2, 3, 4): return 0
    if mb in (5, 6, 7): return 1
    if mb in (8, 9, 10): return 2
    return 3


def day_gz(y, m, d):
    x = sxtwl.fromSolar(y, m, d).getDayGZ()
    return G[x.tg] + B[x.dz]


def shensha(y, m, d):
    """返回 (节气月支索引, 建除名, 神煞集合)。"""
    mb = month_branch(y, m, d)
    gz = day_gz(y, m, d)
    g, z = gz[0], gz[1]
    zi = B.index(z); mi = B.index(B[mb])
    jc = JIANCHU[(zi - mi) % 12]
    ss = set()
    ss.add(jc)
    if z == B[mb]:
        ss.add("月建")
    if zi == (mi + 6) % 12:
        ss.add("月破")
    if z == YUESHA[mi]:
        ss.add("月煞")
    if z == LIUHAI[B[mb]]:
        ss.add("月害")
    if z == B[YUEYAN[mi]]:
        ss.add("月厌")
    if z == WANGWANG[mi]:
        ss.add("往亡")
    si = season_index(mb)
    if (g, z) in SIFEI[si]:
        ss.add("四废")
    if gz == WUMU[si]:
        ss.add("五墓")
    if g == TIANDE[B[mb]] or z == TIANDE[B[mb]]:
        ss.add("天德")
    if g == YUEDE[B[mb]]:
        ss.add("月德")
    if g == HE5[YUEDE[B[mb]]]:
        ss.add("月德合")
    season = "春夏秋冬"[si]
    if gz == TIANSHE[season]:
        ss.add("天赦")
    if gz == TIANYUAN[mi + 1]:
        ss.add("天愿")
    if g == YUEEN[mi]:
        ss.add("月恩")
    if g in SIXIANG[mi]:
        ss.add("四相")
    if z in SANHE[mi % 4]:
        ss.add("三合")
    if z == LIUHE[B[mb]]:
        ss.add("六合")
    if z == TIANXI[season]:
        ss.add("天喜")
    if g in MUCHANG[season]:
        ss.add("母仓")
    if gz == month_gan_for_branch(mb) + z:
        ss.add("复日")
    return mb, jc, ss


def month_gan_for_branch(mb):
    # 月建同五行同阴阳之干（复日）
    wx = ZHI_WX[B[mb]]
    yang = (mb % 2 == 0)
    for g in G:
        if GAN_WX[g] == wx and bool(GAN_YANG[g]) == yang:
            return g
    return "甲"


# 五类事项：宜/忌（卷11的简化子集；未纳入项见 omissions）
CATS = {
    "祭祀": {
        "yi": {"天德", "月德", "月德合", "天赦", "天愿", "月恩", "四相", "开", "成", "除"},
        "ji": {"月建", "月破", "平", "收", "月煞", "月害", "月厌", "四废"},
        "unneutral": {"月破"},
    },
    "嫁娶": {
        "yi": {"天德", "月德", "月德合", "天赦", "天愿", "三合", "六合", "天喜"},
        "ji": {"月破", "平", "收", "闭", "月煞", "月害", "月厌", "往亡", "四废", "五墓"},
        "unneutral": {"月破", "往亡", "五墓"},
    },
    "修造动土": {
        "yi": {"天德", "月德", "月德合", "天赦", "天愿", "月恩", "四相", "三合", "开", "成"},
        "ji": {"月建", "月破", "平", "收", "闭", "月煞", "月害", "月厌", "四废", "五墓"},
        "unneutral": {"月破"},
    },
    "出行": {
        "yi": {"天德", "月德", "月德合", "天赦", "天愿", "开", "建"},
        "ji": {"月破", "平", "收", "闭", "月煞", "月害", "月厌", "往亡", "四废", "五墓"},
        "unneutral": {"月破", "往亡"},
    },
    "安葬": {
        "yi": {"天德", "月德", "月德合", "天赦", "天愿", "六合"},
        "ji": {"月建", "月破", "平", "收", "月煞", "月害", "月厌", "四废", "五墓", "复日"},
        "unneutral": {"月破", "复日"},
    },
}

OMISSIONS = [
    "天德合、时德、王日、守日、相日、民日、临日、驿马、天马、天仓、五富、不将、鸣吠、鸣吠对、厌对、大时、天吏、九空、五离、八专、土府、土符、地囊、土王用事后、血忌、归忌等未纳入。",
    "月破是否可被德神化解，卷10未逐条明文；本模型按专忌处理，并另给严格版对照。",
    "宜神“有任一即可”是部分模型的操作化，不等于协纪完整铺注；结果只用于版本比较与翻转率，不作现实吉凶预测。",
]


def verdict(day_ss, cat, version):
    c = CATS[cat]
    ji = set(c["ji"]) & set(day_ss)
    yi = set(c["yi"]) & set(day_ss)
    if version == "strict":
        ok = (not ji) and bool(yi)
        reason = {"ji": sorted(ji), "yi": sorted(yi)}
    elif version == "dejie":
        # 德神可解“可解忌”；专忌仍拒；德神可替代宜神
        de = bool({"天德", "月德", "月德合", "天赦", "天愿"} & set(day_ss))
        hard = ji & set(c["unneutral"])
        soft = ji - hard
        if hard:
            ok = False
        elif soft and not de:
            ok = False
        else:
            ok = bool(yi) or (de and not hard)
        reason = {"ji": sorted(ji), "yi": sorted(yi), "de": de, "hard": sorted(hard), "soft": sorted(soft)}
    elif version == "dejie_yi":
        # 只检验“德神解凶”，仍要求有宜神（与 strict 的宜神门槛相同）
        de = bool({"天德", "月德", "月德合", "天赦", "天愿"} & set(day_ss))
        hard = ji & set(c["unneutral"])
        soft = ji - hard
        ok = bool(yi) and (not hard) and (not soft or de)
        reason = {"ji": sorted(ji), "yi": sorted(yi), "de": de, "hard": sorted(hard), "soft": sorted(soft)}
    else:  # zhuanji
        hard = ji & set(c["unneutral"])
        ok = not hard
        reason = {"ji": sorted(ji), "hard": sorted(hard), "yi": sorted(yi)}
    return ok, reason


# ---- 2024 全枚举 ----
days = []
for m in range(1, 13):
    for d in range(1, 32):
        try:
            x = sxtwl.fromSolar(2024, m, d)
        except Exception:
            continue
        if int(x.getSolarMonth()) != m or int(x.getSolarDay()) != d:
            continue
        mb, jc, ss = shensha(2024, m, d)
        rec = {"date": [2024, m, d], "gz": day_gz(2024, m, d), "month_branch": B[mb],
               "jianchu": jc, "shensha": sorted(ss), "verdicts": {}}
        for cat in CATS:
            rec["verdicts"][cat] = {v: verdict(ss, cat, v)[0] for v in ("strict", "dejie_yi", "dejie", "zhuanji")}
        days.append(rec)

# 同日不同事项翻转
flip = {}
for v in ("strict", "dejie_yi", "dejie", "zhuanji"):
    pats = {}
    for r in days:
        p = tuple(r["verdicts"][c][v] for c in CATS)
        pats[p] = pats.get(p, 0) + 1
    flip[v] = {"n": len(days), "patterns": len(pats),
               "all_same": sum(n for p, n in pats.items() if len(set(p)) == 1),
               "mixed": sum(n for p, n in pats.items() if len(set(p)) > 1),
               "top": sorted(({"pattern": dict(zip(CATS, p)), "n": n} for p, n in pats.items()),
                             key=lambda x: -x["n"])[:6]}

# 版本差异
ver_diff = {}
for a, b in (("strict", "dejie_yi"), ("strict", "dejie"), ("dejie", "zhuanji"), ("strict", "zhuanji")):
    cnt = 0
    for r in days:
        if any(r["verdicts"][c][a] != r["verdicts"][c][b] for c in CATS):
            cnt += 1
    ver_diff[f"{a}_vs_{b}"] = {"days": cnt, "rate": round(cnt / len(days), 4)}

# 事项集合 Jaccard（同日不同事项的分离度）
jacc = {}
for v in ("strict", "dejie_yi", "dejie", "zhuanji"):
    sets = {c: {tuple(r["date"]) for r in days if r["verdicts"][c][v]} for c in CATS}
    pairs = {}
    cs = list(CATS)
    for i in range(len(cs)):
        for j in range(i + 1, len(cs)):
            a, b = cs[i], cs[j]
            u = len(sets[a] | sets[b]); inter = len(sets[a] & sets[b])
            pairs[f"{a}|{b}"] = round(inter / u, 3) if u else None
    jacc[v] = {"pairwise": pairs,
               "mean": round(sum(x for x in pairs.values() if x is not None) / len(pairs), 3)}

# 明堂三例：用协纪祭祀模型检验
corpus = {}
if os.path.exists(CORPUS):
    corpus = json.load(open(CORPUS, encoding="utf-8"))
mt = []
for e in corpus.get("song_events", []):
    if "明堂" not in e.get("event", ""):
        continue
    y = e["year"]; lm = e["lunar_month"]; ld = e["lunar_day"]
    x = sxtwl.fromLunar(y, lm, ld, e.get("leap", False))
    sy, sm, sd = int(x.getSolarYear()), int(x.getSolarMonth()), int(x.getSolarDay())
    mb, jc, ss = shensha(sy, sm, sd)
    mt.append({"id": e["id"], "gz": e.get("claimed_gz"), "date": [sy, sm, sd],
               "month_branch": B[mb], "jianchu": jc, "shensha": sorted(ss),
               "mingtang_ritual": str(e.get("claimed_gz", "")).startswith("辛"),
               "verdicts": {c: {v: verdict(ss, c, v)[0] for v in ("strict", "dejie_yi", "dejie", "zhuanji")} for c in CATS}})

# 宋代事件：协纪祭祀模型 vs 神在日
hist = []
for e in corpus.get("song_events", []):
    if e.get("kind") == "cancelled":
        continue
    y = e["year"]; lm = e["lunar_month"]; ld = e["lunar_day"]
    try:
        x = sxtwl.fromLunar(y, lm, ld, e.get("leap", False))
    except Exception:
        continue
    sy, sm, sd = int(x.getSolarYear()), int(x.getSolarMonth()), int(x.getSolarDay())
    mb, jc, ss = shensha(sy, sm, sd)
    v = {ver: verdict(ss, "祭祀", ver)[0] for ver in ("strict", "dejie_yi", "dejie", "zhuanji")}
    hist.append({"id": e["id"], "year": y, "gz": e.get("claimed_gz"),
                 "shenzai_b": e.get("shenzai_b_calc"), "jianchu": jc,
                 "shensha": sorted(ss), "verdicts": v})

payload = {
    "meta": {
        "date": "2026-12-05",
        "scope": "协纪五类事项部分裁决模型；2024全枚举 + 明堂3例 + 宋60例（祭祀）交叉检验。",
        "sources": ["《钦定协纪辨方书》卷10宜忌、卷11用事", "吴羽表二月令神煞", "35神在日（《历事明原》）"],
        "omissions": OMISSIONS,
        "warning": "不作现实吉凶预测；结果为规则版本比较与翻转率，不是择日建议。",
    },
    "categories": {k: {"yi": sorted(v["yi"]), "ji": sorted(v["ji"]), "unneutral": sorted(v["unneutral"])} for k, v in CATS.items()},
    "days_2024": days,
    "same_day_flip": flip,
    "version_difference": ver_diff,
    "category_jaccard": jacc,
    "mingtang": mt,
    "song_hist": hist,
    "song_hist_summary": {
        "n": len(hist),
        "shenzai_b": sum(1 for x in hist if x["shenzai_b"]),
        "strict_pass": sum(1 for x in hist if x["verdicts"]["strict"]),
        "dejie_yi_pass": sum(1 for x in hist if x["verdicts"]["dejie_yi"]),
        "dejie_pass": sum(1 for x in hist if x["verdicts"]["dejie"]),
        "zhuanji_pass": sum(1 for x in hist if x["verdicts"]["zhuanji"]),
    },
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1, default=str)

print("days", len(days))
for v in ("strict", "dejie_yi", "dejie", "zhuanji"):
    print(v, "patterns", flip[v]["patterns"], "mixed days", flip[v]["mixed"], "/", flip[v]["n"])
print("version diff", ver_diff)
print("mingtang")
for x in mt:
    print(" ", x["id"], x["date"], x["gz"], x["shensha"])
    for c in CATS:
        print("    ", c, x["verdicts"][c])
print("song hist", payload["song_hist_summary"])
print("wrote", OUT)
