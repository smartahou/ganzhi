# -*- coding: utf-8 -*-
"""R35: 论说层·群兴论（YH-026，含宝法第一/第二、寸金搜髓论）规则层（实验）。

只据固定 A 本《渊海子平》原文（不引他书补义）；逐条回链固定段落，标注证据层级：
原文＝底本字面；推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气，中余气不计）；
身旺/身弱取 R15 实验层 G17（已见开发，非严格引擎）；神煞仅用 R25 已建模之阳刃/日刃。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations
from yuanhai.engine import shishen_rules as ss
from yuanhai.engine import xiji_rules as xj
from yuanhai.engine import experimental_r25 as r25

GOODS = ("正财", "偏财", "正官", "偏官", "正印", "偏印", "食神")
CAI = ("正财", "偏财")
GUAN = ("正官",)
SHA = ("偏官",)
GUANSHA = ("正官", "偏官")
YIN = ("正印", "偏印")
SHISHANG = ("食神", "伤官")
SHANG = ("伤官",)
SHI = ("食神",)
XIAO = ("偏印",)
KU = ("辰", "戌", "丑", "未")
XIA_MONTH = ("巳", "午", "未")
DONG_MONTH = ("亥", "子", "丑")
NAN_MONTH = ("巳", "午", "未")
BEI_MONTH = ("亥", "子", "丑")
DONG_FANG = ("寅", "卯", "辰")
XI_FANG = ("申", "酉", "戌")

# 寸金搜髓论 日柱吉日（P071–P076）
JI_DAYS = {
    "乙巳": "YH-026-P071", "戊辰": "YH-026-P071", "庚午": "YH-026-P071", "辛未": "YH-026-P071",
    "丙子": "YH-026-P072", "丁丑": "YH-026-P072", "戊寅": "YH-026-P072", "己卯": "YH-026-P072",
    "辛巳": "YH-026-P073", "壬午": "YH-026-P073", "甲申": "YH-026-P073", "乙酉": "YH-026-P073",
    "丁亥": "YH-026-P074", "戊子": "YH-026-P074", "庚寅": "YH-026-P074",
    "辛卯": "YH-026-P075", "丙申": "YH-026-P075", "丁酉": "YH-026-P075",
    "己亥": "YH-026-P076", "庚戌": "YH-026-P076", "丙辰": "YH-026-P076", "壬戌": "YH-026-P076",
}
XIONG_DAYS = {
    "甲子": ("虚名虚利任飘蓬", "YH-026-P077"), "丙寅": ("虚名虚利任飘蓬", "YH-026-P077"),
    "丁卯": ("虚名虚利任飘蓬", "YH-026-P077"), "己巳": ("虚名虚利任飘蓬", "YH-026-P077"),
    "壬辰": ("虚名虚利任飘蓬", "YH-026-P077"), "癸巳": ("虚名虚利任飘蓬", "YH-026-P077"),
    "乙亥": ("财官并无有，妻宫子女带虚花", "YH-026-P078"),
    "庚申": ("财官并无有/月令更旺成祸害", "YH-026-P078"),
    "甲午": ("女剋丈夫男剋子", "YH-026-P079"), "戊戌": ("女剋丈夫男剋子", "YH-026-P079"),
    "庚子": ("女剋丈夫男剋子", "YH-026-P079"),
    "乙巳": ("重重壬子主孤穷", "YH-026-P080"), "丙午": ("重重壬子主孤穷", "YH-026-P080"),
    "丁未": ("重重壬子主孤穷", "YH-026-P080"),
    "甲寅": ("支干同类子不足", "YH-026-P081"), "乙卯": ("支干同类子不足", "YH-026-P081"),
    "戊午": ("支干同类子不足", "YH-026-P081"),
    "己未": ("月令更旺成祸害", "YH-026-P082"), "癸亥": ("月令更旺成祸害", "YH-026-P082"),
}

RULES = {
    "R-SS-130": {"paragraph_id": "YH-026-P001", "name": "当兴（身主专旺用神得令无冲）",
                 "quote": "俱各带禄权得令，不偏不杂；又无刑冲伤损剋害",
                 "level": "原文（条件操作化为推导；身旺取 G17）"},
    "R-SS-131": {"paragraph_id": "YH-026-P002", "name": "崛起（日主未旺用神得位待运扶）",
                 "quote": "盖因柱中日主生气未旺，所用贵神，悉皆得位而成旺，又且合格",
                 "level": "原文（条件操作化为推导；身弱取 G17）"},
    "R-SS-132": {"paragraph_id": "YH-026-P004", "name": "聚兴（杀纯无制待运制伏）",
                 "quote": "又有日主强，则四柱五行，杀纯不杂，身杀俱旺；则根本元无制伏，富贵不成，惟待运来制伏，杀神则化为权",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-133": {"paragraph_id": "YH-026-P005", "name": "停均富贵（日主用神俱旺）",
                 "quote": "又要四柱中，日主健旺，用神亦旺，各相停均，为富屋朱门，贵命之贤子也。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-134": {"paragraph_id": "YH-026-P006", "name": "中兴 / 末兴（比劫争旺财官轻少）",
                 "quote": "又有人生五行身旺，阳刃比肩，俱各争旺，惟有财官格神等物，虚浮轻少，无力成功名矣",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-135": {"paragraph_id": "YH-026-P009", "name": "纯杀无制逢财党杀 / 杀刃并见",
                 "quote": "夫人生柱中有纯杀为用也，杀神无制，则为白屋穷途之人",
                 "level": "原文（条件操作化为推导；阳刃取 R25）"},
    "R-SS-136": {"paragraph_id": "YH-026-P010", "name": "官化为鬼（月令正官见七杀）",
                 "quote": "后遇杀神旺乡，杀神禄位，岁杀併临，官化为鬼，丧身必矣。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-137": {"paragraph_id": "YH-026-P010", "name": "官禄逢伤（月令正官见伤官无印）",
                 "quote": "不行杀运、或逢伤官运，又无印綬制之，伤官得地，禄遭伤损，丧妻剋子，剥职生灾",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-138": {"paragraph_id": "YH-026-P011", "name": "财旺少贵 / 财逢阳刃",
                 "quote": "财神当道，隐隐兴隆，积财聚宝，但少贵矣！",
                 "level": "原文（条件操作化为推导；阳刃取 R25）"},
    "R-SS-139": {"paragraph_id": "YH-026-P017", "name": "六格配神观察（逢官看财等）",
                 "quote": "其法曰：『逢官看财，逢杀看印，逢印看官』",
                 "level": "原文（取格配神清单，非吉凶）"},
    "R-SS-140": {"paragraph_id": "YH-026-P022", "name": "月令正官逢财",
                 "quote": "月令通官，柱中遇财，财生官妙矣！乃富贵之格。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-141": {"paragraph_id": "YH-026-P023", "name": "财旺兴发",
                 "quote": "柱中见财，要人财旺，至兴发福矣！",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-142": {"paragraph_id": "YH-026-P024", "name": "财生杀旺贫贱",
                 "quote": "但见一杀，则以杀为重，不可又行财旺之乡；乃财生杀旺，当作贫贱之格。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-143": {"paragraph_id": "YH-026-P028", "name": "身旺财官多富贵",
                 "quote": "四柱专论其财官，身旺财官多富贵。",
                 "level": "原文诗诀（条件操作化为推导；身旺取 G17）"},
    "R-SS-144": {"paragraph_id": "YH-026-P029", "name": "身旺财官损",
                 "quote": "若还身旺财官损，只是朝求暮讨儿。",
                 "level": "原文诗诀（条件操作化为推导；身旺取 G17）"},
    "R-SS-145": {"paragraph_id": "YH-026-P033", "name": "日坐财官月令相逢",
                 "quote": "日主坐下有财官，月令相逢贵不难。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-146": {"paragraph_id": "YH-026-P035", "name": "身旺无依",
                 "quote": "身旺无依更迁祖，不迁居死在外地。",
                 "level": "原文诗诀（条件操作化为推导；身旺取 G17）"},
    "R-SS-147": {"paragraph_id": "YH-026-P037", "name": "身旺印旺破财不聚",
                 "quote": "身旺印旺，破财不聚",
                 "level": "原文（条件操作化为推导；身旺取 G17）"},
    "R-SS-148": {"paragraph_id": "YH-026-P038", "name": "官露清高 / 财藏丰厚",
                 "quote": "官喜露，露则清高。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-149": {"paragraph_id": "YH-026-P040", "name": "杀藏官露",
                 "quote": "杀藏官露，恶隐善扬；人生遇此，名振乡邦。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-150": {"paragraph_id": "YH-026-P041", "name": "官杀重身强制伏",
                 "quote": "官杀太重身更强，一逢制伏作贤良。",
                 "level": "原文诗诀（条件操作化为推导；身强取 G17）"},
    "R-SS-151": {"paragraph_id": "YH-026-P042", "name": "杀官拱印",
                 "quote": "杀官拱印贵非轻，烜赫威扬定振名。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-152": {"paragraph_id": "YH-026-P043", "name": "冬夏调候（夏得水济 / 冬得火扶）",
                 "quote": "身居九夏火土多，相逢水济贵中和",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-153": {"paragraph_id": "YH-026-P045", "name": "火炎待水 / 水旺待火",
                 "quote": "火势炎炎如无水，运行水乡亦是美。",
                 "level": "原文诗诀（原局条件操作化；岁运未联判）"},
    "R-SS-154": {"paragraph_id": "YH-026-P047", "name": "四方法运（南方火炎利北方水运等）",
                 "quote": "南方火炎，利入北方水运。",
                 "level": "原文诗诀（原局条件操作化；岁运未联判）"},
    "R-SS-155": {"paragraph_id": "YH-026-P054", "name": "三丘重见（辰戌丑未多）",
                 "quote": "三丘五行，辰戌丑未；若是重见，骨肉刑悲、父母不足、兄弟异离、亲戚情疏，更亏妻子。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-156": {"paragraph_id": "YH-026-P055", "name": "冲破提纲",
                 "quote": "冲破提纲，多亏父母，或是刑、或是离异。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-157": {"paragraph_id": "YH-026-P058", "name": "财星入库（主聚财 / 妻慳吝）",
                 "quote": "财星入库主聚财。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-158": {"paragraph_id": "YH-026-P061", "name": "官杀重不带财",
                 "quote": "官杀重重不带财，妻能内助不和谐；公姑不敬妻无礼，夺却夫权命所排。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-159": {"paragraph_id": "YH-026-P062", "name": "官星长生在时（子息）",
                 "quote": "官星若也逢生旺，更得长生旺在时；子息聪明多俊秀，儿孙个个著緋衣。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-160": {"paragraph_id": "YH-026-P063", "name": "比劫伤官旺",
                 "quote": "比劫伤官旺，伤妻更损儿；养子多不肖，乞养总非宜。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-161": {"paragraph_id": "YH-026-P064", "name": "日主七杀带枭神",
                 "quote": "日主七杀带梟神，妻主虚胎小产多，血气不调成血疾；更看行运又何如。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-162": {"paragraph_id": "YH-026-P065", "name": "男子枭食重重",
                 "quote": "男子梟食重重见，身弱多因癆病随。",
                 "level": "原文诗诀（男命口径，条件操作化）"},
    "R-SS-163": {"paragraph_id": "YH-026-P066", "name": "女人枭食",
                 "quote": "女人梟食非为吉，产难惊人病亦危。",
                 "level": "原文诗诀（女命口径，条件操作化）"},
    "R-SS-164": {"paragraph_id": "YH-026-P067", "name": "女命官旺财旺 / 财官俱损",
                 "quote": "女人官旺兼财旺，招得贤夫更好儿；若是财官俱受损，伤夫剋子守空帷。",
                 "level": "原文诗诀（女命口径，条件操作化）"},
    "R-SS-165": {"paragraph_id": "YH-026-P068", "name": "印綬旺身身更旺",
                 "quote": "印綬旺身身更旺，为人刑剋主孤贫；若得官显财又显，亦为超群拔萃人。",
                 "level": "原文诗诀（条件操作化为推导；身旺取 G17）"},
    "R-SS-166": {"paragraph_id": "YH-026-P069", "name": "水火相剋",
                 "quote": "惹是招非，只缘水火相剋，或是目昏眼暗。",
                 "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-167": {"paragraph_id": "YH-026-P070", "name": "女命伤官旺",
                 "quote": "女命若也伤官旺，坐下伤官会骂夫；朝暮喃喃口不绝，百年终见带刑孤。",
                 "level": "原文诗诀（女命口径，条件操作化）"},
    "R-SS-168": {"paragraph_id": "YH-026-P071", "name": "日柱财官吉日（P071–P076 清单）",
                 "quote": "日如乙巳、戊辰、庚午、辛未，日干带之，权贵之妻也；更主贤妻亦主贵，更看四柱又何如。",
                 "level": "原文（日柱清单，非吉凶）"},
    "R-SS-169": {"paragraph_id": "YH-026-P077", "name": "日柱凶日（P077–P082 清单）",
                 "quote": "甲子丙寅与丁卯、己巳壬辰癸巳同，虚名虚利任飘蓬。",
                 "level": "原文（日柱清单，非吉凶）"},
    "R-SS-170": {"paragraph_id": "YH-026-P083", "name": "月时财官印全",
                 "quote": "月主财官印綬全，月时符合福绵绵。",
                 "level": "原文诗诀（条件操作化为推导）"},
}


def _res(rule_id, status, verdict, detail, checks):
    meta = RULES[rule_id]
    return {"rule_id": rule_id, "name": meta["name"], "paragraph_id": meta["paragraph_id"],
            "quote": meta["quote"], "level": meta["level"], "status": status,
            "verdict": verdict, "detail": detail, "checks": checks}


def _cai(chart, dm):
    return ss._carriers(chart, dm, CAI)


def _guansha(chart, dm):
    return ss._carriers(chart, dm, GUANSHA)


def _yin(chart, dm):
    return ss._carriers(chart, dm, YIN)


def _shishang(chart, dm):
    return ss._carriers(chart, dm, SHISHANG)


def _bijie(chart, dm):
    return ss._bijie_pillars(chart, dm)


def _branch_pairs(chart, kind):
    branches = ss._branches(chart)
    out = []
    for i in range(len(branches)):
        for j in range(i + 1, len(branches)):
            a, b = branches[i], branches[j]
            if kind == "chong" and xj._clash(a, b):
                out.append("{}冲{}".format(a, b))
            elif kind == "xing" and xj._xing(a, b):
                out.append("{}刑{}".format(a, b))
    return out


def _elem_hits(chart, elem):
    out = []
    for p in chart["pillars"]:
        if relations.ELEM_OF_GAN[p["stem"]] == elem:
            out.append("{}干{}".format(p["position"], p["stem"]))
        if relations.ELEM_OF_GAN[ss._benqi(p["branch"])] == elem:
            out.append("{}支{}".format(p["position"], p["branch"]))
    return out


def _tou_gan(chart, dm, names):
    return [p for p in chart["pillars"]
            if p["position"] != "日" and ss._god(dm, p["stem"]) in names]


def _day_gz(chart):
    d = chart["pillars"][2]
    return d["stem"] + d["branch"]


def rule_dangxing(chart):
    """R-SS-130 当兴：G17 旺、月令本气为财官印食、四柱地支无六冲。"""
    dm = chart["day_master"]["stem"]
    mg = ss._month_god(chart, dm)
    g17 = ss._g17(chart)
    chong = _branch_pairs(chart, "chong")
    checks = ["G17=" + g17, "月支本气=" + mg, "地支六冲=" + ("、".join(chong) or "无")]
    if g17 == "欠定":
        return _res("R-SS-130", "indeterminate", "—", "G17 欠定，身主专旺未定。", checks)
    if g17 != "旺":
        return _res("R-SS-130", "not_triggered", "—", "G17 非旺（{}）。".format(g17), checks)
    if mg not in GOODS:
        return _res("R-SS-130", "not_triggered", "—", "月令本气非财官印食（{}）。".format(mg), checks)
    if chong:
        return _res("R-SS-130", "not_triggered", "—",
                    "用神得令而地支有冲（{}），不合「无刑冲伤损剋害」。".format("、".join(chong)), checks)
    return _res("R-SS-130", "triggered", "当兴富贵（原文候选）",
                "身主专旺而月令本气为{}，四柱地支无冲，合「当兴」条。".format(mg), checks)


def rule_jueqi(chart):
    """R-SS-131 崛起：G17 弱、月令本气为财官印食、该十神载体>=2。"""
    dm = chart["day_master"]["stem"]
    mg = ss._month_god(chart, dm)
    g17 = ss._g17(chart)
    n = len(ss._carriers(chart, dm, (mg,))) if mg in GOODS else 0
    checks = ["G17=" + g17, "月支本气=" + mg, "月令十神载体={}".format(n)]
    if g17 == "欠定":
        return _res("R-SS-131", "indeterminate", "—", "G17 欠定，日主未旺与否未定。", checks)
    if g17 != "弱":
        return _res("R-SS-131", "not_triggered", "—", "G17 非弱（{}），非「日主生气未旺」。".format(g17), checks)
    if mg not in GOODS:
        return _res("R-SS-131", "not_triggered", "—", "月令本气非财官印食（{}）。".format(mg), checks)
    if n >= 2:
        return _res("R-SS-131", "triggered", "待运扶崛起（原文候选）",
                    "日主弱而用神{}得令且载体{}柱，合「崛起」条（运扶未联判）。".format(mg, n), checks)
    return _res("R-SS-131", "indeterminate", "—",
                "日主弱而用神得令但载体仅{}柱，旺势未足。".format(n), checks)


def rule_juxing(chart):
    """R-SS-132 聚兴：七杀>=2、正官=0（杀纯不杂）、食伤=0（无制伏）、G17 旺（身杀俱旺）。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, SHA)
    guan = ss._carriers(chart, dm, GUAN)
    zhi = ss._carriers(chart, dm, SHISHANG)
    g17 = ss._g17(chart)
    checks = ["七杀={} 正官={} 食伤={}".format(len(sha), len(guan), len(zhi)), "G17=" + g17]
    if len(sha) < 2 or guan or zhi:
        return _res("R-SS-132", "not_triggered", "—", "未合「杀纯不杂、无制伏」。", checks)
    if g17 == "欠定":
        return _res("R-SS-132", "indeterminate", "—", "杀纯无制而 G17 欠定。", checks)
    if g17 == "旺":
        return _res("R-SS-132", "triggered", "聚兴·待制伏运（原文候选）",
                    "七杀{}柱纯而不杂、原局无食伤制伏，日主旺，合「聚兴」条（待运制伏，岁运未联判）。".format(len(sha)), checks)
    return _res("R-SS-132", "not_triggered", "—", "杀纯无制而身不旺（G17={}）。".format(g17), checks)


