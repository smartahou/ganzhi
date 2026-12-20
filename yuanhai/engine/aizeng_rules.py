# -*- coding: utf-8 -*-
"""R36: 赋歌层·爱憎赋（YH-036）规则层（实验）。

只据固定 A 本《渊海子平》原文（不引他书补义）；逐条回链固定段落，标注证据层级：
原文＝底本字面；推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气，中余气不计）；
身旺/身弱取 R15 实验层 G17；阳刃/日刃取 R25；十二长生取 ss.CHANGSHENG；禄位取 xj.LU；
岁运条文只判原局条件，岁运未联判；神煞查法表 A 本未载者一律待建模，不补造。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations
from yuanhai.engine import shishen_rules as ss
from yuanhai.engine import xiji_rules as xj
from yuanhai.engine import experimental_r25 as r25
from yuanhai.engine import qunxing_rules as qx
from yuanhai.engine.zalun_rules import GAN_HE, LIUHE

SHENGWANG = ("长生", "临官", "帝旺")
SHUAIPAI = ("衰", "病", "死", "墓", "绝")

RULES = {
    "R-SS-171": {"paragraph_id": "YH-036-P003", "name": "木火相生文章",
                 "quote": "锦绣文章，火木合于性情。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-172": {"paragraph_id": "YH-036-P010", "name": "日坐长生 / 衰败",
                 "quote": "长生，招君子之可爱。",
                 "level": "原文（日支十二运操作化）"},
    "R-SS-173": {"paragraph_id": "YH-036-P013", "name": "五行相生（为孝为忠）",
                 "quote": "五行相生兮，为孝为忠。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-174": {"paragraph_id": "YH-036-P014", "name": "印綬在刑冲之内",
                 "quote": "印綬在刑冲之内，心乱身忘。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-175": {"paragraph_id": "YH-036-P015", "name": "日时居墓库",
                 "quote": "日时居墓库之中，忧多乐少。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-176": {"paragraph_id": "YH-036-P016", "name": "日干旺弱（灾咎寡 / 困弱）",
                 "quote": "日干旺，而灾咎寡。",
                 "level": "原文（条件操作化为推导；旺弱取 G17）"},
    "R-SS-177": {"paragraph_id": "YH-036-P017", "name": "财命衰（惆悵多）",
                 "quote": "财命衰，而惆悵多。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-178": {"paragraph_id": "YH-036-P018", "name": "旺处遭刑",
                 "quote": "衣食奔波，旺处遭刑。",
                 "level": "原文（条件操作化为推导；旺取 G17）"},
    "R-SS-179": {"paragraph_id": "YH-036-P026", "name": "本主得生（利名称遂）",
                 "quote": "本主得生，利名称遂。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-180": {"paragraph_id": "YH-036-P027", "name": "三合六合（吉重祸轻 / 交关得利）",
                 "quote": "三合六合，逢之吉重祸轻。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-181": {"paragraph_id": "YH-036-P028", "name": "七杀四凶（祸深福浅）",
                 "quote": "七杀四凶，遇之祸深福浅。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-182": {"paragraph_id": "YH-036-P030", "name": "合财（广置根基）",
                 "quote": "广置根基，必是合财之地。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-183": {"paragraph_id": "YH-036-P034", "name": "财官俱旺（显达仕途）",
                 "quote": "财官俱旺，应显达于仕途。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-184": {"paragraph_id": "YH-036-P035", "name": "财食均（岂淹留于白屋）",
                 "quote": "财食均縈，岂淹留于白屋。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-185": {"paragraph_id": "YH-036-P036", "name": "禄入聚生之地（富贵可知）",
                 "quote": "禄入聚生之地，富贵可知。",
                 "level": "原文（日干禄位操作化）"},
    "R-SS-186": {"paragraph_id": "YH-036-P039", "name": "财官带禄朝元（安然获福）",
                 "quote": "财官带禄朝元，定主安然获福。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-187": {"paragraph_id": "YH-036-P040", "name": "月衰时旺（早岁丰肥）",
                 "quote": "月衰时旺，早岁丰肥。",
                 "level": "原文（月支/时支十二运操作化）"},
    "R-SS-188": {"paragraph_id": "YH-036-P041", "name": "木重土轻（终身漂荡）",
                 "quote": "木重土轻，终身漂荡。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-189": {"paragraph_id": "YH-036-P042", "name": "旺处逢财（市廛之利）",
                 "quote": "惯取市廛之利，必因旺处逢财。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-190": {"paragraph_id": "YH-036-P043", "name": "刑冲见贵（显达成家）",
                 "quote": "忽然显达成家，定是刑冲见贵。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-191": {"paragraph_id": "YH-036-P049", "name": "劫刃（凶 / 鄙吝机关）",
                 "quote": "凶，莫凶于劫刃。",
                 "level": "原文（条件操作化为推导；阳刃取 R25）"},
    "R-SS-192": {"paragraph_id": "YH-036-P055", "name": "绝处逢财（妻子难谐老）",
                 "quote": "绝处逢财，妻子应难谐老。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-193": {"paragraph_id": "YH-036-P058", "name": "四柱遇绝刑伤",
                 "quote": "或，行四柱遇绝，三命刑伤，未免徒绞之刑，难逃黥面之苦。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-194": {"paragraph_id": "YH-036-P062", "name": "偏官劫刃（恃势倚霸）",
                 "quote": "好恃势倚霸之辈，犯偏官劫刃之权。",
                 "level": "原文（性情描述，条件操作化）"},
    "R-SS-195": {"paragraph_id": "YH-036-P064", "name": "壬癸谋略 / 丙丁威猛",
                 "quote": "谋略大因于壬癸。",
                 "level": "原文（性情描述，条件操作化）"},
    "R-SS-196": {"paragraph_id": "YH-036-P068", "name": "甲乙仁慈 / 庚辛果断",
                 "quote": "甲乙顺而仁慈大量。",
                 "level": "原文（性情描述，日主口径）"},
    "R-SS-197": {"paragraph_id": "YH-036-P070", "name": "火盛燥败 / 金多隐忍",
                 "quote": "燥败火盛须疑。",
                 "level": "原文（性情描述，条件操作化）"},
    "R-SS-198": {"paragraph_id": "YH-036-P073", "name": "安静贤俊（无刑冲）",
                 "quote": "安静者，贤俊。",
                 "level": "原文（性情描述，条件操作化）"},
    "R-SS-199": {"paragraph_id": "YH-036-P084", "name": "冠带业大（日支冠带）",
                 "quote": "或居冠带之下，业大财奇。",
                 "level": "原文（日支十二运操作化）"},
    "R-SS-200": {"paragraph_id": "YH-036-P086", "name": "吉配干支对（己未甲午等四对）",
                 "quote": "若，己未见甲午为祥，壬申见丁巳为瑞。",
                 "level": "原文（干支对清单，非吉凶）"},
    "R-SS-201": {"paragraph_id": "YH-036-P101", "name": "生时旺气朝元（晚福）",
                 "quote": "生时旺气朝元，必有晚福。",
                 "level": "原文（时支十二运操作化）"},
    "R-SS-202": {"paragraph_id": "YH-036-P054", "name": "自刑（危疑自刑）",
                 "quote": "穷途逢劫，危疑必犯于自刑。",
                 "level": "原文（条件操作化为推导）"},
}

JI_PAIRS = (("己未", "甲午", "祥"), ("壬申", "丁巳", "瑞"),
            ("壬子", "丙午", "光风儒雅"), ("辛酉", "丙申", "俊秀荣华"))


def _res(rule_id, status, verdict, detail, checks):
    meta = RULES[rule_id]
    return {"rule_id": rule_id, "name": meta["name"], "paragraph_id": meta["paragraph_id"],
            "quote": meta["quote"], "level": meta["level"], "status": status,
            "verdict": verdict, "detail": detail, "checks": checks}


def _day_gz(chart):
    d = chart["pillars"][2]
    return d["stem"] + d["branch"]


def _state(chart, idx):
    """柱 idx 地支相对日主的十二运状态。"""
    dm = chart["day_master"]["stem"]
    me = relations.ELEM_OF_GAN[dm]
    return ss.CHANGSHENG[me].get(chart["pillars"][idx]["branch"], "")


def _jue_branches(dm):
    me = relations.ELEM_OF_GAN[dm]
    return [b for b, st in ss.CHANGSHENG[me].items() if st == "绝"]


def rule_muhuo_wenzhang(chart):
    """R-SS-171 木火相生文章：木五行与火五行并见。"""
    mu = qx._elem_hits(chart, "木")
    huo = qx._elem_hits(chart, "火")
    checks = ["木={} 火={}".format(len(mu), len(huo))]
    if mu and huo:
        return _res("R-SS-171", "triggered", "锦绣文章（原文候选）",
                    "木{}见、火{}见，木火相生，合「锦绣文章，火木合于性情」。".format(len(mu), len(huo)), checks)
    return _res("R-SS-171", "not_triggered", "—", "木火未并见。", checks)


def rule_rizuo_changsheng_shuaipai(chart):
    """R-SS-172 日坐长生 / 衰败：日支相对日主十二运。"""
    st = _state(chart, 2)
    checks = ["日支=" + chart["pillars"][2]["branch"], "十二运=" + st]
    if st == "长生":
        return _res("R-SS-172", "triggered", "招君子之可爱（原文候选）",
                    "日坐长生（{}），合「长生，招君子之可爱」。".format(st), checks)
    if st in SHUAIPAI:
        return _res("R-SS-172", "triggered", "遇小人之憎嫌（原文凶候选）",
                    "日坐{}（衰败），合「衰败，遇小人之憎嫌」。".format(st), checks)
    return _res("R-SS-172", "not_triggered", "—", "日支十二运为{}，非长生亦非衰败。".format(st), checks)


def rule_wuxing_xiangsheng(chart):
    """R-SS-173 五行相生：八字五行（干+支本气）有相生对且无相剋对。"""
    elems = [relations.ELEM_OF_GAN[p["stem"]] for p in chart["pillars"]]
    elems += [relations.ELEM_OF_GAN[ss._benqi(p["branch"])] for p in chart["pillars"]]
    sheng = ke = 0
    for i in range(len(elems)):
        for j in range(i + 1, len(elems)):
            a, b = elems[i], elems[j]
            if relations.SHENG.get(a) == b or relations.SHENG.get(b) == a:
                sheng += 1
            elif relations.KE.get(a) == b or relations.KE.get(b) == a:
                ke += 1
    checks = ["相生对={} 相剋对={}".format(sheng, ke)]
    if sheng >= 1 and ke == 0:
        return _res("R-SS-173", "triggered", "为孝为忠（原文候选）",
                    "八字五行相生对{}而无相剋对，合「五行相生兮，为孝为忠」。".format(sheng), checks)
    return _res("R-SS-173", "not_triggered", "—", "五行有相剋对或无相生对。", checks)


def rule_yin_shou_xingchong(chart):
    """R-SS-174 印綬在刑冲之内：印载体地支被别支刑或冲。"""
    dm = chart["day_master"]["stem"]
    yin = qx._yin(chart, dm)
    hits = []
    for i in yin:
        p = chart["pillars"][i]
        for j, q in enumerate(chart["pillars"]):
            if j == i:
                continue
            if xj._clash(p["branch"], q["branch"]):
                hits.append("印支{}被{}支{}冲".format(p["branch"], q["position"], q["branch"]))
            if xj._xing(p["branch"], q["branch"]):
                hits.append("印支{}与{}支{}刑".format(p["branch"], q["position"], q["branch"]))
    checks = ["印载体={} 刑冲命中={}".format(len(yin), "、".join(hits) or "无")]
    if hits:
        return _res("R-SS-174", "triggered", "心乱身忘（原文候选）",
                    "{}，合「印綬在刑冲之内，心乱身忘」。".format("；".join(hits)), checks)
    return _res("R-SS-174", "not_triggered", "—", "印载体未受刑冲或无印。", checks)


def rule_rishi_muku(chart):
    """R-SS-175 日时居墓库：日支或时支为辰戌丑未。"""
    ri = chart["pillars"][2]["branch"]
    shi = chart["pillars"][3]["branch"]
    hits = [label + b for label, b in (("日支", ri), ("时支", shi)) if b in qx.KU]
    checks = ["日支={} 时支={}".format(ri, shi)]
    if hits:
        return _res("R-SS-175", "triggered", "忧多乐少（原文候选）",
                    "{}居墓库，合「日时居墓库之中，忧多乐少」。".format("、".join(hits)), checks)
    return _res("R-SS-175", "not_triggered", "—", "日时支非辰戌丑未。", checks)


def rule_rgan_wangruo(chart):
    """R-SS-176 日干旺弱：G17 旺→灾咎寡；弱→困弱。"""
    g17 = ss._g17(chart)
    checks = ["G17=" + g17]
    if g17 == "欠定":
        return _res("R-SS-176", "indeterminate", "—", "G17 欠定。", checks)
    if g17 == "旺":
        return _res("R-SS-176", "triggered", "日干旺，灾咎寡 / 吉莫吉于刚强（原文吉候选）",
                    "G17 旺，合「日干旺，而灾咎寡」「吉，莫吉于刚强」。", checks)
    return _res("R-SS-176", "triggered", "日干困弱（原文凶候选）",
                "G17 弱，合「日干困弱，伯牛敢怨苍穹」。", checks)


def rule_caiming_shuai(chart):
    """R-SS-177 财命衰：财载体=0。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    checks = ["财载体={}".format(len(cai))]
    if not cai:
        return _res("R-SS-177", "triggered", "惆悵多（原文候选）",
                    "原局无财载体，合「财命衰，而惆悵多」。", checks)
    return _res("R-SS-177", "not_triggered", "—", "原局有财载体。", checks)


