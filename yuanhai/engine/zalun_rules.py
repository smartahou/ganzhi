# -*- coding: utf-8 -*-
"""R34: 论说层·杂论口诀（YH-025）规则层（实验）。

只据固定 A 本《渊海子平》原文（不引他书补义）；逐条回链固定段落，标注证据层级：
原文＝底本字面；推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气，中余气不计）；
旬空按六十甲子旬推导（公共历法，非他书断语）。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations
from yuanhai.engine import shishen_rules as ss
from yuanhai.engine import xiji_rules as xj
from yuanhai.engine.liuqin_rules import _xunkong

GAN_HE = {"甲": "己", "己": "甲", "乙": "庚", "庚": "乙", "丙": "辛", "辛": "丙",
          "丁": "壬", "壬": "丁", "戊": "癸", "癸": "戊"}
LIUHE = {"子": "丑", "丑": "子", "寅": "亥", "亥": "寅", "卯": "戌", "戌": "卯",
         "辰": "酉", "酉": "辰", "巳": "申", "申": "巳", "午": "未", "未": "午"}
HUA_DAYS = {"甲申", "乙酉", "庚寅", "辛卯", "壬午", "癸未", "丙子", "丁丑", "戊午", "己丑"}
POS_SHANGGUAN = (("年", "富贵不久"), ("月", "父母不完"), ("日", "难为妻妾"), ("时", "子孙无传"))

RULES = {
    "R-SS-113": {"paragraph_id": "YH-025-P006", "name": "官怕伤 / 财怕劫",
                 "quote": "官怕伤。", "level": "原文（条件操作化为推导）"},
    "R-SS-114": {"paragraph_id": "YH-025-P008", "name": "印綬见财愈多愈灾",
                 "quote": "印綬见财，愈多愈灾。", "level": "原文（条件操作化为推导）"},
    "R-SS-115": {"paragraph_id": "YH-025-P014", "name": "伤官劫财者贫",
                 "quote": "伤官劫财者贫。", "level": "原文（条件操作化为推导）"},
    "R-SS-116": {"paragraph_id": "YH-025-P015", "name": "四柱伤官（年月日时）",
                 "quote": "年上伤官，富贵不久。", "level": "原文（条件操作化为推导）"},
    "R-SS-117": {"paragraph_id": "YH-025-P020", "name": "日时财官先贫后富",
                 "quote": "日下时中有财官，先贫后富。", "level": "原文（条件操作化为推导）"},
    "R-SS-118": {"paragraph_id": "YH-025-P025", "name": "官杀混杂有财印吉 / 无财印凶",
                 "quote": "官杀混杂，有财者吉；无财印者凶。", "level": "原文（条件操作化为推导）"},
    "R-SS-119": {"paragraph_id": "YH-025-P033", "name": "财入月令勤俭悭吝",
                 "quote": "财入月令，勤俭慳吝。", "level": "原文（性情描述，条件操作化）"},
    "R-SS-120": {"paragraph_id": "YH-025-P037", "name": "七杀枭重走遍他乡",
                 "quote": "七杀梟重，走遍他乡之客。", "level": "原文（条件操作化为推导）"},
    "R-SS-121": {"paragraph_id": "YH-025-P039", "name": "重犯财官者贵",
                 "quote": "重犯财官者，贵。", "level": "原文（条件操作化为推导）"},
    "R-SS-122": {"paragraph_id": "YH-025-P042", "name": "明杀合去",
                 "quote": "明杀合去，五行和气春风。", "level": "原文（条件操作化为推导）"},
    "R-SS-123": {"paragraph_id": "YH-025-P046", "name": "伤官用印去财",
                 "quote": "伤官用印去财，方可驰名。", "level": "原文（条件操作化为推导）"},
    "R-SS-124": {"paragraph_id": "YH-025-P062", "name": "时日冲刑",
                 "quote": "时日冲刑，难免卜商、庄子之叹。", "level": "原文（条件操作化为推导）"},
    "R-SS-125": {"paragraph_id": "YH-025-P063", "name": "刑多 / 冲多 / 合多",
                 "quote": "刑多者，为人不义。", "level": "原文（条件操作化为推导）"},
    "R-SS-126": {"paragraph_id": "YH-025-P067", "name": "辰多好斗 / 戌多好讼",
                 "quote": "辰多好斗。", "level": "原文（性情描述，条件操作化）"},
    "R-SS-127": {"paragraph_id": "YH-025-P070", "name": "时日空亡难为妻子",
                 "quote": "时日空亡，难为妻子。", "level": "原文（旬空按六十甲子旬推导）"},
    "R-SS-128": {"paragraph_id": "YH-025-P073", "name": "食衰枭旺",
                 "quote": "食衰梟旺，不死也灾。", "level": "原文（条件操作化为推导）"},
    "R-SS-129": {"paragraph_id": "YH-025-P082", "name": "化气十日",
                 "quote": "化者有十日：甲申、乙酉、庚寅、辛卯、壬午、癸未、丙子、丁丑、戊午、己丑",
                 "level": "原文（日柱清单，非吉凶）"},
}


def _res(rule_id, status, verdict, detail, checks):
    meta = RULES[rule_id]
    return {"rule_id": rule_id, "name": meta["name"], "paragraph_id": meta["paragraph_id"],
            "quote": meta["quote"], "level": meta["level"], "status": status,
            "verdict": verdict, "detail": detail, "checks": checks}


def _cai(chart, dm):
    return ss._carriers(chart, dm, ("正财", "偏财"))


def _guan_sha(chart, dm):
    return ss._carriers(chart, dm, ("正官", "偏官"))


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


def rule_guan_pa_shang_cai_pa_jie(chart):
    """R-SS-113 官怕伤 / 财怕劫：正官见伤官；财见比劫。"""
    dm = chart["day_master"]["stem"]
    guan = ss._carriers(chart, dm, ("正官",))
    shang = ss._carriers(chart, dm, ("伤官",))
    cai = _cai(chart, dm)
    bj = ss._bijie_pillars(chart, dm)
    hits = []
    if guan and shang:
        hits.append("正官见伤官（官怕伤）")
    if cai and bj:
        hits.append("财见比劫（财怕劫）")
    checks = ["正官={} 伤官={}".format(len(guan), len(shang)),
              "财={} 比劫={}".format(len(cai), len(bj))]
    if hits:
        return _res("R-SS-113", "triggered", "官怕伤/财怕劫（原文凶候选）",
                    "；".join(hits) + "，合「官怕伤」「财怕劫」。", checks)
    return _res("R-SS-113", "not_triggered", "—", "未见官见伤或财见劫。", checks)


def rule_yin_jian_cai_yuduo_yuzai(chart):
    """R-SS-114 印綬见财愈多愈灾：印载体>=1 且财载体>=1；财>=2 加「愈多愈灾」。"""
    dm = chart["day_master"]["stem"]
    yin = ss._carriers(chart, dm, ("正印", "偏印"))
    cai = _cai(chart, dm)
    checks = ["印载体={} 财载体={}".format(len(yin), len(cai))]
    if not yin:
        return _res("R-SS-114", "not_applicable", "—", "原局无印载体。", checks)
    if not cai:
        return _res("R-SS-114", "not_triggered", "—", "有印而原局无财载体。", checks)
    if len(cai) >= 2:
        return _res("R-SS-114", "triggered", "愈多愈灾（原文凶候选）",
                    "印见财而财载体{}柱，合「印綬见财，愈多愈灾」。".format(len(cai)), checks)
    return _res("R-SS-114", "triggered", "印綬见财（原文凶候选）",
                "印见财载体1柱，合「印綬见财，愈多愈灾」。", checks)


def rule_shangguan_jiecai_pin(chart):
    """R-SS-115 伤官劫财者贫：伤官载体>=1 且劫财载体>=1。"""
    dm = chart["day_master"]["stem"]
    shang = ss._carriers(chart, dm, ("伤官",))
    jiecai = ss._carriers(chart, dm, ("劫财",))
    checks = ["伤官载体={} 劫财载体={}".format(len(shang), len(jiecai))]
    if not shang:
        return _res("R-SS-115", "not_applicable", "—", "原局无伤官载体。", checks)
    if jiecai:
        return _res("R-SS-115", "triggered", "贫（原文候选）",
                    "伤官与劫财并见，合「伤官劫财者贫」。", checks)
    return _res("R-SS-115", "not_triggered", "—", "有伤官而原局无劫财载体。", checks)


def rule_sizhu_shangguan(chart):
    """R-SS-116 四柱伤官：年/月/日/时柱（干或支本气）见伤官，各宫对应。"""
    dm = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    hits = []
    for idx, (pos, note) in enumerate(POS_SHANGGUAN):
        p = pillars[idx]
        s_hit = p["position"] != "日" and ss._god(dm, p["stem"]) == "伤官"
        b_hit = ss._god(dm, ss._benqi(p["branch"])) == "伤官"
        if s_hit or b_hit:
            hits.append("{}上伤官（{}）".format(pos, note))
    checks = ["伤官宫位=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-116", "triggered", "；".join(hits),
                    "四柱见伤官：{}，合「年上伤官，富贵不久；月上伤官，父母不完；日上伤官，难为妻妾；"
                    "时上伤官，子孙无传」。".format("；".join(hits)), checks)
    return _res("R-SS-116", "not_triggered", "—", "四柱未见伤官。", checks)


def rule_rishi_caiguan(chart):
    """R-SS-117 日时财官先贫后富：日支或时支本气为财官。"""
    dm = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    hits = []
    for idx, label in ((2, "日"), (3, "时")):
        b = pillars[idx]["branch"]
        g = ss._god(dm, ss._benqi(b))
        if g in ("正财", "偏财", "正官", "偏官"):
            hits.append("{}支{}本气{}".format(label, b, g))
    checks = ["日时支本气财官=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-117", "triggered", "先贫后富（原文候选）",
                    "日下时中见财官（{}），合「日下时中有财官，先贫后富」。".format("、".join(hits)), checks)
    return _res("R-SS-117", "not_triggered", "—", "日时支本气非财官。", checks)


def rule_guansha_hunza_caiyin(chart):
    """R-SS-118 官杀混杂有财印吉 / 无财印凶：正官与七杀载体并见。"""
    dm = chart["day_master"]["stem"]
    guan = ss._carriers(chart, dm, ("正官",))
    sha = ss._carriers(chart, dm, ("偏官",))
    if not (guan and sha):
        return _res("R-SS-118", "not_applicable", "—", "非官杀混杂（正官或七杀载体缺）。",
                    ["正官={} 七杀={}".format(len(guan), len(sha))])
    cai = _cai(chart, dm)
    yin = ss._carriers(chart, dm, ("正印", "偏印"))
    checks = ["正官={} 七杀={}".format(len(guan), len(sha)),
              "财={} 印={}".format(len(cai), len(yin))]
    if cai or yin:
        return _res("R-SS-118", "triggered", "有财印者吉（原文候选）",
                    "官杀混杂而有财/印（财{}、印{}），合「官杀混杂，有财者吉」。".format(len(cai), len(yin)), checks)
    return _res("R-SS-118", "triggered", "无财印者凶（原文凶候选）",
                "官杀混杂而无财无印，合「无财印者凶」。", checks)


def rule_cai_ru_yueling(chart):
    """R-SS-119 财入月令勤俭悭吝：月支本气为财。"""
    dm = chart["day_master"]["stem"]
    mg = ss._month_god(chart, dm)
    checks = ["月支本气=" + mg]
    if mg in ("正财", "偏财"):
        return _res("R-SS-119", "triggered", "勤俭悭吝（原文性情，非吉凶）",
                    "财入月令（{}），合「财入月令，勤俭慳吝」。".format(mg), checks)
    return _res("R-SS-119", "not_triggered", "—", "月令本气非财。", checks)


def rule_qisha_xiao_zhong(chart):
    """R-SS-120 七杀枭重走遍他乡：七杀载体>=2 且偏印载体>=1。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, ("偏官",))
    xiao = ss._carriers(chart, dm, ("偏印",))
    checks = ["七杀载体={} 枭神（偏印）载体={}".format(len(sha), len(xiao))]
    if len(sha) < 2:
        return _res("R-SS-120", "not_applicable", "—", "七杀不重（{}柱）。".format(len(sha)), checks)
    if xiao:
        return _res("R-SS-120", "triggered", "走遍他乡（原文候选）",
                    "七杀重而枭神见，合「七杀梟重，走遍他乡之客」。", checks)
    return _res("R-SS-120", "not_triggered", "—", "七杀重而原局无枭神载体。", checks)


