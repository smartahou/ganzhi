# -*- coding: utf-8 -*-
"""六壬《断案》213 例：分类、同课异断、竞争基线 · 2026-12-05

数据：research/liuren_duanan_cases_20261205.json（4 版本合并去重，213 例，168 完整）。
本脚本：
  1) 补全分类（天时/宅墓/前程/终身/婚姻/胎产/财产/出行/行人/病症/六畜/亡盗/官讼/杂占）；
  2) 以判断文本关键词标注 吉/凶/混合/未判（启发式，不是作者原标签）；
  3) 同三传分组、同课体分组，统计异断；
  4) 空亡/课体/初传六亲/天将的描述统计；
  5) 冻结 70/30 拆分，比较多数类、分类别、课体、六亲、朴素贝叶斯；
     报告 100% 与 50/70/90% 覆盖率下的准确率。
这是 B 类原典判断复现，不是现实预测；留出仍在同一文本内，不是独立盲测。
输出：research/liuren_duanan_analysis_20261205.json
"""
import json
import math
import os
import re
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = os.path.join(ROOT, "research", "liuren_duanan_cases_20261205.json")
OUT = os.path.join(ROOT, "research", "liuren_duanan_analysis_20261205.json")

CAT_MAP = {"天時": "天时", "宅墓": "宅墓", "前程仕進": "前程仕进", "終身": "终身",
           "流年": "流年", "婚姻": "婚姻", "胎產子息": "胎产子息", "財產": "财产",
           "一課二事各斷式": "一课二事", "交易": "交易", "出行訪謁": "出行访谒",
           "行人音信": "行人音信", "病症": "病症", "六畜": "六畜", "亡盜": "亡盗",
           "官訟": "官讼", "雜占": "杂占"}
POS = ["吉", "利", "成", "得", "升", "中", "有孕", "生男", "生女", "安", "喜", "顺", "亨", "通", "旺"]
NEG = ["凶", "不利", "败", "失", "病", "死", "讼", "忧", "破", "亡", "损", "退", "难", "灾", "祸", "囚", "滞"]


def fill_category(c):
    cat = CAT_MAP.get(c.get("category"), c.get("category"))
    if cat:
        return cat
    s = (c.get("title") or "") + " " + (c.get("question") or "") + " " + (c.get("judgment") or "")[:80]
    rules = [
        ("天时", ["祈雪", "晴雨", "占雨", "占雪", "天时"]),
        ("宅墓", ["占宅", "宅", "墓", "坟", "屋"]),
        ("前程仕进", ["前程", "占官", "占选", "占科", "占试", "占职", "占差", "占任", "升"]),
        ("终身", ["终身", "一生"]),
        ("流年", ["流年", "本年"]),
        ("婚姻", ["占婚", "婚姻", "娶", "嫁"]),
        ("胎产子息", ["占胎", "占产", "孕", "子息", "生产"]),
        ("财产", ["占财", "财产", "求财", "店", "买卖"]),
        ("出行访谒", ["占出行", "出行", "访", "谒"]),
        ("行人音信", ["占行人", "音信", "书信", "归期"]),
        ("病症", ["占病", "病症", "病"]),
        ("六畜", ["占牛", "占马", "六畜", "犬", "猪"]),
        ("亡盗", ["占盗", "失物", "亡", "盗"]),
        ("官讼", ["占讼", "官事", "讼", "狱"]),
    ]
    for cat_name, kws in rules:
        if any(k in s for k in kws):
            return cat_name
    return "杂占"


def polarity(c):
    if fill_category(c) == "天时":
        return "天气"
    s = c.get("judgment") or ""
    p = sum(s.count(k) for k in POS)
    n = sum(s.count(k) for k in NEG)
    if p and n:
        return "混合"
    if p:
        return "吉"
    if n:
        return "凶"
    return "未判"


def first_ke(c):
    return c["ke_types"][0] if c.get("ke_types") else "无"


def first_sanc(c):
    return c["sanc"][0] if c.get("sanc") else {}