def rule_wangchu_zaoxing(chart):
    """R-SS-178 旺处遭刑：G17 旺且支有相刑对。"""
    g17 = ss._g17(chart)
    xing = qx._branch_pairs(chart, "xing")
    checks = ["G17=" + g17, "刑对=" + ("、".join(xing) or "无")]
    if g17 == "欠定":
        return _res("R-SS-178", "indeterminate", "—", "G17 欠定。", checks)
    if g17 == "旺" and xing:
        return _res("R-SS-178", "triggered", "衣食奔波（原文候选）",
                    "身旺而支刑（{}），合「衣食奔波，旺处遭刑」。".format("、".join(xing)), checks)
    return _res("R-SS-178", "not_triggered", "—", "非「旺处遭刑」。", checks)


def rule_benzhu_desheng(chart):
    """R-SS-179 本主得生：印载体>=1。"""
    dm = chart["day_master"]["stem"]
    yin = qx._yin(chart, dm)
    checks = ["印载体={}".format(len(yin))]
    if yin:
        return _res("R-SS-179", "triggered", "利名称遂（原文候选）",
                    "印载体{}柱生身，合「本主得生，利名称遂」。".format(len(yin)), checks)
    return _res("R-SS-179", "not_triggered", "—", "原局无印载体。", checks)


