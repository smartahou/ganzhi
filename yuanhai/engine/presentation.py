# -*- coding: utf-8 -*-
"""R28 配套：原典呈现聚合层（只读纯聚合，不改任何规则输出）。

把严格引擎报告、实验层（R25 神煞格 / R15 G17 旺衰 / R17 岁运 / R28 喜忌篇）
与全语料审计台账合并为一份「这本书如何呈现此盘」的结构化结果，供平台
`/api/present` 与前端「我的八字 · 原典呈现」页面消费。

边界：
- 每条 finding 保留来源（严格引擎 / 实验层）、证据层级、原典段落与引文；
- 实验层结果一律标「实验层」，不混入严格引擎结论；
- 未建模内容只以覆盖统计呈现，不生成吉凶；
- 已知严格引擎缺陷（男命仍输出 R-NV-01 女命取象）在本层按性别过滤，见 review_r27。
"""
import json
from pathlib import Path
from collections import Counter, OrderedDict

from yuanhai.engine import paipan, experimental_r25 as r25, experimental_r43 as r43, xiji_rules, shishen_rules, geju_rules, nvming_rules, liuqin_rules, kejia_rules, zalun_rules, qunxing_rules, aizeng_rules, yaoxiang_rules, xuanji_rules, qieyao_rules, luolu_rules, renjian_rules, ximing_rules
from yuanhai.engine import experimental_r14 as r14, experimental_r15 as r15
from yuanhai.engine import experimental_r44 as r44
from yuanhai.engine import experimental_r45 as r45
from yuanhai.engine import experimental_r46 as r46
from yuanhai.engine import experimental_r47 as r47, experimental_r47b as r47b
from yuanhai.engine import experimental_r48 as r48
from yuanhai.engine import experimental_r49 as r49
from yuanhai.engine import practice_reading
from yuanhai.engine import whole_flow as r50
from yuanhai.tools import r13f_audit as f13f

ROOT = Path(__file__).resolve().parents[1]

LAYERS = [
    {"id": "structure", "name": "排盘 · 十神 · 藏干", "state": "已算法化",
     "note": "历法基线、十神、藏干、刑冲会合；结构关系不等于实际效力。"},
    {"id": "pattern", "name": "格局 · 用神 · 从化", "state": "部分算法化",
     "note": "严格引擎 R-TG-01/R-YS-01/R-CG-01/R-HG-01/R-SS-01/R-YL-01；成破与用神多欠定。"},
    {"id": "shensha", "name": "神煞格", "state": "实验层（R25）",
     "note": "阳刃/日刃/魁罡/日贵/日德五格；其余神煞条目多待建模。"},
    {"id": "strength", "name": "旺衰（得地 · 冲合）", "state": "实验层（R15）",
     "note": "G17：禄刃抗冲 / 剋身全字局废根 / 月日死绝无气；欠定保留，非严格引擎。"},
    {"id": "shishen", "name": "十神论断语", "state": "实验层（R29）",
     "note": "伤官/食神/正财/正官/七杀/印綬/倒食/劫财 21 条谓词（R-SS-10..31，R-SS-21 已撤）；136 段逐条映射。"},
    {"id": "geju", "name": "格论层断语", "state": "实验层（R30）",
     "note": "身弱论/弃命从杀/神趣八法/格局生死引用 14 条谓词（R-SS-32..45）；61 段逐条映射。"},
    {"id": "nvming", "name": "专题语义层断语（女命 · 小儿）", "state": "实验层（R31）",
     "note": "女命/小儿/关煞 24 条谓词（R-SS-46..69）；139 段逐条映射；女命规则非女命盘不适用。"},
    {"id": "liuqin", "name": "六亲层断语（父母 · 兄弟 · 妻妾 · 子息）", "state": "实验层（R32）",
     "note": "六亲总篇 32 条谓词（R-SS-70..101）；73 段逐条映射；妻妾/子息男命规则女命盘不适用；旬空按六十甲子旬推导。"},
    {"id": "kejia", "name": "科甲歌层断语（科名 · 功名）", "state": "实验层（R33）",
     "note": "科甲歌/四言独步 11 条谓词（R-SS-102..112）；113 段逐条映射；金神纳音与神煞查法表缺者待建模。"},
    {"id": "zalun", "name": "杂论口诀层断语（伤官 · 财官 · 刑冲合）", "state": "实验层（R34）",
     "note": "杂论口诀 17 条谓词（R-SS-113..129）；85 段逐条映射；旬空按六十甲子旬推导。"},
    {"id": "qunxing", "name": "群兴论层断语（当兴 · 宝法 · 寸金搜髓）", "state": "实验层（R35）",
     "note": "群兴论 41 条谓词（R-SS-130..170）；85 段逐条映射；身旺/身弱取 G17，阳刃取 R25；岁运条只判原局。"},
    {"id": "aizeng", "name": "爱憎赋层断语（富贫贵贱 · 性情 · 岁运）", "state": "实验层（R36）",
     "note": "爱憎赋 32 条谓词（R-SS-171..202）；102 段逐条映射；身旺取 G17，十二长生/禄位可算；神煞表缺者待建模。"},
    {"id": "yaoxiang", "name": "妖祥赋层断语（妖祥赋 · 络绎赋）", "state": "实验层（R37）",
     "note": "妖祥赋/络绎赋 30 条谓词（R-SS-203..232）；96 段逐条映射；特格沿用 indirect_officer / R-TG-01；神煞表缺者待建模。"},
    {"id": "xuanji", "name": "玄机赋层断语（格局 · 财官 · 身旺弱）", "state": "实验层（R38）",
     "note": "玄机赋 30 条谓词（R-SS-233..262）；85 段逐条映射；身旺/身弱取 G17；岁运条只判原局；金神纳音/桃花/华盖表缺者待建模。"},
    {"id": "qieyao", "name": "挈要捷驰玄妙诀层断语（财官 · 印刃 · 从化）", "state": "实验层（R39）",
     "note": "挈要捷驰玄妙诀 27 条谓词（R-SS-263..289）；81 段逐条映射；身旺/身弱取 G17；阳刃取 R25；特格沿用 indirect_officer/tege。"},
    {"id": "luolu", "name": "珞琭子消息赋层断语（金木水火 · 冠带 · 禄位）", "state": "实验层（R40）",
     "note": "珞琭子消息赋 11 条谓词（R-SS-290..300）；72 段逐条映射；神煞查法表缺者 40 段待建模，不补造。"},
    {"id": "renjian", "name": "人鑑论层断语（鬼生 · 杀印 · 妻宫 · 岁月）", "state": "实验层（R41）",
     "note": "人鑑论 14 条谓词（R-SS-301..314）；58 段逐条映射；身旺/身弱取 G17；学堂/禄马/孤鸾等表缺者 16 段待建模。"},
    {"id": "ximing", "name": "论命细法层断语（妻财 · 六亲 · 女命 · 岁运）", "state": "实验层（R42）",
     "note": "论命细法 26 条谓词（R-SS-315..340）；59 段逐条映射；身旺/身弱取 G17；岁运细例只判原局；细例/语义未明 8 段待建模。"},
    {"id": "xiji", "name": "喜忌篇断语", "state": "实验层（R28）",
     "note": "七条明示断语谓词；99 条候选已逐条映射分类与覆盖状态。"},
    {"id": "luck", "name": "大运 · 流年", "state": "实验层（R17 / R43 / R44 / R45 / R46 / R47）",
     "note": "区分运、年和联合触发。官杀分段核查五合对象及配对上限，实际取用待辨。"},
    {"id": "family", "name": "六亲 · 女命 · 疾病性情", "state": "部分算法化",
     "note": "严格引擎 R-LQ-01/R-NV-01（仅女命）/R-BN-01；逐条谓词另见专题语义层 R31 与六亲层 R32。"},
]

