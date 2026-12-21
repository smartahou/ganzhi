# -*- coding: utf-8 -*-
"""R42: 论说层·论命细法（YH-027）规则层（实验）。

只据固定 A 本《渊海子平》原文（不引他书补义）；逐条回链固定段落，标注证据层级：
原文＝底本字面；推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气，中余气不计）；
身旺/身弱取 R15 实验层 G17；禄位取 xj.LU；十二长生取 ss.CHANGSHENG；
岁运细例只判原局条件，岁运未联判；语义未明/细例者一律待建模，不补造。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations
from yuanhai.engine import shishen_rules as ss
from yuanhai.engine import xiji_rules as xj
from yuanhai.engine import qunxing_rules as qx
from yuanhai.engine.zalun_rules import LIUHE

SHUAIPAI = ("衰", "病", "死", "墓", "绝")
SHIWANG_DAY = {"己酉", "庚午", "癸酉", "丁丑"}
SHI_LIE = {"丙子", "丁丑", "戊寅", "辛卯", "壬辰", "癸巳",
           "丙午", "丁未", "戊申", "辛酉", "壬戌", "癸亥"}
YANG_STEMS = "甲丙戊庚壬"

RULES = {
    "R-SS-315": {"paragraph_id": "YH-027-P001", "name": "七杀带三刑（过房 / 偷生）",
                 "quote": "过房七杀带三刑，母明父暗是偷生。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-316": {"paragraph_id": "YH-027-P004", "name": "比肩三合 / 三刑",
                 "quote": "比肩三合族人害，三刑零落及离妻。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-317": {"paragraph_id": "YH-027-P005", "name": "比肩暗损（兄弟无情）",
                 "quote": "比肩暗损及门房，兄弟无情被罔欺。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-318": {"paragraph_id": "YH-027-P007", "name": "妻带三合及坐妻（亲支）",
                 "quote": "妻带三合及坐妻，妻曾认得是亲支。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-319": {"paragraph_id": "YH-027-P008", "name": "坐妻透妻（离妻再娶）",
                 "quote": "坐妻透妻成别象，定主离妻再娶妻。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-320": {"paragraph_id": "YH-027-P009", "name": "多透妻财须怕妇",
                 "quote": "多透妻财须怕妇。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-321": {"paragraph_id": "YH-027-P015", "name": "印归杀地（母有病）",
                 "quote": "印归杀地母有病。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-322": {"paragraph_id": "YH-027-P016", "name": "丙丁双者（顶双灵 / 歪顶）",
                 "quote": "丙丁双者顶双灵。",
                 "level": "原文（条件操作化为推导，非吉凶）"},
    "R-SS-323": {"paragraph_id": "YH-027-P018", "name": "食神冲刑（小儿无乳）",
                 "quote": "小儿无乳食冲刑。",
                 "level": "原文（小儿口径，条件操作化）"},
    "R-SS-324": {"paragraph_id": "YH-027-P019", "name": "壬子乙酉 / 丙戌丁丑",
                 "quote": "壬子乙酉对偏生，丙戌丁丑妻获灵。",
                 "level": "原文（干支对清单，非吉凶）"},
    "R-SS-325": {"paragraph_id": "YH-027-P020", "name": "甲乙卯（背父而生）",
                 "quote": "背父而生甲乙卯，此时须要记分明。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-326": {"paragraph_id": "YH-027-P022", "name": "戊己被甲乙剋（面有疤痕）",
                 "quote": "是戊己被甲乙剋之，不然面主有疤痕",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-327": {"paragraph_id": "YH-027-P028", "name": "印綬多母众（寄养）",
                 "quote": "印綬多母众，或食众乳、或寄养外人家。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-328": {"paragraph_id": "YH-027-P036", "name": "火入水乡（血疾）",
                 "quote": "火入水乡，主血疾。",
                 "level": "原文（条件操作化为推导；岁运未联判）"},
    "R-SS-329": {"paragraph_id": "YH-027-P037", "name": "壬癸寅卯 / 时归败绝",
                 "quote": "壬癸引归寅卯，主阳不兴；时归败绝，老后无成。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-330": {"paragraph_id": "YH-027-P040", "name": "妻星入败地（妻不正）",
                 "quote": "妻星入败地，主妻不正；如己酉、庚午、癸酉、丁丑，是财入败地也。",
                 "level": "原文（日柱清单，非吉凶）"},
    "R-SS-331": {"paragraph_id": "YH-027-P044", "name": "财多印陷（少年剋母）",
                 "quote": "财多印陷，少年剋母；母不贞洁，必重嫁。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-332": {"paragraph_id": "YH-027-P046", "name": "壬癸水盛（聪明多智）",
                 "quote": "壬癸之水盛者，聪明多智，女多淫滥。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-333": {"paragraph_id": "YH-027-P047", "name": "时上见财（入舍）",
                 "quote": "时上见财者，必须入舍。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-334": {"paragraph_id": "YH-027-P048", "name": "支中有官无刑破（因妻发官）",
                 "quote": "支中有官无刑破者，因妻发官。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-335": {"paragraph_id": "YH-027-P049", "name": "支中有杀无制（因妻致祸）",
                 "quote": "支中有杀无制，因妻致祸。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-336": {"paragraph_id": "YH-027-P052", "name": "时柱十二列（孝病成亲）",
                 "quote": "如丙子、丁丑、戊寅、辛卯、壬辰、癸巳、丙午、丁未、戊申、辛酉、壬戌、癸亥，时犯之，多因孝病中成亲。",
                 "level": "原文（时柱清单，非吉凶）"},
    "R-SS-337": {"paragraph_id": "YH-027-P053", "name": "子女入墓（无子女）",
                 "quote": "如用子女之法，不喜入墓库；如子女入库，主无子女。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-338": {"paragraph_id": "YH-027-P055", "name": "女命食伤多（娼 / 妓）",
                 "quote": "阳干女命，食神多者为娼。",
                 "level": "原文（女命口径，条件操作化）"},
    "R-SS-339": {"paragraph_id": "YH-027-P057", "name": "火至天干 / 地支多时",
                 "quote": "火至天干，多主瘰?；地支多时生疮。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-340": {"paragraph_id": "YH-027-P058", "name": "用杀返轻（僧道之首）",
                 "quote": "用杀返轻，多为僧道之首。",
                 "level": "原文（条件操作化为推导；身旺取 G17）"},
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


def _pillar_has_god(chart, idx, dm, names):
    p = chart["pillars"][idx]
    hit = False
    if p["position"] != "日" and ss._god(dm, p["stem"]) in names:
        hit = True
    if ss._god(dm, ss._benqi(p["branch"])) in names:
        hit = True
    return hit


def _gz(p):
    return p["stem"] + p["branch"]


def rule_qisha_dai_sanxing(chart):
    """R-SS-315 七杀带三刑：七杀≥1 且支有相刑对。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, qx.SHA)
    xing = qx._branch_pairs(chart, "xing")
    checks = ["七杀={} 刑对={}".format(len(sha), "、".join(xing) or "无")]
    if sha and xing:
        return _res("R-SS-315", "triggered", "过房 / 偷生（原文候选）",
                    "七杀{}柱而支刑（{}），合「过房七杀带三刑」。".format(len(sha), "、".join(xing)), checks)
    return _res("R-SS-315", "not_triggered", "—", "无七杀或无刑。", checks)