def rule_sanhe_liuhe(chart):
    """R-SS-180 三合六合：支见六合或三合局全。"""
    branches = ss._branches(chart)
    hits = []
    for i in range(len(branches)):
        for j in range(i + 1, len(branches)):
            if LIUHE.get(branches[i]) == branches[j]:
                hits.append("{}合{}".format(branches[i], branches[j]))
    for trio, _e in xj.SANHE:
        if all(b in branches for b in trio):
            hits.append("三合" + trio)
    checks = ["合=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-180", "triggered", "吉重祸轻 / 交关得利（原文候选）",
                    "支见{}，合「三合六合，逢之吉重祸轻」「欲取交关利息，须寻六合相扶」。".format("、".join(hits)), checks)
    return _res("R-SS-180", "not_triggered", "—", "支无六合三合。", checks)


def rule_qisha_huoshen(chart):
    """R-SS-181 七杀四凶：七杀载体>=1。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, qx.SHA)
    checks = ["七杀载体={}".format(len(sha))]
    if sha:
        return _res("R-SS-181", "triggered", "祸深福浅（原文凶候选）",
                    "七杀载体{}柱，合「七杀四凶，遇之祸深福浅」。".format(len(sha)), checks)
    return _res("R-SS-181", "not_triggered", "—", "原局无七杀载体。", checks)


def rule_hecai(chart):
    """R-SS-182 合财：财星透干与日干五合，或财支与日支六合。"""
    dm = chart["day_master"]["stem"]
    hits = []
    for p in qx._tou_gan(chart, dm, qx.CAI):
        if GAN_HE.get(dm) == p["stem"]:
            hits.append("{}干{}合日干{}".format(p["position"], p["stem"], dm))
    day_b = chart["pillars"][2]["branch"]
    for p in chart["pillars"]:
        if p["position"] == "日":
            continue
        if ss._god(dm, ss._benqi(p["branch"])) in qx.CAI and LIUHE.get(day_b) == p["branch"]:
            hits.append("{}支{}合日支{}".format(p["position"], p["branch"], day_b))
    checks = ["合财=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-182", "triggered", "广置根基（原文候选）",
                    "{}，合「广置根基，必是合财之地」。".format("；".join(hits)), checks)
    return _res("R-SS-182", "not_triggered", "—", "财未与日干/日支相合。", checks)


def rule_caiguan_juwang(chart):
    """R-SS-183 财官俱旺：财>=2且官杀>=1，或财>=1且官杀>=2。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    guan = qx._guansha(chart, dm)
    checks = ["财={} 官杀={}".format(len(cai), len(guan))]
    if (len(cai) >= 2 and guan) or (cai and len(guan) >= 2):
        return _res("R-SS-183", "triggered", "显达于仕途（原文候选）",
                    "财{}柱、官杀{}柱，合「财官俱旺，应显达于仕途」。".format(len(cai), len(guan)), checks)
    return _res("R-SS-183", "not_triggered", "—", "财官未俱旺。", checks)


