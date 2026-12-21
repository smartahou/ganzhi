# -*- coding: utf-8 -*-
"""R41: 论说层·人鑑论（YH-035）58 段逐条映射 + 14 条新谓词实算。

仅据固定 A 本《渊海子平》，不引他书补义；身旺/身弱取 R15 实验层 G17；禄位取 xj.LU；
十二长生取 ss.CHANGSHENG；学堂/禄马/夹官夹贵/孤鸾/烟花/九宫/三元查法表 A 本未载者一律待建模。
输出：docs/renjian_rule_map.json（逐条分类/映射/覆盖状态）、docs/r41_results.json。
"""
import json
from collections import Counter

from yuanhai.engine import paipan, renjian_rules as rj
from yuanhai.tools import r13b_audit as base, r15f_audit as f15, r13ag_audit as ag

# 段落id -> (分类, 映射, 覆盖状态, 说明)
MAP = {
    "YH-035-P001": ("元原则", "", "非断语", "洪濛肇判、甲子攸生（赋首总起）"),
    "YH-035-P002": ("元原则", "", "非断语", "日生为主、年长为君（论法总论）"),
    "YH-035-P003": ("元原则", "", "非断语", "四柱俱嫌其一字，大醇亦求小疵（论法提示）"),
    "YH-035-P004": ("条件断", "R-SS-186", "实验覆盖", "官在禄乡由 R-SS-186（财官带禄朝元）承接"),
    "YH-035-P005": ("条件断", "R-SS-201", "部分覆盖", "时居贵地；时支旺气由 R-SS-201 部分，「贵地」未明"),
    "YH-035-P006": ("条件断", "R-TG-01", "部分覆盖", "生逢贵格由 R-TG-01 骨架部分；入仕臺阁未联判"),
    "YH-035-P007": ("条件断", "R-SS-301", "R41 新规则", "七杀载体≥2→乐道有山林之兴（原文候选）"),
    "YH-035-P008": ("条件断", "R-SS-302", "R41 新规则", "相剋对=0且相生≥1→五行醇；相剋对≥2→八字杂战（原文候选）"),
    "YH-035-P009": ("条件断", "", "待建模", "「根甘裔苦」语义古奥未明"),
    "YH-035-P010": ("条件断", "", "待建模", "「源浊流清」语义古奥未明"),
    "YH-035-P011": ("条件断", "", "待建模", "禄马同乡：驿马查法表 A 本未载"),
    "YH-035-P012": ("条件断", "R-SS-303", "R41 新规则", "七杀≥2且印≥2→早入科名（原文候选）"),
    "YH-035-P013": ("条件断", "R-SS-304", "R41 新规则", "比劫载体≥3→范子之贫（原文凶候选）"),
    "YH-035-P014": ("条件断", "R-SS-305", "R41 新规则", "印载体≥2→可比老彭之寿（原文候选）"),
    "YH-035-P015": ("条件断", "", "待建模", "「夹官夹贵」查法表 A 本未载"),
    "YH-035-P016": ("条件断", "R-SS-191", "部分覆盖", "劫财由 R-SS-191 承接；夺马（驿马）查法表缺"),
    "YH-035-P017": ("条件断", "R-SS-306", "R41 新规则", "时支为日主绝位→嗣位剋绝（原文凶候选）"),
    "YH-035-P018": ("条件断", "R-SS-307", "R41 新规则", "日支被刑冲→妻位犯伤（原文凶候选）"),
    "YH-035-P019": ("条件断", "R17", "部分覆盖", "行运背禄由 R17 部分；岁运未联判"),
    "YH-035-P020": ("条件断", "G17 / R17", "部分覆盖", "旺身取 G17；「昨日悲今日笑」岁运未联判"),
    "YH-035-P021": ("条件断", "", "待建模", "学堂查法表 A 本未载（神煞层待建模）"),
    "YH-035-P022": ("条件断", "", "待建模", "三元/墓库：三元未明（墓库可检）"),
    "YH-035-P023": ("条件断", "R-SS-264", "实验覆盖", "年逢官贵由 R-SS-264（官星年月→早年出仕）承接"),
    "YH-035-P024": ("条件断", "R-SS-308", "R41 新规则", "时柱见偏财→家富又添好业（原文候选）"),
    "YH-035-P025": ("条件断", "", "待建模", "「庚行丙地」岁运/语义未明"),
    "YH-035-P026": ("条件断", "R-SS-309", "R41 新规则", "壬日支见戌→凶（原文凶候选，岁运未联判）"),
    "YH-035-P027": ("条件断", "R-SS-302", "R41 新规则", "战剋交差（相剋对≥2）→有疾（同 R-SS-302）"),
    "YH-035-P028": ("条件断", "", "待建模", "「比和而无位」语义未明"),
    "YH-035-P029": ("条件断", "R17 / G17", "部分覆盖", "身中衰弱取 G17；逢吉运为凶岁运未联判"),
    "YH-035-P030": ("条件断", "G17 / ss.CHANGSHENG", "部分覆盖", "命坐坚牢取日支旺地/十二运近似；祸年反福未联判"),
    "YH-035-P031": ("条件断", "R-SS-122", "部分覆盖", "杀重多合由 R-SS-122（明杀合去）部分；杀重条件未并入"),
    "YH-035-P032": ("条件断", "R-SS-231", "实验覆盖", "禄虽多而有破由 R-SS-231（禄遭冲破）承接"),
    "YH-035-P033": ("条件断", "R-SS-310", "R41 新规则", "透干庚辛与壬癸并见→遇而不遇（原文候选）"),
    "YH-035-P034": ("条件断", "R-SS-310", "R41 新规则", "透干甲乙与丙丁并见→忧而不忧（同 R-SS-310）"),
    "YH-035-P035": ("条件断", "G17 / ss.CHANGSHENG", "部分覆盖", "生逢败绝取 G17/十二运；禄马病衰查法表缺"),
    "YH-035-P036": ("条件断", "", "待建模", "九宫旺相：九宫占法未建模"),
    "YH-035-P037": ("条件断", "R-SS-180", "部分覆盖", "四柱合和由 R-SS-180（三合六合）部分；题诗叶上未联判"),
    "YH-035-P038": ("条件断", "R-SS-172", "实验覆盖", "自身多带长生由 R-SS-172（日坐长生）承接"),
    "YH-035-P039": ("条件断", "R-SS-194 / R-SS-135", "实验覆盖", "凶恶逢七杀由 R-SS-194/R-SS-135（偏官劫刃）承接"),
    "YH-035-P040": ("条件断", "", "待建模", "孤鸾查法表 A 本未载（神煞层待建模）"),
    "YH-035-P041": ("条件断", "", "待建模", "烟花（桃花/咸池）查法表 A 本未载（神煞层待建模）"),
    "YH-035-P042": ("条件断", "", "待建模", "「头目陷，而肢体相亏」语义未明"),
    "YH-035-P043": ("条件断", "", "待建模", "「财有耗，而田宅有害」语义未明/神煞"),
    "YH-035-P044": ("条件断", "R-SS-311", "R41 新规则", "时支被刑冲→一生屡乏（原文凶候选）"),
    "YH-035-P045": ("条件断", "R-SS-312", "R41 新规则", "年/月柱见劫财→百岁孤寒（原文凶候选）"),
    "YH-035-P046": ("条件断", "R-SS-157", "实验覆盖", "财入财窠由 R-SS-157（财星入库）承接"),
    "YH-035-P047": ("条件断", "R-SS-313", "R41 新规则", "年柱见七杀→居安不可虑危（原文候选）"),
    "YH-035-P048": ("元原则", "", "非断语", "官星透露未可便作贵推（论法提示）"),
    "YH-035-P049": ("条件断", "R-TG-01 / R-SS-151", "部分覆盖", "归禄喜印由 R-TG-01/R-SS-151 部分；刑杀济和未联判"),
    "YH-035-P050": ("元原则", "", "非断语", "当忧不忧闻喜不喜，考其根而明其实（议论）"),
    "YH-035-P051": ("条件断", "R-SS-314", "R41 新规则", "日支被刑冲→少年无早娶；时柱见杀/伤→末岁损子（原文候选）"),
    "YH-035-P052": ("条件断", "", "待建模", "「生平不已，而寿算松桩」语义未明"),
    "YH-035-P053": ("条件断", "R-SS-88", "部分覆盖", "财多体弱由 R-SS-88 部分；禄神未载"),
    "YH-035-P054": ("元原则", "", "非断语", "源清者其流必远（比喻）"),
    "YH-035-P055": ("元原则", "", "非断语", "本壮者其叶必荣（比喻）"),
    "YH-035-P056": ("条件断", "", "待建模", "「三命冠群」语义未明"),
    "YH-035-P057": ("条件断", "", "待建模", "九宫弱陷：九宫占法未建模"),
    "YH-035-P058": ("篇末", "", "非断语", "篇末总劝（求不见之形，鉴命无忽诸）"),
}

