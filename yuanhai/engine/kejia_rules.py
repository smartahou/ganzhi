# -*- coding: utf-8 -*-
"""R33: 赋歌层·科甲歌（子平百章论科甲歌 / 四言独步，YH-040）规则层（实验）。

只据固定 A 本《渊海子平》原文（不引他书补义）；逐条回链固定段落，标注证据层级：
原文＝底本字面；推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气，中余气不计）。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations
from yuanhai.engine import shishen_rules as ss
from yuanhai.engine import xiji_rules as xj

RULES = {
    "R-SS-102": {"paragraph_id": "YH-040-P002", "name": "木生春令逢伤食",
                 "quote": "木生春令逢伤食，甲宿文场义理深。", "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-103": {"paragraph_id": "YH-040-P003", "name": "财印两轻官杀足",
                 "quote": "财印两轻官杀足，甲第连科一举成", "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-104": {"paragraph_id": "YH-040-P004", "name": "金水秋气亲黄榜",
                 "quote": "相涵金水亲黄榜，递互丙丁侍紫宸；金水秋气炎方取，魁星官杀贵分明。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-105": {"paragraph_id": "YH-040-P005", "name": "杀重身轻逢印作魁星",
                 "quote": "杀重身轻休道弱，如逢印綬作魁星", "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-106": {"paragraph_id": "YH-040-P012", "name": "月支年同破刑祖基",
                 "quote": "月支年同，破刑祖基。", "level": "原文（条件操作化为推导）"},
    "R-SS-107": {"paragraph_id": "YH-040-P030", "name": "壬癸生申酉土旺则贵",
                 "quote": "壬癸兼金，生于酉申。土旺則貴，水旺則貧。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-108": {"paragraph_id": "YH-040-P043", "name": "丙丁无根水乡忌救",
                 "quote": "陽火無根，水鄉必忌。陰火無根，水鄉有救。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-109": {"paragraph_id": "YH-040-P046", "name": "女命伤官带财印返成富贵",
                 "quote": "傷官之格，女人最忌。帶才帶印，返成富貴。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-110": {"paragraph_id": "YH-040-P103", "name": "金多无火 / 木重无金",
                 "quote": "金多無火，功名蹭蹬，木重無金，歲月蹉跎。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-111": {"paragraph_id": "YH-040-P112", "name": "三合局全功名自有",
                 "quote": "木全合局，功名自有，金坐三合，富貴無窮。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-112": {"paragraph_id": "YH-040-P047", "name": "食神生旺胜似财官",
                 "quote": "食神生旺，勝似財官。", "level": "原文诗诀（条件操作化为推导）"},
}


def _res(rule_id, status, verdict, detail, checks):
    meta = RULES[rule_id]
    return {"rule_id": rule_id, "name": meta["name"], "paragraph_id": meta["paragraph_id"],
            "quote": meta["quote"], "level": meta["level"], "status": status,
            "verdict": verdict, "detail": detail, "checks": checks}


def _month_branch(chart):
    return chart["pillars"][1]["branch"]


def _elems_list(chart):
    out = [relations.ELEM_OF_GAN[p["stem"]] for p in chart["pillars"]]
    out += [relations.ELEM_OF_GAN[ss._benqi(p["branch"])] for p in chart["pillars"]]
    return out


def _rooted(chart, dm):
    me = relations.ELEM_OF_GAN[dm]
    return any(relations.ELEM_OF_GAN[ss._benqi(b)] == me for b in ss._branches(chart))


def rule_mu_chun_shangshi(chart):
    """R-SS-102 木生春令逢伤食：木日主生于寅卯月且食伤载体>=1。"""
    dm = chart["day_master"]["stem"]
    me = relations.ELEM_OF_GAN[dm]
    mb = _month_branch(chart)
    shi = ss._carriers(chart, dm, ("食神", "伤官"))
    checks = ["日干五行=" + me, "月支=" + mb, "食伤载体柱数={}".format(len(shi))]
    if me != "木":
        return _res("R-SS-102", "not_applicable", "—", "日主非木。", checks)
    if mb not in ("寅", "卯"):
        return _res("R-SS-102", "not_applicable", "—", "月令非春（寅卯）。", checks)
    if shi:
        return _res("R-SS-102", "triggered", "文场义理深（科名候选）",
                    "木生春令而逢伤食，合「木生春令逢伤食，甲宿文场义理深」。", checks)
    return _res("R-SS-102", "not_triggered", "—", "木生春令而未逢伤食。", checks)


def rule_caiyin_liangqing_guansha_zu(chart):
    """R-SS-103 财印两轻官杀足：财载体<=1 且印载体<=1 且官杀载体>=2。"""
    dm = chart["day_master"]["stem"]
    cai = ss._carriers(chart, dm, ("正财", "偏财"))
    yin = ss._carriers(chart, dm, ("正印", "偏印"))
    guan = ss._carriers(chart, dm, ("正官", "偏官"))
    checks = ["财载体={} 印载体={} 官杀载体={}".format(len(cai), len(yin), len(guan))]
    if len(guan) >= 2 and len(cai) <= 1 and len(yin) <= 1:
        return _res("R-SS-103", "triggered", "甲第连科（科名候选）",
                    "财印两轻而官杀足，合「财印两轻官杀足，甲第连科一举成」（天乙贵人查法表未建，未并入）。", checks)
    if len(guan) >= 2:
        return _res("R-SS-103", "not_triggered", "—", "官杀足而财或印不轻（财{}、印{}）。".format(len(cai), len(yin)), checks)
    return _res("R-SS-103", "not_triggered", "—", "官杀不足。", checks)


def rule_jinshui_qiuqi(chart):
    """R-SS-104 金水秋气：干+支本气金水并见且月令在申酉戌。"""
    elems = _elems_list(chart)
    mb = _month_branch(chart)
    checks = ["金={} 水={}".format(elems.count("金"), elems.count("水")), "月支=" + mb]
    if "金" in elems and "水" in elems and mb in ("申", "酉", "戌"):
        return _res("R-SS-104", "triggered", "亲黄榜（科名候选）",
                    "金水并见而月令秋，合「相涵金水亲黄榜…金水秋气炎方取」。", checks)
    return _res("R-SS-104", "not_triggered", "—", "非金水秋气。", checks)


def rule_shazhong_shenqing_fengyin(chart):
    """R-SS-105 杀重身轻逢印：官杀载体>=2 且 G17 弱 且印载体>=1。"""
    dm = chart["day_master"]["stem"]
    guan = ss._carriers(chart, dm, ("正官", "偏官"))
    yin = ss._carriers(chart, dm, ("正印", "偏印"))
    g17 = ss._g17(chart)
    checks = ["官杀载体={} 印载体={} G17={}".format(len(guan), len(yin), g17)]
    if len(guan) < 2:
        return _res("R-SS-105", "not_applicable", "—", "官杀不重（{}柱）。".format(len(guan)), checks)
    if g17 == "弱" and yin:
        return _res("R-SS-105", "triggered", "印綬作魁星（科名候选）",
                    "杀重身轻而逢印，合「杀重身轻休道弱，如逢印綬作魁星」。", checks)
    if g17 == "弱":
        return _res("R-SS-105", "not_triggered", "—", "杀重身轻而无印。", checks)
    return _res("R-SS-105", "not_triggered", "—", "G17 非弱（{}）。".format(g17), checks)


def rule_yue_nian_zhi_tong(chart):
    """R-SS-106 月支年同：月支与年支同字。"""
    b0 = chart["pillars"][0]["branch"]
    b1 = chart["pillars"][1]["branch"]
    checks = ["年支={} 月支={}".format(b0, b1)]
    if b0 == b1:
        return _res("R-SS-106", "triggered", "破刑祖基（原文候选）",
                    "年支月支同为{}，合「月支年同，破刑祖基」。".format(b0), checks)
    return _res("R-SS-106", "not_triggered", "—", "年支月支不同。", checks)


def rule_renkui_sheng_shenyou(chart):
    """R-SS-107 壬癸生申酉：壬癸日主生申酉月；官杀>=2 土旺则贵，比劫>=2 水旺则贫。"""
    dm = chart["day_master"]["stem"]
    mb = _month_branch(chart)
    checks = ["日干=" + dm, "月支=" + mb]
    if dm not in ("壬", "癸") or mb not in ("申", "酉"):
        return _res("R-SS-107", "not_applicable", "—", "非壬癸生申酉。", checks)
    guan = ss._carriers(chart, dm, ("正官", "偏官"))
    bj = ss._bijie_pillars(chart, dm)
    checks += ["官杀载体={} 比劫载体={}".format(len(guan), len(bj))]
    if len(guan) >= 2:
        return _res("R-SS-107", "triggered", "土旺则贵（科名候选）",
                    "壬癸生申酉而官杀（土）载体{}柱，合「土旺则贵」。".format(len(guan)), checks)
    if len(bj) >= 2:
        return _res("R-SS-107", "triggered", "水旺则贫（原文候选）",
                    "壬癸生申酉而比劫载体{}柱，合「水旺则贫」。".format(len(bj)), checks)
    return _res("R-SS-107", "indeterminate", "—", "壬癸生申酉而土水未判旺。", checks)


def rule_bingding_wugen_shuixiang(chart, dayun=None):
    """R-SS-108 丙丁无根水乡忌救：丙/丁日主无本气根，大运支本气为水——丙忌、丁救。"""
    dm = chart["day_master"]["stem"]
    if dm not in ("丙", "丁"):
        return _res("R-SS-108", "not_applicable", "—", "日干非丙/丁。", [])
    if _rooted(chart, dm):
        return _res("R-SS-108", "not_applicable", "—", "日主有本气根，非「无根」。", ["本气根=True"])
    checks = ["日干=" + dm, "本气根=False"]
    if not dayun:
        return _res("R-SS-108", "indeterminate", "—", "丙丁无根；需给定大运以判水乡。", checks)
    be = relations.ELEM_OF_GAN[ss._benqi(dayun[1])]
    checks.append("大运{}支{}本气五行={}".format(dayun, dayun[1], be))
    if be != "水":
        return _res("R-SS-108", "not_triggered", "—", "大运{}非水乡。".format(dayun), checks)
    if dm == "丙":
        return _res("R-SS-108", "triggered", "凶候选（阳火无根，水乡必忌）",
                    "丙火无根而行水乡（{}），合「阳火无根，水乡必忌」。".format(dayun), checks)
    return _res("R-SS-108", "triggered", "有救（阴火无根，水乡有救）",
                "丁火无根而行水乡（{}），合「阴火无根，水乡有救」。".format(dayun), checks)


def rule_nv_shangguan_dai_caiyin(chart, gender="M"):
    """R-SS-109 女命伤官带财印：女命伤官、财、印载体并见。"""
    if gender != "F":
        return _res("R-SS-109", "not_applicable", "—", "非女命，不适用。", ["性别=非女命"])
    dm = chart["day_master"]["stem"]
    shang = ss._carriers(chart, dm, ("伤官",))
    cai = ss._carriers(chart, dm, ("正财", "偏财"))
    yin = ss._carriers(chart, dm, ("正印", "偏印"))
    checks = ["伤官载体={} 财载体={} 印载体={}".format(len(shang), len(cai), len(yin))]
    if not shang:
        return _res("R-SS-109", "not_applicable", "—", "原局无伤官载体。", checks)
    if cai and yin:
        return _res("R-SS-109", "triggered", "返成富贵（原文候选）",
                    "女命伤官带财带印，合「伤官之格，女人最忌。带才带印，返成富贵」（原文两读并列）。", checks)
    return _res("R-SS-109", "not_triggered", "—", "女命伤官而财印未兼备。", checks)


def rule_jinduo_wuhuo_muzhong_wujin(chart):
    """R-SS-110 金多无火 / 木重无金：干+支本气金>=3 且火=0，或木>=3 且金=0。"""
    elems = _elems_list(chart)
    jin, mu, huo = elems.count("金"), elems.count("木"), elems.count("火")
    checks = ["金={} 木={} 火={}".format(jin, mu, huo)]
    if jin >= 3 and huo == 0:
        return _res("R-SS-110", "triggered", "功名蹭蹬（原文候选）",
                    "金多（{}）无火，合「金多无火，功名蹭蹬」。".format(jin), checks)
    if mu >= 3 and jin == 0:
        return _res("R-SS-110", "triggered", "岁月蹉跎（原文候选）",
                    "木重（{}）无金，合「木重无金，岁月蹉跎」。".format(mu), checks)
    return _res("R-SS-110", "not_triggered", "—", "未见金多无火或木重无金。", checks)


def rule_sanhe_juquan(chart):
    """R-SS-111 三合局全：四支全三合（申子辰/亥卯未/寅午戌/巳酉丑）。"""
    branches = ss._branches(chart)
    ju = [t for t, _e in xj.SANHE if all(b in branches for b in t)]
    checks = ["四支=" + "".join(branches), "三合全=" + ("、".join(ju) or "无")]
    if ju:
        return _res("R-SS-111", "triggered", "功名富贵（科名候选）",
                    "支全三合（{}），合「木全合局，功名自有，金坐三合，富贵无穷」。".format("、".join(ju)), checks)
    return _res("R-SS-111", "not_triggered", "—", "四支未全三合。", checks)


def rule_shishen_shengwang_shengcaiguan(chart):
    """R-SS-112 食神生旺胜似财官：食神载体>=2 或月令食神。"""
    dm = chart["day_master"]["stem"]
    shi = ss._carriers(chart, dm, ("食神",))
    mg = ss._month_god(chart, dm)
    checks = ["食神载体={} 月支本气={}".format(len(shi), mg)]
    if len(shi) >= 2 or mg == "食神":
        return _res("R-SS-112", "triggered", "胜似财官（科名候选）",
                    "食神生旺（载体{}柱，月令{}），合「食神生旺，勝似財官」。".format(len(shi), mg), checks)
    return _res("R-SS-112", "not_triggered", "—", "食神不生旺。", checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 11 条科甲歌层规则（R-SS-102..112）。"""
    return [
        rule_mu_chun_shangshi(chart),
        rule_caiyin_liangqing_guansha_zu(chart),
        rule_jinshui_qiuqi(chart),
        rule_shazhong_shenqing_fengyin(chart),
        rule_yue_nian_zhi_tong(chart),
        rule_renkui_sheng_shenyou(chart),
        rule_bingding_wugen_shuixiang(chart, dayun=dayun),
        rule_nv_shangguan_dai_caiyin(chart, gender=gender),
        rule_jinduo_wuhuo_muzhong_wujin(chart),
        rule_sanhe_juquan(chart),
        rule_shishen_shengwang_shengcaiguan(chart),
    ]
