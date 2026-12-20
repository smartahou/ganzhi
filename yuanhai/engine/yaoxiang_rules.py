# -*- coding: utf-8 -*-
"""R37: 赋歌层·妖祥赋 / 络绎赋（YH-029）规则层（实验）。

只据固定 A 本《渊海子平》原文（不引他书补义）；逐条回链固定段落，标注证据层级：
原文＝底本字面；推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气，中余气不计）；
身旺/身弱取 R15 实验层 G17；阳刃/日贵取 R25；禄位取 xj.LU；旬空可检；
特格（飞天禄马/子遥巳/六乙鼠贵/刑合/合禄/倒冲/壬骑龙背）属既有间接官/特格文本机制层，
不在本模块重造；神煞查法表 A 本未载者一律待建模，不补造。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations
from yuanhai.engine import shishen_rules as ss
from yuanhai.engine import xiji_rules as xj
from yuanhai.engine import experimental_r25 as r25
from yuanhai.engine import qunxing_rules as qx
from yuanhai.engine.zalun_rules import GAN_HE, LIUHE

SI_SHENG = ("寅", "申", "巳", "亥")
YIN_STEMS = "乙丁己辛癸"
YIN_BRANCHES = "丑卯巳未酉亥"

RULES = {
    "R-SS-203": {"paragraph_id": "YH-029-P005", "name": "四生支（财官印綬长生）",
                 "quote": "寅申巳亥，乃财官印綬长生。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-204": {"paragraph_id": "YH-029-P006", "name": "四库（禄马印星奇库）",
                 "quote": "辰戌丑未，係禄马印星奇库。",
                 "level": "原文（条件操作化为推导，非吉凶）"},
    "R-SS-205": {"paragraph_id": "YH-029-P028", "name": "阳水逢辰见戊己",
                 "quote": "阳水逢辰见戊己，灾临难避。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-206": {"paragraph_id": "YH-029-P029", "name": "甲见己时（喜财乡）",
                 "quote": "甲见己时，偏财运喜财乡。",
                 "level": "原文（条件操作化为推导；岁运未联判）"},
    "R-SS-207": {"paragraph_id": "YH-029-P030", "name": "丁日辛年（岁财）",
                 "quote": "丁日辛年号岁财，运逢戊贵。",
                 "level": "原文（条件操作化为推导；岁运未联判）"},
    "R-SS-208": {"paragraph_id": "YH-029-P031", "name": "乙逢申位忌刑冲",
                 "quote": "乙逢申位，忌见刑冲。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-209": {"paragraph_id": "YH-029-P035", "name": "官藏杀见有制",
                 "quote": "官藏杀见，有制伏亦自辉煌。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-210": {"paragraph_id": "YH-029-P036", "name": "官见杀藏身弱",
                 "quote": "官见杀藏，身弱后终见波渣。",
                 "level": "原文（条件操作化为推导；身弱取 G17）"},
    "R-SS-211": {"paragraph_id": "YH-029-P042", "name": "五行当令（得时）",
                 "quote": "甲乙之木，最喜春生。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-212": {"paragraph_id": "YH-029-P053", "name": "后杀剋年（父母早丧）",
                 "quote": "后杀剋年，父母早丧。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-213": {"paragraph_id": "YH-029-P054", "name": "前杀剋后（子息必亏）",
                 "quote": "前杀剋后，子息必亏。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-214": {"paragraph_id": "YH-029-P056", "name": "杀临子位（悖逆之儿）",
                 "quote": "杀临子位，必招悖逆之儿。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-215": {"paragraph_id": "YH-029-P057", "name": "禄入妻宫（食妻之禄）",
                 "quote": "禄入妻宫，食妻之禄。",
                 "level": "原文（日支禄位操作化）"},
    "R-SS-216": {"paragraph_id": "YH-029-P058", "name": "印临子位（受子之荣）",
                 "quote": "印临子位，受子之荣。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-217": {"paragraph_id": "YH-029-P059", "name": "枭居子位（破祖之基）",
                 "quote": "梟居子位，破祖之基。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-218": {"paragraph_id": "YH-029-P060", "name": "财官月旺（得父貲财）",
                 "quote": "财官月旺，得父貲财。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-219": {"paragraph_id": "YH-029-P062", "name": "鬼旺身衰",
                 "quote": "最嫌，鬼旺身衰。",
                 "level": "原文（条件操作化为推导；身衰取 G17）"},
    "R-SS-220": {"paragraph_id": "YH-029-P064", "name": "食神暗见（人物丰肥）",
                 "quote": "食神暗见，人物丰肥。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-221": {"paragraph_id": "YH-029-P065", "name": "枭印重生（祖财漂荡）",
                 "quote": "梟印重生，祖财漂荡。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-222": {"paragraph_id": "YH-029-P067", "name": "凶杀合年（防自刃）",
                 "quote": "凶杀合年，防自刃。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-223": {"paragraph_id": "YH-029-P068", "name": "土剋水 / 火锻金",
                 "quote": "土剋水，而成腹脏之疾。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-224": {"paragraph_id": "YH-029-P071", "name": "财旺身衰（因财丧命）",
                 "quote": "财旺身衰，因财丧命。",
                 "level": "原文（条件操作化为推导；身衰取 G17）"},
    "R-SS-225": {"paragraph_id": "YH-029-P072", "name": "财生官 / 财坏印",
                 "quote": "观乎，财生官者，用贿求官；财坏印者，贪财卸职。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-226": {"paragraph_id": "YH-029-P075", "name": "独杀冲破（废閒人）",
                 "quote": "独杀冲破，废閒人。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-227": {"paragraph_id": "YH-029-P076", "name": "诸杀逢刑（凶狠辈）",
                 "quote": "诸杀逢刑，凶狠辈。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-228": {"paragraph_id": "YH-029-P079", "name": "财官印全（富贵双全）",
                 "quote": "财生官，官生印，印生身，富贵双全。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-229": {"paragraph_id": "YH-029-P080", "name": "财杀透干（凶穷两逼）",
                 "quote": "干党财，财党杀，杀攻身，凶穷两逼。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-230": {"paragraph_id": "YH-029-P081", "name": "酉寅 / 丑卯支对",
                 "quote": "酉寅刑害继伤婚。",
                 "level": "原文（支对清单，非吉凶）"},
    "R-SS-231": {"paragraph_id": "YH-029-P086", "name": "禄遭冲破（别土离乡）",
                 "quote": "禄遭冲破，别土离乡。",
                 "level": "原文（日干禄位操作化）"},
    "R-SS-232": {"paragraph_id": "YH-029-P087", "name": "阴阳多寡（阴多/阳盛/纯阳/纯阴）",
                 "quote": "阴多利于女人。",
                 "level": "原文（条件操作化为推导）"},
}


def _res(rule_id, status, verdict, detail, checks):
    meta = RULES[rule_id]
    return {"rule_id": rule_id, "name": meta["name"], "paragraph_id": meta["paragraph_id"],
            "quote": meta["quote"], "level": meta["level"], "status": status,
            "verdict": verdict, "detail": detail, "checks": checks}


def _gz(p):
    return p["stem"] + p["branch"]


def rule_sisheng_zhi(chart):
    """R-SS-203 四生支：支见寅申巳亥。"""
    branches = ss._branches(chart)
    hits = [b for b in branches if b in SI_SHENG]
    checks = ["四生支=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-203", "triggered", "财官印綬长生（原文候选）",
                    "支见{}（四长生），合「寅申巳亥，乃财官印綬长生」。".format("、".join(hits)), checks)
    return _res("R-SS-203", "not_triggered", "—", "支不见寅申巳亥。", checks)


def rule_siku(chart):
    """R-SS-204 四库：支见辰戌丑未。"""
    branches = ss._branches(chart)
    hits = [b for b in branches if b in qx.KU]
    checks = ["四库=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-204", "triggered", "禄马印星奇库（原文候选，非吉凶）",
                    "支见{}（库地），合「辰戌丑未，係禄马印星奇库」。".format("、".join(hits)), checks)
    return _res("R-SS-204", "not_triggered", "—", "支不见辰戌丑未。", checks)


def rule_yangshui_fengchen(chart):
    """R-SS-205 阳水逢辰见戊己：日主壬、支见辰、非日干透戊或己。"""
    dm = chart["day_master"]["stem"]
    branches = ss._branches(chart)
    wuji = [p for p in chart["pillars"] if p["position"] != "日" and p["stem"] in "戊己"]
    checks = ["日主=" + dm, "支见辰=" + str("辰" in branches), "透戊己=" + ("、".join(_gz(p) for p in wuji) or "无")]
    if dm == "壬" and "辰" in branches and wuji:
        return _res("R-SS-205", "triggered", "灾临难避（原文凶候选）",
                    "壬日支见辰而透戊己，合「阳水逢辰见戊己，灾临难避」。", checks)
    return _res("R-SS-205", "not_triggered", "—", "未合「壬日见辰且透戊己」。", checks)


def rule_jiajian_jishi(chart):
    """R-SS-206 甲见己时：日主甲且时干己。"""
    dm = chart["day_master"]["stem"]
    hour_stem = chart["pillars"][3]["stem"]
    checks = ["日主=" + dm, "时干=" + hour_stem]
    if dm == "甲" and hour_stem == "己":
        return _res("R-SS-206", "triggered", "财喜财乡（原文候选，岁运未联判）",
                    "甲日己时，合「甲见己时，偏财运喜财乡」。", checks)
    return _res("R-SS-206", "not_triggered", "—", "非「甲日己时」。", checks)


def rule_dingri_xinnian(chart):
    """R-SS-207 丁日辛年：日主丁且年干辛。"""
    dm = chart["day_master"]["stem"]
    year_stem = chart["pillars"][0]["stem"]
    checks = ["日主=" + dm, "年干=" + year_stem]
    if dm == "丁" and year_stem == "辛":
        return _res("R-SS-207", "triggered", "岁财（原文候选，岁运未联判）",
                    "丁日辛年，合「丁日辛年号岁财」。", checks)
    return _res("R-SS-207", "not_triggered", "—", "非「丁日辛年」。", checks)


def rule_yi_feng_shen_jixing(chart):
    """R-SS-208 乙逢申位忌刑冲：日主乙、支见申且申被刑/冲。"""
    dm = chart["day_master"]["stem"]
    branches = ss._branches(chart)
    hits = []
    if dm == "乙" and "申" in branches:
        for i, b in enumerate(branches):
            if b == "申":
                continue
            if xj._clash("申", b):
                hits.append("申被{}冲".format(b))
            if xj._xing("申", b):
                hits.append("申与{}刑".format(b))
    checks = ["日主=" + dm, "支见申=" + str("申" in branches), "刑冲=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-208", "triggered", "忌见刑冲（原文凶候选）",
                    "乙日支见申而申被刑冲（{}），合「乙逢申位，忌见刑冲」。".format("、".join(hits)), checks)
    return _res("R-SS-208", "not_triggered", "—", "非乙日见申，或申未受刑冲。", checks)


def rule_guan_cang_sha_jian_youzhi(chart):
    """R-SS-209 官藏杀见有制：正官藏支不透、七杀透干、食伤载体>=1。"""
    dm = chart["day_master"]["stem"]
    guan = ss._carriers(chart, dm, qx.GUAN)
    guan_tou = qx._tou_gan(chart, dm, qx.GUAN)
    sha_tou = qx._tou_gan(chart, dm, qx.SHA)
    zhi = ss._carriers(chart, dm, qx.SHISHANG)
    checks = ["正官={} 官透={} 杀透={} 食伤={}".format(len(guan), len(guan_tou), len(sha_tou), len(zhi))]
    if guan and not guan_tou and sha_tou and zhi:
        return _res("R-SS-209", "triggered", "辉煌（原文候选）",
                    "官藏而杀见（{}）且有制伏（食伤{}柱），合「官藏杀见，有制伏亦自辉煌」。".format(
                        "、".join(p["stem"] for p in sha_tou), len(zhi)), checks)
    return _res("R-SS-209", "not_triggered", "—", "未合「官藏杀见有制」。", checks)


def rule_guan_jian_sha_cang_shenruo(chart):
    """R-SS-210 官见杀藏身弱：正官透干、七杀藏支不透、G17 弱。"""
    dm = chart["day_master"]["stem"]
    guan_tou = qx._tou_gan(chart, dm, qx.GUAN)
    sha = ss._carriers(chart, dm, qx.SHA)
    sha_tou = qx._tou_gan(chart, dm, qx.SHA)
    g17 = ss._g17(chart)
    checks = ["官透={} 七杀={} 杀透={} G17={}".format(len(guan_tou), len(sha), len(sha_tou), g17)]
    if not (guan_tou and sha and not sha_tou):
        return _res("R-SS-210", "not_triggered", "—", "非「官见杀藏」。", checks)
    if g17 == "欠定":
        return _res("R-SS-210", "indeterminate", "—", "官见杀藏而 G17 欠定。", checks)
    if g17 == "弱":
        return _res("R-SS-210", "triggered", "后终见波渣（原文凶候选）",
                    "官透杀藏而日主弱，合「官见杀藏，身弱后终见波渣」。", checks)
    return _res("R-SS-210", "not_triggered", "—", "官见杀藏而身不弱（G17={}）。".format(g17), checks)


def rule_wuxing_dangling(chart):
    """R-SS-211 五行当令：日主五行得月令季节（春木/夏火/秋金/冬水/四季土）。"""
    dm = chart["day_master"]["stem"]
    me = relations.ELEM_OF_GAN[dm]
    mb = chart["pillars"][1]["branch"]
    season = {"木": ("寅", "卯", "辰"), "火": ("巳", "午", "未"), "金": ("申", "酉", "戌"),
              "水": ("亥", "子", "丑"), "土": ("辰", "戌", "丑", "未")}
    checks = ["日主五行={} 月支={}".format(me, mb)]
    if mb in season[me]:
        return _res("R-SS-211", "triggered", "得时（原文候选）",
                    "日主{}而月支{}当令，合「{}最喜{}生」。".format(me, mb, dm, mb), checks)
    return _res("R-SS-211", "not_triggered", "—", "日主五行不得月令。", checks)


def rule_housha_keynian(chart):
    """R-SS-212 后杀剋年：月/时透七杀且七杀五行剋年干五行。"""
    dm = chart["day_master"]["stem"]
    year_stem = chart["pillars"][0]["stem"]
    ye = relations.ELEM_OF_GAN[year_stem]
    hits = []
    for p in chart["pillars"][1:]:
        if p["position"] == "日":
            continue
        if ss._god(dm, p["stem"]) == "偏官" and relations.KE[relations.ELEM_OF_GAN[p["stem"]]] == ye:
            hits.append("{}干{}(七杀)剋年干{}".format(p["position"], p["stem"], year_stem))
    checks = ["年干={} 后杀剋年={}".format(year_stem, "、".join(hits) or "无")]
    if hits:
        return _res("R-SS-212", "triggered", "父母早丧（原文凶候选）",
                    "{}，合「后杀剋年，父母早丧」。".format("；".join(hits)), checks)
    return _res("R-SS-212", "not_triggered", "—", "无后柱七杀剋年干。", checks)


def rule_qiansha_kehou(chart):
    """R-SS-213 前杀剋后：年/月透七杀且七杀五行剋时干五行。"""
    dm = chart["day_master"]["stem"]
    hour_stem = chart["pillars"][3]["stem"]
    he = relations.ELEM_OF_GAN[hour_stem]
    hits = []
    for p in chart["pillars"][:2]:
        if ss._god(dm, p["stem"]) == "偏官" and relations.KE[relations.ELEM_OF_GAN[p["stem"]]] == he:
            hits.append("{}干{}(七杀)剋时干{}".format(p["position"], p["stem"], hour_stem))
    checks = ["时干={} 前杀剋后={}".format(hour_stem, "、".join(hits) or "无")]
    if hits:
        return _res("R-SS-213", "triggered", "子息必亏（原文凶候选）",
                    "{}，合「前杀剋后，子息必亏」。".format("；".join(hits)), checks)
    return _res("R-SS-213", "not_triggered", "—", "无前柱七杀剋时干。", checks)


def rule_sha_lin_ziwei(chart):
    """R-SS-214 杀临子位：时柱干或支本气为七杀。"""
    dm = chart["day_master"]["stem"]
    hour = chart["pillars"][3]
    sg = ss._god(dm, hour["stem"])
    bg = ss._god(dm, ss._benqi(hour["branch"]))
    checks = ["时干十神={} 时支本气十神={}".format(sg, bg)]
    if "偏官" in (sg, bg):
        return _res("R-SS-214", "triggered", "悖逆之儿（原文候选）",
                    "时柱见七杀（干{}、支本气{}），合「杀临子位，必招悖逆之儿」。".format(sg, bg), checks)
    return _res("R-SS-214", "not_triggered", "—", "时柱不见七杀。", checks)


def rule_lu_ru_qigong(chart):
    """R-SS-215 禄入妻宫：日支为日干禄位。"""
    dm = chart["day_master"]["stem"]
    lu = xj.LU[dm]
    day_b = chart["pillars"][2]["branch"]
    checks = ["日干禄位={} 日支={}".format(lu, day_b)]
    if day_b == lu:
        return _res("R-SS-215", "triggered", "食妻之禄（原文候选）",
                    "日支{}为日干{}禄位，合「禄入妻宫，食妻之禄」。".format(day_b, dm), checks)
    return _res("R-SS-215", "not_triggered", "—", "日支非日干禄位。", checks)


def rule_yin_lin_ziwei(chart):
    """R-SS-216 印临子位：时柱干或支本气为印。"""
    dm = chart["day_master"]["stem"]
    hour = chart["pillars"][3]
    sg = ss._god(dm, hour["stem"])
    bg = ss._god(dm, ss._benqi(hour["branch"]))
    checks = ["时干十神={} 时支本气十神={}".format(sg, bg)]
    if sg in qx.YIN or bg in qx.YIN:
        return _res("R-SS-216", "triggered", "受子之荣（原文候选）",
                    "时柱见印（干{}、支本气{}），合「印临子位，受子之荣」。".format(sg, bg), checks)
    return _res("R-SS-216", "not_triggered", "—", "时柱不见印。", checks)


def rule_xiao_ju_ziwei(chart):
    """R-SS-217 枭居子位：时柱干或支本气为偏印。"""
    dm = chart["day_master"]["stem"]
    hour = chart["pillars"][3]
    sg = ss._god(dm, hour["stem"])
    bg = ss._god(dm, ss._benqi(hour["branch"]))
    checks = ["时干十神={} 时支本气十神={}".format(sg, bg)]
    if "偏印" in (sg, bg):
        return _res("R-SS-217", "triggered", "破祖之基（原文凶候选）",
                    "时柱见枭神（干{}、支本气{}），合「梟居子位，破祖之基」。".format(sg, bg), checks)
    return _res("R-SS-217", "not_triggered", "—", "时柱不见枭神。", checks)


def rule_caiguan_yuewang(chart):
    """R-SS-218 财官月旺：月支本气为财或正官。"""
    dm = chart["day_master"]["stem"]
    mg = ss._month_god(chart, dm)
    checks = ["月支本气=" + mg]
    if mg in ("正财", "偏财", "正官"):
        return _res("R-SS-218", "triggered", "得父貲财（原文候选）",
                    "月令本气为{}，合「财官月旺，得父貲财」。".format(mg), checks)
    return _res("R-SS-218", "not_triggered", "—", "月令本气非财官。", checks)


def rule_guiwang_shenshuai(chart):
    """R-SS-219 鬼旺身衰：七杀载体>=2 且 G17 弱。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, qx.SHA)
    g17 = ss._g17(chart)
    checks = ["七杀={} G17={}".format(len(sha), g17)]
    if len(sha) < 2:
        return _res("R-SS-219", "not_triggered", "—", "七杀不旺（{}柱）。".format(len(sha)), checks)
    if g17 == "欠定":
        return _res("R-SS-219", "indeterminate", "—", "七杀旺而 G17 欠定。", checks)
    if g17 == "弱":
        return _res("R-SS-219", "triggered", "鬼旺身衰（原文凶候选）",
                    "七杀{}柱而日主弱，合「最嫌，鬼旺身衰」。".format(len(sha)), checks)
    return _res("R-SS-219", "not_triggered", "—", "七杀旺而身不衰（G17={}）。".format(g17), checks)


