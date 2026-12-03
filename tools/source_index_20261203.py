# -*- coding: utf-8 -*-
"""
增删卜易章节索引 · 2026-12-03

只做原文结构索引：章名、行号、字符起点、是否为模板占位、v3 已用单元数。
不抽取原文、不生成新案例、不判断吉凶。
输出：research/sources/增删卜易_章节索引_20261203.json
"""

import hashlib
import json
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "research", "原典",
                   "增刪卜易_wikisource_raw_20260616.txt")
V3 = os.path.join(ROOT, "research", "oracle_cases",
                  "增删卜易_重切_v3_20260616.json")
OUT = os.path.join(ROOT, "research", "sources",
                   "增删卜易_章节索引_20261203.json")

HEAD = re.compile(r"===\s*\[\[/(\d+(?:又\d+)?)\|([^\]]+)\]\]\s*===")
PLAIN = re.compile(r"^\s*([\u4e00-\u9fff]{1,12}章第[\u4e00-\u9fff〇零一二三四五六七八九十百]+)")
PLACE = re.compile(r"\{\{/(\d+(?:又\d+)?)\}\}")

with open(RAW, encoding="utf-8") as f:
    text = f.read()
lines = text.split("\n")

heads = []
for i, ln in enumerate(lines):
    m = HEAD.search(ln)
    if m:
        heads.append({"key": m.group(1), "title": m.group(2),
                      "line": i + 1, "char_start": sum(len(x) + 1 for x in lines[:i]),
                      "kind": "transclusion"})
    else:
        m = PLAIN.match(ln)
        if m:
            heads.append({"key": None, "title": m.group(1).strip(),
                          "line": i + 1,
                          "char_start": sum(len(x) + 1 for x in lines[:i]),
                          "kind": "plain"})

# 模板占位：{{/NN}} 单独出现，且该 key 无正文
placeholders = set()
for ln in lines:
    m = PLACE.fullmatch(ln.strip())
    if m:
        placeholders.add(m.group(1))

# v3 章名统计
with open(V3, encoding="utf-8") as f:
    V = json.load(f)
chapter_counts = Counter((c.get("来源") or {}).get("chapter") for c in V["cases"])
chapter_clean = Counter()
# 读独立校验的 clean 编号
VER = os.path.join(ROOT, "research", "oracle_cases", "v3_独立校验_20261203.json")
clean_ids = set()
if os.path.exists(VER):
    with open(VER, encoding="utf-8") as f:
        D = json.load(f)
    # 与 case_v3_verify 相同口径：无结构错误且无多块/重复
    ERR = {"ben_name_mismatch", "bian_name_mismatch", "dong_bian_conflict",
           "zhuang_palace", "zhuang_shi", "zhuang_ying", "zhuang_rows",
           "bian_zhuang_palace", "bian_zhuang_shi", "bian_zhuang_ying",
           "bian_zhuang_rows", "xunkong_mismatch", "duan_not_in_source",
           "result_not_in_source", "result_before_duan",
           "declared_ben_missing_or_unknown", "bian_missing",
           "bian_without_moving", "no_hexagram_parsed"}
    PREFIX = ("zhuang_branch_", "zhuang_element_", "zhuang_relative_",
              "bian_zhuang_branch_", "bian_zhuang_element_",
              "bian_zhuang_relative_")
    def err(fs):
        return any(f in ERR or f.startswith(PREFIX) for f in fs)
    obj = Counter(tuple(r["objective_key"]) for r in D["rows"])
    for r in D["rows"]:
        if r["has_duan"] and r["has_result"] and not err(r["flags"]) \
                and "multi_hexagram_block" not in r["flags"] \
                and obj[tuple(r["objective_key"])] == 1:
            chapter_clean[r.get("chapter")] += 1

body_start = text.find("== 增刪卜易卷之一")
groups = {}
for h in heads:
    title = h["title"]
    base = re.sub(r"第[〇零一二三四五六七八九十百]+$", "", title)
    is_toc = h["kind"] == "plain" and 0 <= h["char_start"] < body_start
    is_placeholder = bool(h["key"] and h["key"] in placeholders)
    g = groups.setdefault(base, {
        "base": base, "titles": [], "line": h["line"],
        "char_start": h["char_start"], "has_body": False,
        "placeholder": False, "toc_only": True,
    })
    g["titles"].append(title)
    if not is_placeholder:
        g["toc_only"] = False
    if is_placeholder:
        g["placeholder"] = True
        g["toc_only"] = False
    if h["kind"] != "plain" or not is_toc:
        if not is_placeholder:
            g["has_body"] = True

LOCAL_TEXT = {
    "暗動章": "research/原典/增刪卜易_暗动章22_20261203.md",
    "旬空章": "research/原典/增刪卜易_旬空章26_20261203.md",
    "六合章": "research/原典/增刪卜易_六合章19_20261203.md",
}

rows = []
for base, g in groups.items():
    used = sum(v for k, v in chapter_counts.items() if k and (base in k or k in base))
    clean = sum(v for k, v in chapter_clean.items() if k and (base in k or k in base))
    if base in LOCAL_TEXT:
        status = "local_text"
    elif used:
        status = "used"
    elif g["placeholder"]:
        status = "placeholder"
    elif g["has_body"]:
        status = "candidate_new"
    else:
        status = "toc_only"
    rows.append({
        "title": g["titles"][0], "titles": g["titles"], "base": base,
        "line": g["line"], "char_start": g["char_start"],
        "placeholder": g["placeholder"], "has_body": g["has_body"],
        "local_text": LOCAL_TEXT.get(base),
        "v3_units": used, "v3_clean": clean, "status": status,
    })
rows.sort(key=lambda r: r["line"])

summary = {
    "n_chapters": len(rows),
    "n_used": sum(1 for r in rows if r["status"] == "used"),
    "n_placeholder": sum(1 for r in rows if r["status"] == "placeholder"),
    "n_candidate_new": sum(1 for r in rows if r["status"] == "candidate_new"),
    "n_toc_only": sum(1 for r in rows if r["status"] == "toc_only"),
    "n_local_text": sum(1 for r in rows if r["status"] == "local_text"),
    "source_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
    "note": "candidate_new 仅指当前转录本有正文且未在 v3 使用的章；placeholder 表示正文未随本转录本提供。",
}

payload = {"meta": {"date": "2026-12-03",
                    "source": "research/原典/增刪卜易_wikisource_raw_20260616.txt",
                    "policy": "只索引结构；不抽取原文；不生成新案例。"},
           "summary": summary, "chapters": rows}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

print(json.dumps(summary, ensure_ascii=False, indent=1))
for r in rows:
    if r["status"] != "used":
        print(r["status"], r["title"], "line", r["line"],
              "placeholder", r["placeholder"])
print("wrote", OUT)
