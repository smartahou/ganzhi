# -*- coding: utf-8 -*-
"""六壬预测时特征审计：只用盘式/事项/冻结规则生成特征（2026-12-06，批次 r4）

问题：semantic60 的 class_spirit / target_kong / rescue 是读完断语后人工编码的，
不一定能在预测时独立取得。本脚本：
1) 从 input_raw 解析日干支/月将/时/空亡/三传（盘式，预测时可得）；
2) 按事项→类神→三传/空亡/生扶的冻结规则生成特征；
3) 与 semantic60 的人工字段比对，量化“事后字段”与“预测时字段”的差异；
4) 用纯预测时特征重跑消融，和人工字段消融对照。

输出：research/liuren_prediction_time_audit_20261206.json
"""
import json
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEM = os.path.join(ROOT, "research", "liuren_semantic60_20261206.json")
IDX = os.path.join(ROOT, "research", "liuren_duanan_index_20261216.json")
UNI = os.path.join(ROOT, "research", "liuren_duanan_unified_20261216.json")
OUT = os.path.join(ROOT, "research", "liuren_prediction_time_audit_20261206_v2.json")

LIUQIN_NORM = {
    "官": "官", "鬼": "官", "官鬼": "官",
    "父": "父", "父母": "父",
    "子": "子", "子孙": "子", "子孫": "子",
    "兄": "兄", "兄弟": "兄",
    "财": "财", "財": "财", "妻": "财", "妻财": "财", "妻財": "财",
}


def norm_liuqin(x):
    return LIUQIN_NORM.get(x, x)

STEM = "甲乙丙丁戊己庚辛壬癸"
BRANCH = "子丑寅卯辰巳午未申酉戌亥"
LIUQIN = "财兄鬼父子妻"
COURSES = ["元首", "重审", "比用", "涉害", "遥克", "昴星", "别责", "八专", "伏吟", "返吟",
           "润下", "曲直", "炎上", "稼穑", "从革", "铸印", "乘轩", "知一", "励德", "六仪",
           "三奇", "斩关", "孤辰", "寡宿", "天网", "元胎", "不备", "斫轮", "赘婿", "出户",
           "登三天", "涉三渊", "顾祖", "闭口", "周遍", "华盖", "弹射", "三交", "高盖", "四绝",
           "芜淫", "佚女", "时遁", "六阴", "极阴", "三阳", "向三阳"]

# 事项/对象 → 类神（冻结规则；不是读断语后选）
TARGET = {
    "house": "父", "tomb": "父", "career": "官", "exam": "官", "health": "官",
    "lawsuit": "官", "wealth": "财", "spouse": "财", "child": "子", "parent": "父",
    "document": "父", "visit": "财", "travel": "财", "life": "日干", "weather": "其他",
}
GENERATOR = {"财": "子", "官": "财", "子": "兄", "父": "官", "兄": "父", "日干": "父"}
LIUHE = {"子": "丑", "丑": "子", "寅": "亥", "亥": "寅", "卯": "戌", "戌": "卯",
         "辰": "酉", "酉": "辰", "巳": "申", "申": "巳", "午": "未", "未": "午"}
LIUCHONG = {"子": "午", "午": "子", "丑": "未", "未": "丑", "寅": "申", "申": "寅",
            "卯": "酉", "酉": "卯", "辰": "戌", "戌": "辰", "巳": "亥", "亥": "巳"}

SANC_RE = re.compile(r"(财|兄|鬼|父|子|妻)\s*(空)?\s*([%s]?[%s])" % (STEM, BRANCH))
DAY_RE = re.compile(r"([%s][%s])日" % (STEM, BRANCH))
JIANG_RE = re.compile(r"([%s])将" % BRANCH)
HOUR_RE = re.compile(r"([%s])时" % BRANCH)
KONG_RE = re.compile(r"([%s]{2})空亡" % BRANCH)
LUO_RE = re.compile(r"([%s]{2})落空" % BRANCH)


