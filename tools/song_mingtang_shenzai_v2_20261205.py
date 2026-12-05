# -*- coding: utf-8 -*-
"""南宋明堂与 35 神在日核对 v2（2026-12-05 订正版）。

订正要点（据 ChatGPT 审查）：
1. 35 神在日集合包含辛卯；1050 九月辛卯/辛丑/辛亥中，辛卯是神在，辛丑/辛亥不是。
   因此 1050 是“可行集含神在日而实际选非神在日”的案例，不是“三个辛日全非神在”。
2. 1182、1188 已进入既有 111 条研究，不能算新增独立事件；标 overlap_111。
3. 1140 异文庚戌/辛亥：庚戌在 35 集合内，辛亥不在；不能把两种异文都判非神在。
   标 ambiguous，剔除出 solid 统计。
4. 剔除 1140 后，南宋明堂实际日合计 5 条（1131/1134/1179/1182/1188），不是 7 条。
5. sxtwl 1582 年前回推日期不笼统称“公历”；标 solar_backcalc + calendar_caveat。

输出：research/song_mingtang_shenzai_v2_20261205.json
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import sxtwl

OUT = os.path.join(ROOT, "research", "song_mingtang_shenzai_v2_20261205.json")

B = list("子丑寅卯辰巳午未申酉戌亥")
G = list("甲乙丙丁戊己庚辛壬癸")

SHENZAI = set("""甲子 乙丑 丁卯 戊辰 辛未 壬申 癸酉 甲戌 丁丑 己卯 庚辰 壬午
甲申 乙酉 丙戌 丁亥 己丑 辛卯 甲午 乙未 丙申 丁酉 乙巳 丙午 丁未 戊申
己酉 庚戌 乙卯 丙辰 丁巳 戊午 己未 辛酉 癸亥""".split())
assert len(SHENZAI) == 35
assert "辛卯" in SHENZAI and "庚戌" in SHENZAI
assert "辛亥" not in SHENZAI and "辛丑" not in SHENZAI and "辛巳" not in SHENZAI


def gz_of(y, m, d):
    x = sxtwl.fromSolar(y, m, d).getDayGZ()
    return G[x.tg] + B[x.dz]


def exact(ly, lm, ld, leap=False):
    x = sxtwl.fromLunar(ly, lm, ld, leap)
    sy, sm, sd = int(x.getSolarYear()), int(x.getSolarMonth()), int(x.getSolarDay())
    return {"lunar_day": ld, "solar_backcalc": [sy, sm, sd], "gz": gz_of(sy, sm, sd)}


def find_days_by_gz(ly, lm, gzs, leap=False):
    hits = []
    for d in range(1, 31):
        try:
            x = sxtwl.fromLunar(ly, lm, d, leap)
        except Exception:
            continue
        sy, sm, sd = int(x.getSolarYear()), int(x.getSolarMonth()), int(x.getSolarDay())
        gz = gz_of(sy, sm, sd)
        if gz in gzs:
            hits.append({"lunar_day": d, "solar_backcalc": [sy, sm, sd], "gz": gz,
                         "shenzai": gz in SHENZAI})
    return hits


RECORDS = [
    {"id": "MT-1050", "dynasty": "北宋", "reign": "皇祐二年", "ly": 1050, "lm": 9,
     "actual_gz": "辛亥", "candidate_gzs": ["辛卯", "辛丑", "辛亥"],
     "in_111": True, "new_independent": False, "status": "actual",
     "source": "《續資治通鑑長編》卷168：詔以季秋辛亥大饗明堂……司天擇日而得辛亥，蓋九月二十七也。",
     "note": "九月三個辛日中辛卯為神在，辛丑/辛亥非神在；實際選辛亥（非神在）。"},
    {"id": "MT-1131", "dynasty": "南宋", "reign": "紹興元年", "ly": 1131, "lm": 9,
     "actual_gz": "辛亥", "in_111": False, "new_independent": True, "status": "actual",
     "source": "《宋史·高宗本紀》：紹興元年九月辛亥合祭天地于明堂。",
     "note": "辛亥非神在；九月另有辛卯（神在）/辛丑（非），但原文只載辛亥。"},
    {"id": "MT-1134", "dynasty": "南宋", "reign": "紹興四年", "ly": 1134, "lm": 9,
     "actual_gz": "辛酉", "in_111": False, "new_independent": True, "status": "actual",
     "source": "《宋史·高宗本紀》：四年九月辛酉合祭天地于明堂。",
     "note": "辛酉為神在。"},
    {"id": "MT-1140", "dynasty": "南宋", "reign": "紹興十年", "ly": 1140, "lm": 9, "ld": 10,
     "actual_gz": "辛亥", "alt_gz": "庚戌",
     "in_111": False, "new_independent": True, "status": "ambiguous",
     "source": "《玉海》：九月十日辛亥復行明堂禮；《宋史》紀作庚戌；秦蕙田案‘必有一誤’。",
     "note": "庚戌在35神在集合內，辛亥不在；兩種異文不能都判非神在。剔除 solid 統計，列異文敏感性。"},
    {"id": "MT-1179", "dynasty": "南宋", "reign": "淳熙六年", "ly": 1179, "lm": 9,
     "actual_gz": "辛未", "in_111": False, "new_independent": True, "status": "actual",
     "source": "《宋史·孝宗本紀》：淳熙六年九月辛未合祭天地于明堂。",
     "note": "辛未為神在。"},
    {"id": "MT-1182", "dynasty": "南宋", "reign": "淳熙九年", "ly": 1182, "lm": 9,
     "actual_gz": "辛巳", "in_111": True, "new_independent": False, "status": "actual",
     "source": "《宋史·孝宗本紀》：淳熙九年九月辛巳大享明堂。",
     "note": "已進入既有111條；辛巳非神在。重複列入只為合併樣本，不計新增。"},
    {"id": "MT-1188", "dynasty": "南宋", "reign": "淳熙十五年", "ly": 1188, "lm": 9,
     "actual_gz": "辛丑", "in_111": True, "new_independent": False, "status": "actual",
     "source": "《宋史·孝宗本紀》：十五年九月辛丑大享明堂，以太祖太宗配。",
     "note": "已進入既有111條；辛丑非神在。重複列入只為合併樣本，不計新增。"},
    {"id": "MT-1189", "dynasty": "南宋", "reign": "淳熙十六年", "ly": 1189, "lm": 5,
     "actual_gz": "癸酉", "leap": True,
     "in_111": False, "new_independent": False, "status": "decree",
     "source": "《宋史·光宗本紀》：淳熙十六年閏五月癸酉詔季秋有事于明堂。",
     "note": "詔命日，不是行禮日；不計入神在率。"},
]


def main():
    rows = []
    for r in RECORDS:
        row = {k: v for k, v in r.items() if k not in ("ly", "lm", "ld", "leap")}
        if r["status"] == "actual" and "ld" in r:
            hits = [exact(r["ly"], r["lm"], r["ld"], r.get("leap", False))]
            for h in hits:
                h["shenzai"] = h["gz"] in SHENZAI
        elif r["status"] == "actual":
            hits = find_days_by_gz(r["ly"], r["lm"], {r["actual_gz"]}, r.get("leap", False))
        elif r["status"] == "decree":
            hits = find_days_by_gz(r["ly"], r["lm"], {r["actual_gz"]}, r.get("leap", False))
        else:  # ambiguous: both variants
            hits = find_days_by_gz(r["ly"], r["lm"], {"辛亥", "庚戌"}, r.get("leap", False))
        row["hits"] = hits
        row["actual_shenzai"] = (hits[0]["shenzai"] if hits else None)
        row["calendar_caveat"] = "sxtwl 回推；1582 年前未强制统一为儒略历/公历，solar_backcalc 仅作索引，不作历史公历断言。"
        # 1050 candidate set
        if r.get("candidate_gzs"):
            cand = find_days_by_gz(r["ly"], r["lm"], set(r["candidate_gzs"]))
            row["candidate_days"] = cand
            row["candidate_contains_shenzai"] = any(c["shenzai"] for c in cand)
        rows.append(row)

    # Southern Song actual, excluding ambiguous 1140; include overlap 1182/1188 for combined 5
    ss = [x for x in rows if x["dynasty"] == "南宋" and x["status"] == "actual"]
    # new independent only 1131/1134/1179
    new = [x for x in ss if x["new_independent"]]
    payload = {
        "meta": {
            "version": "v2-corrected 2026-12-05",
            "source": "《五禮通考》卷二十九明堂所引宋史/玉海/文獻通考；协纪辨方书篇首奏议 35 神在日。",
            "shenzai_days": sorted(SHENZAI),
            "corrections": [
                "35 神在日含辛卯；1050 九月辛卯为神在，辛丑/辛亥非。",
                "1182/1188 已属既有111条，非新增独立事件。",
                "1140 庚戌在神在集合，辛亥不在；异文不能都判非神在，剔除 solid。",
                "剔除1140后南宋明堂实际日5条（1131/1134/1179/1182/1188），不是7条。",
                "sxtwl 1582年前日期不笼统称公历，标 solar_backcalc + caveat。",
            ],
        },
        "records": rows,
        "southern_song_actual_5": {
            "ids": [x["id"] for x in ss],
            "n": len(ss),
            "shenzai": sum(1 for x in ss if x["actual_shenzai"]),
            "shenzai_ids": [x["id"] for x in ss if x["actual_shenzai"]],
        },
        "new_independent_actual": {
            "ids": [x["id"] for x in new],
            "n": len(new),
            "shenzai": sum(1 for x in new if x["actual_shenzai"]),
            "shenzai_ids": [x["id"] for x in new if x["actual_shenzai"]],
        },
        "finding": "1050 可行集含神在辛卯而实际选非神在辛亥；南宋5条中神在2条（1134辛酉、1179辛未）。神在不是明堂必要条件；辛日礼制约束更强。",
    }
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    for x in rows:
        print(x["id"], x["status"], x["actual_gz"], [(h["lunar_day"], h["gz"], h["shenzai"]) for h in x["hits"]],
              "cand", [(c["lunar_day"], c["gz"], c["shenzai"]) for c in x.get("candidate_days", [])])
    print("SS5", payload["southern_song_actual_5"])
    print("NEW", payload["new_independent_actual"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