STRICT_LAYER = {
    "R-AD-01": "pattern", "R-YR-01": "shensha", "R-TS-01": "luck", "R-ZT-01": "luck",
    "R-SS-01": "pattern", "R-SZ-01": "shensha", "R-BN-01": "family", "R-YL-01": "pattern",
    "R-HJ-01": "structure", "R-HG-01": "pattern", "R-TG-01": "pattern", "R-YS-01": "pattern",
    "R-CG-01": "pattern", "R-GJ-01": "luck", "R-LQ-01": "family", "R-NV-01": "family",
    "R-DY-01": "luck",
}

SHENSHA_ANCHORS = {
    "阳刃": ("YH-010-P002", "夫阳刃者，号天上之凶星，作人间之恶杀，以禄前一位是也；如甲禄在寅，卯为阳刃。"),
    "日刃": ("YH-010-P023", "日刃有戊午、丙午、壬子也，与阳刃同法；不喜刑冲破害，不喜会合、兼受七杀，要行官乡，便为贵命。"),
    "魁罡": ("YH-010-P054", "夫魁罡者有四：壬辰、庚戌、戊戌、庚辰日是也；如日位加临者众，必是福。"),
    "日贵": ("YH-010-P032", "止有四日：丁酉、丁亥、癸巳、癸卯耳；最怕刑冲破害。"),
    "日德": ("YH-010-P042", "日德有五：甲寅、戊辰、丙辰、庚辰、壬戌日是也。"),
}

LUCK_ANCHORS = {
    "P-E": ("YH-007-P038", "乃见官星则凶"),
    "P-G'": ("YH-007-P038", "失官去财"),
    "H-RC1": ("YH-009-P069", "申金冲其寅木"),
    "H-RC2": ("YH-009-P068", "亥卯未木局剋身"),
    "P-A": ("YH-005-P029", "此人行申酉限如意"),
    "P-J": ("YH-009-P068", "纔交乙巳运，为己之七杀"),
    "P-X": ("YH-004-P032", "又忌寅刑巳、巳刑申、申刑寅"),
}

_BOOK = {"key": None, "ctx": None}


def _load_book():
    """加载语料/知识库/台账的只读索引（按文件 mtime 缓存）。"""
    files = [ROOT / "data/corpus.json", ROOT / "kb/chapters.json",
             ROOT / "docs/corpus_audit_ledger.json", ROOT / "docs/xiji_rule_map.json",
             ROOT / "docs/shishen_rule_map.json", ROOT / "docs/geju_rule_map.json",
             ROOT / "docs/nvming_rule_map.json", ROOT / "docs/liuqin_rule_map.json",
             ROOT / "docs/kejia_rule_map.json", ROOT / "docs/zalun_rule_map.json",
             ROOT / "docs/qunxing_rule_map.json", ROOT / "docs/aizeng_rule_map.json",
             ROOT / "docs/yaoxiang_rule_map.json", ROOT / "docs/xuanji_rule_map.json",
             ROOT / "docs/qieyao_rule_map.json", ROOT / "docs/luolu_rule_map.json",
             ROOT / "docs/renjian_rule_map.json", ROOT / "docs/ximing_rule_map.json"]
    key = tuple((str(f), f.stat().st_mtime if f.exists() else 0) for f in files)
    if _BOOK["key"] == key:
        return _BOOK["ctx"]
    corpus = json.loads((ROOT / "data/corpus.json").read_text(encoding="utf8"))
    para_chapter, chapter_title = {}, {}
    for ch in corpus["chapters"]:
        chapter_title[ch["id"]] = ch["title"]
        for p in ch["paragraphs"]:
            para_chapter[p["id"]] = ch["id"]
    kb_chapters = json.loads((ROOT / "kb/chapters.json").read_text(encoding="utf8"))["chapters"]
    for ch in kb_chapters:
        chapter_title.setdefault(ch["id"], ch.get("title", ""))
    kb_passage_chapter = {}
    for f in sorted((ROOT / "kb/passages").glob("*.json")):
        data = json.loads(f.read_text(encoding="utf8"))
        for rec in data.get("records", []):
            kb_passage_chapter[rec["id"]] = rec.get("chapter_id")
    ledger_path = ROOT / "docs/corpus_audit_ledger.json"
    ledger = json.loads(ledger_path.read_text(encoding="utf8")) if ledger_path.exists() else {}
    map_path = ROOT / "docs/xiji_rule_map.json"
    xiji_map = json.loads(map_path.read_text(encoding="utf8")) if map_path.exists() else {}
    smap_path = ROOT / "docs/shishen_rule_map.json"
    shishen_map = json.loads(smap_path.read_text(encoding="utf8")) if smap_path.exists() else {}
    gmap_path = ROOT / "docs/geju_rule_map.json"
    geju_map = json.loads(gmap_path.read_text(encoding="utf8")) if gmap_path.exists() else {}
    nmap_path = ROOT / "docs/nvming_rule_map.json"
    nvming_map = json.loads(nmap_path.read_text(encoding="utf8")) if nmap_path.exists() else {}
    lmap_path = ROOT / "docs/liuqin_rule_map.json"
    liuqin_map = json.loads(lmap_path.read_text(encoding="utf8")) if lmap_path.exists() else {}
    kmap_path = ROOT / "docs/kejia_rule_map.json"
    kejia_map = json.loads(kmap_path.read_text(encoding="utf8")) if kmap_path.exists() else {}
    zmap_path = ROOT / "docs/zalun_rule_map.json"
    zalun_map = json.loads(zmap_path.read_text(encoding="utf8")) if zmap_path.exists() else {}
    qmap_path = ROOT / "docs/qunxing_rule_map.json"
    qunxing_map = json.loads(qmap_path.read_text(encoding="utf8")) if qmap_path.exists() else {}
    amap_path = ROOT / "docs/aizeng_rule_map.json"
    aizeng_map = json.loads(amap_path.read_text(encoding="utf8")) if amap_path.exists() else {}
    ymap_path = ROOT / "docs/yaoxiang_rule_map.json"
    yaoxiang_map = json.loads(ymap_path.read_text(encoding="utf8")) if ymap_path.exists() else {}
    xmap_path = ROOT / "docs/xuanji_rule_map.json"
    xuanji_map = json.loads(xmap_path.read_text(encoding="utf8")) if xmap_path.exists() else {}
    qymap_path = ROOT / "docs/qieyao_rule_map.json"
    qieyao_map = json.loads(qymap_path.read_text(encoding="utf8")) if qymap_path.exists() else {}
    lmap_path = ROOT / "docs/luolu_rule_map.json"
    luolu_map = json.loads(lmap_path.read_text(encoding="utf8")) if lmap_path.exists() else {}
    rjmap_path = ROOT / "docs/renjian_rule_map.json"
    renjian_map = json.loads(rjmap_path.read_text(encoding="utf8")) if rjmap_path.exists() else {}
    xmmap_path = ROOT / "docs/ximing_rule_map.json"
    ximing_map = json.loads(xmmap_path.read_text(encoding="utf8")) if xmmap_path.exists() else {}
    ctx = {"para_chapter": para_chapter, "chapter_title": chapter_title,
           "kb_passage_chapter": kb_passage_chapter, "ledger": ledger, "xiji_map": xiji_map,
           "shishen_map": shishen_map, "geju_map": geju_map, "nvming_map": nvming_map,
           "liuqin_map": liuqin_map, "kejia_map": kejia_map, "zalun_map": zalun_map,
           "qunxing_map": qunxing_map, "aizeng_map": aizeng_map, "yaoxiang_map": yaoxiang_map,
           "xuanji_map": xuanji_map, "qieyao_map": qieyao_map, "luolu_map": luolu_map,
           "renjian_map": renjian_map, "ximing_map": ximing_map}
    _BOOK.update(key=key, ctx=ctx)
    return ctx