def rule_tingjun_fugui(chart):
    """R-SS-133 停均富贵：G17 旺、月令本气为财官印食且该十神载体>=2。"""
    dm = chart["day_master"]["stem"]
    mg = ss._month_god(chart, dm)
    g17 = ss._g17(chart)
    n = len(ss._carriers(chart, dm, (mg,))) if mg in GOODS else 0
    checks = ["G17=" + g17, "月支本气=" + mg, "该十神载体={}".format(n)]
    if g17 == "欠定":
        return _res("R-SS-133", "indeterminate", "—", "G17 欠定。", checks)
    if g17 == "旺" and mg in GOODS and n >= 2:
        return _res("R-SS-133", "triggered", "停均富贵（原文候选）",
                    "日主旺而用神{}载体{}柱，合「日主健旺，用神亦旺，各相停均」。".format(mg, n), checks)
    return _res("R-SS-133", "not_triggered", "—", "未合「日主健旺、用神亦旺」。", checks)


def rule_zhongxing_moxing(chart):
    """R-SS-134 中兴/末兴：比劫载体>=2 且财官载体<=1。"""
    dm = chart["day_master"]["stem"]
    bj = _bijie(chart, dm)
    cai = _cai(chart, dm)
    guan = _guansha(chart, dm)
    cg = len(cai) + len(guan)
    checks = ["比劫载体={} 财={} 官杀={}".format(len(bj), len(cai), len(guan))]
    if len(bj) >= 2 and cg <= 1:
        return _res("R-SS-134", "triggered", "待杀运中兴（原文候选）",
                    "比劫{}柱而财官合计{}柱，合「中兴」「末兴」条（得运而兴，岁运未联判）。".format(len(bj), cg), checks)
    return _res("R-SS-134", "not_triggered", "—", "未合「比劫争旺而财官轻少」。", checks)


