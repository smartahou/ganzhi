# -*- coding: utf-8 -*-
"""R31: 专题语义层（女命/小儿/关煞，YH-013..YH-019）规则层（实验）。

只据固定 A 本《渊海子平》原文（不引他书补义）；逐条回链固定段落，标注证据层级：
原文＝底本字面；推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气，中余气不计）。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations, canggan
from yuanhai.engine import shishen_rules as ss
from yuanhai.engine import xiji_rules as xj
from yuanhai.engine import experimental_r25 as r25

GAN_HE = {"甲": "己", "己": "甲", "乙": "庚", "庚": "乙", "丙": "辛", "辛": "丙",
          "丁": "壬", "壬": "丁", "戊": "癸", "癸": "戊"}
LIUHE = {"子": "丑", "丑": "子", "寅": "亥", "亥": "寅", "卯": "戌", "戌": "卯",
         "辰": "酉", "酉": "辰", "巳": "申", "申": "巳", "午": "未", "未": "午"}
SHENG_NUM = {"水": 1, "火": 2, "木": 3, "金": 4, "土": 5}
GUJUN_DAYS = {"甲寅": "木虎", "辛亥": "金猪", "丙午": "赤马", "戊午": "黄马", "壬子": "黑鼠"}
SIXI = (("寅申巳亥", "孤淫口便便（原文类比）"), ("子午卯酉", "定是随人走（原文类比）"),
        ("辰戌丑未", "妇道之大忌（原文类比）"))
KU_BRANCHES = ("辰", "戌", "丑", "未")
XIUQIU = ("衰", "病", "死", "墓", "绝")

RULES = {
    "R-SS-46": {"paragraph_id": "YH-013-P002", "name": "小儿日主强财官旺",
                "quote": "日主强，财官旺，有关无煞。", "level": "原文（条件操作化为推导）"},
    "R-SS-47": {"paragraph_id": "YH-013-P003", "name": "小儿日干弱财官少",
                "quote": "日干弱，财官少，常病可养。", "level": "原文（条件操作化为推导）"},
    "R-SS-48": {"paragraph_id": "YH-013-P004", "name": "小儿日干弱财官多三合聚煞",
                "quote": "日干弱，财官多，有关有煞；又有三合，聚煞者难养。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-49": {"paragraph_id": "YH-013-P005", "name": "小儿不带刑冲",
                "quote": "不带刑冲者，声音响亮，夜啼急性。", "level": "原文（条件操作化为推导）"},
    "R-SS-50": {"paragraph_id": "YH-013-P006", "name": "小儿家世（财官/伤官劫财/偏印偏财）",
                "quote": "八字有财官，生于富贵之家；偏官生于平常之家；伤官劫财，生于贫贱之家；偏官偏印偏财，主偏生庶出，不然第三四胎。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-51": {"paragraph_id": "YH-013-P007", "name": "小儿关煞岁数（偏官为关偏财为煞）",
                "quote": "子平之法，偏官为关，偏财为煞，取生辰之数断之；水一、火二、木三、金四、土五。",
                "level": "原文（推法逐字操作化）"},
    "R-SS-52": {"paragraph_id": "YH-014-P013", "name": "女命年上伤官",
                "quote": "大忌年上伤官，主产厄带疾；否则伤寿。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-53": {"paragraph_id": "YH-014-P015", "name": "女命伤官见杀（有财富/无财贫）",
                "quote": "伤官见杀者富，无财者贫。", "level": "原文（条件操作化为推导）"},
    "R-SS-54": {"paragraph_id": "YH-014-P020", "name": "女命官星被合取",
                "quote": "且如甲用辛官，丙合是也；乙用庚官，见丁是也；戊用乙官，见辛是也。此是被合取之，餘倣此，主妇人招嫁不定。",
                "level": "原文（三例操作化为推导）"},
    "R-SS-55": {"paragraph_id": "YH-014-P022", "name": "女命官杀透干无根",
                "quote": "如天干透出官杀，地支无官杀，更临休囚死绝、退气之地，乃女绝其夫之气，当作偏房婢妾推之。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-56": {"paragraph_id": "YH-014-P024", "name": "女命身弱温柔 / 身强欺夫",
                "quote": "女命只要身弱，主性纯粹而温柔、能奉公姑、助益夫主；身强欺夫，不孝公姑、是非生事、性多急躁。身弱为病，身强亦然。",
                "level": "原文（G17 实验层操作化）"},
    "R-SS-57": {"paragraph_id": "YH-014-P027", "name": "孤鸾煞日",
                "quote": "木虎孀无婿，金猪岂有郎；赤黄马独卧，黑鼠守空房。",
                "level": "原文（诗诀清单逐字操作化）"},
    "R-SS-58": {"paragraph_id": "YH-014-P029", "name": "女命无官杀行官杀财运则孤",
                "quote": "八字官杀俱无，却行官杀财运，乃夫星得地则孤。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-59": {"paragraph_id": "YH-014-P030", "name": "女命财官俱有行伤官劫财运",
                "quote": "八字财官俱有，运行伤官劫财之地，难为夫宫；运过方嫁。细推甚验。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-60": {"paragraph_id": "YH-015-P002", "name": "女命夫荣子旺",
                "quote": "夫荣子旺，定知富贵荣华。", "level": "原文（条件操作化为推导）"},
    "R-SS-61": {"paragraph_id": "YH-016-P008", "name": "女命辰戌",
                "quote": "有辰休见戌，有戌休见辰；辰戌若相见，多是淫贱人。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-62": {"paragraph_id": "YH-016-P009", "name": "女命合神多",
                "quote": "有杀不怕合，无杀却怕合；合神若是多，非妓亦謳歌。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-63": {"paragraph_id": "YH-016-P011", "name": "女命阳刃带伤官",
                "quote": "阳刃带伤官，驳杂事多端。", "level": "原文（条件操作化为推导）"},
    "R-SS-64": {"paragraph_id": "YH-016-P012", "name": "女命印多损子",
                "quote": "满盘多是印，损子必须定。", "level": "原文（条件操作化为推导）"},
    "R-SS-65": {"paragraph_id": "YH-016-P015", "name": "女命金水相逢",
                "quote": "金水若相逢，必招美丽容。", "level": "原文（性情描述，条件操作化）"},
    "R-SS-66": {"paragraph_id": "YH-016-P016", "name": "女命四支全（四生/四正/四库）",
                "quote": "寅申巳亥全，孤淫口便便。", "level": "原文（条件操作化为推导）"},
    "R-SS-67": {"paragraph_id": "YH-016-P020", "name": "女命财官藏库逢冲",
                "quote": "财官若藏库，冲破岂不富。", "level": "原文（条件操作化为推导）"},
    "R-SS-68": {"paragraph_id": "YH-016-P022", "name": "女命地支重字",
                "quote": "地字连一字，两度成婚事。", "level": "原文（条件操作化为推导）"},
    "R-SS-69": {"paragraph_id": "YH-017-P025", "name": "女命姊妹透出争夫",
                "quote": "姊妹透出，便见争夫。", "level": "原文（条件操作化为推导）"},
}


def _res(rule_id, status, verdict, detail, checks):
    meta = RULES[rule_id]
    return {"rule_id": rule_id, "name": meta["name"], "paragraph_id": meta["paragraph_id"],
            "quote": meta["quote"], "level": meta["level"], "status": status,
            "verdict": verdict, "detail": detail, "checks": checks}


def _na(rule_id, detail="非女命，不适用。", checks=None):
    return _res(rule_id, "not_applicable", "—", detail, checks or ["性别=非女命"])


def _clash(a, b):
    return xj._clash(a, b)


def _branches(chart):
    return ss._branches(chart)


def _cai(chart, dm):
    return ss._carriers(chart, dm, ("正财", "偏财"))


def _cai_guan(chart, dm):
    return ss._carriers(chart, dm, ("正财", "偏财", "正官", "偏官"))


def _guan_sha(chart, dm):
    return ss._carriers(chart, dm, ("正官", "偏官"))


def _hidden_gods(chart, dm):
    out = []
    for b in _branches(chart):
        for h in canggan.hidden_of(b):
            out.append((b, h["stem"], ss._god(dm, h["stem"])))
    return out


def rule_xiaoer_qiang_caiguan(chart):
    """R-SS-46 小儿日主强财官旺：G17 旺且财官载体>=2。"""
    dm = chart["day_master"]["stem"]
    g17 = ss._g17(chart)
    cg = _cai_guan(chart, dm)
    checks = ["G17 旺衰=" + g17, "财官载体柱数={}".format(len(cg))]
    if g17 == "旺" and len(cg) >= 2:
        return _res("R-SS-46", "triggered", "有关无煞（原文候选）",
                    "日主强（G17 旺）而财官载体{}柱，合「日主强，财官旺，有关无煞」。".format(len(cg)), checks)
    if g17 == "旺" or len(cg) >= 2:
        return _res("R-SS-46", "indeterminate", "—", "日主强与财官旺未兼备。", checks)
    return _res("R-SS-46", "not_triggered", "—", "日主不强且财官不旺。", checks)


def rule_xiaoer_ruo_caiguan_shao(chart):
    """R-SS-47 小儿日干弱财官少：G17 弱且财官载体<=1。"""
    dm = chart["day_master"]["stem"]
    g17 = ss._g17(chart)
    cg = _cai_guan(chart, dm)
    checks = ["G17 旺衰=" + g17, "财官载体柱数={}".format(len(cg))]
    if g17 != "弱":
        return _res("R-SS-47", "not_applicable", "—", "日干非弱（G17={}）。".format(g17), checks)
    if len(cg) <= 1:
        return _res("R-SS-47", "triggered", "常病可养（原文候选）",
                    "日干弱而财官载体仅{}柱，合「日干弱，财官少，常病可养」。".format(len(cg)), checks)
    return _res("R-SS-47", "not_triggered", "—", "日干弱而财官不少（{}柱）。".format(len(cg)), checks)


def rule_xiaoer_ruo_caiguan_duo(chart):
    """R-SS-48 小儿日干弱财官多：G17 弱且财官载体>=2；支全三合→聚煞难养。"""
    dm = chart["day_master"]["stem"]
    g17 = ss._g17(chart)
    cg = _cai_guan(chart, dm)
    branches = _branches(chart)
    ju = [t for t, _e in xj.SANHE if all(b in branches for b in t)]
    checks = ["G17 旺衰=" + g17, "财官载体柱数={}".format(len(cg)),
              "三合全=" + ("、".join(ju) or "无")]
    if g17 != "弱":
        return _res("R-SS-48", "not_applicable", "—", "日干非弱（G17={}）。".format(g17), checks)
    if len(cg) < 2:
        return _res("R-SS-48", "not_triggered", "—", "日干弱而财官不多（{}柱）。".format(len(cg)), checks)
    if ju:
        return _res("R-SS-48", "triggered", "聚煞难养（原文凶候选）",
                    "日干弱、财官多而支全三合（{}），合「又有三合，聚煞者难养」。".format("、".join(ju)), checks)
    return _res("R-SS-48", "triggered", "有关有煞（原文候选）",
                "日干弱而财官载体{}柱，合「日干弱，财官多，有关有煞」。".format(len(cg)), checks)


def rule_xiaoer_bu_dai_xingchong(chart):
    """R-SS-49 小儿不带刑冲：四支之间无六冲、无刑。"""
    branches = _branches(chart)
    hits = []
    for i in range(len(branches)):
        for j in range(i + 1, len(branches)):
            a, b = branches[i], branches[j]
            if _clash(a, b):
                hits.append("{}冲{}".format(a, b))
            elif xj._xing(a, b):
                hits.append("{}刑{}".format(a, b))
    checks = ["四柱地支=" + "".join(branches), "刑冲=" + ("、".join(hits) or "无")]
    if not hits:
        return _res("R-SS-49", "triggered", "夜啼急性（原文性情，非吉凶）",
                    "四柱不带刑冲，合「不带刑冲者，声音响亮，夜啼急性」。", checks)
    return _res("R-SS-49", "not_triggered", "—", "四柱带刑冲（{}）。".format("、".join(hits)), checks)


def rule_xiaoer_jiashi(chart):
    """R-SS-50 小儿家世：财官→富贵；伤官劫财→贫贱；偏官偏印偏财→偏生庶出；偏官→平常。"""
    dm = chart["day_master"]["stem"]
    cai = _cai(chart, dm)
    guan = _guan_sha(chart, dm)
    sha = ss._carriers(chart, dm, ("偏官",))
    shang = ss._carriers(chart, dm, ("伤官",))
    jiecai = ss._carriers(chart, dm, ("劫财",))
    pian_yin = ss._carriers(chart, dm, ("偏印",))
    pian_cai = ss._carriers(chart, dm, ("偏财",))
    checks = ["财载体={} 官杀载体={}".format(len(cai), len(guan)),
              "伤官载体={} 劫财载体={}".format(len(shang), len(jiecai)),
              "偏官载体={} 偏印载体={} 偏财载体={}".format(len(sha), len(pian_yin), len(pian_cai))]
    if sha and pian_yin and pian_cai:
        return _res("R-SS-50", "triggered", "偏生庶出/第三四胎（原文候选）",
                    "偏官、偏印、偏财并见，合「主偏生庶出，不然第三四胎」（原文家世类比，不落现实身份）。", checks)
    if cai and guan:
        return _res("R-SS-50", "triggered", "富贵之家（原文家世候选）",
                    "八字财官并见，合「有财官，生于富贵之家」（原文家世类比，不落现实身份）。", checks)
    if shang and jiecai:
        return _res("R-SS-50", "triggered", "贫贱之家（原文家世候选）",
                    "伤官与劫财并见，合「伤官劫财，生于贫贱之家」（原文家世类比，不落现实身份）。", checks)
    if sha:
        return _res("R-SS-50", "triggered", "平常之家（原文家世候选）",
                    "偏官见而财官未并见，合「偏官生于平常之家」（原文家世类比，不落现实身份）。", checks)
    return _res("R-SS-50", "not_triggered", "—", "未见财官、伤官劫财、偏官偏印偏财组合。", checks)


def rule_xiaoer_guansha_suishu(chart):
    """R-SS-51 小儿关煞岁数：偏官为关、偏财为煞，五行数（水一火二木三金四土五）与加五。"""
    dm = chart["day_master"]["stem"]
    me, guan_elem, _yin, cai_elem, _shi = ss._elems(dm)
    n, m = SHENG_NUM[guan_elem], SHENG_NUM[cai_elem]
    guan_ages = "{n}、{p} 岁".format(n=n, p=n + 5)
    sha_ages = "{m}、{q} 岁".format(m=m, q=m + 5)
    checks = ["日干=" + dm, "偏官（官杀）五行={} 数={} → 关 {}".format(guan_elem, n, guan_ages),
              "偏财五行={} 数={} → 煞 {}".format(cai_elem, m, sha_ages)]
    return _res("R-SS-51", "triggered", "关煞岁数（原文推法）",
                "日干{}：偏官（{}）数{}，关 {}；偏财（{}）数{}，煞 {}。合「偏官为关，偏财为煞，"
                "取生辰之数断之；水一、火二、木三、金四、土五」。".format(
                    dm, guan_elem, n, guan_ages, cai_elem, m, sha_ages), checks)


def rule_nv_nianshang_shangguan(chart, gender="M"):
    """R-SS-52 女命年上伤官：年干或年支本气为伤官。"""
    if gender != "F":
        return _na("R-SS-52")
    dm = chart["day_master"]["stem"]
    year = chart["pillars"][0]
    stem_hit = ss._god(dm, year["stem"]) == "伤官"
    branch_hit = ss._god(dm, ss._benqi(year["branch"])) == "伤官"
    checks = ["年柱={}{}".format(year["stem"], year["branch"]),
              "年干十神={}".format(ss._god(dm, year["stem"])),
              "年支本气十神={}".format(ss._god(dm, ss._benqi(year["branch"])))]
    if stem_hit or branch_hit:
        return _res("R-SS-52", "triggered", "产厄带疾（原文凶候选）",
                    "女命年上见伤官，合「大忌年上伤官，主产厄带疾；否则伤寿」（仅原文呈现，不作现实预测）。", checks)
    return _res("R-SS-52", "not_triggered", "—", "年柱未见伤官。", checks)


def rule_nv_shangguan_jiansha(chart, gender="M"):
    """R-SS-53 女命伤官见杀：伤官载体>=1 且七杀载体>=1；有财→富，无财→贫。"""
    if gender != "F":
        return _na("R-SS-53")
    dm = chart["day_master"]["stem"]
    shang = ss._carriers(chart, dm, ("伤官",))
    sha = ss._carriers(chart, dm, ("偏官",))
    cai = _cai(chart, dm)
    checks = ["伤官载体柱数={}".format(len(shang)), "七杀载体柱数={}".format(len(sha)),
              "财载体柱数={}".format(len(cai))]
    if not (shang and sha):
        return _res("R-SS-53", "not_applicable", "—", "非「伤官见杀」（伤官或七杀载体缺）。", checks)
    if cai:
        return _res("R-SS-53", "triggered", "富（原文候选）",
                    "伤官见杀而财载体{}柱，合「伤官见杀者富」。".format(len(cai)), checks)
    return _res("R-SS-53", "triggered", "贫（原文候选）",
                "伤官见杀而无财载体，合「无财者贫」。", checks)


def rule_nv_guanxing_beihe(chart, gender="M"):
    """R-SS-54 女命官星被合取：官杀透干，另透食伤（克官）或与官杀五合之干。"""
    if gender != "F":
        return _na("R-SS-54")
    dm = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    fuxing = [(i, p["stem"]) for i, p in enumerate(pillars)
              if p["position"] != "日" and ss._god(dm, p["stem"]) in ("正官", "偏官")]
    checks = ["透干官杀=" + ("、".join("{}{}".format(pillars[i]["position"], s) for i, s in fuxing) or "无")]
    if not fuxing:
        return _res("R-SS-54", "not_applicable", "—", "天干不透官杀。", checks)
    hits = []
    for i, s in fuxing:
        for j, p in enumerate(pillars):
            if j == i or p["position"] == "日":
                continue
            t = p["stem"]
            if GAN_HE.get(s) == t:
                hits.append("{}干{}合{}干{}".format(pillars[j]["position"], t, pillars[i]["position"], s))
            elif ss._god(dm, t) in ("食神", "伤官"):
                hits.append("{}干{}（{}）克{}干{}".format(pillars[j]["position"], t, ss._god(dm, t),
                                                        pillars[i]["position"], s))
    checks.append("合/克官之干=" + ("、".join(hits) or "无"))
    if hits:
        return _res("R-SS-54", "triggered", "官星被合取（招嫁不定候选）",
                    "天干透官杀而被食伤或合干取之（{}）；原文三例（甲用辛官丙合、乙用庚官见丁、"
                    "戊用乙官见辛）皆为食伤克官（丙辛兼五合），主妇人招嫁不定。".format("；".join(hits)), checks)
    return _res("R-SS-54", "not_triggered", "—", "透官杀而未见食伤或合干。", checks)


def rule_nv_guansha_tougan_wugen(chart, gender="M"):
    """R-SS-55 女命官杀透干无根：官杀透干、四支藏干无官杀；月令官杀临休囚死绝。"""
    if gender != "F":
        return _na("R-SS-55")
    dm = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    tougan = [p["stem"] for p in pillars if p["position"] != "日"
              and ss._god(dm, p["stem"]) in ("正官", "偏官")]
    hidden = [(b, s, g) for b, s, g in _hidden_gods(chart, dm) if g in ("正官", "偏官")]
    checks = ["透干官杀=" + ("、".join(tougan) or "无"),
              "地支藏干官杀=" + ("、".join("{}藏{}".format(b, s) for b, s, _g in hidden) or "无")]
    if not tougan:
        return _res("R-SS-55", "not_applicable", "—", "天干不透官杀。", checks)
    if hidden:
        return _res("R-SS-55", "not_triggered", "—", "地支藏干有官杀（有根）。", checks)
    me, guan_elem, _yin, _cai, _shi = ss._elems(dm)
    month_b = pillars[1]["branch"]
    yun = ss.CHANGSHENG[guan_elem][month_b]
    checks.append("官杀五行={}，月支{}十二运={}".format(guan_elem, month_b, yun))
    if yun in XIUQIU:
        return _res("R-SS-55", "triggered", "偏房婢妾（原文候选）",
                    "官杀透干而支无官杀，月令官杀临{}（休囚死绝），合「女绝其夫之气，当作偏房婢妾推之」。".format(yun), checks)
    return _res("R-SS-55", "indeterminate", "—",
                "官杀透干无根，而月令官杀临{}（非休囚死绝），条件未全。".format(yun), checks)


def rule_nv_shenruo_wenrou(chart, gender="M"):
    """R-SS-56 女命身弱温柔 / 身强欺夫：G17 弱→温柔候选；G17 旺→欺夫凶候选。"""
    if gender != "F":
        return _na("R-SS-56")
    g17 = ss._g17(chart)
    checks = ["G17 旺衰=" + g17]
    if g17 == "弱":
        return _res("R-SS-56", "triggered", "性纯粹温柔（原文候选）",
                    "女命 G17 弱，合「女命只要身弱，主性纯粹而温柔、能奉公姑、助益夫主」；原文又云「身弱为病」。", checks)
    if g17 == "旺":
        return _res("R-SS-56", "triggered", "身强欺夫（原文凶候选）",
                    "女命 G17 旺，合「身强欺夫，不孝公姑、是非生事、性多急躁」（仅原文呈现）。", checks)
    return _res("R-SS-56", "indeterminate", "—", "G17 欠定，身弱/身强未定。", checks)


def rule_guluan_ri(chart):
    """R-SS-57 孤鸾煞日：日柱甲寅/辛亥/丙午/戊午/壬子。"""
    day = chart["pillars"][2]
    gz = day["stem"] + day["branch"]
    checks = ["日柱=" + gz]
    if gz in GUJUN_DAYS:
        return _res("R-SS-57", "triggered", "孤鸾煞日（原文：主女寡而男孤）",
                    "日柱{}为孤鸾煞（{}），合「木虎孀无婿，金猪岂有郎；赤黄马独卧，黑鼠守空房」。".format(
                        gz, GUJUN_DAYS[gz]), checks)
    return _res("R-SS-57", "not_triggered", "—", "日柱{}非孤鸾煞日。".format(gz), checks)


def rule_nv_wu_guansha_luck(chart, dayun=None, gender="M"):
    """R-SS-58 女命无官杀行官杀财运则孤：原局无官杀，大运见官杀或财。"""
    if gender != "F":
        return _na("R-SS-58")
    dm = chart["day_master"]["stem"]
    guan = _guan_sha(chart, dm)
    checks = ["原局官杀载体柱数={}".format(len(guan))]
    if guan:
        return _res("R-SS-58", "not_applicable", "—", "原局有官杀，非「官杀俱无」。", checks)
    if not dayun:
        return _res("R-SS-58", "indeterminate", "—", "原局无官杀；需给定大运以判官杀财运。", checks)
    hits = ss._luck_hits(dm, dayun, ("正官", "偏官")) + ss._luck_hits(dm, dayun, ("正财", "偏财"))
    checks.append("大运官杀/财=" + ("、".join(hits) or "无"))
    if hits:
        return _res("R-SS-58", "triggered", "夫星得地则孤（原文候选）",
                    "原局官杀俱无而行官杀财运（{}），合「乃夫星得地则孤」。".format("、".join(hits)), checks)
    return _res("R-SS-58", "not_triggered", "—", "大运{}非官杀财运。".format(dayun), checks)


def rule_nv_caiguan_ju_you_luck(chart, dayun=None, gender="M"):
    """R-SS-59 女命财官俱有行伤官劫财运：原局财、官杀俱有，大运见伤官或劫财。"""
    if gender != "F":
        return _na("R-SS-59")
    dm = chart["day_master"]["stem"]
    cai = _cai(chart, dm)
    guan = _guan_sha(chart, dm)
    checks = ["原局财载体柱数={}".format(len(cai)), "原局官杀载体柱数={}".format(len(guan))]
    if not (cai and guan):
        return _res("R-SS-59", "not_applicable", "—", "原局非「财官俱有」。", checks)
    if not dayun:
        return _res("R-SS-59", "indeterminate", "—", "原局财官俱有；需给定大运以判伤官劫财之地。", checks)
    hits = ss._luck_hits(dm, dayun, ("伤官", "劫财"))
    checks.append("大运伤官/劫财=" + ("、".join(hits) or "无"))
    if hits:
        return _res("R-SS-59", "triggered", "难为夫宫（原文候选）",
                    "原局财官俱有而行伤官劫财之地（{}），合「难为夫宫；运过方嫁」。".format("、".join(hits)), checks)
    return _res("R-SS-59", "not_triggered", "—", "大运{}非伤官劫财之地。".format(dayun), checks)


def rule_nv_furong_ziwang(chart, gender="M"):
    """R-SS-60 女命夫荣子旺：官杀旺（载体>=2 或月令官杀）且食神旺（载体>=2 或月令食神）。"""
    if gender != "F":
        return _na("R-SS-60")
    dm = chart["day_master"]["stem"]
    guan = _guan_sha(chart, dm)
    shi = ss._carriers(chart, dm, ("食神",))
    mg = ss._month_god(chart, dm)
    fu_wang = len(guan) >= 2 or mg in ("正官", "偏官")
    zi_wang = len(shi) >= 2 or mg == "食神"
    checks = ["官杀载体柱数={} 月支本气={}".format(len(guan), mg),
              "食神载体柱数={} 夫旺={} 子旺={}".format(len(shi), fu_wang, zi_wang)]
    if fu_wang and zi_wang:
        return _res("R-SS-60", "triggered", "富贵荣华（原文候选）",
                    "夫星（官杀）与子星（食神）俱旺，合「夫荣子旺，定知富贵荣华」。", checks)
    if fu_wang or zi_wang:
        return _res("R-SS-60", "indeterminate", "—", "夫旺与子旺仅得其一。", checks)
    return _res("R-SS-60", "not_triggered", "—", "夫星与子星俱不旺。", checks)


def rule_nv_chenxu(chart, gender="M"):
    """R-SS-61 女命辰戌：辰戌并见 / 有辰无戌 / 有戌无辰。"""
    if gender != "F":
        return _na("R-SS-61")
    branches = _branches(chart)
    has_chen, has_xu = "辰" in branches, "戌" in branches
    checks = ["辰=" + str(has_chen), "戌=" + str(has_xu)]
    if has_chen and has_xu:
        return _res("R-SS-61", "triggered", "辰戌相见（原文类比凶候选）",
                    "支见辰戌，合「辰戌若相见，多是淫贱人」「辰戌全则淫乱破家、伤夫剋子」（原文类比，不落现实身份）。", checks)
    if has_chen:
        return _res("R-SS-61", "triggered", "有辰无戌（原文：命孤晚景寂寞）",
                    "支有辰无戌，合「有辰无戌命孤，晚景寂寞」。", checks)
    if has_xu:
        return _res("R-SS-61", "triggered", "有戌无辰（原文：初年劳碌中年好）",
                    "支有戌无辰，合「戌多无辰，初年劳碌，中年好；不妨夫、不剋子，风流而淫」。", checks)
    return _res("R-SS-61", "not_triggered", "—", "四柱无辰无戌。", checks)


def _he_pairs(chart):
    pillars = chart["pillars"]
    out = []
    for i in range(len(pillars)):
        for j in range(i + 1, len(pillars)):
            s1, s2 = pillars[i]["stem"], pillars[j]["stem"]
            if GAN_HE.get(s1) == s2:
                out.append("干{}合{}".format(s1, s2))
            b1, b2 = pillars[i]["branch"], pillars[j]["branch"]
            if LIUHE.get(b1) == b2:
                out.append("支{}合{}".format(b1, b2))
    return out


def rule_nv_heduo(chart, gender="M"):
    """R-SS-62 女命合神多：无七杀而合（天干五合/地支六合）>=2 组。"""
    if gender != "F":
        return _na("R-SS-62")
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, ("偏官",))
    he = _he_pairs(chart)
    checks = ["七杀载体柱数={}".format(len(sha)), "合组数={}（{}）".format(len(he), "、".join(he) or "无")]
    if sha:
        return _res("R-SS-62", "not_applicable", "—", "有杀（原文：有杀不怕合）。", checks)
    if len(he) >= 2:
        return _res("R-SS-62", "triggered", "非妓亦讴歌（原文类比候选）",
                    "无杀而合神{}组（{}），合「无杀却怕合；合神若是多，非妓亦謳歌」（原文类比，不落现实身份）。".format(
                        len(he), "、".join(he)), checks)
    return _res("R-SS-62", "not_triggered", "—", "无杀而合神不足（{}组）。".format(len(he)), checks)


def rule_nv_yangren_shangguan(chart, gender="M"):
    """R-SS-63 女命阳刃带伤官：阳刃/日刃与伤官载体并见。"""
    if gender != "F":
        return _na("R-SS-63")
    dm = chart["day_master"]["stem"]
    d = r25.detect(chart)
    has_ren = bool(d.get("阳刃")) or bool(d.get("日刃"))
    shang = ss._carriers(chart, dm, ("伤官",))
    checks = ["阳刃/日刃=" + str(has_ren), "伤官载体柱数={}".format(len(shang))]
    if has_ren and shang:
        return _res("R-SS-63", "triggered", "驳杂事多端（原文候选）",
                    "女命阳刃带伤官，合「阳刃带伤官，驳杂事多端」。", checks)
    if not has_ren:
        return _res("R-SS-63", "not_applicable", "—", "原局无阳刃/日刃。", checks)
    return _res("R-SS-63", "not_triggered", "—", "有阳刃而原局无伤官载体。", checks)


def rule_nv_yinduo_sunzi(chart, gender="M"):
    """R-SS-64 女命印多损子：印载体>=3。"""
    if gender != "F":
        return _na("R-SS-64")
    dm = chart["day_master"]["stem"]
    yin = ss._carriers(chart, dm, ("正印", "偏印"))
    checks = ["印载体柱数={}".format(len(yin))]
    if len(yin) >= 3:
        return _res("R-SS-64", "triggered", "损子（原文类比候选）",
                    "印载体{}柱，合「满盘多是印，损子必须定」（原文类比，不落现实预测）。".format(len(yin)), checks)
    return _res("R-SS-64", "not_triggered", "—", "印载体不足三柱。", checks)


def rule_nv_jinshui_xiangfeng(chart, gender="M"):
    """R-SS-65 女命金水相逢：天干或地支本气五行金、水并见。"""
    if gender != "F":
        return _na("R-SS-65")
    elems = set(relations.ELEM_OF_GAN[p["stem"]] for p in chart["pillars"])
    elems |= set(relations.ELEM_OF_GAN[ss._benqi(p["branch"])] for p in chart["pillars"])
    checks = ["柱中五行（干+支本气）=" + "、".join(sorted(elems, key=relations.WUXING.index))]
    if "金" in elems and "水" in elems:
        return _res("R-SS-65", "triggered", "必招美丽容（原文性情，非吉凶）",
                    "柱中金水并见，合「金水若相逢，必招美丽容」（原文性情描述）。", checks)
    return _res("R-SS-65", "not_triggered", "—", "柱中未见金水并见。", checks)


def rule_nv_sizhi_quan(chart, gender="M"):
    """R-SS-66 女命四支全：寅申巳亥 / 子午卯酉 / 辰戌丑未全。"""
    if gender != "F":
        return _na("R-SS-66")
    bset = set(_branches(chart))
    checks = ["四柱地支=" + "".join(_branches(chart))]
    for key, verdict in SIXI:
        if bset == set(key):
            return _res("R-SS-66", "triggered", verdict,
                        "四柱地支全{}，合女命总断歌「{}」（原文类比，不落现实身份）。".format(key, verdict), checks)
    return _res("R-SS-66", "not_triggered", "—", "四柱地支未全四生/四正/四库。", checks)


def rule_nv_caiguan_cangku_chong(chart, gender="M"):
    """R-SS-67 女命财官藏库逢冲：库支（辰戌丑未）藏财官且被六冲。"""
    if gender != "F":
        return _na("R-SS-67")
    dm = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    branches = _branches(chart)
    hits, ku_cang = [], []
    for i, p in enumerate(pillars):
        b = p["branch"]
        if b not in KU_BRANCHES:
            continue
        gods = [ss._god(dm, h["stem"]) for h in canggan.hidden_of(b)]
        if any(g in ("正财", "偏财", "正官", "偏官") for g in gods):
            ku_cang.append("{}支{}".format(p["position"], b))
            for j, b2 in enumerate(branches):
                if j != i and _clash(b, b2):
                    hits.append("{}支{}冲{}".format(pillars[j]["position"], b2, b))
    checks = ["财官藏库=" + ("、".join(ku_cang) or "无"), "冲破=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-67", "triggered", "富（原文候选）",
                    "财官藏库而逢冲破（{}），合「财官若藏库，冲破岂不富」。".format("；".join(hits)), checks)
    if ku_cang:
        return _res("R-SS-67", "indeterminate", "—", "财官藏库而未逢冲破。", checks)
    return _res("R-SS-67", "not_applicable", "—", "原局无财官藏库。", checks)


def rule_nv_dizhi_chongzi(chart, gender="M"):
    """R-SS-68 女命地支重字：四柱地支有重见同字。"""
    if gender != "F":
        return _na("R-SS-68")
    branches = _branches(chart)
    dups = sorted({b for b in branches if branches.count(b) >= 2})
    checks = ["四柱地支=" + "".join(branches), "重字=" + ("、".join(dups) or "无")]
    if dups:
        return _res("R-SS-68", "triggered", "两度成婚（原文类比候选）",
                    "地支重见{}，合「地字连一字，两度成婚事」（原文类比，不落现实预测）。".format("、".join(dups)), checks)
    return _res("R-SS-68", "not_triggered", "—", "地支无重字。", checks)


def rule_nv_zimei_touguan(chart, gender="M"):
    """R-SS-69 女命姊妹透出争夫：比劫透干（非日干）且官杀载体>=1。"""
    if gender != "F":
        return _na("R-SS-69")
    dm = chart["day_master"]["stem"]
    zimei = [p["stem"] for p in chart["pillars"] if p["position"] != "日"
             and ss._god(dm, p["stem"]) in ("比肩", "劫财")]
    guan = _guan_sha(chart, dm)
    checks = ["比劫透干=" + ("、".join(zimei) or "无"), "官杀载体柱数={}".format(len(guan))]
    if not zimei:
        return _res("R-SS-69", "not_applicable", "—", "天干不透比劫。", checks)
    if guan:
        return _res("R-SS-69", "triggered", "争夫（原文候选）",
                    "比劫透干（{}）而原局有官杀，合「姊妹透出，便见争夫」。".format("、".join(zimei)), checks)
    return _res("R-SS-69", "not_triggered", "—", "比劫透干而原局无官杀载体。", checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 24 条专题语义层规则（R-SS-46..69）。"""
    return [
        rule_xiaoer_qiang_caiguan(chart),
        rule_xiaoer_ruo_caiguan_shao(chart),
        rule_xiaoer_ruo_caiguan_duo(chart),
        rule_xiaoer_bu_dai_xingchong(chart),
        rule_xiaoer_jiashi(chart),
        rule_xiaoer_guansha_suishu(chart),
        rule_nv_nianshang_shangguan(chart, gender=gender),
        rule_nv_shangguan_jiansha(chart, gender=gender),
        rule_nv_guanxing_beihe(chart, gender=gender),
        rule_nv_guansha_tougan_wugen(chart, gender=gender),
        rule_nv_shenruo_wenrou(chart, gender=gender),
        rule_guluan_ri(chart),
        rule_nv_wu_guansha_luck(chart, dayun=dayun, gender=gender),
        rule_nv_caiguan_ju_you_luck(chart, dayun=dayun, gender=gender),
        rule_nv_furong_ziwang(chart, gender=gender),
        rule_nv_chenxu(chart, gender=gender),
        rule_nv_heduo(chart, gender=gender),
        rule_nv_yangren_shangguan(chart, gender=gender),
        rule_nv_yinduo_sunzi(chart, gender=gender),
        rule_nv_jinshui_xiangfeng(chart, gender=gender),
        rule_nv_sizhi_quan(chart, gender=gender),
        rule_nv_caiguan_cangku_chong(chart, gender=gender),
        rule_nv_dizhi_chongzi(chart, gender=gender),
        rule_nv_zimei_touguan(chart, gender=gender),
    ]
