# -*- coding: utf-8 -*-
"""
A 类历史采用研究：本地资产可行性审计 · 2026-12-04

目的：不是硬凑样本，而是核实现有 events 库是否存在
  “唐宋祭祀/册封/山陵 + 明确日 + 择日/改卜记载 + 可重建候选集”的 A 类样本。
输出：research/history_a_feasibility_20261204.json
"""

import json
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "history_a_feasibility_20261204.json")

FILES = ["events.v0.8.0.json", "events.sample.json"]
KEY_TOPIC = ["祭祀", "郊祀", "太庙", "册封", "册立", "上尊号", "山陵", "祭天", "祭祖", "告祭"]
KEY_CHOICE = ["择日", "卜日", "改卜", "择吉", "涓日", "有司择"]
DYNASTIES = ["唐", "五代", "北宋", "南宋", "宋"]

rows = []
for fn in FILES:
    path = os.path.join(ROOT, fn)
    if not os.path.exists(path):
        continue
    d = json.load(open(path, encoding="utf-8"))
    for e in d.get("events", []):
        period = e.get("period") or ""
        text = " ".join(str(x) for x in [
            e.get("name", ""), e.get("notes", ""),
            (e.get("original_date") or {}).get("text", ""),
            json.dumps(e.get("historical_arc", ""), ensure_ascii=False),
        ])
        topic = [k for k in KEY_TOPIC if k in text]
        choice = [k for k in KEY_CHOICE if k in text]
        if not topic:
            continue
        day = (e.get("gregorian") or {}).get("start", {}).get("day")
        orig_gz = (e.get("original_date") or {}).get("ganzhi_day_in_source")
        rows.append({
            "file": fn, "id": e.get("id"), "name": e.get("name"),
            "period": period, "topic": topic, "choice": choice,
            "has_day": day is not None, "source_day_gz": orig_gz,
            "dynasty_match": any(k in period for k in DYNASTIES),
            "candidate_set": False,  # 本地库无候选日期集字段
        })

# 去重（同 id/name）
seen = set()
uniq = []
for r in rows:
    key = (r["id"], r["name"])
    if key in seen:
        continue
    seen.add(key)
    uniq.append(r)

TANG_SONG = [r for r in uniq if r["dynasty_match"]]
WITH_CHOICE = [r for r in TANG_SONG if r["choice"]]
ELIGIBLE = [r for r in WITH_CHOICE if r["has_day"] and r["candidate_set"]]

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "本地 events 库 A 类可行性审计；不声称‘历史上不存在’，只称‘当前资产不足’。",
        "files": FILES,
    },
    "counts": {
        "topic_rows": len(uniq),
        "tang_song_topic_rows": len(TANG_SONG),
        "tang_song_with_choice_word": len(WITH_CHOICE),
        "eligible_with_day_and_candidate_set": len(ELIGIBLE),
    },
    "tang_song_rows": TANG_SONG,
    "with_choice_rows": WITH_CHOICE,
    "eligible": ELIGIBLE,
    "conclusion": "当前本地 events 库中没有同时具备‘唐宋祭祀/册封/山陵 + 明确日 + 择日/改卜 + 可重建候选集’的 A 类样本；A-01 定量采用研究暂不可执行。这是资产不足的负可行性结果，不是‘古人未择日’的证伪。",
    "next": [
        "外部取得《旧唐书·礼仪志》《宋史·礼志》《宋会要辑稿》礼类中带‘择日/改卜’的册封/山陵原文。",
        "每次记录同时保存：原始纪日、当时历法、候选日集、选择理由、独立史源。",
        "先过 GATE-CHRONO，再进 A-01；无候选集则只作定性采用证据。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1)
    print(json.dumps(PAYLOAD["counts"], ensure_ascii=False, indent=1))
    print("tang song rows", [(r["period"], r["name"], r["topic"], r["choice"]) for r in TANG_SONG])
    print("wrote", OUT)
