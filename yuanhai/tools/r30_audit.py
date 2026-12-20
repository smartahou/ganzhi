# -*- coding: utf-8 -*-
"""R30: 格论层（身弱论 / 弃命从杀论 / 神趣八法 / 格局生死引用）61 段逐条映射 + 14 条新谓词实算。

仅据固定 A 本《渊海子平》，不引他书补义。
输出：docs/geju_rule_map.json（逐条分类/映射/覆盖状态）、docs/r30_results.json。
"""
import json
from collections import Counter

from yuanhai.engine import paipan, geju_rules as gr, calendar as cal
from yuanhai.tools import r13b_audit as base, r15f_audit as f15, r13ag_audit as ag

# 段落id -> (分类, 映射, 覆盖状态, 说明)
MAP = {
    # YH-041 身弱论（13）
    "YH-041-P002": ("条件断", "R-CG-01", "部分覆盖", "乙木无根生丑月，金多转贵火土则折（从格诗诀，从格有骨架）"),
    "YH-041-P003": ("条件断", "R-SS-35", "R30 新规则", "丙火无根子申全见，无制无生此身贫贱"),
    "YH-041-P004": ("条件断", "R-SS-36", "R30 新规则", "六甲坐申三重见子，运至北方须防横死"),
    "YH-041-P005": ("条件断", "", "待建模", "丙临申位阳水大忌，有制身强旺成名利（丙申日/壬水条件未形式化）"),
    "YH-041-P006": ("条件断", "R-SS-41", "R30 新规则", "己入亥月怕逢阴木，月逢印生自然成福"),
    "YH-041-P007": ("条件断", "R-SS-42", "R30 新规则", "己日逢杀印旺财伏，运转东南贵高财足"),
    "YH-041-P008": ("条件断", "R-SS-43", "R30 新规则", "壬寅壬戌阳土透露，不混官星名崇显禄"),
    "YH-041-P009": ("条件断", "R-SS-34", "R30 新规则", "阴水无根，火乡有贵"),
    "YH-041-P010": ("条件断", "R-SS-34", "R30 新规则", "阳水无根，火乡即畏"),
    "YH-041-P012": ("条件断", "R-SS-37", "R30 新规则", "戊寅日主何愁杀旺，露火成名水来漂荡"),
    "YH-041-P013": ("条件断", "R-SS-38", "R30 新规则", "庚午日主支火炎炎，见土取贵见水为嫌"),
    "YH-041-P014": ("条件断", "R-SS-39", "R30 新规则", "辛金身弱，卯提入格"),
    "YH-041-P015": ("条件断", "R-SS-40", "R30 新规则", "癸酉主衰，见财成格"),
    # YH-042 弃命从杀论（30）
    "YH-042-P002": ("条件断", "R-CG-01", "部分覆盖", "甲木无根生丑月，水多转贵金土则折（从格诗诀）"),
    "YH-042-P003": ("条件断", "", "待建模", "乙木酉月见水为奇，有根丑绝无根寅危（口诀）"),
    "YH-042-P004": ("条件断", "", "待建模", "乙木坐酉庚丁透露，二库归根孤神得失（口诀）"),
    "YH-042-P006": ("条件断", "R-CG-01", "部分覆盖", "阳火无根，水乡必忌（从杀/身弱诗诀）"),
    "YH-042-P007": ("条件断", "R-CG-01", "部分覆盖", "阴火无根，水乡有救"),
    "YH-042-P012": ("条件断", "", "待建模", "壬日戌提癸干未月，运喜东方逢冲则绝（口诀）"),
    "YH-042-P014": ("条件断", "R-SS-33", "R30 新规则", "弃命从杀，须要会杀"),
    "YH-042-P016": ("篇题", "", "非断语", "五言独步（篇题）"),
    "YH-042-P017": ("元原则", "YH-A-003", "部分覆盖", "有病方为贵，无伤不是奇；格中如去病，财禄两相随（病药原则）"),
    "YH-042-P018": ("口诀", "", "待建模", "寅卯多金丑，贫富高低走；南地怕逢申，北方休见酉"),
    "YH-042-P019": ("条件断", "R-SS-32", "R30 新规则", "建禄生提月，财官喜透天；不宜身再旺，惟喜茂财源"),
    "YH-042-P020": ("元原则", "R15 G17", "部分覆盖", "土厚多逢火、归金旺遇秋、冬天水木泛，名利总虚浮（太过原则）"),
    "YH-042-P021": ("口诀", "", "待建模", "甲乙生居卯，金多反吉祥；不宜重见杀，火地得衣粮"),
    "YH-042-P022": ("口诀", "R-SS-45", "R30 新规则", "火忌西方酉（十二长生，丙死于酉）"),
    "YH-042-P023": ("口诀", "R-SS-45", "R30 新规则", "金沉怕水乡（十二长生，庚死于子）"),
    "YH-042-P024": ("口诀", "R-SS-45", "R30 新规则", "木神休见午（十二长生，甲死于午）"),
    "YH-042-P025": ("口诀", "R-SS-45", "R30 新规则", "水到卯中伤（十二长生，壬死于卯）"),
    "YH-042-P026": ("口诀", "R-SS-45", "部分覆盖", "土宿休行亥，临官在巳宫；南方根有旺，西北莫相逢（死位 R-SS-45，临官/西北未建）"),
    "YH-042-P027": ("格局定义", "R-TG-01", "已覆盖", "阴日朝阳格（六阴朝阳）"),
    "YH-042-P028": ("条件断", "", "待建模", "乙木生居酉，莫逢全巳丑；富贵坎离宫，贫穷申酉守"),
    "YH-042-P029": ("元原则", "", "非断语", "有杀只论杀，无杀方论用；只要去杀星，不怕提纲重（取用优先级）"),
    "YH-042-P030": ("条件断", "", "待建模", "甲乙若逢申，杀印暗相生；木旺金逢旺，冠袍必掛身"),
    "YH-042-P031": ("条件断", "R-SS-22", "部分覆盖", "八月官星旺，甲逢秋气深；财官兼有助，名利自然亨（正官格喜印旺）"),
    "YH-042-P032": ("格局定义", "R-CG-01", "部分覆盖", "曲直生春月，庚辛干上逢；南离推富贵，坎地却犹凶（曲直专旺格骨架）"),
    "YH-042-P033": ("口诀", "", "待建模", "甲乙生三月，庚辛戌未存；丑宫壬癸位，何虑见无根"),
    "YH-042-P034": ("格局定义", "", "待建模", "时上胞胎格，月逢印綬通；杀官行运助，职位至三公"),
    "YH-042-P035": ("口诀", "", "待建模", "二子不冲午；二寅不冲申；得一分三格，财官印綬同"),
    "YH-042-P036": ("元原则", "", "待建模", "进气死不死，退气生不生；终年无发旺，犹忌少年刑（进气/退气）"),
    "YH-042-P038": ("元原则", "", "非断语", "运行十数载，上下五年分；先看流年岁，深知来往旬（岁运分段）"),
    "YH-042-P039": ("格局定义", "R-TG-01", "已覆盖", "时上一位贵，藏在支中是；日主要刚强，名利方有气"),
    # YH-046 格局生死引用（10）
    "YH-046-P001": ("篇题", "", "非断语", "夫格局者，自有定论（篇题）"),
    "YH-046-P002": ("条件断", "R-SS-44", "R30 新规则", "印綬见财，行财运又兼死绝必入黄泉；柱有比肩庶几有解"),
    "YH-046-P003": ("条件断", "R-SS-01 / R-XJ-03 / R17", "部分覆盖", "正官见杀及伤官刑冲破害，岁运相併必死"),
    "YH-046-P004": ("条件断", "R-SS-20 / R-SS-31 / R-YR-01", "部分覆盖", "正财偏财见比肩分夺、劫财阳刃，又见岁运冲合必死"),
    "YH-046-P005": ("条件断", "R-SS-01 / R15 G17 / R-YR-01", "部分覆盖", "伤官之格财旺身弱官杀重见混杂冲刃，岁运又见必死"),
    "YH-046-P008": ("条件断", "R-SS-01 / R17", "部分覆盖", "杀官大忌，岁运相併必死"),
    "YH-046-P009": ("元原则", "R-TG-01 / R17", "部分覆盖", "其余诸格并忌杀及填实，岁运併临必死"),
    "YH-046-P011": ("条件断", "R-TS-01 / R15 G17", "部分覆盖", "官星太岁财多身弱元犯七杀，身轻有救则吉无救则凶"),
    "YH-046-P012": ("元原则", "R15 G17", "部分覆盖", "金多夭折水盛飘流木旺则夭土多痴呆火多顽愚，太过不及"),
    "YH-046-P013": ("元原则", "", "非断语", "作此论一不可拘二须敢断（态度原则）"),
    # YH-024 神趣八法（8）
    "YH-024-P001": ("格局定义", "R-CG-01", "部分覆盖", "类象者（春生甲乙寅卯辰全，东方秀气）"),
    "YH-024-P002": ("格局定义", "R-CG-01", "部分覆盖", "属象者（甲乙木，寅卯未全）"),
    "YH-024-P003": ("格局定义", "R-CG-01", "部分覆盖", "从象者（从金木水火土，有根不吉）"),
    "YH-024-P004": ("格局定义", "R-HG-01", "部分覆盖", "化象者（甲己化土等，争合妒合破格）"),
    "YH-024-P005": ("格局定义", "", "待建模", "照象者（木火相照、金水相照）"),
    "YH-024-P006": ("格局定义", "", "待建模", "返象者（月令用神引至时上绝乡）"),
    "YH-024-P007": ("格局定义", "R-CG-01", "部分覆盖", "鬼象者（秋月甲乙地支纯金）"),
    "YH-024-P008": ("格局定义", "", "待建模", "伏象者（寅午戌全午月壬日）"),
}

