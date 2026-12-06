# -*- coding: utf-8 -*-
"""六壬《断案》统一索引、语义校核、编码审计与留出隔离 · 2026-12-06

分离：
  data/liuren_duanan*.html                原始文本
  research/liuren_duanan_claude_218_20261206.json   Claude 解析（218）
  research/liuren_duanan_deepseek_213_20261206.json DeepSeek 解析（213）
  research/liuren_duanan_index_20261206.json        统一索引
  research/liuren_duanan_semantic_20261206.json     60 条语义校核
  research/liuren_duanan_dev_20261206.json          开发集
  research/liuren_duanan_holdout_input_20261206.json 留出输入（无判断/应验）
  research/liuren_duanan_holdout_answers_20261206.json 留出答案（隔离）
  research/liuren_duanan_predictions_template_20261206.json 预测模板
输出：上述 JSON。
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLAUDE = os.path.join(ROOT, "research", "liuren_duanan_claude_218_20261206.json")
DEEP = os.path.join(ROOT, "research", "liuren_duanan_deepseek_213_20261206.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import liuren_duanan_analysis_20261205 as A  # noqa: E402

G = "甲乙丙丁戊己庚辛壬癸"
B = "子丑寅卯辰巳午未申酉戌亥"
GZ = "[" + G + "][" + B + "]"
PLATE_START = re.compile(r"^[六朱蛇貴贵后後陰阴玄空虎常龍龙陳陈]")


def norm(s):
    return re.sub(r"[\s，。；;：:、（）()\[\]【】,.\-]", "", s or "")


def parse_claude(c):
    lines = [l.strip() for l in (c.get("input_raw") or "").splitlines() if l.strip()]
    head_lines = []
    for l in lines[:6]:
        if PLATE_START.match(l) and any(ch in l for ch in B):
            break
        head_lines.append(l)
    head = "".join(head_lines)
    before_jiang = re.split("[將将]", head)[0]
    days = re.findall(GZ + "日", before_jiang)
    day = days[-1][0:2] if days else None
    jiang = re.search("([" + B + "])[將将]", head)
    hour = re.search("([" + B + "])[時时]", head)
    sanc = []
    for l in lines:
        if not re.search("[初中末]", l):
            continue
        m = re.search(r"([父母兄弟鬼財子孫妻財])?\s*(" + GZ + r")\s*([玄朱虎龍勾蛇貴後陰空常六陳青白])\s*([初中末])", l)
        if m:
            sanc.append({"liuqin": m.group(1), "gz": m.group(2),
                         "jiang": m.group(3), "pos": m.group(4)})
    return {"head": head, "day": day,
            "jiang": jiang.group(1) if jiang else None,
            "hour": hour.group(1) if hour else None,
            "sanc": sanc, "question": c.get("matter") or "",
            "section": c.get("section") or "", "judgment": c.get("judgment") or "",
            "analysis": c.get("analysis") or "",
            "outcome_marker": bool(c.get("has_verification_marker")),
            "claude_num": c.get("num")}


def main():
    claude = json.load(open(CLAUDE, encoding="utf-8"))["cases"]
    deep = json.load(open(DEEP, encoding="utf-8"))
    dcases = deep["cases"]
    # DeepSeek keys
    d_by_head = {norm(c.get("raw_head")): c for c in dcases}
    d_by_key = {}
    for c in dcases:
        k = (c.get("day_gz"), c.get("jiang"), c.get("hour"),
             tuple(x.get("gz") for x in c.get("sanc", [])))
        d_by_key.setdefault(k, []).append(c)
    index = []
    used = set()
    for c in claude:
        p = parse_claude(c)
        match = None; mtype = None
        if norm(p["head"]) in d_by_head:
            match = d_by_head[norm(p["head"])]; mtype = "head_exact"
        if match is None:
            k = (p["day"], p["jiang"], p["hour"], tuple(x["gz"] for x in p["sanc"]))
            cands = d_by_key.get(k, [])
            if cands:
                match = cands[0]; mtype = "day_hour_jiang_sanc"
        if match is None:
            # 以 day/hour/jiang + question 匹配
            for d in dcases:
                if (d.get("day_gz") == p["day"] and d.get("jiang") == p["jiang"]
                        and d.get("hour") == p["hour"]
                        and norm(d.get("question") or "") == norm(p["question"])):
                    match = d; mtype = "day_hour_jiang_question"; break
        if match:
            used.add(match["id"])
        index.append({
            "index_id": f"IDX-{len(index)+1:04d}",
            "claude_num": p["claude_num"], "deepseek_id": match["id"] if match else None,
            "match_type": mtype,
            "raw_head": p["head"], "day_gz": p["day"], "jiang": p["jiang"], "hour": p["hour"],
            "sanc": p["sanc"], "question": p["question"], "section": p["section"],
            "judgment_present": bool(p["judgment"]), "outcome_marker": p["outcome_marker"],
            "source_file": match.get("source_file") if match else None,
            "uncertain": [k for k, v in (("day", p["day"]), ("hour", p["hour"]),
                                         ("jiang", p["jiang"]), ("sanc", p["sanc"])) if not v],
        })
    deep_only = [c for c in dcases if c["id"] not in used]
    summary = {
        "claude_n": len(claude), "deepseek_n": len(dcases),
        "matched": sum(1 for x in index if x["deepseek_id"]),
        "claude_only": sum(1 for x in index if not x["deepseek_id"]),
        "deepseek_only": len(deep_only),
        "match_types": dict(Counter(x["match_type"] for x in index)),
        "source_note": "Claude 218 来自知命书院 28 章文本；DeepSeek 213 来自 ctext 4 版本 HTML。两者是不同来源/OCR，35 条精确对齐，其余保留为各自异文，不强并。",
    }
    payload = {"meta": {"date": "2026-12-06",
                        "scope": "Claude 218 与 DeepSeek 213 统一索引；保留异文/不确定字段。",
                        "warning": "不覆盖原始解析；索引仅用于对齐与后续盲测切分。"},
               "summary": summary, "index": index,
               "deepseek_only": [{"id": c["id"], "title": c.get("title"),
                                  "day": c.get("day_gz"), "hour": c.get("hour"),
                                  "jiang": c.get("jiang"), "source": c.get("source_file")}
                                 for c in deep_only]}
    with open(os.path.join(ROOT, "research", "liuren_duanan_index_20261206.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=str)

    # 60 条语义校核：从 DeepSeek 213 按来源/分类轮转（不要求与 Claude 对齐）
    by_sec = defaultdict(list)
    for c in dcases:
        by_sec[c.get("category") or "未分类"].append(c)
    selected = []
    while len(selected) < min(60, len(dcases)):
        added = False
        for sec in list(by_sec):
            if by_sec[sec]:
                selected.append(by_sec[sec].pop(0)); added = True
                if len(selected) >= 60:
                    break
        if not added:
            break
    checks = []
    for c in selected:
        issues = []
        if not c.get("day_gz"):
            issues.append("no_day")
        if c.get("hour") not in list(B):
            issues.append("bad_hour")
        if c.get("jiang") not in list(B):
            issues.append("bad_jiang")
        if len(c.get("sanc", [])) < 2:
            issues.append("sanc_lt2")
        for s in c.get("sanc", []):
            if s.get("gz") and (s["gz"][0] not in G or s["gz"][1] not in B):
                issues.append("bad_sanc_gz")
        if not c.get("question"):
            issues.append("no_question")
        if not c.get("judgment"):
            issues.append("no_judgment")
        if not c.get("outcome"):
            issues.append("no_outcome_marker")
        feats_ok = bool(c.get("sanc"))
        checks.append({
            "semantic_id": c["id"], "source_file": c.get("source_file"),
            "category": c.get("category"), "day_gz": c.get("day_gz"),
            "hour": c.get("hour"), "jiang": c.get("jiang"),
            "question": c.get("question"), "sanc": c.get("sanc", []),
            "judgment_present": bool(c.get("judgment")),
            "outcome_marker": bool(c.get("outcome")),
            "semantic_status": "pass" if not issues else "partial",
            "issues": issues, "features_available": feats_ok,
        })
    sem = {"meta": {"date": "2026-12-06",
                    "scope": "从 DeepSeek 213 抽取 60 条结构化语义校核；不是只挑对齐成功案例。",
                    "warning": "机器检查字段完整性/合法性；仍需人工逐字复核，本文件不声称 60 条全部人工校核。"},
           "n": len(checks),
           "status_counts": dict(Counter(c["semantic_status"] for c in checks)),
           "issue_counts": dict(Counter(i for c in checks for i in c["issues"])),
           "cases": checks}
    with open(os.path.join(ROOT, "research", "liuren_duanan_semantic_20261206.json"), "w", encoding="utf-8") as f:
        json.dump(sem, f, ensure_ascii=False, indent=1, default=str)

    # 开发/留出/答案
    dev = [c for c in dcases if c.get("source_file") != "liuren_duanan_435398.html"]
    hold = [c for c in dcases if c.get("source_file") == "liuren_duanan_435398.html"]
    hold_input = [{k: v for k, v in c.items()
                   if k not in ("judgment", "analysis", "outcome")} for c in hold]
    hold_answers = [{"id": c["id"], "judgment": c.get("judgment"),
                     "analysis": c.get("analysis"), "outcome": c.get("outcome"),
                     "complete": c.get("complete")} for c in hold]
    with open(os.path.join(ROOT, "research", "liuren_duanan_dev_20261206.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": {"status": "development_retrospective", "n": len(dev)},
                   "cases": dev}, f, ensure_ascii=False, indent=1, default=str)
    with open(os.path.join(ROOT, "research", "liuren_duanan_holdout_input_20261206.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": {"status": "retrospective_version_holdout_not_independent",
                            "n": len(hold_input)}, "cases": hold_input},
                  f, ensure_ascii=False, indent=1, default=str)
    with open(os.path.join(ROOT, "research", "liuren_duanan_holdout_answers_20261206.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": {"status": "sealed_answers", "n": len(hold_answers)},
                   "cases": hold_answers}, f, ensure_ascii=False, indent=1, default=str)
    pred_template = {"meta": {"status": "template_not_blind",
                              "rules_version": "retrospective-v1",
                              "note": "当前语料已公开且被分析，不能称独立盲测；此文件仅模板。"},
                     "cases": [{"id": c["id"], "predicted_polarity": None,
                                "confidence": None, "abstain": None} for c in hold]}
    with open(os.path.join(ROOT, "research", "liuren_duanan_predictions_template_20261206.json"), "w", encoding="utf-8") as f:
        json.dump(pred_template, f, ensure_ascii=False, indent=1, default=str)

    # 编码审计：全干支/地支/六亲/天将
    audit = {}
    for name, keyfn in {
        "full_gz": lambda c: tuple(x["gz"] for x in c.get("sanc", [])) if len(c.get("sanc", [])) >= 2 else None,
        "zhi": lambda c: tuple(x["gz"][1] for x in c.get("sanc", [])) if len(c.get("sanc", [])) >= 2 else None,
        "liuqin": lambda c: tuple(x.get("liuqin") or "?" for x in c.get("sanc", [])) if len(c.get("sanc", [])) >= 2 else None,
        "jiang": lambda c: tuple(x.get("jiang") or "?" for x in c.get("sanc", [])) if len(c.get("sanc", [])) >= 2 else None,
        "gz_jiang": lambda c: tuple((x["gz"], x.get("jiang")) for x in c.get("sanc", [])) if len(c.get("sanc", [])) >= 2 else None,
    }.items():
        g = A.same_groups(dcases, keyfn, name)
        audit[name] = {"n_groups": g["n_groups"], "n_diff_question": g["n_diff_question"],
                       "n_diff_polarity": g["n_diff_polarity"]}
    payload["encoding_audit"] = audit
    with open(os.path.join(ROOT, "research", "liuren_duanan_index_20261206.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=str)
    print("index", summary)
    print("semantic", sem["status_counts"], sem["issue_counts"])
    print("dev/hold", len(dev), len(hold))
    print("encoding", audit)


if __name__ == "__main__":
    main()