def _chapter_of(pid, ctx):
    if not pid:
        return None, None
    if pid in ctx["para_chapter"]:
        cid = ctx["para_chapter"][pid]
    elif pid in ctx["kb_passage_chapter"]:
        cid = ctx["kb_passage_chapter"][pid]
    elif pid in ctx["chapter_title"]:
        cid = pid
    else:
        cid = None
    return cid, ctx["chapter_title"].get(cid, "") if cid else ""


def _finding(fid, layer, title, status, statement, level="推导", verdict=None,
             quote=None, passage_id=None, detail=None, rule_id=None, source=None,
             checks=None, ctx=None):
    cid, ctitle = _chapter_of(passage_id, ctx) if ctx else (None, None)
    return {
        "id": fid, "layer": layer, "title": title, "status": status, "verdict": verdict,
        "level": level, "statement": statement, "detail": detail or "",
        "quote": quote, "passage_id": passage_id, "chapter_id": cid, "chapter_title": ctitle,
        "rule_id": rule_id, "source": source or "", "checks": checks or [],
    }


def _strict_findings(report, gender, ctx):
    out = []
    for rule in (report or {}).get("rules", []):
        rid = rule.get("rule_id")
        if rid == "R-NV-01" and gender != "F":
            continue  # 已知缺陷：男命不呈现女命取象（见 review_r27）
        cites = rule.get("citations") or []
        first = cites[0] if cites else {}
        checks = [{"desc": c.get("desc", ""), "result": c.get("result", "")}
                  for c in (rule.get("checks") or [])[:8]]
        out.append(_finding(
            rid, STRICT_LAYER.get(rid, "pattern"), rule.get("name", rid),
            rule.get("status", "skipped"), rule.get("conclusion", ""),
            level="原文规则 + 引擎裁决", verdict=None,
            quote=first.get("quote"), passage_id=first.get("passage_id"),
            detail=rule.get("notes") or "", rule_id=rid, source="严格引擎",
            checks=checks, ctx=ctx))
    return out


def _shensha_findings(chart, dayun_gz, ctx):
    out = []
    d = r25.detect(chart)
    v = r25.rule_verdicts(chart, dayun=dayun_gz)
    any_hit = False
    for kind in ("阳刃", "日刃", "魁罡", "日贵", "日德"):
        val = d.get(kind)
        if not val:
            continue
        any_hit = True
        pid, quote = SHENSHA_ANCHORS[kind]
        if kind == "阳刃":
            stmt = "日主{}刃在{}，见于{}柱。".format(chart["day_master"]["stem"], val["支"], "、".join(val["位置"]))
        elif kind == "日刃":
            stmt = "日柱{}为日刃。".format(chart["pillars"][2]["stem"] + chart["pillars"][2]["branch"])
        elif kind == "魁罡":
            stmt = "日柱{}为魁罡。".format(chart["pillars"][2]["stem"] + chart["pillars"][2]["branch"])
        elif kind == "日贵":
            stmt = "日柱{}为日贵。".format(chart["pillars"][2]["stem"] + chart["pillars"][2]["branch"])
        else:
            stmt = "日柱{}为日德。".format(chart["pillars"][2]["stem"] + chart["pillars"][2]["branch"])
        out.append(_finding("SS-R25:" + kind, "shensha", kind + "格", "triggered", stmt,
                            level="原文（格位）+ 实验层规则", quote=quote, passage_id=pid,
                            rule_id="R25", source="实验层 R25", ctx=ctx))
    if not any_hit:
        out.append(_finding("SS-R25:none", "shensha", "神煞格检索", "not_triggered",
                            "未见阳刃、日刃、魁罡、日贵、日德五格。", level="原文（格位）",
                            rule_id="R25", source="实验层 R25", ctx=ctx))
        return out
    ji, xiong = v.get("吉候选") or [], v.get("凶候选") or []
    if ji or xiong:
        quote_pid, quote = "YH-010-P003", "喜偏官七杀，喜印綬；忌反吟伏吟，忌魁罡，忌三合。"
        if d.get("魁罡") and not d.get("阳刃") and not d.get("日刃"):
            quote_pid, quote = "YH-010-P055", "运行身旺，发福百端；一见财官，祸患立至。"
        out.append(_finding(
            "SS-R25:verdict", "shensha", "神煞格方向候选", "triggered",
            "吉候选：{}；凶候选：{}。".format("、".join(ji) or "无", "、".join(xiong) or "无"),
            level="原文 + 实验层规则（候选）", verdict=v.get("方向"),
            quote=quote, passage_id=quote_pid, rule_id="R25", source="实验层 R25",
            checks=[{"desc": "吉候选", "result": "、".join(ji) or "无"},
                    {"desc": "凶候选", "result": "、".join(xiong) or "无"}], ctx=ctx))
    else:
        out.append(_finding("SS-R25:verdict", "shensha", "神煞格方向候选", "not_triggered",
                            "见神煞格，未触发吉/凶候选条文。", level="实验层规则",
                            rule_id="R25", source="实验层 R25", ctx=ctx))
    return out