def rule_chongfan_caiguan(chart):
    """R-SS-121 重犯财官者贵：财载体>=2 且官杀载体>=1。"""
    dm = chart["day_master"]["stem"]
    cai = _cai(chart, dm)
    guan = _guan_sha(chart, dm)
    checks = ["财载体={} 官杀载体={}".format(len(cai), len(guan))]
    if len(cai) >= 2 and guan:
        return _res("R-SS-121", "triggered", "贵（原文候选）",
                    "财载体{}柱而官杀{}柱，合「重犯财官者，贵」。".format(len(cai), len(guan)), checks)
    return _res("R-SS-121", "not_triggered", "—", "财官未重犯。", checks)


def rule_ming_sha_hequ(chart):
    """R-SS-122 明杀合去：七杀透干（非日干）与另一透干五合。"""
    dm = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    sha_stems = [(i, p) for i, p in enumerate(pillars)
                 if p["position"] != "日" and ss._god(dm, p["stem"]) == "偏官"]
    if not sha_stems:
        return _res("R-SS-122", "not_applicable", "—", "七杀不透干。", ["透干七杀=无"])
    hits = []
    for i, p in sha_stems:
        for j, q in enumerate(pillars):
            if j != i and GAN_HE.get(p["stem"]) == q["stem"]:
                hits.append("{}干{}合{}干{}".format(p["position"], p["stem"], q["position"], q["stem"]))
    checks = ["透干七杀=" + "、".join(p["stem"] for _i, p in sha_stems),
              "合=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-122", "triggered", "明杀合去（原文吉候选）",
                    "七杀透干被合（{}），合「明杀合去，五行和气春风」（与女命官杀被合取凶象并存）。".format("；".join(hits)), checks)
    return _res("R-SS-122", "not_triggered", "—", "透七杀而未见五合。", checks)


