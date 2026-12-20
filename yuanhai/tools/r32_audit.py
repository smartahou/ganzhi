# -*- coding: utf-8 -*-
"""R32: 六亲层（六亲总篇 YH-012 论父/母/兄弟/妻妾/子息/小儿）73 段逐条映射 + 32 条新谓词实算。

仅据固定 A 本《渊海子平》，不引他书补义；旬空按六十甲子旬推导（公共历法）。
输出：docs/liuqin_rule_map.json（逐条分类/映射/覆盖状态）、docs/r32_results.json。
"""
import json
from collections import Counter

from yuanhai.engine import paipan, liuqin_rules as lr, calendar as cal
from yuanhai.tools import r13b_audit as base, r15f_audit as f15, r13ag_audit as ag

# 段落id -> (分类, 映射, 覆盖状态, 说明)
MAP = {
    # 总纲与配属（P001-P010）
    "YH-012-P001": ("定义", "YH-A-018 / R-LQ-01", "已覆盖", "六亲范围定义（父母兄弟妻财子孙）；R-LQ-01 配属已内置"),
    "YH-012-P002": ("定义", "R-LQ-01 / YH-A-018", "已覆盖", "十神六亲通用配属已入严格引擎 R-LQ-01"),
    "YH-012-P003": ("定义", "R-LQ-01 / R-NV-01", "已覆盖", "妇人另套配属（官=夫、杀=偏夫、食神男、伤官女）已入 R-LQ-01/R-NV-01"),
    "YH-012-P004": ("元原则", "R-LQ-01 / YH-A-018", "部分覆盖", "经云「男取剋干为嗣，女取干生为子息」；配属并列已入 R-LQ-01，经云口径未单独判定"),
    "YH-012-P005": ("定义", "R-LQ-01", "已覆盖", "宫位（年祖上/月父母兄弟/日妻妾己身）已入 R-LQ-01 宫位"),
    "YH-012-P006": ("条件断", "R-LQ-01 / YH-A-018", "已覆盖", "六亲受剋五条（印见财/比劫阳刃/官杀多/食伤多/枭印伤孙）已入严格引擎 R-LQ-01 受克候选"),
    "YH-012-P007": ("条件断", "R-SS-70", "R32 新规则", "六亲星透干作合（含日干作比肩）→不正候选（七句同规则）"),
    "YH-012-P008": ("条件断", "R-LQ-01 / R-SS-72", "部分覆盖", "受克候选有；甲日逐字例举未逐条化；孤神寡宿/空亡未建"),
    "YH-012-P009": ("条件断", "R-SS-71", "R32 新规则", "五行空亡：金火水上吉、木土主凶（旬空按六十甲子旬推导）"),
    "YH-012-P010": ("口诀", "R-SS-72 / R-SS-76 / R-SS-80", "部分覆盖", "六亲捷要歌各句散见父/母/兄弟规则；「夫妇相刑值退神」「食神有寿」未联判"),
    # 论父（P011-P017）
    "YH-012-P011": ("篇题", "", "非断语", "论父（篇题）"),
    "YH-012-P012": ("定义", "R-LQ-01", "已覆盖", "偏财是父已入 R-LQ-01 配属"),
    "YH-012-P013": ("条件断", "R-SS-72", "R32 新规则", "比劫重/日主局全/父临死绝冲刑→剋父；官杀为救"),
    "YH-012-P014": ("条件断", "R-SS-73", "R32 新规则", "日主旺而父星衰（偏财载体≤1）→有疾少靠"),
    "YH-012-P015": ("条件断", "R-SS-89 / R-SS-77", "部分覆盖", "偏财生旺/印助可检；贵人/天月德查法表未建"),
    "YH-012-P016": ("条件断", "R-SS-74", "R32 新规则", "偏财透干坐官杀支→父死他乡（凶候选）"),
    "YH-012-P017": ("条件断", "R-SS-75", "R32 新规则", "偏财五行临月令衰病死墓绝→父平常不得父力"),
    # 论母（P018-P025）
    "YH-012-P018": ("篇题", "", "非断语", "论母（篇题）"),
    "YH-012-P019": ("定义", "R-LQ-01", "已覆盖", "正印者生我之身（母）已入 R-LQ-01 配属"),
    "YH-012-P020": ("条件断", "R-SS-76", "R32 新规则", "正印见财→剋母；财多（载体≥2）→母嫁二夫（类比）"),
    "YH-012-P021": ("条件断", "", "待建模", "「一戊失地、或被剋，主母伤前夫」语义未明"),
    "YH-012-P022": ("条件断", "R-SS-77 / 十二运", "部分覆盖", "印临沐浴可检（十二运）；桃花查法表未建"),
    "YH-012-P023": ("条件断", "R-SS-77", "R32 新规则", "印五行临月支或日支长生→母慈淑寿长"),
    "YH-012-P024": ("条件断", "R-SS-78", "R32 新规则", "印临阳刃/绝墓死→母不贤或有疾（孤寡未建）"),
    "YH-012-P025": ("元原则", "", "非断语", "态度原则（须以理推）"),
    # 论兄弟姊妹（P026-P035）
    "YH-012-P026": ("篇题", "", "非断语", "论兄弟姊妹（篇题）"),
    "YH-012-P027": ("定义", "R-LQ-01", "已覆盖", "比肩者兄弟也已入 R-LQ-01 配属"),
    "YH-012-P028": ("条件断", "R-LQ-01", "部分覆盖", "比肩=兄弟已入 R-LQ-01；阳干为兄、阴干为弟妹之分未建模"),
    "YH-012-P029": ("条件断", "R-SS-79", "R32 新规则", "七杀见比肩（剋兄）、正官见劫财（伤弟）"),
    "YH-012-P030": ("条件断", "R-SS-80", "R32 新规则", "比劫载体≥2 且财载体≥1→兄弟姊妹夺财不和"),
    "YH-012-P031": ("条件断", "R-SS-70", "R32 新规则", "见己合甲（日干比肩作合）→兄姊不正（与 P007 同规则）"),
    "YH-012-P032": ("条件断", "", "待建模", "「见庚，弟妹不正」与 P029「见庚剋兄、见辛伤弟」称谓不一致，语义存疑"),
    "YH-012-P033": ("条件断", "", "待建模", "「杀合会乙木而伤甲」条件未形式化"),
    "YH-012-P034": ("条件断", "", "待建模", "「甲木寅月，乙木受制」条件未形式化"),
    "YH-012-P035": ("元原则", "", "非断语", "总括（以休旺死绝推之）"),
    # 论妻妾（P036-P053）
    "YH-012-P036": ("篇题", "", "非断语", "论妻妾（篇题）"),
    "YH-012-P037": ("定义", "R-LQ-01", "已覆盖", "正财正妻、偏财妾已入 R-LQ-01 配属"),
    "YH-012-P038": ("定义", "R-LQ-01", "已覆盖", "甲见己正财、戊偏财（配属例举）"),
    "YH-012-P039": ("条件断", "R-SS-81", "R32 新规则", "支全比劫三合/三会→伤妻（男命）"),
    "YH-012-P040": ("条件断", "R-SS-15", "实验覆盖", "日柱干支同五行剋妻由 R-SS-15 承接（甲寅为其中一例）"),
    "YH-012-P041": ("条件断", "R-SS-82", "R32 新规则", "财五行临月令衰病死墓绝→妻有疾不贤/年高再嫁（男命）"),
    "YH-012-P042": ("条件断", "R-SS-70", "部分覆盖", "甲日见癸（戊癸合，偏财作合）→妾不正；需偏财戊并透方触发"),
    "YH-012-P043": ("条件断", "R-LQ-01", "部分覆盖", "正财（己）与财库（丑未）可检；「自安」断语未联判"),
    "YH-012-P044": ("条件断", "R-SS-20 / R-SS-82", "部分覆盖", "比肩分夺（R-SS-20 偏财怕兄弟）与财临沐浴可检；桃花查法表未建"),
    "YH-012-P045": ("条件断", "R-SS-83", "R32 新规则", "月支或日支本气财官→妻多内助得妻财（男命）"),
    "YH-012-P046": ("条件断", "R-SS-84", "R32 新规则", "偏财载体多于正财→妾胜于妻（男命）"),
    "YH-012-P047": ("条件断", "R-SS-85", "R32 新规则", "正财载体≥2 且偏财≥1→妻不容妾（男命）"),
    "YH-012-P048": ("条件断", "R-SS-86", "R32 新规则", "官杀载体≥2→妻招干蛊可畏（男命）"),
    "YH-012-P049": ("条件断", "R-SS-87", "R32 新规则", "财与官杀并见→为人怕妻；见杀尤忌（男命）"),
    "YH-012-P050": ("条件断", "R-SS-88", "R32 新规则", "财载体≥2 且 G17 弱→妻反胜夫（男命）"),
    "YH-012-P051": ("条件断", "R-SS-89", "R32 新规则", "财五行临月令生旺→妻妾和顺得妻力（男命）"),
    "YH-012-P052": ("条件断", "", "待建模", "「日坐空亡」口径有歧：日支在本旬内不空，或指年旬空；暂搁置"),
    "YH-012-P053": ("条件断", "R-SS-57", "部分覆盖", "孤鸾日由 R-SS-57 承接；阴错阳差日表 A 本未列，待建模"),
    # 论子息（P054-P067）
    "YH-012-P054": ("篇题", "", "非断语", "论子息（篇题）"),
    "YH-012-P055": ("定义", "R-LQ-01", "已覆盖", "七杀者子也已入 R-LQ-01 配属"),
    "YH-012-P056": ("条件断", "R-LQ-01 / R-SS-91", "部分覆盖", "官杀=子、伤官见官子孙凶顽可检；桃花/天月德/贵人/禄马未建"),
    "YH-012-P057": ("条件断", "R-SS-90", "R32 新规则", "阳日阳时男重见/阳日阴时先男后女/阴日阴时女重见/阴日阳时先女后男"),
    "YH-012-P058": ("条件断", "R-SS-91", "R32 新规则", "伤官载体≥1 且正官载体≥1→子孙凶顽"),
    "YH-012-P059": ("条件断", "R-SS-92", "R32 新规则", "时上伤官或时支落旬空→难为子息"),
    "YH-012-P060": ("条件断", "R-SS-93", "R32 新规则", "女命食伤见印/枭→难得子（与 P003 妇人配属存张力，并列不裁）"),
    "YH-012-P061": ("条件断", "R-SS-94", "R32 新规则", "男命官杀载体与月令十二运：得地有子/太过多剋夭/死绝减半"),
    "YH-012-P062": ("条件断", "R-SS-94 / 十二运", "部分覆盖", "官杀得地/休囚死绝由 R-SS-94 承接；勾绞/孤神寡宿/空虚未建"),
    "YH-012-P063": ("条件断", "R-SS-95", "R32 新规则", "子星（官杀）五行临时支十二运取子数（长生7…死0；甲子时庚死为0）"),
    "YH-012-P064": ("条件断", "R-SS-96", "R32 新规则", "男命原局无官杀、时支非生旺，大运见官杀→主有子；运过却无"),
    "YH-012-P065": ("条件断", "R-SS-97", "R32 新规则", "原局有官杀，大运见伤食或临休衰绝弱→伤损其子"),
    "YH-012-P066": ("条件断", "R-SS-98", "R32 新规则", "七杀载体数即子数：无杀无子/一杀一子/二杀二子"),
    "YH-012-P067": ("条件断", "R-SS-99", "R32 新规则", "官杀≥2 且 G17 旺/月令官杀→多子"),
    # 论小儿（P068-P073）
    "YH-012-P068": ("篇题", "", "非断语", "论小儿（篇题）"),
    "YH-012-P069": ("条件断", "R-SS-100", "R32 新规则", "小儿财载体≥2（或大运财旺）→庶出螟蛉剋父母（原文家世类比）"),
    "YH-012-P070": ("条件断", "", "待建模", "产育形貌民间说（甲侧生/丁偏生等），语义未明"),
    "YH-012-P071": ("条件断", "R-SS-101", "R32 新规则", "小儿 G17 弱→难养；旺而见财/官杀/伤官/阳刃→多灾；旺而印生无财→灾少"),
    "YH-012-P072": ("元原则", "", "非断语", "原则（所畏之辰勿行运岁君助之）"),
    "YH-012-P073": ("条件断", "R-SS-100", "R32 新规则", "大畏财旺→庶出螟蛉剋父母（同 P069 规则）；「行运早」未建模"),
}