def rule_caishi_jun(chart):
    """R-SS-184 财食均：财>=1且食神>=1。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    shi = ss._carriers(chart, dm, qx.SHI)
    checks = ["财={} 食神={}".format(len(cai), len(shi))]
    if cai and shi:
        return _res("R-SS-184", "triggered", "岂淹留于白屋（原文候选）",
                    "财{}柱而食神{}柱，合「财食均縈，岂淹留于白屋」。".format(len(cai), len(shi)), checks)
    return _res("R-SS-184", "not_triggered", "—", "财食未均见。", checks)


def rule_lu_rusheng(chart):
    """R-SS-185 禄入聚生：四柱支见日干禄位。"""
    dm = chart["day_master"]["stem"]
    lu = xj.LU[dm]
    branches = ss._branches(chart)
    checks = ["日干禄位={} 支见={}".format(lu, lu in branches)]
    if lu in branches:
        return _res("R-SS-185", "triggered", "富贵可知（原文候选）",
                    "支见日干{}禄位{}，合「禄入聚生之地，富贵可知」。".format(dm, lu), checks)
    return _res("R-SS-185", "not_triggered", "—", "支不见日干禄位。", checks)


def rule_caiguan_dailu_chaoyuan(chart):
    """R-SS-186 财官带禄朝元：财或官杀透干且坐支为日干禄位。"""
    dm = chart["day_master"]["stem"]
    lu = xj.LU[dm]
    hits = []
    for p in chart["pillars"]:
        if p["position"] == "日":
            continue
        if ss._god(dm, p["stem"]) in (qx.CAI + qx.GUANSHA) and p["branch"] == lu:
            hits.append("{}柱{}{}（{}坐禄）".format(p["position"], p["stem"], p["branch"], ss._god(dm, p["stem"])))
    checks = ["日干禄位={} 命中={}".format(lu, "、".join(hits) or "无")]
    if hits:
        return _res("R-SS-186", "triggered", "安然获福（原文候选）",
                    "{}，合「财官带禄朝元，定主安然获福」。".format("；".join(hits)), checks)
    return _res("R-SS-186", "not_triggered", "—", "无财官透干坐日干禄位。", checks)


def rule_yueshuai_shiwang(chart):
    """R-SS-187 月衰时旺：月支十二运衰败而时支旺地。"""
    ys = _state(chart, 1)
    hs = _state(chart, 3)
    checks = ["月支运={} 时支运={}".format(ys, hs)]
    if ys in SHUAIPAI and hs in SHENGWANG:
        return _res("R-SS-187", "triggered", "早岁丰肥（原文候选）",
                    "月支{}而时支{}，合「月衰时旺，早岁丰肥」。".format(ys, hs), checks)
    return _res("R-SS-187", "not_triggered", "—", "未合「月衰时旺」。", checks)


def rule_muzhong_tuqing(chart):
    """R-SS-188 木重土轻：木五行>=3且土<=1。"""
    mu = qx._elem_hits(chart, "木")
    tu = qx._elem_hits(chart, "土")
    checks = ["木={} 土={}".format(len(mu), len(tu))]
    if len(mu) >= 3 and len(tu) <= 1:
        return _res("R-SS-188", "triggered", "终身漂荡（原文候选）",
                    "木{}见而土{}见，合「木重土轻，终身漂荡」。".format(len(mu), len(tu)), checks)
    return _res("R-SS-188", "not_triggered", "—", "未合「木重土轻」。", checks)


def rule_wangchu_fengcai(chart):
    """R-SS-189 旺处逢财：财载体地支为日主临官或帝旺位。"""
    dm = chart["day_master"]["stem"]
    me = relations.ELEM_OF_GAN[dm]
    cai = qx._cai(chart, dm)
    hits = ["{}支{}（{}）".format(chart["pillars"][i]["position"], chart["pillars"][i]["branch"],
                                  ss.CHANGSHENG[me].get(chart["pillars"][i]["branch"], ""))
            for i in cai if ss.CHANGSHENG[me].get(chart["pillars"][i]["branch"]) in ("临官", "帝旺")]
    checks = ["财载体={} 旺处财={}".format(len(cai), "、".join(hits) or "无")]
    if hits:
        return _res("R-SS-189", "triggered", "市廛之利（原文候选）",
                    "财坐旺处（{}），合「惯取市廛之利，必因旺处逢财」。".format("、".join(hits)), checks)
    return _res("R-SS-189", "not_triggered", "—", "财未坐临官帝旺。", checks)


def rule_xingchong_jiangui(chart):
    """R-SS-190 刑冲见贵：支有刑或冲且官杀载体>=1。"""
    dm = chart["day_master"]["stem"]
    xing = qx._branch_pairs(chart, "xing")
    chong = qx._branch_pairs(chart, "chong")
    guan = qx._guansha(chart, dm)
    checks = ["刑对={} 冲对={} 官杀={}".format(len(xing), len(chong), len(guan))]
    if (xing or chong) and guan:
        return _res("R-SS-190", "triggered", "显达成家（原文候选）",
                    "支见刑冲（{}）而官杀{}柱，合「忽然显达成家，定是刑冲见贵」。".format(
                        "、".join(xing + chong), len(guan)), checks)
    return _res("R-SS-190", "not_triggered", "—", "无刑冲或无官杀。", checks)


def rule_jieren(chart):
    """R-SS-191 劫刃：阳刃/日刃见，或劫财载体>=2。"""
    dm = chart["day_master"]["stem"]
    d = r25.detect(chart)
    ren = bool(d.get("阳刃") or d.get("日刃"))
    jie = ss._carriers(chart, dm, ("劫财",))
    checks = ["阳刃/日刃={} 劫财={}".format(ren, len(jie))]
    if ren or len(jie) >= 2:
        return _res("R-SS-191", "triggered", "凶莫凶于劫刃 / 鄙吝机关（原文凶候选，性情）",
                    "阳刃/日刃={}、劫财{}柱，合「凶，莫凶于劫刃」「劫刃生鄙吝之慳」。".format(ren, len(jie)), checks)
    return _res("R-SS-191", "not_triggered", "—", "未见阳刃/日刃或劫财重。", checks)


def rule_juechu_fengcai(chart):
    """R-SS-192 绝处逢财：财载体地支为日主五行绝位。"""
    dm = chart["day_master"]["stem"]
    jue = _jue_branches(dm)
    cai = qx._cai(chart, dm)
    hits = ["{}支{}".format(chart["pillars"][i]["position"], chart["pillars"][i]["branch"])
            for i in cai if chart["pillars"][i]["branch"] in jue]
    checks = ["日主绝位={} 财坐绝={}".format("".join(jue), "、".join(hits) or "无")]
    if hits:
        return _res("R-SS-192", "triggered", "妻子应难谐老（原文候选）",
                    "财坐日主绝位（{}），合「绝处逢财，妻子应难谐老」。".format("、".join(hits)), checks)
    return _res("R-SS-192", "not_triggered", "—", "财未坐绝地。", checks)


def rule_sizhu_yujue_xingshang(chart):
    """R-SS-193 四柱遇绝刑伤：支见日主绝位且支有相刑。"""
    dm = chart["day_master"]["stem"]
    jue = _jue_branches(dm)
    branches = ss._branches(chart)
    jue_hits = [b for b in branches if b in jue]
    xing = qx._branch_pairs(chart, "xing")
    checks = ["绝位支={} 刑对={}".format("、".join(jue_hits) or "无", "、".join(xing) or "无")]
    if jue_hits and xing:
        return _res("R-SS-193", "triggered", "徒绞黥面（原文凶候选）",
                    "四柱见绝（{}）而支有刑（{}），合「行四柱遇绝，三命刑伤」。".format(
                        "、".join(jue_hits), "、".join(xing)), checks)
    return _res("R-SS-193", "not_triggered", "—", "未合「遇绝且刑伤」。", checks)


def rule_pianguan_jieren_xingqing(chart):
    """R-SS-194 偏官劫刃性情：七杀>=1且（阳刃/日刃或劫财>=1）。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, qx.SHA)
    d = r25.detect(chart)
    ren = bool(d.get("阳刃") or d.get("日刃"))
    jie = ss._carriers(chart, dm, ("劫财",))
    checks = ["七杀={} 阳刃/日刃={} 劫财={}".format(len(sha), ren, len(jie))]
    if sha and (ren or jie):
        return _res("R-SS-194", "triggered", "恃势倚霸（原文性情）",
                    "七杀{}柱而劫刃见，合「好恃势倚霸之辈，犯偏官劫刃之权」。".format(len(sha)), checks)
    return _res("R-SS-194", "not_triggered", "—", "七杀未与劫刃并见。", checks)


