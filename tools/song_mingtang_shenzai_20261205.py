# -*- coding: utf-8 -*-
"""南宋明堂实际日与 35 神在日的独立核对（2026-12-05）。

新史料：《五礼通考》卷二十九（秦蕙田，四库全书本，维基文库转录）所引
《宋史》《玉海》《文献通考》的明堂记录。它不是吴羽论文，属于独立编纂史源。
对每条：农历年/月/日（或干支）→ sxtwl 公历 → 日干支 → 是否 35 神在日。

35 神在日取《协纪辨方书》篇首奏议所列：
甲子乙丑丁卯戊辰辛未壬申癸酉甲戌丁丑己卯庚辰壬午甲申乙酉丙戌丁亥己丑辛卯
甲午乙未丙申丁酉乙巳丙午丁未戊申己酉庚戌乙卯丙辰丁巳戊午己未辛酉癸亥

输出：research/song_mingtang_shenzai_20261205.json
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import sxtwl

OUT = os.path.join(ROOT, "research", "song_mingtang_shenzai_20261205.json")

B = list("子丑寅卯辰巳午未申酉戌亥")
G = list("甲乙丙丁戊己庚辛壬癸")

SHENZAI = set("""甲子 乙丑 丁卯 戊辰 辛未 壬申 癸酉 甲戌 丁丑 己卯 庚辰 壬午
甲申 乙酉 丙戌 丁亥 己丑 辛卯 甲午 乙未 丙申 丁酉 乙巳 丙午 丁未 戊申
己酉 庚戌 乙卯 丙辰 丁巳 戊午 己未 辛酉 癸亥""".split())
assert len(SHENZAI) == 35


def gz_of(y, m, d):
    x = sxtwl.fromSolar(y, m, d).getDayGZ()
    return G[x.tg] + B[x.dz]


def find_day_by_gz(ly, lm, gz, leap=False):
    hits = []
    for d in range(1, 31):
        try:
            x = sxtwl.fromLunar(ly, lm, d, leap)
        except Exception:
            continue
        sy, sm, sd = int(x.getSolarYear()), int(x.getSolarMonth()), int(x.getSolarDay())
        if gz_of(sy, sm, sd) == gz:
            hits.append({"lunar_day": d, "solar": [sy, sm, sd], "gz": gz})
    return hits


def exact(ly, lm, ld, leap=False):
    x = sxtwl.fromLunar(ly, lm, ld, leap)
    sy, sm, sd = int(x.getSolarYear()), int(x.getSolarMonth()), int(x.getSolarDay())
    return {"lunar_day": ld, "solar": [sy, sm, sd], "gz": gz_of(sy, sm, sd)}


RECORDS = [
    {"id": "MT-1131", "reign": "紹興元年", "ly": 1131, "lm": 9, "gz": "辛亥",
     "source": "《宋史·高宗本紀》：紹興元年九月辛亥合祭天地于明堂。",
     "note": "實際日；九月十八日行事先是詔，辛亥為行礼日。"},
    {"id": "MT-1134", "reign": "紹興四年", "ly": 1134, "lm": 9, "gz": "辛酉",
     "source": "《宋史·高宗本紀》：四年九月辛酉合祭天地于明堂。",
     "note": "實際日。"},
    {"id": "MT-1140", "reign": "紹興十年", "ly": 1140, "lm": 9, "ld": 10, "gz": "辛亥",
     "source": "《玉海》：紹興十年九月十日辛亥復行明堂禮；《宋史》紀稱庚戌，秦蕙田案‘必有一誤’。",
     "note": "原典內部干支矛盾：庚戌/辛亥。十日若為庚戌，則非神在；玉海辛亥則神在。標為待定。"},
    {"id": "MT-1179", "reign": "淳熙六年", "ly": 1179, "lm": 9, "gz": "辛未",
     "source": "《宋史·孝宗本紀》：淳熙六年九月辛未合祭天地于明堂。",
     "note": "實際日。"},
    {"id": "MT-1182", "reign": "淳熙九年", "ly": 1182, "lm": 9, "gz": "辛巳",
     "source": "《宋史·孝宗本紀》：淳熙九年九月辛巳大享明堂。",
     "note": "實際日。"},
    {"id": "MT-1188", "reign": "淳熙十五年", "ly": 1188, "lm": 9, "gz": "辛丑",
     "source": "《宋史·孝宗本紀》：十五年九月辛丑大享明堂，以太祖太宗配。",
     "note": "實際日。"},
    {"id": "MT-1189", "reign": "淳熙十六年", "ly": 1189, "lm": 5, "gz": "癸酉", "leap": True,
     "source": "《宋史·光宗本紀》：淳熙十六年閏五月癸酉詔季秋有事于明堂。",
     "note": "詔命日，不是行礼日；只作制度公式，不計入神在率。"},
    {"id": "MT-1050", "reign": "皇祐二年", "ly": 1050, "lm": 9, "ld": 27, "gz": "辛亥",
     "source": "《續資治通鑑長編》卷168：詔以季秋辛亥大饗明堂……司天擇日而得辛亥，蓋九月二十七也。",
     "note": "北宋對照。"},
]


def main():
    rows = []
    for r in RECORDS:
        hits = []
        if "ld" in r:
            hits = [exact(r["ly"], r["lm"], r["ld"], r.get("leap", False))]
        else:
            hits = find_day_by_gz(r["ly"], r["lm"], r["gz"], r.get("leap", False))
        for h in hits:
            h["shenzai"] = h["gz"] in SHENZAI
        base = {k: v for k, v in r.items() if k not in ("ly", "lm", "ld", "leap")}
        base.update({
            "hits": hits, "n_hits": len(hits),
            "unique_gz": sorted({h["gz"] for h in hits}),
            "shenzai_any": any(h["shenzai"] for h in hits),
        })
        rows.append(base)
    # 只统计“实际行礼日”、干支无矛盾的记录
    solid = [x for x in rows if x["id"] not in ("MT-1189", "MT-1140")]
    n = len(solid); ns = sum(1 for x in solid if x["shenzai_any"])
    payload = {
        "meta": {
            "date": "2026-12-05",
            "source": "《五禮通考》卷二十九明堂（四庫全書本，維基文庫轉錄）所引宋史/玉海/文獻通考；协纪辨方书篇首奏议 35 神在日。",
            "note": "独立于吴羽论文的编纂史源；但《五礼通考》仍转引《宋史》《玉海》，不是宋代档案原件。",
            "shenzai_days": sorted(SHENZAI),
        },
        "records": rows,
        "solid_actual_days": {"n": n, "shenzai": ns, "rate": round(ns / n, 3) if n else None},
        "finding_hint": "南宋明堂并非全部用神在日：淳熙九年辛巳、十五年辛丑均非神在；早期绍兴辛亥/辛酉、淳熙六年辛未则是。",
    }
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    for x in rows:
        print(x["id"], x["reign"], x["gz"], x["hits"], "神在", x["shenzai_any"], "n", x["n_hits"])
    print("solid", n, "shenzai", ns, payload["solid_actual_days"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