STATUSES = ("已覆盖", "实验覆盖", "部分覆盖", "R30 新规则", "待建模", "非断语")


def _corpus_texts():
    corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
    return {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}


def _verify_quotes():
    texts = _corpus_texts()
    out = []
    for rid, meta in gr.RULES.items():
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
        for r in gr.evaluate_all(c, dayun=None):
            key = "{}:{}".format(r["rule_id"], r["status"])
            agg[key] += 1
            if r["status"] == "triggered" and r["rule_id"] not in samples:
                samples[r["rule_id"]] = {"四柱": list(p), "verdict": r["verdict"], "detail": r["detail"]}
        for gz in cal.JIAZI:
            for rid in ("R-SS-34", "R-SS-44", "R-SS-45"):
                fn = {"R-SS-34": lambda: gr.rule_renshui_wugen_huo_luck(c, dayun=gz),
                      "R-SS-44": lambda: gr.rule_yinjiancai_luck(c, dayun=gz),
                      "R-SS-45": lambda: gr.rule_wuxing_sidi(c, dayun=gz)}[rid]()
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
    (base.ROOT / "docs/geju_rule_map.json").write_text(
        json.dumps(mapping_out, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf8")
    result = {
        "待拆分总数": len(keys),
        "映射": {k: v for k, v in mapping_out.items() if k != "逐条"},
        "未映射": missing,
        "原文引句校验": _verify_quotes(),
        "新规则": {rid: dict(meta) for rid, meta in gr.RULES.items()},
        "全库实算": _scan_rules(),
        "判读": "格论层 61 段全部完成逐条分类与映射：18 段由 R30 新谓词 R-SS-32..45 承接（14 条），"
                "其余归入严格引擎/实验层已覆盖、部分覆盖、待建模与非断语；仅据固定 A 本。",
        "限制": "新规则为实验层（118 盘已见扫描，无独立留出）；载体只取透干与地支本气；"
                "「会杀」「死地」「有制/无生」等为推导操作化；G17 为 R15 实验层；"
                "格局生死类（必死/贫贱/横死）仅作原文呈现，不作现实预测；不进入严格引擎与协议报告。",
    }
    (base.ROOT / "docs/r30_results.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf8")
    print("R30_AUDIT_SAVED")
    print(json.dumps({"映射": mapping_out["覆盖状态统计"], "分类": mapping_out["分类统计"],
                      "未映射": len(missing)}, ensure_ascii=False))


if __name__ == "__main__":
    run()
