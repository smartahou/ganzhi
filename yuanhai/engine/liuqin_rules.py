# -*- coding: utf-8 -*-
"""R32: 六亲层（六亲总篇 YH-012 论父/母/兄弟/妻妾/子息/小儿）规则层（实验）。

只据固定 A 本《渊海子平》原文（不引他书补义）；逐条回链固定段落，标注证据层级：
原文＝底本字面；推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气，中余气不计）；
旬空按六十甲子旬推导（公共历法，非他书断语）。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations
from yuanhai.engine import shishen_rules as ss
from yuanhai.engine import xiji_rules as xj
from yuanhai.engine import experimental_r25 as r25

YANG_GAN = "甲丙戊庚壬"
GAN_HE = {"甲": "己", "己": "甲", "乙": "庚", "庚": "乙", "丙": "辛", "辛": "丙",
          "丁": "壬", "壬": "丁", "戊": "癸", "癸": "戊"}
HE_REL = {"正印": "母", "正财": "妻", "偏财": "妾（父）", "正官": "女", "比肩": "姊妹",
          "伤官": "祖母", "食神": "孙女"}
XIUQIU = ("衰", "病", "死", "墓", "绝")
SHENGWANG = ("长生", "冠带", "临官", "帝旺")
ZI_NUM = {"长生": 7, "沐浴": 2, "冠带": 3, "临官": 3, "帝旺": 5, "衰": 2,
          "病": 1, "死": 0, "墓": 2, "绝": 1, "胎": 1, "养": 2}
ZI_NOTE = {"长生": "旬中半合主七子", "沐浴": "一双保吉康", "冠带": "三子位", "临官": "三子位",
           "帝旺": "五子自成行", "衰": "二子", "病": "一子", "死": "至老没儿郎",
           "墓": "难保双", "绝": "一个子", "胎": "头女有姑娘", "养": "三子只留二"}

RULES = {
    "R-SS-70": {"paragraph_id": "YH-012-P007", "name": "六亲作合不正",
                "quote": "正印作合母不正；财作合妻不正；官作合女不正；偏财作合妾不正；比肩作合姊妹不正；伤官作合祖母不正；食神作合孙女不正。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-71": {"paragraph_id": "YH-012-P009", "name": "五行空亡吉凶",
                "quote": "金空则鸣，火空则发，水空则流，此三者上吉；木空则朽，土空则崩，二者主凶。",
                "level": "原文（旬空按六十甲子旬推导）"},
    "R-SS-72": {"paragraph_id": "YH-012-P013", "name": "剋父（比劫/日主局/父临死绝冲刑，官杀救）",
                "quote": "如甲日以戊为父，再见甲寅字、或木局全、或临死绝冲刑之地，主剋父也；不然，主离异不睦、或疾病残伤。若得庚字申字救，庶无大害。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-73": {"paragraph_id": "YH-012-P014", "name": "父衰有疾少靠",
                "quote": "如甲旺戊衰，亦主有疾少靠。", "level": "原文（条件操作化为推导）"},
    "R-SS-74": {"paragraph_id": "YH-012-P016", "name": "父临杀地",
                "quote": "如临杀地，父死他乡。", "level": "原文（条件操作化为推导）"},
    "R-SS-75": {"paragraph_id": "YH-012-P017", "name": "父居衰败墓绝",
                "quote": "居衰败受制之处、墓绝之地，主父平常，不得父力也。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-76": {"paragraph_id": "YH-012-P020", "name": "财剋母 / 财多母嫁二夫",
                "quote": "如甲日以癸为母，遇己丑未主剋母；见多，主母嫁二夫。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-77": {"paragraph_id": "YH-012-P023", "name": "印临长生母慈淑",
                "quote": "如印长生，主母慈淑寿长、益和子母。", "level": "原文（条件操作化为推导）"},
    "R-SS-78": {"paragraph_id": "YH-012-P024", "name": "母临阳刃绝墓",
                "quote": "如临阳刃杀地、或值绝墓孤寡，主母不贤或有残疾不睦。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-79": {"paragraph_id": "YH-012-P029", "name": "官杀剋兄伤弟",
                "quote": "见庚则剋兄，见辛则伤弟。", "level": "原文（条件操作化为推导）"},
    "R-SS-80": {"paragraph_id": "YH-012-P030", "name": "比劫多争财",
                "quote": "甲木旺相，兄姊争财；甲乙寅卯既多，则兄弟姊妹夺财不和，争斗是非。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-81": {"paragraph_id": "YH-012-P039", "name": "比劫成局伤妻",
                "quote": "又见乙木局，亥卯未伤妻。", "level": "原文（条件操作化为推导）"},
    "R-SS-82": {"paragraph_id": "YH-012-P041", "name": "财临衰败墓绝",
                "quote": "财衰败墓绝，主妻有疾不贤，否则年高再嫁。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-83": {"paragraph_id": "YH-012-P045", "name": "日月坐财官妻内助",
                "quote": "日下月下坐财官，主妻多内助，更得妻财。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-84": {"paragraph_id": "YH-012-P046", "name": "偏财得位妾胜妻",
                "quote": "偏财得位，妾胜于妻。", "level": "原文（条件操作化为推导）"},
    "R-SS-85": {"paragraph_id": "YH-012-P047", "name": "财旺妻不容妾",
                "quote": "主财自旺，妻不容妾。", "level": "原文（条件操作化为推导）"},
    "R-SS-86": {"paragraph_id": "YH-012-P048", "name": "官杀重见妻招干蛊",
                "quote": "官杀重见，妻招干蛊可畏。", "level": "原文（条件操作化为推导）"},
    "R-SS-87": {"paragraph_id": "YH-012-P049", "name": "财官并美怕妻",
                "quote": "财官并美，为人怕妻；见杀尤忌。", "level": "原文（条件操作化为推导）"},
    "R-SS-88": {"paragraph_id": "YH-012-P050", "name": "财多身弱妻胜夫",
                "quote": "财多身弱，妻反胜夫。", "level": "原文（条件操作化为推导）"},
    "R-SS-89": {"paragraph_id": "YH-012-P051", "name": "财命有气得妻力",
                "quote": "财命有气，妻妾和顺，是得妻力。", "level": "原文（条件操作化为推导）"},
    "R-SS-90": {"paragraph_id": "YH-012-P057", "name": "阳日阳时男女先后",
                "quote": "阳日阳时男重见；阳日阴时，先男后女；阴日阴时女重见；阴日阳时，先女后男。",
                "level": "原文（干支阴阳逐字操作化）"},
    "R-SS-91": {"paragraph_id": "YH-012-P058", "name": "伤官见官子孙凶顽",
                "quote": "伤官见官，子孙凶顽。", "level": "原文（条件操作化为推导）"},
    "R-SS-92": {"paragraph_id": "YH-012-P059", "name": "时上伤官及空亡难为子息",
                "quote": "时上伤官及空亡，难为子息。", "level": "原文（旬空按六十甲子旬推导）"},
    "R-SS-93": {"paragraph_id": "YH-012-P060", "name": "女命印梟夺子",
                "quote": "女命取伤官是子，食神是女；若见印綬梟神，难得子也。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-94": {"paragraph_id": "YH-012-P061", "name": "男命官杀得地有子 / 太过 / 死绝减半",
                "quote": "男命官杀得地，而稟中和者，言其有子。将生成之数断之，生旺倍加，死绝减半；太过不及，不以此断。太过有子而多剋夭、或凶顽；不及则少生养。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-95": {"paragraph_id": "YH-012-P063", "name": "子息数（时支十二运）",
                "quote": "且如甲子之日，甲子之时：庚死于子，死中至老没儿郎",
                "level": "原文（十二运数表逐字操作化）"},
    "R-SS-96": {"paragraph_id": "YH-012-P064", "name": "无子星运行官杀旺乡",
                "quote": "且如八字中若无子星，时上又不生旺，运行官杀旺乡，主有子；运过却无。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-97": {"paragraph_id": "YH-012-P065", "name": "官杀子星行伤食衰运",
                "quote": "如柱中有官杀，而行伤、食、休、衰、绝、弱之运，伤损其子；运过方存。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-98": {"paragraph_id": "YH-012-P066", "name": "一杀一子二杀二子",
                "quote": "八字有一杀一子，二杀二子，无杀无子。", "level": "原文（条件操作化为推导）"},
    "R-SS-99": {"paragraph_id": "YH-012-P067", "name": "身杀两停多子",
                "quote": "如柱中身杀两停，而杀逢旺乡，就作多子断之；亦看财神何如，逐时增减，多寡推之。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-100": {"paragraph_id": "YH-012-P069", "name": "小儿财多庶出螟蛉",
                 "quote": "凡小儿命，见财多，必庶出螟蛉，剋父母也；若幼年行运于财旺之乡亦然。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-101": {"paragraph_id": "YH-012-P071", "name": "小儿身旺印生 / 身弱难养",
                 "quote": "夫小儿命，大要身旺，最喜印綬生之，无财剋之，则易生灾少。不要官星七杀、阳刃伤官太旺，身旺亦多灾；身弱则难养。",
                 "level": "原文（条件操作化为推导）"},
}


def _res(rule_id, status, verdict, detail, checks):
    meta = RULES[rule_id]
    return {"rule_id": rule_id, "name": meta["name"], "paragraph_id": meta["paragraph_id"],
            "quote": meta["quote"], "level": meta["level"], "status": status,
            "verdict": verdict, "detail": detail, "checks": checks}


def _na(rule_id, detail="非男命，妻妾条不适用（女命取官为夫）。", checks=None):
    return _res(rule_id, "not_applicable", "—", detail, checks or ["性别=女命"])


def _carriers(chart, dm, names):
    return ss._carriers(chart, dm, names)


def _cai(chart, dm):
    return _carriers(chart, dm, ("正财", "偏财"))


def _guan_sha(chart, dm):
    return _carriers(chart, dm, ("正官", "偏官"))


def _month_branch(chart):
    return chart["pillars"][1]["branch"]


def _month_god(chart, dm):
    return ss._month_god(chart, dm)


def _xunkong(gz):
    """旬空（按六十甲子旬推导：旬首甲所领十支之外二支）。"""
    s = relations.GAN.index(gz[0])
    b = relations.ZHI.index(gz[1])
    head_b = (b - s) % 12
    return {relations.ZHI[(head_b + 10) % 12], relations.ZHI[(head_b + 11) % 12]}


def _day_xunkong(chart):
    p = chart["pillars"][2]
    return _xunkong(p["stem"] + p["branch"])


def _has_ju(branches, elem):
    out = []
    for trio, e in xj.SANHE:
        if e == elem and all(b in branches for b in trio):
            out.append("三合" + trio)
    for trio, e in xj.SANHUI:
        if e == elem and all(b in branches for b in trio):
            out.append("三会" + trio)
    return out


def rule_liuqin_zuohe(chart):
    """R-SS-70 六亲作合不正：六亲星透干（含日干作比肩）与另一透干五合。"""
    dm = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    hits = []
    for i, p in enumerate(pillars):
        g = "比肩" if p["position"] == "日" else ss._god(dm, p["stem"])
        if g not in HE_REL:
            continue
        for j, q in enumerate(pillars):
            if j == i:
                continue
            if GAN_HE.get(p["stem"]) == q["stem"]:
                hits.append("{}{}（{}）合{}干{}".format(p["position"], p["stem"], g, q["position"], q["stem"]))
    checks = ["作合=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-70", "triggered", "六亲作合（不正候选）",
                    "六亲星透干被合（{}），合「正印作合母不正；财作合妻不正；官作合女不正；"
                    "偏财作合妾不正；比肩作合姊妹不正；伤官作合祖母不正；食神作合孙女不正」。".format("；".join(hits)), checks)
    return _res("R-SS-70", "not_triggered", "—", "六亲星透干未见五合。", checks)


def rule_wuxing_kongwang(chart):
    """R-SS-71 五行空亡吉凶：落旬空之支五行——金火水吉，木土凶。"""
    kong = _day_xunkong(chart)
    hits = []
    for p in chart["pillars"]:
        if p["branch"] in kong:
            hits.append("{}支{}({})".format(p["position"], p["branch"], relations.ELEM_OF_ZHI[p["branch"]]))
    elems = [relations.ELEM_OF_ZHI[p["branch"]] for p in chart["pillars"] if p["branch"] in kong]
    checks = ["日柱旬空=" + "".join(sorted(kong)), "落空支=" + ("、".join(hits) or "无")]
    if not elems:
        return _res("R-SS-71", "not_triggered", "—", "四柱地支不落旬空。", checks)
    ji = [e for e in elems if e in ("金", "火", "水")]
    xiong = [e for e in elems if e in ("木", "土")]
    if ji and xiong:
        return _res("R-SS-71", "triggered", "空亡吉凶并见（原文）",
                    "落空之支{}，合「金空则鸣，火空则发，水空则流，此三者上吉；木空则朽，土空则崩，二者主凶」吉凶并见。".format(
                        "、".join(hits)), checks)
    if ji:
        return _res("R-SS-71", "triggered", "空亡上吉（原文）",
                    "落空之支{}属金火水，合「金空则鸣，火空则发，水空则流，此三者上吉」。".format("、".join(hits)), checks)
    return _res("R-SS-71", "triggered", "空亡主凶（原文）",
                "落空之支{}属木土，合「木空则朽，土空则崩，二者主凶」。".format("、".join(hits)), checks)


def rule_ke_fu(chart):
    """R-SS-72 剋父：偏财（父星）见比劫重/日主局全/临死绝冲刑；官杀为救。"""
    dm = chart["day_master"]["stem"]
    me, _guan, _yin, cai_elem, _shi = ss._elems(dm)
    father = _carriers(chart, dm, ("偏财",))
    if not father:
        return _res("R-SS-72", "not_applicable", "—", "原局无偏财（父星）载体。", ["偏财载体=0"])
    bj = ss._bijie_pillars(chart, dm)
    branches = ss._branches(chart)
    ju = _has_ju(branches, me)
    pillars = chart["pillars"]
    fu_shuai = []
    for i in father:
        b = pillars[i]["branch"]
        yun = ss.CHANGSHENG[cai_elem][b]
        if yun in ("死", "绝", "墓"):
            fu_shuai.append("{}支{}临{}".format(pillars[i]["position"], b, yun))
        for j, b2 in enumerate(branches):
            if j != i and (xj._clash(b, b2) or xj._xing(b, b2)):
                fu_shuai.append("{}支{}被{}冲刑".format(pillars[i]["position"], b, b2))
    jiu = _guan_sha(chart, dm)
    checks = ["偏财载体柱数={}".format(len(father)), "比劫载体柱数={}".format(len(bj)),
              "日主五行局全=" + ("、".join(ju) or "无"),
              "父星临死绝冲刑=" + ("、".join(fu_shuai) or "无"),
              "官杀救=" + ("有（{}柱）".format(len(jiu)) if jiu else "无")]
    hit = len(bj) >= 2 or bool(ju) or bool(fu_shuai)
    if not hit:
        return _res("R-SS-72", "not_triggered", "—", "未见比劫重、日主局全、父星临死绝冲刑。", checks)
    if jiu:
        return _res("R-SS-72", "triggered", "有救（原文：得庚申字救）",
                    "父星见剋而有官杀制比劫为救，合「若得庚字申字救，庶无大害」。", checks)
    return _res("R-SS-72", "triggered", "剋父（原文凶候选）",
                "偏财（父星）见比劫重/日主局全/临死绝冲刑而无救，合「主剋父也；不然，主离异不睦、或疾病残伤」（仅原文呈现）。", checks)


def rule_fu_shuai(chart):
    """R-SS-73 父衰有疾少靠：日主旺（G17）而偏财（父星）载体<=1。"""
    dm = chart["day_master"]["stem"]
    father = _carriers(chart, dm, ("偏财",))
    if not father:
        return _res("R-SS-73", "not_applicable", "—", "原局无偏财（父星）载体。", ["偏财载体=0"])
    g17 = ss._g17(chart)
    checks = ["G17 旺衰=" + g17, "偏财载体柱数={}".format(len(father))]
    if g17 == "旺" and len(father) <= 1:
        return _res("R-SS-73", "triggered", "父衰有疾少靠（原文候选）",
                    "日主旺而偏财仅{}柱，合「甲旺戊衰，亦主有疾少靠」。".format(len(father)), checks)
    if g17 == "旺" or len(father) <= 1:
        return _res("R-SS-73", "indeterminate", "—", "日主旺与父星衰未兼备。", checks)
    return _res("R-SS-73", "not_triggered", "—", "父星不衰。", checks)


def rule_fu_lin_shadi(chart):
    """R-SS-74 父临杀地：偏财透干而坐支本气为官杀。"""
    dm = chart["day_master"]["stem"]
    father = _carriers(chart, dm, ("偏财",))
    if not father:
        return _res("R-SS-74", "not_applicable", "—", "原局无偏财（父星）载体。", ["偏财载体=0"])
    hits = [p for p in chart["pillars"] if p["position"] != "日"
            and ss._god(dm, p["stem"]) == "偏财"
            and ss._god(dm, ss._benqi(p["branch"])) in ("正官", "偏官")]
    checks = ["偏财透干坐官杀=" + ("、".join(p["stem"] + p["branch"] for p in hits) or "无")]
    if hits:
        return _res("R-SS-74", "triggered", "父死他乡（原文凶候选）",
                    "偏财（父星）坐支官杀（{}），合「如临杀地，父死他乡」（仅原文呈现）。".format(
                        "、".join(p["stem"] + p["branch"] for p in hits)), checks)
    return _res("R-SS-74", "not_triggered", "—", "偏财未坐官杀支。", checks)


def rule_fu_shuai_jue(chart):
    """R-SS-75 父居衰败墓绝：偏财五行临月令衰病死墓绝。"""
    dm = chart["day_master"]["stem"]
    father = _carriers(chart, dm, ("偏财",))
    if not father:
        return _res("R-SS-75", "not_applicable", "—", "原局无偏财（父星）载体。", ["偏财载体=0"])
    _me, _guan, _yin, cai_elem, _shi = ss._elems(dm)
    mb = _month_branch(chart)
    yun = ss.CHANGSHENG[cai_elem][mb]
    checks = ["偏财五行={} 月支{}十二运={}".format(cai_elem, mb, yun)]
    if yun in XIUQIU:
        return _res("R-SS-75", "triggered", "父平常不得父力（原文候选）",
                    "偏财（父星）五行临月令{}，合「居衰败受制之处、墓绝之地，主父平常，不得父力也」。".format(yun), checks)
    return _res("R-SS-75", "not_triggered", "—", "父星五行临月令{}（非衰败墓绝）。".format(yun), checks)


def rule_cai_ke_mu(chart):
    """R-SS-76 财剋母：正印（母星）与财并见；财载体>=2 加母嫁二夫候选。"""
    dm = chart["day_master"]["stem"]
    yin = _carriers(chart, dm, ("正印",))
    cai = _cai(chart, dm)
    checks = ["正印载体柱数={}".format(len(yin)), "财载体柱数={}".format(len(cai))]
    if not yin:
        return _res("R-SS-76", "not_applicable", "—", "原局无正印（母星）载体。", checks)
    if not cai:
        return _res("R-SS-76", "not_triggered", "—", "有正印而原局无财载体。", checks)
    if len(cai) >= 2:
        return _res("R-SS-76", "triggered", "剋母·母嫁二夫（原文类比候选）",
                    "正印见财且财载体{}柱（见多），合「遇财主剋母；见多，主母嫁二夫」（原文类比，不落现实身份）。".format(len(cai)), checks)
    return _res("R-SS-76", "triggered", "剋母（原文候选）",
                "正印见财载体1柱，合「如甲日以癸为母，遇己丑未主剋母」（仅原文呈现）。", checks)


def rule_yin_changsheng(chart):
    """R-SS-77 印临长生：印五行临月支或日支长生。"""
    dm = chart["day_master"]["stem"]
    yin = _carriers(chart, dm, ("正印", "偏印"))
    if not yin:
        return _res("R-SS-77", "not_applicable", "—", "原局无印（母星）载体。", ["印载体=0"])
    yin_elem = ss._elems(dm)[2]
    pillars = chart["pillars"]
    mb, db = pillars[1]["branch"], pillars[2]["branch"]
    ym, yd = ss.CHANGSHENG[yin_elem][mb], ss.CHANGSHENG[yin_elem][db]
    checks = ["印五行={} 月支{}十二运={} 日支{}十二运={}".format(yin_elem, mb, ym, db, yd)]
    if "长生" in (ym, yd):
        return _res("R-SS-77", "triggered", "母慈淑寿长（原文候选）",
                    "印星临长生（月令{}／日支{}），合「如印长生，主母慈淑寿长、益和子母」。".format(ym, yd), checks)
    return _res("R-SS-77", "not_triggered", "—", "印星未临长生。", checks)


def rule_mu_lin_rensha(chart):
    """R-SS-78 母临阳刃绝墓：印载体见阳刃/日刃，或印五行临月令绝墓死。"""
    dm = chart["day_master"]["stem"]
    yin = _carriers(chart, dm, ("正印", "偏印"))
    if not yin:
        return _res("R-SS-78", "not_applicable", "—", "原局无印（母星）载体。", ["印载体=0"])
    d = r25.detect(chart)
    has_ren = bool(d.get("阳刃")) or bool(d.get("日刃"))
    yin_elem = ss._elems(dm)[2]
    mb = _month_branch(chart)
    yun = ss.CHANGSHENG[yin_elem][mb]
    checks = ["阳刃/日刃=" + str(has_ren), "印五行={} 月支{}十二运={}".format(yin_elem, mb, yun)]
    if has_ren or yun in ("绝", "墓", "死"):
        return _res("R-SS-78", "triggered", "母不贤或有疾（原文候选）",
                    "印星临阳刃/绝墓死（阳刃={}，月令十二运={}），合「如临阳刃杀地、或值绝墓孤寡，主母不贤或有残疾不睦」"
                    "（孤寡查法表未建）。".format(has_ren, yun), checks)
    return _res("R-SS-78", "not_triggered", "—", "印星未临阳刃绝墓。", checks)


def rule_gansha_ke_xiong(chart):
    """R-SS-79 官杀剋兄伤弟：七杀见比肩（剋兄）、正官见劫财（伤弟）。"""
    dm = chart["day_master"]["stem"]
    xiong = _carriers(chart, dm, ("比肩",))
    di = _carriers(chart, dm, ("劫财",))
    if not xiong and not di:
        return _res("R-SS-79", "not_applicable", "—", "原局无比劫（兄弟星）载体。", ["比劫载体=0"])
    sha = _carriers(chart, dm, ("偏官",))
    guan = _carriers(chart, dm, ("正官",))
    hits = []
    if xiong and sha:
        hits.append("七杀见比肩（剋兄）")
    if di and guan:
        hits.append("正官见劫财（伤弟）")
    checks = ["比肩载体={} 七杀载体={}".format(len(xiong), len(sha)),
              "劫财载体={} 正官载体={}".format(len(di), len(guan))]
    if hits:
        return _res("R-SS-79", "triggered", "剋兄伤弟（原文候选）",
                    "{}，合「见庚则剋兄，见辛则伤弟」（仅原文呈现）。".format("；".join(hits)), checks)
    return _res("R-SS-79", "not_triggered", "—", "未见官杀剋比劫组合。", checks)


def rule_bijie_duo_zhengcai(chart):
    """R-SS-80 比劫多争财：比劫载体>=2 且财载体>=1。"""
    dm = chart["day_master"]["stem"]
    bj = ss._bijie_pillars(chart, dm)
    cai = _cai(chart, dm)
    checks = ["比劫载体柱数={}".format(len(bj)), "财载体柱数={}".format(len(cai))]
    if len(bj) >= 2 and cai:
        return _res("R-SS-80", "triggered", "兄弟姊妹夺财不和（原文候选）",
                    "比劫载体{}柱而财载体{}柱，合「兄弟姊妹夺财不和，争斗是非」。".format(len(bj), len(cai)), checks)
    if len(bj) >= 2:
        return _res("R-SS-80", "indeterminate", "—", "比劫多而原局无财载体。", checks)
    return _res("R-SS-80", "not_triggered", "—", "比劫载体不足两柱。", checks)


def rule_bijie_ju_shangqi(chart, gender="M"):
    """R-SS-81 比劫成局伤妻：支全比劫三合或三会（男命）。"""
    if gender != "M":
        return _na("R-SS-81")
    dm = chart["day_master"]["stem"]
    me = relations.ELEM_OF_GAN[dm]
    ju = _has_ju(ss._branches(chart), me)
    checks = ["日主五行={} 局全={}".format(me, "、".join(ju) or "无")]
    if ju:
        return _res("R-SS-81", "triggered", "比劫成局伤妻（原文候选）",
                    "支全{}（日主比劫局），合「又见乙木局，亥卯未伤妻」。".format("、".join(ju)), checks)
    return _res("R-SS-81", "not_triggered", "—", "四支未全比劫三合/三会。", checks)


def rule_cai_shuai_mu_jue(chart, gender="M"):
    """R-SS-82 财临衰败墓绝：财五行临月令衰病死墓绝（男命）。"""
    if gender != "M":
        return _na("R-SS-82")
    dm = chart["day_master"]["stem"]
    cai = _cai(chart, dm)
    if not cai:
        return _res("R-SS-82", "not_applicable", "—", "原局无财星载体。", ["财载体=0"])
    cai_elem = ss._elems(dm)[3]
    mb = _month_branch(chart)
    yun = ss.CHANGSHENG[cai_elem][mb]
    checks = ["财五行={} 月支{}十二运={}".format(cai_elem, mb, yun)]
    if yun in XIUQIU:
        return _res("R-SS-82", "triggered", "妻有疾不贤/年高再嫁（原文候选）",
                    "财星临月令{}，合「财衰败墓绝，主妻有疾不贤，否则年高再嫁」（仅原文呈现）。".format(yun), checks)
    return _res("R-SS-82", "not_triggered", "—", "财星临月令{}（非衰败墓绝）。".format(yun), checks)


def rule_riyue_zuo_caiguan(chart, gender="M"):
    """R-SS-83 日月坐财官妻内助：日支或月支本气为财官（男命）。"""
    if gender != "M":
        return _na("R-SS-83")
    dm = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    hits = []
    for idx, label in ((1, "月"), (2, "日")):
        b = pillars[idx]["branch"]
        g = ss._god(dm, ss._benqi(b))
        if g in ("正财", "偏财", "正官", "偏官"):
            hits.append("{}支{}本气{}".format(label, b, g))
    checks = ["日月支本气财官=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-83", "triggered", "妻多内助得妻财（原文候选）",
                    "日下月下坐财官（{}），合「主妻多内助，更得妻财」。".format("、".join(hits)), checks)
    return _res("R-SS-83", "not_triggered", "—", "日月支本气非财官。", checks)


def rule_piancai_dewei(chart, gender="M"):
    """R-SS-84 偏财得位妾胜妻：偏财载体数 > 正财载体数（男命）。"""
    if gender != "M":
        return _na("R-SS-84")
    dm = chart["day_master"]["stem"]
    zheng = _carriers(chart, dm, ("正财",))
    pian = _carriers(chart, dm, ("偏财",))
    checks = ["正财载体={} 偏财载体={}".format(len(zheng), len(pian))]
    if not zheng and not pian:
        return _res("R-SS-84", "not_applicable", "—", "原局无财星载体。", checks)
    if len(pian) > len(zheng):
        return _res("R-SS-84", "triggered", "妾胜于妻（原文候选）",
                    "偏财载体{}柱多于正财{}柱，合「偏财得位，妾胜于妻」。".format(len(pian), len(zheng)), checks)
    if len(pian) == len(zheng) and pian:
        return _res("R-SS-84", "indeterminate", "—", "偏正财等量，胜负未定。", checks)
    return _res("R-SS-84", "not_triggered", "—", "偏财不多于正财。", checks)


def rule_caiwang_qiburonqie(chart, gender="M"):
    """R-SS-85 财旺妻不容妾：正财载体>=2 且偏财载体>=1（男命）。"""
    if gender != "M":
        return _na("R-SS-85")
    dm = chart["day_master"]["stem"]
    zheng = _carriers(chart, dm, ("正财",))
    pian = _carriers(chart, dm, ("偏财",))
    checks = ["正财载体={} 偏财载体={}".format(len(zheng), len(pian))]
    if len(zheng) >= 2 and pian:
        return _res("R-SS-85", "triggered", "妻不容妾（原文候选）",
                    "正财载体{}柱自旺而偏财{}柱，合「主财自旺，妻不容妾」。".format(len(zheng), len(pian)), checks)
    if not pian:
        return _res("R-SS-85", "not_applicable", "—", "原局无偏财（妾）载体。", checks)
    return _res("R-SS-85", "not_triggered", "—", "正财不旺（载体不足两柱）。", checks)


def rule_guansha_chongjian_qizhao(chart, gender="M"):
    """R-SS-86 官杀重见妻招干蛊：官杀载体>=2（男命）。"""
    if gender != "M":
        return _na("R-SS-86")
    dm = chart["day_master"]["stem"]
    guan = _guan_sha(chart, dm)
    checks = ["官杀载体柱数={}".format(len(guan))]
    if len(guan) >= 2:
        return _res("R-SS-86", "triggered", "妻招干蛊可畏（原文候选）",
                    "官杀载体{}柱重见，合「官杀重见，妻招干蛊可畏」。".format(len(guan)), checks)
    return _res("R-SS-86", "not_triggered", "—", "官杀载体不足两柱。", checks)


def rule_caiguan_bingmei_paqi(chart, gender="M"):
    """R-SS-87 财官并美怕妻：财载体>=1 且官杀载体>=1；见七杀加「尤忌」（男命）。"""
    if gender != "M":
        return _na("R-SS-87")
    dm = chart["day_master"]["stem"]
    cai = _cai(chart, dm)
    guan = _carriers(chart, dm, ("正官",))
    sha = _carriers(chart, dm, ("偏官",))
    checks = ["财载体={} 正官载体={} 七杀载体={}".format(len(cai), len(guan), len(sha))]
    if not (cai and (guan or sha)):
        return _res("R-SS-87", "not_applicable", "—", "非「财官并美」（财或官杀载体缺）。", checks)
    if sha:
        return _res("R-SS-87", "triggered", "怕妻·见杀尤忌（原文候选）",
                    "财官并美而见七杀，合「财官并美，为人怕妻；见杀尤忌」。", checks)
    return _res("R-SS-87", "triggered", "为人怕妻（原文候选）",
                "财与正官并见，合「财官并美，为人怕妻」。", checks)


def rule_caiduo_shenruo_qisheng(chart, gender="M"):
    """R-SS-88 财多身弱妻胜夫：财载体>=2 且 G17 弱（男命）。"""
    if gender != "M":
        return _na("R-SS-88")
    dm = chart["day_master"]["stem"]
    cai = _cai(chart, dm)
    g17 = ss._g17(chart)
    checks = ["财载体柱数={}".format(len(cai)), "G17 旺衰=" + g17]
    if len(cai) < 2:
        return _res("R-SS-88", "not_applicable", "—", "财载体不足两柱，非「财多」。", checks)
    if g17 == "弱":
        return _res("R-SS-88", "triggered", "妻反胜夫（原文候选）",
                    "财多（{}柱）而身弱，合「财多身弱，妻反胜夫」。".format(len(cai)), checks)
    return _res("R-SS-88", "indeterminate", "—", "财多而 G17 非弱（{}）。".format(g17), checks)


def rule_cai_youqi_deqili(chart, gender="M"):
    """R-SS-89 财命有气得妻力：财五行临月令长生/冠带/临官/帝旺（男命）。"""
    if gender != "M":
        return _na("R-SS-89")
    dm = chart["day_master"]["stem"]
    cai = _cai(chart, dm)
    if not cai:
        return _res("R-SS-89", "not_applicable", "—", "原局无财星载体。", ["财载体=0"])
    cai_elem = ss._elems(dm)[3]
    mb = _month_branch(chart)
    yun = ss.CHANGSHENG[cai_elem][mb]
    checks = ["财五行={} 月支{}十二运={}".format(cai_elem, mb, yun)]
    if yun in SHENGWANG:
        return _res("R-SS-89", "triggered", "妻妾和顺得妻力（原文候选）",
                    "财星临月令{}（有气），合「财命有气，妻妾和顺，是得妻力」。".format(yun), checks)
    return _res("R-SS-89", "not_triggered", "—", "财星临月令{}（非生旺）。".format(yun), checks)


def rule_yangri_yangshi(chart):
    """R-SS-90 阳日阳时男女先后：日干阴阳 × 时干阴阳。"""
    dm = chart["day_master"]["stem"]
    hs = chart["pillars"][3]["stem"]
    dy, hy = dm in YANG_GAN, hs in YANG_GAN
    if dy and hy:
        verdict, line = "男重见（原文）", "阳日阳时男重见"
    elif dy and not hy:
        verdict, line = "先男后女（原文）", "阳日阴时，先男后女"
    elif not dy and not hy:
        verdict, line = "女重见（原文）", "阴日阴时女重见"
    else:
        verdict, line = "先女后男（原文）", "阴日阳时，先女后男"
    checks = ["日干={}（{}）".format(dm, "阳" if dy else "阴"),
              "时干={}（{}）".format(hs, "阳" if hy else "阴")]
    return _res("R-SS-90", "triggered", verdict,
                "日干{}、时干{}，合「{}」。".format(dm, hs, line), checks)


def rule_shangguan_jianguan_zisun(chart):
    """R-SS-91 伤官见官子孙凶顽：伤官载体>=1 且正官载体>=1。"""
    dm = chart["day_master"]["stem"]
    shang = _carriers(chart, dm, ("伤官",))
    guan = _carriers(chart, dm, ("正官",))
    checks = ["伤官载体={} 正官载体={}".format(len(shang), len(guan))]
    if shang and guan:
        return _res("R-SS-91", "triggered", "子孙凶顽（原文候选）",
                    "伤官与正官并见，合「伤官见官，子孙凶顽」。", checks)
    return _res("R-SS-91", "not_applicable", "—", "非「伤官见官」。", checks)


def rule_shishang_shangguan_kongwang(chart):
    """R-SS-92 时上伤官及空亡难为子息：时干/时支本气伤官，或时支落旬空。"""
    dm = chart["day_master"]["stem"]
    hour = chart["pillars"][3]
    kong = _day_xunkong(chart)
    hits = []
    if ss._god(dm, hour["stem"]) == "伤官":
        hits.append("时干{}伤官".format(hour["stem"]))
    if ss._god(dm, ss._benqi(hour["branch"])) == "伤官":
        hits.append("时支{}本气伤官".format(hour["branch"]))
    if hour["branch"] in kong:
        hits.append("时支{}落旬空（{}）".format(hour["branch"], "".join(sorted(kong))))
    checks = ["时柱={}{}".format(hour["stem"], hour["branch"]),
              "日柱旬空=" + "".join(sorted(kong)), "命中=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-92", "triggered", "难为子息（原文候选）",
                    "时上见{}，合「时上伤官及空亡，难为子息」。".format("、".join(hits)), checks)
    return _res("R-SS-92", "not_triggered", "—", "时上无伤官亦不落旬空。", checks)


def rule_nv_yin_xiao_duozi(chart, gender="M"):
    """R-SS-93 女命印梟夺子：女命食伤（子星）载体>=1 而印/枭载体>=1。"""
    if gender != "F":
        return _res("R-SS-93", "not_applicable", "—", "非女命，不适用。", ["性别=非女命"])
    dm = chart["day_master"]["stem"]
    zi = _carriers(chart, dm, ("伤官", "食神"))
    yin = _carriers(chart, dm, ("正印", "偏印"))
    checks = ["食伤（子星）载体={}".format(len(zi)), "印/枭载体={}".format(len(yin))]
    if not zi:
        return _res("R-SS-93", "not_applicable", "—", "原局无食伤（子星）载体。", checks)
    if yin:
        return _res("R-SS-93", "triggered", "难得子（原文候选）",
                    "食伤见印/枭（{}柱），合「女命取伤官是子，食神是女；若见印綬梟神，难得子也」"
                    "（与 P003 妇人配属「食神是男、伤官是女」存张力，并列不裁）。".format(len(yin)), checks)
    return _res("R-SS-93", "not_triggered", "—", "有食伤而原局无印/枭载体。", checks)


def rule_nan_guansha_dezi(chart, gender="M"):
    """R-SS-94 男命官杀得地有子 / 太过 / 死绝减半：官杀五行临月令十二运。"""
    if gender != "M":
        return _res("R-SS-94", "not_applicable", "—", "非男命，不适用（女命子星取食伤）。", ["性别=女命"])
    dm = chart["day_master"]["stem"]
    guan = _guan_sha(chart, dm)
    if not guan:
        return _res("R-SS-94", "not_applicable", "—", "原局无官杀（子星）载体。", ["官杀载体=0"])
    guan_elem = ss._elems(dm)[1]
    mb = _month_branch(chart)
    yun = ss.CHANGSHENG[guan_elem][mb]
    checks = ["官杀载体柱数={}".format(len(guan)),
              "官杀五行={} 月支{}十二运={}".format(guan_elem, mb, yun)]
    if len(guan) >= 3:
        return _res("R-SS-94", "triggered", "太过有子而多剋夭（原文候选）",
                    "官杀载体{}柱太过，合「太过有子而多剋夭、或凶顽」。".format(len(guan)), checks)
    if yun in SHENGWANG:
        return _res("R-SS-94", "triggered", "官杀得地有子（原文候选）",
                    "官杀临月令{}（生旺），合「男命官杀得地，而稟中和者，言其有子」。".format(yun), checks)
    if yun in ("死", "墓", "绝"):
        return _res("R-SS-94", "triggered", "死绝减半（原文候选）",
                    "官杀临月令{}，合「死绝减半」；不及则少生养。".format(yun), checks)
    return _res("R-SS-94", "indeterminate", "—", "官杀临月令{}，生旺/死绝未及。".format(yun), checks)


def rule_zisun_shu(chart, gender="M"):
    """R-SS-95 子息数（时支十二运）：子星（官杀）五行临日时支十二运取数。"""
    if gender != "M":
        return _res("R-SS-95", "not_applicable", "—", "非男命，不适用（女命子星取食伤）。", ["性别=女命"])
    dm = chart["day_master"]["stem"]
    guan_elem = ss._elems(dm)[1]
    hour_b = chart["pillars"][3]["branch"]
    yun = ss.CHANGSHENG[guan_elem][hour_b]
    n = ZI_NUM[yun]
    checks = ["日干=" + dm, "子星五行={} 时支{}十二运={}".format(guan_elem, hour_b, yun),
              "原文数={}（{}）".format(n, ZI_NOTE[yun])]
    return _res("R-SS-95", "triggered", "子息数（原文推法）",
                "日干{}，子星（官杀）五行{}，时支{}临{} → 原文数{}（{}）。".format(
                    dm, guan_elem, hour_b, yun, n, ZI_NOTE[yun]), checks)


def rule_wu_zixing_luck(chart, dayun=None, gender="M"):
    """R-SS-96 无子星运行官杀旺乡：男命原局无官杀、时支非生旺，大运见官杀。"""
    if gender != "M":
        return _res("R-SS-96", "not_applicable", "—", "非男命，不适用（女命子星取食伤）。", ["性别=女命"])
    dm = chart["day_master"]["stem"]
    guan = _guan_sha(chart, dm)
    checks = ["原局官杀载体柱数={}".format(len(guan))]
    if guan:
        return _res("R-SS-96", "not_applicable", "—", "原局有子星（官杀）。", checks)
    guan_elem = ss._elems(dm)[1]
    hour_b = chart["pillars"][3]["branch"]
    yun = ss.CHANGSHENG[guan_elem][hour_b]
    checks.append("时支{}，子星五行{}十二运={}".format(hour_b, guan_elem, yun))
    if yun in SHENGWANG:
        return _res("R-SS-96", "not_applicable", "—", "时上生旺（非「时上又不生旺」）。", checks)
    if not dayun:
        return _res("R-SS-96", "indeterminate", "—", "原局无子星且时上不生旺；需给定大运以判官杀旺乡。", checks)
    hits = ss._luck_hits(dm, dayun, ("正官", "偏官"))
    checks.append("大运官杀=" + ("、".join(hits) or "无"))
    if hits:
        return _res("R-SS-96", "triggered", "运行官杀旺乡主有子（原文候选）",
                    "原局无子星而大运见官杀（{}），合「运行官杀旺乡，主有子；运过却无」。".format("、".join(hits)), checks)
    return _res("R-SS-96", "not_triggered", "—", "大运{}非官杀旺乡。".format(dayun), checks)


def rule_zixing_shangshi_luck(chart, dayun=None, gender="M"):
    """R-SS-97 官杀子星行伤食衰运：原局有官杀，大运见伤食或官杀临休衰绝弱。"""
    if gender != "M":
        return _res("R-SS-97", "not_applicable", "—", "非男命，不适用（女命子星取食伤）。", ["性别=女命"])
    dm = chart["day_master"]["stem"]
    guan = _guan_sha(chart, dm)
    checks = ["原局官杀载体柱数={}".format(len(guan))]
    if not guan:
        return _res("R-SS-97", "not_applicable", "—", "原局无官杀（子星）。", checks)
    if not dayun:
        return _res("R-SS-97", "indeterminate", "—", "原局有官杀；需给定大运以判伤食休衰绝弱之运。", checks)
    hits = ss._luck_hits(dm, dayun, ("伤官", "食神"))
    guan_elem = ss._elems(dm)[1]
    yun = ss.CHANGSHENG[guan_elem][dayun[1]]
    weak = yun in ("衰", "病", "死", "墓", "绝")
    checks.append("大运伤食=" + ("、".join(hits) or "无"))
    checks.append("大运支{}，官杀五行{}十二运={}".format(dayun[1], guan_elem, yun))
    if hits or weak:
        return _res("R-SS-97", "triggered", "伤损其子（原文候选）",
                    "原局有官杀而大运{}见伤食或临{}，合「行伤、食、休、衰、绝、弱之运，伤损其子；运过方存」。".format(
                        dayun, "、".join(hits) if hits else yun), checks)
    return _res("R-SS-97", "not_triggered", "—", "大运{}非伤食休衰绝弱。".format(dayun), checks)


def rule_yisha_yizi(chart, gender="M"):
    """R-SS-98 一杀一子二杀二子：七杀载体数即原文子数（男命）。"""
    if gender != "M":
        return _res("R-SS-98", "not_applicable", "—", "非男命，不适用（女命子星取食伤）。", ["性别=女命"])
    dm = chart["day_master"]["stem"]
    sha = _carriers(chart, dm, ("偏官",))
    n = len(sha)
    if n == 0:
        line = "无杀无子"
    elif n == 1:
        line = "一杀一子"
    elif n == 2:
        line = "二杀二子"
    else:
        line = "杀多子多（按一杀一子例推）"
    checks = ["七杀载体柱数={}".format(n), "原文：" + line]
    return _res("R-SS-98", "triggered", "子数（原文推法）",
                "七杀载体{}柱 → 原文「八字有一杀一子，二杀二子，无杀无子」：{}。".format(n, line), checks)


def rule_shensha_liangting_duozi(chart, gender="M"):
    """R-SS-99 身杀两停多子：官杀载体>=2 且（G17 旺 或 月令官杀）。"""
    if gender != "M":
        return _res("R-SS-99", "not_applicable", "—", "非男命，不适用（女命子星取食伤）。", ["性别=女命"])
    dm = chart["day_master"]["stem"]
    guan = _guan_sha(chart, dm)
    g17 = ss._g17(chart)
    mg = _month_god(chart, dm)
    checks = ["官杀载体柱数={}".format(len(guan)), "G17 旺衰=" + g17, "月支本气=" + mg]
    if len(guan) < 2:
        return _res("R-SS-99", "not_applicable", "—", "官杀载体不足两柱，非「身杀两停」。", checks)
    if g17 == "旺" or mg in ("正官", "偏官"):
        return _res("R-SS-99", "triggered", "多子（原文候选）",
                    "官杀多而身旺/杀逢旺乡，合「柱中身杀两停，而杀逢旺乡，就作多子断之」。", checks)
    return _res("R-SS-99", "indeterminate", "—", "官杀多而 G17 非旺且月令非官杀。", checks)


def rule_xiaoer_caiduo_shuchu(chart, dayun=None):
    """R-SS-100 小儿财多庶出螟蛉：财载体>=2，或大运见财。"""
    dm = chart["day_master"]["stem"]
    cai = _cai(chart, dm)
    checks = ["财载体柱数={}".format(len(cai))]
    if len(cai) >= 2:
        return _res("R-SS-100", "triggered", "庶出螟蛉·剋父母（原文候选）",
                    "财载体{}柱（财多），合「凡小儿命，见财多，必庶出螟蛉，剋父母也」（原文家世类比，不落现实身份）。".format(len(cai)), checks)
    if dayun:
        hits = ss._luck_hits(dm, dayun, ("正财", "偏财"))
        checks.append("大运财=" + ("、".join(hits) or "无"))
        if hits:
            return _res("R-SS-100", "triggered", "幼年行财运亦然（原文候选）",
                        "财不多而大运见财（{}），合「若幼年行运于财旺之乡亦然」。".format("、".join(hits)), checks)
    return _res("R-SS-100", "not_triggered", "—", "财载体不足两柱。", checks)


def rule_xiaoer_shenwang_yinsheng(chart):
    """R-SS-101 小儿身旺印生 / 身弱难养：G17 旺弱、印、财、官杀、伤官、阳刃。"""
    dm = chart["day_master"]["stem"]
    g17 = ss._g17(chart)
    yin = _carriers(chart, dm, ("正印", "偏印"))
    cai = _cai(chart, dm)
    guan = _guan_sha(chart, dm)
    shang = _carriers(chart, dm, ("伤官",))
    d = r25.detect(chart)
    ren = bool(d.get("阳刃")) or bool(d.get("日刃"))
    checks = ["G17 旺衰=" + g17, "印载体={} 财载体={}".format(len(yin), len(cai)),
              "官杀载体={} 伤官载体={} 阳刃/日刃={}".format(len(guan), len(shang), ren)]
    if g17 == "弱":
        return _res("R-SS-101", "triggered", "身弱难养（原文候选）",
                    "小儿 G17 弱，合「身弱则难养」（仅原文呈现）。", checks)
    if g17 != "旺":
        return _res("R-SS-101", "indeterminate", "—", "G17 欠定，身旺身弱未定。", checks)
    bad = []
    if cai:
        bad.append("财剋印（财{}柱）".format(len(cai)))
    if len(guan) >= 2:
        bad.append("官杀太旺（{}柱）".format(len(guan)))
    if len(shang) >= 2:
        bad.append("伤官太旺（{}柱）".format(len(shang)))
    if ren:
        bad.append("阳刃")
    if bad:
        return _res("R-SS-101", "triggered", "身旺亦多灾（原文候选）",
                    "身旺而见{}，合「不要官星七杀、阳刃伤官太旺，身旺亦多灾」。".format("、".join(bad)), checks)
    if yin:
        return _res("R-SS-101", "triggered", "易生灾少（原文候选）",
                    "身旺而印綬生之、无财剋之，合「最喜印綬生之，无财剋之，则易生灾少」。", checks)
    return _res("R-SS-101", "indeterminate", "—", "身旺而无印生，亦无财官伤刃之忌。", checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 32 条六亲层规则（R-SS-70..101）。"""
    return [
        rule_liuqin_zuohe(chart),
        rule_wuxing_kongwang(chart),
        rule_ke_fu(chart),
        rule_fu_shuai(chart),
        rule_fu_lin_shadi(chart),
        rule_fu_shuai_jue(chart),
        rule_cai_ke_mu(chart),
        rule_yin_changsheng(chart),
        rule_mu_lin_rensha(chart),
        rule_gansha_ke_xiong(chart),
        rule_bijie_duo_zhengcai(chart),
        rule_bijie_ju_shangqi(chart, gender=gender),
        rule_cai_shuai_mu_jue(chart, gender=gender),
        rule_riyue_zuo_caiguan(chart, gender=gender),
        rule_piancai_dewei(chart, gender=gender),
        rule_caiwang_qiburonqie(chart, gender=gender),
        rule_guansha_chongjian_qizhao(chart, gender=gender),
        rule_caiguan_bingmei_paqi(chart, gender=gender),
        rule_caiduo_shenruo_qisheng(chart, gender=gender),
        rule_cai_youqi_deqili(chart, gender=gender),
        rule_yangri_yangshi(chart),
        rule_shangguan_jianguan_zisun(chart),
        rule_shishang_shangguan_kongwang(chart),
        rule_nv_yin_xiao_duozi(chart, gender=gender),
        rule_nan_guansha_dezi(chart, gender=gender),
        rule_zisun_shu(chart, gender=gender),
        rule_wu_zixing_luck(chart, dayun=dayun, gender=gender),
        rule_zixing_shangshi_luck(chart, dayun=dayun, gender=gender),
        rule_yisha_yizi(chart, gender=gender),
        rule_shensha_liangting_duozi(chart, gender=gender),
        rule_xiaoer_caiduo_shuchu(chart, dayun=dayun),
        rule_xiaoer_shenwang_yinsheng(chart)
    ]
