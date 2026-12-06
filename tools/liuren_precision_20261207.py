# -*- coding: utf-8 -*-
"""六壬精准占验：死亡/痊愈的二分类与特异性审计（2026-12-07，批次 r10）

数据：liuren_duanan_deepseek_213_20261206.json 的 outcome 字段。
只取 outcome 明确含死亡或痊愈的案例；不用 judgment 里的预测词作标签。
这是 B 类（记录结果复现），不是 C 类现实预测。

任务：从盘式特征预测记录结果 death/recover；比较多数类、决策 stump、朴素贝叶斯、传统规则。
"""
import json
import os
import re
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "liuren_duanan_deepseek_213_20261206.json")
OUT = os.path.join(ROOT, "research", "liuren_precision_20261207.json")

NORM = {"官": "官", "鬼": "官", "父": "父", "父母": "父", "子": "子", "子孙": "子",
        "兄": "兄", "兄弟": "兄", "财": "财", "財": "财", "妻": "财"}


def norm(x):
    return NORM.get(x, x)


def label(c):
    o = " ".join(c.get("outcome") or [])
    if any(k in o for k in ["死", "亡", "不救", "殂"]):
        return "death"
    if any(k in o for k in ["愈", "安", "不死", "无事", "生"]):
        return "recover"
    return None


def features(c):
    sanc = c.get("sanc") or []
    liu = [norm(s.get("liuqin")) for s in sanc if s.get("liuqin")]
    jiang = [s.get("jiang") for s in sanc if s.get("jiang")]
    ke = c.get("ke_types") or []
    return {
        "guan": int("官" in liu), "fu": int("父" in liu), "zi": int("子" in liu),
        "cai": int("财" in liu), "xiong": int("兄" in liu),
        "kong_n": sum(1 for s in sanc if s.get("kong")) if sanc else 0,
        "n_sanc": len(sanc),
        "baihu": int("虎" in jiang), "she": int("蛇" in jiang),
        "xuanwu": int("玄" in jiang), "qinglong": int("龍" in jiang or "龙" in jiang),
        "liuhe": int("六" in jiang), "chang": int("常" in jiang),
        "taiyin": int("陰" in jiang or "阴" in jiang), "tianhou": int("后" in jiang or "後" in jiang),
        "ke_元首": int("元首" in ke), "ke_重审": int("重审" in ke or "重審" in ke),
        "ke_比用": int("比用" in ke), "ke_涉害": int("涉害" in ke),
        "ke_伏吟": int("伏吟" in ke), "ke_返吟": int("返吟" in ke),
        "matter_宅": int(c.get("category") == "宅墓"), "matter_终身": int(c.get("category") == "终身"),
        "matter_杂": int(c.get("category") == "杂占"),
    }


def spec_score(text):
    # 粗粒度具体性：日期/时间/数量词
    pats = [r"\d+日", r"[一二三四五六七八九十]+日", r"\d+月", r"[正二三四五六七八九十]+月",
            r"\d+年", r"[一二三四五六七八九十]+年", r"\d+岁", r"[一二三四五六七八九十]+岁",
            r"\d+寸", r"\d+人", r"\d+口", r"\d+两", r"\d+里"]
    s = 0
    for p in pats:
        s += len(re.findall(p, text or ""))
    return s


def main():
    d = json.load(open(SRC, encoding="utf-8"))["cases"]
    rows = []
    for c in d:
        lab = label(c)
        if not lab:
            continue
        rows.append({"id": c["id"], "title": c.get("title"), "label": lab,
                     "features": features(c), "outcome": " ".join(c.get("outcome") or []),
                     "judgment": c.get("judgment") or "",
                     "spec": spec_score(c.get("judgment") or "")})
    # 特征名
    feat_names = list(rows[0]["features"].keys())
    # 多数类
    def acc(preds):
        ok = [(p, r["label"]) for p, r in zip(preds, rows)]
        return sum(1 for p, y in ok if p == y) / len(ok)
    majority = Counter(r["label"] for r in rows).most_common(1)[0][0]
    base = acc([majority] * len(rows))
    # 决策 stump LOO
    def stump_loo():
        preds = []
        for i, test in enumerate(rows):
            train = [r for j, r in enumerate(rows) if j != i]
            best = None
            for f in feat_names:
                for val in (0, 1):
                    # 若 feature==val 预测 death，否则 recover
                    correct = sum(1 for r in train if (("death" if r["features"][f] == val else "recover") == r["label"]))
                    if best is None or correct > best[0]:
                        best = (correct, f, val)
            _, f, val = best
            preds.append("death" if test["features"][f] == val else "recover")
        return preds
    stump = stump_loo()
    # 朴素贝叶斯（Bernoulli, Laplace）
    def nb_loo():
        preds = []
        for i, test in enumerate(rows):
            train = [r for j, r in enumerate(rows) if j != i]
            classes = ["death", "recover"]
            prior = {c: (sum(1 for r in train if r["label"] == c) + 1) / (len(train) + 2) for c in classes}
            post = {}
            for c in classes:
                p = prior[c]
                for f in feat_names:
                    # Bernoulli: P(f=1|c) and P(f=0|c)
                    ones = sum(1 for r in train if r["label"] == c and r["features"][f] == 1)
                    p1 = (ones + 1) / (sum(1 for r in train if r["label"] == c) + 2)
                    p *= p1 if test["features"][f] == 1 else (1 - p1)
                post[c] = p
            preds.append(max(post, key=post.get))
        return preds
    nb = nb_loo()
    # 传统规则（候选）
    def rule(r):
        f = r["features"]
        # 官鬼+白虎/蛇，且无子孙 → death；子孙+官不现/空 → recover；否则多数
        if f["guan"] and (f["baihu"] or f["she"]) and not f["zi"]:
            return "death"
        if f["zi"] and (not f["guan"] or f["kong_n"] > 0):
            return "recover"
        return majority
    rule_pred = [rule(r) for r in rows]
    # 分组
    def group(label):
        return [r for r in rows if r["label"] == label]
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r10",
                 "source": "liuren_duanan_deepseek_213_20261206.json outcome 字段",
                 "scope": "死亡/痊愈 B 类结果复现；不是 C 类现实预测。",
                 "warning": "样本为古籍选录，死亡率高，非自然基率；不能据此估计现实准确率。"},
        "n": len(rows), "counts": dict(Counter(r["label"] for r in rows)),
        "majority": {"class": majority, "acc": base},
        "stump_loo": {"acc": acc(stump), "preds": stump},
        "nb_loo": {"acc": acc(nb), "preds": nb},
        "rule": {"acc": acc(rule_pred), "preds": rule_pred},
        "specificity": {
            "death_mean": round(sum(r["spec"] for r in group("death")) / max(1, len(group("death"))), 3),
            "recover_mean": round(sum(r["spec"] for r in group("recover")) / max(1, len(group("recover"))), 3),
            "note": "日期/数量词计数；粗粒度，不是信息量严格度量。"
        },
        "rows": rows,
        "findings": [
            "死亡/痊愈样本死亡占多数，多数类基线已很高；模型必须显著超过该基线才算增量。",
            "决策 stump/NB/传统规则若不超过多数类，说明盘式特征未提供可复现的增量。",
            "古籍选录死亡率高、失败案例可能被省略；不能把样本内命中当现实预测。",
            "具体性分数用于比较，不是信息论度量；需独立编解码。",
            "本实验是 B 类；C 类需要独立现实数据与预注册。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("n", len(rows), "counts", out["counts"])
    print("majority", base, "stump", acc(stump), "nb", acc(nb), "rule", acc(rule_pred))
    print("specificity", out["specificity"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