def rule_shangguan_yongyin_qucai(chart):
    """R-SS-123 伤官用印去财：伤官载体>=1、印载体>=1、财载体=0。"""
    dm = chart["day_master"]["stem"]
    shang = ss._carriers(chart, dm, ("伤官",))
    yin = ss._carriers(chart, dm, ("正印", "偏印"))
    cai = _cai(chart, dm)
    checks = ["伤官={} 印={} 财={}".format(len(shang), len(yin), len(cai))]
    if not shang:
        return _res("R-SS-123", "not_applicable", "—", "原局无伤官载体。", checks)
    if yin and not cai:
        return _res("R-SS-123", "triggered", "方可驰名（原文候选）",
                    "伤官用印而财已去（财载体=0），合「伤官用印去财，方可驰名」。", checks)
    if yin:
        return _res("R-SS-123", "not_triggered", "—", "伤官用印而财未去（财载体{}柱）。".format(len(cai)), checks)
    return _res("R-SS-123", "not_triggered", "—", "伤官无印。", checks)


def rule_rishi_chongxing(chart):
    """R-SS-124 时日冲刑：日支与时支六冲或相刑。"""
    db = chart["pillars"][2]["branch"]
    hb = chart["pillars"][3]["branch"]
    hit = xj._clash(db, hb) or xj._xing(db, hb)
    checks = ["日支={} 时支={} 冲刑={}".format(db, hb, hit)]
    if hit:
        return _res("R-SS-124", "triggered", "时日冲刑（原文凶候选）",
                    "日支{}与时支{}冲/刑，合「时日冲刑，难免卜商、庄子之叹」。".format(db, hb), checks)
    return _res("R-SS-124", "not_triggered", "—", "时日二支无冲刑。", checks)


