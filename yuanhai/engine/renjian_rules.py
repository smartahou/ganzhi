# -*- coding: utf-8 -*-
"""R41: 论说层·人鑑论（YH-035）规则层（实验）。

只据固定 A 本《渊海子平》原文（不引他书补义）；逐条回链固定段落，标注证据层级：
原文＝底本字面；推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气，中余气不计）；
身旺/身弱取 R15 实验层 G17；禄位取 xj.LU；十二长生取 ss.CHANGSHENG；
学堂/禄马/夹官夹贵/孤鸾/烟花/九宫/三元等查法表 A 本未载者一律待建模，不补造。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations
from yuanhai.engine import shishen_rules as ss
from yuanhai.engine import xiji_rules as xj
from yuanhai.engine import experimental_r25 as r25
from yuanhai.engine import qunxing_rules as qx

RULES = {
    "R-SS-301": {"paragraph_id": "YH-035-P007", "name": "重叠鬼生（山林之兴）",
                 "quote": "重叠鬼生，乐道有山林之兴。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-302": {"paragraph_id": "YH-035-P008", "name": "五行醇疵 / 八字杂战",
                 "quote": "是知，居官居贵，五行醇而不疵；多滞多忧，八字杂而又战。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-303": {"paragraph_id": "YH-035-P012", "name": "杀印重旺（早入科名）",
                 "quote": "杀印重旺，而早入科名。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-304": {"paragraph_id": "YH-035-P013", "name": "兄多逢弟（范子之贫）",
                 "quote": "兄多逢弟，宜嗟范子之贫。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-305": {"paragraph_id": "YH-035-P014", "name": "父叠生身（可比老彭之寿）",
                 "quote": "父叠生身，可比老彭之寿。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-306": {"paragraph_id": "YH-035-P017", "name": "嗣位剋绝",
                 "quote": "嗣位剋绝，鹊之巢而鳩占之。",
                 "level": "原文（时支绝位操作化）"},
    "R-SS-307": {"paragraph_id": "YH-035-P018", "name": "妻位犯伤",
                 "quote": "妻位犯伤，鸞之孤而凤无匹偶。",
                 "level": "原文（日支刑冲操作化）"},
    "R-SS-308": {"paragraph_id": "YH-035-P024", "name": "时值偏财（家富好业）",
                 "quote": "时值偏财，家富又添好业。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-309": {"paragraph_id": "YH-035-P026", "name": "壬入戌乡",
                 "quote": "壬入戌乡，胡不遄死。",
                 "level": "原文（条件操作化为推导；岁运未联判）"},
    "R-SS-310": {"paragraph_id": "YH-035-P033", "name": "庚辛在壬癸 / 甲乙行丙丁",
                 "quote": "遇而不遇，庚辛在壬癸之乡。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-311": {"paragraph_id": "YH-035-P044", "name": "生时刑冲（一生屡乏）",
                 "quote": "生时若遇刑冲，一生屡乏。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-312": {"paragraph_id": "YH-035-P045", "name": "岁月劫夺（百岁孤寒）",
                 "quote": "岁月若临劫夺，百岁孤寒。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-313": {"paragraph_id": "YH-035-P047", "name": "杀居太岁（居安虑危）",
                 "quote": "杀居太岁，居安不可虑危。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-314": {"paragraph_id": "YH-035-P051", "name": "妻宫有剋 / 鬼位逢伤",
                 "quote": "是以，妻宫有剋，少年无早娶之人；鬼位逢伤，末岁损成家之子。",
                 "level": "原文（条件操作化为推导）"},
}


def _res(rule_id, status, verdict, detail, checks):
    meta = RULES[rule_id]
    return {"rule_id": rule_id, "name": meta["name"], "paragraph_id": meta["paragraph_id"],
            "quote": meta["quote"], "level": meta["level"], "status": status,
            "verdict": verdict, "detail": detail, "checks": checks}


def _jue_branch(chart):
    dm = chart["day_master"]["stem"]
    me = relations.ELEM_OF_GAN[dm]
    return [b for b, st in ss.CHANGSHENG[me].items() if st == "绝"]


def _day_branch_hit(chart):
    """日支被年/月/时支刑或冲。"""
    day_b = chart["pillars"][2]["branch"]
    hits = []
    for idx, label in ((0, "年"), (1, "月"), (3, "时")):
        b = chart["pillars"][idx]["branch"]
        if xj._clash(day_b, b):
            hits.append("{}支{}冲日支{}".format(label, b, day_b))
        if xj._xing(day_b, b):
            hits.append("{}支{}刑日支{}".format(label, b, day_b))
    return hits


def _pillar_has_god(chart, idx, dm, names):
    p = chart["pillars"][idx]
    hit = False
    if p["position"] != "日" and ss._god(dm, p["stem"]) in names:
        hit = True
    if ss._god(dm, ss._benqi(p["branch"])) in names:
        hit = True
    return hit


def rule_chongdie_guisheng(chart):
    """R-SS-301 重叠鬼生：七杀载体>=2。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, qx.SHA)
    checks = ["七杀={}".format(len(sha))]
    if len(sha) >= 2:
        return _res("R-SS-301", "triggered", "乐道有山林之兴（原文候选）",
                    "七杀{}柱重叠，合「重叠鬼生，乐道有山林之兴」。".format(len(sha)), checks)
    return _res("R-SS-301", "not_triggered", "—", "七杀不足两柱。", checks)