def rule_bijian_sanhe_sanxing(chart):
    """R-SS-316 比肩三合 / 三刑：比劫≥1且支三合局全→族人害；支有刑→零落离妻。"""
    dm = chart["day_master"]["stem"]
    bj = qx._bijie(chart, dm)
    branches = ss._branches(chart)
    trios = [t for t, _e in xj.SANHE if all(b in branches for b in t)]
    xing = qx._branch_pairs(chart, "xing")
    hits = []
    if bj and trios:
        hits.append("比劫{}柱而三合{}→族人害".format(len(bj), "、".join(trios)))
    if xing:
        hits.append("三刑（{}）→零落离妻".format("、".join(xing)))
    checks = ["比劫={} 三合={} 刑对={}".format(len(bj), "、".join(trios) or "无", "、".join(xing) or "无")]
    if hits:
        return _res("R-SS-316", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「比肩三合族人害，三刑零落及离妻」。", checks)
    return _res("R-SS-316", "not_triggered", "—", "未合比肩三合或三刑。", checks)


def rule_bijian_ansun(chart):
    """R-SS-317 比肩暗损：比劫载体≥1且比劫不透干。"""
    dm = chart["day_master"]["stem"]
    bj = qx._bijie(chart, dm)
    tou = qx._tou_gan(chart, dm, ("比肩", "劫财"))
    checks = ["比劫={} 比劫透干={}".format(len(bj), len(tou))]
    if bj and not tou:
        return _res("R-SS-317", "triggered", "兄弟无情（原文候选）",
                    "比劫{}柱藏支不透，合「比肩暗损及门房，兄弟无情被罔欺」。".format(len(bj)), checks)
    return _res("R-SS-317", "not_triggered", "—", "无比劫或比劫透干。", checks)


def rule_qidai_sanhe_zuoqi(chart):
    """R-SS-318 妻带三合及坐妻：财载体坐日支或与日支六合/三合。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    branches = ss._branches(chart)
    day_b = chart["pillars"][2]["branch"]
    hits = []
    for i in cai:
        b = chart["pillars"][i]["branch"]
        if b == day_b:
            hits.append("财支{}坐日支".format(b))
        elif LIUHE.get(b) == day_b:
            hits.append("财支{}合日支{}".format(b, day_b))
        elif any(b in t and day_b in t and all(x in branches for x in t) for t, _e in xj.SANHE):
            hits.append("财支{}与日支{}三合".format(b, day_b))
    checks = ["财载体={} 日支={} 命中={}".format(len(cai), day_b, "、".join(hits) or "无")]
    if hits:
        return _res("R-SS-318", "triggered", "亲支（原文候选）",
                    "{}，合「妻带三合及坐妻，妻曾认得是亲支」。".format("；".join(hits)), checks)
    return _res("R-SS-318", "not_triggered", "—", "财未坐日支或合日支。", checks)


def rule_zuoqi_touqi(chart):
    """R-SS-319 坐妻透妻：日支本气为财且财透干。"""
    dm = chart["day_master"]["stem"]
    day_b = chart["pillars"][2]["branch"]
    ri = ss._god(dm, ss._benqi(day_b))
    tou = qx._tou_gan(chart, dm, qx.CAI)
    checks = ["日支本气={} 财透干={}".format(ri, len(tou))]
    if ri in qx.CAI and tou:
        return _res("R-SS-319", "triggered", "离妻再娶（原文凶候选）",
                    "日支坐财（{}）而财透干{}，合「坐妻透妻成别象，定主离妻再娶妻」。".format(ri, len(tou)), checks)
    return _res("R-SS-319", "not_triggered", "—", "非坐妻透妻。", checks)


def rule_duotou_qicai(chart):
    """R-SS-320 多透妻财：财透干≥2。"""
    dm = chart["day_master"]["stem"]
    tou = qx._tou_gan(chart, dm, qx.CAI)
    checks = ["财透干={}".format(len(tou))]
    if len(tou) >= 2:
        return _res("R-SS-320", "triggered", "须怕妇（原文候选）",
                    "财透干{}位，合「多透妻财须怕妇」。".format(len(tou)), checks)
    return _res("R-SS-320", "not_triggered", "—", "财透干不足两位。", checks)


def rule_yin_gui_shadi(chart):
    """R-SS-321 印归杀地：印载体地支本气为七杀。"""
    dm = chart["day_master"]["stem"]
    yin = qx._yin(chart, dm)
    hits = []
    for i in yin:
        p = chart["pillars"][i]
        if ss._god(dm, ss._benqi(p["branch"])) == "偏官":
            hits.append("{}支{}本气为杀".format(p["position"], p["branch"]))
    checks = ["印载体={} 印归杀地={}".format(len(yin), "、".join(hits) or "无")]
    if hits:
        return _res("R-SS-321", "triggered", "母有病（原文候选）",
                    "{}，合「印归杀地母有病」。".format("；".join(hits)), checks)
    return _res("R-SS-321", "not_triggered", "—", "印未坐杀地。", checks)


def rule_bingding_shuangzhe(chart):
    """R-SS-322 丙丁双者：天干双丙或双丁→双顶；一丙一丁且有刑冲→歪顶。"""
    stems = ss._stems(chart)
    xing = qx._branch_pairs(chart, "xing")
    chong = qx._branch_pairs(chart, "chong")
    checks = ["四干=" + "".join(stems), "刑冲={}".format(len(xing) + len(chong))]
    if stems.count("丙") >= 2 or stems.count("丁") >= 2:
        return _res("R-SS-322", "triggered", "顶双灵（原文候选，非吉凶）",
                    "四干见双丙/双丁（{}），合「丙丁双者顶双灵」。".format("".join(stems)), checks)
    if "丙" in stems and "丁" in stems and (xing or chong):
        return _res("R-SS-322", "triggered", "歪顶（原文候选，非吉凶）",
                    "只一丙一丁而下有刑冲，合「若只一丙一丁，下有刑冲者，可言歪顶」。", checks)
    return _res("R-SS-322", "not_triggered", "—", "未合双丙丁或一丙一丁带刑冲。", checks)


def rule_shishen_chongxing_wuru(chart):
    """R-SS-323 食神冲刑：食神载体地支被别支刑或冲。"""
    dm = chart["day_master"]["stem"]
    shi = ss._carriers(chart, dm, qx.SHI)
    hits = []
    for i in shi:
        p = chart["pillars"][i]
        for j, q in enumerate(chart["pillars"]):
            if j == i:
                continue
            if xj._clash(p["branch"], q["branch"]) or xj._xing(p["branch"], q["branch"]):
                hits.append("食神支{}受{}支{}刑冲".format(p["branch"], q["position"], q["branch"]))
    checks = ["食神={} 刑冲={}".format(len(shi), "；".join(hits) or "无")]
    if hits:
        return _res("R-SS-323", "triggered", "小儿无乳食（原文候选，小儿口径）",
                    "{}，合「小儿无乳食冲刑」。".format("；".join(hits)), checks)
    return _res("R-SS-323", "not_triggered", "—", "食神未受刑冲。", checks)


def rule_renzi_yiyou_bingxu_dingchou(chart):
    """R-SS-324 壬子乙酉 / 丙戌丁丑：四柱干支对清单。"""
    gz = {_gz(p) for p in chart["pillars"]}
    hits = []
    if "壬子" in gz and "乙酉" in gz:
        hits.append("壬子+乙酉→对偏生")
    if "丙戌" in gz and "丁丑" in gz:
        hits.append("丙戌+丁丑→妻获灵")
    checks = ["四柱=" + "、".join(sorted(gz))]
    if hits:
        return _res("R-SS-324", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「壬子乙酉对偏生，丙戌丁丑妻获灵」。", checks)
    return _res("R-SS-324", "not_triggered", "—", "四柱未含所列干支对。", checks)


def rule_jiaoyi_mao_beifu(chart):
    """R-SS-325 甲乙卯：木日主支见卯。"""
    dm = chart["day_master"]["stem"]
    branches = ss._branches(chart)
    checks = ["日主={} 支见卯={}".format(dm, "卯" in branches)]
    if dm in "甲乙" and "卯" in branches:
        return _res("R-SS-325", "triggered", "背父而生（原文候选）",
                    "木日支见卯，合「背父而生甲乙卯」。", checks)
    return _res("R-SS-325", "not_triggered", "—", "非木日见卯。", checks)


def rule_wuji_bei_jiayi_ke(chart):
    """R-SS-326 戊己被甲乙剋：透干见戊己与甲乙。"""
    stems = [p["stem"] for p in chart["pillars"] if p["position"] != "日"]
    checks = ["透干=" + "".join(stems)]
    if any(s in "戊己" for s in stems) and any(s in "甲乙" for s in stems):
        return _res("R-SS-326", "triggered", "面有疤痕（原文候选）",
                    "透干见戊己与甲乙，合「是戊己被甲乙剋之，不然面主有疤痕」。", checks)
    return _res("R-SS-326", "not_triggered", "—", "透干未同见戊己与甲乙。", checks)


def rule_yinshouduo_muzhong(chart):
    """R-SS-327 印綬多母众：印载体≥2。"""
    dm = chart["day_master"]["stem"]
    yin = qx._yin(chart, dm)
    checks = ["印={}".format(len(yin))]
    if len(yin) >= 2:
        return _res("R-SS-327", "triggered", "母众 / 寄养（原文候选）",
                    "印{}柱多，合「印綬多母众，或食众乳、或寄养外人家」。".format(len(yin)), checks)
    return _res("R-SS-327", "not_triggered", "—", "印不足两柱。", checks)


def rule_huo_ru_shuixiang(chart):
    """R-SS-328 火入水乡：火日主支见亥子。"""
    dm = chart["day_master"]["stem"]
    branches = ss._branches(chart)
    hits = [b for b in branches if b in ("亥", "子")]
    checks = ["日主={} 亥子={}".format(dm, "、".join(hits) or "无")]
    if dm in "丙丁" and hits:
        return _res("R-SS-328", "triggered", "血疾（原文候选，岁运未联判）",
                    "火日支见{}，合「火入水乡，主血疾」。".format("、".join(hits)), checks)
    return _res("R-SS-328", "not_triggered", "—", "非火日或支不见亥子。", checks)


def rule_renkui_yinmao_shiguibaijue(chart):
    """R-SS-329 壬癸寅卯 / 时归败绝。"""
    dm = chart["day_master"]["stem"]
    branches = ss._branches(chart)
    yinmao = [b for b in branches if b in ("寅", "卯")]
    hs = _state(chart, 3)
    hits = []
    if dm in "壬癸" and yinmao:
        hits.append("壬癸见{}→阳不兴".format("、".join(yinmao)))
    if hs in SHUAIPAI:
        hits.append("时支{}→老后无成".format(hs))
    checks = ["日主={} 时支十二运={}".format(dm, hs)]
    if hits:
        return _res("R-SS-329", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「壬癸引归寅卯，主阳不兴；时归败绝，老后无成」。", checks)
    return _res("R-SS-329", "not_triggered", "—", "未合壬癸见寅卯或时归败绝。", checks)


def rule_qixing_ru_baidi(chart):
    """R-SS-330 妻星入败地：日柱属己酉/庚午/癸酉/丁丑。"""
    gz = _gz(chart["pillars"][2])
    checks = ["日柱=" + gz]
    if gz in SHIWANG_DAY:
        return _res("R-SS-330", "triggered", "妻不正（原文候选）",
                    "日柱{}属原文所列财入败地例，合「妻星入败地，主妻不正」。".format(gz), checks)
    return _res("R-SS-330", "not_triggered", "—", "日柱不在原文败地例。", checks)


def rule_caiduo_yinxian(chart):
    """R-SS-331 财多印陷：财≥2 且印=0。"""
    dm = chart["day_master"]["stem"]
    cai = qx._cai(chart, dm)
    yin = qx._yin(chart, dm)
    checks = ["财={} 印={}".format(len(cai), len(yin))]
    if len(cai) >= 2 and not yin:
        return _res("R-SS-331", "triggered", "少年剋母（原文凶候选）",
                    "财{}柱而印陷（无印），合「财多印陷，少年剋母」。".format(len(cai)), checks)
    return _res("R-SS-331", "not_triggered", "—", "非财多印陷。", checks)


def rule_renkui_shuisheng(chart):
    """R-SS-332 壬癸水盛：水五行命中≥3。"""
    shui = qx._elem_hits(chart, "水")
    checks = ["水={}".format(len(shui))]
    if len(shui) >= 3:
        return _res("R-SS-332", "triggered", "聪明多智（原文候选；女命淫滥另注）",
                    "水{}见，合「壬癸之水盛者，聪明多智」。".format(len(shui)), checks)
    return _res("R-SS-332", "not_triggered", "—", "水不足三见。", checks)


def rule_shishang_jiancai_rushe(chart):
    """R-SS-333 时上见财：时柱干或支本气为财。"""
    dm = chart["day_master"]["stem"]
    checks = ["时柱=" + _gz(chart["pillars"][3])]
    if _pillar_has_god(chart, 3, dm, qx.CAI):
        return _res("R-SS-333", "triggered", "入舍（原文候选）",
                    "时柱见财，合「时上见财者，必须入舍」。", checks)
    return _res("R-SS-333", "not_triggered", "—", "时柱不见财。", checks)


def rule_zhizhong_guan_wuxingpo(chart):
    """R-SS-334 支中有官无刑破：正官藏支不透且支无刑冲。"""
    dm = chart["day_master"]["stem"]
    guan = ss._carriers(chart, dm, qx.GUAN)
    tou = qx._tou_gan(chart, dm, qx.GUAN)
    xing = qx._branch_pairs(chart, "xing")
    chong = qx._branch_pairs(chart, "chong")
    checks = ["正官={} 官透={} 刑={} 冲={}".format(len(guan), len(tou), len(xing), len(chong))]
    if guan and not tou and not xing and not chong:
        return _res("R-SS-334", "triggered", "因妻发官（原文候选）",
                    "正官藏支{}柱不透且无刑破，合「支中有官无刑破者，因妻发官」。".format(len(guan)), checks)
    return _res("R-SS-334", "not_triggered", "—", "非支中官无刑破。", checks)


def rule_zhizhong_sha_wuzhi(chart):
    """R-SS-335 支中有杀无制：七杀藏支不透且食伤=0。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, qx.SHA)
    tou = qx._tou_gan(chart, dm, qx.SHA)
    zhi = ss._carriers(chart, dm, qx.SHISHANG)
    checks = ["七杀={} 杀透={} 食伤={}".format(len(sha), len(tou), len(zhi))]
    if sha and not tou and not zhi:
        return _res("R-SS-335", "triggered", "因妻致祸（原文凶候选）",
                    "七杀藏支{}柱不透而无食伤制，合「支中有杀无制，因妻致祸」。".format(len(sha)), checks)
    return _res("R-SS-335", "not_triggered", "—", "非支中杀无制。", checks)


