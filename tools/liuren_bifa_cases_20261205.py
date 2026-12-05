# -*- coding: utf-8 -*-
"""《毕法赋》100法：抽取法名、总断、格例与例日，形成可核对的判断层案例集。

输出：research/liuren_bifa_cases_20261205.json
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "liuren_bifa_cases_20261205.json")
SRC = ["六壬大全__11.txt", "六壬大全__12.txt"]
GZ = "甲乙丙丁戊己庚辛壬癸"
B = "子丑寅卯辰巳午未申酉戌亥"
DAY_RE = re.compile(r"([%s][%s])日" % (GZ, B))

HEAD_RE = re.compile(r"^(.*?)第([一二三四五六七八九十百]+)\s*(.*)$")


def cn_num(s):
    m = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
    if s == "十":
        return 10
    if "十" in s:
        a, b = s.split("十", 1)
        return (m.get(a, 1) if a else 1) * 10 + (m.get(b, 0) if b else 0)
    return m.get(s)


def main():
    laws = []
    for fn in SRC:
        lines = io.open(os.path.join(ROOT, "research", "原典库", fn), encoding="utf-8").read().splitlines()
        cur = None
        for i, line in enumerate(lines):
            s = line.strip()
            if not s:
                continue
            m = HEAD_RE.match(s)
            # 标题行通常较短，且含“第X”
            if m and len(s) < 60:
                name = m.group(1).strip()
                num = cn_num(m.group(2))
                tail = m.group(3).strip()
                if not name:
                    # 形如“第一法：前后引从升迁吉，第二法：…”的目录，跳过
                    cur = None
                    continue
                cur = {"num": num, "name": name, "summary": tail, "volume": fn,
                       "line": i + 1, "paragraphs": [], "examples": []}
                laws.append(cur)
                continue
            if cur is None:
                continue
            if s.startswith("《") or s.startswith("易无思注"):
                continue
            cur["paragraphs"].append(s)
            for d in DAY_RE.findall(s):
                if d not in cur["examples"]:
                    cur["examples"].append(d)
    # 只保留有判断文字的法；按 num 去重（同号重出保留先见）
    seen = set()
    out = []
    for x in laws:
        if x["num"] in seen:
            continue
        if not x["paragraphs"]:
            continue
        seen.add(x["num"])
        out.append(x)
    out = [x for x in out if x.get("num") is not None]
    out.sort(key=lambda x: x["num"])
    # 选取有例日或明确条件的 30+ 条
    selected = [x for x in out if x["examples"]][:40]
    payload = {
        "meta": {
            "date": "2026-12-05",
            "source": "《六壬大全》卷十一/十二《毕法赋》上下（四库全书本，维基文库转录）",
            "note": "法名/总断/格例/例日均为原文抽取；例日只表示原典举例，不等于已复算盘式。",
        },
        "n_laws": len(out), "n_selected": len(selected),
        "laws": selected,
        "all_laws": out,
    }
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print("laws", len(out), "selected", len(selected))
    for x in selected[:8]:
        print(x["num"], x["name"], "examples", len(x["examples"]), x["examples"][:5])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