def rule_wuxing_chunci_bazi_zazhan(chart):
    """R-SS-302 五行醇疵 / 八字杂战：相剋对=0且相生对≥1→醇；相剋对≥2→杂战。"""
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
    if ke == 0 and sheng >= 1:
        return _res("R-SS-302", "triggered", "五行醇而不疵（原文候选）",
                    "八字相生{}对而无剋对，合「五行醇而不疵」。".format(sheng), checks)
    if ke >= 2:
        return _res("R-SS-302", "triggered", "八字杂而又战（原文候选，凶象）",
                    "八字相剋对{}，合「八字杂而又战」。".format(ke), checks)
    return _res("R-SS-302", "not_triggered", "—", "五行醇疵/杂战条件未合。", checks)


def rule_shayin_zhongwang(chart):
    """R-SS-303 杀印重旺：七杀>=2 且印>=2。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, qx.SHA)
    yin = qx._yin(chart, dm)
    checks = ["七杀={} 印={}".format(len(sha), len(yin))]
    if len(sha) >= 2 and len(yin) >= 2:
        return _res("R-SS-303", "triggered", "早入科名（原文候选）",
                    "七杀{}柱、印{}柱重旺，合「杀印重旺，而早入科名」。".format(len(sha), len(yin)), checks)
    return _res("R-SS-303", "not_triggered", "—", "杀印未俱重旺。", checks)


def rule_xiongduo_fengdi(chart):
    """R-SS-304 兄多逢弟：比劫载体>=3。"""
    dm = chart["day_master"]["stem"]
    bj = qx._bijie(chart, dm)
    checks = ["比劫载体={}".format(len(bj))]
    if len(bj) >= 3:
        return _res("R-SS-304", "triggered", "范子之贫（原文凶候选）",
                    "比劫{}柱，合「兄多逢弟，宜嗟范子之贫」。".format(len(bj)), checks)
    return _res("R-SS-304", "not_triggered", "—", "比劫不足三柱。", checks)


def rule_fudie_shengshen(chart):
    """R-SS-305 父叠生身：印载体>=2。"""
    dm = chart["day_master"]["stem"]
    yin = qx._yin(chart, dm)
    checks = ["印={}".format(len(yin))]
    if len(yin) >= 2:
        return _res("R-SS-305", "triggered", "可比老彭之寿（原文候选）",
                    "印{}柱叠生，合「父叠生身，可比老彭之寿」。".format(len(yin)), checks)
    return _res("R-SS-305", "not_triggered", "—", "印不足两柱。", checks)


def rule_siwei_kejue(chart):
    """R-SS-306 嗣位剋绝：时支为日主五行绝位。"""
    jue = _jue_branch(chart)
    hb = chart["pillars"][3]["branch"]
    checks = ["时支={} 日主绝位={}".format(hb, "".join(jue))]
    if hb in jue:
        return _res("R-SS-306", "triggered", "嗣位剋绝（原文凶候选）",
                    "时支{}为日主绝位，合「嗣位剋绝，鹊之巢而鳩占之」。".format(hb), checks)
    return _res("R-SS-306", "not_triggered", "—", "时支非日主绝位。", checks)


def rule_qigong_youke(chart):
    """R-SS-307 妻位犯伤：日支被年/月/时支刑或冲。"""
    hits = _day_branch_hit(chart)
    checks = ["日支=" + chart["pillars"][2]["branch"], "刑冲=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-307", "triggered", "妻位犯伤（原文凶候选）",
                    "{}，合「妻位犯伤，鸞之孤而凤无匹偶」。".format("；".join(hits)), checks)
    return _res("R-SS-307", "not_triggered", "—", "日支未受刑冲。", checks)


def rule_shizhi_piancai(chart):
    """R-SS-308 时值偏财：时柱干或支本气为偏财。"""
    dm = chart["day_master"]["stem"]
    checks = ["时柱=" + chart["pillars"][3]["stem"] + chart["pillars"][3]["branch"]]
    if _pillar_has_god(chart, 3, dm, ("偏财",)):
        return _res("R-SS-308", "triggered", "家富又添好业（原文候选）",
                    "时柱见偏财，合「时值偏财，家富又添好业」。", checks)
    return _res("R-SS-308", "not_triggered", "—", "时柱不见偏财。", checks)


def rule_ren_ru_xuxiang(chart):
    """R-SS-309 壬入戌乡：日主壬且支见戌。"""
    dm = chart["day_master"]["stem"]
    branches = ss._branches(chart)
    checks = ["日主=" + dm, "支见戌=" + str("戌" in branches)]
    if dm == "壬" and "戌" in branches:
        return _res("R-SS-309", "triggered", "凶（原文凶候选，岁运未联判）",
                    "壬日支见戌，合「壬入戌乡，胡不遄死」。", checks)
    return _res("R-SS-309", "not_triggered", "—", "非壬日见戌。", checks)


def rule_gengxin_zai_renkui_jiaoyi_xing_bingding(chart):
    """R-SS-310 庚辛在壬癸 / 甲乙行丙丁。"""
    stems = [p["stem"] for p in chart["pillars"] if p["position"] != "日"]
    hits = []
    if any(s in "庚辛" for s in stems) and any(s in "壬癸" for s in stems):
        hits.append("庚辛在壬癸之乡→遇而不遇")
    if any(s in "甲乙" for s in stems) and any(s in "丙丁" for s in stems):
        hits.append("甲乙行丙丁之地→忧而不忧")
    checks = ["透干=" + "".join(stems)]
    if hits:
        return _res("R-SS-310", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「遇而不遇，庚辛在壬癸之乡」「忧而不忧，甲乙行丙丁之地」。", checks)
    return _res("R-SS-310", "not_triggered", "—", "未合庚辛壬癸或甲乙丙丁同透。", checks)


def rule_shengshi_xingchong(chart):
    """R-SS-311 生时刑冲：时支被年/月/日支刑或冲。"""
    hb = chart["pillars"][3]["branch"]
    hits = []
    for idx, label in ((0, "年"), (1, "月"), (2, "日")):
        b = chart["pillars"][idx]["branch"]
        if xj._clash(hb, b):
            hits.append("{}支{}冲时支{}".format(label, b, hb))
        if xj._xing(hb, b):
            hits.append("{}支{}刑时支{}".format(label, b, hb))
    checks = ["时支=" + hb, "刑冲=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-311", "triggered", "一生屡乏（原文凶候选）",
                    "{}，合「生时若遇刑冲，一生屡乏」。".format("；".join(hits)), checks)
    return _res("R-SS-311", "not_triggered", "—", "时支未受刑冲。", checks)


def rule_suiyue_jieduo(chart):
    """R-SS-312 岁月劫夺：年柱或月柱见劫财。"""
    dm = chart["day_master"]["stem"]
    hits = [label for idx, label in ((0, "年"), (1, "月")) if _pillar_has_god(chart, idx, dm, ("劫财",))]
    checks = ["年/月见劫财=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-312", "triggered", "百岁孤寒（原文凶候选）",
                    "{}柱见劫财，合「岁月若临劫夺，百岁孤寒」。".format("、".join(hits)), checks)
    return _res("R-SS-312", "not_triggered", "—", "年月不见劫财。", checks)


def rule_sha_ju_taisui(chart):
    """R-SS-313 杀居太岁：年柱见七杀。"""
    dm = chart["day_master"]["stem"]
    checks = ["年柱=" + chart["pillars"][0]["stem"] + chart["pillars"][0]["branch"]]
    if _pillar_has_god(chart, 0, dm, ("偏官",)):
        return _res("R-SS-313", "triggered", "居安不可虑危（原文候选）",
                    "年柱见七杀，合「杀居太岁，居安不可虑危」。", checks)
    return _res("R-SS-313", "not_triggered", "—", "年柱不见七杀。", checks)


def rule_qigong_youke_guiwei_fengshang(chart):
    """R-SS-314 妻宫有剋 / 鬼位逢伤：日支被刑冲；时柱见七杀或伤官。"""
    dm = chart["day_master"]["stem"]
    hits = []
    day_hits = _day_branch_hit(chart)
    if day_hits:
        hits.append("妻宫有剋（{}）→少年无早娶".format("；".join(day_hits)))
    if _pillar_has_god(chart, 3, dm, ("偏官", "伤官")):
        hits.append("鬼位逢伤（时柱见七杀/伤官）→末岁损子")
    checks = ["妻宫刑冲=" + str(len(day_hits)), "时柱七杀/伤官=" + str(len(hits) - (1 if day_hits else 0))]
    if hits:
        return _res("R-SS-314", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「妻宫有剋，少年无早娶之人；鬼位逢伤，末岁损成家之子」。", checks)
    return _res("R-SS-314", "not_triggered", "—", "妻宫未受剋且时柱无杀伤。", checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 14 条人鑑论层规则（R-SS-301..314）。"""
    return [
        rule_chongdie_guisheng(chart),
        rule_wuxing_chunci_bazi_zazhan(chart),
        rule_shayin_zhongwang(chart),
        rule_xiongduo_fengdi(chart),
        rule_fudie_shengshen(chart),
        rule_siwei_kejue(chart),
        rule_qigong_youke(chart),
        rule_shizhi_piancai(chart),
        rule_ren_ru_xuxiang(chart),
        rule_gengxin_zai_renkui_jiaoyi_xing_bingding(chart),
        rule_shengshi_xingchong(chart),
        rule_suiyue_jieduo(chart),
        rule_sha_ju_taisui(chart),
        rule_qigong_youke_guiwei_fengshang(chart),
    ]
