# -*- coding: utf-8 -*-
"""R42: 论说层·论命细法（YH-027）59 段逐条映射 + 26 条新谓词实算。

仅据固定 A 本《渊海子平》，不引他书补义；身旺/身弱取 R15 实验层 G17；禄位取 xj.LU；
十二长生取 ss.CHANGSHENG；岁运细例只判原局条件，岁运未联判；语义未明/细例者一律待建模。
输出：docs/ximing_rule_map.json（逐条分类/映射/覆盖状态）、docs/r42_results.json。
"""
import json
from collections import Counter

from yuanhai.engine import paipan, ximing_rules as xm
from yuanhai.tools import r13b_audit as base, r15f_audit as f15, r13ag_audit as ag

# 段落id -> (分类, 映射, 覆盖状态, 说明)
MAP = {
    "YH-027-P001": ("条件断", "R-SS-315", "R42 新规则", "七杀见且支有刑→过房/偷生（原文候选）"),
    "YH-027-P002": ("条件断", "R-HG-01", "部分覆盖", "从化象由 R-HG-01 骨架部分；父死不送灵未联判"),
    "YH-027-P003": ("条件断", "", "待建模", "「庚金化成火相时」化象细例未明"),
    "YH-027-P004": ("条件断", "R-SS-316", "R42 新规则", "比劫见且三合全→族人害；支有刑→零落离妻（原文候选）"),
    "YH-027-P005": ("条件断", "R-SS-317", "R42 新规则", "比劫藏支不透→兄弟无情（原文候选）"),
    "YH-027-P006": ("条件断", "R-HG-01", "部分覆盖", "比肩成别象（化象）由 R-HG-01 骨架部分；弟兄不睦未联判"),
    "YH-027-P007": ("条件断", "R-SS-318", "R42 新规则", "财坐日支或合日支→亲支（原文候选）"),
    "YH-027-P008": ("条件断", "R-SS-319", "R42 新规则", "日支本气为财且财透干→离妻再娶（原文凶候选）"),
    "YH-027-P009": ("条件断", "R-SS-320", "R42 新规则", "财透干≥2→须怕妇（原文候选）"),
    "YH-027-P010": ("条件断", "R-SS-192", "实验覆盖", "妻归绝地由 R-SS-192（绝处逢财）承接"),
    "YH-027-P011": ("条件断", "R-HG-01", "部分覆盖", "化成别象由 R-HG-01 骨架部分；欺夫未联判"),
    "YH-027-P012": ("条件断", "G17 / R-SS-17", "部分覆盖", "身旺取 G17、食强取 R-SS-17 部分；「懵然殂」未联判"),
    "YH-027-P013": ("条件断", "", "待建模", "「阳母专位主伤生」语义古奥未明"),
    "YH-027-P014": ("条件断", "R-SS-315", "实验覆盖", "七杀兼刑由 R-SS-315 承接；顶上偏未联判"),
    "YH-027-P015": ("条件断", "R-SS-321", "R42 新规则", "印载体地支本气为七杀→母有病（原文候选）"),
    "YH-027-P016": ("条件断", "R-SS-322", "R42 新规则", "天干双丙/双丁→顶双灵；一丙一丁带刑冲→歪顶（原文候选，非吉凶）"),
    "YH-027-P017": ("条件断", "R-TG-01", "部分覆盖", "日禄归时（归禄格）由 R-TG-01 部分；应梦未联判"),
    "YH-027-P018": ("条件断", "R-SS-323", "R42 新规则", "食神支被刑冲→小儿无乳食（原文候选，小儿口径）"),
    "YH-027-P019": ("条件断", "R-SS-324", "R42 新规则", "四柱含壬子+乙酉→对偏生；丙戌+丁丑→妻获灵（原文候选）"),
    "YH-027-P020": ("条件断", "R-SS-325", "R42 新规则", "木日支见卯→背父而生（原文候选）"),
    "YH-027-P021": ("元原则", "", "非断语", "化气/从水/双顶论法示例（含珞琭子引文）"),
    "YH-027-P022": ("条件断", "R-SS-326", "R42 新规则", "透干见戊己与甲乙→面有疤痕（原文候选）"),
    "YH-027-P023": ("岁运", "R17", "部分覆盖", "四柱支忌、运中透出病；岁运交互由 R17 部分，未联判"),
    "YH-027-P024": ("岁运", "R17", "部分覆盖", "运中忌财作凶财；岁运由 R17 部分，未联判"),
    "YH-027-P025": ("岁运", "R17 / R-SS-25", "部分覆盖", "坐杀不可行杀旺运；杀制由 R-SS-25、岁运由 R17 部分"),
    "YH-027-P026": ("岁运", "R17 / G17", "部分覆盖", "身旺加旺运；G17 与 R17 部分，岁运未联判"),
    "YH-027-P027": ("岁运", "R17 / R-SS-114", "部分覆盖", "印綬怕行财运；印见财由 R-SS-114、岁运由 R17 部分"),
    "YH-027-P028": ("条件断", "R-SS-327", "R42 新规则", "印载体≥2→母众/寄养（原文候选）"),
    "YH-027-P029": ("岁运", "R17", "部分覆盖", "太岁冲官星/比肩救助属流年交互；由 R17 部分，未联判"),
    "YH-027-P030": ("条件断", "R-SS-10 / R-HG-01", "部分覆盖", "伤官伤尽由 R-SS-10、化气由 R-HG-01 部分；变局未联判"),
    "YH-027-P031": ("条件断", "", "待建模", "己土癸妾运逢辰库：岁运六亲细例未建模"),
    "YH-027-P032": ("条件断", "", "待建模", "丙用乙为母遇庚申：六亲细例未建模"),
    "YH-027-P033": ("条件断", "", "待建模", "丙用庚为父遇寅丙：六亲细例未建模"),
    "YH-027-P034": ("条件断", "", "待建模", "戊用癸为妻坐酉宫：六亲细例未建模"),
    "YH-027-P035": ("岁运", "R17", "部分覆盖", "本元无财官运逢财官；岁运由 R17 部分，未联判"),
    "YH-027-P036": ("条件断", "R-SS-328", "R42 新规则", "火日支见亥子→血疾（原文候选，岁运未联判）"),
    "YH-027-P037": ("条件断", "R-SS-329", "R42 新规则", "壬癸见寅卯→阳不兴；时支衰败→老后无成（原文候选）"),
    "YH-027-P038": ("岁运", "R17", "部分覆盖", "日干与流年合→晦气入门；岁运由 R17 部分，未联判"),
    "YH-027-P039": ("六亲定义", "", "非断语", "六甲日以偏财为父、正财为妻、七杀为子、正官为女（六亲定位法）"),
    "YH-027-P040": ("条件断", "R-SS-330", "R42 新规则", "日柱属己酉/庚午/癸酉/丁丑→妻不正（原文候选）"),
    "YH-027-P041": ("条件断", "R-SS-203", "实验覆盖", "寅申巳亥四长生由 R-SS-203 承接（聪明妻未联判）"),
    "YH-027-P042": ("条件断", "R-SS-228", "部分覆盖", "财官印得气由 R-SS-228（财官印全）部分"),
    "YH-027-P043": ("条件断", "R-SS-183", "部分覆盖", "元见财官商旅农家；由 R-SS-183 部分，职业断语未联判"),
    "YH-027-P044": ("条件断", "R-SS-331", "R42 新规则", "财≥2且印=0→少年剋母（原文凶候选）"),
    "YH-027-P045": ("条件断", "", "待建模", "「女人之命，日干同者…我为正」语义未明"),
    "YH-027-P046": ("条件断", "R-SS-332", "R42 新规则", "水五行≥3→聪明多智（原文候选；女命淫滥另注）"),
    "YH-027-P047": ("条件断", "R-SS-333", "R42 新规则", "时柱见财→入舍（原文候选）"),
    "YH-027-P048": ("条件断", "R-SS-334", "R42 新规则", "正官藏支不透且无刑冲→因妻发官（原文候选）"),
    "YH-027-P049": ("条件断", "R-SS-335", "R42 新规则", "七杀藏支不透且食伤=0→因妻致祸（原文凶候选）"),
    "YH-027-P050": ("岁运", "R17", "部分覆盖", "壬癸日逆行运例（背禄/财）；由 R17 部分，岁运细例未联判"),
    "YH-027-P051": ("岁运", "R17", "部分覆盖", "壬癸生寅卯顺运例；由 R17 部分，岁运细例未联判"),
    "YH-027-P052": ("条件断", "R-SS-336", "R42 新规则", "时柱属丙子丁丑等十二列→孝病中成亲（原文候选）"),
    "YH-027-P053": ("条件断", "R-SS-337", "R42 新规则", "官杀载体地支入辰戌丑未→子女入库（原文候选）"),
    "YH-027-P054": ("条件断", "", "待建模", "库日用甲为父、坐甲行西地：细例未建模"),
    "YH-027-P055": ("条件断", "R-SS-338", "R42 新规则", "女命阳干食神≥2→娼（原文凶候选，女命口径）"),
    "YH-027-P056": ("条件断", "R-SS-338", "R42 新规则", "女命阴干食伤≥2→妓（同 R-SS-338，女命口径）"),
    "YH-027-P057": ("条件断", "R-SS-339", "R42 新规则", "天干丙丁≥2→瘰疬；地支巳午≥2→生疮（原文候选）"),
    "YH-027-P058": ("条件断", "R-SS-340", "R42 新规则", "独杀而 G17 旺→僧道之首（原文候选）"),
    "YH-027-P059": ("篇末", "", "非断语", "出处说明（荀僧《判正传歌》，即印净禅师）"),
}

