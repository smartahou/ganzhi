# -*- coding: utf-8 -*-
"""R39: 赋歌层·挈要捷驰玄妙诀（YH-038）规则层（实验）。

只据固定 A 本《渊海子平》原文（不引他书补义）；逐条回链固定段落，标注证据层级：
原文＝底本字面；推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气，中余气不计）；
身旺/身弱取 R15 实验层 G17；阳刃/日刃/日德/魁罡取 R25；特格沿用 indirect_officer / tege；
岁运条文只判原局条件，岁运未联判；金神纳音/桃花/亡神/天月德/胞胎查法表 A 本未载者一律待建模，不补造。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations
from yuanhai.engine import shishen_rules as ss
from yuanhai.engine import xiji_rules as xj
from yuanhai.engine import experimental_r25 as r25
from yuanhai.engine import qunxing_rules as qx

RULES = {
    "R-SS-263": {"paragraph_id": "YH-038-P018", "name": "官杀混杂身弱则贫",
                 "quote": "官杀混杂，身弱则贫。",
                 "level": "原文（条件操作化为推导；身弱取 G17）"},
    "R-SS-264": {"paragraph_id": "YH-038-P020", "name": "官星年月 / 日时",
                 "quote": "年月官星，早年出仕。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-265": {"paragraph_id": "YH-038-P023", "name": "财气遇长生（田肥万顷）",
                 "quote": "财气遇长生，田肥万顷。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-266": {"paragraph_id": "YH-038-P025", "name": "腊月伤官喜见官",
                 "quote": "腊月伤官喜见官。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-267": {"paragraph_id": "YH-038-P026", "name": "破印重伤而祸死",
                 "quote": "破印重伤而祸死。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-268": {"paragraph_id": "YH-038-P030", "name": "火炎水少遇庚辛 / 土重木绝逢壬癸",
                 "quote": "如，火炎水少遇庚辛，休作身旺官轻而取。",
                 "level": "原文（判读提示，条件操作化）"},
    "R-SS-269": {"paragraph_id": "YH-038-P032", "name": "财轻莫逢劫地",
                 "quote": "财轻莫逢劫地。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-270": {"paragraph_id": "YH-038-P036", "name": "身旺偏财必取横财",
                 "quote": "身旺偏财何取，必取横财。",
                 "level": "原文（条件操作化为推导；身旺取 G17）"},
    "R-SS-271": {"paragraph_id": "YH-038-P037", "name": "正财偏劫频见妻灾",
                 "quote": "主捷正财偏劫，频见妻灾。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-272": {"paragraph_id": "YH-038-P038", "name": "劫刃入官杀（臺阁之臣）",
                 "quote": "劫财阳刃入官杀，臺阁之臣。",
                 "level": "原文（条件操作化为推导；阳刃取 R25）"},
    "R-SS-273": {"paragraph_id": "YH-038-P040", "name": "身旺有杀逢印（权断之官）",
                 "quote": "身旺有杀逢印綬，权断之官。",
                 "level": "原文（条件操作化为推导；身旺取 G17）"},
    "R-SS-274": {"paragraph_id": "YH-038-P041", "name": "主弱逢印见财（寻常之客）",
                 "quote": "主弱逢印见财星，寻常之客。",
                 "level": "原文（条件操作化为推导；主弱取 G17）"},
    "R-SS-275": {"paragraph_id": "YH-038-P042", "name": "阳刃伤官有制（掌兵刑）",
                 "quote": "阳刃伤官有制，膺职掌于兵刑。",
                 "level": "原文（条件操作化为推导；阳刃取 R25）"},
    "R-SS-276": {"paragraph_id": "YH-038-P043", "name": "正官正印无伤（出仕）",
                 "quote": "正官正印无伤，出仕牧其士庶。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-277": {"paragraph_id": "YH-038-P047", "name": "子午极尊（黄门之贵）",
                 "quote": "子午为极尊，黄门之贵。",
                 "level": "原文（支对清单，非吉凶）"},
    "R-SS-278": {"paragraph_id": "YH-038-P048", "name": "癸日癸时亥丑 / 壬日壬时寅辰",
                 "quote": "癸日癸时兼亥丑，魁名及第入翰林。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-279": {"paragraph_id": "YH-038-P052", "name": "伤官见官妙入财印",
                 "quote": "伤官见官，妙入财印之地。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-280": {"paragraph_id": "YH-038-P057", "name": "男逢阳刃身弱为奇",
                 "quote": "男逢阳刃，身弱遇之为奇。",
                 "level": "原文（男命口径，条件操作化）"},
    "R-SS-281": {"paragraph_id": "YH-038-P059", "name": "男命刃伤杀得权",
                 "quote": "阳刃、伤官、七杀，男子值之得权。",
                 "level": "原文（男命口径，条件操作化）"},
    "R-SS-282": {"paragraph_id": "YH-038-P061", "name": "杀重有印逢食伤（荣）",
                 "quote": "杀重有印逢食伤，荣而自有。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-283": {"paragraph_id": "YH-038-P062", "name": "正官无印居官不显",
                 "quote": "正官无印，居官不显。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-284": {"paragraph_id": "YH-038-P066", "name": "金弱火强 / 土多水浅",
                 "quote": "金弱火强，土木消溶之匠。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-285": {"paragraph_id": "YH-038-P072", "name": "印旺身强多嗜酒",
                 "quote": "印旺身强多嗜酒。",
                 "level": "原文（条件操作化为推导；身强取 G17）"},
    "R-SS-286": {"paragraph_id": "YH-038-P073", "name": "丁壬妒合犯淫讹",
                 "quote": "丁壬妒合犯淫讹。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-287": {"paragraph_id": "YH-038-P074", "name": "身印俱强平生少病",
                 "quote": "身印俱强，平生少病。",
                 "level": "原文（条件操作化为推导；身强取 G17）"},
    "R-SS-288": {"paragraph_id": "YH-038-P076", "name": "食神生旺胜似财官",
                 "quote": "食神生旺，胜似财官。",
                 "level": "原文（条件操作化为推导；身旺取 G17）"},
    "R-SS-289": {"paragraph_id": "YH-038-P078", "name": "绝食绝财绝官（无限贫穷）",
                 "quote": "绝食、绝财、绝官者，无限贫穷。",
                 "level": "原文（条件操作化为推导）"},
}


def _res(rule_id, status, verdict, detail, checks):
    meta = RULES[rule_id]
    return {"rule_id": rule_id, "name": meta["name"], "paragraph_id": meta["paragraph_id"],
            "quote": meta["quote"], "level": meta["level"], "status": status,
            "verdict": verdict, "detail": detail, "checks": checks}


def _state(chart, idx):
    dm = chart["day_master"]["stem"]
    me = relations.ELEM_OF_GAN[dm]
    return ss.CHANGSHENG[me].get(chart["pillars"][idx]["branch"], "")


def _ren(chart):
    d = r25.detect(chart)
    return bool(d.get("阳刃") or d.get("日刃"))


def rule_guansha_hunza_shenruo(chart):
    """R-SS-263 官杀混杂身弱则贫：正官≥1、七杀≥1、G17 弱。"""
    dm = chart["day_master"]["stem"]
    guan = ss._carriers(chart, dm, qx.GUAN)
    sha = ss._carriers(chart, dm, qx.SHA)
    g17 = ss._g17(chart)
    checks = ["正官={} 七杀={} G17={}".format(len(guan), len(sha), g17)]
    if not (guan and sha):
        return _res("R-SS-263", "not_triggered", "—", "非官杀混杂。", checks)
    if g17 == "欠定":
        return _res("R-SS-263", "indeterminate", "—", "官杀混杂而 G17 欠定。", checks)
    if g17 == "弱":
        return _res("R-SS-263", "triggered", "贫（原文凶候选）",
                    "官杀混杂而身弱，合「官杀混杂，身弱则贫」。", checks)
    return _res("R-SS-263", "not_triggered", "—", "官杀混杂而身不弱（G17={}）。".format(g17), checks)


def rule_guanxing_nianyue_rishi(chart):
    """R-SS-264 官星年月 / 日时：年/月见正官→早年出仕；日/时见正官→晚岁得名。"""
    dm = chart["day_master"]["stem"]
    early, late = [], []
    for p in chart["pillars"]:
        hit = (p["position"] != "日" and ss._god(dm, p["stem"]) == "正官") or \
              (ss._god(dm, ss._benqi(p["branch"])) == "正官")
        if not hit:
            continue
        if p["position"] in ("年", "月"):
            early.append(p["position"])
        else:
            late.append(p["position"])
    checks = ["早年位官=" + ("、".join(early) or "无"), "晚岁位官=" + ("、".join(late) or "无")]
    if early or late:
        parts = []
        if early:
            parts.append("早年出仕")
        if late:
            parts.append("晚岁得名")
        return _res("R-SS-264", "triggered", "；".join(parts) + "（原文候选）",
                    "正官见于{}位，合「年月官星，早年出仕」「日时正贵，晚岁得名」。".format(
                        "、".join(early + late)), checks)
    return _res("R-SS-264", "not_triggered", "—", "四柱不见正官。", checks)


def rule_caiqi_yu_changsheng(chart):
    """R-SS-265 财气遇长生：财载体地支为日主长生位。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    hits = [chart["pillars"][i]["branch"] for i in cai if _state(chart, i) == "长生"]
    checks = ["财载体={} 坐长生={}".format(len(cai), "、".join(hits) or "无")]
    if hits:
        return _res("R-SS-265", "triggered", "田肥万顷（原文候选）",
                    "财坐长生（{}），合「财气遇长生，田肥万顷」。".format("、".join(hits)), checks)
    return _res("R-SS-265", "not_triggered", "—", "财未坐长生。", checks)