def rule_xingduo_chongduo_heduo(chart):
    """R-SS-125 刑多 / 冲多 / 合多：支刑对>=2、支冲对>=2、合组>=2。"""
    xing = _branch_pairs(chart, "xing")
    chong = _branch_pairs(chart, "chong")
    he = _he_pairs(chart)
    hits = []
    if len(xing) >= 2:
        hits.append("刑多（{}）→为人不义".format("、".join(xing)))
    if len(chong) >= 2:
        hits.append("冲多（{}）→主凶".format("、".join(chong)))
    if len(he) >= 2:
        hits.append("合多（{}）→主晦".format("、".join(he)))
    checks = ["刑对={} 冲对={} 合组={}".format(len(xing), len(chong), len(he))]
    if hits:
        return _res("R-SS-125", "triggered", "；".join(h.split("（")[0] for h in hits) + "（原文）",
                    "；".join(hits) + "，合「刑多者，为人不义」「合多主晦」「冲多主凶」。", checks)
    return _res("R-SS-125", "not_triggered", "—", "刑、冲、合均未至多。", checks)


def rule_chenduo_xuduo(chart):
    """R-SS-126 辰多好斗 / 戌多好讼：支中辰>=2 或戌>=2。"""
    branches = ss._branches(chart)
    chen, xu = branches.count("辰"), branches.count("戌")
    hits = []
    if chen >= 2:
        hits.append("辰多（{}）→好斗".format(chen))
    if xu >= 2:
        hits.append("戌多（{}）→好讼".format(xu))
    checks = ["辰={} 戌={}".format(chen, xu)]
    if hits:
        return _res("R-SS-126", "triggered", "；".join(h.split("（")[0] for h in hits) + "（原文性情）",
                    "；".join(hits) + "，合「辰多好斗」「戌多好讼」。", checks)
    return _res("R-SS-126", "not_triggered", "—", "辰、戌均不足两见。", checks)


