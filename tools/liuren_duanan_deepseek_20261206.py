# -*- coding: utf-8 -*-
"""DeepSeek 版《六壬断案》解析 v1.0 · 2026-12-06

与 Claude 的 218 例解析分开保存：
  原始 HTML：data/liuren_duanan*.html
  DeepSeek 解析：research/liuren_duanan_deepseek_213_20261206.json
  Claude 解析：research/liuren_duanan_claude_218_20261206.json

保留 head/title/date_raw/day_gz/jiang/hour/kongwang/ke_types/question/
plate_lines/sanc/judgment/analysis/outcome/source_file/raw_head。
"""
import html
import json
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = [os.path.join(ROOT, "data", "liuren_duanan.html")] + [
    os.path.join(ROOT, "data", f"liuren_duanan_{k}.html") for k in ("991217", "484620", "435398")
]
OUT = os.path.join(ROOT, "research", "liuren_duanan_deepseek_213_20261206.json")

G = "甲乙丙丁戊己庚辛壬癸"
B = "子丑寅卯辰巳午未申酉戌亥"
GZ = "[" + G + "][" + B + "]"
CATS = ["天時", "天时", "宅墓", "前程仕進", "前程仕进", "終身", "终身", "流年", "婚姻",
        "胎產子息", "胎产子息", "財產", "财产", "一課二事各斷式", "一课二事各断式",
        "交易", "出行訪謁", "出行访谒", "行人音信", "病症", "六畜", "亡盜", "亡盗",
        "官訟", "官讼", "雜占", "杂占"]


def strip_html(path):
    s = open(path, encoding="utf-8", errors="ignore").read()
    s = re.sub(r"<script.*?</script>", "", s, flags=re.S)
    s = re.sub(r"<style.*?</style>", "", s, flags=re.S)
    s = re.sub(r"</t[dh]>", "\t", s)
    s = re.sub(r"</tr>", "\n", s)
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    out = []
    for l in s.splitlines():
        l = re.sub(r"^\d+\s*\t", "", l)
        l = l.replace("\t", " ").strip()
        if l:
            out.append(l)
    return out


def parse_heading(h):
    h0 = re.sub(r"^\d{1,3}）", "", h).strip()
    title = h0.split("，")[0]
    before_jiang = h0.split("將")[0] if "將" in h0 else h0
    days = re.findall(GZ + "日", before_jiang)
    day_gz = days[-1][0:2] if days else None
    jiang = re.search("([" + B + "])將", h0)
    hour = re.search("([" + B + "])時", h0)
    kong = re.search("（([^）]*空亡[^）]*)）", h0)
    tail = h0
    if kong:
        tail = h0.split(kong.group(0), 1)[1]
    tail = tail.split("。")[0]
    items = [x.strip() for x in re.split("[，,]", tail) if x.strip()]
    question = None
    ke_types = []
    for x in items:
        if x.startswith("占") or x.startswith("問") or x.startswith("问"):
            question = x
        else:
            ke_types.append(x)
    if question is None and "占" in title:
        question = "占" + title.split("占", 1)[1]
    return {
        "title": title, "day_gz": day_gz,
        "jiang": jiang.group(1) if jiang else None,
        "hour": hour.group(1) if hour else None,
        "kongwang": kong.group(1) if kong else None,
        "ke_types": ke_types, "question": question,
        "date_raw": h0.split("，")[1] if "，" in h0 else "",
    }


def parse_file(path):
    lines = strip_html(path)
    start = 0
    for i, l in enumerate(lines):
        if re.match(r"^\d{1,3}）", l):
            start = i
            break
    lines = lines[start:]
    idx = [i for i, l in enumerate(lines) if re.match(r"^\d{1,3}）", l)]
    cases = []
    for n, i in enumerate(idx):
        end = idx[n + 1] if n + 1 < len(idx) else len(lines)
        block = lines[i:end]
        head = block[0]
        h = parse_heading(head)
        cat = None
        for j in range(i - 1, -1, -1):
            t = re.sub(r"\s+", "", lines[j])
            if t in CATS:
                cat = t
                break
        plate, sanc, judgment, analysis = [], [], [], []
        mode = "plate"
        for l in block[1:]:
            if "邵先生曰" in l:
                mode = "judgment"
                judgment.append(l.split("邵先生曰", 1)[1].lstrip("：: "))
                continue
            if "先生析曰" in l:
                mode = "analysis"
                analysis.append(l.split("先生析曰", 1)[1].lstrip("；;：: "))
                continue
            if mode == "plate":
                plate.append(l)
                if re.search("[初中末]", l):
                    sanc.append(l)
            elif mode == "judgment":
                judgment.append(l)
            else:
                analysis.append(l)
        jtext = "".join(judgment).strip()
        atext = "".join(analysis).strip()
        outcome = []
        for s in re.split("[。；;]", jtext + "。" + atext):
            if ("果" in s) or ("後" in s and ("年" in s or "日" in s)):
                if s.strip():
                    outcome.append(s.strip())
        sanc_items = []
        for l in sanc:
            m = re.search(r"([父母兄弟鬼財子孫妻財])?\s*(" + GZ + r")\s*([玄朱虎龍勾蛇貴後陰空常六陳青白])\s*([初中末])", l)
            if m:
                sanc_items.append({"liuqin": m.group(1), "gz": m.group(2),
                                   "jiang": m.group(3), "pos": m.group(4)})
        complete = bool(h["day_gz"] and h["jiang"] and h["hour"] and len(sanc_items) >= 2 and jtext)
        cases.append({
            "id": f"DUAN-{n+1:03d}", "category": cat, **h,
            "raw_head": head,
            "plate_lines": plate, "sanc": sanc_items,
            "judgment": jtext, "analysis": atext,
            "outcome": outcome[:3], "complete": complete,
            "judgment_len": len(jtext), "analysis_len": len(atext),
        })
    return cases


def main():
    all_cases, seen, dup = [], set(), 0
    source_counts = Counter()
    for path in FILES:
        if not os.path.exists(path):
            continue
        for c in parse_file(path):
            key = (c["day_gz"], c["jiang"], c["hour"], tuple(x["gz"] for x in c["sanc"]))
            key2 = (c["title"], c["day_gz"], c["jiang"], c["hour"], c["question"])
            if key in seen or key2 in seen:
                dup += 1
                continue
            seen.add(key)
            seen.add(key2)
            c["id"] = f"DUAN-{len(all_cases)+1:03d}"
            c["source_file"] = os.path.basename(path)
            source_counts[c["source_file"]] += 1
            all_cases.append(c)
    payload = {
        "meta": {"date": "2026-12-06",
                 "source": "ctext《六壬斷案》4 版本/chapter：130164/991217/484620/435398；原始 HTML 在 data/。",
                 "scope": "DeepSeek 解析；与 Claude 218 分开保存；不覆盖。",
                 "warning": "4 页有重复/异文，已按日/时/将/三传去重；日期为原典文字，未统一换算公历。"},
        "n": len(all_cases), "dup_n": dup, "source_counts": dict(source_counts),
        "category_counts": dict(Counter(c["category"] for c in all_cases)),
        "complete_n": sum(1 for c in all_cases if c["complete"]),
        "cases": all_cases,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=str)
    print("n", len(all_cases), "dup", dup, "complete", payload["complete_n"])
    print("sources", payload["source_counts"])
    print("categories", payload["category_counts"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