def rule_layue_shangguan_jian_guan(chart):
    """R-SS-266 腊月伤官喜见官：月支丑、伤官≥1、正官≥1。"""
    dm = chart["day_master"]["stem"]
    mb = chart["pillars"][1]["branch"]
    shang = ss._carriers(chart, dm, qx.SHANG)
    guan = ss._carriers(chart, dm, qx.GUAN)
    checks = ["月支={} 伤官={} 正官={}".format(mb, len(shang), len(guan))]
    if mb == "丑" and shang and guan:
        return _res("R-SS-266", "triggered", "喜见官（原文候选）",
                    "腊月（丑）伤官{}柱而见正官{}柱，合「腊月伤官喜见官」。".format(len(shang), len(guan)), checks)
    return _res("R-SS-266", "not_triggered", "—", "非腊月伤官见官。", checks)


def rule_po_yin_zhongshang(chart):
    """R-SS-267 破印重伤而祸死：印载体地支被刑冲，且食伤载体≥2。"""
    dm = chart["day_master"]["stem"]
    yin = qx._yin(chart, dm)
    zhi = ss._carriers(chart, dm, qx.SHISHANG)
    broken = []
    for i in yin:
        p = chart["pillars"][i]
        for j, q in enumerate(chart["pillars"]):
            if j == i:
                continue
            if xj._clash(p["branch"], q["branch"]) or xj._xing(p["branch"], q["branch"]):
                broken.append("印支{}受{}支{}刑冲".format(p["branch"], q["position"], q["branch"]))
    checks = ["印载体={} 破印={} 食伤={}".format(len(yin), "、".join(broken) or "无", len(zhi))]
    if broken and len(zhi) >= 2:
        return _res("R-SS-267", "triggered", "祸死（原文凶候选）",
                    "{}而食伤{}柱重伤，合「破印重伤而祸死」。".format("；".join(broken), len(zhi)), checks)
    return _res("R-SS-267", "not_triggered", "—", "未合破印重伤。", checks)