def rule_chunsha_wuzhi(chart):
    """R-SS-135 纯杀无制逢财党杀 / 杀刃并见。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, SHA)
    zhi = ss._carriers(chart, dm, SHISHANG)
    cai = _cai(chart, dm)
    d = r25.detect(chart)
    ren = bool(d.get("阳刃") or d.get("日刃"))
    hits = []
    if len(sha) >= 2 and not zhi and cai:
        hits.append("七杀{}柱无制而财{}柱党杀".format(len(sha), len(cai)))
    if sha and ren:
        hits.append("七杀与阳刃并见")
    checks = ["七杀={} 食伤={} 财={} 阳刃/日刃={}".format(len(sha), len(zhi), len(cai), ren)]
    if hits:
        return _res("R-SS-135", "triggered", "杀无制 / 杀刃（原文凶候选）",
                    "；".join(hits) + "，合「杀神无制」「杀刃者难免祸患」。", checks)
    return _res("R-SS-135", "not_triggered", "—", "未见杀无制党杀或杀刃并见。", checks)


def rule_guanhua_weigui(chart):
    """R-SS-136 官化为鬼：月令本气正官而七杀载体>=1。"""
    dm = chart["day_master"]["stem"]
    mg = ss._month_god(chart, dm)
    sha = ss._carriers(chart, dm, SHA)
    checks = ["月支本气=" + mg, "七杀载体={}".format(len(sha))]
    if mg == "正官" and sha:
        return _res("R-SS-136", "triggered", "官化为鬼（原文凶候选）",
                    "月令正官而见七杀{}柱，合「后遇杀神旺乡…官化为鬼」。".format(len(sha)), checks)
    return _res("R-SS-136", "not_triggered", "—", "非「月令正官见七杀」。", checks)


def rule_guanlu_fengshang(chart):
    """R-SS-137 官禄逢伤：月令本气正官、伤官载体>=1、印载体=0。"""
    dm = chart["day_master"]["stem"]
    mg = ss._month_god(chart, dm)
    shang = ss._carriers(chart, dm, SHANG)
    yin = _yin(chart, dm)
    checks = ["月支本气={} 伤官={} 印={}".format(mg, len(shang), len(yin))]
    if mg == "正官" and shang and not yin:
        return _res("R-SS-137", "triggered", "官禄逢伤（原文凶候选）",
                    "月令正官见伤官{}柱而无印制，合「伤官得地，禄遭伤损」。".format(len(shang)), checks)
    return _res("R-SS-137", "not_triggered", "—", "非「月令正官见伤官无印」。", checks)


def rule_caiwang_yangren(chart):
    """R-SS-138 财旺少贵 / 财逢阳刃。"""
    dm = chart["day_master"]["stem"]
    cai = _cai(chart, dm)
    guan = _guansha(chart, dm)
    d = r25.detect(chart)
    ren = bool(d.get("阳刃") or d.get("日刃"))
    hits = []
    if len(cai) >= 2 and not guan:
        hits.append("财{}柱旺而官杀不见（积财聚宝但少贵）".format(len(cai)))
    if cai and ren:
        hits.append("财见阳刃（财倾福败）")
    checks = ["财={} 官杀={} 阳刃/日刃={}".format(len(cai), len(guan), ren)]
    if hits:
        return _res("R-SS-138", "triggered", "财旺少贵 / 财逢阳刃（原文候选）",
                    "；".join(hits) + "，合「财神当道」「财神脱局，阳刃相逢」。", checks)
    return _res("R-SS-138", "not_triggered", "—", "未见财旺无官或财逢阳刃。", checks)


def rule_liuge_peishen(chart):
    """R-SS-139 六格配神观察：逢官看财 / 逢财看杀 / 逢杀看印 / 逢印看官。"""
    dm = chart["day_master"]["stem"]
    guan = ss._carriers(chart, dm, GUAN)
    sha = ss._carriers(chart, dm, SHA)
    cai = _cai(chart, dm)
    yin = _yin(chart, dm)
    hits = []
    if guan and cai:
        hits.append("逢官看财")
    if cai and sha:
        hits.append("逢财看杀")
    if sha and yin:
        hits.append("逢杀看印")
    if yin and guan:
        hits.append("逢印看官")
    checks = ["官={} 杀={} 财={} 印={}".format(len(guan), len(sha), len(cai), len(yin))]
    if hits:
        return _res("R-SS-139", "triggered", "六格配神（原文取格法，非吉凶）",
                    "命中配神口诀：{}，合「六格法曰：逢官看财，逢财看杀，逢杀看印，逢印看官」。".format("、".join(hits)), checks)
    return _res("R-SS-139", "not_triggered", "—", "未见六格配神组合。", checks)


def rule_yueling_zhengguan_fengcai(chart):
    """R-SS-140 月令正官逢财：月支本气正官且财载体>=1。"""
    dm = chart["day_master"]["stem"]
    mg = ss._month_god(chart, dm)
    cai = _cai(chart, dm)
    checks = ["月支本气=" + mg, "财载体={}".format(len(cai))]
    if mg == "正官" and cai:
        return _res("R-SS-140", "triggered", "财生官，富贵之格（原文候选）",
                    "月令正官而柱中见财{}柱，合「财生官妙矣！乃富贵之格」。".format(len(cai)), checks)
    return _res("R-SS-140", "not_triggered", "—", "非「月令正官逢财」。", checks)


def rule_caiwang_xingfa(chart):
    """R-SS-141 财旺兴发：财载体>=2。"""
    dm = chart["day_master"]["stem"]
    cai = _cai(chart, dm)
    checks = ["财载体={}".format(len(cai))]
    if len(cai) >= 2:
        return _res("R-SS-141", "triggered", "财旺兴发（原文候选）",
                    "财载体{}柱，合「柱中见财，要人财旺，至兴发福矣」。".format(len(cai)), checks)
    return _res("R-SS-141", "not_triggered", "—", "财载体不足两柱。", checks)


def rule_caisheng_sha_pinjian(chart):
    """R-SS-142 财生杀旺贫贱：七杀载体>=1 且财载体>=1。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, SHA)
    cai = _cai(chart, dm)
    checks = ["七杀={} 财={}".format(len(sha), len(cai))]
    if sha and cai:
        return _res("R-SS-142", "triggered", "财生杀旺，贫贱之格（原文凶候选）",
                    "见七杀{}柱而又见财{}柱，合「但见一杀…财生杀旺，当作贫贱之格」。".format(len(sha), len(cai)), checks)
    return _res("R-SS-142", "not_triggered", "—", "未见杀与财并见。", checks)