def rule_shizhu_shier_lie(chart):
    """R-SS-336 时柱十二列：时柱属丙子丁丑等十二柱。"""
    gz = _gz(chart["pillars"][3])
    checks = ["时柱=" + gz]
    if gz in SHI_LIE:
        return _res("R-SS-336", "triggered", "多因孝病中成亲（原文候选）",
                    "时柱{}属原文十二列，合「时犯之，多因孝病中成亲」。".format(gz), checks)
    return _res("R-SS-336", "not_triggered", "—", "时柱不在十二列。", checks)


def rule_zinv_rumu(chart):
    """R-SS-337 子女入墓：官杀载体地支入辰戌丑未。"""
    dm = chart["day_master"]["stem"]
    guan = qx._guansha(chart, dm)
    hits = []
    for i in guan:
        p = chart["pillars"][i]
        if p["branch"] in qx.KU:
            hits.append("{}支{}入墓".format(p["position"], p["branch"]))
    checks = ["官杀={} 入墓={}".format(len(guan), "、".join(hits) or "无")]
    if hits:
        return _res("R-SS-337", "triggered", "子女入库（原文候选）",
                    "{}，合「如子女入库，主无子女」。".format("；".join(hits)), checks)
    return _res("R-SS-337", "not_triggered", "—", "官杀未入墓库。", checks)