def rule_rishi_kongwang(chart):
    """R-SS-127 时日空亡难为妻子：时支落日旬空，或日支落年旬空。"""
    pillars = chart["pillars"]
    day, hour = pillars[2], pillars[3]
    day_kong = _xunkong(day["stem"] + day["branch"])
    year_kong = _xunkong(pillars[0]["stem"] + pillars[0]["branch"])
    hits = []
    if hour["branch"] in day_kong:
        hits.append("时支{}落日旬空（{}）".format(hour["branch"], "".join(sorted(day_kong))))
    if day["branch"] in year_kong:
        hits.append("日支{}落年旬空（{}）".format(day["branch"], "".join(sorted(year_kong))))
    checks = ["日柱旬空=" + "".join(sorted(day_kong)), "年柱旬空=" + "".join(sorted(year_kong)),
              "命中=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-SS-127", "triggered", "难为妻子（原文候选）",
                    "{}，合「时日空亡，难为妻子」。".format("；".join(hits)), checks)
    return _res("R-SS-127", "not_triggered", "—", "时日不落旬空。", checks)


def rule_shishuai_xiaowang(chart):
    """R-SS-128 食衰枭旺：偏印载体>=2 且食神载体<=1。"""
    dm = chart["day_master"]["stem"]
    xiao = ss._carriers(chart, dm, ("偏印",))
    shi = ss._carriers(chart, dm, ("食神",))
    checks = ["枭神（偏印）载体={} 食神载体={}".format(len(xiao), len(shi))]
    if len(xiao) < 2:
        return _res("R-SS-128", "not_applicable", "—", "枭神不旺（{}柱）。".format(len(xiao)), checks)
    if len(shi) <= 1:
        return _res("R-SS-128", "triggered", "不死也灾（原文凶候选）",
                    "枭旺（{}柱）而食衰（{}柱），合「食衰梟旺，不死也灾」。".format(len(xiao), len(shi)), checks)
    return _res("R-SS-128", "not_triggered", "—", "枭旺而食不衰（{}柱）。".format(len(shi)), checks)


def rule_huagi_shiri(chart):
    """R-SS-129 化气十日：日柱属化气十日清单。"""
    day = chart["pillars"][2]
    gz = day["stem"] + day["branch"]
    checks = ["日柱=" + gz]
    if gz in HUA_DAYS:
        return _res("R-SS-129", "triggered", "化气日（富贵盈余候选）",
                    "日柱{}属化气十日，合「化者有十日…八字虽不入格，富贵亦是盈餘」（原文清单，化之真假未判）。".format(gz), checks)
    return _res("R-SS-129", "not_triggered", "—", "日柱{}不在化气十日清单。".format(gz), checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 17 条杂论口诀层规则（R-SS-113..129）。"""
    return [
        rule_guan_pa_shang_cai_pa_jie(chart),
        rule_yin_jian_cai_yuduo_yuzai(chart),
        rule_shangguan_jiecai_pin(chart),
        rule_sizhu_shangguan(chart),
        rule_rishi_caiguan(chart),
        rule_guansha_hunza_caiyin(chart),
        rule_cai_ru_yueling(chart),
        rule_qisha_xiao_zhong(chart),
        rule_chongfan_caiguan(chart),
        rule_ming_sha_hequ(chart),
        rule_shangguan_yongyin_qucai(chart),
        rule_rishi_chongxing(chart),
        rule_xingduo_chongduo_heduo(chart),
        rule_chenduo_xuduo(chart),
        rule_rishi_kongwang(chart),
        rule_shishuai_xiaowang(chart),
        rule_huagi_shiri(chart),
    ]