def rule_shenwang_caiguan_fugui(chart):
    """R-SS-143 身旺财官多富贵：G17 旺、财>=1、官杀>=1。"""
    dm = chart["day_master"]["stem"]
    cai = _cai(chart, dm)
    guan = _guansha(chart, dm)
    g17 = ss._g17(chart)
    checks = ["G17=" + g17, "财={} 官杀={}".format(len(cai), len(guan))]
    if g17 == "欠定":
        return _res("R-SS-143", "indeterminate", "—", "G17 欠定，身旺未定。", checks)
    if g17 == "旺" and cai and guan:
        return _res("R-SS-143", "triggered", "身旺财官多富贵（原文候选）",
                    "身旺而财{}柱、官杀{}柱，合「身旺财官多富贵」。".format(len(cai), len(guan)), checks)
    return _res("R-SS-143", "not_triggered", "—", "未合「身旺而财官并见」。", checks)


def rule_shenwang_caiguan_sun(chart):
    """R-SS-144 身旺财官损：G17 旺而财载体=0 且官杀载体=0。"""
    dm = chart["day_master"]["stem"]
    cai = _cai(chart, dm)
    guan = _guansha(chart, dm)
    g17 = ss._g17(chart)
    checks = ["G17=" + g17, "财={} 官杀={}".format(len(cai), len(guan))]
    if g17 == "欠定":
        return _res("R-SS-144", "indeterminate", "—", "G17 欠定，身旺未定。", checks)
    if g17 == "旺" and not cai and not guan:
        return _res("R-SS-144", "triggered", "朝求暮讨（原文候选）",
                    "身旺而原局无财无官杀，合「若还身旺财官损，只是朝求暮讨儿」。", checks)
    return _res("R-SS-144", "not_triggered", "—", "身旺而财官未见损，或身不旺。", checks)


