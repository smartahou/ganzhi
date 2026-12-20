# -*- coding: utf-8 -*-
"""R40: 赋歌层·珞琭子消息赋（YH-044）规则层（实验）。

只据固定 A 本《渊海子平》原文（不引他书补义）；逐条回链固定段落，标注证据层级：
原文＝底本字面；推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气，中余气不计）；
身旺/身弱取 R15 实验层 G17；禄位取 xj.LU；旬空按六十甲子旬推导（公共历法）；
将星/天乙/元辰/勾绞/孤辰/寡宿/天罗地网等神煞查法表 A 本未载者一律待建模，不补造。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations
from yuanhai.engine import shishen_rules as ss
from yuanhai.engine import xiji_rules as xj
from yuanhai.engine import qunxing_rules as qx

WANGDI = ("临官", "帝旺")
QIU_JIN = ("申", "酉", "戌")

RULES = {
    "R-SS-290": {"paragraph_id": "YH-044-P008", "name": "金木交争 / 水火相畏",
                 "quote": "不仁不义，庚辛与甲乙交争。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-291": {"paragraph_id": "YH-044-P014", "name": "年逢冠带（尚有餘灾）",
                 "quote": "年虽逢于冠带，尚有餘灾。",
                 "level": "原文（年支十二运操作化）"},
    "R-SS-292": {"paragraph_id": "YH-044-P016", "name": "天元羸弱 / 日下兴隆",
                 "quote": "大段，天元羸弱，宫吉不及以为营；日下兴隆，月凶不能成其咎。",
                 "level": "原文（条件操作化为推导；旺弱取 G17）"},
    "R-SS-293": {"paragraph_id": "YH-044-P021", "name": "天元一气（四干同字）",
                 "quote": "天元一气，定侯伯之尊荣。",
                 "level": "原文（条件操作化为推导，非吉凶）"},
    "R-SS-294": {"paragraph_id": "YH-044-P028", "name": "生月带禄（入仕）",
                 "quote": "生月带禄，入仕居赫奕之尊。",
                 "level": "原文（月支禄位操作化）"},
    "R-SS-295": {"paragraph_id": "YH-044-P033", "name": "遇比肩而争竞",
                 "quote": "遇比肩而争竞。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-296": {"paragraph_id": "YH-044-P040", "name": "木人困于金乡",
                 "quote": "木人困于金乡，寅深卯浅。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-297": {"paragraph_id": "YH-044-P042", "name": "庚辛临甲乙（求官）",
                 "quote": "庚辛临于甲乙，君子可以求官。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-298": {"paragraph_id": "YH-044-P048", "name": "丙寅丁卯秋天保持 / 己巳戊辰度亥脱厄",
                 "quote": "丙寅丁卯，秋天宜以保持。",
                 "level": "原文（条件操作化为推导）"},
    "R-SS-299": {"paragraph_id": "YH-044-P063", "name": "身剋杀轻 / 杀剋身重",
                 "quote": "须要制其神煞，轻重较量；身剋杀而尚轻，杀剋身而尤重。",
                 "level": "原文（条件操作化为推导；旺弱取 G17）"},
    "R-SS-300": {"paragraph_id": "YH-044-P067", "name": "木气盛仁昌 / 庚辛亏义寡",
                 "quote": "木气盛而仁昌。",
                 "level": "原文（性情描述，条件操作化）"},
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


def rule_jinmu_jiaozheng_shuihuo_xiangwei(chart):
    """R-SS-290 金木交争 / 水火相畏：金≥2且木≥2；水≥2且火≥2。"""
    jin = qx._elem_hits(chart, "金")
    mu = qx._elem_hits(chart, "木")
    shui = qx._elem_hits(chart, "水")
    huo = qx._elem_hits(chart, "火")
    hits = []
    if len(jin) >= 2 and len(mu) >= 2:
        hits.append("金{}见与木{}见交争→不仁不义".format(len(jin), len(mu)))
    if len(shui) >= 2 and len(huo) >= 2:
        hits.append("水{}见与火{}见相畏→或是或非".format(len(shui), len(huo)))
    checks = ["金={} 木={} 水={} 火={}".format(len(jin), len(mu), len(shui), len(huo))]
    if hits:
        return _res("R-SS-290", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「庚辛与甲乙交争」「壬癸与丙丁相畏」。", checks)
    return _res("R-SS-290", "not_triggered", "—", "未合金木交争或水火相畏。", checks)


def rule_nian_feng_guandai(chart):
    """R-SS-291 年逢冠带：年支相对日主十二运为冠带。"""
    st = _state(chart, 0)
    checks = ["年支=" + chart["pillars"][0]["branch"], "十二运=" + st]
    if st == "冠带":
        return _res("R-SS-291", "triggered", "尚有餘灾（原文候选）",
                    "年支居冠带，合「年虽逢于冠带，尚有餘灾」。", checks)
    return _res("R-SS-291", "not_triggered", "—", "年支非冠带（{}）。".format(st), checks)


def rule_tianyuan_leiruo_rixia_xinglong(chart):
    """R-SS-292 天元羸弱 / 日下兴隆：G17 弱且日支非旺地；或日支为临官/帝旺。"""
    g17 = ss._g17(chart)
    st = _state(chart, 2)
    checks = ["G17=" + g17, "日支十二运=" + st]
    if st in WANGDI:
        return _res("R-SS-292", "triggered", "日下兴隆，月凶不能成其咎（原文候选）",
                    "日支居{}，合「日下兴隆，月凶不能成其咎」。".format(st), checks)
    if g17 == "弱":
        return _res("R-SS-292", "triggered", "天元羸弱，宫吉不及以为营（原文候选）",
                    "G17 弱而日支居{}，合「天元羸弱，宫吉不及以为营」。".format(st), checks)
    return _res("R-SS-292", "not_triggered", "—", "非天元羸弱亦非日下兴隆。", checks)


def rule_tianyuan_yiqi(chart):
    """R-SS-293 天元一气：四柱天干同字。"""
    stems = ss._stems(chart)
    checks = ["四干=" + "".join(stems)]
    if len(set(stems)) == 1:
        return _res("R-SS-293", "triggered", "侯伯之尊荣（原文候选，非吉凶）",
                    "四干同字（{}），合「天元一气，定侯伯之尊荣」。".format(stems[0]), checks)
    return _res("R-SS-293", "not_triggered", "—", "四干不同字。", checks)


def rule_shengyue_dailu(chart):
    """R-SS-294 生月带禄：月支为日干禄位。"""
    dm = chart["day_master"]["stem"]
    lu = xj.LU[dm]
    mb = chart["pillars"][1]["branch"]
    checks = ["日干禄位={} 月支={}".format(lu, mb)]
    if mb == lu:
        return _res("R-SS-294", "triggered", "入仕居赫奕之尊（原文候选）",
                    "月支{}为日干{}禄位，合「生月带禄，入仕居赫奕之尊」。".format(mb, dm), checks)
    return _res("R-SS-294", "not_triggered", "—", "月支非日干禄位。", checks)


def rule_yu_bijian_zhengjing(chart):
    """R-SS-295 遇比肩而争竞：比劫载体>=2。"""
    dm = chart["day_master"]["stem"]
    bj = qx._bijie(chart, dm)
    checks = ["比劫载体={}".format(len(bj))]
    if len(bj) >= 2:
        return _res("R-SS-295", "triggered", "争竞（原文候选）",
                    "比劫{}柱并见，合「遇比肩而争竞」。".format(len(bj)), checks)
    return _res("R-SS-295", "not_triggered", "—", "比劫不足两柱。", checks)


def rule_muren_kunyu_jinxiang(chart):
    """R-SS-296 木人困于金乡：木日主，月支申酉或金五行>=2。"""
    dm = chart["day_master"]["stem"]
    mb = chart["pillars"][1]["branch"]
    jin = qx._elem_hits(chart, "金")
    checks = ["日主={} 月支={} 金={}".format(dm, mb, len(jin))]
    if dm in "甲乙" and (mb in ("申", "酉") or len(jin) >= 2):
        return _res("R-SS-296", "triggered", "困于金乡（原文候选）",
                    "木日而月支{}、金{}见，合「木人困于金乡」。".format(mb, len(jin)), checks)
    return _res("R-SS-296", "not_triggered", "—", "非木日或未困金乡。", checks)


def rule_gengxin_lin_jiaoyi(chart):
    """R-SS-297 庚辛临甲乙：木日主且透干见庚辛。"""
    dm = chart["day_master"]["stem"]
    stems = [p["stem"] for p in chart["pillars"] if p["position"] != "日"]
    hits = [s for s in stems if s in "庚辛"]
    checks = ["日主={} 透干={}".format(dm, "".join(stems))]
    if dm in "甲乙" and hits:
        return _res("R-SS-297", "triggered", "君子可以求官（原文候选）",
                    "木日透{}，合「庚辛临于甲乙，君子可以求官」。".format("、".join(hits)), checks)
    return _res("R-SS-297", "not_triggered", "—", "非木日透庚辛。", checks)


def rule_bingyin_dingmao_qiutian_jichi(chart):
    """R-SS-298 丙寅丁卯秋天保持 / 己巳戊辰度亥脱厄。"""
    gz = {p["stem"] + p["branch"] for p in chart["pillars"]}
    mb = chart["pillars"][1]["branch"]
    branches = ss._branches(chart)
    hits = []
    if ("丙寅" in gz or "丁卯" in gz) and mb in QIU_JIN:
        hits.append("丙寅/丁卯逢秋月{}→宜保持".format(mb))
    if ("己巳" in gz or "戊辰" in gz) and "亥" in branches:
        hits.append("己巳/戊辰见亥→脱厄")
    checks = ["四柱=" + "、".join(sorted(gz)), "月支=" + mb]
    if hits:
        return _res("R-SS-298", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「丙寅丁卯，秋天宜以保持」「己巳戊辰，度乾宫而脱厄」。", checks)
    return _res("R-SS-298", "not_triggered", "—", "未合丙寅丁卯秋月或己巳戊辰见亥。", checks)


def rule_shenke_sha_qingzhong(chart):
    """R-SS-299 身剋杀轻 / 杀剋身重：七杀>=1，G17 旺→尚轻；弱→尤重。"""
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, qx.SHA)
    g17 = ss._g17(chart)
    checks = ["七杀={} G17={}".format(len(sha), g17)]
    if not sha:
        return _res("R-SS-299", "not_triggered", "—", "原局无七杀载体。", checks)
    if g17 == "欠定":
        return _res("R-SS-299", "indeterminate", "—", "七杀见而 G17 欠定。", checks)
    if g17 == "旺":
        return _res("R-SS-299", "triggered", "身剋杀而尚轻（原文候选）",
                    "七杀{}柱而身旺，合「身剋杀而尚轻」。".format(len(sha)), checks)
    return _res("R-SS-299", "triggered", "杀剋身而尤重（原文凶候选）",
                "七杀{}柱而身弱，合「杀剋身而尤重」。".format(len(sha)), checks)


def rule_muqi_sheng_renchang_gengxin_kui_yigua(chart):
    """R-SS-300 木气盛仁昌 / 庚辛亏义寡：木>=3；金<=1。"""
    mu = qx._elem_hits(chart, "木")
    jin = qx._elem_hits(chart, "金")
    hits = []
    if len(mu) >= 3:
        hits.append("木{}见→仁昌".format(len(mu)))
    if len(jin) <= 1:
        hits.append("金{}见→义寡".format(len(jin)))
    checks = ["木={} 金={}".format(len(mu), len(jin))]
    if hits:
        return _res("R-SS-300", "triggered", "；".join(h.split("→")[1] for h in hits) + "（原文候选）",
                    "；".join(hits) + "，合「木气盛而仁昌」「庚辛亏而义寡」。", checks)
    return _res("R-SS-300", "not_triggered", "—", "未合木盛或金亏。", checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 11 条珞琭子消息赋层规则（R-SS-290..300）。"""
    return [
        rule_jinmu_jiaozheng_shuihuo_xiangwei(chart),
        rule_nian_feng_guandai(chart),
        rule_tianyuan_leiruo_rixia_xinglong(chart),
        rule_tianyuan_yiqi(chart),
        rule_shengyue_dailu(chart),
        rule_yu_bijian_zhengjing(chart),
        rule_muren_kunyu_jinxiang(chart),
        rule_gengxin_lin_jiaoyi(chart),
        rule_bingyin_dingmao_qiutian_jichi(chart),
        rule_shenke_sha_qingzhong(chart),
        rule_muqi_sheng_renchang_gengxin_kui_yigua(chart),
    ]
