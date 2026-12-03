# -*- coding: utf-8 -*-
"""
应期独立验证流程 · 2026-12-03

只比较“已写出的预测时间”与“已写出的结果时间”，不从卦象反推应期，
不把结果里的解释回写成预测，不把宽窗口命中记为精确。

输入：research/oracle_cases/应期验证_种子_20261203.json
输出：research/oracle_cases/应期验证_结果_20261203.json

状态：
  exact    具体时间 token 相同（干支日/单支日/月/年/时）
  branch   预测为干支日、结果只给日支（较弱）
  member   预测为多年/多月/多时集合，结果落在集合内（宽窗）
  relative 只用“今日/明日/次日”相对日比较（不能确认具体日）
  partial  一部分实际时间命中、另一部分与预测不相容
  miss     结果 token 与预测不相容
  abstain  没有可比较的时间 token（如只断地点）
"""

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "oracle_cases",
                   "应期验证_种子_20261203.json")
OUT = os.path.join(ROOT, "research", "oracle_cases",
                   "应期验证_结果_20261203.json")

STEM = "甲乙丙丁戊己庚辛壬癸"
BR = "子丑寅卯辰巳午未申酉戌亥"
REL = {"今日": 0, "本日": 0, "当日": 0, "明日": 1, "次日": 1, "翌日": 1}
REL_YEAR = {"今年": 0, "本年": 0, "次年": 1, "翌年": 1, "来年": 1}
NUM_MONTH = set("正二三四五六七八九十")


def parse_token(t):
    t = (t or "").strip()
    if not t:
        return None
    if t in REL:
        return ("rel", REL[t])
    if t in REL_YEAR:
        return ("rel_year", REL_YEAR[t])
    if t.endswith("年"):
        s = t[:-1]
        if len(s) == 2 and s[0] in STEM and s[1] in BR:
            return ("year_gz", s)
        if len(s) == 1 and s in BR:
            return ("year_branch", s)
        if len(s) == 2 and all(c in BR for c in s):
            return ("year_set", s)
    if t.endswith("月"):
        s = t[:-1]
        if len(s) == 1 and s in BR:
            return ("month", s)
        if len(s) == 2 and all(c in BR for c in s):
            return ("month_set", s)
        if len(s) == 1 and s in NUM_MONTH:
            return ("month_num", s)
        if len(s) == 2 and all(c in NUM_MONTH for c in s):
            return ("month_num_set", s)
    if t.endswith("日"):
        s = t[:-1]
        if len(s) == 2 and s[0] in STEM and s[1] in BR:
            return ("day_gz", s)
        if len(s) == 1 and s in BR:
            return ("day_branch", s)
    if t.endswith("时"):
        s = t[:-1]
        if len(s) == 1 and s in BR:
            return ("hour", s)
        if len(s) == 2 and all(c in BR for c in s):
            return ("hour_set", s)
    if t.endswith("科"):
        return ("exam", t)
    return ("other", t)


def family(k):
    if k in ("year_gz", "year_branch", "year_set", "rel_year"):
        return "year"
    if k in ("month", "month_set", "month_num", "month_num_set"):
        return "month"
    if k in ("day_gz", "day_branch", "rel"):
        return "day"
    if k in ("hour", "hour_set"):
        return "hour"
    return k


def match_one(pred, act):
    """返回 exact / member / branch / relative / miss / none。"""
    pk, pv = pred
    ak, av = act
    if pk == ak:
        if pk == "rel":
            return "relative" if av == pv else "miss"
        return "exact"
    if ak == "year_branch":
        if pk == "year_set" and av in pv:
            return "member"
        if pk == "year_gz" and pv[1] == av:
            return "branch"
        if pk == "rel_year":
            return "relative"
    if ak == "month" and pk == "month_set" and av in pv:
        return "member"
    if ak == "month_num" and pk == "month_num_set" and av in pv:
        return "member"
    if ak == "hour" and pk == "hour_set" and av in pv:
        return "member"
    if ak == "day_branch" and pk == "day_gz" and pv[1] == av:
        return "branch"
    if ak == "rel":
        if pk == "rel":
            return "relative" if av == pv else "miss"
        return "relative"
    if ak == "other" or pk == "other":
        return "none"
    if family(pk) != family(ak):
        return "none"
    return "miss"