def rule_rizuo_caiguan_yueling(chart):
    """R-SS-145 日坐财官月令相逢：日支本气与月支本气均为财官。"""
    dm = chart["day_master"]["stem"]
    ri = ss._god(dm, ss._benqi(chart["pillars"][2]["branch"]))
    yue = ss._god(dm, ss._benqi(chart["pillars"][1]["branch"]))
    cg = ("正财", "偏财", "正官", "偏官")
    checks = ["日支本气={} 月支本气={}".format(ri, yue)]
    if ri in cg and yue in cg:
        return _res("R-SS-145", "triggered", "贵不难（原文候选）",
                    "日支本气{}而月令本气{}，合「日主坐下有财官，月令相逢贵不难」。".format(ri, yue), checks)
    return _res("R-SS-145", "not_triggered", "—", "日支与月令本气未同见财官。", checks)


def rule_shenwang_wuyi(chart):
    """R-SS-146 身旺无依：G17 旺且财、官杀、印、食伤载体皆为 0（只余比劫）。"""
    dm = chart["day_master"]["stem"]
    g17 = ss._g17(chart)
    counts = {"财": len(_cai(chart, dm)), "官杀": len(_guansha(chart, dm)),
              "印": len(_yin(chart, dm)), "食伤": len(_shishang(chart, dm))}
    checks = ["G17=" + g17] + ["{}={}".format(k, v) for k, v in counts.items()]
    if g17 == "欠定":
        return _res("R-SS-146", "indeterminate", "—", "G17 欠定。", checks)
    if g17 == "旺" and not any(counts.values()):
        return _res("R-SS-146", "triggered", "身旺无依（迁祖 / 损财伤妻 / 过房，原文候选）",
                    "身旺而财官印食皆无，合「身旺无依更迁祖」「身旺无倚，损财伤妻…或过房入舍」。", checks)
    return _res("R-SS-146", "not_triggered", "—", "非「身旺而财官印食俱无」。", checks)


def rule_shenwang_yinwang_pochai(chart):
    """R-SS-147 身旺印旺破财不聚：印载体>=2 且 G17 旺。"""
    dm = chart["day_master"]["stem"]
    yin = _yin(chart, dm)
    g17 = ss._g17(chart)
    checks = ["印载体={} G17={}".format(len(yin), g17)]
    if g17 == "欠定":
        return _res("R-SS-147", "indeterminate", "—", "G17 欠定。", checks)
    if len(yin) >= 2 and g17 == "旺":
        return _res("R-SS-147", "triggered", "破财不聚（原文候选）",
                    "印载体{}柱而身旺，合「身旺印旺，破财不聚」。".format(len(yin)), checks)
    return _res("R-SS-147", "not_triggered", "—", "未合「身旺印旺」。", checks)


def rule_guanlu_caicang(chart):
    """R-SS-148 官露清高 / 财藏丰厚。"""
    dm = chart["day_master"]["stem"]
    guan_tou = _tou_gan(chart, dm, GUAN)
    cai = _cai(chart, dm)
    cai_tou = _tou_gan(chart, dm, CAI)
    hits = []
    if guan_tou:
        hits.append("正官透干（{}）→官露清高".format("、".join(p["stem"] for p in guan_tou)))
    if cai and not cai_tou:
        hits.append("财{}柱藏支不透→财藏丰厚".format(len(cai)))
    checks = ["正官透干={} 财载体={} 财透干={}".format(len(guan_tou), len(cai), len(cai_tou))]
    if hits:
        return _res("R-SS-148", "triggered", "官露清高 / 财藏丰厚（原文候选）",
                    "；".join(hits) + "，合「官喜露，露则清高」「财要藏，藏则丰厚」。", checks)
    return _res("R-SS-148", "not_triggered", "—", "官不透而财不藏。", checks)


def rule_shacang_guanlu(chart):
    """R-SS-149 杀藏官露：正官透干、七杀载体>=1 且七杀不透干。"""
    dm = chart["day_master"]["stem"]
    guan_tou = _tou_gan(chart, dm, GUAN)
    sha = ss._carriers(chart, dm, SHA)
    sha_tou = _tou_gan(chart, dm, SHA)
    checks = ["正官透干={} 七杀载体={} 七杀透干={}".format(len(guan_tou), len(sha), len(sha_tou))]
    if guan_tou and sha and not sha_tou:
        return _res("R-SS-149", "triggered", "恶隐善扬，名振乡邦（原文候选）",
                    "正官透干而七杀藏支不透，合「杀藏官露，恶隐善扬」。", checks)
    return _res("R-SS-149", "not_triggered", "—", "非「杀藏官露」。", checks)


def rule_guansha_zhong_zhifu(chart):
    """R-SS-150 官杀重身强制伏：官杀载体>=2、G17 旺、食伤载体>=1。"""
    dm = chart["day_master"]["stem"]
    guan = _guansha(chart, dm)
    zhi = _shishang(chart, dm)
    g17 = ss._g17(chart)
    checks = ["官杀={} 食伤={} G17={}".format(len(guan), len(zhi), g17)]
    if g17 == "欠定":
        return _res("R-SS-150", "indeterminate", "—", "G17 欠定。", checks)
    if len(guan) >= 2 and g17 == "旺" and zhi:
        return _res("R-SS-150", "triggered", "作贤良（原文候选）",
                    "官杀{}柱而身旺、食伤{}柱制伏，合「官杀太重身更强，一逢制伏作贤良」。".format(len(guan), len(zhi)), checks)
    return _res("R-SS-150", "not_triggered", "—", "未合「官杀重、身强、有制伏」。", checks)


