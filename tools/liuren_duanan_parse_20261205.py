# -*- coding: utf-8 -*-
"""解析《六壬断案》知命书院版：拆条、提取判断与应验标记（2026-12-05）。"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "原典库", "六壬断案_知命书院_28章_20261205.txt")
OUT = os.path.join(ROOT, "research", "liuren_duanan_cases_20261205.json")

SECTION_KW = {
    "天時": ["占祈雪", "占晴雨", "占雨", "占天时", "占天時"],
    "宅墓": ["占宅", "占宅基", "占墓", "占墳地"],
    "前程仕進": ["占前程", "占升遷", "占升迁", "占科試", "占武試"],
    "終身": [],
    "流年": [],
    "婚姻": [],
    "胎產子息": [],
    "財產": [],
    "交易": [],
    "出行訪謁": [],
    "行人音信": [],
    "病症": [],
    "六畜": [],
    "亡盜": [],
    "官訟": [],
    "雜占": [],
}
MATTER_KW = {
    "祈雨/占雨": ["占祈雪", "占晴雨", "占雨", "占天时", "占天時"],
    "宅/墓地": ["占宅", "占宅基", "占墓", "占墳地"],
    "前程/升遷/科試": ["占前程", "占升遷", "占升迁", "占科試", "占武試"],
    "病症": ["占病"],
    "官訟": ["占訟"],
    "出行": ["出行"],
    "行人音信": ["音信"],
    "婚姻": ["婚姻"],
}


def guess_section(header):
    h = header
    for s, kws in SECTION_KW.items():
        for k in kws:
            if k in h:
                return s
    # fallback by chapter handled outside
    return ""


def guess_matter(header):
    h = header
    for m, kws in MATTER_KW.items():
        for k in kws:
            if k in h:
                return m
    return ""


def main():
    t = io.open(SRC, encoding="utf-8").read()
    # split by case header lines: optional spaces + digits + fullwidth ）
    parts = re.split(r"(?m)^\s*(\d{1,3})）", t)
    # parts[0] header; then pairs (num, body)
    cases = []
    chap_index = -1
    for idx in range(1, len(parts), 2):
        num = parts[idx]
        body = parts[idx + 1] if idx + 1 < len(parts) else ""
        # cut off at next chapter marker
        chap_m = re.search(r"\n### CHAPTER (\d+)\n", body)
        body_for = body[: chap_m.start()] if chap_m else body
        # locate section/title within body: first line after header is chapter label? we keep whole body
        # judgment / analysis split
        jud_m = re.search(r"邵先生[曰说]", body_for)
        ana_m = re.search(r"先生析[曰说]", body_for)
        judgment = ""
        analysis = ""
        if jud_m:
            start = jud_m.end()
            end = ana_m.start() if ana_m else len(body_for)
            judgment = body_for[start:end].strip(" \t\n；。：")
        if ana_m:
            analysis = body_for[ana_m.end():].strip(" \t\n；。：")
        # verification heuristic: find terms 果/後/次年/當年/及/了/验/驗 in judgment+analysis near sentence ends
        ver_text = judgment + " " + analysis
        ver_markers = re.findall(r"(果[^。]{0,40}|後[^。]{0,40}|次年[^。]{0,40}|當年[^。]{0,40}|驗[^。]{0,20}|验[^。]{0,20})", ver_text)
        has_judgment = bool(judgment) and len(judgment) > 10
        has_verification = bool(re.search(r"果|後|次年|當年|驗|验", ver_text)) and len(ver_text) > 20
        header_full = num + "）" + (body_for[: body_for.find("\n")] if "\n" in body_for else body_for)[:200]
        # cleaner header: take first sentence up to "。"
        m_header = re.match(r"^\s*\d{1,3}）([^。]{5,120})", body_for)
        header_clean = m_header.group(1).strip() if m_header else header_full.strip()
        cases.append({
            "num": int(num),
            "chapter": chap_index,
            "section": guess_section(header_clean),
            "matter": guess_matter(header_clean),
            "header": header_clean,
            "input_raw": body_for[:300],
            "judgment": judgment,
            "analysis": analysis,
            "has_judgment": has_judgment,
            "has_verification_marker": has_verification,
            "verification_markers": ver_markers[:5],
        })
    # section fallback by chapter ranges from 弁言 counts (approx): 天時01-03, 宅墓04-42, 前程仕進44-...
    # crude: leave blank where unknown
    total = len(cases)
    nj = sum(c["has_judgment"] for c in cases)
    nv = sum(c["has_verification_marker"] for c in cases)
    payload = {
        "meta": {
            "date": "2026-12-05",
            "source": "知命书院 shuyuan.zhiming.life《六壬断案》28章全文（邵彦和案例集），c2026-12-05抓取。",
            "note": "解析为启动版；判断/应验字段以原文‘邵先生曰’与‘先生析曰’分割，应验标记为启发式，仍需人工复核；选录本存在编者偏差，不等同于现实预测验证。",
        },
        "n_total": total, "n_has_judgment": nj, "n_has_verification_marker": nv,
        "cases": cases,
    }
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print("total", total, "judgment", nj, "verification", nv)
    # section distribution
    from collections import Counter
    print(Counter(c["section"] for c in cases if c["section"]))
    print(Counter(c["matter"] for c in cases if c["matter"]))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