def rule_huoyan_tuzhong_pandu(chart):
    """R-SS-268 火炎水少遇庚辛 / 土重木绝逢壬癸：判读提示。"""
    dm = chart["day_master"]["stem"]
    stems = [p["stem"] for p in chart["pillars"] if p["position"] != "日"]
    huo = qx._elem_hits(chart, "火")
    shui = qx._elem_hits(chart, "水")
    tu = qx._elem_hits(chart, "土")
    mu = qx._elem_hits(chart, "木")
    hits = []
    if len(huo) >= 2 and len(shui) <= 1 and any(s in "庚辛" for s in stems):
        hits.append("火炎水少遇庚辛→休作身旺官轻")
    if len(tu) >= 2 and len(mu) <= 1 and any(s in "壬癸" for s in stems):
        hits.append("土重木绝逢壬癸→难作身旺官轻")
    checks = ["火={} 水={} 土={} 木={} 透干={}".format(len(huo), len(shui), len(tu), len(mu), "".join(stems))]
    if hits:
        return _res("R-SS-268", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文判读提示）",
                    "；".join(hits) + "，合「休作身旺官轻而取」「难作身旺官轻而决」。", checks)
    return _res("R-SS-268", "not_triggered", "—", "未合火炎水少或土重木绝之判读提示。", checks)


