# -*- coding: utf-8 -*-
"""《渊海子平》研究引擎独立审计（平台侧，不修改研究层）。

与 Claude 的 tests/ 分离：本脚本只依据底本原文与独立推导构造最小输入，
检查引擎的历法边界、十神/藏干语义、会合/从格/化气状态与报告闭合性。

默认读取 research_snapshot（已冻结提交）；可用 YUANHAI_AUDIT_ROOT 指定其他
含 kb/ 与 engine/ 的研究根。结果写入 data/engine_audit.json。
"""
import glob
import json
import os
import re
import sys
from datetime import datetime

sys.dont_write_bytecode = True

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(ROOT)
SNAPSHOT = os.path.join(ROOT, "research_snapshot", "yuanhai")
SIBLING = os.path.join(os.path.dirname(REPO), "ganzhi-yuanhai", "yuanhai")
RESEARCH = os.environ.get("YUANHAI_AUDIT_ROOT") or (SNAPSHOT if os.path.isdir(SNAPSHOT) else SIBLING)
PKG = os.path.dirname(RESEARCH.rstrip("\\/"))
if PKG not in sys.path:
    sys.path.insert(0, PKG)

import sxtwl  # noqa: E402
from yuanhai.engine import (calendar as cal, canggan, congrong, engine,  # noqa: E402
                            heju, huagi, paipan, rules, shensha_day, shishen,
                            shishen_profile, tuiyan)

GZ_RE = re.compile(r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]")
RESULTS = []


def record(tid, ok, title, detail, repro=None, source=None, severity="medium"):
    RESULTS.append({
        "id": tid, "ok": bool(ok), "title": title, "detail": detail,
        "repro": repro or {}, "source": source or "", "severity": severity,
    })


def load_kb():
    passages, algorithms = {}, {}
    for path in glob.glob(os.path.join(RESEARCH, "kb", "passages", "*.json")):
        data = json.load(open(path, encoding="utf-8"))
        for rec in data.get("records", []):
            passages[rec["id"]] = rec
    for path in glob.glob(os.path.join(RESEARCH, "kb", "algorithms", "*.json")):
        data = json.load(open(path, encoding="utf-8"))
        for rec in data.get("algorithms", []):
            algorithms[rec["id"]] = rec
    return passages, algorithms


PASSAGES, ALGORITHMS = load_kb()


def chart_of(gzs):
    return paipan.build_chart_from_pillars(list(gzs), "M")


def rule_of(rep, rid):
    return next((r for r in rep.get("rules", []) if r.get("rule_id") == rid), None)


# ---------------------------------------------------------------- 十神与藏干
def audit_ten_god():
    stems = "甲乙丙丁戊己庚辛壬癸"
    elem = dict(zip(stems, "木木火火土土金金水水"))
    yang = set("甲丙戊庚壬")
    sheng = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
    ke = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
    bad = []
    for d in stems:
        for o in stems:
            same = (d in yang) == (o in yang)
            if elem[d] == elem[o]:
                want = "比肩" if same else "劫财"
            elif sheng[elem[d]] == elem[o]:
                want = "食神" if same else "伤官"
            elif ke[elem[d]] == elem[o]:
                want = "偏财" if same else "正财"
            elif ke[elem[o]] == elem[d]:
                want = "偏官" if same else "正官"
            else:
                want = "偏印" if same else "正印"
            got = shishen.ten_god(d, o)["name"]
            if got != want:
                bad.append({"day": d, "other": o, "expected": want, "actual": got})
    record("ten_god_100", not bad, "十神 10x10 独立映射",
           "全部 100 组一致" if not bad else "%d 组不一致" % len(bad),
           {"mismatches": bad[:8]}, "shishen.py:66", "high")

    # 原文别名（仅甲乙两例）抽查：YH-P-000
    alias_cases = [("甲", "庚", "偏官", "七杀"), ("乙", "辛", "偏官", "七杀"),
                   ("甲", "壬", "偏印", "倒食"), ("乙", "癸", "偏印", "倒食")]
    alias_bad = []
    for d, o, core, alias in alias_cases:
        got = shishen.ten_god(d, o)
        if got["name"] != core or alias not in got["aliases"]:
            alias_bad.append({"pair": d + o, "expected": core, "alias": alias,
                              "actual": got})
    record("ten_god_alias", not alias_bad, "十神核心名与原文别名",
           "抽检一致" if not alias_bad else "抽检不一致",
           {"mismatches": alias_bad}, "shishen.py:39-63", "high")


