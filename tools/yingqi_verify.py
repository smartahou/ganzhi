# -*- coding: utf-8 -*-
"""
应期独立验证流程 · 2026-12-03（修正版）

只比较“已写出的预测时间”与“已写出的结果时间”，不从卦象反推应期，
不把结果里的解释回写成预测，不把宽窗口/相对日命中记为精确。

修正要点：
  1. 同类型 token 必须比较取值；甲子日 ≠ 乙丑日。
  2. 相对日/相对年与具体干支比较时，必须有占问日期/占问年锚点；无锚点记 unverified。
  3. 相同集合（|P|>1）只记 same_set，不记 exact。
  4. 日支与完整干支日支持双向兼容（较弱，记 branch）。
  5. 任一实际 token 不可比较时，整例不得记 exact，至少 partial/abstain。
  6. 校验干支合法性、时间尺度、预测事项/实际事项一致性。

输入：research/oracle_cases/应期验证_种子_20261203.json
输出：research/oracle_cases/应期验证_结果_20261203.json

状态：
  exact           具体时间 token 相同，或经锚点换算后相同
  member          预测为多年/多月/多时集合，结果落在集合内（宽窗）
  same_set        预测集合与结果集合相同且 |P|>1（不记精确）
  branch          只匹配日支/年支（较弱）
  relative        只用“今日/明日/次日/次年”比较
  unverified      相对 token 与具体 token 比较但缺锚点
  partial         一部分实际 token 命中，另一部分不可比较或不相容
  miss            实际 token 与预测不相容
  abstain         没有可比较的时间 token
  event_mismatch  预测事项与实际事项不一致（时间巧合不记命中）
  invalid_ganzhi  干支不合法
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
REL_DAY = {"今日": 0, "本日": 0, "当日": 0, "明日": 1, "次日": 1, "翌日": 1}
REL_YEAR = {"今年": 0, "本年": 0, "次年": 1, "翌年": 1, "来年": 1}
NUM_MONTH = set("正二三四五六七八九十")

RANK = {"exact": 1, "member": 2, "same_set": 3, "relative": 4,
        "branch": 5, "unverified": 6, "miss": 7, "none": 8,
        "invalid": 0}


def gz_legal(gz):
    if not gz or len(gz) != 2:
        return False
    if gz[0] not in STEM or gz[1] not in BR:
        return False
    return (STEM.index(gz[0]) % 2) == (BR.index(gz[1]) % 2)


def gz_add(gz, n):
    if not gz_legal(gz):
        return None
    idx = next(i for i in range(60)
               if STEM[i % 10] == gz[0] and BR[i % 12] == gz[1])
    i = (idx + n) % 60
    return STEM[i % 10] + BR[i % 12]


def parse_token(raw):
    t = (raw or "").strip()
    if not t:
        return None
    if t in REL_DAY:
        return ("rel_day", REL_DAY[t])
    if t in REL_YEAR:
        return ("rel_year", REL_YEAR[t])
    if t.endswith("年"):
        s = t[:-1]
        if len(s) == 2 and s[0] in STEM and s[1] in BR:
            return ("year_gz", s) if gz_legal(s) else ("invalid", t)
        if len(s) == 1 and s in BR:
            return ("year_branch", s)
        if len(s) == 2 and all(c in BR for c in s):
            return ("year_set", s)
    if t.endswith("月"):
        s = t[:-1]
        if s in ("十一", "十二"):
            return ("month_num", s)
        if len(s) == 1 and s in BR:
            return ("month_branch", s)
        if len(s) == 2 and all(c in BR for c in s):
            return ("month_branch_set", s)
        if len(s) == 1 and s in NUM_MONTH:
            return ("month_num", s)
        if len(s) == 2 and all(c in NUM_MONTH for c in s):
            return ("month_num_set", s)
    if t.endswith("日"):
        s = t[:-1]
        if len(s) == 2 and s[0] in STEM and s[1] in BR:
            return ("day_gz", s) if gz_legal(s) else ("invalid", t)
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


def parse_question_day(s):
    if not s:
        return None
    found = re.findall(r"([%s])([%s])" % (STEM, BR), s)
    for stem, branch in reversed(found):
        if gz_legal(stem + branch):
            return stem + branch
    return None


def parse_question_year(s):
    if not s:
        return None
    m = re.search(r"([%s])([%s])年?" % (STEM, BR), s)
    if m and gz_legal(m.group(1) + m.group(2)):
        return m.group(1) + m.group(2)
    return None


def anchors_of(case):
    return {
        "day": parse_question_day(case.get("占问日期")),
        "year": parse_question_year(case.get("占问年")),
    }


def resolve_relative(tok, anchors):
    kind, val = tok
    if kind == "rel_day" and anchors.get("day"):
        return ("day_gz", gz_add(anchors["day"], val))
    if kind == "rel_year" and anchors.get("year"):
        return ("year_gz", gz_add(anchors["year"], val))
    return None


def same_or_miss(a, b):
    return "exact" if a == b else "miss"


def match_one(pred, act, anchors):
    pk, pv = pred
    ak, av = act
    if pk == "invalid" or ak == "invalid":
        return "invalid"

    # 相对 vs 相对
    if pk == ak and pk in ("rel_day", "rel_year"):
        return "relative" if pv == av else "miss"

    # 相对 vs 具体：必须有锚点
    if pk in ("rel_day", "rel_year") or ak in ("rel_day", "rel_year"):
        rp = resolve_relative(pred, anchors) if pk in ("rel_day", "rel_year") else pred
        ra = resolve_relative(act, anchors) if ak in ("rel_day", "rel_year") else act
        if rp is None or ra is None:
            return "unverified"
        return match_concrete(rp, ra)

    return match_concrete(pred, act)


def match_concrete(pred, act):
    pk, pv = pred
    ak, av = act
    if pk == ak:
        if pk in ("day_gz", "day_branch", "year_gz", "year_branch",
                  "month_branch", "month_num", "hour", "exam"):
            return "exact" if pv == av else "miss"
        if pk in ("year_set", "month_branch_set", "month_num_set", "hour_set"):
            ps, as_ = set(pv), set(av)
            if ps == as_ and len(ps) > 1:
                return "same_set"
            if as_ <= ps:
                return "member"
            return "miss"

    # 集合 vs 单值（双向）
    if ak == "year_branch" and pk == "year_set":
        return "member" if av in pv else "miss"
    if pk == "year_branch" and ak == "year_set":
        return "member" if pv in av else "miss"
    if ak == "month_branch" and pk == "month_branch_set":
        return "member" if av in pv else "miss"
    if pk == "month_branch" and ak == "month_branch_set":
        return "member" if pv in av else "miss"
    if ak == "month_num" and pk == "month_num_set":
        return "member" if av in pv else "miss"
    if pk == "month_num" and ak == "month_num_set":
        return "member" if pv in av else "miss"
    if ak == "hour" and pk == "hour_set":
        return "member" if av in pv else "miss"
    if pk == "hour" and ak == "hour_set":
        return "member" if pv in av else "miss"

    # 日支/年支与完整干支（双向，较弱）
    if ak == "day_branch" and pk == "day_gz":
        return "branch" if pv[1] == av else "miss"
    if pk == "day_branch" and ak == "day_gz":
        return "branch" if av[1] == pv else "miss"
    if ak == "year_branch" and pk == "year_gz":
        return "branch" if pv[1] == av else "miss"
    if pk == "year_branch" and ak == "year_gz":
        return "branch" if av[1] == pv else "miss"
    if ak == "year_branch" and pk == "year_set":
        return "member" if av in pv else "miss"
    if ak == "year_gz" and pk == "year_set":
        return "member" if av[1] in pv else "miss"
    if pk == "year_gz" and ak == "year_set":
        return "member" if pv[1] in av else "miss"

    fam = {
        "rel_day": "day", "day_gz": "day", "day_branch": "day",
        "rel_year": "year", "year_gz": "year", "year_branch": "year",
        "year_set": "year",
        "month_branch": "month", "month_branch_set": "month",
        "month_num": "month", "month_num_set": "month",
        "hour": "hour", "hour_set": "hour",
        "exam": "exam", "other": "other",
    }
    if fam.get(pk) != fam.get(ak):
        return "none"
    return "miss"


def compare(preds, acts, anchors, pred_event=None, act_event=None):
    ptoks = [t for t in (parse_token(x) for x in preds) if t]
    atoks = [t for t in (parse_token(x) for x in acts) if t]
    invalid = any(k == "invalid" for k, _ in ptoks + atoks)
    event_status = "unknown"
    if pred_event and act_event:
        event_status = "match" if str(pred_event).strip() == str(act_event).strip() else "mismatch"

    details, matched_idx = [], set()
    hits, misses, unverified, none = [], [], [], []
    has_rel = any(k in ("rel_day", "rel_year") for k, _ in ptoks + atoks)
    anchor_used = has_rel and bool(anchors.get("day") or anchors.get("year"))
    if ptoks and atoks:
        for a in atoks:
            best, best_i = "none", None
            for i, p in enumerate(ptoks):
                m = match_one(p, a, anchors)
                if m in RANK and (best == "none" or RANK[m] < RANK[best]):
                    best, best_i = m, i
            details.append({"actual": a[0] + ":" + str(a[1]), "match": best})
            if best in ("exact", "member", "same_set", "branch", "relative"):
                matched_idx.add(best_i)
                hits.append(best)
            elif best == "miss":
                misses.append(a[0] + ":" + str(a[1]))
            elif best == "unverified":
                unverified.append(a[0] + ":" + str(a[1]))
            else:
                none.append(a[0] + ":" + str(a[1]))
    unconfirmed = [p[0] + ":" + str(p[1]) for i, p in enumerate(ptoks)
                   if i not in matched_idx]

    if event_status == "mismatch":
        final = "event_mismatch"
    elif invalid:
        final = "invalid_ganzhi"
    elif not ptoks or not atoks:
        final = "abstain"
    elif misses and hits:
        final = "partial"
    elif misses:
        final = "miss"
    elif unverified:
        final = "unverified"
    elif none and hits:
        final = "partial"
    elif none:
        final = "abstain"
    elif "same_set" in hits:
        final = "same_set"
    elif "relative" in hits:
        final = "relative"
    elif "branch" in hits:
        final = "branch"
    elif "member" in hits:
        final = "member"
    elif hits and all(h == "exact" for h in hits):
        final = "exact"
    else:
        final = "partial"

    return {
        "time_status": final,
        "final_status": final,
        "event_status": event_status,
        "counted_as_exact": final == "exact",
        "anchor_used": anchor_used,
        "details": details,
        "unconfirmed_predicted": unconfirmed,
        "invalid_tokens": [k + ":" + str(v) for k, v in ptoks + atoks if k == "invalid"],
        "hits": hits,
    }


def evaluate_case(case):
    return compare(case.get("predicted"), case.get("actual"), anchors_of(case),
                   case.get("预测事项"), case.get("实际事项"))


def main():
    with open(SRC, encoding="utf-8") as f:
        D = json.load(f)
    rows = []
    for c in D.get("cases", []):
        r = evaluate_case(c)
        rows.append({
            "id": c.get("id"),
            "chapter": c.get("chapter"),
            "rule_version": c.get("rule_version"),
            "predicted": c.get("predicted"),
            "actual": c.get("actual"),
            "预测事项": c.get("预测事项"),
            "实际事项": c.get("实际事项"),
            **r,
            "note": c.get("note"),
        })

    order = ["exact", "member", "same_set", "branch", "relative",
             "unverified", "partial", "miss", "abstain",
             "event_mismatch", "invalid_ganzhi"]
    counts = {k: sum(1 for r in rows if r["final_status"] == k) for k in order}
    summary = {
        "n_seed": len(rows),
        "status_counts": counts,
        "n_counted_exact": sum(1 for r in rows if r["counted_as_exact"]),
        "n_event_mismatch": counts["event_mismatch"],
        "n_invalid_ganzhi": counts["invalid_ganzhi"],
        "n_anchor_used": sum(1 for r in rows if r["anchor_used"]),
        "note": "所有状态均不等于模型准确率；exact 仅指文本内时间可对齐；宽窗/相对日/同集合不计精确。",
    }
    payload = {
        "meta": {
            "date": "2026-12-03",
            "status": "seed_diagnostic_only",
            "scope": "应期 token 比较；种子为作者原断（多为野鹤），不是古法/野鹤各自生成的预测；不从卦象反推应期；不判吉凶；不作预测力结论。",
            "policy": D.get("meta", {}).get("rules", []),
            "legacy": "旧版结果保留在 research/oracle_cases/应期验证_结果_旧版_20261203.json",
        },
        "summary": summary,
        "rows": rows,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)

    print(json.dumps(summary, ensure_ascii=False, indent=1))
    for r in rows:
        print(r["id"], r["final_status"], "event", r["event_status"],
              "exact", r["counted_as_exact"], r["details"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
