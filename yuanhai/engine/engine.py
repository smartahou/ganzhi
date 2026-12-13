# -*- coding: utf-8 -*-
"""《渊海子平》专项命理引擎 v0（P0 批）。

analyze() 输出完整推演报告：
- 输入与历法口径；
- 四柱、藏干、十神、五行分布、制化候选；
- 大运（起运、十步、接木标记）；
- 流年与岁运互动；
- 每条规则的 trace（为何触发/未触发/欠定/冲突/挂起）；
- 结论汇总、冲突清单、未决清单、引证清单。
"""
import datetime

from . import calendar as cal
from . import dayun as dy
from . import paipan
from . import rules
from . import shishen_profile

VERSION = "0.2.1"


def _mark_competing_readings(traces):
    """只比较同一流年的两条关联路径，保留各自的对象和依据。"""
    by_id = {t["rule_id"]: t for t in traces}
    annual = by_id["R-TS-01"]
    pattern = by_id["R-GJ-01"]
    if not annual.get("rescue_candidates"):
        return
    for item in pattern.get("wealth_arrivals", []):
        if item["源"] == "流年":
            pattern["conflicts"].append({
                "with": "R-TS-01", "issue": item["干支"] + "日犯岁君有救线索与岁财破印线索并见",
                "adjudication": "前者论日干与岁干，后者论财与月印。分别保留，未定总断。",
            })


def analyze_pillars(year_gz, month_gz, day_gz, hour_gz, gender="M", name=None,
                    liunian_ganzhi=None, dayun_ganzhi=None):
    """由给定四柱回推（原典命例用）。不排历，不做起运；可显式给定流年/大运干支。"""
    chart = paipan.build_chart_from_pillars([year_gz, month_gz, day_gz, hour_gz], gender)
    step = None
    if dayun_ganzhi:
        step = {"ganzhi": dayun_ganzhi, "start_age": 0, "end_age": 10,
                "note": "由命例给定，未按起运推排"}
    traces = [
        rules.rule_yueling_siquan(),
        rules.rule_yang_ren(chart),
        rules.rule_taisui(chart, liunian_ganzhi, step),
        rules.rule_zheng_taisui(chart, liunian_ganzhi, step),
        rules.rule_shishen_structure(chart),
        rules.rule_day_shensha(chart),
        rules.rule_body_nature(chart),
        rules.rule_yueling_tigang(chart),
        rules.rule_heju(chart),
        rules.rule_huagi(chart),
        rules.rule_tege(chart),
        rules.rule_yongshen_guard(chart),
        rules.rule_cong_ge(chart),
        rules.rule_geju_life_death(chart, liunian_ganzhi, dayun_ganzhi),
        rules.rule_liuqin(chart, gender),
        rules.rule_nvming(chart, gender),
    ]
    if dayun_ganzhi:
        traces.append(rules._trace(
            "R-DY-01", "大运结构（命例给定）", ["YH-A-009"], ["YH-P-008"],
            "indeterminate", {"大运": dayun_ganzhi},
            [{"desc": "输入", "result": "大运由原典命例给定，未按出生时刻推排", "evidence": "YH-P-007 例"}],
            "按原文给定之大运参与岁运规则；起运与接木未计算。", []))
    else:
        traces.append(rules.rule_dayun(chart, None, liunian_ganzhi, None, None))

    _mark_competing_readings(traces)
    conclusions = []
    conflicts = []
    for t in traces:
        if t["status"] in ("triggered", "indeterminate", "conflict"):
            conclusions.append({
                "rule_id": t["rule_id"], "name": t["name"], "statement": t["conclusion"],
                "status": t["status"], "level": "原文规则+引擎裁决（详见 checks 与 citations）",
            })
        for c in t.get("conflicts", []):
            conflicts.append(dict(c, rule_id=t["rule_id"]))

    report = {
        "meta": {
            "engine": "yuanhai",
            "version": VERSION,
            "kb_batch": "R7",
            "mode": "given_pillars",
            "generated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "disclaimers": [
                "本报告按给定四柱执行《渊海子平》已算法化条文；不起运、不排历。",
                "原典命例只复现推理要素，不复现结论。",
            ],
        },
        "input": {"name": name, "pillars": [year_gz, month_gz, day_gz, hour_gz],
                  "gender": gender, "liunian": liunian_ganzhi, "dayun": dayun_ganzhi},
        "chart": {
            "pillars": chart["pillars"],
            "day_master": chart["day_master"],
            "wuxing": chart["wuxing"],
            "zhihua_candidates": chart["zhihua_candidates"],
            "yang_ren": chart["yang_ren"],
            "static": shishen_profile.analyze_static(chart),
        },
        "rules": traces,
        "conclusions": conclusions,
        "conflicts": conflicts,
        "unresolved": [
            {"item": "月令司权（人元用事日数）", "reason": "底本文字疑讹，待对校本", "ref": "R-AD-01"},
            {"item": "半合/拱合", "reason": "三合、三会已检查齐支与六冲，缺一支能否成局待考", "ref": "YH-A-025"},
            {"item": "神煞诸篇", "reason": "维基A缺卷一神煞全套；明本M卷一起例齐备，引擎已实现日贵/魁罡/金神/日德/日刃/阳刃/天乙等，余待补", "ref": "docs/keben_collation.md"},
        ],
        "citations": {
            "passages": sorted({p for t in traces for p in t["passage_ids"]}),
            "algorithms": sorted({a for t in traces for a in t["algorithm_ids"]}),
        },
    }
    return _round_floats(report)