def compare(preds, acts):
    preds = [p for p in (parse_token(x) for x in preds) if p]
    acts = [a for a in (parse_token(x) for x in acts) if a]
    if not preds or not acts:
        return "abstain", [], [], "缺少可比较时间 token"
    rank = {"relative": 4, "branch": 3, "member": 2, "exact": 1}
    details, matched_idx = [], set()
    matched_rank = 0
    misses = []
    unpredicted = []
    for a in acts:
        best = "none"
        best_i = None
        for i, p in enumerate(preds):
            m = match_one(p, a)
            if m == "miss":
                if best == "none":
                    best = "miss"
            elif m in rank and (best in ("none", "miss") or rank[m] < rank[best]):
                best = m
                best_i = i
        details.append({"actual": a[0] + ":" + str(a[1]), "match": best})
        if best in rank:
            matched_idx.add(best_i)
            matched_rank = max(matched_rank, rank[best])
        elif best == "miss":
            misses.append(a[0] + ":" + str(a[1]))
        else:
            unpredicted.append(a[0] + ":" + str(a[1]))
    unconfirmed = [p[0] + ":" + str(p[1]) for i, p in enumerate(preds)
                   if i not in matched_idx]
    if not matched_idx:
        if misses:
            return "miss", details, unconfirmed, "实际时间与预测不相容"
        return "abstain", details, unconfirmed, "无可比较时间 token"
    if misses:
        return "partial", details, unconfirmed, "部分实际时间与预测不相容"
    inv = {1: "exact", 2: "member", 3: "branch", 4: "relative"}
    return inv[matched_rank], details, unconfirmed, ""


with open(SRC, encoding="utf-8") as f:
    D = json.load(f)

rows = []
for c in D.get("cases", []):
    status, details, unconfirmed, err = compare(c.get("predicted"), c.get("actual"))
    rows.append({
        "id": c.get("id"),
        "chapter": c.get("chapter"),
        "rule_version": c.get("rule_version"),
        "predicted": c.get("predicted"),
        "actual": c.get("actual"),
        "status": status,
        "matches": details,
        "unconfirmed_predicted": unconfirmed,
        "coverage": len(c.get("predicted") or []),
        "note": c.get("note") or err,
    })

order = ["exact", "member", "branch", "relative", "partial", "miss", "abstain"]
counts = {k: sum(1 for r in rows if r["status"] == k) for k in order}
by_rule = {}
for r in rows:
    by_rule.setdefault(r["rule_version"], {}).setdefault(r["status"], 0)
    by_rule[r["rule_version"]][r["status"]] += 1

summary = {
    "n_seed": len(rows),
    "status_counts": counts,
    "by_rule_version": by_rule,
    "n_exact": counts["exact"],
    "n_member": counts["member"],
    "n_weak": counts["branch"] + counts["relative"],
    "n_partial_or_miss": counts["partial"] + counts["miss"],
    "note": "种子为人工摘录的明确时间短语；exact/member/branch/relative 均不等于模型准确率；宽窗口命中不计精确。",
}

payload = {
    "meta": {
        "date": "2026-12-03",
        "status": "seed_diagnostic_only",
        "scope": "应期 token 比较；种子为作者原断（多为野鹤），不是古法/野鹤各自生成的预测；不从卦象反推应期；不判吉凶；不作预测力结论。",
        "policy": D.get("meta", {}).get("rules", []),
    },
    "summary": summary,
    "rows": rows,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

print(json.dumps(summary, ensure_ascii=False, indent=1))
for r in rows:
    print(r["id"], r["status"], r["matches"], "unconfirmed", r["unconfirmed_predicted"])
print("wrote", OUT)