def audit_hidden():
    rec = PASSAGES.get("YH-P-002") or {}
    text = "".join(rec.get("original_text") or [])
    expected = {}
    for seg in re.split(r"[；;。，,]", text):
        seg = seg.strip()
        if not seg or seg[0] not in "子丑寅卯辰巳午未申酉戌亥":
            continue
        branch = seg[0]
        expected[branch] = set(re.findall(r"[甲乙丙丁戊己庚辛壬癸]", seg))
    bad = []
    for branch, stems in expected.items():
        got = set(canggan.members_of(branch))
        if got != stems:
            bad.append({"branch": branch, "expected": sorted(stems), "actual": sorted(got)})
    record("hidden_members", not bad and len(expected) == 12, "藏干成员与《又地支藏遁歌》",
           "12 支成员一致" if (not bad and len(expected) == 12)
           else "%d 支解析、%d 支不一致" % (len(expected), len(bad)),
           {"mismatches": bad, "parsed": len(expected)}, "canggan.py:18-31", "high")

    elem = dict(zip("甲乙丙丁戊己庚辛壬癸", "木木火火土土金金水水"))
    zelem = dict(zip("子丑寅卯辰巳午未申酉戌亥", "水土木木土火火土金金土水"))
    bad_ben = [b for b in "子丑寅卯辰巳午未申酉戌亥"
               if elem[canggan.HIDDEN[b]["ben_qi"]] != zelem[b]]
    record("hidden_benqi", not bad_ben, "本气与地支五行一致",
           "12 支本气一致" if not bad_ben else "不一致: " + "".join(bad_ben),
           {"branches": bad_ben}, "canggan.py:18-31", "high")


# ---------------------------------------------------------------- 历法边界
def audit_late_zi_jie():
    mismatches = []
    scanned = 0
    for y in range(1950, 2051):
        for m in range(1, 13):
            for d in range(1, 29):
                day = sxtwl.fromSolar(y, m, d)
                if not day.hasJieQi():
                    continue
                k = int(day.getJieQi())
                if k not in cal.JIE_INDEX:
                    continue
                t = sxtwl.JD2DD(float(day.getJieQiJD()))
                if int(t.h) != 23:
                    continue
                mm = int(t.m)
                for birth_min in (10, 20, 30, 40, 50):
                    if birth_min >= mm:
                        continue
                    scanned += 1
                    a = cal.pillars_from_datetime(y, m, d, 23, birth_min, late_zi_shift=True)
                    b = cal.pillars_from_datetime(y, m, d, 23, birth_min, late_zi_shift=False)
                    if (a["year_gz"], a["month_gz"]) != (b["year_gz"], b["month_gz"]):
                        mismatches.append({
                            "birth": "%04d-%02d-%02d 23:%02d" % (y, m, d, birth_min),
                            "jie": "%s %02d:%02d" % (cal.JQ_NAMES[k], int(t.h), int(t.m)),
                            "before_shift": b["year_gz"] + b["month_gz"],
                            "after_shift": a["year_gz"] + a["month_gz"],
                        })
    record("calendar_late_zi_jie", not mismatches,
           "晚子时不得改变节气判界（年/月柱）",
           "扫描 %d 个临界点，%d 个不一致" % (scanned, len(mismatches)),
           {"scanned": scanned, "mismatches": mismatches[:5]},
           "calendar.py:155-193（jd_birth 使用移位后的日期/时刻）", "high")


def audit_solar_term_boundary():
    jd = cal._lichun_jd_of_year(2024)
    t = sxtwl.JD2DD(jd)
    y, m, d = int(t.Y), int(t.M), int(t.D)
    hh, mi = int(t.h), int(t.m)
    before = cal.pillars_from_datetime(y, m, d, hh, max(0, mi - 1), late_zi_shift=False)
    after = cal.pillars_from_datetime(y, m, d, hh, mi + 1, late_zi_shift=False)
    ok = before["year_gz"] != after["year_gz"]
    record("calendar_lichun", ok, "立春时刻前后年柱切换",
           "前 %s / 后 %s" % (before["year_gz"], after["year_gz"]),
           {"jie": "立春 %s %02d:%02d" % (d, hh, mi),
            "before": before["year_gz"], "after": after["year_gz"]},
           "calendar.py:191-207", "high")

    terms = cal.jie_list(2024, 3, 1, back=5, fwd=12)
    jingzhe = next((x for x in terms if x[1] == 5), None)
    if jingzhe:
        jd2 = jingzhe[2]
        t2 = sxtwl.JD2DD(jd2)
        b = cal.pillars_from_datetime(int(t2.Y), int(t2.M), int(t2.D),
                                      int(t2.h), max(0, int(t2.m) - 1), late_zi_shift=False)
        a = cal.pillars_from_datetime(int(t2.Y), int(t2.M), int(t2.D),
                                      int(t2.h), int(t2.m) + 1, late_zi_shift=False)
        ok2 = b["month_gz"] != a["month_gz"]
        record("calendar_jingzhe", ok2, "惊蛰时刻前后月柱切换",
               "前 %s / 后 %s" % (b["month_gz"], a["month_gz"]),
               {"before": b["month_gz"], "after": a["month_gz"]},
               "calendar.py:197-206", "high")