def rule_renkui_moulue_bingding_weimeng(chart):
    """R-SS-195 壬癸谋略 / 丙丁威猛：四干见壬癸或丙丁。"""
    stems = ss._stems(chart)
    hits = []
    if any(s in "壬癸" for s in stems):
        hits.append("见壬癸→谋略")
    if any(s in "丙丁" for s in stems):
        hits.append("见丙丁→威猛")
    checks = ["四干=" + "".join(stems)]
    if hits:
        return _res("R-SS-195", "triggered", "；".join(h.split("→")[0] for h in hits) + "（原文性情）",
                    "；".join(hits) + "，合「谋略大因于壬癸」「威风气猛于丙丁」。", checks)
    return _res("R-SS-195", "not_triggered", "—", "四干不见壬癸丙丁。", checks)


def rule_jiayi_renci_gengxin_guoduan(chart):
    """R-SS-196 甲乙仁慈 / 庚辛果断：日主口径。"""
    dm = chart["day_master"]["stem"]
    checks = ["日主=" + dm]
    if dm in "甲乙":
        return _res("R-SS-196", "triggered", "仁慈大量（原文性情）",
                    "日主{}属木，合「甲乙顺而仁慈大量」。".format(dm), checks)
    if dm in "庚辛":
        return _res("R-SS-196", "triggered", "果断气刚（原文性情）",
                    "日主{}属金，合「庚辛亏而果断气刚」。".format(dm), checks)
    return _res("R-SS-196", "not_triggered", "—", "日主非甲乙庚辛。", checks)


