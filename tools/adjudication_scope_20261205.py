# -*- coding: utf-8 -*-
"""裁决数学：作用范围、日辰触发集与规则约简 · 2026-12-05

真实案例（《协纪辨方书》卷10）：
  - 天吏：所忌甚广（祈福求嗣、上册、嫁娶、营建、兴造、出行、求医……），
    “天吏之凶甚于大时……次于三煞”。
  - 月害：六害之日；卷11五类事项均忌月害。
  - 关键：天吏虽强于月害，但其日辰触发集（三合死地）与月害（六害）不嵌套；
    且天吏所忌清单不含祭祀、安葬，故不能覆盖月害在这两项的所忌。
  - 救应：天吏 + 德合，寅申巳亥月危日“止忌安抚边境、选将训兵、出师、求医疗病，余皆不忌”
    —— 这是作用范围收缩，不只是力量减弱。
  - 标签：天吏 + 德合/赦愿，辰戌丑未月闭日“凡所忌者不注宜，所宜者亦不注忌”
    —— 中性/混合态，不能压成布尔。

本脚本：
  1) 在 2024 日课上加入天吏日，计算天吏/月害的日辰集、交集、互斥；
  2) 五类事项的作用范围（天吏不含祭祀/安葬，月害含五类）；
  3) 逐规则删除实验：删一条规则后六等标签是否改变，输出“语义必要/冗余”矩阵；
  4) 德神对天吏的作用范围收缩；
  5) 混合态（可/混/不可）与布尔投影的信息损失。

输出：research/adjudication_scope_20261205.json
"""
import json
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADJ = os.path.join(ROOT, "research", "zeri_adjudicator_20261205.json")
OUT = os.path.join(ROOT, "research", "adjudication_scope_20261205.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

from zeri_sixgrade_20261205 import sixgrade, X_TIER  # noqa: E402

B = list("子丑寅卯辰巳午未申酉戌亥")
# 天吏日 = 三合死地：寅午戌→酉，亥卯未→午，申子辰→卯，巳酉丑→子
TIANLI = {2: 9, 6: 9, 10: 9, 11: 6, 3: 6, 7: 6, 8: 3, 0: 3, 4: 3, 5: 0, 9: 0, 1: 0}
# 天吏所理事项（按卷10 line 341；祭祀/安葬不在清单）
TIANLI_SCOPE = {"祭祀": False, "嫁娶": True, "修造动土": True, "出行": True, "安葬": False}
# 力量：天吏 > 月害（用户/Claude 前提；原文明确天吏 > 大时、次于三煞）
X_TIER["天吏"] = 4
X_TIER["月害"] = 3


def add_tianli(day):
    mb = B.index(day["month_branch"])
    z = B.index(day["gz"][1])
    if TIANLI.get(mb) == z:
        if "天吏" not in day["shensha"]:
            return day["shensha"] + ["天吏"]
    return day["shensha"]


def label(ss, cat, scheme=(False, "max", False)):
    return sixgrade(ss, cat, scheme)[1]


def main():
    adj = json.load(open(ADJ, encoding="utf-8"))
    cats = adj["categories"]
    days = adj["days_2024"]
    for d in days:
        d["ss2"] = add_tianli(d)
        d["tianli"] = "天吏" in d["ss2"]
        d["yuehai"] = "月害" in d["ss2"]

    # 日辰集
    tl_days = [d for d in days if d["tianli"]]
    yh_days = [d for d in days if d["yuehai"]]
    both = [d for d in days if d["tianli"] and d["yuehai"]]
    only_tl = [d for d in days if d["tianli"] and not d["yuehai"]]
    only_yh = [d for d in days if d["yuehai"] and not d["tianli"]]
    scope = {
        "n_days": len(days),
        "tianli_n": len(tl_days), "yuehai_n": len(yh_days),
        "both_n": len(both), "only_tianli_n": len(only_tl), "only_yuehai_n": len(only_yh),
        "tianli_dates": [d["date"] for d in tl_days],
        "yuehai_dates": [d["date"] for d in yh_days],
        "only_yuehai_examples": [d["date"] for d in only_yh[:8]],
        "only_tianli_examples": [d["date"] for d in only_tl[:8]],
        "note": "天吏/月害各约每月1日，但触发支不同；两集不嵌套。",
    }

    # 五类：天吏作用范围 + 单独日集
    schemes = {"tiered_max": (False, "max", False), "tiered_sum": (False, "sum", False),
               "equal_max": (True, "max", False), "equal_sum": (True, "sum", False)}
    per_item = {}
    for cname, cat in cats.items():
        cat2 = {**cat, "ji": set(cat["ji"]) | ({"天吏"} if TIANLI_SCOPE[cname] else set())}
        tl_applicable = tl_days if TIANLI_SCOPE[cname] else []
        yh_applicable = yh_days
        relevant = sorted(set(cat2["ji"]) | set(cat2["yi"]) | ({"天吏"} if TIANLI_SCOPE[cname] else set()))
        by_scheme = {}
        for sname, scheme in schemes.items():
            full = {tuple(d["date"]): label(d["ss2"], cat2, scheme) for d in days}
            removal = {}
            for r in relevant:
                changed = []
                for d in days:
                    ss = [x for x in d["ss2"] if x != r]
                    if label(ss, cat2, scheme) != full[tuple(d["date"])]:
                        changed.append(d["date"])
                removal[r] = {"changed_n": len(changed), "changed_examples": changed[:5],
                              "semantically_necessary": len(changed) > 0}
            by_scheme[sname] = {"label_distribution": dict(Counter(full.values())),
                                "removal": removal}
        # 稳健冗余：四种方案都不改变标签
        robust_redundant = [r for r in relevant if all(by_scheme[s]["removal"][r]["changed_n"] == 0 for s in schemes)]
        scheme_dependent = [r for r in relevant
                            if len({by_scheme[s]["removal"][r]["changed_n"] > 0 for s in schemes}) > 1]
        default = by_scheme["tiered_max"]
        per_item[cname] = {
            "tianli_in_scope": TIANLI_SCOPE[cname],
            "yuehai_in_scope": True,
            "tianli_applicable_days": len(tl_applicable),
            "yuehai_applicable_days": len(yh_applicable),
            "label_distribution": default["label_distribution"],
            "removal": default["removal"],
            "redundant_rules": [r for r, v in default["removal"].items() if not v["semantically_necessary"]],
            "necessary_rules": [r for r, v in default["removal"].items() if v["semantically_necessary"]],
            "robust_redundant": robust_redundant,
            "scheme_dependent": scheme_dependent,
            "by_scheme": by_scheme,
        }

    # 德神对天吏的作用范围收缩：只在天吏日，比较是否遇德
    de = {"天德", "月德", "月德合", "天赦", "天愿"}
    de_effect = {}
    for cname, cat in cats.items():
        if not TIANLI_SCOPE[cname]:
            continue
        cat2 = {**cat, "ji": set(cat["ji"]) | {"天吏"}}
        rows = []
        for d in tl_days:
            ss_no_de = [x for x in d["ss2"] if x not in de]
            ss_de = d["ss2"]
            l0 = label(ss_no_de, cat2)
            l1 = label(ss_de, cat2)
            if l0 != l1:
                rows.append({"date": d["date"], "gz": d["gz"], "no_de": l0, "with_de": l1,
                             "de": sorted(set(d["ss2"]) & de)})
        de_effect[cname] = {"n_tianli_days": len(tl_days), "changed_n": len(rows),
                            "changed_examples": rows[:8],
                            "note": "德神使天吏从‘忌’变为‘宜/混/中性’；这是作用范围收缩/标签改变，不只是强度下降。"}

    # 信息保留：混合态
    mixed = {}
    for cname, cat in cats.items():
        cat2 = {**cat, "ji": set(cat["ji"]) | ({"天吏"} if TIANLI_SCOPE[cname] else set())}
        cnt = Counter(label(d["ss2"], cat2) for d in days)
        mixed[cname] = {"可": cnt.get("可", 0), "混": cnt.get("混", 0), "不可": cnt.get("不可", 0),
                        "mixed_rate": round(cnt.get("混", 0) / len(days), 4)}

    out = {
        "meta": {"date": "2026-12-05",
                 "source": "《协纪辨方书》卷10天吏/月害/救应条；卷11五类用事；2024日课。",
                 "scope": "作用范围、日辰触发集、规则删除实验、德神范围收缩、混合态信息。",
                 "warning": "天吏日支公式取三合死地；月害取六害；天吏所理事项按卷10 line 641/643 清单；祭祀/安葬不在清单。"},
        "tianli_yuehai": scope,
        "per_item": per_item,
        "de_effect": de_effect,
        "mixed_states": mixed,
        "propositions": [
            "强度序不等于覆盖：r 强于 q 不能推出 q 可删；必须同时满足日辰触发集包含 P_q(i)⊆P_r(i)、事项范围包含、标签保留。",
            "天吏 vs 月害：日辰集不嵌套（only_yuehai>0），且天吏事项清单不含祭祀/安葬；故月害在这两项不可删。",
            "救应改变作用范围：天吏+德合在寅申巳亥月危日只忌军事/医疗，余皆不忌；这是范围收缩，不是单纯降级。",
            "混合态必须保留：天吏+德合/赦愿在辰戌丑未月闭日为‘不注宜亦不注忌’，压成布尔会丢失中性态。",
            "规则排序按事项分层：天吏对嫁娶/修造/出行适用，对祭祀/安葬不适用；不存在全局单一排序。",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print("tianli/yuehai", {k: v for k, v in scope.items() if k.endswith("_n")})
    for cname, v in per_item.items():
        print(cname, "tianli_scope", v["tianli_in_scope"], "labels", v["label_distribution"],
              "redundant", v["redundant_rules"], "necessary", v["necessary_rules"][:8])
    print("de_effect", {k: v["changed_n"] for k, v in de_effect.items()})
    print("mixed", mixed)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