STATUSES = ("已覆盖", "实验覆盖", "部分覆盖", "R32 新规则", "待建模", "非断语")


def _corpus_texts():
    corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
    return {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}


def _verify_quotes():
    texts = _corpus_texts()
    out = []
    for rid, meta in lr.RULES.items():
        pid = meta["paragraph_id"]
        out.append({"rule_id": rid, "paragraph_id": pid, "quote": meta["quote"],
                    "quote_in_corpus": meta["quote"] in texts.get(pid, "")})
    return out


def _known_charts():
    known = set(f15.ab.known())
    for path in (f15.ab.PATH, ag.PATH):
        known |= {tuple(x["pillars"]) for x in json.loads((base.ROOT / path).read_text(encoding="utf8"))["cases"]}
    return sorted({tuple(p) for p in known if f15.calendar_consistent(p)})


def _scan_rules():
    charts = _known_charts()
    agg, samples = Counter(), {}
    luck_agg, luck_samples = Counter(), {}
    for p in charts:
        try:
            c = paipan.build_chart_from_pillars(list(p))
        except Exception:
            continue
        for gender in ("M", "F"):
            for r in lr.evaluate_all(c, dayun=None, gender=gender):
                key = "{}({}):{}".format(r["rule_id"], gender, r["status"])
                agg[key] += 1
                sk = "{}:{}".format(r["rule_id"], r["verdict"])
                if r["status"] == "triggered" and sk not in samples:
                    samples[sk] = {"四柱": list(p), "性别": gender, "verdict": r["verdict"],
                                   "detail": r["detail"]}
        for gz in cal.JIAZI:
            for rid in ("R-SS-96", "R-SS-97", "R-SS-100"):
                fn = {"R-SS-96": lambda: lr.rule_wu_zixing_luck(c, dayun=gz, gender="M"),
                      "R-SS-97": lambda: lr.rule_zixing_shangshi_luck(c, dayun=gz, gender="M"),
                      "R-SS-100": lambda: lr.rule_xiaoer_caiduo_shuchu(c, dayun=gz)}[rid]()
                if fn["status"] == "triggered":
                    k = "{}:{}".format(rid, fn.get("verdict", ""))
                    luck_agg[k] += 1
                    if rid not in luck_samples:
                        luck_samples[rid] = {"四柱": list(p), "大运": gz, "verdict": fn["verdict"],
                                             "detail": fn["detail"]}
    return {"盘数": len(charts), "规则状态计数": dict(sorted(agg.items())),
            "首触发样本": samples, "大运扫描触发计数": dict(sorted(luck_agg.items())),
            "大运扫描样本": luck_samples}


