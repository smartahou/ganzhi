# -*- coding: utf-8 -*-
"""《渊海子平》研究引擎独立审计（平台侧，不修改研究层）。

与 Claude 的 tests/ 分离：本脚本只依据底本原文与独立推导构造最小输入，
检查引擎的历法边界、十神/藏干语义、会合/从格/化气状态与报告闭合性。

默认读取同目录（yuanhai/engine、yuanhai/kb）；可用 YUANHAI_AUDIT_ROOT 指定其他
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
RESEARCH = os.environ.get("YUANHAI_AUDIT_ROOT") or ROOT
PKG = os.path.dirname(RESEARCH.rstrip("\\/"))
if PKG not in sys.path:
    sys.path.insert(0, PKG)

import sxtwl  # noqa: E402
from yuanhai.engine import (calendar as cal, canggan, changsheng, congrong,  # noqa: E402
                            engine, geju_life_death, heju, huagi, paipan,
                            rules, shensha_day, shishen, shishen_profile,
                            tege, tuiyan)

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
    ok = (t.get("status") == "triggered" and "竞争待辨" in txt
          and "；近似真化候选" not in txt and "；假化候选" not in txt)
    record("huagi_jiaji", ok, "甲己化土（巳月）候选",
           "状态=%s；竞争待辨=%s" % (t.get("status"), "竞争待辨" in txt),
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


# ---------------------------------------------------------------- R5 扩展边界
def _rule_status(rep, rid):
    t = rule_of(rep, rid) or {}
    return t.get("status")


def _tege(gzs):
    return tege.detect(chart_of(gzs))


def _find_pattern(cands, name):
    return next((c for c in cands if c["格"] == name), None)


def audit_late_zi_expanded():
    a = cal.pillars_from_datetime(2024, 6, 15, 23, 30, late_zi_shift=True)
    b = cal.pillars_from_datetime(2024, 6, 16, 0, 30, late_zi_shift=False)
    c = cal.pillars_from_datetime(2024, 6, 15, 12, 0, late_zi_shift=False)
    record("late_zi_day", a["day_gz"] == b["day_gz"] and a["day_gz"] != c["day_gz"],
           "子初换日：23:30 与次日 00:30 同日柱",
           "23:30=%s / 次日00:30=%s / 当日12:00=%s" % (a["day_gz"], b["day_gz"], c["day_gz"]),
           {"repro": ["2024-06-15 23:30"]}, "calendar.py:163-173", "high")

    before_t = cal.pillars_from_datetime(1951, 2, 4, 23, 10, late_zi_shift=True)
    before_f = cal.pillars_from_datetime(1951, 2, 4, 23, 10, late_zi_shift=False)
    after_t = cal.pillars_from_datetime(1951, 2, 4, 23, 30, late_zi_shift=True)
    after_f = cal.pillars_from_datetime(1951, 2, 4, 23, 30, late_zi_shift=False)
    ok = (before_t["year_gz"] == before_f["year_gz"] == "庚寅" and
          after_t["year_gz"] == after_f["year_gz"] == "辛卯")
    record("late_zi_lichun", ok, "立春 23:13 前后年柱不因晚子移位改变",
           "23:10 True/False=%s/%s；23:30 True/False=%s/%s" % (
               before_t["year_gz"], before_f["year_gz"], after_t["year_gz"], after_f["year_gz"]),
           {"repro": ["1951-02-04 23:10", "1951-02-04 23:30"]},
           "calendar.py:163-194", "high")

    def civil_jd(y, m, d, hh, mm):
        t = sxtwl.Time()
        t.Y, t.M, t.D = y, m, d
        t.h, t.m, t.s = hh, mm, 0
        return float(sxtwl.toJD(t))

    # 立春前庚寅，立春后辛卯。旧测试把 23:10 错当辛卯，只取上一节且漏查当天。
    # 独立取相邻三节，直接校验男女两向、交节前后、两种换日口径。
    terms = {}
    day = sxtwl.fromSolar(1951, 1, 1)
    for _ in range(75):
        if day.hasJieQi() and int(day.getJieQi()) in (1, 3, 5):
            terms[int(day.getJieQi())] = float(day.getJieQiJD())
        day = day.after(1)
    rows = []
    for minute, sex, direction, index, name in (
        (10, "M", 1, 3, "立春"), (10, "F", -1, 1, "小寒"),
        (30, "M", -1, 3, "立春"), (30, "F", 1, 5, "惊蛰"),
    ):
        delta = (terms[index] - civil_jd(1951, 2, 4, 23, minute)) * direction
        for shift in (True, False):
            sa = engine.analyze(1951, 2, 4, 23, minute, gender=sex, late_zi_shift=shift)["dayun"]["start"]
            rows.append({"minute": minute, "gender": sex, "shift": shift, "term": name,
                         "expected": round(delta / 3, 3), "actual": sa.get("start_age_years"),
                         "ok": (delta > 0 and sa["direction"] == direction and name in sa["anchor"]
                                and abs(sa["days"] - delta) <= 0.00051
                                and abs(sa["start_age_years"] - delta / 3) <= 0.00051)})
    record("late_zi_qiyun", all(x["ok"] for x in rows), "晚子交节不得改变起运锚点",
           "立春前庚寅、后辛卯，顺逆和节距 %d/8" % sum(x["ok"] for x in rows),
           {"date": "1951-02-04", "hour": 23, "checks": rows},
           "明本卷一·论起大运法 / dayun.start_age", "high")


def audit_cong_distinctions():
    normal = engine.analyze_pillars("甲子", "丙寅", "甲辰", "丙寅")
    t = rule_of(normal, "R-CG-01") or {}
    checks = " ".join(c.get("result", "") for c in t.get("checks") or [])
    record("cong_normal_explicit", t.get("status") == "not_triggered" and "从格破格主凶" not in checks,
           "普通有根命不进入从格讨论",
           "状态=%s；含破格主凶=%s" % (t.get("status"), "从格破格主凶" in checks),
           {"repro": ["甲子", "丙寅", "甲辰", "丙寅"]}, "congrong.py:128-129; rules.py:548", "high")

    cand = engine.analyze_pillars("戊午", "戊午", "甲戌", "己巳")
    t2 = rule_of(cand, "R-CG-01") or {}
    record("cong_candidate", "弃命从财格" in (t2.get("conclusion") or ""),
           "财旺无依时给出从财候选",
           "结论：%s" % (t2.get("conclusion") or ""),
           {"repro": ["戊午", "戊午", "甲戌", "己巳"]}, "congrong.py:104-113", "high")

    no = engine.analyze_pillars("甲寅", "戊辰", "甲申", "戊辰")
    t3 = rule_of(no, "R-CG-01") or {}
    checks3 = " ".join(c.get("result", "") for c in t3.get("checks") or [])
    record("cong_not_established", t3.get("status") == "not_triggered" and "从格破格主凶" not in checks3,
           "有根且财旺：从格不成立，不输出破格主凶",
           "状态=%s；含破格主凶=%s" % (t3.get("status"), "从格破格主凶" in checks3),
           {"repro": ["甲寅", "戊辰", "甲申", "戊辰"]}, "congrong.py:128-129", "high")

    ch = chart_of(("戊戌", "戊戌", "甲申", "戊戌"))
    res = congrong.cong_ge(ch)
    prof = shishen_profile.build_profile(ch)
    hidden_yin = [p for p in (prof["positions"].get("正印", []) + prof["positions"].get("偏印", []))
                  if p["where"] == "hidden"]
    ok = not (hidden_yin and any(c.get("成立") for c in res["从格候选"]))
    record("cong_hidden_yin", ok, "藏干有印时不得无条件判从格成立",
           "藏印=%s；候选=%s" % ([p["stem"] for p in hidden_yin],
                              [(c["格"], c.get("成立")) for c in res["从格候选"]]),
           {"repro": ["戊戌", "戊戌", "甲申", "戊戌"]}, "congrong.py:85-113", "high")


def audit_hidden_layers():
    ch = chart_of(("癸亥", "癸亥", "甲寅", "甲子"))
    prof = shishen_profile.build_profile(ch)
    pos = prof["positions"].get("偏财", [])
    hidden_only = bool(pos) and all(p["where"] == "hidden" for p in pos)
    tp = _tege(("癸亥", "癸亥", "甲寅", "甲子"))
    tege_yin = _find_pattern(tp, "印綬格")
    rep = engine.analyze_pillars("癸亥", "癸亥", "甲寅", "甲子")
    ss = rule_of(rep, "R-SS-01") or {}
    # 预期修正（R6）：原文“无财星”对应“无天财（透干/本气）”层，不是要求输出里
    # 绝不出现“财印并见”四字；若引擎明确标注“仅中/余气·存疑·两读”，则未把
    # 藏干余气静默当成等价财星，原测试的“不得无保留并列”意图已满足。
    qualified = any(k in (ss.get("conclusion") or "") for k in ("存疑", "两读", "仅中余气"))
    ok = not (hidden_only and tege_yin and tege_yin.get("成立") and
              "财印并见" in (ss.get("conclusion") or "") and not qualified)
    record("hidden_cai_h02", ok, "印綬格无天财 vs 通用财印并见的层间冲突",
           "偏财位置=%s；tege 印綬=%s；R-SS=%s" % (
               [(p["stem"], p["where"], p.get("qi")) for p in pos],
               tege_yin and tege_yin.get("成立"), ss.get("conclusion")),
           {"repro": ["癸亥", "癸亥", "甲寅", "甲子"]},
           "tege.py:105-113; shishen_profile.py:24-47; rules.py:308-363", "high")

    hidden_break = _tege(("甲子", "癸酉", "甲午", "丙寅"))
    zg = _find_pattern(hidden_break, "正官格")
    gl = _find_pattern(hidden_break, "归禄格")
    ok = all(c is None or any(("藏" in x) or ("欠定" in x) for x in (c["破格"] + c["欠定"]))
             for c in (zg, gl))
    record("hidden_break_reason", ok, "藏干伤官/官星破格须标明层次或欠定",
           "正官=%s；归禄=%s" % (zg and (zg["成立"], zg["破格"]), gl and (gl["成立"], gl["破格"])),
           {"repro": ["甲子", "癸酉", "甲午", "丙寅"]}, "tege.py:214-258", "medium")

    res = congrong.cong_ge(chart_of(("乙丑", "庚辰", "乙酉", "丙子")))
    root = res["无根判定"]
    ok = (root.get("本气根支") == [] and root.get("中气根支") == ["辰"]
          and "欠定" in root.get("依据", ""))
    record("yuqi_root_label", ok, "乙见辰藏乙只记中气根，能否依托须标欠定",
           "中气根支=%s；说明=%s" % (root.get("中气根支"), root.get("依据")),
           {"repro": ["乙丑", "庚辰", "乙酉", "丙子"]}, "congrong.py:60-75", "medium")


def audit_state_propagation():
    ch = chart_of(("己丑", "癸巳", "丁酉", "己亥"))
    hj = heju.heju_profile(ch)
    ok = (hj.get("会财") and not hj.get("会财_成局") and
          any(x["成局"] is False for x in hj["会局关系"]))
    record("heju_cai_broken_flag", ok, "会财受破：存在与成局分离",
           "会财=%s 成局=%s 关系=%s" % (hj.get("会财"), hj.get("会财_成局"),
                                      [(x["局"], x["关系"], x["成局"]) for x in hj["会局关系"]]),
           {"repro": ["己丑", "癸巳", "丁酉", "己亥"]}, "heju.py:146-177", "high")

    ch2 = chart_of(("乙丑", "辛巳", "乙酉", "己亥"))
    hj2 = heju.heju_profile(ch2)
    ok2 = (hj2.get("会官杀") and not hj2.get("会官杀_成局") and
           any(x["成局"] is False for x in hj2["会局关系"]))
    record("heju_sha_broken_flag", ok2, "会官杀受破：存在与成局分离",
           "会官杀=%s 成局=%s" % (hj2.get("会官杀"), hj2.get("会官杀_成局")),
           {"repro": ["乙丑", "辛巳", "乙酉", "己亥"]}, "heju.py:146-177", "high")

    rep = engine.analyze_pillars("己巳", "己巳", "甲子", "己巳")
    hg = rule_of(rep, "R-HG-01") or {}
    cg = rule_of(rep, "R-CG-01") or {}
    ok = (hg.get("status") == "triggered" and cg.get("status") in ("triggered", "indeterminate")
          and any(c["rule_id"] == "R-CG-01" and "化气" in str(c) for c in rep["conflicts"]))
    record("huagi_cong_conflict", ok, "化气与从格并列须有冲突/竞争标记",
           "R-HG=%s R-CG=%s conflicts=%s" % (hg.get("status"), cg.get("status"),
                                            rep.get("conflicts")),
           {"repro": ["己巳", "己巳", "甲子", "己巳"]}, "huagi.py; congrong.py; engine.py", "high")

    ch3 = chart_of(("己卯", "丁卯", "丙辰", "壬辰"))
    res = geju_life_death.geju_life_death(ch3, "庚申", "癸亥")
    tr = res["岁运触发"]
    sijue = tr.get("死绝", [])
    ok = (tr.get("状态", "").startswith("已检查") and bool(tr.get("引动病根")) and
          any(x.get("源") == "大运" and x.get("长生") == "绝" for x in sijue))
    record("suiyun_h04_checked", ok, "H-04 岁运引动可计算并检出大运死绝",
           "状态=%s；死绝=%s；引动=%s" % (tr.get("状态"), sijue,
                                       [(d["病根"], d["级别"]) for d in tr.get("引动病根", [])]),
           {"repro": ["己卯", "丁卯", "丙辰", "壬辰", "癸亥运", "庚申年"]},
           "geju_life_death.py:109-153", "high")

    roots = [r["病根"] for r in res.get("原局病根", [])]
    dong = [d["病根"] for d in tr.get("引动病根", [])]
    before = geju_life_death.geju_life_death(ch3, None, "癸亥")
    ok = (before["原局病根"] == res["原局病根"]
          and not any("破印" in d["病根"] for d in before["岁运触发"]["引动病根"])
          and any("破印" in d["病根"] and d.get("源") == "流年" and d.get("干支") == "庚申"
                  and "偏财" in d["引动岁运十神"] for d in tr["引动病根"]))
    record("suiyun_h04_poyin_path", ok, "H-04 庚申破印须进入推理路径",
           "原局病根=%s；引动=%s" % (roots, dong),
           {"repro": ["己卯", "丁卯", "丙辰", "壬辰", "癸亥运", "庚申年"],
            "original": "庚申年，水七杀生于申，乃被庚申破印，故不吉"},
           "geju_life_death.py:88-153", "high")


def audit_tege():
    patterns = [
        ("合禄格", ("戊辰", "庚申", "戊子", "庚申")),
        ("印綬格", ("戊戌", "庚申", "癸酉", "庚申")),
        ("归禄格", ("甲子", "丙寅", "甲寅", "丙寅")),
        ("壬骑龙背格", ("壬辰", "甲辰", "壬子", "庚子")),
        ("六乙鼠贵格", ("乙丑", "己卯", "乙亥", "丙子")),
        ("井栏叉格", ("庚申", "戊子", "庚辰", "丙子")),
        ("刑合格", ("癸丑", "甲寅", "癸卯", "甲寅")),
        ("子遥巳格", ("甲子", "丙子", "甲子", "甲子")),
        ("丑遥巳格", ("辛丑", "辛丑", "辛卯", "己丑")),
        ("时上偏财格", ("甲子", "丙寅", "戊子", "壬子")),
        ("六阴朝阳格", ("辛丑", "辛卯", "辛卯", "戊子")),
        ("杂气财官格", ("甲子", "丙辰", "甲子", "丙寅")),
        ("时上一位贵格", ("甲子", "丙寅", "甲子", "庚午")),
        ("飞天禄马格", ("庚子", "戊子", "庚子", "丙子")),
    ]
    missing = []
    for name, gz in patterns:
        if not _find_pattern(_tege(gz), name):
            missing.append(name)
    extra = []
    for name, gz in (("正官格", ("甲子", "癸酉", "甲午", "丙寅")),
                     ("月上偏官格", ("甲子", "丙申", "甲子", "丙寅"))):
        if not _find_pattern(_tege(gz), name):
            extra.append(name)
    record("tege_16_patterns", not missing and not extra, "16 类命名格局最小输入实跑",
           "缺失=%s；正官/月上偏官缺失=%s" % (missing, extra),
           {"patterns": [p[0] for p in patterns]}, "tege.py:74-289", "high")

    # 卷五“拱贵格”“拱禄格”日时表残缺。原审计输入日时倒置，保留为反例。
    positive = [("甲寅", "甲子"), ("戊申", "戊午"), ("己未", "己巳"), ("戊辰", "戊午")]
    hits = [_find_pattern(_tege(("甲子", "辛丑", day, hour)), "拱禄拱贵")
            for day, hour in positive]
    negative = _find_pattern(_tege(("甲子", "丙寅", "甲子", "丙寅")), "拱禄拱贵")
    ok = negative is None and all(x and x["欠定"] and not x["成立"] and not x["破格"] for x in hits)
    record("tege_gonglu", ok, "拱禄拱贵仅在有据的日时对标欠定",
           "日时对命中 %d/4，反例命中=%s" % (sum(bool(x) for x in hits), bool(negative)),
           {"pairs": positive, "negative": ["甲子", "丙寅", "甲子", "丙寅"]},
           "明本卷五·拱贵格、拱禄格 / YH-P-047、091", "medium")

    over = _find_pattern(_tege(("壬辰", "甲辰", "壬子", "庚子")), "月上偏官格")
    record("tege_yueshang_over_one", over is not None and not over.get("成立"),
           "月上偏官『只要一位』：多杀不得判成立",
           "月上偏官=%s" % ((over and (over["成立"], over["欠定"])),),
           {"repro": ["壬辰", "甲辰", "壬子", "庚子"]}, "tege.py:242-258", "high")

    weak = _find_pattern(_tege(("甲子", "丙子", "甲午", "庚午")), "时上一位贵格")
    record("tege_shishang_weak", weak is not None and not weak.get("成立"),
           "时上一位贵须日主刚强：无根不得判成立",
           "时上一位贵=%s" % ((weak and (weak["成立"], weak["欠定"])),),
           {"repro": ["甲子", "丙子", "甲午", "庚午"]}, "tege.py:260-269", "high")

    well = _find_pattern(_tege(("庚寅", "甲申", "庚子", "庚辰")), "井栏叉格")
    record("tege_jinglan_broken", well is not None and not well.get("成立"),
           "井栏叉：申子辰受寅冲不得判成立",
           "井栏叉=%s" % ((well and (well["成立"], well["破格"], well["欠定"])),),
           {"repro": ["庚寅", "甲申", "庚子", "庚辰"]}, "tege.py:140-155", "high")


def audit_changsheng():
    bad = [s for s, sid in changsheng.SI_DI.items()
           if changsheng.stage(s, sid)[0] != "死"]
    record("changsheng_sidi", not bad, "十干死地与 YH-P-066 逐一吻合",
           "不一致=%s" % bad, {"checked": len(changsheng.SI_DI)},
           "changsheng.py:24-31,60-65", "high")

    checks = [
        ("甲亥", changsheng.stage("甲", "亥")[0], "长生"),
        ("甲午", changsheng.stage("甲", "午")[0], "死"),
        ("乙午", changsheng.stage("乙", "午")[0], "长生"),
        ("乙亥", changsheng.stage("乙", "亥")[0], "死"),
        ("丙亥", changsheng.stage("丙", "亥")[0], "绝"),
        ("丙申", changsheng.stage("丙", "申")[0], "病"),
    ]
    bad2 = [x for x in checks if x[1] != x[2]]
    record("changsheng_stages", not bad2, "十二长生关键位序",
           "不一致=%s" % bad2, {"checks": checks}, "changsheng.py:34-44", "high")

    res = geju_life_death.geju_life_death(
        chart_of(("己卯", "丁卯", "丙辰", "壬辰")), "庚申", "癸亥")
    sijue = res["岁运触发"].get("死绝", [])
    ok = any(x.get("支") == "亥" and x.get("长生") == "绝" for x in sijue)
    record("changsheng_suiyun", ok, "H-04 日主丙在癸亥运为绝",
           "死绝=%s" % sijue, {"repro": ["丙日", "癸亥运"]},
           "geju_life_death.py:65-75", "high")


def audit_r5_integration():
    rep = engine.analyze(1990, 5, 20, 14, 30, gender="M", name=None, liunian_year=2026)
    names = [r.get("rule_id") for r in rep.get("rules", [])]
    record("r5_ruleset", "R-TG-01" in names and len(names) == 17,
           "R5 规则集含命名格局且为 17 条",
           "规则数=%d；含R-TG-01=%s" % (len(names), "R-TG-01" in names),
           {"rules": names}, "engine.py:138-156", "high")

    sample_path = os.path.join(RESEARCH, "protocol", "sample_report.json")
    sample = json.load(open(sample_path, encoding="utf-8")) if os.path.exists(sample_path) else {}
    sample_rules = sample.get("rules", [])
    case_path = os.path.join(RESEARCH, "protocol", "sample_case_report.json")
    with open(case_path, encoding="utf-8") as fh:
        case_sample = json.load(fh)
    synced = all([r["rule_id"] for r in ex["rules"]] == names
                 and ex["meta"]["version"] == engine.VERSION for ex in (sample, case_sample))
    record("r5_sample_sync", synced,
           "协议样例与引擎规则集同步",
           "样例=%d / 引擎=%d" % (len(sample_rules), len(names)),
           {"sample": [r.get("rule_id") for r in sample_rules]},
           "protocol/sample_report.json", "high")

    version = getattr(engine, "VERSION", None)
    kb_batch = (rep.get("meta") or {}).get("kb_batch")
    record("r5_version", version not in (None, "0.1.0") or kb_batch not in (None, "P0", "P0+P2"),
           "规则集变更须更新版本/KB 批次指纹",
           "VERSION=%s；kb_batch=%s" % (version, kb_batch),
           {}, "engine.py:20,188-189", "medium")

    t = rule_of(rep, "R-GJ-01") or {}
    cites = t.get("citations") or []
    quote = next((c.get("quote", "") for c in cites if c.get("passage_id") == "YH-P-066"), "")
    p066 = PASSAGES.get("YH-P-066") or {}
    norm = lambda s: re.sub(r"[\s\W_]+", "", s or "")
    exact = bool(quote) and norm(quote) in norm("".join(p066.get("original_text") or []))
    record("r5_citation_exact", exact, "YH-P-066 引文须为原文直引",
           "引文=%s" % quote,
           {"passage": "YH-P-066"}, "rules.py:515-523", "medium")


def main():
    RESULTS.clear()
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
    audit_late_zi_expanded()
    audit_cong_distinctions()
    audit_hidden_layers()
    audit_state_propagation()
    audit_tege()
    audit_changsheng()
    audit_r5_integration()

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
