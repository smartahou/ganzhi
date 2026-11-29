# -*- coding: utf-8 -*-
"""数据审计脚本（v0.4.0）

面向 events.sample.json 的自动审计，检查：
  1. 结构：重复 ID、重复事件名、必需字段缺失
  2. 日期合法性（含闰年规则）
  3. 儒略历->推算格里历转换：备注中声明的换算结果 vs 实际存储值
  4. 干支一致性：年/日干支重算核对（含 override 口径核对）
  5. 模糊日期：date_kind=approx 的事件不得进入严格统计
  6. 节点/母事件：节点必须挂靠存在的母事件，且不重复计入主统计
  7. A 级认证：证据等级 A 但无任何"已核对"的一手来源(primary)或权威记录(authority) -> 冲突
  8. 历史脉络：链内年份倒置、链条长度
  9. 统计数据一致性：meta 统计 vs events 重算

判定分三类：
  ERROR   确定性错误（程序判定，必须修）
  REVIEW  需人工/史学复核（程序只能标记可疑）
  INFO    数据画像（不算错误）

用法：
  python tools/audit.py                # 控制台摘要
  python tools/audit.py --json out.json  # 机器可读报告
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ganzhi import (  # noqa: E402
    julian_to_jdn, gregorian_to_jdn, jdn_to_gregorian,
    day_ganzhi_by_jdn, year_ganzhi, date_is_valid,
)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "events.sample.json")

REQUIRED_FIELDS = ["id", "name", "period", "category", "original_date",
                   "gregorian", "ganzhi", "evaluation", "sources", "evidence_grade"]

NOTE_CONV_PATTERNS = [
    # 形如 "换算为推算格里历220-12-14"
    re.compile(r"换算为推算格里历\s*(\d{3,4})-(\d{1,2})-(\d{1,2})"),
    # 形如 "(249-02-05 -> 推算格里历249-02-08)"
    re.compile(r"(\d{3,4})-(\d{1,2})-(\d{1,2})\s*->\s*推算格里历\s*(\d{3,4})-(\d{1,2})-(\d{1,2})"),
]


def norm_date(t):
    return (int(t[0]), int(t[1]), int(t[2]))


def audit(data):
    events = data["events"]
    errors, reviews, infos = [], [], []

    def err(eid, msg):
        errors.append({"id": eid, "kind": "ERROR", "msg": msg})

    def rev(eid, msg):
        reviews.append({"id": eid, "kind": "REVIEW", "msg": msg})

    ids, names = {}, {}
    for e in events:
        eid = e.get("id", "<no-id>")
        if eid in ids:
            err(eid, "ID 重复")
        ids[eid] = e
        nm = e.get("name", "")
        if nm in names:
            err(eid, "事件名重复：%s (与 %s)" % (nm, names[nm]))
        names[nm] = eid

        for f in REQUIRED_FIELDS:
            if f not in e or e[f] in (None, ""):
                err(eid, "必需字段缺失：%s" % f)

        g = e.get("gregorian") or {}
        start, end = g.get("start") or {}, g.get("end") or {}
        prec = g.get("precision")

        # ---- 日期合法性 ----
        y, m, d = start.get("year"), start.get("month"), start.get("day")
        if isinstance(y, int) and isinstance(m, int) and isinstance(d, int):
            if not date_is_valid(y, m, d):
                err(eid, "非法日期 %d-%02d-%02d" % (y, m, d))
        if end.get("year") is not None and prec == "range":
            if end["year"] < start.get("year", 10**9):
                err(eid, "区间终点早于起点")

        # ---- 备注换算声明核对 ----
        note_text = (e.get("notes") or "")
        for src in e.get("sources") or []:
            note_text += " " + (src.get("note") or "")
        for chk in (e.get("verification") or {}).get("checks") or []:
            note_text += " " + chk
        # 仅当本事件为日精度且来源历法为儒略历时，备注中的换算声明才应指向本事件起点；
        # 否则备注中的日期可能是对关联事件的引用，不做比对（避免误报）。
        if prec == "day" and g.get("source_calendar") == "julian":
            for pat in NOTE_CONV_PATTERNS:
                for match in pat.finditer(note_text):
                    grp = match.groups()
                    if len(grp) == 3:
                        claimed = norm_date(grp)
                    else:
                        orig = norm_date(grp[:3])
                        claimed = norm_date(grp[3:])
                        conv = jdn_to_gregorian(julian_to_jdn(*orig))
                        if conv != claimed:
                            err(eid, "备注换算错误：儒略 %s 应为推算格里历 %s，备注写作 %s" %
                                ("-".join(map(str, orig)), "-".join(map(str, conv)),
                                 "-".join(map(str, claimed))))
                    stored = (start.get("year"), start.get("month"), start.get("day"))
                    if claimed != stored:
                        err(eid, "备注声明换算为 %s，但存储日期为 %s" %
                            ("-".join(map(str, claimed)), "-".join(map(str, stored))))

        # ---- 干支一致性 ----
        gz = e.get("ganzhi") or {}
        if prec in ("day",) and all(isinstance(start.get(k), int) for k in ("year", "month", "day")):
            expect_day, _ = day_ganzhi_by_jdn(gregorian_to_jdn(y, m, d))
            if gz.get("day") and gz["day"] != expect_day:
                err(eid, "日干支不符：存储 %s，重算 %s" % (gz["day"], expect_day))
            if not gz.get("day"):
                rev(eid, "日精度但缺日干支")

        base = gz.get("year_basis") or "gregorian_year"
        if base == "gregorian_year" and isinstance(y, int):
            expect_y, _ = year_ganzhi(y)
            if gz.get("year") and gz["year"] != expect_y:
                err(eid, "年干支不符（公历口径）：存储 %s，重算 %s" % (gz["year"], expect_y))

        # ---- 模糊日期 ----
        dk = e.get("date_kind", "exact")
        if dk not in ("exact", "approx"):
            err(eid, "非法 date_kind：%r" % dk)
        if dk == "approx" and e.get("stats_eligible"):
            err(eid, "近似年份事件被标记为可进入严格统计")
        if dk == "approx" and prec == "day":
            err(eid, "近似年份事件却声称日精度")

        # ---- 已核验统计口径自洽（v0.5.0）----
        if e.get("stats_verified") is not None:
            expect_v = (e.get("evidence_grade") == "A" and e.get("kind") != "node" and dk != "approx"
                        and not (e.get("disputes") or {}).get("date"))
            if bool(e.get("stats_verified")) != expect_v:
                err(eid, "stats_verified=%r 与口径(A级且非节点非近似非日期争议)不符" % e.get("stats_verified"))

        # ---- 原始日期历法语义（v0.5.0）----
        od = e.get("original_date") or {}
        cal_field = od.get("calendar")
        if cal_field not in ("公历", "中国历史历法(皇帝纪年/农历)", "农历(中国历史历法)"):
            rev(eid, "original_date.calendar 取值非规范：%r" % cal_field)

        # ---- 日期语义（单日 vs 区间起始，v0.5.0）----
        ds = e.get("date_semantics")
        if ds is not None:
            if ds not in ("single_point", "node_point", "interval_start", "month_window", "month_anchor", "year_anchor"):
                err(eid, "非法 date_semantics：%r" % ds)
            elif prec == "range" and ds not in ("interval_start", "month_window"):
                err(eid, "区间事件 date_semantics 应为 interval_start/month_window，实为 %r" % ds)
            elif prec == "day" and ds not in ("single_point", "node_point"):
                err(eid, "日精度事件 date_semantics 应为 single_point/node_point，实为 %r" % ds)
            # 月精度窗口：不得以月朔推定日干支（月朔无史料日含义）
            if ds == "month_window" and (e.get("ganzhi") or {}).get("day"):
                err(eid, "month_window 事件不应据月朔计算日干支")
            # 月柱：month_window 只有当整个可能日期范围完整落入同一节气月时才可确定月柱，
            # 该判定已由 build 的 _fill_month_gz 整段交节检测完成；此处仅校验其自洽，
            # 不再机械禁止窗口事件拥有月柱。
            if ds == "month_window" and (e.get("ganzhi") or {}).get("month"):
                gzm = (e.get("ganzhi") or {})
                if gzm.get("month_scope") != "whole_range":
                    err(eid, "month_window 的月柱仅在整段落入同一节气月(whole_range)时才可确定")

        # ---- 节点/母事件 ----
        if e.get("kind") == "node":
            pid = e.get("parent_event_id")
            if not pid:
                err(eid, "节点缺 parent_event_id")
            elif pid not in ids:
                err(eid, "母事件 %s 不存在（顺序依赖：母事件须先出现）" % pid)
            if e.get("stats_eligible") and not e.get("independent_node"):
                err(eid, "节点事件不得进入主统计")

        # ---- A 级认证（v0.7.1：一手来源 primary 或权威记录 authority 均可）----
        if e.get("evidence_grade") == "A":
            prim_verified = [s for s in (e.get("sources") or [])
                             if s.get("role") in ("primary", "authority") and s.get("verified")]
            if not prim_verified:
                err(eid, "A 级认证冲突：无任何已核对的一手来源(primary)或权威记录(authority)")

        # ---- 历史脉络 ----
        arc = e.get("historical_arc")
        if arc:
            chains = arc.get("chains") or []
            if len(chains) != 3:
                rev(eid, "脉络链条数=%d（约定为 3 段）" % len(chains))
            event_year = start.get("year")
            for c in chains:
                text = str(c.get("years", ""))
                parsed = parse_chain_years(text)
                if len(parsed) >= 2 and parsed[1] < parsed[0]:
                    err(eid, "脉络区间内起止倒置：%s" % text)
                if parsed and event_year is not None and parsed[0] < event_year - 1:
                    rev(eid, "脉络链起始(%s)早于事件年(%d)，请人工确认是否为合理的前史引用" % (parsed[0], event_year))

    # ---- 统计一致性 ----
    prec_count = {}
    grade_count = {}
    stats_n = 0
    stats_v = 0
    for e in events:
        p = (e.get("gregorian") or {}).get("precision")
        prec_count[p] = prec_count.get(p, 0) + 1
        gr = e.get("evidence_grade")
        grade_count[gr] = grade_count.get(gr, 0) + 1
        if e.get("stats_eligible"):
            stats_n += 1
        if e.get("stats_verified"):
            stats_v += 1
    meta = data.get("meta") or {}
    mc = meta.get("counts") or {}
    if mc.get("total") and mc["total"] != len(events):
        err("<meta>", "meta.counts.total=%s 与事件数 %d 不一致" % (mc["total"], len(events)))
    if mc.get("stats_eligible") is not None and mc["stats_eligible"] != stats_n:
        err("<meta>", "meta.counts.stats_eligible=%s 与重算 %d 不一致" % (mc["stats_eligible"], stats_n))
    if mc.get("stats_verified") is not None and mc["stats_verified"] != stats_v:
        err("<meta>", "meta.counts.stats_verified=%s 与重算 %d 不一致" % (mc["stats_verified"], stats_v))

    # ---- 画像 ----
    wiki_only = sum(1 for e in events
                    if (e.get("sources") or []) and all("维基" in (s.get("work") or "")
                                                        for s in e["sources"]))
    any_verified = sum(1 for e in events
                       if any(s.get("verified") for s in (e.get("sources") or [])))
    # 类别分布（由数据自动生成）
    cat_count = {}
    for e in events:
        c = e.get("category") or "(未分类)"
        cat_count[c] = cat_count.get(c, 0) + 1
    war = cat_count.get("战争", 0)
    dis = cat_count.get("灾害", 0)
    non_war_dis = len(events) - war - dis
    infos.append({"kind": "INFO", "msg": "事件总数 %d；唯一 ID %d" % (len(events), len(ids))})
    infos.append({"kind": "INFO", "msg": "precision: %s" % prec_count})
    infos.append({"kind": "INFO", "msg": "grade: %s" % grade_count})
    infos.append({"kind": "INFO", "msg": "category: %s" % dict(sorted(cat_count.items(), key=lambda kv: -kv[1]))})
    infos.append({"kind": "INFO", "msg": "战争=%d 灾害=%d 非战灾=%d（占比 %.1f%%）" % (war, dis, non_war_dis, 100.0 * non_war_dis / max(1, len(events)))})
    infos.append({"kind": "INFO", "msg": "扩展探索样本(stats_eligible)=%d；已核验样本(stats_verified,A级)=%d" % (stats_n, stats_v)})
    infos.append({"kind": "INFO", "msg": "仅引用维基百科的事件=%d；至少一个已核对来源=%d" % (wiki_only, any_verified)})
    # 评分口径：未评价(score=null)参与事实频率、不参与吉凶评分统计
    score_eval, uneval = {}, 0
    for e in events:
        s = (e.get("evaluation") or {}).get("score")
        if s is None:
            uneval += 1
        else:
            score_eval[s] = score_eval.get(s, 0) + 1
    infos.append({"kind": "INFO", "msg": "吉凶评分分布(仅已评价，排除null): %s；未评价(score=null)排除出吉凶统计=%d" %
                  (dict(sorted(score_eval.items())), uneval)})

    return {"errors": errors, "reviews": reviews, "infos": infos}


def years_seq_parse(tok):
    """'前841'->-840, '1069'->1069, 无法解析返回 None。"""
    tok = tok.strip()
    try:
        if tok.startswith("前"):
            return 1 - int(tok[1:])
        return int(tok)
    except ValueError:
        return None


def parse_chain_years(text):
    """从脉络 years 文本解析年份序列（支持 世纪 与 前NNN）。
    '12-13世纪' -> [1101, 1300]；'前356-前221' -> [-355, -220]；'1069' -> [1069]。
    """
    def rep(m):
        a = int(m.group(1))
        b = int(m.group(2) or m.group(1))
        return "%d—%d" % ((a - 1) * 100 + 1, b * 100)

    t = re.sub(r"(\d{1,2})(?:\s*-\s*(\d{1,2}))?\s*世纪", rep, text)
    toks = re.findall(r"(前?\d{1,4})", t)
    out = [years_seq_parse(x) for x in toks]
    return [x for x in out if x is not None]


def main():
    with open(SRC, encoding="utf-8") as f:
        data = json.load(f)
    rep = audit(data)

    print("== 数据审计 ==  ERROR=%d  REVIEW=%d" % (len(rep["errors"]), len(rep["reviews"])))
    for x in rep["infos"]:
        print("  [INFO] " + x["msg"])
    if rep["errors"]:
        print("\n-- 确定性错误 --")
        for x in rep["errors"]:
            print("  [ERROR] %s: %s" % (x["id"], x["msg"]))
    if rep["reviews"]:
        print("\n-- 待人工复核 --")
        for x in rep["reviews"]:
            print("  [REVIEW] %s: %s" % (x["id"], x["msg"]))

    if "--json" in sys.argv:
        idx = sys.argv.index("--json")
        out = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else "audit_report.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(rep, f, ensure_ascii=False, indent=2)
        print("\n写入 " + out)

    return 1 if rep["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