def rule_nvming_shishangduo(chart, gender="M"):
    """R-SS-338 女命食伤多：女命阳干食神≥2→娼；阴干食伤≥2→妓。"""
    if gender != "F":
        return _res("R-SS-338", "not_applicable", "—", "原文言女命，男命不适用。", [])
    dm = chart["day_master"]["stem"]
    shi = ss._carriers(chart, dm, qx.SHI)
    zhi = ss._carriers(chart, dm, qx.SHISHANG)
    checks = ["日主={} 食神={} 食伤={}".format(dm, len(shi), len(zhi))]
    if dm in YANG_STEMS and len(shi) >= 2:
        return _res("R-SS-338", "triggered", "娼（原文凶候选，女命口径）",
                    "阳干女命食神{}柱多，合「阳干女命，食神多者为娼」。".format(len(shi)), checks)
    if dm not in YANG_STEMS and len(zhi) >= 2:
        return _res("R-SS-338", "triggered", "妓（原文凶候选，女命口径）",
                    "阴干女命食伤{}柱多，合「阴干女命，食伤官多者为妓」。".format(len(zhi)), checks)
    return _res("R-SS-338", "not_triggered", "—", "女命食伤不多。", checks)


def rule_huo_zhi_tiangan_dizhi(chart):
    """R-SS-339 火至天干 / 地支多时：天干丙丁≥2→瘰疬；地支巳午≥2→生疮。"""
    stems = ss._stems(chart)
    branches = ss._branches(chart)
    n_stem = sum(1 for s in stems if s in "丙丁")
    n_branch = sum(1 for b in branches if b in "巳午")
    hits = []
    if n_stem >= 2:
        hits.append("天干丙丁{}→瘰疬".format(n_stem))
    if n_branch >= 2:
        hits.append("地支巳午{}→生疮".format(n_branch))
    checks = ["天干丙丁={} 地支巳午={}".format(n_stem, n_branch)]
    if hits:
        return _res("R-SS-339", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「火至天干，多主瘰?；地支多时生疮」。", checks)
    return _res("R-SS-339", "not_triggered", "—", "火未至天干两位或地支两位。", checks)


def rule_yongsha_fanqing(chart):
    """R-SS-340 用杀返轻：七杀恰一柱且 G17 旺。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, qx.SHA)
    g17 = ss._g17(chart)
    checks = ["七杀={} G17={}".format(len(sha), g17)]
    if len(sha) != 1:
        return _res("R-SS-340", "not_triggered", "—", "七杀非独一（{}柱）。".format(len(sha)), checks)
    if g17 == "欠定":
        return _res("R-SS-340", "indeterminate", "—", "独杀而 G17 欠定。", checks)
    if g17 == "旺":
        return _res("R-SS-340", "triggered", "僧道之首（原文候选）",
                    "独杀而身旺，合「用杀返轻，多为僧道之首」。", checks)
    return _res("R-SS-340", "not_triggered", "—", "独杀而身不旺（G17={}）。".format(g17), checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 26 条论命细法层规则（R-SS-315..340）。"""
    return [
        rule_qisha_dai_sanxing(chart),
        rule_bijian_sanhe_sanxing(chart),
        rule_bijian_ansun(chart),
        rule_qidai_sanhe_zuoqi(chart),
        rule_zuoqi_touqi(chart),
        rule_duotou_qicai(chart),
        rule_yin_gui_shadi(chart),
        rule_bingding_shuangzhe(chart),
        rule_shishen_chongxing_wuru(chart),
        rule_renzi_yiyou_bingxu_dingchou(chart),
        rule_jiaoyi_mao_beifu(chart),
        rule_wuji_bei_jiayi_ke(chart),
        rule_yinshouduo_muzhong(chart),
        rule_huo_ru_shuixiang(chart),
        rule_renkui_yinmao_shiguibaijue(chart),
        rule_qixing_ru_baidi(chart),
        rule_caiduo_yinxian(chart),
        rule_renkui_shuisheng(chart),
        rule_shishang_jiancai_rushe(chart),
        rule_zhizhong_guan_wuxingpo(chart),
        rule_zhizhong_sha_wuzhi(chart),
        rule_shizhu_shier_lie(chart),
        rule_zinv_rumu(chart),
        rule_nvming_shishangduo(chart, gender=gender),
        rule_huo_zhi_tiangan_dizhi(chart),
        rule_yongsha_fanqing(chart),
    ]