def _strength_finding(pillars, ctx):
    try:
        c, g, pr, w = f13f.predict(list(pillars))
        vals, details = [], []
        for m in ("H11", "H13"):
            match = r14.strength(c, g, w[m])
            sc = r15.strength_clash(c, g, w[m], match)
            vals.append(sc["模型"]["G17"])
            details.append("{}：G17={}（月运{} / 日运{}；R1={} R2={} R3a={}；G8={}）".format(
                m, sc["模型"]["G17"], sc["日干月十二运"], sc["日干日支十二运"],
                sc["R1"], sc["R2"], sc["R3a"], sc["模型"]["G8"]))
    except Exception as exc:  # 聚合层不因实验模块异常中断
        return _finding("ST-R15:G17", "strength", "旺衰（G17 实验层）", "indeterminate",
                        "旺衰实验层计算失败：{}".format(exc), level="假说", source="实验层 R15",
                        rule_id="R15", ctx=ctx)
    val = vals[0] if vals[0] == vals[1] else "欠定"
    if val == "弱":
        pid, quote = "YH-009-P068", "己临亥上，身弱于亥"
        status, verdict = "triggered", "弱"
    elif val == "旺":
        pid, quote = "YH-007-P034", "故身旺能当其财"
        status, verdict = "triggered", "旺"
    else:
        pid, quote = "YH-009-P068", "己临亥上，身弱于亥"
        status, verdict = "indeterminate", "欠定"
    stmt = "G17 旺衰实验层：{}。两世界{}。".format(
        val, "一致" if vals[0] == vals[1] else "分歧（H11={} / H13={}）".format(vals[0], vals[1]))
    return _finding("ST-R15:G17", "strength", "旺衰 · G17（得地/冲合/死绝）", status, stmt,
                    level="假说（实验层 G17，非严格引擎）", verdict=verdict, quote=quote,
                    passage_id=pid, detail="；".join(details), rule_id="R15",
                    source="实验层 R15", checks=[{"desc": d.split("：")[0], "result": d} for d in details],
                    ctx=ctx)


def _split_check(c):
    if "=" in c:
        k, v = c.split("=", 1)
        return {"desc": k, "result": v}
    return {"desc": "检查项", "result": c}