def feats(c):
    return {
        "category": fill_category(c),
        "ke": first_ke(c),
        "liuqin": first_sanc(c).get("liuqin") or "无",
        "jiang": first_sanc(c).get("jiang") or "无",
        "kong": "空" if c.get("kongwang") else "不空",
    }


def same_groups(cases, keyfn, label):
    g = defaultdict(list)
    for c in cases:
        k = keyfn(c)
        if k:
            g[k].append(c)
    groups = []
    for k, cs in g.items():
        if len(cs) < 2:
            continue
        qs = {fill_category(x) for x in cs}
        ps = {polarity(x) for x in cs}
        groups.append({
            "key": list(k) if isinstance(k, tuple) else k, "n": len(cs),
            "questions": sorted(qs), "polarities": sorted(ps),
            "different_question": len(qs) > 1, "different_polarity": len(ps) > 1,
            "examples": [{"id": x["id"], "title": x["title"], "question": x.get("question"),
                          "category": fill_category(x), "polarity": polarity(x),
                          "sanc": [y["gz"] for y in x.get("sanc", [])],
                          "judgment": (x.get("judgment") or "")[:120]} for x in cs[:5]],
        })
    groups.sort(key=lambda x: (-x["n"], x["key"] if isinstance(x["key"], str) else str(x["key"])))
    return {"label": label, "n_groups": len(groups),
            "n_diff_question": sum(1 for x in groups if x["different_question"]),
            "n_diff_polarity": sum(1 for x in groups if x["different_polarity"]),
            "groups": groups[:30]}


def vote_model(train, test, feat):
    overall = Counter((x["pol"] for x in train)).most_common(1)[0][0]
    tab = defaultdict(Counter)
    for x in train:
        tab[x["feats"][feat]][x["pol"]] += 1
    preds = []
    for x in test:
        v = tab.get(x["feats"][feat])
        if not v:
            preds.append((overall, 0.0))
        else:
            lab, n = v.most_common(1)[0]
            preds.append((lab, n / sum(v.values())))
    return preds


def vote_model2(train, test, feats):
    overall = Counter((x["pol"] for x in train)).most_common(1)[0][0]
    tab = defaultdict(Counter)
    for x in train:
        k = tuple(x["feats"][f] for f in feats)
        tab[k][x["pol"]] += 1
    preds = []
    for x in test:
        k = tuple(x["feats"][f] for f in feats)
        v = tab.get(k)
        if not v:
            preds.append((overall, 0.0))
        else:
            lab, n = v.most_common(1)[0]
            preds.append((lab, n / sum(v.values())))
    return preds


def nb_model(train, test, feats):
    labels = sorted({x["pol"] for x in train})
    prior = Counter(x["pol"] for x in train)
    n = len(train)
    cond = {f: defaultdict(Counter) for f in feats}
    vals = {f: set() for f in feats}
    for x in train:
        for f in feats:
            cond[f][x["pol"]][x["feats"][f]] += 1
            vals[f].add(x["feats"][f])
    preds = []
    for x in test:
        scores = {}
        for lab in labels:
            s = math.log((prior[lab] + 1) / (n + len(labels)))
            for f in feats:
                v = x["feats"][f]
                s += math.log((cond[f][lab][v] + 1) / (prior[lab] + len(vals[f])))
            scores[lab] = s
        # softmax
        mx = max(scores.values())
        ex = {k: math.exp(v - mx) for k, v in scores.items()}
        z = sum(ex.values())
        lab = max(scores, key=scores.get)
        preds.append((lab, ex[lab] / z))
    return preds


def selective(preds, test, targets=(1.0, 0.9, 0.7, 0.5)):
    order = sorted(range(len(preds)), key=lambda i: (-preds[i][1], i))
    out = {}
    for cov in targets:
        k = max(1, int(len(order) * cov))
        idx = order[:k]
        acc = sum(1 for i in idx if preds[i][0] == test[i]["pol"]) / k
        out[f"cov_{int(cov*100)}"] = round(acc, 3)
    return out


