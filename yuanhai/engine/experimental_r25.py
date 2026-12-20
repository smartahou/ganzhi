# -*- coding: utf-8 -*-
"""R25: 神煞格层（阳刃/日刃/魁罡/日贵/日德）——YH-010 剩余 35 段的建模。

原文锚点（YH-010）：
- P001–P009 论阳刃：阳刃=阳干禄前一位（甲卯丙午戊午庚酉壬子）；喜偏官七杀、喜印綬；
  忌反吟伏吟、魁罡、三合；「杀无刃不显，刃无杀不威」刃杀俱全非常人之命，大要身旺，
  运行身旺之乡；不要见伤官、刃旺运（P007）。元有杀刃，岁运又逢之，其祸非常（P008）。
  有刃无杀，岁运逢杀旺之乡，乃转生而反成厚福（P009）。
- P023 论日刃：日刃=戊午丙午壬子，不喜刑冲破害，不喜会合兼受七杀，要行官乡为贵；
  四柱一来会合必主奇祸。
- P027–P028：独阳刃忌行财乡、怕冲阳刃；戊午忌子财运（子冲午）、壬子忌午财、庚酉忌卯财。
- P030 葛参政命【壬申壬子戊午乙卯】：戊日刃在午，乙卯正官制伏 → 福。
- P054–P059 论魁罡：壬辰庚戌戊戌庚辰日；运行身旺发福百端；一见财官祸患立至；
  运临财官旺处亦防奇祸。
- P032–P036 论日贵：丁酉丁亥癸巳癸卯；最怕刑冲破害。
- P041–P046 论日德：性慈善；运至魁罡其死必矣（旺气已衰时）。
"""
import json
from yuanhai.engine import paipan, canggan, shishen, relations

YANGREN = {"甲": "卯", "丙": "午", "戊": "午", "庚": "酉", "壬": "子"}
RIREN = {"丙午", "戊午", "壬子"}
KUIGANG = {"壬辰", "庚戌", "戊戌", "庚辰"}
RIGUI = {"丁酉", "丁亥", "癸巳", "癸卯"}
RIDE = {"甲寅", "丙辰", "戊辰", "庚辰", "壬戌"}
LIUCHONG = {"子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥"}

def _clash(a, b):
    return (a + b) in LIUCHONG or (b + a) in LIUCHONG

def detect(chart):
    dm = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    day = pillars[2]
    day_gz = day["stem"] + day["branch"]
    out = {"阳刃": None, "日刃": day_gz in RIREN, "魁罡": day_gz in KUIGANG,
           "日贵": day_gz in RIGUI, "日德": day_gz in RIDE}
    if dm in YANGREN:
        blade = YANGREN[dm]
        pos = [p["position"] for p in pillars if p["branch"] == blade]
        if pos:
            out["阳刃"] = {"支": blade, "位置": pos}
    return out

def _ten_god_name(dm, stem):
    return shishen.ten_god(dm, stem)["name"]

def rule_verdicts(chart, dayun=None):
    """按 YH-010 条文给出规则候选（凶/吉）。"""
    dm = chart["day_master"]["stem"]
    d = detect(chart)
    out = {"格局": {k: v for k, v in d.items() if v}, "凶候选": [], "吉候选": [], "备注": []}
    # 阳刃格规则
    if d["阳刃"] or d["日刃"]:
        stems = [p["stem"] for p in chart["pillars"]]
        gods = [_ten_god_name(dm, s) for s in stems]
        has_kill = "偏官" in gods or "七杀" in gods
        has_guan = "正官" in gods
        has_shang = "伤官" in gods
        has_yin = any(g in ("正印", "偏印") for g in gods)
        # P007: 刃喜杀喜印；忌伤官
        if has_kill or has_yin:
            out["吉候选"].append("P003/P006 刃喜杀喜印")
        if has_shang:
            out["凶候选"].append("P007 刃忌伤官")
        # P030: 正官制刃 → 福
        if has_guan:
            out["吉候选"].append("P030 正官制刃为福")
        # P008: 元有杀刃，岁运又逢之祸
        if dayun:
            se, be = dayun[0], dayun[1]
            bq = [h for h in canggan.hidden_of(be) if h["qi"] == "本气"][0]["stem"]
            if has_kill and (be == YANGREN.get(dm) or _ten_god_name(dm, se) in ("偏官", "七杀")):
                out["凶候选"].append("P008 杀刃再逢之祸（%s）" % dayun)
            # P009: 有刃无杀，岁运逢杀旺 → 厚福
            if (not has_kill) and _ten_god_name(dm, se) in ("偏官", "七杀"):
                out["吉候选"].append("P009 有刃无杀逢杀运厚福（%s）" % dayun)
            # P027/P028: 财运冲刃 → 忌
            if d["阳刃"]:
                blade = d["阳刃"]["支"]
                cai = relations.KE[relations.ELEM_OF_GAN[dm]]
                if any(_clash(be, blade) for _ in [0]) and relations.ELEM_OF_GAN[bq] == cai:
                    out["凶候选"].append("P027/P028 财运冲刃（%s冲%s）" % (be, blade))
                elif _clash(be, blade) and relation_ke(relations.ELEM_OF_GAN[bq], relations.ELEM_OF_GAN[dm]):
                    out["凶候选"].append("P027 冲刃（%s冲%s）" % (be, blade))
    # 魁罡规则
    if d["魁罡"]:
        dm2 = dm
        cai = relations.KE[relations.ELEM_OF_GAN[dm2]]
        guan = [k for k, v in relations.KE.items() if v == relations.ELEM_OF_GAN[dm2]][0]
        stems_elems = [relations.ELEM_OF_GAN[p["stem"]] for p in chart["pillars"]]
        has_cai = cai in stems_elems
        has_guan = guan in stems_elems
        if has_cai or has_guan:
            out["凶候选"].append("P055/P057 魁罡见财官")
        if dayun:
            se = relations.ELEM_OF_GAN[dayun[0]]
            bq = [h for h in canggan.hidden_of(dayun[1]) if h["qi"] == "本气"][0]["stem"]
            be = relations.ELEM_OF_GAN[bq]
            if cai in (se, be) or guan in (se, be):
                out["凶候选"].append("P059 运临财官旺处防奇祸（%s）" % dayun)
    # 日贵规则
    if d["日贵"]:
        dbr = chart["pillars"][2]["branch"]
        others = [p["branch"] for p in chart["pillars"] if p["position"] != "日"]
        if any(_clash(b, dbr) for b in others):
            out["凶候选"].append("P032/P035 日贵怕刑冲破害")
    # 汇总
    if out["凶候选"] and out["吉候选"]:
        out["方向"] = "并见（凶优先）"
    elif out["凶候选"]:
        out["方向"] = "凶候选"
    elif out["吉候选"]:
        out["方向"] = "吉候选"
    else:
        out["方向"] = "中性"
    return out

def relation_ke(a, b):
    """a 与 b 五行是否存在剋（任一方向）。"""
    return relations.KE.get(a) == b or relations.KE.get(b) == a
