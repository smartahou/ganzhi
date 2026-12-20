# -*- coding: utf-8 -*-
"""R38: 赋歌层·玄机赋（YH-031）规则层（实验）。

只据固定 A 本《渊海子平》原文（不引他书补义）；逐条回链固定段落，标注证据层级：
原文＝底本字面；推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气，中余气不计）；
身旺/身弱取 R15 实验层 G17；阳刃/日贵取 R25；禄位取 xj.LU；
岁运条文只判原局条件，岁运未联判；金神纳音/桃花/华盖查法表 A 本未载者一律待建模，不补造。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations
from yuanhai.engine import shishen_rules as ss
from yuanhai.engine import xiji_rules as xj
from yuanhai.engine import qunxing_rules as qx
from yuanhai.engine.zalun_rules import GAN_HE, LIUHE

CHUN_MU = ("寅", "卯", "辰")
XIA_HUO = ("巳", "午", "未")
QIU_JIN = ("申", "酉", "戌")
DONG_SHUI = ("亥", "子", "丑")

RULES = {
    "R-SS-233": {"paragraph_id": "YH-031-P008", "name": "官印财食无破（清高）",
                 "quote": "官印财食无破，清高。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-234": {"paragraph_id": "YH-031-P013", "name": "官印畏财（助财为祸）",
                 "quote": "有官有印，畏财兴，助财为祸。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-235": {"paragraph_id": "YH-031-P019", "name": "女命伤官偏印（丧子刑夫）",
                 "quote": "女犯伤官偏印，丧子刑夫。",
                 "level": "原文（女命口径，条件操作化）"},
    "R-SS-236": {"paragraph_id": "YH-031-P020", "name": "财星太重（幼失双亲）",
                 "quote": "幼失双亲，财星太重。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-237": {"paragraph_id": "YH-031-P025", "name": "日通月令（得祖安身）",
                 "quote": "日通月令，得祖安身。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-238": {"paragraph_id": "YH-031-P026", "name": "当令见官杀（木春见庚辛 / 火夏见壬癸）",
                 "quote": "木遇春长，遇庚辛反假为权。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-239": {"paragraph_id": "YH-031-P028", "name": "土逢四季木重（成名）",
                 "quote": "土逢辰戌丑未，木重成名。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-240": {"paragraph_id": "YH-031-P029", "name": "金坐申酉见火（发福）",
                 "quote": "金坐申酉之中，火乡发福。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-241": {"paragraph_id": "YH-031-P030", "name": "水居亥子（戊己难侵）",
                 "quote": "水居亥子，戊己难侵。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-242": {"paragraph_id": "YH-031-P033", "name": "身弱忌见财官",
                 "quote": "身弱忌见财官。",
                 "level": "原文（条件操作化为推导；身弱取 G17）"},
    "R-SS-243": {"paragraph_id": "YH-031-P037", "name": "日干无气遇劫为强",
                 "quote": "日干无气，遇劫为强。",
                 "level": "原文（条件操作化为推导；无气取 G17 弱）"},
    "R-SS-244": {"paragraph_id": "YH-031-P040", "name": "财官印綬破则无功",
                 "quote": "财官印綬，破则无功。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-245": {"paragraph_id": "YH-031-P042", "name": "五行失令待运",
                 "quote": "甲乙秋生金透露，水木火运荣昌。",
                 "level": "原文（原局条件操作化；岁运未联判）"},
    "R-SS-246": {"paragraph_id": "YH-031-P047", "name": "身弱有印杀旺无伤",
                 "quote": "身弱有印，杀旺无伤；忌行财地。",
                 "level": "原文（条件操作化为推导；身弱取 G17）"},
    "R-SS-247": {"paragraph_id": "YH-031-P051", "name": "伤官财印俱彰（身旺用财 / 身弱用印）",
                 "quote": "是或，伤官财印俱彰，将何发福；身旺者用财，身弱者用印。",
                 "level": "原文（条件操作化为推导；身旺弱取 G17）"},
    "R-SS-248": {"paragraph_id": "YH-031-P053", "name": "身旺财衰（财旺乡发福）",
                 "quote": "身旺财衰，财旺乡而发福。",
                 "level": "原文（原局条件操作化；岁运未联判）"},
    "R-SS-249": {"paragraph_id": "YH-031-P054", "name": "重犯官星（只宜制伏）",
                 "quote": "重犯官星，只宜制伏。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-250": {"paragraph_id": "YH-031-P055", "name": "食神叠见（须忌官乡）",
                 "quote": "食神叠见，须忌官乡。",
                 "level": "原文（条件操作化为推导；岁运未联判）"},
    "R-SS-251": {"paragraph_id": "YH-031-P056", "name": "顽金无火 / 强木无金",
                 "quote": "顽金无火，大用不成。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-252": {"paragraph_id": "YH-031-P058", "name": "水多得土 / 火焰逢波",
                 "quote": "水多得土，财多蓄。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-253": {"paragraph_id": "YH-031-P064", "name": "杂气财官刑冲则发",
                 "quote": "杂气财官，刑冲则发。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-254": {"paragraph_id": "YH-031-P065", "name": "官贵太盛（旺处必倾）",
                 "quote": "官贵太盛，旺处必倾。",
                 "level": "原文（条件操作化为推导；身旺取 G17）"},
    "R-SS-255": {"paragraph_id": "YH-031-P068", "name": "旺官旺印旺财入墓有祸",
                 "quote": "旺官旺印与旺财，入墓有祸。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-256": {"paragraph_id": "YH-031-P069", "name": "伤官食神并身旺遇库兴灾",
                 "quote": "伤官食神并身旺，遇库兴灾。",
                 "level": "原文（条件操作化为推导；身旺取 G17）"},
    "R-SS-257": {"paragraph_id": "YH-031-P072", "name": "印多行财而发",
                 "quote": "印多者，行财而发。",
                 "level": "原文（条件操作化为推导；岁运未联判）"},
    "R-SS-258": {"paragraph_id": "YH-031-P073", "name": "财旺遇比何妨",
                 "quote": "财旺者，遇比何妨。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-259": {"paragraph_id": "YH-031-P075", "name": "印旺官旺（声名特达）",
                 "quote": "印旺官旺，声名特达。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-260": {"paragraph_id": "YH-031-P076", "name": "合官非为贵取",
                 "quote": "合官，非为贵取。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-261": {"paragraph_id": "YH-031-P081", "name": "身衰遇鬼（一世无权）",
                 "quote": "一世无权，身衰遇鬼。",
                 "level": "原文（条件操作化为推导；身衰取 G17）"},
    "R-SS-262": {"paragraph_id": "YH-031-P082", "name": "身旺宜泄 / 身衰喜扶",
                 "quote": "身旺者，则宜泄、宜伤。",
                 "level": "原文（条件操作化为推导；身旺弱取 G17）"},
}


def _res(rule_id, status, verdict, detail, checks):
    meta = RULES[rule_id]
    return {"rule_id": rule_id, "name": meta["name"], "paragraph_id": meta["paragraph_id"],
            "quote": meta["quote"], "level": meta["level"], "status": status,
            "verdict": verdict, "detail": detail, "checks": checks}


def rule_guan_yin_cai_shi_wupo(chart):
    """R-SS-233 官印财食无破：四吉神至少两类并见且四柱地支无六冲。"""
    dm = chart["day_master"]["stem"]
    guan = ss._carriers(chart, dm, qx.GUAN)
    yin = qx._yin(chart, dm)
    cai = qx._cai(chart, dm)
    shi = ss._carriers(chart, dm, qx.SHI)
    kinds = [k for k, lst in (("官", guan), ("印", yin), ("财", cai), ("食", shi)) if lst]
    chong = qx._branch_pairs(chart, "chong")
    checks = ["吉神类别=" + ("、".join(kinds) or "无"), "地支六冲=" + ("、".join(chong) or "无")]
    if len(kinds) >= 2 and not chong:
        return _res("R-SS-233", "triggered", "清高（原文候选）",
                    "官印财食中{}并见且地支无冲，合「官印财食无破，清高」。".format("、".join(kinds)), checks)
    return _res("R-SS-233", "not_triggered", "—", "四吉神不足两类并见，或地支有冲。", checks)


def rule_guan_yin_weicai(chart):
    """R-SS-234 官印畏财：正官≥1、印≥1 且财≥2。"""
    dm = chart["day_master"]["stem"]
    guan = ss._carriers(chart, dm, qx.GUAN)
    yin = qx._yin(chart, dm)
    cai = qx._cai(chart, dm)
    checks = ["正官={} 印={} 财={}".format(len(guan), len(yin), len(cai))]
    if guan and yin and len(cai) >= 2:
        return _res("R-SS-234", "triggered", "助财为祸（原文凶候选）",
                    "官印并见而财{}柱旺，合「有官有印，畏财兴，助财为祸」。".format(len(cai)), checks)
    return _res("R-SS-234", "not_triggered", "—", "未合「官印并见而财旺」。", checks)


def rule_nvming_shangguan_pianyin(chart, gender="M"):
    """R-SS-235 女命伤官偏印：女命伤官≥1 且偏印≥1。"""
    if gender != "F":
        return _res("R-SS-235", "not_applicable", "—", "原文言女命，男命不适用。", [])
    dm = chart["day_master"]["stem"]
    shang = ss._carriers(chart, dm, qx.SHANG)
    xiao = ss._carriers(chart, dm, qx.XIAO)
    checks = ["伤官={} 偏印={}".format(len(shang), len(xiao))]
    if shang and xiao:
        return _res("R-SS-235", "triggered", "丧子刑夫（原文凶候选）",
                    "女命伤官{}柱而偏印{}柱，合「女犯伤官偏印，丧子刑夫」。".format(len(shang), len(xiao)), checks)
    return _res("R-SS-235", "not_triggered", "—", "女命伤官偏印未并见。", checks)


def rule_caixing_taizhong(chart):
    """R-SS-236 财星太重：财载体>=3。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    checks = ["财载体={}".format(len(cai))]
    if len(cai) >= 3:
        return _res("R-SS-236", "triggered", "幼失双亲（原文凶候选）",
                    "财载体{}柱太重，合「幼失双亲，财星太重」。".format(len(cai)), checks)
    return _res("R-SS-236", "not_triggered", "—", "财载体不足三柱。", checks)