def run():
    texts = _corpus_texts()
    keys = sorted(MAP.keys())
    rows = []
    for pid in keys:
        cat, mapping, status, note = MAP[pid]
        rows.append({"段落id": pid, "原文": texts.get(pid, ""), "分类": cat, "映射": mapping,
                     "覆盖状态": status, "说明": note})
    missing = [pid for pid in keys if not texts.get(pid)]
    mapping_out = {
        "总数": len(rows),
        "分类统计": dict(sorted(Counter(r["分类"] for r in rows).items())),
        "覆盖状态统计": dict(sorted(Counter(r["覆盖状态"] for r in rows).items())),
        "逐条": rows,
        "限制": "分类/映射为研究者读法（非原文）；「已覆盖」不等于整句语义已精确实现；"
                "仅据固定 A 本，不引他书补义；映射表不参与台账锚点扫描。",
    }
    (base.ROOT / "docs/liuqin_rule_map.json").write_text(
        json.dumps(mapping_out, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf8")
    result = {
        "待拆分总数": len(keys),
        "映射": {k: v for k, v in mapping_out.items() if k != "逐条"},
        "未映射": missing,
        "原文引句校验": _verify_quotes(),
        "新规则": {rid: dict(meta) for rid, meta in lr.RULES.items()},
        "全库实算": _scan_rules(),
        "判读": "六亲层（六亲总篇 YH-012 论父/母/兄弟/妻妾/子息/小儿）73 段全部完成逐条分类与映射："
                "34 段由 R32 新谓词 R-SS-70..101（32 条）承接，其余归入严格引擎/实验层已覆盖、部分覆盖、"
                "待建模与非断语；仅据固定 A 本《渊海子平》，不引他书补义。",
        "限制": "新规则为实验层（118 盘男/女命口径已见扫描，无独立留出）；载体只取透干与地支本气；"
                "旬空按六十甲子旬推导（公共历法）；「旺/衰/多/有气」等为推导操作化；G17 为 R15 实验层；"
                "六亲吉凶（剋父剋母、剋妻再嫁、难养等）仅作原文呈现，不作现实预测；不进入严格引擎与协议报告。",
    }
    (base.ROOT / "docs/r32_results.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf8")
    print("R32_AUDIT_SAVED")
    print(json.dumps({"映射": mapping_out["覆盖状态统计"], "分类": mapping_out["分类统计"],
                      "未映射": len(missing)}, ensure_ascii=False))


if __name__ == "__main__":
    run()
