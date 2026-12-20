# -*- coding: utf-8 -*-
"""R28: 喜忌篇（YH-023）端点队列逐条映射 + 新规则谓词实算。

输入：docs/xiji_endpoint_queue.json（R26/R27 修订后的 99 条候选）。
输出：docs/xiji_rule_map.json（99 条逐条分类/映射/覆盖状态）、docs/r28_results.json。

纪律：
- 分类与映射是研究者对原句的读法，不冒充原文；原文引句保留在队列文件中。
- 已有严格引擎覆盖的标「已覆盖」，实验层标「实验覆盖」，本轮新实现标「R28 新规则」，
  尚无条件化者标「待建模」，非断语（格局定义/元原则/描述）标「非断语」。
- 新规则谓词见 engine/xiji_rules.py；本文件不写段落 id 字面量以外的规则实现，
  且 r23 台账扫描已排除本文件与派生队列，避免自污染。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, xiji_rules, calendar as cal
from yuanhai.tools import r13b_audit as base, r15f_audit as f15, r13ag_audit as ag

# 端点id -> (分类, 映射, 覆盖状态, 说明)
MAP = {
    "XJ-001": ("条件断", "R-XJ-04", "R28 新规则", "时逢七杀：月制干强则杀反为权印"),
    "XJ-002": ("描述", "", "待建模", "月季藏蓄财官印，属月令藏蓄条件，未形式化"),
    "XJ-003": ("描述", "", "待建模", "官星财气长生居寅申巳亥，未形式化"),
    "XJ-004": ("格局定义", "R-TG-01", "已覆盖", "合禄格（戊日庚申时，岁月犯甲丙卯寅遇而不遇）"),
    "XJ-005": ("格局定义", "R-YL-01", "已覆盖", "月生日干无天财为印綬之名（月令提纲）"),
    "XJ-006": ("格局定义", "R-YL-01", "已覆盖", "印綬格名"),
    "XJ-007": ("格局定义", "R-TG-01", "已覆盖", "归禄格（日禄居时没官星）"),
    "XJ-008": ("格局定义", "R-TG-01", "已覆盖", "壬骑龙背格（阳水叠逢辰位）"),
    "XJ-009": ("格局定义", "R-TG-01", "已覆盖", "六乙鼠贵格（阴木独遇子时）"),
    "XJ-010": ("条件断", "R-SS-01", "已覆盖", "伤官月建忌官星（伤官见官）"),
    "XJ-011": ("格局定义", "R-TG-01", "已覆盖", "丑遥巳格（辛癸日多逢丑地）"),
    "XJ-012": ("条件断", "R-TG-01", "已覆盖", "时上偏财别宫忌见（时上偏财格破格条件）"),
    "XJ-013": ("格局定义", "R-TG-01", "已覆盖", "时上偏财格名"),
    "XJ-014": ("条件断", "R-SS-01 / R13l", "部分覆盖", "月支偏官宜制伏、去官留杀；制伏要素有，合杀为实验层"),
    "XJ-015": ("凶断", "R-SS-01", "已覆盖", "官杀混杂反贱（官杀混杂结构判定）"),
    "XJ-016": ("条件断", "R-YR-01", "部分覆盖", "戊日午月勿作刃看（阳刃定位有，印綬转读未建）"),
    "XJ-017": ("条件断", "R-XJ-02", "R28 新规则", "月令建禄切忌会杀为凶"),
    "XJ-018": ("条件断", "R13l", "实验覆盖", "官杀交差以合杀为贵（合杀最大匹配实验层）"),
    "XJ-019": ("凶断", "R-SS-01", "部分覆盖", "官星太旺天元羸弱（官星太过候选，羸弱未联判）"),
    "XJ-020": ("描述", "", "待建模", "日干旺甚无依，未形式化"),
    "XJ-021": ("条件断", "R15c S2负 / R19", "实验覆盖", "印綬生月忌财、运入财乡退身避位（印格惧财/财运破印）"),
    "XJ-022": ("条件断", "R25 / R-YR-01", "部分覆盖", "劫财阳刃切忌时逢、岁运併临（阳刃定位与岁运候选有，时柱专项未建）"),
    "XJ-023": ("条件断", "R-SS-21 / 外部文献", "部分覆盖", "背禄逐马：R-SS-21 承接原局背禄+逐马（三命通会定义操作化）；「运至比肩」岁运部分待细化"),
    "XJ-024": ("元原则", "R-SS-01", "部分覆盖", "官杀两停取清（官杀诊断有，取舍未建）"),
    "XJ-025": ("条件断", "", "待建模", "贪合忘官（合多忘官未形式化）"),
    "XJ-026": ("条件断", "", "待建模", "杀旺运纯身旺为官清贵"),
    "XJ-027": ("元原则", "", "待建模", "天元太弱内有弱处复生"),
    "XJ-028": ("凶断", "", "待建模", "七杀全彰身旺极贫"),
    "XJ-029": ("条件断", "R-XJ-01", "R28 新规则", "女命无杀、正官一位可作良人"),
    "XJ-030": ("凶断", "R-XJ-06", "R28 新规则", "时上偏官制伏太过乃是贫儒"),
    "XJ-031": ("凶断", "R-SS-01 / R17 P-E", "部分覆盖", "伤官运入官乡必破（伤官见官+岁运见官实验层）"),
    "XJ-032": ("元原则", "R-YL-01", "已覆盖", "先观月令提纲"),
    "XJ-033": ("元原则", "R-YS-01 / R-TG-01", "部分覆盖", "专用日干为主本、三元要成格局、喜见财官"),
    "XJ-034": ("元原则", "R15 G17", "实验覆盖", "日主最宜健旺（G17 得地/冲合旺衰实验层）"),
    "XJ-035": ("凶断", "R-SS-01", "已覆盖", "岁月时中大怕杀官混杂（官杀混杂）"),
    "XJ-036": ("元原则", "R-YL-01 / R-AD-01", "部分覆盖", "取用凭生月推浅深（月令有，司权日数挂起）"),
    "XJ-037": ("条件断", "R-XJ-03", "R28 新规则", "官星正气忌见刑冲"),
    "XJ-038": ("条件断", "R-XJ-07", "R28 新规则", "时上偏财怕逢兄弟"),
    "XJ-039": ("条件断", "R19", "实验覆盖", "印綬利官运畏财乡（R-IND-1/2 实验层）"),
    "XJ-040": ("条件断", "R-XJ-06", "R28 新规则", "七杀喜制伏不宜太过"),
    "XJ-041": ("凶断", "R17 P-E", "实验覆盖", "伤官复行官运不测灾来"),
    "XJ-042": ("条件断", "R13 财生官", "实验覆盖", "财旺生官为富贵（财生官实验层）"),
    "XJ-043": ("格局定义", "", "待建模", "癸日生巳宫财官双美"),
    "XJ-044": ("凶断", "R15 C4/C6", "部分覆盖", "财多身弱富屋贫人（承受/负向储备有，贫人断未联判）"),
    "XJ-045": ("条件断", "R-SS-24", "部分覆盖", "以杀化权：与 R-SS-24「身旺杀浅假杀为权」近似承接，寒门贵客未细化"),
    "XJ-046": ("条件断", "R-SS-22", "部分覆盖", "官星临无破之宫：与 R-SS-22 正官格无伤官破近似承接，登科甲第未细化"),
    "XJ-047": ("条件断", "", "待建模", "财库居生旺之地"),
    "XJ-048": ("凶断", "R-SS-01", "部分覆盖", "官贵太甚临旺处必倾（官星太过候选，倾败未联判）"),
    "XJ-049": ("凶断", "", "待建模", "印綬被伤荣华不久"),
    "XJ-050": ("条件断", "R-YS-01", "部分覆盖", "有官有印无破为廊庙材（官印两全提示）"),
    "XJ-051": ("条件断", "", "待建模", "无官无印有格为朝廷用"),
    "XJ-052": ("条件断", "R-SS-22", "部分覆盖", "身旺逢官：与 R-SS-22 正官格喜印身旺近似承接，金榜未细化"),
    "XJ-053": ("条件断", "", "待建模", "冲官逢合得佐圣君"),
    "XJ-054": ("凶断", "R15 G17", "实验覆盖", "身弱遇官徒然费力（G17 弱）"),
    "XJ-055": ("描述", "", "非断语", "小人命内亦有正印官星（价值判断，非结构断语）"),
    "XJ-056": ("描述", "", "非断语", "君子格中也犯七杀阳刃（价值判断，非结构断语）"),
    "XJ-057": ("条件断", "", "待建模", "阳刃必犯偏官则好杀（性情类比）"),
    "XJ-058": ("条件断", "", "待建模", "印綬逢天德素食慈心（天德未建模）"),
    "XJ-059": ("条件断", "R15 G17", "实验覆盖", "日主高强生平少病（G17 旺）"),
    "XJ-060": ("条件断", "", "待建模", "财命有气一世安然"),
    "XJ-061": ("条件断", "", "待建模", "印綬天德同宫官刑不犯（天德未建模）"),
    "XJ-062": ("凶断", "R15 G17", "实验覆盖", "日主自弱少乐多忧（G17 弱）"),
    "XJ-063": ("条件断", "R15 G17 / R-SS-01", "部分覆盖", "身强杀浅假杀为权"),
    "XJ-064": ("凶断", "R15 K6", "实验覆盖", "杀重身轻终身有损（K6 杀重身轻骨架）"),
    "XJ-065": ("元原则", "", "非断语", "衰则变官为鬼、旺则化鬼为官（相对性表述）"),
    "XJ-066": ("条件断", "R19", "实验覆盖", "月生日干运行不喜财乡（R-IND-1 财运破印）"),
    "XJ-067": ("条件断", "R-XJ-05", "R28 新规则", "日主无依却喜运行财地"),
    "XJ-068": ("条件断", "R-TG-01", "已覆盖", "时归日禄不喜官星（归禄格）"),
    "XJ-069": ("条件断", "R-TS-01", "已覆盖", "太岁入命未必为灾、斗战之乡刑于本命"),
    "XJ-070": ("条件断", "R-TS-01", "已覆盖", "日犯岁君灾重、五行有救反为财"),
    "XJ-071": ("描述", "", "待建模", "天元旺而无依倚是常人"),
    "XJ-072": ("凶断", "R15 G17", "实验覆盖", "日主太柔遇财官为寒士（G17 弱）"),
    "XJ-073": ("条件断", "", "待建模", "女人无杀带二德作两代之封（天月德未建模）"),
    "XJ-074": ("描述", "", "待建模", "甲逢己生旺怀中正之心（性情类比）"),
    "XJ-075": ("病象", "", "待建模", "丙临申位逢阳水难获延年（寿夭病象）"),
    "XJ-076": ("病象", "", "待建模", "己入亥宫见阴木终为损寿"),
    "XJ-077": ("描述", "", "待建模", "庚值寅遇丙生旺无危"),
    "XJ-078": ("描述", "", "待建模", "乙逢庚旺常存仁义之风（性情类比）"),
    "XJ-079": ("病象", "", "待建模", "一木重逢火位气散之文"),
    "XJ-080": ("描述", "", "待建模", "独水三犯庚辛体全之象"),
    "XJ-081": ("描述", "", "待建模", "水归冬旺生平乐自无忧"),
    "XJ-082": ("描述", "", "待建模", "木向春生处世安然必寿"),
    "XJ-083": ("病象", "R-BN-01", "部分覆盖", "金弱遇火炎血疾（脏腑映射有，强弱联判部分）"),
    "XJ-084": ("病象", "R-BN-01", "部分覆盖", "土虚逢木旺脾伤"),
    "XJ-085": ("病象", "R-BN-01", "部分覆盖", "木被金伤筋疼骨痛"),
    "XJ-086": ("病象", "R-BN-01", "部分覆盖", "火遭水剋眼昏目暗"),
    "XJ-087": ("病象", "R-BN-01", "部分覆盖", "水值火伤下元冷疾"),
    "XJ-088": ("描述", "", "待建模", "金逢艮寅遇土还魂"),
    "XJ-089": ("描述", "", "待建模", "水入巽巳见金不绝"),
    "XJ-090": ("病象", "", "待建模", "土临卯位未中年便作灰心"),
    "XJ-091": ("病象", "", "待建模", "金遇火乡少壮挫志"),
    "XJ-092": ("病象", "", "待建模", "金木交差刑战仁义俱无"),
    "XJ-093": ("病象", "", "待建模", "水火递互相伤是非日有"),
    "XJ-094": ("病象", "", "待建模", "木从水养水盛而木漂流"),
    "XJ-095": ("病象", "R13ag N4", "部分覆盖", "土厚金遭埋没（积聚风险代理 N4，非同一断语）"),
    "XJ-096": ("元原则", "", "非断语", "取年为根知世运盛衰（取象原则）"),
    "XJ-097": ("条件断", "R15 G17/C4", "部分覆盖", "年时露财官须身旺，身衰财旺破财伤妻"),
    "XJ-098": ("条件断", "R15 G17", "实验覆盖", "身旺财多财亦旺财多称意（G17 旺）"),
    "XJ-099": ("元原则", "R-YL-01 / R-TG-01", "部分覆盖", "无财官次看印綬得何局式"),
}

STATUSES = ("已覆盖", "实验覆盖", "部分覆盖", "R28 新规则", "待建模", "非断语")


def _verify_quotes():
    corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
    texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
    out = []
    for rid, meta in xiji_rules.RULES.items():
        pid = meta["paragraph_id"]
        txt = texts.get(pid, "")
        out.append({"rule_id": rid, "paragraph_id": pid, "quote": meta["quote"],
                    "quote_in_corpus": meta["quote"] in txt})
    return out


def _known_charts():
    known = set(f15.ab.known())
    for path in (f15.ab.PATH, ag.PATH):
        known |= {tuple(x["pillars"]) for x in json.loads((base.ROOT / path).read_text(encoding="utf8"))["cases"]}
    return sorted({tuple(p) for p in known if f15.calendar_consistent(p)})


def _scan_rules():
    charts = _known_charts()
    agg = Counter()
    samples = {}
    for p in charts:
        try:
            c = paipan.build_chart_from_pillars(list(p))
        except Exception:
            continue
        # 非性别规则按单次扫描（gender=M 仅使 R-XJ-01 记 not_applicable）
        for r in xiji_rules.evaluate_all(c, dayun=None, gender="M"):
            key = "{}:{}".format(r["rule_id"], r["status"])
            agg[key] += 1
            if r["status"] == "triggered" and r["rule_id"] not in samples:
                samples[r["rule_id"]] = {"四柱": list(p), "verdict": r["verdict"], "detail": r["detail"]}
        # R-XJ-01 仅女命适用：全库按女命口径另扫
        rf = xiji_rules.rule_female_one_official(c, gender="F")
        agg["R-XJ-01(F):{}".format(rf["status"])] += 1
        if rf["status"] == "triggered" and "R-XJ-01" not in samples:
            samples["R-XJ-01"] = {"四柱": list(p), "verdict": rf["verdict"], "detail": rf["detail"]}
    # 大运层 R-XJ-05：60 甲子扫描（日主无本气根盘；无依/虚透待辨分别记数）
    luck_hits = Counter()
    luck_samples = []
    jiazi = list(cal.JIAZI)
    for p in charts:
        try:
            c = paipan.build_chart_from_pillars(list(p))
        except Exception:
            continue
        base_r = xiji_rules.rule_rootless_wealth_luck(c, dayun=None)
        if base_r["status"] == "not_applicable":
            continue
        tag = "无依" if base_r["detail"].startswith("日主无依；") else "虚透待辨"
        for gz in jiazi:
            r = xiji_rules.rule_rootless_wealth_luck(c, dayun=gz)
            if r["status"] == "triggered":
                luck_hits["R-XJ-05:{}:大运财地触发柱".format(tag)] += 1
                if len(luck_samples) < 5:
                    luck_samples.append({"四柱": list(p), "大运": gz, "口径": tag})
    return {"盘数": len(charts), "规则状态计数": dict(sorted(agg.items())),
            "首触发样本": samples, "R-XJ-05大运扫描": dict(luck_hits),
            "R-XJ-05大运样本": luck_samples}


def run():
    q = json.loads((base.ROOT / "docs/xiji_endpoint_queue.json").read_text(encoding="utf8"))
    rows = []
    for item in q["端点"]:
        xid = item["端点id"]
        cat, mapping, status, note = MAP.get(xid, ("待建模", "", "待建模", "未映射"))
        rows.append({"端点id": xid, "段落id": item["段落id"], "原句": item["原句"],
                     "建议标签": item["建议标签"], "分类": cat, "映射": mapping,
                     "覆盖状态": status, "说明": note})
    missing = [r["端点id"] for r in rows if r["端点id"] not in MAP]
    mapping_out = {
        "总数": len(rows),
        "分类统计": dict(sorted(Counter(r["分类"] for r in rows).items())),
        "覆盖状态统计": dict(sorted(Counter(r["覆盖状态"] for r in rows).items())),
        "逐条": rows,
        "限制": "分类/映射为研究者读法（非原文）；覆盖状态仅指该句是否被现有规则或本轮新规则承接，"
                "「已覆盖」不等于该句全部语义已被精确实现；未映射 0 条。",
    }
    (base.ROOT / "docs/xiji_rule_map.json").write_text(
        json.dumps(mapping_out, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf8")
    result = {
        "队列统计": q.get("统计"),
        "映射": {k: v for k, v in mapping_out.items() if k != "逐条"},
        "未映射": missing,
        "原文引句校验": _verify_quotes(),
        "新规则": {rid: {k: v for k, v in meta.items()} for rid, meta in xiji_rules.RULES.items()},
        "全库实算": _scan_rules(),
        "判读": "喜忌篇 99 条候选全部完成逐条分类与映射：8 条由本轮 R-XJ-01..07 新谓词承接，"
                "其余分别归入严格引擎已覆盖、实验层覆盖、部分覆盖、待建模与非断语；"
                "新规则只覆盖语义明确且可直接结构化的句子，不把格名/元原则/价值判断强转为吉凶预测。",
        "限制": "新规则为实验层（已见 119 盘扫描，无独立留出）；载体计数只取透干与地支本气，"
                "中余气不计；「干强」「无依」「制伏太过」阈值均为推导操作化；不进入严格引擎与协议报告。",
    }
    (base.ROOT / "docs/r28_results.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf8")
    print("R28_AUDIT_SAVED")
    print(json.dumps({"映射": mapping_out["覆盖状态统计"], "分类": mapping_out["分类统计"],
                      "未映射": len(missing)}, ensure_ascii=False))


if __name__ == "__main__":
    run()