def rule_caiqing_mofeng_jiedi(chart):
    """R-SS-269 财轻莫逢劫地：财载体<=1 且比劫载体>=1。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    bj = qx._bijie(chart, dm)
    checks = ["财={} 比劫={}".format(len(cai), len(bj))]
    if len(cai) <= 1 and bj:
        return _res("R-SS-269", "triggered", "莫逢劫地（原文候选）",
                    "财仅{}柱而比劫{}柱，合「财轻莫逢劫地」。".format(len(cai), len(bj)), checks)
    return _res("R-SS-269", "not_triggered", "—", "财不轻或无劫。", checks)


def rule_shenwang_piancai_hengcai(chart):
    """R-SS-270 身旺偏财必取横财：G17 旺且偏财载体>=1。"""
    dm = chart["day_master"]["stem"]
    g17 = ss._g17(chart)
    pc = ss._carriers(chart, dm, ("偏财",))
    checks = ["G17=" + g17, "偏财={}".format(len(pc))]
    if g17 == "欠定":
        return _res("R-SS-270", "indeterminate", "—", "G17 欠定。", checks)
    if g17 == "旺" and pc:
        return _res("R-SS-270", "triggered", "必取横财（原文候选）",
                    "身旺而见偏财{}柱，合「身旺偏财何取，必取横财」。".format(len(pc)), checks)
    return _res("R-SS-270", "not_triggered", "—", "非身旺见偏财。", checks)


def rule_zhengcai_pianjie_qizai(chart):
    """R-SS-271 正财偏劫频见妻灾：正财载体>=1 且劫财载体>=1。"""
    dm = chart["day_master"]["stem"]
    zc = ss._carriers(chart, dm, ("正财",))
    jie = ss._carriers(chart, dm, ("劫财",))
    checks = ["正财={} 劫财={}".format(len(zc), len(jie))]
    if zc and jie:
        return _res("R-SS-271", "triggered", "频见妻灾（原文凶候选）",
                    "正财{}柱而劫财{}柱，合「主捷正财偏劫，频见妻灾」。".format(len(zc), len(jie)), checks)
    return _res("R-SS-271", "not_triggered", "—", "正财与劫财未并见。", checks)


def rule_jieren_ru_guansha(chart):
    """R-SS-272 劫刃入官杀：阳刃/日刃或劫财≥1，且官杀≥1。"""
    dm = chart["day_master"]["stem"]
    ren = _ren(chart)
    jie = ss._carriers(chart, dm, ("劫财",))
    guan = qx._guansha(chart, dm)
    checks = ["阳刃/日刃={} 劫财={} 官杀={}".format(ren, len(jie), len(guan))]
    if (ren or jie) and guan:
        return _res("R-SS-272", "triggered", "臺阁之臣（原文候选）",
                    "劫刃见而官杀{}柱，合「劫财阳刃入官杀，臺阁之臣」。".format(len(guan)), checks)
    return _res("R-SS-272", "not_triggered", "—", "劫刃与官杀未并见。", checks)


def rule_shenwang_yousha_fengyin(chart):
    """R-SS-273 身旺有杀逢印：G17 旺、七杀≥1、印≥1。"""
    dm = chart["day_master"]["stem"]
    g17 = ss._g17(chart)
    sha = ss._carriers(chart, dm, qx.SHA)
    yin = qx._yin(chart, dm)
    checks = ["G17={} 七杀={} 印={}".format(g17, len(sha), len(yin))]
    if not (sha and yin):
        return _res("R-SS-273", "not_triggered", "—", "杀印未并见。", checks)
    if g17 == "欠定":
        return _res("R-SS-273", "indeterminate", "—", "杀印并见而 G17 欠定。", checks)
    if g17 == "旺":
        return _res("R-SS-273", "triggered", "权断之官（原文候选）",
                    "身旺而七杀{}柱逢印{}柱，合「身旺有杀逢印綬，权断之官」。".format(len(sha), len(yin)), checks)
    return _res("R-SS-273", "not_triggered", "—", "身不旺（G17={}）。".format(g17), checks)


def rule_zhu_ruo_fengyin_jiancai(chart):
    """R-SS-274 主弱逢印见财：G17 弱、印≥1、财≥1。"""
    dm = chart["day_master"]["stem"]
    g17 = ss._g17(chart)
    yin = qx._yin(chart, dm)
    cai = qx._cai(chart, dm)
    checks = ["G17={} 印={} 财={}".format(g17, len(yin), len(cai))]
    if not (yin and cai):
        return _res("R-SS-274", "not_triggered", "—", "印财未并见。", checks)
    if g17 == "欠定":
        return _res("R-SS-274", "indeterminate", "—", "印财并见而 G17 欠定。", checks)
    if g17 == "弱":
        return _res("R-SS-274", "triggered", "寻常之客（原文候选）",
                    "主弱而印{}柱见财{}柱，合「主弱逢印见财星，寻常之客」。".format(len(yin), len(cai)), checks)
    return _res("R-SS-274", "not_triggered", "—", "主不弱（G17={}）。".format(g17), checks)


def rule_yangren_shangguan_youzhi(chart):
    """R-SS-275 阳刃伤官有制：阳刃/日刃、伤官≥1、印≥1（印制伤）。"""
    dm = chart["day_master"]["stem"]
    ren = _ren(chart)
    shang = ss._carriers(chart, dm, qx.SHANG)
    yin = qx._yin(chart, dm)
    checks = ["阳刃/日刃={} 伤官={} 印={}".format(ren, len(shang), len(yin))]
    if ren and shang and yin:
        return _res("R-SS-275", "triggered", "掌兵刑（原文候选）",
                    "阳刃见伤官{}柱而有印{}柱制之，合「阳刃伤官有制，膺职掌于兵刑」。".format(len(shang), len(yin)), checks)
    return _res("R-SS-275", "not_triggered", "—", "未合阳刃伤官有制。", checks)


def rule_zhengguan_zhengyin_wushang(chart):
    """R-SS-276 正官正印无伤：正官≥1、正印≥1 且四柱支无刑冲。"""
    dm = chart["day_master"]["stem"]
    guan = ss._carriers(chart, dm, qx.GUAN)
    zyin = ss._carriers(chart, dm, ("正印",))
    xing = qx._branch_pairs(chart, "xing")
    chong = qx._branch_pairs(chart, "chong")
    checks = ["正官={} 正印={} 刑={} 冲={}".format(len(guan), len(zyin), len(xing), len(chong))]
    if guan and zyin and not xing and not chong:
        return _res("R-SS-276", "triggered", "出仕（原文候选）",
                    "正官{}柱、正印{}柱而支无刑冲，合「正官正印无伤，出仕牧其士庶」。".format(len(guan), len(zyin)), checks)
    return _res("R-SS-276", "not_triggered", "—", "官印未并见或支有刑冲。", checks)


def rule_ziwu_jizun(chart):
    """R-SS-277 子午极尊：支见子与午。"""
    branches = ss._branches(chart)
    checks = ["支=" + "、".join(branches)]
    if "子" in branches and "午" in branches:
        return _res("R-SS-277", "triggered", "黄门之贵（原文候选，非吉凶）",
                    "支见子午，合「子午为极尊，黄门之贵」。", checks)
    return _res("R-SS-277", "not_triggered", "—", "支未并见子午。", checks)


def rule_gui_ri_gui_shi_haichou_ren_ri_ren_shi_yinchen(chart):
    """R-SS-278 癸日癸时亥丑 / 壬日壬时寅辰。"""
    dm = chart["day_master"]["stem"]
    hour_stem = chart["pillars"][3]["stem"]
    branches = ss._branches(chart)
    hits = []
    if dm == "癸" and hour_stem == "癸" and "亥" in branches and "丑" in branches:
        hits.append("癸日癸时兼亥丑→魁名及第入翰林")
    if dm == "壬" and hour_stem == "壬" and "寅" in branches and "辰" in branches:
        hits.append("壬日壬时叠寅辰→高爵承恩登御阁")
    checks = ["日主={} 时干={} 支={}".format(dm, hour_stem, "、".join(branches))]
    if hits:
        return _res("R-SS-278", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "。", checks)
    return _res("R-SS-278", "not_triggered", "—", "未合癸日癸时亥丑或壬日壬时寅辰。", checks)


def rule_shangguan_jianguan_ru_caiyin(chart):
    """R-SS-279 伤官见官妙入财印：伤官≥1、正官≥1、且财或印≥1。"""
    dm = chart["day_master"]["stem"]
    shang = ss._carriers(chart, dm, qx.SHANG)
    guan = ss._carriers(chart, dm, qx.GUAN)
    cai = qx._cai(chart, dm)
    yin = qx._yin(chart, dm)
    checks = ["伤官={} 正官={} 财={} 印={}".format(len(shang), len(guan), len(cai), len(yin))]
    if shang and guan and (cai or yin):
        return _res("R-SS-279", "triggered", "妙入财印之地（原文候选）",
                    "伤官见官而财{}柱、印{}柱在局，合「伤官见官，妙入财印之地」。".format(len(cai), len(yin)), checks)
    return _res("R-SS-279", "not_triggered", "—", "非伤官见官入财印。", checks)


def rule_nan_feng_yangren_shenruo(chart, gender="M"):
    """R-SS-280 男逢阳刃身弱为奇：男命、阳刃/日刃、G17 弱。"""
    if gender != "M":
        return _res("R-SS-280", "not_applicable", "—", "原文言男命，女命不适用。", [])
    ren = _ren(chart)
    g17 = ss._g17(chart)
    checks = ["阳刃/日刃={} G17={}".format(ren, g17)]
    if not ren:
        return _res("R-SS-280", "not_triggered", "—", "无阳刃/日刃。", checks)
    if g17 == "欠定":
        return _res("R-SS-280", "indeterminate", "—", "有阳刃而 G17 欠定。", checks)
    if g17 == "弱":
        return _res("R-SS-280", "triggered", "为奇（原文候选）",
                    "男命阳刃而身弱，合「男逢阳刃，身弱遇之为奇」。", checks)
    return _res("R-SS-280", "not_triggered", "—", "有阳刃而身不弱（G17={}）。".format(g17), checks)


def rule_nanming_renshangsha_dequan(chart, gender="M"):
    """R-SS-281 男命刃伤杀得权：男命、阳刃/日刃、伤官≥1、七杀≥1。"""
    if gender != "M":
        return _res("R-SS-281", "not_applicable", "—", "原文言男子，女命不适用。", [])
    dm = chart["day_master"]["stem"]
    ren = _ren(chart)
    shang = ss._carriers(chart, dm, qx.SHANG)
    sha = ss._carriers(chart, dm, qx.SHA)
    checks = ["阳刃/日刃={} 伤官={} 七杀={}".format(ren, len(shang), len(sha))]
    if ren and shang and sha:
        return _res("R-SS-281", "triggered", "得权（原文候选）",
                    "男命阳刃、伤官{}柱、七杀{}柱并见，合「阳刃、伤官、七杀，男子值之得权」。".format(len(shang), len(sha)), checks)
    return _res("R-SS-281", "not_triggered", "—", "未合刃伤杀并见。", checks)


def rule_shazhong_youyin_feng_shishang(chart):
    """R-SS-282 杀重有印逢食伤：七杀≥2、印≥1、食伤≥1。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, qx.SHA)
    yin = qx._yin(chart, dm)
    zhi = ss._carriers(chart, dm, qx.SHISHANG)
    checks = ["七杀={} 印={} 食伤={}".format(len(sha), len(yin), len(zhi))]
    if len(sha) >= 2 and yin and zhi:
        return _res("R-SS-282", "triggered", "荣而自有（原文候选）",
                    "七杀{}柱、印{}柱、食伤{}柱并见，合「杀重有印逢食伤，荣而自有」。".format(len(sha), len(yin), len(zhi)), checks)
    return _res("R-SS-282", "not_triggered", "—", "未合杀重有印逢食伤。", checks)


