# -*- coding: utf-8 -*-
"""
新增占例候选结构审计 · 2026-12-03

只做结构/哈希/截断/字段冲突检查；不输出原文，不用原文调模型。
输出:
  research/oracle_cases/新增占例_结构审计_20261203.json
  research/oracle_cases/新增占例_盲输候选_20261203.json（仅客观字段；未就绪不冒充留出）
"""

import hashlib
import json
import os
import re
from collections import Counter

from sixyao import resolve, PALACE_INFO

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "oracle_cases",
                   "增删卜易_新增占例_未阅留出_20260616.json")
OUT = os.path.join(ROOT, "research", "oracle_cases",
                   "新增占例_结构审计_20261203.json")
BLIND = os.path.join(ROOT, "research", "oracle_cases",
                     "新增占例_盲输候选_20261203.json")
V3 = os.path.join(ROOT, "research", "oracle_cases",
                  "增删卜易_重切_v3_20260616.json")
BLIND_V3 = os.path.join(ROOT, "research", "oracle_cases",
                        "增删卜易_重切v3_盲输候选_20261203.json")

with open(SRC, encoding="utf-8") as f:
    D = json.load(f)

CASES = D["cases"]
META = D["meta"]

TRUNC = ["……", "…", "（缺）", "(缺)", "下缺", "残缺", "佚", "未详", "不详",
         "待核", "以下缺", "原文缺"]
REQUIRED = ["ben", "bian", "dong", "month", "day"]


def norm(s):
    return re.sub(r"\s+", "", s or "")


def h(s):
    return hashlib.sha256(norm(s).encode("utf-8")).hexdigest()


def source_sha_ok():
    p = os.path.join(ROOT, META.get("source_file", ""))
    if not os.path.exists(p):
        return None
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest() == META.get("source_sha256")


rows = []
text_hashes = {}
for c in CASES:
    text = c.get("原文段") or ""
    flags = []
    if len(norm(text)) < 30:
        flags.append("short_text")
    if any(t in text for t in TRUNC):
        flags.append("truncation_marker")
    if c.get("yongshen"):
        flags.append("yongshen_answer_leak")

    # 完整客观字段
    missing = [k for k in REQUIRED if c.get(k) in (None, "", [])]
    if missing:
        flags.append("missing:" + ",".join(missing))

    # 卦名/世应/动变冲突（仅在字段存在时检查）
    ben = resolve(c.get("ben"))
    bian = resolve(c.get("bian"))
    if c.get("ben") and ben is None:
        flags.append("unknown_ben")
    if c.get("bian") and bian is None:
        flags.append("unknown_bian")
    if ben is not None:
        info = PALACE_INFO[ben["bits"]]
        if c.get("shi") and c.get("shi") != info["shi"]:
            flags.append("shi_conflict")
        if c.get("ying") and c.get("ying") != info["ying"]:
            flags.append("ying_conflict")
        if c.get("shi") and c.get("ying") and c["shi"] == c["ying"]:
            flags.append("shi_equals_ying")
    if ben is not None and bian is not None and c.get("dong"):
        d = c["dong"]
        if isinstance(d, list) and d:
            diff = [i + 1 for i in range(6) if ben["bits"][i] != bian["bits"][i]]
            if set(d) != set(diff):
                flags.append("dong_bian_conflict")
            if len(set(d)) != len(d):
                flags.append("dong_duplicate")
        else:
            flags.append("dong_not_list")

    th = h(text)
    text_hashes.setdefault(th, []).append(c["new_id"])
    rows.append({
        "new_id": c["new_id"], "volume": c.get("volume"),
        "text_sha256": th, "text_len": len(norm(text)),
        "flags": sorted(set(flags)),
        "objective_fields_present": [k for k in REQUIRED if k not in missing],
        "yongshen_present": bool(c.get("yongshen")),
        "audit": c.get("audit"),
    })

dup_text = {k: v for k, v in text_hashes.items() if len(v) > 1}
complete = [r for r in rows if not any(f.startswith("missing:") for f in r["flags"])]
ready = [r for r in complete if not any(f in ("truncation_marker", "short_text",
                                               "unknown_ben", "unknown_bian",
                                               "shi_conflict", "ying_conflict",
                                               "dong_bian_conflict")
                                        for f in r["flags"])]

summary = {
    "n_cases": len(CASES),
    "n_complete_objective_fields": len(complete),
    "n_ready_candidates": len(ready),
    "n_short_text": sum(1 for r in rows if "short_text" in r["flags"]),
    "n_truncation_marker": sum(1 for r in rows if "truncation_marker" in r["flags"]),
    "n_yongshen_present": sum(1 for r in rows if r["yongshen_present"]),
    "duplicate_text_groups": {k: v for k, v in dup_text.items()},
    "source_sha_ok": source_sha_ok(),
    "note": "40 段原文不等于 40 个样本；客观字段未补齐前不得入统计/盲测。",
}