def parse_chart(raw):
    first = (raw or "").splitlines()[0] if raw else ""
    day = DAY_RE.search(first)
    jiang = JIANG_RE.search(first)
    hour = HOUR_RE.search(first)
    kong = []
    luo = []
    for m in KONG_RE.finditer(first):
        kong.extend(list(m.group(1)))
    for m in LUO_RE.finditer(first):
        luo.extend(list(m.group(1)))
    kset = set(kong) | set(luo)
    ke = [c for c in COURSES if c in first]
    sanc = {}
    for line in (raw or "").splitlines():
        for pos in ("初", "中", "末"):
            if pos in sanc or pos not in line or len(line.strip()) > 40:
                continue
            m = SANC_RE.search(line)
            if not m:
                # look back up to 3 lines
                lines = (raw or "").splitlines()
                idx = lines.index(line)
                for j in range(idx - 1, max(-1, idx - 4), -1):
                    m = SANC_RE.search(lines[j])
                    if m:
                        break
            if m:
                sanc[pos] = {"liuqin": norm_liuqin(m.group(1)), "raw_liuqin": m.group(1),
                             "kong_flag": bool(m.group(2)),
                             "gz": m.group(3),
                             "branch": m.group(3)[-1],
                             "kong": bool(m.group(2)) or m.group(3)[-1] in kset}
    return {"day_gz": day.group(1) if day else None,
            "jiang": jiang.group(1) if jiang else None,
            "hour": hour.group(1) if hour else None,
            "kong": kong, "luo": luo, "ke_types": ke,
            "sanc": sanc, "sanc_complete": len(sanc) == 3}


def gen_features(item, chart):
    target = TARGET.get(item["object_type"], "其他")
    sanc = list(chart["sanc"].values())
    present = [s for s in sanc if s["liuqin"] == target]
    if target == "日干":
        present = []
        target_present = True
    else:
        target_present = bool(present)
    target_kong = any(s["kong"] for s in present) if present else None
    gen = GENERATOR.get(target)
    generator_present = any(s["liuqin"] == gen for s in sanc) if gen else None
    kong_rescue = None
    if target_kong and present:
        tbranches = {s["branch"] for s in present}
        kong_rescue = any(s["branch"] in LIUHE.get(b, "") or s["branch"] in LIUCHONG.get(b, "")
                          for s in sanc for b in tbranches)
    rescue = None
    if generator_present is not None or kong_rescue is not None:
        rescue = bool(generator_present or kong_rescue)
    return {"target_class": target, "target_present": target_present,
            "target_kong": target_kong, "generator": gen,
            "generator_present": generator_present, "kong_rescue": kong_rescue,
            "rescue": rescue, "n_sanc": len(sanc)}


def mode(xs, default="mixed"):
    return Counter(xs).most_common(1)[0][0] if xs else default


def evaluate(items, preds, labels):
    ok = [(p, it["author_label"]) for p, it in zip(preds, items) if it["author_label"] in labels]
    if not ok:
        return {"n": 0}
    acc = sum(1 for p, y in ok if p == y) / len(ok)
    per = {}
    for lab in labels:
        tp = sum(1 for p, y in ok if p == lab and y == lab)
        fp = sum(1 for p, y in ok if p == lab and y != lab)
        fn = sum(1 for p, y in ok if p != lab and y == lab)
        prec = tp / (tp + fp) if tp + fp else 0
        rec = tp / (tp + fn) if tp + fn else 0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0
        per[lab] = {"precision": prec, "recall": rec, "f1": f1, "support": sum(1 for _, y in ok if y == lab)}
    macro = sum(v["f1"] for v in per.values()) / len(per)
    return {"n": len(ok), "acc": acc, "macro_f1": macro, "per_class": per}


def loo_predict(items, fn):
    preds = []
    for i, it in enumerate(items):
        train = [x for j, x in enumerate(items) if j != i]
        preds.append(fn(train, it))
    return preds


