# -*- coding: utf-8 -*-
"""生成 B 级证据核验优先级队列与可提升精度候选清单（任务 1 / 2 脚手架）。

定位：不修改 events.sample.json（不重构、不改历法算法、不虚构精度），
只输出可执行的核验建议，供后续人工逐条核对原文。

优先级（可复现、透明，越高越优先核验）：
  +3 存在 role=primary 但 verified=false 的来源（可核验原文，有望升 A）
  +2 存在指向 zh.wikisource.org 的来源（可在线核对点校本）
  +2 存在 historical_arc（影响描述丰富，研究价值高）
  +1 category ∈ {战争,灾害,政治,科技,经济}（用户重点史料主题）
  +1 时期为先秦—唐（史料密度低，核验价值高）
  +1 date_semantics ∈ {month_window, year_anchor} 且 precision ∈ {month, year}
    （可尝试按原始史料月日提升精度，不虚构）
  -1 无上述任何可核验线索（降为后序）

输出：
  research/verify_queue_b_level.md   B 级核验优先级队列（前 200 条）
  research/precision_candidates.md   可尝试按原始史料提升月日精度的候选
                                    （仅标注“可按 sxtwl 计算”，不直接入库）
"""
import os
import sys
import json
import io

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

OUT_QUEUE = os.path.join(ROOT, "research", "verify_queue_b_level.md")
OUT_PREC = os.path.join(ROOT, "research", "precision_candidates.md")

EARLY_PERIODS = {
    "西周", "春秋", "战国", "秦", "西汉", "东汉", "三国", "西晋", "东晋",
    "南北朝", "隋", "唐",
}
FOCUS_CATS = {"战争", "灾害", "政治", "科技", "经济"}


def load_events():
    with open(os.path.join(ROOT, "events.sample.json"), encoding="utf-8") as f:
        return json.load(f)["events"]


def sources_summary(e):
    srcs = e.get("sources") or []
    primary_unverified = [
        s.get("work") for s in srcs
        if s.get("role") == "primary" and not s.get("verified")
    ]
    wikisource = [
        s.get("work") for s in srcs
        if s.get("url") and "wikisource.org" in str(s.get("url"))
    ]
    verified_primary = [
        s.get("work") for s in srcs
        if s.get("role") == "primary" and s.get("verified")
    ]
    return primary_unverified, wikisource, verified_primary


def priority(e):
    pu, ws, vp = sources_summary(e)
    arc = bool(e.get("historical_arc"))
    cat = e.get("category")
    period = e.get("period")
    sem = e.get("date_semantics")
    prec = (e.get("gregorian") or {}).get("precision")
    score = 0
    reasons = []
    if pu:
        score += 3
        reasons.append("有未核对的一手来源：%s" % "、".join(pu[:3]))
    if ws:
        score += 2
        reasons.append("维基文库可在线核对：%s" % "、".join(ws[:2]))
    if arc:
        score += 2
        reasons.append("有历史影响描述（historical_arc），研究价值高")
    if cat in FOCUS_CATS:
        score += 1
        reasons.append("重点主题类别：%s" % cat)
    if period in EARLY_PERIODS:
        score += 1
        reasons.append("早期史料（先秦—唐）")
    if sem in ("month_window", "year_anchor") and prec in ("month", "year"):
        score += 1
        reasons.append("可尝试按原始史料月日提升精度")
    if not (pu or ws or arc or cat in FOCUS_CATS or period in EARLY_PERIODS):
        score -= 1
        reasons.append("暂无明显可核验线索，后序处理")
    return score, reasons


def lunar_fields(e):
    od = e.get("original_date") or {}
    return od.get("lunar_month"), od.get("lunar_day")