def rule_ri_tong_yueling(chart):
    """R-SS-237 日通月令：日支与月支同字或六合。"""
    day_b = chart["pillars"][2]["branch"]
    mon_b = chart["pillars"][1]["branch"]
    checks = ["日支={} 月支={}".format(day_b, mon_b)]
    if day_b == mon_b or LIUHE.get(day_b) == mon_b:
        return _res("R-SS-237", "triggered", "得祖安身（原文候选）",
                    "日支{}与月支{}同/合，合「日通月令，得祖安身」。".format(day_b, mon_b), checks)
    return _res("R-SS-237", "not_triggered", "—", "日支与月支不同亦不合。", checks)


def rule_dangling_jianguansha(chart):
    """R-SS-238 当令见官杀：木日春生透庚辛 / 火日夏生透壬癸。"""
    dm = chart["day_master"]["stem"]
    mb = chart["pillars"][1]["branch"]
    stems = [p["stem"] for p in chart["pillars"] if p["position"] != "日"]
    hits = []
    if dm in "甲乙" and mb in CHUN_MU and any(s in "庚辛" for s in stems):
        hits.append("木日春生透庚辛→假为权")
    if dm in "丙丁" and mb in XIA_HUO and any(s in "壬癸" for s in stems):
        hits.append("火日夏生透壬癸→福厚")
    checks = ["日主={} 月支={} 透干={}".format(dm, mb, "".join(stems))]
    if hits:
        return _res("R-SS-238", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「木遇春长，遇庚辛反假为权」「火归夏生，见壬癸能为福厚」。", checks)
    return _res("R-SS-238", "not_triggered", "—", "未合木春透庚辛或火夏透壬癸。", checks)


def rule_tu_feng_siji_muzhong(chart):
    """R-SS-239 土逢四季木重：土日主、支见辰戌丑未、木五行>=2。"""
    dm = chart["day_master"]["stem"]
    branches = ss._branches(chart)
    mu = qx._elem_hits(chart, "木")
    ku = [b for b in branches if b in qx.KU]
    checks = ["日主={} 库支={} 木={}".format(dm, "、".join(ku) or "无", len(mu))]
    if dm in "戊己" and ku and len(mu) >= 2:
        return _res("R-SS-239", "triggered", "成名（原文候选）",
                    "土日逢{}而木{}见，合「土逢辰戌丑未，木重成名」。".format("、".join(ku), len(mu)), checks)
    return _res("R-SS-239", "not_triggered", "—", "未合「土日逢四季而木重」。", checks)


def rule_jin_zuo_shenyou_jianhuo(chart):
    """R-SS-240 金坐申酉见火：金日主、支见申酉、火五行>=1。"""
    dm = chart["day_master"]["stem"]
    branches = ss._branches(chart)
    huo = qx._elem_hits(chart, "火")
    sw = [b for b in branches if b in ("申", "酉")]
    checks = ["日主={} 申酉={} 火={}".format(dm, "、".join(sw) or "无", len(huo))]
    if dm in "庚辛" and sw and huo:
        return _res("R-SS-240", "triggered", "发福（原文候选）",
                    "金日坐{}而见火{}，合「金坐申酉之中，火乡发福」。".format("、".join(sw), len(huo)), checks)
    return _res("R-SS-240", "not_triggered", "—", "未合金日坐申酉见火。", checks)


def rule_shui_ju_haizi(chart):
    """R-SS-241 水居亥子：水日主且支见亥子。"""
    dm = chart["day_master"]["stem"]
    branches = ss._branches(chart)
    hits = [b for b in branches if b in ("亥", "子")]
    checks = ["日主={} 亥子={}".format(dm, "、".join(hits) or "无")]
    if dm in "壬癸" and hits:
        return _res("R-SS-241", "triggered", "戊己难侵（原文候选）",
                    "水日支见{}，合「水居亥子，戊己难侵」。".format("、".join(hits)), checks)
    return _res("R-SS-241", "not_triggered", "—", "非水日或支不见亥子。", checks)


def rule_shenruo_ji_caiguan(chart):
    """R-SS-242 身弱忌见财官：G17 弱且财≥1、官杀≥1。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    guan = qx._guansha(chart, dm)
    g17 = ss._g17(chart)
    checks = ["G17=" + g17, "财={} 官杀={}".format(len(cai), len(guan))]
    if not (cai and guan):
        return _res("R-SS-242", "not_triggered", "—", "财官未并见。", checks)
    if g17 == "欠定":
        return _res("R-SS-242", "indeterminate", "—", "财官并见而 G17 欠定。", checks)
    if g17 == "弱":
        return _res("R-SS-242", "triggered", "忌见财官（原文凶候选）",
                    "身弱而财{}柱、官杀{}柱并见，合「身弱忌见财官」。".format(len(cai), len(guan)), checks)
    return _res("R-SS-242", "not_triggered", "—", "身不弱（G17={}）。".format(g17), checks)


def rule_ri_gan_wuqi_yujie(chart):
    """R-SS-243 日干无气遇劫为强：G17 弱且劫财载体>=1。"""
    dm = chart["day_master"]["stem"]
    g17 = ss._g17(chart)
    jie = ss._carriers(chart, dm, ("劫财",))
    checks = ["G17=" + g17, "劫财={}".format(len(jie))]
    if not jie:
        return _res("R-SS-243", "not_triggered", "—", "原局无劫财载体。", checks)
    if g17 == "欠定":
        return _res("R-SS-243", "indeterminate", "—", "有劫财而 G17 欠定。", checks)
    if g17 == "弱":
        return _res("R-SS-243", "triggered", "遇劫为强（原文候选）",
                    "日干无气（G17 弱）而遇劫财{}柱，合「日干无气，遇劫为强」。".format(len(jie)), checks)
    return _res("R-SS-243", "not_triggered", "—", "日干不弱（G17={}）。".format(g17), checks)


def rule_caiguan_yin_po(chart):
    """R-SS-244 财官印綬破则无功：财/官/印载体地支被别支刑或冲。"""
    dm = chart["day_master"]["stem"]
    idx = set(qx._cai(chart, dm)) | set(qx._guansha(chart, dm)) | set(qx._yin(chart, dm))
    hits = []
    for i in sorted(idx):
        p = chart["pillars"][i]
        for j, q in enumerate(chart["pillars"]):
            if j == i:
                continue
            if xj._clash(p["branch"], q["branch"]):
                hits.append("{}支{}被{}支{}冲".format(p["position"], p["branch"], q["position"], q["branch"]))
            if xj._xing(p["branch"], q["branch"]):
                hits.append("{}支{}与{}支{}刑".format(p["position"], p["branch"], q["position"], q["branch"]))
    checks = ["财官印载体柱=" + ("、".join(str(i) for i in sorted(idx)) or "无"),
              "破=" + ("；".join(hits) or "无")]
    if hits:
        return _res("R-SS-244", "triggered", "破则无功（原文凶候选）",
                    "{}，合「财官印綬，破则无功」。".format("；".join(hits)), checks)
    return _res("R-SS-244", "not_triggered", "—", "财官印未受刑冲。", checks)


def rule_wuxing_shiling_daiyun(chart):
    """R-SS-245 五行失令待运：日主失令/受制而待有利之运。"""
    dm = chart["day_master"]["stem"]
    mb = chart["pillars"][1]["branch"]
    stems = [p["stem"] for p in chart["pillars"] if p["position"] != "日"]
    shui = qx._elem_hits(chart, "水")
    hit = None
    if dm in "甲乙" and mb in QIU_JIN and any(s in "庚辛" for s in stems):
        hit = ("水木火运荣昌", "木日秋生透庚辛")
    elif dm in "丙丁" and mb in DONG_SHUI and len(shui) >= 2:
        hit = ("火土木方贵显", "火日冬生水汪洋")
    elif dm in "戊己" and mb in CHUN_MU:
        hit = ("西南方有救", "土日春生")
    elif dm in "庚辛" and mb in XIA_HUO:
        hit = ("水土运无伤", "金日夏生")
    elif dm in "壬癸" and mb in qx.KU:
        hit = ("金木宜荣", "水日逢土旺")
    checks = ["日主={} 月支={} 透干={}".format(dm, mb, "".join(stems))]
    if hit:
        return _res("R-SS-245", "triggered", hit[0] + "（原文候选，岁运未联判）",
                    "{}，合「{}」。".format(hit[1], hit[0]), checks)
    return _res("R-SS-245", "not_triggered", "—", "未合五行失令待运条件。", checks)


def rule_shenruo_youyin_shawang(chart):
    """R-SS-246 身弱有印杀旺无伤：G17 弱、印≥1、七杀≥1。"""
    dm = chart["day_master"]["stem"]
    g17 = ss._g17(chart)
    yin = qx._yin(chart, dm)
    sha = ss._carriers(chart, dm, qx.SHA)
    checks = ["G17={} 印={} 七杀={}".format(g17, len(yin), len(sha))]
    if not (yin and sha):
        return _res("R-SS-246", "not_triggered", "—", "印与七杀未并见。", checks)
    if g17 == "欠定":
        return _res("R-SS-246", "indeterminate", "—", "印杀并见而 G17 欠定。", checks)
    if g17 == "弱":
        return _res("R-SS-246", "triggered", "杀旺无伤，忌行财地（原文候选）",
                    "身弱而印{}柱、七杀{}柱，合「身弱有印，杀旺无伤；忌行财地」。".format(len(yin), len(sha)), checks)
    return _res("R-SS-246", "not_triggered", "—", "身不弱（G17={}）。".format(g17), checks)


def rule_shangguan_caiyin_juzhang(chart):
    """R-SS-247 伤官财印俱彰：伤官、财、印并见；G17 旺用财 / 弱用印。"""
    dm = chart["day_master"]["stem"]
    shang = ss._carriers(chart, dm, qx.SHANG)
    cai = qx._cai(chart, dm)
    yin = qx._yin(chart, dm)
    g17 = ss._g17(chart)
    checks = ["伤官={} 财={} 印={} G17={}".format(len(shang), len(cai), len(yin), g17)]
    if not (shang and cai and yin):
        return _res("R-SS-247", "not_triggered", "—", "伤官财印未俱全。", checks)
    if g17 == "欠定":
        return _res("R-SS-247", "indeterminate", "—", "伤官财印俱彰而 G17 欠定，用财用印未决。", checks)
    if g17 == "旺":
        return _res("R-SS-247", "triggered", "身旺用财，用财去印（原文候选）",
                    "伤官财印俱见而身旺，合「身旺者用财…用财去印」。", checks)
    return _res("R-SS-247", "triggered", "身弱用印，用印去财（原文候选）",
                "伤官财印俱见而身弱，合「身弱者用印…用印去财」。", checks)


def rule_shenwang_caishuai(chart):
    """R-SS-248 身旺财衰：G17 旺且财载体<=1。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    g17 = ss._g17(chart)
    checks = ["G17=" + g17, "财={}".format(len(cai))]
    if g17 == "欠定":
        return _res("R-SS-248", "indeterminate", "—", "G17 欠定。", checks)
    if g17 == "旺" and len(cai) <= 1:
        return _res("R-SS-248", "triggered", "财旺乡发福（原文候选，岁运未联判）",
                    "身旺而财仅{}柱，合「身旺财衰，财旺乡而发福」。".format(len(cai)), checks)
    return _res("R-SS-248", "not_triggered", "—", "非身旺财衰。", checks)


def rule_chongfan_guanxing(chart):
    """R-SS-249 重犯官星：正官载体>=2。"""
    dm = chart["day_master"]["stem"]
    guan = ss._carriers(chart, dm, qx.GUAN)
    checks = ["正官={}".format(len(guan))]
    if len(guan) >= 2:
        return _res("R-SS-249", "triggered", "只宜制伏（原文候选）",
                    "正官{}柱重犯，合「重犯官星，只宜制伏」。".format(len(guan)), checks)
    return _res("R-SS-249", "not_triggered", "—", "正官不足两柱。", checks)


def rule_shishen_diejian(chart):
    """R-SS-250 食神叠见：食神载体>=2。"""
    dm = chart["day_master"]["stem"]
    shi = ss._carriers(chart, dm, qx.SHI)
    checks = ["食神={}".format(len(shi))]
    if len(shi) >= 2:
        return _res("R-SS-250", "triggered", "须忌官乡（原文候选，岁运未联判）",
                    "食神{}柱叠见，合「食神叠见，须忌官乡」。".format(len(shi)), checks)
    return _res("R-SS-250", "not_triggered", "—", "食神不足两柱。", checks)


def rule_wanjin_wuhuo_qiangmu_wujin(chart):
    """R-SS-251 顽金无火 / 强木无金。"""
    jin = qx._elem_hits(chart, "金")
    huo = qx._elem_hits(chart, "火")
    mu = qx._elem_hits(chart, "木")
    hits = []
    if len(jin) >= 2 and not huo:
        hits.append("金{}见无火→大用不成".format(len(jin)))
    if len(mu) >= 2 and not jin:
        hits.append("木{}见无金→清名难著".format(len(mu)))
    checks = ["金={} 火={} 木={}".format(len(jin), len(huo), len(mu))]
    if hits:
        return _res("R-SS-251", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文凶候选）",
                    "；".join(hits) + "，合「顽金无火，大用不成」「强木无金，清名难著」。", checks)
    return _res("R-SS-251", "not_triggered", "—", "未合顽金无火或强木无金。", checks)


def rule_shuiduo_detu_huoyan_fengbo(chart):
    """R-SS-252 水多得土 / 火焰逢波。"""
    shui = qx._elem_hits(chart, "水")
    tu = qx._elem_hits(chart, "土")
    huo = qx._elem_hits(chart, "火")
    hits = []
    if len(shui) >= 2 and tu:
        hits.append("水{}见土{}见→财多蓄".format(len(shui), len(tu)))
    if len(huo) >= 2 and shui:
        hits.append("火{}见水{}见→禄位高".format(len(huo), len(shui)))
    checks = ["水={} 土={} 火={}".format(len(shui), len(tu), len(huo))]
    if hits:
        return _res("R-SS-252", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「水多得土，财多蓄」「火焰逢波，禄位高」。", checks)
    return _res("R-SS-252", "not_triggered", "—", "未合水多得土或火焰逢波。", checks)


def rule_zaqi_caiguan_xingchong(chart):
    """R-SS-253 杂气财官刑冲则发：月支辰戌丑未且被刑/冲。"""
    mb = chart["pillars"][1]["branch"]
    hits = []
    if mb in qx.KU:
        for idx, label in ((0, "年"), (2, "日"), (3, "时")):
            b = chart["pillars"][idx]["branch"]
            if xj._clash(mb, b):
                hits.append("{}支{}冲月支{}".format(label, b, mb))
            if xj._xing(mb, b):
                hits.append("{}支{}刑月支{}".format(label, b, mb))
    checks = ["月支=" + mb, "刑冲=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-253", "triggered", "刑冲则发（原文候选）",
                    "杂气月支{}受{}，合「杂气财官，刑冲则发」。".format(mb, "、".join(hits)), checks)
    return _res("R-SS-253", "not_triggered", "—", "月支非杂气库或未受刑冲。", checks)


def rule_guangui_taisheng(chart):
    """R-SS-254 官贵太盛：官杀载体>=3 且 G17 旺。"""
    dm = chart["day_master"]["stem"]
    guan = qx._guansha(chart, dm)
    g17 = ss._g17(chart)
    checks = ["官杀={} G17={}".format(len(guan), g17)]
    if len(guan) < 3:
        return _res("R-SS-254", "not_triggered", "—", "官杀不盛（{}柱）。".format(len(guan)), checks)
    if g17 == "欠定":
        return _res("R-SS-254", "indeterminate", "—", "官杀盛而 G17 欠定。", checks)
    if g17 == "旺":
        return _res("R-SS-254", "triggered", "旺处必倾（原文凶候选）",
                    "官杀{}柱而身旺，合「官贵太盛，旺处必倾」。".format(len(guan)), checks)
    return _res("R-SS-254", "not_triggered", "—", "官杀盛而身不旺。", checks)


def rule_wangshen_rumu(chart):
    """R-SS-255 旺官旺印旺财入墓有祸：财/官杀/印载体>=2 且其中有支入辰戌丑未。"""
    dm = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    hits = []
    for label, lst in (("财", qx._cai(chart, dm)), ("官杀", qx._guansha(chart, dm)), ("印", qx._yin(chart, dm))):
        if len(lst) >= 2:
            for i in lst:
                if pillars[i]["branch"] in qx.KU:
                    hits.append("{}({}柱)支{}入墓".format(label, len(lst), pillars[i]["branch"]))
    checks = ["入墓=" + ("；".join(hits) or "无")]
    if hits:
        return _res("R-SS-255", "triggered", "入墓有祸（原文凶候选）",
                    "{}，合「旺官旺印与旺财，入墓有祸」。".format("；".join(hits)), checks)
    return _res("R-SS-255", "not_triggered", "—", "旺神未入墓。", checks)


def rule_shishang_shenwang_yuku(chart):
    """R-SS-256 伤官食神并身旺遇库兴灾：食伤>=1、G17 旺、支见辰戌丑未。"""
    dm = chart["day_master"]["stem"]
    zhi = ss._carriers(chart, dm, qx.SHISHANG)
    g17 = ss._g17(chart)
    ku = [b for b in ss._branches(chart) if b in qx.KU]
    checks = ["食伤={} G17={} 库支={}".format(len(zhi), g17, "、".join(ku) or "无")]
    if not (zhi and ku):
        return _res("R-SS-256", "not_triggered", "—", "食伤或库支缺。", checks)
    if g17 == "欠定":
        return _res("R-SS-256", "indeterminate", "—", "食伤遇库而 G17 欠定。", checks)
    if g17 == "旺":
        return _res("R-SS-256", "triggered", "遇库兴灾（原文凶候选）",
                    "食伤{}柱、身旺而支见库（{}），合「伤官食神并身旺，遇库兴灾」。".format(len(zhi), "、".join(ku)), checks)
    return _res("R-SS-256", "not_triggered", "—", "食伤遇库而身不旺。", checks)


def rule_yindduo_xingcai(chart):
    """R-SS-257 印多行财而发：印载体>=3。"""
    dm = chart["day_master"]["stem"]
    yin = qx._yin(chart, dm)
    checks = ["印={}".format(len(yin))]
    if len(yin) >= 3:
        return _res("R-SS-257", "triggered", "行财而发（原文候选，岁运未联判）",
                    "印载体{}柱多，合「印多者，行财而发」。".format(len(yin)), checks)
    return _res("R-SS-257", "not_triggered", "—", "印不足三柱。", checks)


def rule_caiwang_yubi(chart):
    """R-SS-258 财旺遇比何妨：财载体>=2 且比劫载体>=1。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    bj = qx._bijie(chart, dm)
    checks = ["财={} 比劫={}".format(len(cai), len(bj))]
    if len(cai) >= 2 and bj:
        return _res("R-SS-258", "triggered", "遇比何妨（原文候选）",
                    "财{}柱旺而比劫{}柱，合「财旺者，遇比何妨」。".format(len(cai), len(bj)), checks)
    return _res("R-SS-258", "not_triggered", "—", "未合财旺遇比。", checks)


def rule_yinwang_guanwang(chart):
    """R-SS-259 印旺官旺：印载体>=2 且正官载体>=1。"""
    dm = chart["day_master"]["stem"]
    yin = qx._yin(chart, dm)
    guan = ss._carriers(chart, dm, qx.GUAN)
    checks = ["印={} 正官={}".format(len(yin), len(guan))]
    if len(yin) >= 2 and guan:
        return _res("R-SS-259", "triggered", "声名特达（原文候选）",
                    "印{}柱而正官{}柱，合「印旺官旺，声名特达」。".format(len(yin), len(guan)), checks)
    return _res("R-SS-259", "not_triggered", "—", "印官未俱旺。", checks)


def rule_heguan(chart):
    """R-SS-260 合官非为贵取：正官透干与另一透干五合。"""
    dm = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    guan_tou = qx._tou_gan(chart, dm, qx.GUAN)
    hits = []
    for p in guan_tou:
        for q in pillars:
            if q is p:
                continue
            if GAN_HE.get(p["stem"]) == q["stem"]:
                hits.append("{}干{}合{}干{}".format(p["position"], p["stem"], q["position"], q["stem"]))
    checks = ["正官透干={} 合={}".format(len(guan_tou), "、".join(hits) or "无")]
    if hits:
        return _res("R-SS-260", "triggered", "非为贵取（原文候选）",
                    "正官透干被合（{}），合「合官，非为贵取」。".format("；".join(hits)), checks)
    return _res("R-SS-260", "not_triggered", "—", "正官未透或被合。", checks)


def rule_shenshuai_yugui(chart):
    """R-SS-261 身衰遇鬼：G17 弱且七杀载体>=1。"""
    dm = chart["day_master"]["stem"]
    g17 = ss._g17(chart)
    sha = ss._carriers(chart, dm, qx.SHA)
    checks = ["G17=" + g17, "七杀={}".format(len(sha))]
    if not sha:
        return _res("R-SS-261", "not_triggered", "—", "原局无七杀载体。", checks)
    if g17 == "欠定":
        return _res("R-SS-261", "indeterminate", "—", "有七杀而 G17 欠定。", checks)
    if g17 == "弱":
        return _res("R-SS-261", "triggered", "一世无权（原文凶候选）",
                    "身衰（G17 弱）而遇七杀{}柱，合「一世无权，身衰遇鬼」。".format(len(sha)), checks)
    return _res("R-SS-261", "not_triggered", "—", "身不衰（G17={}）。".format(g17), checks)


def rule_shenwang_yixie_shenshuai_xifu(chart):
    """R-SS-262 身旺宜泄 / 身衰喜扶：G17 旺→宜泄宜伤；弱→喜扶喜助。"""
    g17 = ss._g17(chart)
    checks = ["G17=" + g17]
    if g17 == "旺":
        return _res("R-SS-262", "triggered", "宜泄宜伤（原文候选）",
                    "G17 旺，合「身旺者，则宜泄、宜伤」。", checks)
    if g17 == "弱":
        return _res("R-SS-262", "triggered", "喜扶喜助（原文候选）",
                    "G17 弱，合「身衰者，则喜扶、喜助」。", checks)
    return _res("R-SS-262", "indeterminate", "—", "G17 欠定。", checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 30 条玄机赋层规则（R-SS-233..262）。"""
    return [
        rule_guan_yin_cai_shi_wupo(chart),
        rule_guan_yin_weicai(chart),
        rule_nvming_shangguan_pianyin(chart, gender=gender),
        rule_caixing_taizhong(chart),
        rule_ri_tong_yueling(chart),
        rule_dangling_jianguansha(chart),
        rule_tu_feng_siji_muzhong(chart),
        rule_jin_zuo_shenyou_jianhuo(chart),
        rule_shui_ju_haizi(chart),
        rule_shenruo_ji_caiguan(chart),
        rule_ri_gan_wuqi_yujie(chart),
        rule_caiguan_yin_po(chart),
        rule_wuxing_shiling_daiyun(chart),
        rule_shenruo_youyin_shawang(chart),
        rule_shangguan_caiyin_juzhang(chart),
        rule_shenwang_caishuai(chart),
        rule_chongfan_guanxing(chart),
        rule_shishen_diejian(chart),
        rule_wanjin_wuhuo_qiangmu_wujin(chart),
        rule_shuiduo_detu_huoyan_fengbo(chart),
        rule_zaqi_caiguan_xingchong(chart),
        rule_guangui_taisheng(chart),
        rule_wangshen_rumu(chart),
        rule_shishang_shenwang_yuku(chart),
        rule_yindduo_xingcai(chart),
        rule_caiwang_yubi(chart),
        rule_yinwang_guanwang(chart),
        rule_heguan(chart),
        rule_shenshuai_yugui(chart),
        rule_shenwang_yixie_shenshuai_xifu(chart),
    ]