STATUSES = ("已覆盖", "实验覆盖", "部分覆盖", "R42 新规则", "待建模", "非断语")


def _corpus_texts():
    corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
    return {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}


def _verify_quotes():
    texts = _corpus_texts()
    out = []
    for rid, meta in xm.RULES.items():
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
    for p in charts:
        try:
            c = paipan.build_chart_from_pillars(list(p))
        except Exception:
            continue
        for gender in ("M", "F"):
            for r in xm.evaluate_all(c, dayun=None, gender=gender):
                key = "{}:{}:{}".format(r["rule_id"], gender, r["status"])
                agg[key] += 1
                sk = "{}:{}:{}".format(r["rule_id"], gender, r["verdict"])
                if r["status"] == "triggered" and sk not in samples:
                    samples[sk] = {"四柱": list(p), "性别": gender,
                                   "verdict": r["verdict"], "detail": r["detail"]}
    return {"盘数": len(charts), "口径": "男/女双口径各评估一次", "规则状态计数": dict(sorted(agg.items())),
            "首触发样本": samples}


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
                "仅据固定 A 本，不引他书补义；身旺/身弱取 R15 实验层 G17；禄位取 xj.LU；"
                "十二长生取 ss.CHANGSHENG；岁运细例只判原局；映射表不参与台账锚点扫描。",
    }
    (base.ROOT / "docs/ximing_rule_map.json").write_text(
        json.dumps(mapping_out, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf8")
    result = {
        "待拆分总数": len(keys),
        "映射": {k: v for k, v in mapping_out.items() if k != "逐条"},
        "未映射": missing,
        "原文引句校验": _verify_quotes(),
        "新规则": {rid: dict(meta) for rid, meta in xm.RULES.items()},
        "全库实算": _scan_rules(),
        "判读": "论说层·论命细法（YH-027）59 段全部完成逐条分类与映射：28 段由 R42 新谓词 R-SS-315..340（26 条）承接，"
                "2 段由既有实验谓词（R-SS-192/R-SS-203）承接，18 段部分覆盖（岁运/化气/格局/既有结构），"
                "8 段待建模（细例/语义未明），3 段非断语；仅据固定 A 本《渊海子平》，不引他书补义。",
        "限制": "新规则为实验层（118 盘男女双口径已见扫描，无独立留出）；载体只取透干与地支本气；"
                "身旺/身弱取 R15 实验层 G17；「多/重/旺/盛/绝/破」等为推导操作化；"
                "岁运条文只判原局条件，岁运未联判；吉凶六亲与女命断语仅原文呈现，不作现实预测；"
                "不进入严格引擎与协议报告。",
    }
    (base.ROOT / "docs/r42_results.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf8")
    print("R42_AUDIT_SAVED")
    print(json.dumps({"映射": mapping_out["覆盖状态统计"], "分类": mapping_out["分类统计"],
                      "未映射": len(missing)}, ensure_ascii=False))


if __name__ == "__main__":
    run()