def main():
    events = load_events()
    b_events = [e for e in events if e.get("evidence_grade") == "B"]
    print("B 级事件总数:", len(b_events))

    # ---------- 队列 ----------
    rows = []
    for e in b_events:
        score, reasons = priority(e)
        pu, ws, vp = sources_summary(e)
        rows.append({
            "id": e.get("id"), "name": e.get("name"), "period": e.get("period"),
            "category": e.get("category"), "date_semantics": e.get("date_semantics"),
            "precision": (e.get("gregorian") or {}).get("precision"),
            "score": score,
            "primary_unverified": pu,
            "wikisource": ws,
            "verified_primary": vp,
            "has_arc": bool(e.get("historical_arc")),
            "reasons": reasons,
        })
    rows.sort(key=lambda r: (-r["score"], r["id"]))

    lines = []
    lines.append("# B 级证据核验优先级队列（任务 1 脚手架，不改主库）")
    lines.append("")
    lines.append("说明：不修改 events.sample.json，也不直接核验原文；本文件只给出可复现的优先级排序，"
                 "供后续人工逐条核对原文、判定是否升级为 A 级。")
    lines.append("B 级事件总数：%d；此处列出全部（按优先级降序，同分按 id 升序）。" % len(b_events))
    lines.append("")
    lines.append("优先级规则：+3 有一手来源未核对；+2 有维基文库可在线核对；+2 有历史影响描述；"
                 "+1 重点主题类别（战争/灾害/政治/科技/经济）；+1 先秦—唐早期史料；"
                 "+1 可尝试按原始史料月日提升精度；-1 无明显核验线索。")
    lines.append("")
    lines.append("| 优先级 | ID | 事件 | 时期 | 类别 | 精度 | 语义 | 一手来源(未核对) | 维基文库 | 已核对一手 | 建议动作 |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        action = []
        if r["primary_unverified"]:
            action.append("核对一手来源原文，争取升 A")
        if r["wikisource"]:
            action.append("核对点校本原文")
        if r["has_arc"] and r["score"] <= 0:
            action.append("补写个性化盲评理由")
        if not action:
            action = ["后序核验"]
        lines.append("| %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["score"], r["id"], r["name"], r["period"] or "—", r["category"] or "—",
            r["precision"] or "—", r["date_semantics"] or "—",
            "；".join(r["primary_unverified"]) or "—",
            "；".join(r["wikisource"]) or "—",
            "；".join(r["verified_primary"]) or "—",
            "；".join(action),
        ))
    lines.append("")
    lines.append("备注：已核对一手来源列为“已核对一手”，表示该来源 verified=true，"
                 "仍可作为交叉核验参考。")

    with open(OUT_QUEUE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("队列已写入:", OUT_QUEUE, "条数:", len(rows))

    # ---------- 精度提升候选（不入库，不虚构精度） ----------
    cand = []
    for e in events:
        eid = e.get("id")
        prec = (e.get("gregorian") or {}).get("precision")
        ganzhi = e.get("ganzhi") or {}
        lm, ld = lunar_fields(e)
        sem = e.get("date_semantics")
        note = []
        # 日精度但月干支为空：可补月干支（若原文已载月）
        if prec == "day" and ganzhi.get("month") is None:
            note.append("日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库）")
        # 月精度/范围且原文有明确农历月日：可计算月干支
        if prec in ("month", "range") and (lm or ld):
            note.append("原文载有农历月(%s)/日(%s)，可按 sxtwl 计算月干支（候选，不入库）" % (lm, ld))
        # month_anchor / year_anchor 且有 lunar 月日
        if sem in ("month_anchor", "year_anchor") and (lm or ld):
            note.append("月锚/年锚且原文载农历月日，可尝试提升至月/日精度（候选，不入库）")
        if note:
            cand.append({"id": eid, "name": e.get("name"), "period": e.get("period"),
                         "grade": e.get("evidence_grade"), "precision": prec,
                         "semantics": sem, "lunar_month": lm, "lunar_day": ld,
                         "ganzhi_month": ganzhi.get("month"), "ganzhi_day": ganzhi.get("day"),
                         "notes": note})

    lines2 = []
    lines2.append("# 可提升月日精度的候选清单（任务 2，不虚构精度，不入库）")
    lines2.append("")
    lines2.append("说明：仅标注“原始史料已载明确月日，可按 sxtwl 计算月干支”的候选；"
                  "不直接修改 events.sample.json，不凭空补足日期，不虚构精度。")
    lines2.append("候选条数：%d" % len(cand))
    lines2.append("")
    lines2.append("| ID | 事件 | 时期 | 证据等级 | 现精度 | 语义 | 农历月 | 农历日 | 现月干支 | 现日干支 | 建议 |")
    lines2.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for c in cand:
        lines2.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            c["id"], c["name"], c["period"] or "—", c["grade"], c["precision"],
            c["semantics"] or "—", c["lunar_month"] or "—", c["lunar_day"] or "—",
            c["ganzhi_month"] or "—", c["ganzhi_day"] or "—",
            "；".join(c["notes"]),
        ))
    lines2.append("")
    lines2.append("原则：只在原始史料已载明确公历/农历月日且不跨节气/跨年时，方按节气月界计算月干支；"
                  "其余保留现精度，不补不推。")

    with open(OUT_PREC, "w", encoding="utf-8") as f:
        f.write("\n".join(lines2))
    print("精度候选已写入:", OUT_PREC, "条数:", len(cand))


if __name__ == "__main__":
    main()