# ---------------------------------------------------------------- 会合/从格/化气
def audit_heju():
    ch = chart_of(("甲申", "丙子", "庚辰", "壬午"))
    sanhe = heju.detect_sanhe(ch)
    broken = any(x["局"].startswith("申子辰") and not x["成局"] for x in sanhe)
    record("heju_sanhe_chong", broken, "三合遇六冲判成局受破",
           "申子辰+午 → %s" % ("受破" if broken else "仍判成局"),
           {"repro": ["甲申", "丙子", "庚辰", "壬午"]}, "heju.py:55-71", "high")

    ch2 = chart_of(("甲申", "丙子", "庚辰", "乙酉"))
    sanhe2 = heju.detect_sanhe(ch2)
    intact = any(x["局"].startswith("申子辰") and x["成局"] for x in sanhe2)
    record("heju_sanhe_intact", intact, "无冲三合判成局",
           "申子辰无冲 → %s" % ("成局" if intact else "未成局"),
           {"repro": ["甲申", "丙子", "庚辰", "乙酉"]}, "heju.py:55-71", "high")

    ch3 = chart_of(("甲寅", "丁卯", "戊辰", "甲寅"))
    hui = heju.detect_sanhui(ch3)
    record("heju_sanhui", any(x["局"].startswith("寅卯辰") for x in hui),
           "三会方局识别", "寅卯辰 → %s" % ([x["局"] for x in hui] or "无"),
           {"repro": ["甲寅", "丁卯", "戊辰", "甲寅"]}, "heju.py:74-89", "medium")

    rep = engine.analyze_pillars("甲申", "丙子", "庚辰", "壬午", gender="M")
    t = rule_of(rep, "R-HJ-01") or {}
    txt = t.get("conclusion") or ""
    record("heju_conclusion", ("受破" in txt) or ("未成局" in txt),
           "受破局在结论层可见",
           "结论：%s" % txt,
           {"repro": ["甲申", "丙子", "庚辰", "壬午"]}, "rules.py:649-687", "medium")


def audit_cong_ge():
    rep = engine.analyze_pillars("甲子", "丙寅", "甲辰", "丙寅", gender="M")
    t = rule_of(rep, "R-CG-01") or {}
    checks = " ".join(c.get("result", "") for c in t.get("checks") or [])
    bad = (t.get("status") == "triggered") or ("从格破格主凶" in checks)
    record("cong_ge_normal", not bad, "普通有根命不触发从格破格",
           "状态=%s；含破格主凶=%s" % (t.get("status"), "从格破格主凶" in checks),
           {"repro": ["甲子", "丙寅", "甲辰", "丙寅"],
            "conclusion": t.get("conclusion")}, "congrong.py:139-144; rules.py:533", "high")

    rep2 = engine.analyze_pillars("丙寅", "甲午", "丙戌", "甲午", gender="M")
    t2 = rule_of(rep2, "R-CG-01") or {}
    checks2 = " ".join(c.get("result", "") for c in t2.get("checks") or [])
    record("cong_ge_zhuanwang", "从格破格主凶" not in checks2,
           "专旺格不并列从格破格",
           "炎上格 checks：%s" % checks2,
           {"repro": ["丙寅", "甲午", "丙戌", "甲午"]},
           "congrong.py:139-144", "high")


def audit_huagi():
    rep = engine.analyze_pillars("己巳", "己巳", "甲子", "己巳", gender="M")
    t = rule_of(rep, "R-HG-01") or {}
    txt = " ".join(c.get("result", "") for c in t.get("checks") or [])
    ok = t.get("status") == "triggered" and "真化候选" in txt
    record("huagi_jiaji", ok, "甲己化土（巳月）候选",
           "状态=%s；真化=%s" % (t.get("status"), "真化候选" in txt),
           {"repro": ["己巳", "己巳", "甲子", "己巳"]}, "huagi.py:31-64", "medium")


# ---------------------------------------------------------------- 推演链/神煞
def audit_tuiyan_alias():
    chain = tuiyan.build_chain(["辛酉", "庚寅", "甲子", "丙寅"])
    s1 = next(s for s in chain["chain"] if s["step"] == "排盘·十神")
    s8 = next(s for s in chain["chain"] if s["step"] == "用神·去留")
    sha = s1["finding"]["十神计数"].get("七杀", 0)
    qu = s8["finding"].get("去留候选", "")
    ok = (sha > 0) and ("无官杀混杂" not in qu)
    record("tuiyan_alias", ok, "推演链读取七杀键",
           "S1 七杀=%s；S8 去留=%s" % (sha, qu),
           {"repro": ["辛酉", "庚寅", "甲子", "丙寅"], "profile_keys": sorted(
               shishen_profile.build_profile(chart_of(["辛酉", "庚寅", "甲子", "丙寅"]))["counts"])},
           "tuiyan.py:49-56,85,156-158", "high")