def rule_shaguan_gongyin(chart):
    """R-SS-151 杀官拱印：官杀载体>=1 且印载体>=1。"""
    dm = chart["day_master"]["stem"]
    guan = _guansha(chart, dm)
    yin = _yin(chart, dm)
    checks = ["官杀={} 印={}".format(len(guan), len(yin))]
    if guan and yin:
        return _res("R-SS-151", "triggered", "杀官拱印，贵非轻（原文候选）",
                    "官杀{}柱而生印{}柱，合「杀官拱印贵非轻」。".format(len(guan), len(yin)), checks)
    return _res("R-SS-151", "not_triggered", "—", "未见官杀与印并见。", checks)


def rule_dongxia_tiaohou(chart):
    """R-SS-152 冬夏调候：夏生火土多而见水 / 冬生水冷而见火。"""
    mb = chart["pillars"][1]["branch"]
    huo = _elem_hits(chart, "火")
    tu = _elem_hits(chart, "土")
    shui = _elem_hits(chart, "水")
    checks = ["月支=" + mb, "火={} 土={} 水={}".format(len(huo), len(tu), len(shui))]
    if mb in XIA_MONTH and len(huo) + len(tu) >= 2 and shui:
        return _res("R-SS-152", "triggered", "水火既济，贵中和（原文候选）",
                    "夏生而火土多（{}）见水（{}），合「身居九夏火土多，相逢水济贵中和」。".format(
                        len(huo) + len(tu), len(shui)), checks)
    if mb in DONG_MONTH and huo:
        return _res("R-SS-152", "triggered", "得火相扶（原文候选）",
                    "冬生而见火（{}），合「生居三冬，水冷金寒；得火相扶，莫作等閒」。".format(len(huo)), checks)
    return _res("R-SS-152", "not_triggered", "—", "未合冬夏调候条件。", checks)


def rule_huoyan_shuiwang_daiyun(chart):
    """R-SS-153 火炎待水 / 水旺待火：火>=2 且水=0；或水>=2 且火=0。"""
    huo = _elem_hits(chart, "火")
    shui = _elem_hits(chart, "水")
    checks = ["火={} 水={}".format(len(huo), len(shui))]
    if len(huo) >= 2 and not shui:
        return _res("R-SS-153", "triggered", "运行水乡美（原文候选，岁运未联判）",
                    "火{}见而无水，合「火势炎炎如无水，运行水乡亦是美」。".format(len(huo)), checks)
    if len(shui) >= 2 and not huo:
        return _res("R-SS-153", "triggered", "运入火乡奇（原文候选，岁运未联判）",
                    "水{}见而无火，合「水势滔滔若无火，运入火乡亦为奇」。".format(len(shui)), checks)
    return _res("R-SS-153", "not_triggered", "—", "未见火炎无水或水旺无火。", checks)


def rule_sifang_fayun(chart):
    """R-SS-154 四方法运：月支方位旺气而见对应冲方之运。"""
    mb = chart["pillars"][1]["branch"]
    huo = _elem_hits(chart, "火")
    shui = _elem_hits(chart, "水")
    mu = _elem_hits(chart, "木")
    jin = _elem_hits(chart, "金")
    checks = ["月支={} 火={} 水={} 木={} 金={}".format(mb, len(huo), len(shui), len(mu), len(jin))]
    if mb in NAN_MONTH and len(huo) >= 2:
        return _res("R-SS-154", "triggered", "利入北方水运（原文，岁运未联判）",
                    "月支{}属南方火而火{}见，合「南方火炎，利入北方水运」。".format(mb, len(huo)), checks)
    if mb in BEI_MONTH and len(shui) >= 2:
        return _res("R-SS-154", "triggered", "利入南方火运（原文，岁运未联判）",
                    "月支{}属北方水而水{}见，合「北方水寒，利入南方火运」。".format(mb, len(shui)), checks)
    if mb in DONG_FANG and len(mu) >= 2:
        return _res("R-SS-154", "triggered", "宜入西方金运（原文，岁运未联判）",
                    "月支{}属东方木而木{}见，合「东方木多，宜入西方金运」。".format(mb, len(mu)), checks)
    if mb in XI_FANG and len(jin) >= 2:
        return _res("R-SS-154", "triggered", "宜入东方木运（原文，岁运未联判）",
                    "月支{}属西方金而金{}见，合「西方金旺，宜入东方木运」。".format(mb, len(jin)), checks)
    return _res("R-SS-154", "not_triggered", "—", "月支方位与旺气未合四方法运。", checks)


def rule_sanqiu_chongjian(chart):
    """R-SS-155 三丘重见：四柱地支辰戌丑未合计>=2。"""
    ku = [b for b in ss._branches(chart) if b in KU]
    checks = ["辰戌丑未=" + ("、".join(ku) or "无")]
    if len(ku) >= 2:
        return _res("R-SS-155", "triggered", "三丘重见（骨肉刑悲等，原文候选）",
                    "辰戌丑未重见{}次，合「三丘五行，辰戌丑未；若是重见，骨肉刑悲」。".format(len(ku)), checks)
    return _res("R-SS-155", "not_triggered", "—", "辰戌丑未不足两见。", checks)


def rule_chongpo_tigang(chart):
    """R-SS-156 冲破提纲：月支被年/日/时支六冲。"""
    mb = chart["pillars"][1]["branch"]
    hits = []
    for idx, label in ((0, "年"), (2, "日"), (3, "时")):
        b = chart["pillars"][idx]["branch"]
        if xj._clash(mb, b):
            hits.append("{}支{}冲月支{}".format(label, b, mb))
    checks = ["月支=" + mb, "冲=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-156", "triggered", "多亏父母（原文候选）",
                    "{}，合「冲破提纲，多亏父母」。".format("；".join(hits)), checks)
    return _res("R-SS-156", "not_triggered", "—", "月支未被冲。", checks)


def _cai_ruku(chart, dm):
    hits = []
    for p in chart["pillars"]:
        br = p["branch"]
        if br not in KU:
            continue
        if p["position"] != "日" and ss._god(dm, p["stem"]) in CAI:
            hits.append("{}柱{}干{}坐{}库".format(p["position"], p["stem"], br, br))
        elif ss._god(dm, ss._benqi(br)) in CAI:
            hits.append("{}支{}本气{}为财".format(p["position"], br, ss._god(dm, ss._benqi(br))))
    return hits