def main():
    sem = json.load(open(SEM, encoding="utf-8"))["items"]
    idx = {r["cid"]: r for r in json.load(open(IDX, encoding="utf-8"))["rows"]}
    uni = {c["num"]: c for c in json.load(open(UNI, encoding="utf-8"))["cases"]}
    items = []
    for it in sem:
        num = idx[it["cid"]]["num"]
        raw = uni[num].get("input_raw") or ""
        chart = parse_chart(raw)
        gen = gen_features(it, chart)
        items.append({**it, "chart": chart, "gen": gen})
    # 一致性审计
    kong_pairs = [(it["target_kong"], it["gen"]["target_kong"]) for it in items
                  if it["gen"]["target_kong"] is not None]
    rescue_pairs = [(it["rescue"], it["gen"]["rescue"]) for it in items
                    if it["gen"]["rescue"] is not None]
    spirit_pairs = [(it["class_spirit"], it["gen"]["target_class"]) for it in items]
    agreement = {
        "target_kong": {"n": len(kong_pairs),
                        "agree": sum(1 for a, b in kong_pairs if a == b),
                        "manual_pos": sum(1 for a, b in kong_pairs if a == 1),
                        "gen_pos": sum(1 for a, b in kong_pairs if b == 1)},
        "rescue": {"n": len(rescue_pairs),
                   "agree": sum(1 for a, b in rescue_pairs if a == b),
                   "manual_pos": sum(1 for a, b in rescue_pairs if a == 1),
                   "gen_pos": sum(1 for a, b in rescue_pairs if b == 1)},
        "class_spirit": {"n": len(spirit_pairs),
                         "agree": sum(1 for a, b in spirit_pairs if a == b)},
        "sanc_complete": sum(1 for it in items if it["chart"]["sanc_complete"]),
    }
    for k, v in agreement.items():
        if k != "sanc_complete" and v["n"]:
            v["rate"] = v["agree"] / v["n"]
    # 只用 sanc 完整的样本做特征模型
    feat_items = [it for it in items if it["chart"]["sanc_complete"]]
    labels3 = ["pos", "neg", "mixed"]
    labels2 = ["pos", "neg"]

    def majority(train, it):
        return mode([x["author_label"] for x in train if x["author_label"] in labels3], "mixed")

    def matter(train, it):
        xs = [x["author_label"] for x in train if x["matter_group"] == it["matter_group"] and x["author_label"] in labels3]
        return mode(xs, majority(train, it))

    def course(train, it):
        xs = [x["author_label"] for x in train if x["course_type"] == it["course_type"] and x["author_label"] in labels3]
        return mode(xs, majority(train, it))

    def object_prior(train, it):
        xs = [x["author_label"] for x in train if x["object_type"] == it["object_type"] and x["author_label"] in labels3]
        return mode(xs, majority(train, it))

    def gen_spirit_prior(train, it):
        xs = [x["author_label"] for x in train if x["gen"]["target_class"] == it["gen"]["target_class"] and x["author_label"] in labels3]
        return mode(xs, majority(train, it))

    def gen_kong(train, it):
        return "neg" if it["gen"]["target_kong"] else majority(train, it)

    def gen_rescue(train, it):
        return "pos" if it["gen"]["rescue"] else majority(train, it)

    def gen_combined(train, it):
        if it["gen"]["rescue"]:
            return "pos"
        if it["gen"]["target_kong"]:
            return "neg"
        return majority(train, it)

    models = {"majority": majority, "matter_prior": matter, "course_prior": course,
              "object_prior": object_prior, "gen_spirit_prior": gen_spirit_prior,
              "gen_kong_rule": gen_kong, "gen_rescue_rule": gen_rescue,
              "gen_combined_rule": gen_combined}
    abl3, abl2 = {}, {}
    for name, fn in models.items():
        preds = loo_predict(feat_items, fn)
        abl3[name] = evaluate(feat_items, preds, labels3)
        preds_b = [p if p in labels2 else "neg" for p in preds]
        abl2[name] = evaluate(feat_items, preds_b, labels2)
    out = {
        "meta": {"date": "2026-12-06", "batch": "20261206_r4",
                 "source": "liuren_semantic60_20261206.json + input_raw 盘式",
                 "n": len(items), "n_sanc_complete": len(feat_items),
                 "scope": "只用盘式/事项/冻结规则生成特征；不读断语。",
                 "warning": "标签仍是人工作者判断；特征生成规则是冻结候选，不是唯一原典读法。"},
        "agreement": agreement,
        "items": [{"cid": it["cid"], "matter": it["matter_group"], "object": it["object_type"],
                   "manual_label": it["author_label"], "manual_spirit": it["class_spirit"],
                   "manual_kong": it["target_kong"], "manual_rescue": it["rescue"],
                   "chart": it["chart"], "gen": it["gen"]} for it in items],
        "ablation_feature_only_3class": abl3,
        "ablation_feature_only_binary": abl2,
        "note": "对照 semantic60 的人工字段消融：若 feature-only 模型不劣于人工字段模型，说明人工字段的增量不可在预测时取得。"
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("agreement", agreement)
    for name in models:
        print(name, "3c", round(abl3[name].get("acc", 0), 3),
              "macro", round(abl3[name].get("macro_f1", 0), 3),
              "2c", round(abl2[name].get("acc", 0), 3),
              "n", abl2[name].get("n"))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