def audit_shensha_overlap():
    chart = chart_of(("辛巳", "己卯", "庚辰", "丙子"))
    res = shensha_day.locate_day_shensha(chart["pillars"], chart)
    names = [h["name"] for h in res["hits"]]
    ok = "日德" in names and "魁罡" in names and any("日德见魁罡" in x for x in res["mutual_aversion"])
    record("shensha_dekuigang", ok, "日德与魁罡同柱的互忌",
           "命中日德=%s 魁罡=%s 互忌=%s" % ("日德" in names, "魁罡" in names,
                                         res["mutual_aversion"] or "无"),
           {"repro": ["辛巳", "己卯", "庚辰", "丙子"]},
           "shensha_day.py:52-61（kg_in_chart 未参与判断）", "medium")


# ---------------------------------------------------------------- 报告闭合/版本
def audit_report():
    rep = engine.analyze(1990, 5, 20, 14, 30, gender="M", name=None, liunian_year=2026)
    bad_p = []
    bad_a = []
    for t in rep.get("rules", []):
        for pid in t.get("passage_ids") or []:
            if pid not in PASSAGES:
                bad_p.append("%s->%s" % (t.get("rule_id"), pid))
        for aid in t.get("algorithm_ids") or []:
            if aid not in ALGORITHMS:
                bad_a.append("%s->%s" % (t.get("rule_id"), aid))
    record("report_citation_closure", not bad_p and not bad_a,
           "规则引文/算法均在 KB 中",
           "未知篇章 %d、未知算法 %d" % (len(bad_p), len(bad_a)),
           {"passages": bad_p[:6], "algorithms": bad_a[:6]},
           "engine.py:138-155", "high")

    allowed = {"triggered", "not_triggered", "indeterminate", "conflict", "blocked", "skipped"}
    bad_status = [t.get("rule_id") for t in rep.get("rules", [])
                  if t.get("status") not in allowed]
    record("report_status", not bad_status, "规则状态取值合法",
           "非法状态: " + ", ".join(bad_status) if bad_status else "全部合法",
           {}, "engine.py", "medium")

    rep2 = engine.analyze(1990, 5, 20, 14, 30, gender="M", name=None, liunian_year=2026)
    sig = lambda r: [(t.get("rule_id"), t.get("status"), t.get("conclusion"))
                     for t in r.get("rules", [])]
    record("report_determinism", sig(rep) == sig(rep2), "同输入两次运行结果一致",
           "规则签名一致" if sig(rep) == sig(rep2) else "规则签名不一致",
           {}, "engine.py", "medium")

    runtime = ({a for t in rep.get("rules", []) for a in (t.get("algorithm_ids") or [])} |
               set((rep.get("citations") or {}).get("algorithms") or []))
    declared = {aid for aid, a in ALGORITHMS.items()
                if a.get("status") in ("已算法化", "部分算法化")}
    unwired = sorted(declared - runtime)
    record("engine_kb_wiring", not unwired,
           "KB 声明已/部分算法化均被引擎引用",
           "未接线: " + ", ".join(unwired) if unwired else "全部接线",
           {"unwired": unwired}, "kb/algorithms vs engine rules", "high")


def main():
    audit_ten_god()
    audit_hidden()
    audit_late_zi_jie()
    audit_solar_term_boundary()
    audit_heju()
    audit_cong_ge()
    audit_huagi()
    audit_tuiyan_alias()
    audit_shensha_overlap()
    audit_report()

    passed = sum(1 for r in RESULTS if r["ok"])
    payload = {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source": os.path.relpath(RESEARCH, REPO).replace("\\", "/"),
        "engine_version": getattr(engine, "VERSION", None),
        "summary": {"passed": passed, "failed": len(RESULTS) - passed,
                    "total": len(RESULTS)},
        "results": RESULTS,
        "note": "平台独立审计；不复用研究层 tests。失败项应附最小复现与原文/源码位置反馈研究侧。",
    }
    out = os.path.join(ROOT, "data", "engine_audit.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
    print(json.dumps(payload["summary"], ensure_ascii=False))
    for r in RESULTS:
        print(("PASS " if r["ok"] else "FAIL ") + r["id"] + " · " + r["title"] + " · " + r["detail"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