def rule_huosheng_zaobai_jinduo_yinren(chart):
    """R-SS-197 火盛燥败 / 金多隐忍：火>=3且水=0；金>=3。"""
    huo = qx._elem_hits(chart, "火")
    shui = qx._elem_hits(chart, "水")
    jin = qx._elem_hits(chart, "金")
    hits = []
    if len(huo) >= 3 and not shui:
        hits.append("火{}见无水→燥败火盛须疑".format(len(huo)))
    if len(jin) >= 3:
        hits.append("金{}见→隐忍".format(len(jin)))
    checks = ["火={} 水={} 金={}".format(len(huo), len(shui), len(jin))]
    if hits:
        return _res("R-SS-197", "triggered", "；".join(h.split("→")[0] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「燥败火盛须疑」「隐忍金多定论」。", checks)
    return _res("R-SS-197", "not_triggered", "—", "未合火盛无水或金多。", checks)


def rule_anjing_xianjun(chart):
    """R-SS-198 安静贤俊：支无刑无冲。"""
    xing = qx._branch_pairs(chart, "xing")
    chong = qx._branch_pairs(chart, "chong")
    checks = ["刑对={} 冲对={}".format(len(xing), len(chong))]
    if not xing and not chong:
        return _res("R-SS-198", "triggered", "贤俊（原文候选）",
                    "四柱支无刑冲，合「安静者，贤俊」。", checks)
    return _res("R-SS-198", "not_triggered", "—", "支有刑或冲。", checks)


def rule_guandai_yeda(chart):
    """R-SS-199 冠带业大：日支为日主冠带位。"""
    st = _state(chart, 2)
    checks = ["日支=" + chart["pillars"][2]["branch"], "十二运=" + st]
    if st == "冠带":
        return _res("R-SS-199", "triggered", "业大财奇（原文候选）",
                    "日坐冠带，合「或居冠带之下，业大财奇」。", checks)
    return _res("R-SS-199", "not_triggered", "—", "日支非冠带。", checks)


def rule_jige_ganzhi_dui(chart):
    """R-SS-200 吉配干支对：四柱含己未+甲午 / 壬申+丁巳 / 壬子+丙午 / 辛酉+丙申。"""
    gz = {p["stem"] + p["branch"] for p in chart["pillars"]}
    hits = []
    for a, b, note in JI_PAIRS:
        if a in gz and b in gz:
            hits.append("{}+{}→{}".format(a, b, note))
    checks = ["四柱=" + "、".join(sorted(gz)), "配对=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-200", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文吉候选）",
                    "；".join(hits) + "，合「己未见甲午为祥，壬申见丁巳为瑞」等四对。", checks)
    return _res("R-SS-200", "not_triggered", "—", "四柱未含吉配干支对。", checks)


def rule_shengshi_wangqi(chart):
    """R-SS-201 生时旺气朝元：时支为日主长生/临官/帝旺。"""
    st = _state(chart, 3)
    checks = ["时支=" + chart["pillars"][3]["branch"], "十二运=" + st]
    if st in SHENGWANG:
        return _res("R-SS-201", "triggered", "必有晚福（原文候选）",
                    "时支居{}（旺气），合「生时旺气朝元，必有晚福」。".format(st), checks)
    return _res("R-SS-201", "not_triggered", "—", "时支非长生临官帝旺。", checks)


def rule_zixing(chart):
    """R-SS-202 自刑：辰/午/酉/亥同支重见。"""
    branches = ss._branches(chart)
    hits = [b for b in xj.ZIXING if branches.count(b) >= 2]
    checks = ["自刑支=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-202", "triggered", "危疑自刑（原文候选）",
                    "{}重见自刑，合「穷途逢劫，危疑必犯于自刑」。".format("、".join(hits)), checks)
    return _res("R-SS-202", "not_triggered", "—", "未见自刑重支。", checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 32 条爱憎赋层规则（R-SS-171..202）。"""
    return [
        rule_muhuo_wenzhang(chart),
        rule_rizuo_changsheng_shuaipai(chart),
        rule_wuxing_xiangsheng(chart),
        rule_yin_shou_xingchong(chart),
        rule_rishi_muku(chart),
        rule_rgan_wangruo(chart),
        rule_caiming_shuai(chart),
        rule_wangchu_zaoxing(chart),
        rule_benzhu_desheng(chart),
        rule_sanhe_liuhe(chart),
        rule_qisha_huoshen(chart),
        rule_hecai(chart),
        rule_caiguan_juwang(chart),
        rule_caishi_jun(chart),
        rule_lu_rusheng(chart),
        rule_caiguan_dailu_chaoyuan(chart),
        rule_yueshuai_shiwang(chart),
        rule_muzhong_tuqing(chart),
        rule_wangchu_fengcai(chart),
        rule_xingchong_jiangui(chart),
        rule_jieren(chart),
        rule_juechu_fengcai(chart),
        rule_sizhu_yujue_xingshang(chart),
        rule_pianguan_jieren_xingqing(chart),
        rule_renkui_moulue_bingding_weimeng(chart),
        rule_jiayi_renci_gengxin_guoduan(chart),
        rule_huosheng_zaobai_jinduo_yinren(chart),
        rule_anjing_xianjun(chart),
        rule_guandai_yeda(chart),
        rule_jige_ganzhi_dui(chart),
        rule_shengshi_wangqi(chart),
        rule_zixing(chart),
    ]