def main():
    payload = json.load(open(CASES, encoding="utf-8"))
    cases = payload["cases"]
    rows = []
    for c in cases:
        c["category2"] = fill_category(c)
        c["pol"] = polarity(c)
        c["feats"] = feats(c)
        rows.append(c)
    # 补分类后的分布
    cat_counts = Counter(c["category2"] for c in rows)
    pol_counts = Counter(c["pol"] for c in rows)
    # 同三传/同课体
    sanc_groups = same_groups(rows, lambda c: tuple(x["gz"] for x in c.get("sanc", [])) if len(c.get("sanc", [])) >= 2 else None, "same_sanc")
    ke_groups = same_groups(rows, lambda c: first_ke(c), "same_ke")
    # 描述统计
    def rate_by(key):
        d = defaultdict(lambda: [0, 0])
        for c in rows:
            if c["pol"] not in ("吉", "凶", "混合"):
                continue
            k = c["feats"][key] if key in c["feats"] else c.get(key)
            d[k][1] += 1
            if c["pol"] == "吉":
                d[k][0] += 1
        return {k: {"n": v[1], "吉": v[0], "rate": round(v[0] / v[1], 3)} for k, v in sorted(d.items(), key=lambda x: -x[1][1])}
    desc = {k: rate_by(k) for k in ("category", "ke", "liuqin", "jiang", "kong")}
    # 建模：只取 吉/凶/混合，排除天气/未判
    model_rows = [c for c in rows if c["pol"] in ("吉", "凶", "混合")]
    model_rows.sort(key=lambda c: c["id"])
    split = []
    for c in model_rows:
        num = int(re.search(r"(\d+)$", c["id"]).group(1))
        split.append((c, num % 10 < 7))
    train = [c for c, tr in split if tr]
    test = [c for c, tr in split if not tr]
    models = {}
    # 多数类
    overall = Counter(c["pol"] for c in train).most_common(1)[0][0]
    models["majority"] = ([(overall, 1.0) for _ in test], {})
    for name, feat in [("by_category", "category"), ("by_ke", "ke"),
                       ("by_liuqin", "liuqin"), ("by_jiang", "jiang")]:
        models[name] = (vote_model(train, test, feat), {})
    models["by_category_liuqin"] = (vote_model2(train, test, ["category", "liuqin"]), {})
    models["nb_all"] = (nb_model(train, test, ["category", "ke", "liuqin", "jiang", "kong"]), {})
    metrics = {}
    for name, (preds, _) in models.items():
        acc = sum(1 for p, c in zip(preds, test) if p[0] == c["pol"]) / len(test)
        metrics[name] = {"acc_100": round(acc, 3), "selective": selective(preds, test)}
    out = {
        "meta": {"date": "2026-12-05",
                 "source": CASES,
                 "scope": "213例《六壬断案》；分类补全；同三传/同课体异断；70/30 within-text 留出。",
                 "warning": "吉/凶/混合是关键词启发式标签，不是作者原标签；留出不是独立盲测；B类复现，不作现实预测。"},
        "n": len(rows), "complete_n": payload.get("complete_n"), "dup_n": payload.get("dup_n"),
        "category_counts": dict(cat_counts), "polarity_counts": dict(pol_counts),
        "same_sanc": sanc_groups, "same_ke": ke_groups, "descriptive": desc,
        "model_split": {"train": len(train), "test": len(test),
                        "train_pol": dict(Counter(c["pol"] for c in train)),
                        "test_pol": dict(Counter(c["pol"] for c in test))},
        "models": metrics,
        "model_labels": {name: {"test_pred": [p[0] for p in preds],
                                "test_conf": [round(p[1], 3) for p in preds]} for name, (preds, _) in models.items()},
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print("n", out["n"], "complete", out["complete_n"], "pol", out["polarity_counts"])
    print("cats", out["category_counts"])
    print("same_sanc groups", sanc_groups["n_groups"], "diff_pol", sanc_groups["n_diff_polarity"], "diff_q", sanc_groups["n_diff_question"])
    print("same_ke groups", ke_groups["n_groups"], "diff_pol", ke_groups["n_diff_polarity"])
    print("split", out["model_split"])
    print("models", metrics)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