def rule_caixing_ruku(chart):
    """R-SS-157 财星入库：财透干坐辰戌丑未，或辰戌丑未本气为财（甲乙日主）。"""
    dm = chart["day_master"]["stem"]
    hits = _cai_ruku(chart, dm)
    checks = ["财星入库=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-157", "triggered", "主聚财 / 妻慳吝（原文候选）",
                    "{}，合「财星入库主聚财」「财星入库妻慳吝」。".format("；".join(hits)), checks)
    return _res("R-SS-157", "not_triggered", "—", "未见财星入库。", checks)


def rule_guansha_zhong_budaicai(chart):
    """R-SS-158 官杀重不带财：官杀载体>=2 且财载体=0。"""
    dm = chart["day_master"]["stem"]
    guan = _guansha(chart, dm)
    cai = _cai(chart, dm)
    checks = ["官杀={} 财={}".format(len(guan), len(cai))]
    if len(guan) >= 2 and not cai:
        return _res("R-SS-158", "triggered", "妻能内助不和谐，夺却夫权（原文候选）",
                    "官杀{}柱而不带财，合「官杀重重不带财，妻能内助不和谐…夺却夫权命所排」。".format(len(guan)), checks)
    return _res("R-SS-158", "not_triggered", "—", "非「官杀重而不带财」。", checks)


def rule_guanxing_changsheng_zai_shi(chart):
    """R-SS-159 官星长生在时：正官载体>=1 且时支为官星五行长生位。"""
    dm = chart["day_master"]["stem"]
    guan = ss._carriers(chart, dm, GUAN)
    me, guan_elem, _yin_elem, _cai_elem, _shi_elem = ss._elems(dm)
    hour_b = chart["pillars"][3]["branch"]
    state = ss.CHANGSHENG[guan_elem].get(hour_b, "")
    checks = ["正官载体={} 官星五行={} 时支={}（{}）".format(len(guan), guan_elem, hour_b, state)]
    if guan and state == "长生":
        return _res("R-SS-159", "triggered", "子息聪明多俊秀（原文候选）",
                    "官星（{}）见{}柱而时支{}为官星长生，合「更得长生旺在时；子息聪明多俊秀」。".format(
                        guan_elem, len(guan), hour_b), checks)
    return _res("R-SS-159", "not_triggered", "—", "官星不在时支长生或原局无正官。", checks)


def rule_bijie_shangguan_wang(chart):
    """R-SS-160 比劫伤官旺：比劫载体>=2 且伤官载体>=1。"""
    dm = chart["day_master"]["stem"]
    bj = _bijie(chart, dm)
    shang = ss._carriers(chart, dm, SHANG)
    checks = ["比劫载体={} 伤官={}".format(len(bj), len(shang))]
    if len(bj) >= 2 and shang:
        return _res("R-SS-160", "triggered", "伤妻更损儿（原文候选）",
                    "比劫{}柱而伤官{}柱，合「比劫伤官旺，伤妻更损儿」。".format(len(bj), len(shang)), checks)
    return _res("R-SS-160", "not_triggered", "—", "未合「比劫旺而伤官见」。", checks)


