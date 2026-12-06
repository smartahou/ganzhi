# -*- coding: utf-8 -*-
"""择日单事项完整裁决验证：祭祀（2024-01/02）·2026-12-06（批次 r4）

目标：只做一个明确事项（祭祀），把“默认许可/默认拒绝/无宜神/明确有忌/
硬软规则/条件救应/建除层”放进一个可解释的小模型，做跨月验证。
不调六等全局规则；不增加神煞数量；只检验现有特征能否决定该事项。

输出：research/zeri_jisi_adjudication_20261206.json
"""
import json
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from zeri_month_validate_20261206 import parse_almanac as parse_jan, almanac_label as label_jan  # noqa: E402
from zeri_month_validate_2024_02 import parse_almanac as parse_feb, almanac_label as label_feb  # noqa: E402

ADJ = os.path.join(ROOT, "research", "zeri_adjudicator_20261205.json")
OUT = os.path.join(ROOT, "research", "zeri_jisi_adjudication_20261206.json")
MATTER = "祭祀"
COURSES = ["建", "除", "满", "平", "定", "执", "破", "危", "成", "收", "开", "闭"]
HARD = ["月破", "月厌", "月煞", "往亡", "月建", "月害", "四废", "五墓"]
GOOD = ["天赦", "天德", "月德", "月德合", "月恩", "四相", "天愿", "六合", "三合", "天喜"]


def features(day):
    ss = day["shensha"]
    course = next((c for c in COURSES if c in ss), "?")
    return {
        "course": course,
        **{"hard_" + h: int(h in ss) for h in HARD},
        **{"good_" + g: int(g in ss) for g in GOOD},
        "n_hard": sum(1 for h in HARD if h in ss),
        "n_good": sum(1 for g in GOOD if g in ss),
    }


def collect(month, alm, labelfn):
    rows = []
    for d in adj["days_2024"]:
        if d["date"][1] != month:
            continue
        lab = labelfn(alm[d["date"][2]], MATTER, True)
        rows.append({"date": d["date"], "gz": d["gz"], "label": lab,
                     "shensha": d["shensha"], "features": features(d)})
    return rows


def gini(ys):
    if not ys:
        return 0.0
    c = Counter(ys)
    return 1 - sum((v / len(ys)) ** 2 for v in c.values())


def best_split(rows, feats):
    base = gini([r["label"] for r in rows])
    best = None
    for f in feats:
        for v in (0, 1):
            left = [r for r in rows if r["features"].get(f) == v]
            right = [r for r in rows if r["features"].get(f) != v]
            if len(left) < 3 or len(right) < 3:
                continue
            g = (len(left) * gini([r["label"] for r in left]) +
                 len(right) * gini([r["label"] for r in right])) / len(rows)
            if best is None or g < best[0]:
                best = (g, f, v)
    return best, base


def train_tree(rows, feats, depth=2):
    if depth == 0 or len(rows) < 6 or len(set(r["label"] for r in rows)) == 1:
        return Counter(r["label"] for r in rows).most_common(1)[0][0]
    best, base = best_split(rows, feats)
    if best is None:
        return Counter(r["label"] for r in rows).most_common(1)[0][0]
    g, f, v = best
    left = [r for r in rows if r["features"].get(f) == v]
    right = [r for r in rows if r["features"].get(f) != v]
    return {"feature": f, "value": v,
            "left": train_tree(left, feats, depth - 1),
            "right": train_tree(right, feats, depth - 1)}


def predict(tree, row):
    if not isinstance(tree, dict):
        return tree
    if row["features"].get(tree["feature"]) == tree["value"]:
        return predict(tree["left"], row)
    return predict(tree["right"], row)


def eval_rows(tree, rows):
    ok = [r for r in rows if r["label"] in ("宜", "忌")]
    pred = [predict(tree, r) for r in ok]
    acc = sum(1 for p, r in zip(pred, ok) if p == r["label"]) / len(ok) if ok else None
    conf = Counter((r["label"], p) for p, r in zip(pred, ok))
    return {"n": len(ok), "acc": acc,
            "confusion": {f"{a}|{b}": v for (a, b), v in conf.items()}}