def _round_floats(obj, nd=3):
    if isinstance(obj, float):
        return round(obj, nd)
    if isinstance(obj, dict):
        return {k: _round_floats(v, nd) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_round_floats(v, nd) for v in obj]
    return obj


def analyze(y, m, d, hour, minute=0, gender="M", name=None, liunian_year=None,
            late_zi_shift=True, dayun_count=10):
    chart = paipan.build_chart(y, m, d, hour, minute, gender, late_zi_shift=late_zi_shift)
    pc = chart.pop("_pc")

    dayun_data = dy.dayun_full(pc, y, m, d, hour, minute, gender, count=dayun_count)

    liunian_gz = None
    liunian_info = None
    if liunian_year:
        liunian_gz = cal.liunian_ganzhi(liunian_year)
        liunian_info = {"year": liunian_year, "ganzhi": liunian_gz,
                        "note": "流年按立春为界之标称年干支（按年份索引）"}

    # 当年大运步（供岁运规则用）
    current_step = None
    if liunian_year:
        age = liunian_year - y
        for st in dayun_data["steps"]:
            if st["start_age"] <= age < st["end_age"]:
                current_step = st
                break

    traces = [
        rules.rule_yueling_siquan(),
        rules.rule_yang_ren(chart),
        rules.rule_taisui(chart, liunian_gz, current_step),
        rules.rule_zheng_taisui(chart, liunian_gz, current_step),
        rules.rule_shishen_structure(chart),
        rules.rule_day_shensha(chart),
        rules.rule_body_nature(chart),
        rules.rule_yueling_tigang(chart),
        rules.rule_heju(chart),
        rules.rule_huagi(chart),
        rules.rule_tege(chart),
        rules.rule_yongshen_guard(chart),
        rules.rule_cong_ge(chart),
        rules.rule_geju_life_death(chart, liunian_gz, current_step["ganzhi"] if current_step else None),
        rules.rule_liuqin(chart, gender),
        rules.rule_nvming(chart, gender),
        rules.rule_dayun(chart, dayun_data, liunian_gz, liunian_year, y),
    ]

    _mark_competing_readings(traces)
    conclusions = []
    conflicts = []
    for t in traces:
        if t["status"] in ("triggered", "indeterminate", "conflict"):
            conclusions.append({
                "rule_id": t["rule_id"],
                "name": t["name"],
                "statement": t["conclusion"],
                "status": t["status"],
                "level": "原文规则+引擎裁决（详见 checks 与 citations）",
            })
        for c in t.get("conflicts", []):
            conflicts.append(dict(c, rule_id=t["rule_id"]))

    unresolved = [
        {"item": "月令司权（人元用事日数）", "reason": "底本文字疑讹，待对校本", "ref": "R-AD-01 / YH-P-001"},
        {"item": "神煞诸篇（天乙贵人、驿马、空亡、桃花等）", "reason": "维基A缺卷一神煞全套；明本M卷一齐备，引擎已实现部分，余按M起例待补", "ref": "docs/keben_collation.md"},
        {"item": "半合/拱合", "reason": "三合、三会已检查齐支与六冲，缺一支能否成局待考", "ref": "YH-A-025"},
        {"item": "旺衰定量阈值", "reason": "原文未给量化；当前加权阈值为启发式（推导层）", "ref": "YH-A-003"},
        {"item": "岁运吉凶两说", "reason": "YH-P-008 内部矛盾，并列保存", "ref": "R-DY-01 conflicts"},
    ]

    passages = sorted({p for t in traces for p in t["passage_ids"]} |
                      {"YH-P-000", "YH-P-002", "YH-P-003", "YH-P-004", "YH-P-005"})
    algorithms = sorted({a for t in traces for a in t["algorithm_ids"]} |
                        {"YH-A-001", "YH-A-002", "YH-A-003", "YH-A-005"})

    report = {
        "meta": {
            "engine": "yuanhai",
            "version": VERSION,
            "kb_batch": "R7",
            "generated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "disclaimers": [
                "本报告仅执行《渊海子平》底本 A 与明本 M 已接入的条文，规则见各项引证。",
                "藏干气位、旺衰阈值及按年干定起运顺逆等计算约定与原文分列。",
                "‘剋重者死’等极言仅作危急候选呈现，不作确定性生死判断。",
                "原典命例复推只复现其推理要素，不复现其结论。",
            ],
        },
        "input": {
            "name": name,
            "solar": chart["solar"],
            "gender": gender,
            "liunian": liunian_info,
            "conventions": chart["calendar_ctx"]["conventions"],
            "calendar_notes": chart["calendar_ctx"]["notes"],
            "jie_ctx": chart["calendar_ctx"]["jie_ctx"],
        },
        "chart": {
            "pillars": chart["pillars"],
            "day_master": chart["day_master"],
            "wuxing": chart["wuxing"],
            "zhihua_candidates": chart["zhihua_candidates"],
            "yang_ren": chart["yang_ren"],
            "static": shishen_profile.analyze_static(chart),
        },
        "dayun": {
            "start": dayun_data["start"],
            "steps": dayun_data["steps"],
            "current_step": current_step,
        },
        "rules": traces,
        "conclusions": conclusions,
        "conflicts": conflicts,
        "unresolved": unresolved,
        "citations": {
            "passages": passages,
            "algorithms": algorithms,
            "kb_files": [
                "kb/passages/vol00_foundation.json",
                "kb/passages/p2_tenshen.json",
                "kb/passages/p1_p3.json",
                "kb/passages/p3_remainder.json",
                "kb/passages/p4_head.json",
                "kb/algorithms/vol00.json",
                "kb/algorithms/p2.json",
                "kb/algorithms/p3.json",
                "kb/algorithms/p4.json",
                "kb/passages/m_bu.json",
                "kb/passages/m_vol3_5.json",
                "kb/algorithms/m_bu.json",
                "kb/algorithms/m_vol3_5.json",
                "kb/algorithms/r5.json",
                "kb/chapters.json",
            ],
        },
    }
    return _round_floats(report)