def rule_qisha_dai_xiaoshen(chart):
    """R-SS-161 日主七杀带枭神：七杀载体>=1 且偏印载体>=1。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, SHA)
    xiao = ss._carriers(chart, dm, XIAO)
    checks = ["七杀={} 枭神（偏印）={}".format(len(sha), len(xiao))]
    if sha and xiao:
        return _res("R-SS-161", "triggered", "妻主虚胎小产多，血气不调（原文候选）",
                    "七杀{}柱而带枭神{}柱，合「日主七杀带梟神，妻主虚胎小产多」。".format(len(sha), len(xiao)), checks)
    return _res("R-SS-161", "not_triggered", "—", "七杀与枭神未并见。", checks)


def rule_nanzi_xiaoshi(chart, gender="M"):
    """R-SS-162 男子枭食重重：男命偏印>=2 且食神>=1。"""
    if gender != "M":
        return _res("R-SS-162", "not_applicable", "—", "原文言男子，女命不适用。", [])
    dm = chart["day_master"]["stem"]
    xiao = ss._carriers(chart, dm, XIAO)
    shi = ss._carriers(chart, dm, SHI)
    checks = ["枭神（偏印）={} 食神={}".format(len(xiao), len(shi))]
    if len(xiao) >= 2 and shi:
        return _res("R-SS-162", "triggered", "身弱多癆病（原文候选）",
                    "男命枭神{}柱而食神{}柱，合「男子梟食重重见，身弱多因癆病随」。".format(len(xiao), len(shi)), checks)
    return _res("R-SS-162", "not_triggered", "—", "未合「枭食重重」。", checks)


def rule_nvren_xiaoshi(chart, gender="M"):
    """R-SS-163 女人枭食：女命偏印>=1 且食神>=1。"""
    if gender != "F":
        return _res("R-SS-163", "not_applicable", "—", "原文言女人，男命不适用。", [])
    dm = chart["day_master"]["stem"]
    xiao = ss._carriers(chart, dm, XIAO)
    shi = ss._carriers(chart, dm, SHI)
    checks = ["枭神（偏印）={} 食神={}".format(len(xiao), len(shi))]
    if xiao and shi:
        return _res("R-SS-163", "triggered", "产难惊人病亦危（原文候选）",
                    "女命枭神{}柱而食神{}柱，合「女人梟食非为吉，产难惊人病亦危」。".format(len(xiao), len(shi)), checks)
    return _res("R-SS-163", "not_triggered", "—", "女命未见枭食并见。", checks)


def rule_nvming_guanwang_caiwang(chart, gender="M"):
    """R-SS-164 女命官旺财旺 / 财官俱损。"""
    if gender != "F":
        return _res("R-SS-164", "not_applicable", "—", "原文言女人，男命不适用。", [])
    dm = chart["day_master"]["stem"]
    cai = _cai(chart, dm)
    guan = _guansha(chart, dm)
    checks = ["财={} 官杀={}".format(len(cai), len(guan))]
    if cai and guan:
        return _res("R-SS-164", "triggered", "招得贤夫更好儿（原文候选）",
                    "女命财{}柱而官杀{}柱，合「女人官旺兼财旺，招得贤夫更好儿」。".format(len(cai), len(guan)), checks)
    if not cai and not guan:
        return _res("R-SS-164", "triggered", "伤夫剋子守空帷（原文凶候选）",
                    "女命原局无财无官杀，合「若是财官俱受损，伤夫剋子守空帷」。", checks)
    return _res("R-SS-164", "not_triggered", "—", "女命财官未俱旺亦未俱无。", checks)


def rule_yinwang_shenwang(chart):
    """R-SS-165 印綬旺身身更旺：印载体>=2 且 G17 旺；见官财则超群，否则孤贫。"""
    dm = chart["day_master"]["stem"]
    yin = _yin(chart, dm)
    g17 = ss._g17(chart)
    guan = _guansha(chart, dm)
    cai = _cai(chart, dm)
    checks = ["印={} G17={} 官杀={} 财={}".format(len(yin), g17, len(guan), len(cai))]
    if g17 == "欠定":
        return _res("R-SS-165", "indeterminate", "—", "G17 欠定。", checks)
    if len(yin) >= 2 and g17 == "旺":
        if guan and cai:
            return _res("R-SS-165", "triggered", "官显财显，超群拔萃（原文候选）",
                        "印旺身旺而官财并显，合「若得官显财又显，亦为超群拔萃人」。", checks)
        return _res("R-SS-165", "triggered", "为人刑剋主孤贫（原文候选）",
                    "印{}柱而身旺、官财未并显，合「印綬旺身身更旺，为人刑剋主孤贫」。".format(len(yin)), checks)
    return _res("R-SS-165", "not_triggered", "—", "未合「印旺身旺」。", checks)


def rule_shuihuo_xiangke(chart):
    """R-SS-166 水火相剋：水五行与火五行并见。"""
    shui = _elem_hits(chart, "水")
    huo = _elem_hits(chart, "火")
    checks = ["水={} 火={}".format(len(shui), len(huo))]
    if shui and huo:
        return _res("R-SS-166", "triggered", "惹是招非 / 目昏眼暗（原文候选）",
                    "水火并见（水{}、火{}），合「惹是招非，只缘水火相剋」。".format(len(shui), len(huo)), checks)
    return _res("R-SS-166", "not_triggered", "—", "水火未并见。", checks)


def rule_nvming_shangguan_wang(chart, gender="M"):
    """R-SS-167 女命伤官旺：女命伤官载体>=2 或日支本气伤官。"""
    if gender != "F":
        return _res("R-SS-167", "not_applicable", "—", "原文言女命，男命不适用。", [])
    dm = chart["day_master"]["stem"]
    shang = ss._carriers(chart, dm, SHANG)
    ri = ss._god(dm, ss._benqi(chart["pillars"][2]["branch"]))
    checks = ["伤官={} 日支本气={}".format(len(shang), ri)]
    if len(shang) >= 2 or ri == "伤官":
        return _res("R-SS-167", "triggered", "坐下伤官会骂夫，带刑孤（原文候选）",
                    "女命伤官{}柱（日支本气{}），合「女命若也伤官旺，坐下伤官会骂夫」。".format(len(shang), ri), checks)
    return _res("R-SS-167", "not_triggered", "—", "女命伤官不旺。", checks)


def rule_rizhu_jiri(chart):
    """R-SS-168 日柱财官吉日：日柱属 P071–P076 吉日清单。"""
    gz = _day_gz(chart)
    checks = ["日柱=" + gz]
    if gz in JI_DAYS:
        return _res("R-SS-168", "triggered", "坐下财官/印綬，富贵（原文吉候选）",
                    "日柱{}属寸金搜髓论吉日清单（{}），原文「坐下财官」「印綬财官内里藏」。".format(
                        gz, JI_DAYS[gz]), checks)
    return _res("R-SS-168", "not_triggered", "—", "日柱{}不在吉日清单。".format(gz), checks)


def rule_rizhu_xiongri(chart):
    """R-SS-169 日柱凶日：日柱属 P077–P082 凶日清单（P080 兼见壬子）。"""
    gz = _day_gz(chart)
    checks = ["日柱=" + gz]
    if gz in XIONG_DAYS:
        verdict, pid = XIONG_DAYS[gz]
        if pid == "YH-026-P080":
            others = [p["stem"] + p["branch"] for p in chart["pillars"][:2] + chart["pillars"][3:]]
            if "壬子" not in others:
                checks.append("兼见壬子=False")
                return _res("R-SS-169", "not_triggered", "—",
                            "日柱{}须兼见壬子方合「重重壬子主孤穷」。".format(gz), checks)
            checks.append("兼见壬子=True")
        if gz == "庚申":
            verdict = "财官并无有 / 月令更旺成祸害"
        return _res("R-SS-169", "triggered", verdict + "（原文凶候选）",
                    "日柱{}属寸金搜髓论凶日清单（{}）。".format(gz, pid), checks)
    return _res("R-SS-169", "not_triggered", "—", "日柱{}不在凶日清单。".format(gz), checks)


def rule_yueshi_caiguan_yin(chart):
    """R-SS-170 月时财官印全：月支本气与时支本气均属财官印。"""
    dm = chart["day_master"]["stem"]
    yue = ss._god(dm, ss._benqi(chart["pillars"][1]["branch"]))
    shi = ss._god(dm, ss._benqi(chart["pillars"][3]["branch"]))
    pool = ("正财", "偏财", "正官", "正印", "偏印")
    checks = ["月支本气={} 时支本气={}".format(yue, shi)]
    if yue in pool and shi in pool:
        return _res("R-SS-170", "triggered", "福绵绵（原文候选）",
                    "月支本气{}而时支本气{}，合「月主财官印綬全，月时符合福绵绵」。".format(yue, shi), checks)
    return _res("R-SS-170", "not_triggered", "—", "月时本气未同属财官印。", checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 41 条群兴论层规则（R-SS-130..170）。"""
    return [
        rule_dangxing(chart),
        rule_jueqi(chart),
        rule_juxing(chart),
        rule_tingjun_fugui(chart),
        rule_zhongxing_moxing(chart),
        rule_chunsha_wuzhi(chart),
        rule_guanhua_weigui(chart),
        rule_guanlu_fengshang(chart),
        rule_caiwang_yangren(chart),
        rule_liuge_peishen(chart),
        rule_yueling_zhengguan_fengcai(chart),
        rule_caiwang_xingfa(chart),
        rule_caisheng_sha_pinjian(chart),
        rule_shenwang_caiguan_fugui(chart),
        rule_shenwang_caiguan_sun(chart),
        rule_rizuo_caiguan_yueling(chart),
        rule_shenwang_wuyi(chart),
        rule_shenwang_yinwang_pochai(chart),
        rule_guanlu_caicang(chart),
        rule_shacang_guanlu(chart),
        rule_guansha_zhong_zhifu(chart),
        rule_shaguan_gongyin(chart),
        rule_dongxia_tiaohou(chart),
        rule_huoyan_shuiwang_daiyun(chart),
        rule_sifang_fayun(chart),
        rule_sanqiu_chongjian(chart),
        rule_chongpo_tigang(chart),
        rule_caixing_ruku(chart),
        rule_guansha_zhong_budaicai(chart),
        rule_guanxing_changsheng_zai_shi(chart),
        rule_bijie_shangguan_wang(chart),
        rule_qisha_dai_xiaoshen(chart),
        rule_nanzi_xiaoshi(chart, gender=gender),
        rule_nvren_xiaoshi(chart, gender=gender),
        rule_nvming_guanwang_caiwang(chart, gender=gender),
        rule_yinwang_shenwang(chart),
        rule_shuihuo_xiangke(chart),
        rule_nvming_shangguan_wang(chart, gender=gender),
        rule_rizhu_jiri(chart),
        rule_rizhu_xiongri(chart),
        rule_yueshi_caiguan_yin(chart),
    ]