def _xiji_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in xiji_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "xiji", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R28",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _shishen_findings(chart, dayun_gz, year_gz, gender, ctx):
    out = []
    for r in shishen_rules.evaluate_all(chart, dayun=dayun_gz, year=year_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "shishen", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R29",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _geju_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in geju_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "geju", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R30",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _nvming_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in nvming_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "nvming", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R31",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _liuqin_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in liuqin_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "liuqin", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R32",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _kejia_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in kejia_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "kejia", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R33",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _zalun_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in zalun_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "zalun", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R34",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _qunxing_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in qunxing_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "qunxing", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R35",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _aizeng_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in aizeng_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "aizeng", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R36",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _yaoxiang_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in yaoxiang_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "yaoxiang", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R37",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _xuanji_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in xuanji_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "xuanji", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R38",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _qieyao_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in qieyao_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "qieyao", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R39",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _luolu_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in luolu_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "luolu", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R40",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _renjian_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in renjian_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "renjian", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R41",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _ximing_findings(chart, dayun_gz, gender, ctx):
    out = []
    for r in ximing_rules.evaluate_all(chart, dayun=dayun_gz, gender=gender):
        out.append(_finding(
            r["rule_id"], "ximing", r["name"], r["status"], r["detail"],
            level=r["level"], verdict=r["verdict"], quote=r["quote"],
            passage_id=r["paragraph_id"], rule_id=r["rule_id"], source="实验层 R42",
            checks=[_split_check(c) for c in r["checks"]], ctx=ctx))
    return out


def _luck_findings(pillars, dayun_gz, year_gz, ctx):
    if not dayun_gz and not year_gz:
        return [], None
    try:
        analysis = r43.compare(pillars, dayun_gz, year_gz)
    except Exception as exc:
        return [_finding("LK-R43", "luck", "岁运推演", "indeterminate",
                         "岁运实验层计算失败：{}".format(exc), level="假说",
                         rule_id="R43", source="实验层 R43", ctx=ctx)], None
    out = []
    v = analysis["合看"]
    for row in analysis["归因"]:
        key, origin = row["规则"], row["来源"]
        pid, quote = LUCK_ANCHORS.get(key, (None, None))
        label = " / ".join(row["说明"])
        if key == "P-J":
            label = label.replace("财杀并见", "财与官或杀并见")
        if origin in ("大运", "流年"):
            stage = "{} {}".format(origin, dayun_gz if origin == "大运" else year_gz)
        else:
            stage = "{}，大运 {}，流年 {}".format(origin, dayun_gz, year_gz)
        if row["原局支重见"]:
            stage += "，原局已有相关支，不能认作新补"
            if key == "P-X":
                label = label.replace("三刑补足", "原局三刑重见")
        elif dayun_gz and row["流年新增"]:
            stage += "，相对大运新增"
        out.append(_finding("LK-R17:" + key, "luck", label, "triggered",
                            "{}（{}）".format(label, stage),
                            level="原文 + 实验层规则（候选）", verdict=row["方向"], quote=quote,
                            passage_id=pid, rule_id="R17", source="实验层 R17 / R43 归因", ctx=ctx))
    for i, (gz, label) in enumerate(v["标签"]):
        out.append(_finding("LK-R17:tag:{}".format(i), "luck", label, "indeterminate",
                            "{}（{}）".format(label, gz), level="实验层规则（观察标签）",
                            rule_id="R17", source="实验层 R17", ctx=ctx))
    for i, note in enumerate(v["备注"]):
        out.append(_finding("LK-R17:note:{}".format(i), "luck", "岁运备注", "indeterminate", note,
                            level="实验层规则（备注）", rule_id="R17", source="实验层 R17", ctx=ctx))
    if not analysis["归因"]:
        out.append(_finding("LK-R17:none", "luck", "岁运推演（R17 实验层）", "not_triggered",
                            "当前大运/流年未触发方向规则（中性）。", level="实验层规则",
                            rule_id="R17", source="实验层 R17", ctx=ctx))
    ev = analysis["岁干证据"]
    if ev and (ev["机制"] or ev["原局潜在靶点"]):
        paths = []
        for relation, targets in ev["原局潜在靶点"].items():
            names = ["{柱}柱{层}{干}（{十神}）".format(**t) for t in targets]
            paths.append(relation + "涉及" + "、".join(names))
        text = "。".join(ev["机制"] + paths)
        out.append(_finding("LK-R43:paths", "luck", "流年 {} 的作用候选".format(year_gz),
                            "indeterminate", text + "。作用是否成立仍待辨。", level="假说",
                            rule_id="R43", source="实验层 R43", ctx=ctx))
    from yuanhai.engine import food_route
    comparison = {k: analysis[k] for k in ("对照", "归因", "岁干证据", "限制")}
    route = food_route.for_stage(pillars, dayun_gz, year_gz)
    comparison["食神生财"] = route
    if route and route["局部判断"]:
        text = "相对{}（{}），{}。仅评食神生财一条路径。".format(
            route["对照阶段"], route["对照来源"], "、".join(route["局部判断"]))
        out.append(_finding("LK-R43:food", "luck", "食神生财的阶段变化", "indeterminate",
                            text, level="假说", rule_id="R43b", source="实验层 R43b", ctx=ctx))
    return out, comparison


def _food_findings(analysis, ctx):
    findings = []
    for event in analysis["岁运次序"]:
        if event["原枭逢食"]:
            phase = event["阶段"]
            text = "原局{}为偏印，{}透食神。按原文次序记为相遇，实际影响待辨。".format(
                "、".join(event["原局偏印"]), phase)
            findings.append(_finding("LK-R44:" + phase, "luck", "原局有偏印，{}逢食神".format(phase),
                                     "indeterminate", text, level="实验假说", rule_id="R44",
                                     quote="年时月令有偏印，凶吉未明；大运岁君逢寿星（食神）",
                                     passage_id="YH-033-P120", source="实验层 R44", ctx=ctx))
    w = analysis["容量对照"]["明干"]
    if w["食"] and w["枭"] and "生财" in analysis["可见目标用途"]:
        text = "明干有食神{}处、伤官{}处。若每个印最多阻断一个来源，至少留下{}处。".format(
            w["食"], w["伤"], w["单印单源余源下界"])
        if w["全断所需最小统一容量"]:
            text += "要全部阻断，每印的容量上限至少要到{}。".format(w["全断所需最小统一容量"])
        text += "这是条件推演，未判定财源实际中断。"
        findings.append(_finding("LK-R44:capacity", "luck", "食伤生财的阻断条件", "indeterminate",
                                 text, level="实验假说", rule_id="R44", source="实验层 R44", ctx=ctx))
    return findings


def _coverage(findings, ctx, gender):
    ledger = ctx.get("ledger") or {}
    cov = ledger.get("覆盖率", {})
    stats = ledger.get("统计", {})
    total = cov.get("总段落数", 0)
    modeled = cov.get("已建模段落数", 0)
    builtin_keys = ("定义层（引擎已内置）", "藏干层（引擎已内置）")
    builtin = sum(stats.get(k, 0) for k in builtin_keys)
    pending = max(0, total - modeled - builtin)
    top_pending = sorted(
        ((k, v) for k, v in stats.items() if k not in builtin_keys and k != "已建模（规则锚点已引用）"),
        key=lambda kv: (-kv[1], kv[0]))[:6]
    xm = ctx.get("xiji_map") or {}
    by_layer = OrderedDict()
    for L in LAYERS:
        by_layer[L["id"]] = {"id": L["id"], "name": L["name"], "state": L["state"],
                             "total": 0, "triggered": 0, "indeterminate": 0,
                             "not_triggered": 0, "not_applicable": 0}
    chapters = OrderedDict()
    passages = set()
    status_counter = Counter()
    for f in findings:
        status_counter[f["status"]] += 1
        b = by_layer.setdefault(f["layer"], {"id": f["layer"], "name": f["layer"], "state": "",
                                             "total": 0, "triggered": 0, "indeterminate": 0,
                                             "not_triggered": 0, "not_applicable": 0})
        b["total"] += 1
        b[f["status"]] = b.get(f["status"], 0) + 1
        if f.get("passage_id"):
            passages.add(f["passage_id"])
        if f.get("chapter_id") and f["status"] == "triggered":
            c = chapters.setdefault(f["chapter_id"], {"id": f["chapter_id"],
                                                      "title": f["chapter_title"], "findings": 0,
                                                      "passages": []})
            c["findings"] += 1
            if f.get("passage_id") and f["passage_id"] not in c["passages"]:
                c["passages"].append(f["passage_id"])
    return {
        "book": {
            "chapters": 47, "paragraphs": total, "disposed": cov.get("已处置段落数", 0),
            "modeled_paragraphs": modeled, "builtin_paragraphs": builtin,
            "pending_paragraphs": pending,
            "modeled_ratio": round(100.0 * modeled / total, 2) if total else 0,
            "top_pending": [{"bucket": k, "paragraphs": v} for k, v in top_pending],
            "xiji_map": {k: xm.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in xm},
            "shishen_map": {k: (ctx.get("shishen_map") or {}).get(k)
                            for k in ("总数", "分类统计", "覆盖状态统计")
                            if k in (ctx.get("shishen_map") or {})},
            "geju_map": {k: (ctx.get("geju_map") or {}).get(k)
                         for k in ("总数", "分类统计", "覆盖状态统计")
                         if k in (ctx.get("geju_map") or {})},
            "nvming_map": {k: (ctx.get("nvming_map") or {}).get(k)
                           for k in ("总数", "分类统计", "覆盖状态统计")
                           if k in (ctx.get("nvming_map") or {})},
            "liuqin_map": {k: (ctx.get("liuqin_map") or {}).get(k)
                           for k in ("总数", "分类统计", "覆盖状态统计")
                           if k in (ctx.get("liuqin_map") or {})},
            "kejia_map": {k: (ctx.get("kejia_map") or {}).get(k)
                          for k in ("总数", "分类统计", "覆盖状态统计")
                          if k in (ctx.get("kejia_map") or {})},
            "zalun_map": {k: (ctx.get("zalun_map") or {}).get(k)
                          for k in ("总数", "分类统计", "覆盖状态统计")
                          if k in (ctx.get("zalun_map") or {})},
            "qunxing_map": {k: (ctx.get("qunxing_map") or {}).get(k)
                            for k in ("总数", "分类统计", "覆盖状态统计")
                            if k in (ctx.get("qunxing_map") or {})},
            "aizeng_map": {k: (ctx.get("aizeng_map") or {}).get(k)
                           for k in ("总数", "分类统计", "覆盖状态统计")
                           if k in (ctx.get("aizeng_map") or {})},
            "yaoxiang_map": {k: (ctx.get("yaoxiang_map") or {}).get(k)
                             for k in ("总数", "分类统计", "覆盖状态统计")
                             if k in (ctx.get("yaoxiang_map") or {})},
            "xuanji_map": {k: (ctx.get("xuanji_map") or {}).get(k)
                           for k in ("总数", "分类统计", "覆盖状态统计")
                           if k in (ctx.get("xuanji_map") or {})},
            "qieyao_map": {k: (ctx.get("qieyao_map") or {}).get(k)
                           for k in ("总数", "分类统计", "覆盖状态统计")
                           if k in (ctx.get("qieyao_map") or {})},
            "luolu_map": {k: (ctx.get("luolu_map") or {}).get(k)
                          for k in ("总数", "分类统计", "覆盖状态统计")
                          if k in (ctx.get("luolu_map") or {})},
            "renjian_map": {k: (ctx.get("renjian_map") or {}).get(k)
                            for k in ("总数", "分类统计", "覆盖状态统计")
                            if k in (ctx.get("renjian_map") or {})},
            "ximing_map": {k: (ctx.get("ximing_map") or {}).get(k)
                           for k in ("总数", "分类统计", "覆盖状态统计")
                           if k in (ctx.get("ximing_map") or {})},
            "note": cov.get("口径", "仅统计引用，不能推算整书完成率。"),
        },
        "chart": {
            "findings": len(findings),
            "triggered": status_counter.get("triggered", 0),
            "indeterminate": status_counter.get("indeterminate", 0),
            "not_triggered": status_counter.get("not_triggered", 0),
            "not_applicable": status_counter.get("not_applicable", 0),
            "passages_quoted": len(passages),
            "chapters_touched": len(chapters),
            "layers_with_findings": sum(1 for b in by_layer.values() if b.get("triggered", 0) > 0),
            "gender": gender,
        },
        "layers": list(by_layer.values()),
        "chapters_touched": list(chapters.values()),
        "unmodeled_note": "未建模层（赋歌/论说/十神论/喜忌待建模句/神煞诸条）不生成吉凶，只在覆盖统计中呈现。",
    }


def book_summary():
    """全书覆盖摘要（不含具体命盘），供研习页与我的八字页共用。"""
    ctx = _load_book()
    ledger = ctx.get("ledger") or {}
    cov = ledger.get("覆盖率", {})
    stats = ledger.get("统计", {})
    total = cov.get("总段落数", 0)
    modeled = cov.get("已建模段落数", 0)
    builtin_keys = ("定义层（引擎已内置）", "藏干层（引擎已内置）")
    builtin = sum(stats.get(k, 0) for k in builtin_keys)
    pending = max(0, total - modeled - builtin)
    top_pending = sorted(
        ((k, v) for k, v in stats.items() if k not in builtin_keys and k != "已建模（规则锚点已引用）"),
        key=lambda kv: (-kv[1], kv[0]))
    xm = ctx.get("xiji_map") or {}
    sm = ctx.get("shishen_map") or {}
    gm = ctx.get("geju_map") or {}
    nm = ctx.get("nvming_map") or {}
    lm = ctx.get("liuqin_map") or {}
    km = ctx.get("kejia_map") or {}
    zm = ctx.get("zalun_map") or {}
    qm = ctx.get("qunxing_map") or {}
    am = ctx.get("aizeng_map") or {}
    ym = ctx.get("yaoxiang_map") or {}
    xm2 = ctx.get("xuanji_map") or {}
    qym = ctx.get("qieyao_map") or {}
    llm = ctx.get("luolu_map") or {}
    rjm = ctx.get("renjian_map") or {}
    xmm = ctx.get("ximing_map") or {}
    return {
        "chapters": 47, "paragraphs": total, "disposed": cov.get("已处置段落数", 0),
        "modeled_paragraphs": modeled, "builtin_paragraphs": builtin, "pending_paragraphs": pending,
        "modeled_ratio": round(100.0 * modeled / total, 2) if total else 0,
        "top_pending": [{"bucket": k, "paragraphs": v} for k, v in top_pending],
        "xiji_map": {k: xm.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in xm},
        "shishen_map": {k: sm.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in sm},
        "geju_map": {k: gm.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in gm},
        "nvming_map": {k: nm.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in nm},
        "liuqin_map": {k: lm.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in lm},
        "kejia_map": {k: km.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in km},
        "zalun_map": {k: zm.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in zm},
        "qunxing_map": {k: qm.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in qm},
        "aizeng_map": {k: am.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in am},
        "yaoxiang_map": {k: ym.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in ym},
        "xuanji_map": {k: xm2.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in xm2},
        "qieyao_map": {k: qym.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in qym},
        "luolu_map": {k: llm.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in llm},
        "renjian_map": {k: rjm.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in rjm},
        "ximing_map": {k: xmm.get(k) for k in ("总数", "分类统计", "覆盖状态统计") if k in xmm},
        "layers": LAYERS,
        "note": cov.get("口径", "仅统计引用，不能推算整书完成率。"),
    }


def _control_findings(analysis, ctx):
    stages = analysis["分层"]
    if not stages[-1]["杀"]:
        return []
    items = []
    for k in r45.READINGS:
        trace = " → ".join("{}{}制{}杀".format(s["阶段"], len(s[k]["制源"]), len(s["杀"])) for s in stages)
        notes = []
        if stages[0][k]["时杀三处皆制候选"]:
            notes.append("原局年、月、时各有制源")
        if stages[0][k]["多明制会局过制候选"]:
            notes.append("原局多制透干且食伤三合齐支，过制待验")
        for event in analysis["变化"][k]:
            if event["按源再制候选"]:
                notes.append("一杀已有二三制，入运再得制源，须辨原制是否得位")
        items.append("{}按来源计，{}，{}。".format(k, trace, "，".join(notes + [stages[-1][k]["分配"]])))
    text = "".join(items) + "每源仅制一杀是假设，数量不能判定实际制力。"
    if stages[-1]["合杀"]:
        text += "另见合杀，未折入制源数。"
    return [_finding("LK-R45:control", "luck", "七杀与制伏次序", "indeterminate", text,
                     level="实验假说", rule_id="R45", source="实验层 R45", ctx=ctx)]


def _formation_events(stages):
    events = []
    for stage in stages:
        events.extend(stage["变化"])
        if stage["运干食伤与官杀局同来"]:
            events.append("运干同时透食伤")
    return events


def _formation_findings(selected, segments, ctx):
    """把交运年内只出现在短段的三合变化也呈现出来。"""
    parts = segments["运段"] if segments else []
    changes = []
    if segments is not None:
        for part in parts:
            row = part["三合变化"]
            if row["变动"]:
                changes.append("{}运约{:.1f}天，{}".format(part["大运"], part["交集天数"],
                                                       "、".join(row["变动"])))
    if selected.get("选运相交") is False:
        d = selected["阶段"][0]["干支"]
        changes.append("指定{}运与该立春年无交集，所选运柱仅作假设对照".format(d))
    elif segments is None or not parts:
        for stage in selected["阶段"]:
            row = _formation_events([stage])
            if row:
                changes.append(stage["干支"] + stage["阶段"] + "，" + "、".join(row))
    if not changes:
        return []
    text = "。".join(changes) + "。齐支与受冲分别计算，实际成局和制力待辨。"
    return [_finding("LK-R46:formation", "luck", "岁运补局与干支作用", "indeterminate",
                     text, level="实验假说", rule_id="R46", source="实验层 R46", ctx=ctx)]


def _count_findings(selected, control, ctx):
    checks = {k: x["一杀二三制再制候选"] for k, x in selected["再制计数"].items()}
    for k, events in control["变化"].items():
        checks[k] = bool(events and events[0]["按源再制候选"])
    if not any(checks.values()):
        return []
    yes = "、".join(k for k, flag in checks.items() if flag)
    no = "、".join(k for k, flag in checks.items() if not flag)
    text = "{}符合一杀已有二三制、运再添制的数量条件。".format(yes)
    if selected.get("选运相交") is False:
        text = "以下为未相交的指定运假设。" + text
    if no:
        text += "{}未满足。".format(no)
    text += "原制是否得位仍需另证，不能仅按制源数断太过。"
    return [_finding("LK-R46:counts", "luck", "再制的计数条件", "indeterminate", text,
                     level="实验假说", rule_id="R46", source="实验层 R46", ctx=ctx)]


def _officer_analysis(pillars, dayun, year):
    analysis = r47.assess(pillars, dayun, year)
    for stage in analysis["各阶段"]:
        stage["五合容量"] = r47b.capacity(stage)
    return analysis


def _officer_summary(stage):
    """只展示有混见或配对竞争的阶段。各假设始终用同一阶段的载体。"""
    cap = stage["五合容量"]["全部候选"]
    count, limit = cap["可达目标数"], cap["一对一上限"]
    if not (stage["混见"] or cap["一源多目标"] or cap["多源一目标"]):
        return ""
    text = "正官{}处、七杀{}处".format(len(stage["正官"]), len(stage["偏官"]))
    if not count:
        return text + "，未见日主以外的五合配对"
    text += "。第三方五合涉及{}处，一对一最多配到{}处".format(count, limit)
    if count > limit:
        text += "，配全须有一个来源能配{}处".format(cap["全覆盖最低单源上限"])
    if cap["同对兼克"]:
        text += "，合克重叠不重复计数"
    choices = stage["优先对象"]
    if stage["混见"] and len(set(choices.values())) > 1:
        text += "。若按目标先排，合留、去一处、去同类的优先对象依次为{}、{}、{}".format(
            choices["合留"], choices["合去一处"], choices["合去同类"])
    return text


def _officer_findings(selected, segments, ctx):
    stages = selected["各阶段"]
    notes = []
    degree = stages[0]["原局制伏"]["试判"]
    if degree != "欠定":
        notes.append("原局按明制与食伤三合齐支情况列为" + degree)
    disjoint = selected.get("选运相交") is False
    if disjoint:
        notes.append("指定{}运与该立春年无交集，仅作假设对照".format(stages[1]["干支"]))
    parts = segments["运段"] if segments else []
    if parts:
        rows = [("{}运约{:.1f}天".format(s["大运"], s["交集天数"]),
                 s["官杀去留"]["各阶段"][-1]) for s in parts]
    elif disjoint:
        rows = [("原局", stages[0])]
    else:
        rows = [(s["阶段"] + (s["干支"] or ""), s) for s in stages]
    for label, stage in rows:
        summary = _officer_summary(stage)
        if summary:
            notes.append(label + "，" + summary)
    if not notes:
        return []
    if segments and not parts and not disjoint:
        notes.append("本年在已排运限外，未补大运")
    text = "。".join(notes) + "。配对上限仅计结构可能，实际合去与取用待辨。"
    return [_finding("LK-R47:officer", "luck", "官杀去留与五合配对", "indeterminate", text,
                     level="实验假说", rule_id="R47", source="实验层 R47", ctx=ctx)]


def build(pillars, gender="M", dayun_gz=None, year_gz=None, report=None, auto_dayun=False):
    """构建原典呈现结果。pillars 为 4 个干支字符串。"""
    ctx = _load_book()
    chart = paipan.build_chart_from_pillars(list(pillars), gender)
    inputs = (report or {}).get("input") or {}
    raw_year = inputs.get("liunian") or {}
    segments = None
    if inputs.get("solar") and raw_year.get("year") and raw_year.get("ganzhi") == year_gz:
        segments = r44.annual_segments(pillars, inputs["solar"], report["dayun"]["steps"], raw_year["year"])
        if auto_dayun:
            longest = max(segments["运段"], key=lambda s: s["交集天数"], default=None)
            dayun_gz = longest["大运"] if longest else None
            segments["选运方式"] = "默认展示交集最长的运段，运限外不补运"
        else:
            segments["选运方式"] = "保留指定运柱"
    findings = []
    findings.extend(_strict_findings(report, gender, ctx))
    findings.extend(_shensha_findings(chart, dayun_gz, ctx))
    findings.append(_strength_finding(pillars, ctx))
    findings.extend(_xiji_findings(chart, dayun_gz, gender, ctx))
    findings.extend(_shishen_findings(chart, dayun_gz, year_gz, gender, ctx))
    findings.extend(_geju_findings(chart, dayun_gz, gender, ctx))
    findings.extend(_nvming_findings(chart, dayun_gz, gender, ctx))
    findings.extend(_liuqin_findings(chart, dayun_gz, gender, ctx))
    findings.extend(_kejia_findings(chart, dayun_gz, gender, ctx))
    findings.extend(_zalun_findings(chart, dayun_gz, gender, ctx))
    findings.extend(_qunxing_findings(chart, dayun_gz, gender, ctx))
    findings.extend(_aizeng_findings(chart, dayun_gz, gender, ctx))
    findings.extend(_yaoxiang_findings(chart, dayun_gz, gender, ctx))
    findings.extend(_xuanji_findings(chart, dayun_gz, gender, ctx))
    findings.extend(_qieyao_findings(chart, dayun_gz, gender, ctx))
    findings.extend(_luolu_findings(chart, dayun_gz, gender, ctx))
    findings.extend(_renjian_findings(chart, dayun_gz, gender, ctx))
    findings.extend(_ximing_findings(chart, dayun_gz, gender, ctx))
    luck, comparison = _luck_findings(pillars, dayun_gz, year_gz, ctx)
    findings.extend(luck)
    food = r44.inspect(pillars, dayun_gz, year_gz)
    findings.extend(_food_findings(food, ctx))
    control = r45.assess(pillars, dayun_gz, year_gz)
    findings.extend(_control_findings(control, ctx))
    formation = r46.assess(pillars, dayun_gz, year_gz)
    officer = _officer_analysis(pillars, dayun_gz, year_gz)
    whole = r48.assess(pillars, dayun_gz, year_gz)
    # 跨书试判只作独立对照，不参与《渊海子平》的断语和原典覆盖统计。
    cross_book = r49.assess(pillars, dayun_gz, year_gz)
    strategy = r50.present(pillars, dayun_gz, year_gz)
    practice = practice_reading.read(pillars, dayun_gz, year_gz)
    if segments is not None:
        parts = segments["运段"]
        if dayun_gz:
            formation["选运相交"] = any(s["大运"] == dayun_gz for s in parts)
            officer["选运相交"] = formation["选运相交"]
            whole["选运相交"] = formation["选运相交"]
            cross_book["选运相交"] = formation["选运相交"]
            strategy["选运相交"] = formation["选运相交"]
            practice["选运相交"] = formation["选运相交"]
            if not whole["选运相交"]:
                whole["摘要"] = "指定运与立春年无交集，仅作假设。" + whole["摘要"]
                cross_book["选运说明"] = f"指定{dayun_gz}运与该立春年无交集，运年组合仅作假设。"
                strategy["选运说明"] = cross_book["选运说明"]
                practice["选运说明"] = cross_book["选运说明"]
                strategy["摘要"] = strategy["选运说明"] + strategy["摘要"]
                strategy["关系维持"]["选运说明"] = strategy["选运说明"]
                strategy["关系维持"]["摘要"] = strategy["选运说明"] + strategy["关系维持"]["摘要"]
                strategy["分项传递"]["选运说明"] = strategy["选运说明"]
        for part in parts:
            part["整盘取象"] = r48.assess(pillars, part["大运"], year_gz)
            part["跨书实验"] = r49.assess(pillars, part["大运"], year_gz)
            part["全局取舍"] = r50.present(pillars, part["大运"], year_gz)
            part["讲例复核"] = practice_reading.read(pillars, part["大运"], year_gz)
            part["官杀去留"] = _officer_analysis(pillars, part["大运"], year_gz)
            v = r46.assess(pillars, part["大运"], year_gz)
            part["三合变化"] = {"变动": _formation_events(v["阶段"]), "阶段": v["阶段"],
                                  "再制计数": v["再制计数"], "制杀接入": v["制杀接入"],
                                  "齐支": {k: g["齐支来源"] for k, g in v["三合"].items() if g["三支齐"]}}
        if len(parts) != 1 or segments["已排运限外天数"] or parts[0]["大运"] != dayun_gz:
            labels = ["{}运约{:.1f}天".format(s["大运"], s["交集天数"]) for s in parts]
            if segments["已排运限外天数"]:
                labels.append("排运范围外约{:.1f}天".format(segments["已排运限外天数"]))
            findings.append(_finding("LK-R44:periods", "luck", "流年与大运的交集", "indeterminate",
                                     "{}年从立春起，{}。所选运柱的判断仅适用于对应时段。".format(
                                         year_gz, "、".join(labels)),
                                     level="计算约定", rule_id="R44", source="实验层 R44", ctx=ctx))
    findings.extend(_formation_findings(formation, segments, ctx))
    findings.extend(_count_findings(formation, control, ctx))
    findings.extend(_officer_findings(officer, segments, ctx))
    coverage = _coverage(findings, ctx, gender)
    return {
        "meta": {"version": "R48-present-1",
                 "note": "严格引擎与实验层分列；实验层结果不冒充严格引擎结论；未建模不生成吉凶。"},
        "pillars": list(pillars), "gender": gender, "dayun_gz": dayun_gz, "year_gz": year_gz,
        "layers": LAYERS, "findings": findings, "coverage": coverage,
        "luck_comparison": comparison, "food_analysis": food, "annual_segments": segments,
        "control_analysis": control, "formation_analysis": formation, "officer_analysis": officer,
        "whole_analysis": whole,
        "cross_book_analysis": cross_book,
        "whole_strategy": strategy,
        "practice_reading": practice,
    }