def rule_shishen_anjian(chart):
    """R-SS-220 食神暗见：食神载体>=1 且食神不透干。"""
    dm = chart["day_master"]["stem"]
    shi = ss._carriers(chart, dm, qx.SHI)
    shi_tou = qx._tou_gan(chart, dm, qx.SHI)
    checks = ["食神={} 食神透干={}".format(len(shi), len(shi_tou))]
    if shi and not shi_tou:
        return _res("R-SS-220", "triggered", "人物丰肥（原文候选）",
                    "食神{}柱藏支不透，合「食神暗见，人物丰肥」。".format(len(shi)), checks)
    return _res("R-SS-220", "not_triggered", "—", "无食神或食神透干。", checks)


def rule_xiaoyin_chongsheng(chart):
    """R-SS-221 枭印重生：偏印载体>=2。"""
    dm = chart["day_master"]["stem"]
    xiao = ss._carriers(chart, dm, qx.XIAO)
    checks = ["枭神（偏印）={}".format(len(xiao))]
    if len(xiao) >= 2:
        return _res("R-SS-221", "triggered", "祖财漂荡（原文凶候选）",
                    "枭印{}柱重生，合「梟印重生，祖财漂荡」。".format(len(xiao)), checks)
    return _res("R-SS-221", "not_triggered", "—", "枭印不足两柱。", checks)