def rule_zhengguan_wuyin(chart):
    """R-SS-283 正官无印居官不显：正官≥1 且印=0。"""
    dm = chart["day_master"]["stem"]
    guan = ss._carriers(chart, dm, qx.GUAN)
    yin = qx._yin(chart, dm)
    checks = ["正官={} 印={}".format(len(guan), len(yin))]
    if guan and not yin:
        return _res("R-SS-283", "triggered", "居官不显（原文候选）",
                    "正官{}柱而无印，合「正官无印，居官不显」。".format(len(guan)), checks)
    return _res("R-SS-283", "not_triggered", "—", "无正官或有印。", checks)


def rule_jinruo_huoqiang_tuduoshuiqian(chart):
    """R-SS-284 金弱火强 / 土多水浅。"""
    jin = qx._elem_hits(chart, "金")
    huo = qx._elem_hits(chart, "火")
    tu = qx._elem_hits(chart, "土")
    shui = qx._elem_hits(chart, "水")
    hits = []
    if len(jin) <= 1 and len(huo) >= 2:
        hits.append("金弱火强→土木消溶之匠")
    if len(tu) >= 2 and len(shui) <= 1:
        hits.append("土多水浅→行商针线之工")
    checks = ["金={} 火={} 土={} 水={}".format(len(jin), len(huo), len(tu), len(shui))]
    if hits:
        return _res("R-SS-284", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「金弱火强，土木消溶之匠」「土多水浅，行商针线之工」。", checks)
    return _res("R-SS-284", "not_triggered", "—", "未合金弱火强或土多水浅。", checks)


def rule_yinwang_shenqiang_shijiu(chart):
    """R-SS-285 印旺身强多嗜酒：印≥2 且 G17 旺。"""
    dm = chart["day_master"]["stem"]
    yin = qx._yin(chart, dm)
    g17 = ss._g17(chart)
    checks = ["印={} G17={}".format(len(yin), g17)]
    if len(yin) >= 2 and g17 == "旺":
        return _res("R-SS-285", "triggered", "多嗜酒（原文候选）",
                    "印{}柱而身强，合「印旺身强多嗜酒」。".format(len(yin)), checks)
    return _res("R-SS-285", "not_triggered", "—", "未合印旺身强。", checks)


def rule_dingren_duhe(chart):
    """R-SS-286 丁壬妒合：四干见丁与壬。"""
    stems = ss._stems(chart)
    checks = ["四干=" + "".join(stems)]
    if "丁" in stems and "壬" in stems:
        return _res("R-SS-286", "triggered", "犯淫讹（原文候选）",
                    "四干见丁壬，合「丁壬妒合犯淫讹」。", checks)
    return _res("R-SS-286", "not_triggered", "—", "四干未并见丁壬。", checks)


def rule_shen_yin_juqiang_shaobing(chart):
    """R-SS-287 身印俱强平生少病：G17 旺且印≥1。"""
    dm = chart["day_master"]["stem"]
    yin = qx._yin(chart, dm)
    g17 = ss._g17(chart)
    checks = ["G17=" + g17, "印={}".format(len(yin))]
    if g17 == "旺" and yin:
        return _res("R-SS-287", "triggered", "平生少病（原文候选）",
                    "身强而印{}柱，合「身印俱强，平生少病」。".format(len(yin)), checks)
    return _res("R-SS-287", "not_triggered", "—", "非身印俱强。", checks)


def rule_shishen_shengwang_sheng_caiguan(chart):
    """R-SS-288 食神生旺胜似财官：食神≥1 且 G17 旺。"""
    dm = chart["day_master"]["stem"]
    shi = ss._carriers(chart, dm, qx.SHI)
    g17 = ss._g17(chart)
    checks = ["食神={} G17={}".format(len(shi), g17)]
    if shi and g17 == "旺":
        return _res("R-SS-288", "triggered", "胜似财官（原文候选）",
                    "食神{}柱而生旺（G17 旺），合「食神生旺，胜似财官」。".format(len(shi)), checks)
    return _res("R-SS-288", "not_triggered", "—", "无食神或身不旺。", checks)


def rule_jueshi_juecai_jueguan(chart):
    """R-SS-289 绝食绝财绝官：食神=0、财=0、官杀=0。"""
    dm = chart["day_master"]["stem"]
    shi = ss._carriers(chart, dm, qx.SHI)
    cai = qx._cai(chart, dm)
    guan = qx._guansha(chart, dm)
    checks = ["食神={} 财={} 官杀={}".format(len(shi), len(cai), len(guan))]
    if not shi and not cai and not guan:
        return _res("R-SS-289", "triggered", "无限贫穷（原文凶候选）",
                    "食神、财、官杀俱无，合「绝食、绝财、绝官者，无限贫穷」。", checks)
    return _res("R-SS-289", "not_triggered", "—", "食财官未俱绝。", checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 27 条挈要捷驰玄妙诀层规则（R-SS-263..289）。"""
    return [
        rule_guansha_hunza_shenruo(chart),
        rule_guanxing_nianyue_rishi(chart),
        rule_caiqi_yu_changsheng(chart),
        rule_layue_shangguan_jian_guan(chart),
        rule_po_yin_zhongshang(chart),
        rule_huoyan_tuzhong_pandu(chart),
        rule_caiqing_mofeng_jiedi(chart),
        rule_shenwang_piancai_hengcai(chart),
        rule_zhengcai_pianjie_qizai(chart),
        rule_jieren_ru_guansha(chart),
        rule_shenwang_yousha_fengyin(chart),
        rule_zhu_ruo_fengyin_jiancai(chart),
        rule_yangren_shangguan_youzhi(chart),
        rule_zhengguan_zhengyin_wushang(chart),
        rule_ziwu_jizun(chart),
        rule_gui_ri_gui_shi_haichou_ren_ri_ren_shi_yinchen(chart),
        rule_shangguan_jianguan_ru_caiyin(chart),
        rule_nan_feng_yangren_shenruo(chart, gender=gender),
        rule_nanming_renshangsha_dequan(chart, gender=gender),
        rule_shazhong_youyin_feng_shishang(chart),
        rule_zhengguan_wuyin(chart),
        rule_jinruo_huoqiang_tuduoshuiqian(chart),
        rule_yinwang_shenqiang_shijiu(chart),
        rule_dingren_duhe(chart),
        rule_shen_yin_juqiang_shaobing(chart),
        rule_shishen_shengwang_sheng_caiguan(chart),
        rule_jueshi_juecai_jueguan(chart),
    ]