# Claude v3 重切：只做结构统计；不读入模型
V3_SUMMARY = None
if os.path.exists(V3):
    with open(V3, encoding="utf-8") as f:
        V = json.load(f)
    vcs = V.get("cases", [])
    v3_full = [c for c in vcs if c.get("客观输入") and c.get("装卦")
               and c.get("作者断语") and c.get("记载结果")]
    vkeys = [(c.get("客观输入", {}).get("月建"),
              c.get("客观输入", {}).get("日辰"),
              c.get("客观输入", {}).get("本卦"),
              c.get("客观输入", {}).get("变卦")) for c in vcs]
    vdup = {k: n for k, n in Counter(vkeys).items() if n > 1}
    V3_SUMMARY = {
        "n_units": len(vcs),
        "n_unique_ids": len({c.get("new_id") for c in vcs}),
        "n_objective": sum(1 for c in vcs if c.get("客观输入")),
        "n_zhuang": sum(1 for c in vcs if c.get("装卦")),
        "n_bian_zhuang": sum(1 for c in vcs if c.get("变卦装卦")),
        "n_duan": sum(1 for c in vcs if c.get("作者断语")),
        "n_result": sum(1 for c in vcs if c.get("记载结果")),
        "n_full_chain": len(v3_full),
        "duplicate_input_groups": len(vdup),
        "duplicate_extra_cases": sum(n - 1 for n in vdup.values()),
        "note": "134 单元不等于 134 样本；32 条全链候选只是 v3 表面统计，独立校验后见 v3_independent。",
    }
    blind_v3 = []
    for c in vcs:
        blind_v3.append({
            "new_id": c.get("new_id"),
            "chapter": (c.get("来源") or {}).get("chapter"),
            "客观输入": c.get("客观输入"),
        })
    with open(BLIND_V3, "w", encoding="utf-8") as f:
        json.dump({"meta": {"date": "2026-12-03",
                            "status": "candidate_input_only_not_frozen",
                            "note": "只保留客观输入；断语/结果/原文已剥离；未冻结。"},
                   "cases": blind_v3}, f, ensure_ascii=False, indent=1)

V3_INDEPENDENT = None
VIND = os.path.join(ROOT, "research", "oracle_cases", "v3_独立校验_20261203.json")
if os.path.exists(VIND):
    with open(VIND, encoding="utf-8") as f:
        V3_INDEPENDENT = json.load(f).get("summary")

payload = {"meta": {"date": "2026-12-03", "source": META,
                    "policy": "只做结构/哈希/截断/冲突检查；不输出原文；不用原文调模型。"},
           "summary": summary, "rows": rows, "v3": V3_SUMMARY,
           "v3_independent": V3_INDEPENDENT}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

# 盲输候选：只保留客观字段，剥掉原文/断语/结果/用神
blind = []
for c in CASES:
    blind.append({
        "new_id": c["new_id"], "volume": c.get("volume"),
        "ben": c.get("ben"), "bian": c.get("bian"),
        "dong": c.get("dong"), "month": c.get("month"), "day": c.get("day"),
        "ready": c["new_id"] in {r["new_id"] for r in ready},
    })
with open(BLIND, "w", encoding="utf-8") as f:
    json.dump({"meta": {"date": "2026-12-03",
                        "status": "candidate_input_only_not_frozen",
                        "note": "未装卦/未补齐字段；不得当独立留出。"},
               "cases": blind}, f, ensure_ascii=False, indent=1)

print("cases", len(CASES))
print("complete objective fields", len(complete), "ready", len(ready))
print("short", summary["n_short_text"], "trunc", summary["n_truncation_marker"],
      "yongshen", summary["n_yongshen_present"],
      "dup_text_groups", len(dup_text), "source_sha_ok", summary["source_sha_ok"])
if V3_SUMMARY:
    print("v3", V3_SUMMARY["n_units"], "units;",
          "full_chain", V3_SUMMARY["n_full_chain"],
          "result", V3_SUMMARY["n_result"],
          "duan", V3_SUMMARY["n_duan"],
          "dup_groups", V3_SUMMARY["duplicate_input_groups"])
if V3_INDEPENDENT:
    print("v3 independent: full_chain", V3_INDEPENDENT["n_full_chain"],
          "clean_full", V3_INDEPENDENT["n_clean_full_chain"],
          "multi_block", V3_INDEPENDENT["n_multi_block"],
          "bian_missing", V3_INDEPENDENT["n_bian_missing"],
          "ben_mismatch", V3_INDEPENDENT["n_ben_mismatch"])
print("wrote", OUT, "and", BLIND, "and", BLIND_V3 if V3_SUMMARY else "")