def rule_xiongsha_henian(chart):
    """R-SS-222 凶杀合年：七杀透干与年干五合，或七杀支与年支六合。"""
    dm = chart["day_master"]["stem"]
    year = chart["pillars"][0]
    hits = []
    for p in chart["pillars"][1:]:
        if p["position"] != "日" and ss._god(dm, p["stem"]) == "偏官" and GAN_HE.get(p["stem"]) == year["stem"]:
            hits.append("{}干{}(七杀)合年干{}".format(p["position"], p["stem"], year["stem"]))
        if ss._god(dm, ss._benqi(p["branch"])) == "偏官" and LIUHE.get(p["branch"]) == year["branch"]:
            hits.append("{}支{}(七杀)合年支{}".format(p["position"], p["branch"], year["branch"]))
    checks = ["年柱={} 合年={}".format(_gz(year), "、".join(hits) or "无")]
    if hits:
        return _res("R-SS-222", "triggered", "防自刃（原文凶候选）",
                    "{}，合「凶杀合年，防自刃」。".format("；".join(hits)), checks)
    return _res("R-SS-222", "not_triggered", "—", "七杀未合年柱。", checks)


def rule_tuke_shui_huoduan_jin(chart):
    """R-SS-223 土剋水 / 火锻金：土>=2且水>=1；火>=2且金>=1。"""
    tu = qx._elem_hits(chart, "土")
    shui = qx._elem_hits(chart, "水")
    huo = qx._elem_hits(chart, "火")
    jin = qx._elem_hits(chart, "金")
    hits = []
    if len(tu) >= 2 and shui:
        hits.append("土{}见剋水{}见→腹脏之疾".format(len(tu), len(shui)))
    if len(huo) >= 2 and jin:
        hits.append("火{}见锻金{}见→癆瘵之灾".format(len(huo), len(jin)))
    checks = ["土={} 水={} 火={} 金={}".format(len(tu), len(shui), len(huo), len(jin))]
    if hits:
        return _res("R-SS-223", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「土剋水，而成腹脏之疾」「火锻金，以患癆瘵之灾」。", checks)
    return _res("R-SS-223", "not_triggered", "—", "未合土剋水或火锻金。", checks)


def rule_caiwang_shenshuai(chart):
    """R-SS-224 财旺身衰：财载体>=2 且 G17 弱。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    g17 = ss._g17(chart)
    checks = ["财={} G17={}".format(len(cai), g17)]
    if len(cai) < 2:
        return _res("R-SS-224", "not_triggered", "—", "财不旺（{}柱）。".format(len(cai)), checks)
    if g17 == "欠定":
        return _res("R-SS-224", "indeterminate", "—", "财旺而 G17 欠定。", checks)
    if g17 == "弱":
        return _res("R-SS-224", "triggered", "因财丧命（原文凶候选）",
                    "财{}柱而日主弱，合「财旺身衰，因财丧命」。".format(len(cai)), checks)
    return _res("R-SS-224", "not_triggered", "—", "财旺而身不衰（G17={}）。".format(g17), checks)


def rule_caisheng_guan_caihuai_yin(chart):
    """R-SS-225 财生官 / 财坏印：财>=1且官杀>=1；财>=1且印>=1。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    guan = qx._guansha(chart, dm)
    yin = qx._yin(chart, dm)
    hits = []
    if cai and guan:
        hits.append("财{}柱生官杀{}柱→用贿求官".format(len(cai), len(guan)))
    if cai and yin:
        hits.append("财{}柱坏印{}柱→贪财卸职".format(len(cai), len(yin)))
    checks = ["财={} 官杀={} 印={}".format(len(cai), len(guan), len(yin))]
    if hits:
        return _res("R-SS-225", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「财生官者，用贿求官；财坏印者，贪财卸职」。", checks)
    return _res("R-SS-225", "not_triggered", "—", "财未与官或印并见。", checks)


def rule_dusha_chongpo(chart):
    """R-SS-226 独杀冲破：七杀载体恰一柱且其支被刑/冲。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, qx.SHA)
    checks = ["七杀={}".format(len(sha))]
    if not sha:
        return _res("R-SS-226", "not_applicable", "—", "原局无七杀。", checks)
    if len(sha) != 1:
        return _res("R-SS-226", "not_triggered", "—", "七杀{}柱，非独杀。".format(len(sha)), checks)
    idx = sha[0]
    sb = chart["pillars"][idx]["branch"]
    hits = []
    for j, q in enumerate(chart["pillars"]):
        if j == idx:
            continue
        if xj._clash(sb, q["branch"]):
            hits.append("杀支{}被{}支{}冲".format(sb, q["position"], q["branch"]))
        if xj._xing(sb, q["branch"]):
            hits.append("杀支{}与{}支{}刑".format(sb, q["position"], q["branch"]))
    checks.append("杀支=" + sb)
    checks.append("冲破=" + ("、".join(hits) or "无"))
    if hits:
        return _res("R-SS-226", "triggered", "废閒人（原文凶候选）",
                    "独杀而{}，合「独杀冲破，废閒人」。".format("；".join(hits)), checks)
    return _res("R-SS-226", "not_triggered", "—", "独杀未被冲破。", checks)


def rule_zhusha_fengxing(chart):
    """R-SS-227 诸杀逢刑：七杀载体>=1 且支有相刑对。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, qx.SHA)
    xing = qx._branch_pairs(chart, "xing")
    checks = ["七杀={} 刑对={}".format(len(sha), "、".join(xing) or "无")]
    if sha and xing:
        return _res("R-SS-227", "triggered", "凶狠辈（原文凶候选）",
                    "七杀{}柱而支刑（{}），合「诸杀逢刑，凶狠辈」。".format(len(sha), "、".join(xing)), checks)
    return _res("R-SS-227", "not_triggered", "—", "无七杀或无刑。", checks)


def rule_caiguan_yin_quan(chart):
    """R-SS-228 财官印全：财、官杀、印载体各>=1。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    guan = qx._guansha(chart, dm)
    yin = qx._yin(chart, dm)
    checks = ["财={} 官杀={} 印={}".format(len(cai), len(guan), len(yin))]
    if cai and guan and yin:
        return _res("R-SS-228", "triggered", "富贵双全（原文候选）",
                    "财{}柱、官杀{}柱、印{}柱，合「财生官，官生印，印生身，富贵双全」。".format(
                        len(cai), len(guan), len(yin)), checks)
    return _res("R-SS-228", "not_triggered", "—", "财官印未全。", checks)


def rule_caisha_tougan(chart):
    """R-SS-229 财杀透干：财透干>=1 且七杀透干>=1。"""
    dm = chart["day_master"]["stem"]
    cai_tou = qx._tou_gan(chart, dm, qx.CAI)
    sha_tou = qx._tou_gan(chart, dm, qx.SHA)
    checks = ["财透干={} 七杀透干={}".format(len(cai_tou), len(sha_tou))]
    if cai_tou and sha_tou:
        return _res("R-SS-229", "triggered", "凶穷两逼（原文凶候选）",
                    "财透（{}）而杀透（{}），合「干党财，财党杀，杀攻身，凶穷两逼」。".format(
                        "、".join(p["stem"] for p in cai_tou), "、".join(p["stem"] for p in sha_tou)), checks)
    return _res("R-SS-229", "not_triggered", "—", "财杀未同透干。", checks)


def rule_youyin_choumao_zhi_dui(chart):
    """R-SS-230 酉寅 / 丑卯支对：支见酉与寅→伤婚；丑与卯→性急。"""
    branches = ss._branches(chart)
    hits = []
    if "酉" in branches and "寅" in branches:
        hits.append("酉寅→继伤婚")
    if "丑" in branches and "卯" in branches:
        hits.append("丑卯→多性急")
    checks = ["支=" + "、".join(branches)]
    if hits:
        return _res("R-SS-230", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「酉寅刑害继伤婚」「丑卯风雷多性急」。", checks)
    return _res("R-SS-230", "not_triggered", "—", "支未并见酉寅或丑卯。", checks)


def rule_lu_zao_chongpo(chart):
    """R-SS-231 禄遭冲破：支见日干禄位且禄支被冲或刑。"""
    dm = chart["day_master"]["stem"]
    lu = xj.LU[dm]
    branches = ss._branches(chart)
    hits = []
    if lu in branches:
        for i, b in enumerate(branches):
            if b == lu:
                continue
            if xj._clash(lu, b):
                hits.append("禄支{}被{}冲".format(lu, b))
            if xj._xing(lu, b):
                hits.append("禄支{}与{}刑".format(lu, b))
    checks = ["日干禄位={} 支见禄={} 冲破={}".format(lu, lu in branches, "、".join(hits) or "无")]
    if hits:
        return _res("R-SS-231", "triggered", "别土离乡（原文候选）",
                    "{}，合「禄遭冲破，别土离乡」。".format("；".join(hits)), checks)
    return _res("R-SS-231", "not_triggered", "—", "支不见禄或禄未受冲破。", checks)


def rule_yinyang_duogua(chart):
    """R-SS-232 阴阳多寡：八字干支阴阳计数（阴>阳 / 阳>阴 / 纯阳 / 纯阴）。"""
    stems = ss._stems(chart)
    branches = ss._branches(chart)
    yin = sum(1 for s in stems if s in YIN_STEMS) + sum(1 for b in branches if b in YIN_BRANCHES)
    yang = 8 - yin
    checks = ["阴={} 阳={}".format(yin, yang)]
    if yin == 8:
        return _res("R-SS-232", "triggered", "纯阴：女当寡困（原文凶候选）",
                    "八字纯阴，合「纯阴，则女当寡困」。", checks)
    if yang == 8:
        return _res("R-SS-232", "triggered", "纯阳：男必孤寒（原文凶候选）",
                    "八字纯阳，合「纯阳，则男必孤寒」。", checks)
    if yin > yang:
        return _res("R-SS-232", "triggered", "阴多/阴盛于阳：利女、主女兴家（原文候选）",
                    "阴{}而阳{}，合「阴多利于女人」「阴盛于阳，主女兴家」。".format(yin, yang), checks)
    if yang > yin:
        return _res("R-SS-232", "triggered", "阳盛/阳胜于阴：宜男、男当建府（原文候选）",
                    "阳{}而阴{}，合「阳盛宜于男子」「阳胜于阴，男当建府」。".format(yang, yin), checks)
    return _res("R-SS-232", "not_triggered", "—", "阴阳各半（4/4）。", checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 30 条妖祥赋/络绎赋层规则（R-SS-203..232）。"""
    return [
        rule_sisheng_zhi(chart),
        rule_siku(chart),
        rule_yangshui_fengchen(chart),
        rule_jiajian_jishi(chart),
        rule_dingri_xinnian(chart),
        rule_yi_feng_shen_jixing(chart),
        rule_guan_cang_sha_jian_youzhi(chart),
        rule_guan_jian_sha_cang_shenruo(chart),
        rule_wuxing_dangling(chart),
        rule_housha_keynian(chart),
        rule_qiansha_kehou(chart),
        rule_sha_lin_ziwei(chart),
        rule_lu_ru_qigong(chart),
        rule_yin_lin_ziwei(chart),
        rule_xiao_ju_ziwei(chart),
        rule_caiguan_yuewang(chart),
        rule_guiwang_shenshuai(chart),
        rule_shishen_anjian(chart),
        rule_xiaoyin_chongsheng(chart),
        rule_xiongsha_henian(chart),
        rule_tuke_shui_huoduan_jin(chart),
        rule_caiwang_shenshuai(chart),
        rule_caisheng_guan_caihuai_yin(chart),
        rule_dusha_chongpo(chart),
        rule_zhusha_fengxing(chart),
        rule_caiguan_yin_quan(chart),
        rule_caisha_tougan(chart),
        rule_youyin_choumao_zhi_dui(chart),
        rule_lu_zao_chongpo(chart),
        rule_yinyang_duogua(chart),
    ]