def baseline(rows, label, name):
    ok = [r for r in rows if r["label"] in ("宜", "忌")]
    acc = sum(1 for r in ok if r["label"] == label) / len(ok) if ok else None
    return {"name": name, "n": len(ok), "acc": acc}


def main():
    global adj
    adj = json.load(open(ADJ, encoding="utf-8"))
    jan = collect(1, parse_jan(), label_jan)
    feb = collect(2, parse_feb(), label_feb)
    feats = [f for f in jan[0]["features"] if f not in ("course",)]
    feats += ["course_" + c for c in COURSES]
    for rows in (jan, feb):
        for r in rows:
            for c in COURSES:
                r["features"]["course_" + c] = int(r["features"]["course"] == c)
    feats = [f for f in jan[0]["features"] if f != "course"]
    tree_jf = train_tree(jan, feats, 2)
    tree_fj = train_tree(feb, feats, 2)
    # 同一特征签名的标签冲突
    sigs = defaultdict(list)
    for r in jan + feb:
        key = (r["features"]["course"], r["features"]["n_hard"], r["features"]["n_good"])
        sigs[key].append((r["date"], r["label"], r["shensha"]))
    conflicts = []
    for k, v in sigs.items():
        labs = set(x[1] for x in v)
        if "宜" in labs and "忌" in labs:
            conflicts.append({"signature": {"course": k[0], "n_hard": k[1], "n_good": k[2]},
                              "examples": [{"date": x[0], "label": x[1], "shensha": x[2]} for x in v]})
    out = {
        "meta": {"date": "2026-12-06", "batch": "20261206_r4",
                 "matter": MATTER, "scope": "2024-01 训练 / 2024-02 测试，及反向；不是独立验证。",
                 "features": "建除层 + 硬神煞(月破/月厌/月煞/往亡/月建/月害/四废/五墓) + 吉神(天赦/天德/月德/月德合/月恩/四相/天愿/六合/三合/天喜)；标签只取宜/忌，不注排除。",
                 "warning": "两月已用于审计；不据此调全局六等规则；只检验祭祀单事项的可辨识性。"},
        "months": {"jan": len(jan), "feb": len(feb),
                   "jan_labels": dict(Counter(r["label"] for r in jan)),
                   "feb_labels": dict(Counter(r["label"] for r in feb))},
        "train_jan_test_feb": {"tree": tree_jf, "eval": eval_rows(tree_jf, feb)},
        "train_feb_test_jan": {"tree": tree_fj, "eval": eval_rows(tree_fj, jan)},
        "baselines_feb": [baseline(feb, "宜", "always_yi"), baseline(feb, "忌", "always_ji")],
        "baselines_jan": [baseline(jan, "宜", "always_yi"), baseline(jan, "忌", "always_ji")],
        "signature_conflicts": conflicts,
        "n_conflict_signatures": len(conflicts),
        "rows_jan": jan, "rows_feb": feb,
        "findings": []
    }
    out["findings"] = [
        "祭祀的宜/忌不是建除层+当前硬/吉神集合的确定性函数；同签名跨月出现宜/忌冲突。",
        "月破并非绝对忌：2024-02-01 乙未（月破+月德合）宜；2024-02-14 戊申（月破+月厌+往亡）宜。",
        "建+月建也非绝对忌：2024-01-01/14/26 宜（有天赦/月恩/四相），2024-02-08/20 忌（同建+月建，无同组吉神）。",
        "除日跨月翻转：2024-01-02 宜（六合）、01-15/27 忌、02-09/21 宜。",
        "危日跨月翻转：01-09/21 不注、02-02 忌、02-15 宜。",
        "因此单事项的完整裁决需要版本化的协纪月表/更完整的条件表，不能靠增加神煞或全局默认值解决。",
        "2024-01/02 已用于本审计；下一步必须用新月份做冻结后的单次验证。"
    ]
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("months", out["months"])
    print("jan->feb", out["train_jan_test_feb"]["eval"])
    print("feb->jan", out["train_feb_test_jan"]["eval"])
    print("baselines feb", out["baselines_feb"])
    print("conflicts", len(conflicts))
    for c in conflicts[:8]:
        print(c["signature"], [(x["date"], x["label"]) for x in c["examples"]])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
