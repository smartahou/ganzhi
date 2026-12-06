# -*- coding: utf-8 -*-
"""分离六壬断案原始/解析/统一索引，并建立 B 类盲测输入-答案隔离（2026-12-16）。

背景：Claude 218 例与 DeepSeek 213 例曾写入同一路径冲突。二者来源不同
（知命书院28章 vs ctext四版本/OCR），20261206 统一索引仅 35 条精确对齐。
Claude 218 含弁言216外的5条（217/219/220/221/222）与缺号151/177/187/188。
本脚本不强行统一为同一数字，而是保留版本标识与范围标记，避免覆盖。
"""
import hashlib
import io
import json
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "liuren_duanan_cases_20261205.json")
PARSED = os.path.join(ROOT, "research", "liuren_duanan_parsed_claude_218_20261205.json")
INDEX = os.path.join(ROOT, "research", "liuren_duanan_index_20261216.json")
UNIFIED = os.path.join(ROOT, "research", "liuren_duanan_unified_20261216.json")
BLIND_IN = os.path.join(ROOT, "research", "blind_b_inputs_20261216.json")
BLIND_ANS = os.path.join(ROOT, "research", "blind_b_answers_20261216.json")
BLIND_PRED = os.path.join(ROOT, "research", "blind_b_predictions_20261216.json")


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    # 保留原始解析版本，避免同路径覆盖
    shutil.copyfile(SRC, PARSED)
    rows = []
    for c in d["cases"]:
        num = c["num"]
        cid = f"LR-{num:03d}"
        rows.append({
            "cid": cid,
            "num": num,
            "scope_216": num <= 216,
            "beyond_216": num > 216,
            "section": c.get("section"),
            "matter": c.get("matter"),
            "header": c.get("header"),
            "has_judgment": c.get("has_judgment"),
            "has_verification_marker": c.get("has_verification_marker"),
            "sha256_header": hashlib.sha256((c.get("header") or "").encode("utf-8")).hexdigest(),
        })
    payload_index = {
        "meta": {
            "date": "2026-12-16",
            "purpose": "稳定案例 ID 与版本标记；不覆盖 Claude/DeepSeek 任一方原始解析。",
            "sources": ["liuren_duanan_cases_20261205.json / claude_218_20261206 (Claude 218)",
                        "liuren_duanan_deepseek_213_20261206.json (DeepSeek 213)",
                        "liuren_duanan_index_20261206.json (35 exact / 183 Claude-only / 178 DeepSeek-only)"],
            "conflict_note": "两套解析来源不同（知命书院28章 vs ctext四版本），不可按编号强行一一对应。Claude 218 含弁言216外5条；DeepSeek 213 独立解析。",
        },
        "n": len(rows),
        "rows": rows,
    }
    io.open(INDEX, "w", encoding="utf-8").write(json.dumps(payload_index, ensure_ascii=False, indent=1))
    # 统一案例库：保留全部 218，但显式标记范围；不冒充 213
    unified = {
        "meta": {
            "date": "2026-12-16",
            "version": "claude-218-extended",
            "note": "含弁言216之外的5条（217/219/220/221/222）与4个缺号；引用时请写明版本。DeepSeek 213 例见 liuren_duanan_deepseek_213_20261206.json；统一对齐见 liuren_duanan_index_20261206.json（35条精确对齐，183 Claude-only，178 DeepSeek-only）。",
        },
        "n": len(d["cases"]),
        "cases": d["cases"],
    }
    io.open(UNIFIED, "w", encoding="utf-8").write(json.dumps(unified, ensure_ascii=False, indent=1))
    # B 类 pilot：用超出216、DeepSeek 213 未纳入的5条做“半盲”pilot；不是严格留出
    pilot = [c for c in d["cases"] if c["num"] > 216]
    inputs = [{"cid": f"LR-{c['num']:03d}", "num": c["num"], "header": c["header"]} for c in pilot]
    answers = [{"cid": f"LR-{c['num']:03d}", "num": c["num"], "judgment": c["judgment"],
                "analysis": c["analysis"], "verification_markers": c["verification_markers"]} for c in pilot]
    io.open(BLIND_IN, "w", encoding="utf-8").write(json.dumps({"meta": {"date": "2026-12-16", "type": "pilot-semi-blind", "note": "5条超出216；DeepSeek 213未纳入，但Claude已读过，故非严格留出。"}, "items": inputs}, ensure_ascii=False, indent=1))
    io.open(BLIND_ANS, "w", encoding="utf-8").write(json.dumps({"meta": {"date": "2026-12-16", "sealed": True}, "items": answers}, ensure_ascii=False, indent=1))
    io.open(BLIND_PRED, "w", encoding="utf-8").write(json.dumps({"meta": {"date": "2026-12-16", "status": "empty-template"}, "items": [{"cid": x["cid"], "prediction": None, "confidence": None, "basis": None, "abstain": None} for x in inputs]}, ensure_ascii=False, indent=1))
    # 旧拆分标记为 deprecated
    old = json.load(io.open(os.path.join(ROOT, "research", "liuren_duanan_blind_20261205.json"), encoding="utf-8"))
    old["deprecated"] = True
    old["deprecation_reason"] = "答案与输入未隔离；DeepSeek已使用大部分案例；dev15/holdout95 不能作为严格盲测。"
    io.open(os.path.join(ROOT, "research", "liuren_duanan_blind_20261205.json"), "w", encoding="utf-8").write(json.dumps(old, ensure_ascii=False, indent=1))
    print("index", len(rows), "unified", len(d["cases"]), "pilot", len(pilot))
    print("wrote", INDEX, UNIFIED, BLIND_IN, BLIND_ANS, BLIND_PRED)


if __name__ == "__main__":
    main()