STATUSES = ("已覆盖", "实验覆盖", "部分覆盖", "R41 新规则", "待建模", "非断语")


def _corpus_texts():
    corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
    return {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}


def _verify_quotes():
    texts = _corpus_texts()
    out = []
    for rid, meta in rj.RULES.items():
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
            for r in rj.evaluate_all(c, dayun=None, gender=gender):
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
                "十二长生取 ss.CHANGSHENG；神煞查法表 A 本未载者一律待建模；映射表不参与台账锚点扫描。",
    }
    (base.ROOT / "docs/renjian_rule_map.json").write_text(
        json.dumps(mapping_out, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf8")
    result = {
        "待拆分总数": len(keys),
        "映射": {k: v for k, v in mapping_out.items() if k != "逐条"},
        "未映射": missing,
        "原文引句校验": _verify_quotes(),
        "新规则": {rid: dict(meta) for rid, meta in rj.RULES.items()},
        "全库实算": _scan_rules(),
        "判读": "论说层·人鑑论（YH-035）58 段全部完成逐条分类与映射：16 段由 R41 新谓词 R-SS-301..314（14 条）承接，"
                "6 段由既有实验谓词（R-SS-186/264/231/172/194/135/157）承接，12 段部分覆盖，16 段待建模（神煞/占法表缺、语义未明），"
                "8 段非断语；仅据固定 A 本《渊海子平》，不引他书补义。",
        "限制": "新规则为实验层（118 盘男女双口径已见扫描，无独立留出）；载体只取透干与地支本气；"
                "身旺/身弱取 R15 实验层 G17；禄位取 xj.LU；「多/重/旺/盛/绝/破」等为推导操作化；"
                "岁运条文只判原局条件，岁运未联判；吉凶六亲仅原文呈现，不作现实预测；不进入严格引擎与协议报告。",
    }
    (base.ROOT / "docs/r41_results.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf8")
    print("R41_AUDIT_SAVED")
    print(json.dumps({"映射": mapping_out["覆盖状态统计"], "分类": mapping_out["分类统计"],
                      "未映射": len(missing)}, ensure_ascii=False))


if __name__ == "__main__":
    run()
