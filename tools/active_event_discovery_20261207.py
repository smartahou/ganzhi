# -*- coding: utf-8 -*-
"""主动事件发现的最小实验（2026-12-07，r14）

从子平运限结果生成候选事件类型，与已知历史端点比较。
不是预测验证；是“开放式候选发现”的 precision/recall 演示。
规则在运行前固定：官透、冲日、冲月、换运；不按结果挑规则。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "codex-research", "68-子平运限结果.json")
OUT = os.path.join(ROOT, "research", "active_event_discovery_20261207.json")
ZHI = list("子丑寅卯辰巳午未申酉戌亥")
CHONG = {z: ZHI[(i + 6) % 12] for i, z in enumerate(ZHI)}
# 已知事件类型映射
TYPE = {
    "乡试中举": "career", "已见会试落第": "career", "首次中进士": "career",
    "入阁": "career", "主政": "career", "父丧与夺情": "family", "卒于任内": "death",
    "会试未中": "career", "会试再未中": "career",
}


def candidates(rec):
    rows = []
    prev_luck = None
    for e in rec.get("annual_evidence") or rec.get("spring_exam_records") or []:
        year = e["year"]
        annual = e.get("liunian") or e.get("annual")
        luck = e.get("possible_dayun") or e.get("luck") or []
        day = rec.get("year_month_day", [None, None, None])[2] if rec.get("year_month_day") else "丙辰"
        month = rec.get("year_month_day", [None, None, None])[1] if rec.get("year_month_day") else "己亥"
        guan = e.get("visible_officer_in_luck_or_year", False)
        ab = annual[1]
        chong_day = ab == CHONG.get(day[1])
        chong_month = ab == CHONG.get(month[1])
        luck_change = bool(prev_luck is not None and luck and prev_luck != luck[0])
        cand = []
        if guan:
            cand.append(("官事/身份", "R_guan"))
        if chong_day:
            cand.append(("变动/健康", "R_chong_day"))
        if chong_month:
            cand.append(("家庭/事业变动", "R_chong_month"))
        if luck_change:
            cand.append(("身份/环境变化", "R_luck_change"))
        rows.append({"year": year, "event": e.get("event") or e.get("endpoint"),
                     "known_type": TYPE.get(e.get("event") or e.get("endpoint"), "other"),
                     "annual": annual, "luck": luck, "candidates": cand})
        prev_luck = luck[0] if luck else prev_luck
    return rows


def evaluate(rows, rule=None):
    tp = fp = fn = 0
    cand_years = 0
    for r in rows:
        cs = [c for c in r["candidates"] if rule is None or c[1] == rule]
        if cs:
            cand_years += 1
            # 类型匹配：候选类型包含已知类型关键词
            hit = any((r["known_type"] == "career" and c[0] in ("官事/身份", "身份/环境变化")) or
                      (r["known_type"] == "family" and c[0] in ("家庭/事业变动", "身份/环境变化")) or
                      (r["known_type"] == "death" and c[0] in ("变动/健康", "身份/环境变化"))
                      for c in cs)
            if hit:
                tp += 1
            else:
                fp += 1
        elif r["known_type"] != "other":
            fn += 1
    return {"candidate_years": cand_years, "tp": tp, "fp": fp, "fn": fn,
            "precision": tp / (tp + fp) if tp + fp else None,
            "recall": tp / (tp + fn) if tp + fn else None}


def main():
    d = json.load(open(SRC, encoding="utf-8"))
    out = {"meta": {"date": "2026-12-07", "batch": "20261207_r14",
                    "source": "codex-research/68-子平运限结果.json",
                    "scope": "开放式候选发现的 precision/recall 演示；已知历史端点，不是独立验证。",
                    "warning": "n 极小；规则先固定；不按结果挑规则。"},
           "cases": {}}
    for name, recs in [("zhang", d["zhang"]["records"]), ("zeng", [d["zeng"]])]:
        rows = []
        for rec in recs:
            rows.extend(candidates(rec))
        # 去重同一年
        by = {}
        for r in rows:
            if r["year"] not in by:
                by[r["year"]] = r
            else:
                by[r["year"]]["candidates"] += r["candidates"]
        rows = list(by.values())
        evals = {"all": evaluate(rows)}
        for rule in ("R_guan", "R_chong_day", "R_chong_month", "R_luck_change"):
            evals[rule] = evaluate(rows, rule)
        out["cases"][name] = {"rows": rows, "evals": evals}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for name, v in out["cases"].items():
        print("=" * 20, name)
        for k, e in v["evals"].items():
            print(k, e)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
