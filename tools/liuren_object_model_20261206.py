# -*- coding: utf-8 -*-
"""六壬对象相关判断模型：主结论标签 + 事项单位 + 竞争基线 · 2026-12-06

改进：
  - 用“断语第一句主结论”而不是整篇词频作极性标签；
  - 以具体所问事项为单位（官讼/婚姻/财产/出行/病症/宅墓/子息/前程/天气/其他）；
  - 比较 多数类/事项先验/事项+初传六亲（对象）/事项+课体/事项+空亡/NB；
  - 版本留出 435398 与 within-text 70/30 分开报告。
数据：research/liuren_duanan_deepseek_213_20261206.json（DeepSeek 213）。
输出：research/liuren_object_model_20261206.json
"""
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = os.path.join(ROOT, "research", "liuren_duanan_deepseek_213_20261206.json")
OUT = os.path.join(ROOT, "research", "liuren_object_model_20261206.json")

POS = ["吉", "利", "成", "得", "升", "中", "有孕", "生男", "生女", "安", "喜", "顺", "亨", "通", "旺"]
NEG = ["凶", "不利", "败", "失", "病", "死", "讼", "忧", "破", "亡", "损", "退", "难", "灾", "祸", "囚", "滞"]


def question_unit(c):
    s = (c.get("question") or "") + " " + (c.get("title") or "")
    rules = [
        ("官讼", ["讼", "官事", "狱", "案"]),
        ("婚姻", ["婚", "娶", "嫁"]),
        ("财产", ["财", "店", "买卖", "产"]),
        ("出行", ["出行", "远行", "访", "谒", "行人", "音信", "归期"]),
        ("病症", ["病", "疾"]),
        ("宅墓", ["宅", "墓", "坟", "屋"]),
        ("子息", ["子", "胎", "产", "孕"]),
        ("前程", ["前程", "选", "科", "试", "职", "升", "官"]),
        ("天气", ["雨", "雪", "晴", "祈雪"]),
    ]
    for name, kws in rules:
        if any(k in s for k in kws):
            return name
    return "其他"


def main_clause(c):
    s = c.get("judgment") or ""
    parts = [x.strip() for x in re.split("[。；;]", s) if x.strip()]
    # 取第一个含吉/凶关键词的句子；否则第一句
    for p in parts:
        if any(k in p for k in POS + NEG):
            return p
    return parts[0] if parts else ""


def polarity_main(c):
    s = main_clause(c)
    p = sum(s.count(k) for k in POS)
    n = sum(s.count(k) for k in NEG)
    if p and n: return "混合"
    if p: return "吉"
    if n: return "凶"
    return "未判"


def feats(c):
    s0 = c["sanc"][0] if c.get("sanc") else {}
    return {"q": question_unit(c), "liuqin": s0.get("liuqin") or "无",
            "jiang": s0.get("jiang") or "无", "ke": (c.get("ke_types") or ["无"])[0],
            "kong": "空" if c.get("kongwang") else "不空"}


def vote(train, test, fs):
    overall = Counter(x["pol"] for x in train).most_common(1)[0][0]
    tab = defaultdict(Counter)
    for x in train:
        tab[tuple(x["f"][f] for f in fs)][x["pol"]] += 1
    preds = []
    for x in test:
        v = tab.get(tuple(x["f"][f] for f in fs))
        if not v:
            preds.append((overall, 0.0))
        else:
            lab, n = v.most_common(1)[0]
            preds.append((lab, n / sum(v.values())))
    return preds


def nb(train, test, fs):
    labels = sorted({x["pol"] for x in train})
    prior = Counter(x["pol"] for x in train); n = len(train)
    cond = {f: defaultdict(Counter) for f in fs}; vals = {f: set() for f in fs}
    for x in train:
        for f in fs:
            cond[f][x["pol"]][x["f"][f]] += 1; vals[f].add(x["f"][f])
    out = []
    for x in test:
        sc = {}
        for lab in labels:
            v = math.log((prior[lab] + 1) / (n + len(labels)))
            for f in fs:
                v += math.log((cond[f][lab][x["f"][f]] + 1) / (prior[lab] + len(vals[f])))
            sc[lab] = v
        mx = max(sc.values()); ex = {k: math.exp(v - mx) for k, v in sc.items()}; z = sum(ex.values())
        lab = max(sc, key=sc.get)
        out.append((lab, ex[lab] / z))
    return out


def selective(preds, test, targets=(1.0, 0.9, 0.7, 0.5)):
    order = sorted(range(len(preds)), key=lambda i: (-preds[i][1], i))
    out = {}
    for cov in targets:
        k = max(1, int(len(order) * cov))
        out[f"cov_{int(cov*100)}"] = round(sum(1 for i in order[:k] if preds[i][0] == test[i]["pol"]) / k, 3)
    return out


def eval_split(train, test):
    models = {"majority": [(Counter(x["pol"] for x in train).most_common(1)[0][0], 1.0) for _ in test],
              "matter": vote(train, test, ["q"]),
              "matter_object": vote(train, test, ["q", "liuqin"]),
              "matter_ke": vote(train, test, ["q", "ke"]),
              "matter_kong": vote(train, test, ["q", "kong"]),
              "nb": nb(train, test, ["q", "liuqin", "jiang", "ke", "kong"])}
    out = {}
    for k, p in models.items():
        out[k] = {"acc100": round(sum(1 for a, b in zip(p, test) if a[0] == b["pol"]) / len(test), 3),
                  "selective": selective(p, test)}
    return out


def main():
    d = json.load(open(CASES, encoding="utf-8"))
    rows = []
    for c in d["cases"]:
        c["q"] = question_unit(c); c["main"] = main_clause(c); c["pol"] = polarity_main(c)
        c["f"] = feats(c)
        if c["pol"] in ("吉", "凶", "混合"):
            rows.append(c)
    # 版本留出
    tr = [x for x in rows if x.get("source_file") != "liuren_duanan_435398.html"]
    te = [x for x in rows if x.get("source_file") == "liuren_duanan_435398.html"]
    # hash 70/30
    htr = []; hte = []
    for x in rows:
        num = int(re.search(r"(\d+)$", x["id"]).group(1))
        (htr if num % 10 < 7 else hte).append(x)
    out = {"meta": {"date": "2026-12-06", "source": CASES,
                    "scope": "对象相关模型；主结论第一句标签；事项单位；版本留出/within-text。",
                    "warning": "主结论标签仍是关键词启发式，不是人工逐条；版本留出非独立外部。"},
           "n": len(rows), "pol_dist": dict(Counter(x["pol"] for x in rows)),
           "question_dist": dict(Counter(x["q"] for x in rows)),
           "main_clause_examples": [{"id": x["id"], "q": x["q"], "pol": x["pol"], "main": x["main"][:100]}
                                    for x in rows[:12]],
           "edition_holdout": {"train": len(tr), "test": len(te),
                               "test_dist": dict(Counter(x["pol"] for x in te)),
                               "models": eval_split(tr, te) if tr and te else None},
           "hash_holdout": {"train": len(htr), "test": len(hte),
                            "test_dist": dict(Counter(x["pol"] for x in hte)),
                            "models": eval_split(htr, hte) if htr and hte else None}}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print("n", out["n"], "pol", out["pol_dist"], "q", out["question_dist"])
    print("edition", out["edition_holdout"]["train"], out["edition_holdout"]["test"], out["edition_holdout"]["test_dist"])
    print("edition models", out["edition_holdout"]["models"])
    print("hash models", out["hash_holdout"]["models"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
