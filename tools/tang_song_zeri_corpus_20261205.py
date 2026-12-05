# -*- coding: utf-8 -*-
"""唐宋择日事件库 v1.0 · 2026-12-05

宋代 60 条：吴羽论文表五 pp.424-428 全部 57 行 + 明堂 3 例。
唐代 51 条：从 research/tang_sacrifice_events_20261204.json 继承（不重复其核验）。

本脚本做四件事：
1. 表五 57 行逐条结构化，给出原始月日/干支/史源/论文 a/b/黄黑道/主凶神煞。
2. 用 sxtwl 把农历日转 solar（1582 前为儒略历），并用儒略/格里高利分段公式求真实 JDN。
   旧脚本对 1582 前也用格里高利公式，JDN 偏 6-7 日；本库显式修正。
3. 独立复算 b（《历事明原》35 神在日）、黄道/黑道（青龙十二神）、星命月（节气月），
   以及表二月令类神煞；与论文列逐项比对。
4. 输出分期统计、二项检验、月煞-权停关联、重复/关联事件标记。

输出：research/tang_song_zeri_corpus_20261205.json
"""
import json
import math
import os
import sxtwl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "tang_song_zeri_corpus_20261205.json")
TANG = os.path.join(ROOT, "research", "tang_sacrifice_events_20261204.json")

STEMS = list("甲乙丙丁戊己庚辛壬癸")
BRANCHES = list("子丑寅卯辰巳午未申酉戌亥")
GAN_IDX = {g: i for i, g in enumerate(STEMS)}
ZHI_IDX = {b: i for i, b in enumerate(BRANCHES)}

SHENZAI_35 = [
    "甲子", "乙丑", "丁卯", "戊辰", "辛未", "壬申", "癸酉", "甲戌", "丁丑", "己卯",
    "庚辰", "壬午", "甲申", "乙酉", "丙戌", "丁亥", "己丑", "辛卯", "甲午", "乙未",
    "丙申", "丁酉", "乙巳", "丙午", "丁未", "戊申", "己酉", "庚戌", "乙卯", "丙辰",
    "丁巳", "戊午", "己未", "辛酉", "癸亥",
]

# 表二：正月..十二月（节气月，寅..丑）逐月神煞所在支
MONTH_SHENSHA = {
    "月煞": list("丑戌未辰丑戌未辰丑戌未辰"),
    "月虚": list("子酉午卯子酉午卯子酉午卯"),
    "天李": list("子卯午酉子卯午酉子卯午酉"),
    "地李": list("午卯子酉午卯子酉午卯子酉"),
    "血忌": list("丑未寅申卯酉辰戌巳亥午子"),
    "天罡": list("巳子未寅酉辰亥午丑申卯戌"),
    "河魁": list("亥午丑申卯戌巳子未寅酉辰"),
    "游祸": list("巳寅亥申巳寅亥申巳寅亥申"),
    "天狗": list("辰巳午未申酉戌亥子丑寅卯"),
    "龙虎": list("巳亥午子未丑申寅酉卯戌辰"),
    "受死": list("戌辰亥巳子午丑未寅申卯酉"),
    "神隔": list("巳卯丑亥酉未巳卯丑亥酉未"),
    "鬼隔": list("申午辰寅子戌申午辰寅子戌"),
    "建": list("寅卯辰巳午未申酉戌亥子丑"),
    "满": list("辰巳午未申酉戌亥子丑寅卯"),
    "破": list("申酉戌亥子丑寅卯辰巳午未"),
    "毁败": list("寅寅辰辰午午申申戌戌子子"),
    "丰至": list("申申戌戌子子寅寅辰辰午午"),
    "征冲": list("酉酉亥亥丑丑卯卯巳巳未未"),
    "重折": list("卯卯巳巳未未酉酉亥亥丑丑"),
    "绞缝": list("未未酉酉亥亥丑丑卯卯巳巳"),
    "害": list("辰辰午午申申戌戌子子寅寅"),
}
TRAD = {"月煞": "月煞", "月虛": "月虚", "天李": "天李", "地李": "地李", "血忌": "血忌",
        "天罡": "天罡", "河魁": "河魁", "遊禍": "游祸", "天狗": "天狗", "龍虎": "龙虎",
        "受死": "受死", "神隔": "神隔", "鬼隔": "鬼隔", "建": "建", "滿": "满", "破": "破",
        "毀敗": "毁败", "豐至": "丰至", "徵沖": "征冲", "重折": "重折", "絞縫": "绞缝",
        "害": "害", "孤辰": "孤辰", "歲博": "岁博", "行狠": "行狠", "了戾": "了戾"}

# 青龙十二神；黄道 = 青龙 明堂 金匮 天德 玉堂 司命
GODS = ["青龙", "明堂", "天刑", "朱雀", "金匮", "天德", "白虎", "玉堂", "天牢", "玄武", "司命", "勾陈"]
YELLOW = {0, 1, 4, 5, 7, 10}
# 月支 -> 青龙起点（子午临申，丑未戌，寅申子，卯酉寅，辰戌辰，巳亥午）
QINGLONG_START = {0: 8, 6: 8, 1: 10, 7: 10, 2: 0, 8: 0, 3: 2, 9: 2, 4: 4, 10: 4, 5: 6, 11: 6}


def jdn_true(y, m, d):
    """儒略/格里高利分段 JDN。1582-10-15 起用格里高利，此前用儒略。"""
    if (y, m, d) >= (1582, 10, 15):
        a = (14 - m) // 12
        yy = y + 4800 - a
        mm = m + 12 * a - 3
        return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045
    a = (14 - m) // 12
    yy = y + 4800 - a
    mm = m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - 32083


def day_gz(day):
    g = day.getDayGZ()
    return STEMS[g.tg] + BRANCHES[g.dz]


def lunar_to_solar(year, month, day, leap=False):
    try:
        d = sxtwl.fromLunar(year, month, day, leap)
    except Exception as e:
        return {"error": str(e)}
    return {
        "solar": [int(d.getSolarYear()), int(d.getSolarMonth()), int(d.getSolarDay())],
        "gz": day_gz(d),
        "lunar_back": [int(d.getLunarYear()), int(d.getLunarMonth()), int(d.getLunarDay()), bool(d.isLunarLeap())],
        "jdn": jdn_true(int(d.getSolarYear()), int(d.getSolarMonth()), int(d.getSolarDay())),
    }


def find_gz_in_lunar_month(year, month, gz, leap=False):
    """在指定农历月内搜索某一干支日；用于日号-干支冲突的独立登记。"""
    out = []
    for d in range(1, 31):
        try:
            day = sxtwl.fromLunar(year, month, d, leap)
        except Exception:
            continue
        if int(day.getLunarMonth()) != month or bool(day.isLunarLeap()) != leap:
            continue
        if day_gz(day) != gz:
            continue
        sy, sm, sd = int(day.getSolarYear()), int(day.getSolarMonth()), int(day.getSolarDay())
        out.append({"lunar_day": d, "solar": [sy, sm, sd], "jdn": jdn_true(sy, sm, sd)})
    return out


def jie_list(year):
    """返回 year-1..year+1 的十二节（立春..小寒）列表 [(jdn, 月支索引)]。"""
    out = []
    for y in (year - 1, year, year + 1):
        try:
            info = sxtwl.getJieQiByYear(y)
        except Exception:
            continue
        for x in info:
            if x.jqIndex in (3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 1):
                dd = sxtwl.JD2DD(x.jd)
                # 节气时刻所在日；月建按“节”交节时刻换月
                j = jdn_true(int(dd.Y), int(dd.M), int(dd.D))
                branch = {3: 2, 5: 3, 7: 4, 9: 5, 11: 6, 13: 7, 15: 8, 17: 9,
                          19: 10, 21: 11, 23: 0, 1: 1}[x.jqIndex]
                out.append((j, branch, x.jqIndex, int(dd.Y), int(dd.M), int(dd.D)))
    return sorted(out)


def month_branch(y, m, d, exact_time=False):
    """按节气（节）定月建；返回 (月支索引, 交节记录)。

    sxtwl 的 getJieQiByYear 在不同年份表里对同一节气可差 1-2 日
    （如 1201 立春：1200 表作 1/29，1201 表作 1/27）。本函数取“事件年表”
    的记录；若事件日恰在交节日，exact_time=True 时按该日 00:00 计（交节前），
    并标记 ambiguous。日级口径与时刻口径的差异单列，不强行统一。
    """
    j = jdn_true(y, m, d)
    js = jie_list(y)
    prev = None
    for rec in js:
        if rec[0] <= j:
            prev = rec
        else:
            break
    if prev is None:
        return None, None
    same_day = (prev[0] == j)
    if exact_time and same_day:
        # 交节在当日某时刻；日级事件默认发生在交节前（00:00 口径）。
        # 找上一个节作为实际月建，并保留 ambiguous 标记。
        earlier = [r for r in js if r[0] < j]
        prev2 = earlier[-1] if earlier else prev
        return prev2[1], {"jie_same_day": True, "jie_record": prev, "month_at_0000": prev2[1],
                          "month_after_jie": prev[1]}
    return prev[1], {"jie_same_day": same_day, "jie_record": prev}


def huanghei(month_branch_idx, day_zhi_idx):
    start = QINGLONG_START[month_branch_idx]
    god = (day_zhi_idx - start) % 12
    return GODS[god], ("黄" if god in YELLOW else "黑")


# 表二凶会神煞（可明确列出者；其余如孤辰/绝阴/绝阳跨月表，暂不并入自动判定）
XIONGHUI = {
    "行狠": {"甲申", "乙未", "庚寅", "辛丑"},
    "了戾": {"丙申", "丁未", "壬寅", "癸丑"},
    "岁博": {"丙午", "戊午", "壬子", "戊子"},
    "阴阳击冲": {"壬子", "丙午"},
    "阴阳交破": {"癸亥", "丁巳"},
    "阳破阴冲": {"癸丑", "丁未"},
    "阴道阳冲": {"己卯", "己酉"},
    "阳错": {"甲寅", "乙卯", "甲辰", "丁巳", "己巳", "丁未", "己未", "庚申", "辛酉", "庚戌", "癸亥", "癸丑"},
    "阴错": {"庚戌", "辛酉", "庚申", "丁未", "己未", "丁巳", "己巳", "甲辰", "乙卯", "甲寅", "癸丑", "癸亥"},
    "阴阳俱错": {"丙午", "壬子"},
}


def xionghui_for(gz):
    return sorted(k for k, v in XIONGHUI.items() if gz in v)


def event_type(event):
    if "明堂" in event:
        return "明堂"
    if "祔" in event or "祧" in event:
        return "祔庙"
    if any(k in event for k in ("孟享", "孟春", "孟秋", "孟冬", "荐享", "飨太庙", "亲享", "有事于太庙", "飨于太庙", "亲飨")):
        return "时享/荐享"
    if any(k in event for k in ("告", "恭谢", "封禅", "谒太庙", "谒于太庙", "谒庙", "亲耕", "上太庙谥册", "奉上")):
        return "告礼/谒庙"
    return "其他"


def shensha_for(month_idx_1_12, gz):
    """month_idx_1_12: 1=正月(寅)..12=十二月(丑)。返回表二可复算的神煞集合。"""
    z = gz[1]
    out = set()
    for name, arr in MONTH_SHENSHA.items():
        if arr[month_idx_1_12 - 1] == z:
            out.add(name)
    return out


# ---- 表五 57 行 ----
# 字段：id, year, era, month, leap, day, gz, event, source, paper_month, a, b, huanghei, shensha, kind, note
RAW = [
    ("SONG-0976-0305", 976, "开宝九年", 3, False, 5, "壬申", "幸西京行雩祀前亲告", "《宋会要辑稿》礼17之10", 3, True, True, "黄", "孤辰", "actual", ""),
    ("SONG-0985-1112", 985, "雍熙二年", 11, False, 12, "壬午", "狩于近郊，以所获献太庙", "《宋史》卷五《太宗》", 11, False, True, "黄", "月虚、血忌、破、丰至", "actual", ""),
    ("SONG-0997-1103", 997, "至道三年", 11, False, 3, "甲子", "祔太宗神主于太庙", "《宋史》卷六《真宗》", 11, False, True, "黄", "地李、鬼隔、建、毁败", "actual", ""),
    ("SONG-1000-1205", 1000, "咸平三年", 12, False, 5, "戊申", "狩近郊，以亲获禽献太庙", "《宋史》卷六《真宗》", 12, False, True, "黄", "游祸", "actual", ""),
    ("SONG-1004-1008", 1004, "景德元年", 10, False, 8, "戊子", "祔明德皇后于太庙", "《宋史》卷七《真宗》", 10, True, False, "黑", "害、岁博", "actual", ""),
    ("SONG-1006-0112", 1006, "景德三年", 1, False, 12, "乙卯", "正月孟享，先选十二日乙卯，后改十八日辛酉", "《宋会要辑稿》礼17之30", 1, True, True, "黑", "乙卯重折、辛酉征冲", "planned_actual", "原定乙卯12、实际辛酉18；两日b均真；改期原因史未明。"),
    ("SONG-1006-1010", 1006, "景德三年", 10, False, 10, "己卯", "孟冬荐享", "《宋会要辑稿》礼17之30", 10, True, True, "黑", "天李、地李、龙虎、绞缝", "actual", ""),
    ("SONG-1007-0709", 1007, "景德四年", 7, False, 9, "辛未", "孟秋飨太庙，原定九日辛未，因故权停", "《宋会要辑稿》礼17之30至31", 7, False, True, "黄", "月煞", "cancelled", "论文a×b√；权停原因史未明。"),
    ("SONG-1008-0907", 1008, "大中祥符元年", 9, False, 7, "甲子", "奉天书告太庙", "《宋史》卷七《真宗》", 9, False, True, "黑", "月虚、天李、天狗、满、害", "actual", ""),
    ("SONG-1008-0910", 1008, "大中祥符元年", 9, False, 10, "丁卯", "将行封禅礼亲告", "《宋会要辑稿》礼17之10", 9, True, True, "黑", "绞缝", "actual", ""),
    ("SONG-1008-1127", 1008, "大中祥符元年", 11, False, 27, "甲申", "封禅礼成恭谢", "《宋会要辑稿》礼17之10", 11, False, True, "黄", "", "actual", ""),
    ("SONG-1010-1211", 1010, "大中祥符三年", 12, False, 11, "乙卯", "亲告将祀汾阴", "《宋会要辑稿》礼17之10", 12, True, True, "黄", "月虚、天狗、满", "actual", ""),
    ("SONG-1011-0111", 1011, "大中祥符四年", 1, False, 11, "乙酉", "孟春飨太庙", "《宋会要辑稿》礼17之31", 1, True, True, "黑", "征冲", "actual", ""),
    ("SONG-1011-0406", 1011, "大中祥符四年", 4, False, 6, "己酉", "封阴礼成亲谒", "《宋会要辑稿》礼17之10", 4, True, True, "黑", "天李、地李、绞缝", "actual", ""),
    ("SONG-1012-1007", 1012, "大中祥符五年", 10, True, 7, "辛未", "圣祖降恭谢（闰十月）", "《宋会要辑稿》礼17之10", 10, False, True, "黄", "", "actual", "原载闰十月；sxtwl 闰十月。"),
    ("SONG-1013-1215", 1013, "大中祥符六年", 12, False, 15, "壬申", "亲告将谒太清宫", "《宋会要辑稿》礼17之10", 12, True, True, "黄", "游祸", "actual", ""),
    ("SONG-1014-0215", 1014, "大中祥符七年", 2, False, 15, "辛未", "东郊恭谢朝飨", "《宋会要辑稿》礼17之10", 2, False, True, "黄", "血忌、绞缝", "actual", ""),
    ("SONG-1017-0109", 1017, "天禧元年", 1, False, 9, "己酉", "上太庙谥册；庚戌享六室；辛亥谢天地于南郊", "《宋史》卷八《真宗》", 1, True, True, "黑", "己酉为征冲", "multi_date", "同一行事含己酉9、庚戌10、辛亥11三日；论文a/b按主日己酉。"),
    ("SONG-1017-0914", 1017, "天禧元年", 9, False, 14, "癸酉", "太子谒太庙", "《宋史》卷九《仁宗》", 9, True, True, "黄", "龙虎", "actual", ""),
    ("SONG-1022-1011", 1022, "乾兴元年", 10, False, 11, "己未", "真宗祔太庙", "《宋史》卷八《真宗》", 10, True, True, "黄", "", "actual", ""),
    ("SONG-1023-0422", 1023, "天圣元年", 4, False, 22, "乙卯", "遣官禘飨太庙", "王应麟《玉海》卷九七", 4, True, True, "黑", "月虚", "actual", ""),
    ("SONG-1032-1111", 1032, "天圣十年", 11, False, 11, "己卯", "修大内恭谢", "《宋会要辑稿》礼17之10", 11, True, True, "黄", "受死、天罡", "actual", "与明道元年十一月六日甲戌条疑为同一事之异日记载。"),
    ("SONG-1032-1106", 1032, "明道元年", 11, False, 6, "甲戌", "以修内成恭谢天地于天安殿，谒太庙", "《宋史》卷一〇《仁宗》", 11, True, True, "黑", "龙虎", "actual", "与天圣十年十一月十一日己卯条疑重复/关联；相差5日。"),
    ("SONG-1033-0209", 1033, "明道二年", 2, False, 9, "乙巳", "亲耕前告", "《宋史》卷一〇《仁宗》", 2, False, True, "黄", "天狗、满", "actual", ""),
    ("SONG-1045-1009", 1045, "庆历五年", 10, False, 9, "辛酉", "祔章献明肃皇后、章懿皇后神主于太庙", "《宋史》卷一一《仁宗》", 10, False, True, "黑", "月虚", "actual", ""),
    ("SONG-1056-0911", 1056, "嘉祐元年", 9, False, 11, "庚寅", "命宰臣摄事于太庙；辛卯恭谢天地于大庆殿、大赦改元", "《宋史》卷一二《仁宗》", 9, False, False, "黄", "受死、行狠", "multi_date", "庚寅11、辛卯12；论文a×b×按庚寅。辛卯为35神在日。"),
    ("SONG-1059-1012", 1059, "嘉祐四年", 10, False, 12, "癸酉", "亲行祫祭", "《宋会要辑稿》礼17之10", 10, True, True, "黑", "月虚", "actual", ""),
    ("SONG-1063-1109", 1063, "嘉祐八年", 11, False, 9, "丙午", "祔仁宗于太庙", "《宋史》卷一三《英宗》", 11, True, True, "黄", "天李、血忌、破、阴阳击冲", "actual", "论文星命月作‘十一月节’，即交节之日。"),
    ("SONG-1067-0910", 1067, "治平四年", 9, False, 10, "乙酉", "祔英宗神主于太庙", "《宋史》卷一四《神宗》", 9, True, True, "黄", "龙虎", "actual", ""),
    ("SONG-1080-0322", 1080, "元丰三年", 3, False, 22, "乙酉", "祔慈圣光献皇后神主于太庙", "《宋史》卷一六《神宗》", 3, True, True, "黄", "绞缝", "actual", ""),
    ("SONG-1085-1107", 1085, "元丰八年", 11, False, 7, "丁酉", "祧翼祖，祔神宗于太庙", "《宋史》卷一七《哲宗》", 10, True, True, "黑", "月虚", "actual", "原始月名十一月，论文星命月十月。"),
    ("SONG-1094-0217", 1094, "绍圣元年", 2, False, 17, "己未", "祔宣仁圣烈皇后于太庙", "《宋史》卷一八《哲宗》", 2, True, True, "黄", "血忌、绞缝", "actual", ""),
    ("SONG-1100-0829", 1100, "元符三年", 8, False, 29, "癸亥", "祔哲宗太庙", "《宋史》卷一八《哲宗》", 9, False, True, "黄", "重折", "actual", "原始月名八月，论文星命月九月。"),
    ("SONG-1101-0526", 1101, "建中靖国元年", 5, False, 26, "丙戌", "祔钦圣宪肃皇后、钦慈皇后神主于太庙", "《宋史》卷一九《徽宗》", 5, False, True, "黑", "", "actual", ""),
    ("SONG-1102-0605", 1102, "崇宁元年", 6, False, 5, "己丑", "祔钦成皇后神主于太庙", "《宋史》卷一九《徽宗》", 5, True, True, "黄", "月煞、征冲", "actual", "原始月名六月，论文星命月五月。"),
    ("SONG-1113-0614", 1113, "政和三年", 6, False, 14, "癸亥", "祔昭怀皇后神主于太庙", "《宋史》卷二一《徽宗》", 6, False, True, "黄", "绞缝", "actual", ""),
    ("SONG-1115-0217", 1115, "政和五年", 2, False, 17, "丁巳", "太子（后之钦宗）谒太庙", "《宋史》卷二三《钦宗》", 2, True, True, "黑", "天狗、满", "actual", ""),
    ("SONG-1131-0813", 1131, "绍兴元年", 8, False, 13, "丁丑", "祔昭慈献烈皇后神主于温州太庙", "《宋史》卷二六《高宗》", 8, False, True, "黑", "绞缝", "actual", ""),
    ("SONG-1135-0502", 1135, "绍兴五年", 5, False, 2, "乙亥", "初谒太庙", "《宋史》卷二八《高宗》", 5, False, False, "黑", "绞缝", "actual", ""),
    ("SONG-1142-1209", 1142, "绍兴十二年", 12, False, 9, "丁卯", "祔徽宗于太庙", "《宋史》卷二二《徽宗》", 11, True, True, "黄", "受死、天罡", "actual", "原始月名十二月，论文星命月十一月。"),
    ("SONG-1143-0111", 1143, "绍兴十三年", 1, False, 11, "己亥", "奉上徽宗皇帝徽号册宝飨庙", "《宋会要辑稿》礼17之10", 12, False, False, "黄", "", "actual", "原始月名正月，论文星命月十二月（立春前）。"),
    ("SONG-1159-1214", 1159, "绍兴二十九年", 12, False, 14, "甲子", "祔显仁皇后神主于太庙", "《宋史》卷三一《高宗》", 12, False, True, "黑", "血忌、毁败", "actual", ""),
    ("SONG-1162-0211", 1162, "绍兴三十二年", 2, True, 11, "戊寅", "祔钦宗于太庙（闰二月）", "《宋史》卷二三《钦宗》", 3, False, False, "黄", "血忌", "actual", "原始闰二月，论文星命月三月。"),
    ("SONG-1162-0714", 1162, "绍兴三十二年", 7, False, 14, "己酉", "亲飨，又系孟秋有司荐飨日", "《宋会要辑稿》礼17之39", 7, True, True, "黑", "重折", "actual", ""),
    ("SONG-1188-0420", 1188, "淳熙十五年", 4, False, 20, "丙戌", "祔高宗神主于太庙", "《宋史》卷三五《孝宗》", 4, False, True, "黄", "丰至", "actual", ""),
    ("SONG-1188-0426", 1188, "淳熙十五年", 4, False, 26, "壬辰", "拟孟夏荐飨太庙、别庙，因故权停", "《宋会要辑稿》礼17之41", 4, False, False, "黄", "月煞、毁败", "cancelled", "拟壬辰26；权停原因史未明。"),
    ("SONG-1189-0406", 1189, "淳熙十六年", 4, False, 6, "丙寅", "有事于太庙", "《宋史》卷三六《光宗》", 3, False, False, "黄", "血忌", "actual", "原始月名四月，论文星命月三月。"),
    ("SONG-1194-1218", 1194, "绍熙五年", 12, False, 18, "甲戌", "祔孝宗神主于太庙", "《宋史》卷三五《孝宗》", 1, True, True, "黄", "受死", "actual", "原始月名十二月，论文星命月正月；待核。"),
    ("SONG-1196-0706", 1196, "庆元二年", 7, False, 6, "癸未", "飨于太庙", "《宋史》卷三七《宁宗》", 7, False, False, "黄", "月煞", "actual", ""),
    ("SONG-1198-0419", 1198, "庆元四年", 4, False, 19, "丙戌", "祔仁怀皇后、宪圣慈烈皇后神主于太庙", "《宋史》卷三七《宁宗》", 4, False, True, "黄", "丰至", "actual", ""),
    ("SONG-1200-0902", 1200, "庆元六年", 9, False, 2, "乙卯", "祔慈懿皇后神主于太庙", "《宋史》卷三七《宁宗》", 9, True, True, "黑", "", "actual", ""),
    ("SONG-1200-1221", 1200, "庆元六年", 12, False, 21, "癸卯", "祔光宗神主于太庙", "《宋史》卷三七《宁宗》", 12, False, False, "黄", "月虚、天狗、满", "actual", ""),
    ("SONG-1207-0929", 1207, "开禧三年", 9, False, 29, "壬寅", "祔成肃皇后神主于太庙", "《宋史》卷三八《宁宗》", 9, False, False, "黄", "受死、了戾", "actual", ""),
    ("SONG-1209-0816", 1209, "嘉定二年", 8, False, 16, "丁丑", "皇太子谒于太庙", "《宋史》卷三九《宁宗》", 8, False, True, "黑", "绞缝", "actual", ""),
    ("SONG-1226-1222", 1226, "宝庆二年", 12, False, 22, "癸卯", "亲享太庙", "《宋史》卷四一《理宗》", 12, False, False, "黄", "月虚、天狗、满", "actual", ""),
    ("SONG-1227-1103", 1227, "宝庆三年", 11, False, 3, "戊寅", "奉上宁宗徽号册宝于太庙", "《宋史》卷四一《理宗》", 11, False, False, "黑", "天狗、满、绞缝", "actual", ""),
    ("SONG-1232-0202", 1232, "绍定五年", 2, False, 2, "癸丑", "帝谒太庙（新庙作成）", "《宋史》卷四一《理宗》", 1, False, False, "黄", "月煞、血忌", "actual", "原始月名二月，论文星命月正月。"),
    # 明堂三例
    ("SONG-1050-MT", 1050, "皇祐二年", 9, False, 27, "辛亥", "季秋大享明堂", "《续资治通鉴长编》卷一六八", 9, False, False, "", "非神在日", "actual", "礼制限九月辛日；实际辛亥27。"),
    ("SONG-1182-MT", 1182, "淳熙九年", 9, False, 13, "辛巳", "季秋大享明堂", "《宋史》卷三五《孝宗》", 9, False, False, "", "非神在日", "actual", "论文只载辛巳，未载日号；本库补算为13。"),
    ("SONG-1188-MT", 1188, "淳熙十五年", 9, False, 8, "辛丑", "季秋大享明堂", "《宋史》卷三五《孝宗》", 9, False, False, "", "非神在日", "actual", "论文只载辛丑，未载日号；本库补算为8。"),
]

# 附加日期（多日行事/原定日）
EXTRA = {
    "SONG-1006-0112": [("actual", 18, "辛酉", "改期后实际行礼")],
    "SONG-1017-0109": [("extra", 10, "庚戌", "享六室"), ("extra", 11, "辛亥", "谢天地于南郊")],
    "SONG-1056-0911": [("extra", 12, "辛卯", "恭谢天地于大庆殿、大赦改元")],
    "SONG-1007-0709": [("planned", 9, "辛未", "原定日，权停")],
    "SONG-1188-0426": [("planned", 26, "壬辰", "拟日，权停")],
}
# 明堂可行集：九月全部辛日
MINGTANG = {"SONG-1050-MT", "SONG-1182-MT", "SONG-1188-MT"}


def norm_shensha(text):
    out = set()
    if not text:
        return out
    for part in text.replace("、", ",").replace("，", ",").split(","):
        p = part.strip()
        if not p:
            continue
        out.add(TRAD.get(p, p))
    return out


def verify_song(row):
    (eid, year, era, month, leap, day, gz, event, source, pmonth, pa, pb, phl, pss, kind, note) = row
    rec = {
        "id": eid, "dynasty": "宋", "year": year, "era": era,
        "lunar_month": month, "leap": leap, "lunar_day": day, "claimed_gz": gz,
        "event": event, "source": source, "paper": {"page": None, "xingming_month": pmonth,
        "a": pa, "b": pb, "huanghei": phl, "shensha": pss},
        "kind": kind, "note": note,
    }
    conv = lunar_to_solar(year, month, day, leap)
    rec["conversion"] = conv
    if "error" in conv:
        rec["status"] = "conversion_error"
        return rec
    rec["gz_calc"] = conv["gz"]
    rec["gz_match"] = (conv["gz"] == gz)
    if not rec["gz_match"]:
        rec["gz_search"] = find_gz_in_lunar_month(year, month, gz, leap)
        rec["gz_conflict_note"] = ("日号与干支冲突：按 sxtwl 该农历日干支为 %s；"
                                   "同月内 %s 出现在 %s 日。不直接判史籍错误，"
                                   "可能为月长/历法转换差。" % (conv["gz"], gz,
                                   [x["lunar_day"] for x in rec["gz_search"]]))
    rec["jdn"] = conv["jdn"]
    mb, jie = month_branch(*conv["solar"], exact_time=True)
    rec["month_branch_idx"] = mb
    rec["month_branch"] = BRANCHES[mb] if mb is not None else None
    rec["xingming_month_calc"] = (mb - 2) % 12 + 1 if mb is not None else None
    rec["jie_record"] = jie
    rec["jie_day_ambiguous"] = bool(isinstance(jie, dict) and jie.get("jie_same_day"))
    if mb is not None:
        god, hl = huanghei(mb, ZHI_IDX[gz[1]])
        rec["huanghei_calc"] = hl
        rec["huanghei_god"] = god
        rec["xingming_match"] = (rec["xingming_month_calc"] == pmonth)
        rec["huanghei_match"] = (hl == phl) if phl else None
        rec["shensha_calc"] = sorted(shensha_for(rec["xingming_month_calc"], gz))
    else:
        rec["xingming_match"] = None
        rec["huanghei_match"] = None
        rec["shensha_calc"] = []
    rec["shenzai_b_calc"] = gz in SHENZAI_35
    rec["shenzai_b_match"] = (rec["shenzai_b_calc"] == pb)
    rec["shensha_paper"] = sorted(norm_shensha(pss))
    rec["event_type"] = event_type(event)
    rec["xionghui"] = xionghui_for(gz)
    # 以论文星命月为准复算，分离“月建判定”与“神煞表”
    pm = pmonth
    rec["shensha_calc_paper_month"] = sorted(shensha_for(pm, gz))
    god2, hl2 = huanghei({1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 7, 7: 8, 8: 9, 9: 10, 10: 11, 11: 0, 12: 1}[pm], ZHI_IDX[gz[1]])
    rec["huanghei_calc_paper_month"] = hl2
    rec["huanghei_god_paper_month"] = god2
    rec["huanghei_match_paper_month"] = (hl2 == phl) if phl else None
    pset = set(rec["shensha_paper"]) & set(MONTH_SHENSHA)
    cset = set(rec["shensha_calc_paper_month"])
    rec["shensha_recall_paper_month"] = (len(pset & cset) / len(pset)) if pset else None
    rec["shensha_missing_paper_month"] = sorted(pset - cset)
    rec["shensha_extra_paper_month"] = sorted(cset - pset)
    # 规则版本（祭祀）
    ss = set(rec["shensha_calc_paper_month"])
    rec["rule_versions"] = {
        "T_tang_official": bool(rec["shenzai_b_calc"] and "月煞" not in ss and not rec["xionghui"]),
        "D_dunhuang": bool("天罡" not in ss and "河魁" not in ss),
        "S_song_official": bool(rec["shenzai_b_calc"] and "天罡" not in ss and "河魁" not in ss
                                and "建" not in ss and "破" not in ss),
        "mingtang_ritual": gz.startswith("辛"),
    }
    # 只比较可复算的神煞
    common = set(rec["shensha_calc"]) & set(rec["shensha_paper"])
    rec["shensha_common"] = sorted(common)
    rec["shensha_paper_uncomputed"] = sorted(set(rec["shensha_paper"]) - set(MONTH_SHENSHA))
    rec["shensha_calc_not_in_paper"] = sorted(set(rec["shensha_calc"]) - set(rec["shensha_paper"]))
    rec["shensha_paper_not_in_calc"] = sorted(set(rec["shensha_paper"]) - set(rec["shensha_calc"]))
    # 多日/原定
    if eid in EXTRA:
        rec["extra_dates"] = []
        for role, d, g2, label in EXTRA[eid]:
            c2 = lunar_to_solar(year, month, d, leap)
            rec["extra_dates"].append({"role": role, "lunar_day": d, "gz": g2,
                                       "conversion": c2, "label": label})
    # 明堂可行集
    if eid in MINGTANG:
        feasible = []
        for d in range(1, 31):
            c = lunar_to_solar(year, month, d, leap)
            if "error" in c:
                continue
            if c["lunar_back"][1] != month:
                continue
            feasible.append({"lunar_day": d, "gz": c["gz"], "solar": c["solar"],
                             "jdn": c["jdn"], "shenzai_b": c["gz"] in SHENZAI_35})
        xin = [x for x in feasible if x["gz"].startswith("辛")]
        rec["feasible_set"] = xin
        rec["feasible_n"] = len(xin)
        rec["actual_in_feasible"] = any(x["gz"] == gz for x in xin)
        rec["feasible_shenzai_b"] = [x["gz"] for x in xin if x["shenzai_b"]]
        rec["actual_shenzai_b"] = gz in SHENZAI_35
        rec["shenzai_rule_would_pick"] = rec["feasible_shenzai_b"][0] if rec["feasible_shenzai_b"] else None
        rec["actual_contradicts_shenzai"] = (not rec["actual_shenzai_b"]) and bool(rec["feasible_shenzai_b"])
    rec["status"] = "ok" if rec["gz_match"] else "gz_mismatch"
    return rec


SONG = [verify_song(r) for r in RAW]

# ---- 唐代 51 条继承 ----
tang_payload = {}
if os.path.exists(TANG):
    with open(TANG, encoding="utf-8") as f:
        tang_payload = json.load(f)
tang_events = []
for e in tang_payload.get("events", []):
    tang_events.append({
        "id": "TANG-%03d" % (len(tang_events) + 1),
        "dynasty": "唐", "year": e.get("year"), "era": e.get("era"),
        "lunar_month": e.get("lunar_month"), "leap": e.get("leap"),
        "lunar_day": e.get("day_num"), "claimed_gz": e.get("claimed_gz"),
        "event": e.get("event"), "source": e.get("source", {}),
        "paper_matches": e.get("paper_matches"), "date_status": e.get("date_status"),
        "verification_level": e.get("verification_level"),
        "d_recalc": e.get("d_recalc"), "note": e.get("note", ""),
        "inherited": True,
    })


def comb(n, k):
    if k < 0 or k > n:
        return 0
    return math.factorial(n) // (math.factorial(k) * math.factorial(n - k))


def binom_pmf(k, n, p):
    return comb(n, k) * p ** k * (1 - p) ** (n - k)


def binom_two_sided(k, n, p):
    obs = binom_pmf(k, n, p)
    return sum(binom_pmf(i, n, p) for i in range(n + 1) if binom_pmf(i, n, p) <= obs + 1e-15)


def fisher_exact(a, b, c, d):
    """2x2 exact two-sided p."""
    n = a + b + c + d
    r1, c1 = a + b, a + c
    def p(x):
        return comb(r1, x) * comb(n - r1, c1 - x) / comb(n, c1)
    obs = p(a)
    lo, hi = max(0, c1 - (n - r1)), min(r1, c1)
    return sum(p(x) for x in range(lo, hi + 1) if p(x) <= obs + 1e-15)


# ---- 统计 ----
song_ok = [e for e in SONG if e.get("conversion") and "error" not in e["conversion"]]
for e in song_ok:
    e["period"] = "北宋" if e["year"] <= 1127 else "南宋"

def rate(rows, key):
    vals = [r[key] for r in rows if r.get(key) is not None]
    return (sum(1 for v in vals if v), len(vals))


stats = {}
for per in ("北宋", "南宋"):
    rows = [e for e in song_ok if e["period"] == per and e.get("shenzai_b_calc") is not None]
    k, n = rate(rows, "shenzai_b_calc")
    stats[per] = {"n": n, "shenzai_b": k, "rate": round(k / n, 4) if n else None,
                  "binom_p_vs_35_60": round(binom_two_sided(k, n, 35 / 60), 6) if n else None}
rows_all = [e for e in song_ok if e.get("shenzai_b_calc") is not None]
k_all, n_all = rate(rows_all, "shenzai_b_calc")
stats["全体"] = {"n": n_all, "shenzai_b": k_all, "rate": round(k_all / n_all, 4),
                "binom_p_vs_35_60": round(binom_two_sided(k_all, n_all, 35 / 60), 6)}
n1 = stats["北宋"]["n"]; k1 = stats["北宋"]["shenzai_b"]
n2 = stats["南宋"]["n"]; k2 = stats["南宋"]["shenzai_b"]
stats["北宋_vs_南宋_fisher_p"] = round(fisher_exact(k1, n1 - k1, k2, n2 - k2), 6)

# b 复现一致性
b_match = [e for e in song_ok if e.get("shenzai_b_match") is not None]
stats["b_reproduction"] = {
    "n": len(b_match),
    "match": sum(1 for e in b_match if e["shenzai_b_match"]),
    "mismatch_ids": [e["id"] for e in b_match if not e["shenzai_b_match"]],
}
# 黄黑道复现
h_match = [e for e in song_ok if e.get("huanghei_match") is not None]
stats["huanghei_reproduction"] = {
    "n": len(h_match),
    "match": sum(1 for e in h_match if e["huanghei_match"]),
    "mismatch_ids": [e["id"] for e in h_match if not e["huanghei_match"]],
}
# 星命月复现
x_match = [e for e in song_ok if e.get("xingming_match") is not None]
stats["xingming_month_reproduction"] = {
    "n": len(x_match),
    "match": sum(1 for e in x_match if e["xingming_match"]),
    "mismatch_ids": [e["id"] for e in x_match if not e["xingming_match"]],
    "mismatches": [{"id": e["id"], "paper": e["paper"]["xingming_month"],
                    "calc": e["xingming_month_calc"]} for e in x_match if not e["xingming_match"]],
}
# 可复算神煞逐项
ss_pairs = 0
ss_hit = 0
ss_detail = []
for e in song_ok:
    pset = set(e["shensha_paper"]) & set(MONTH_SHENSHA)
    cset = set(e["shensha_calc"])
    ss_pairs += len(pset)
    ss_hit += len(pset & cset)
    if pset != cset:
        ss_detail.append({"id": e["id"], "paper": sorted(pset), "calc": sorted(cset),
                          "missing": sorted(pset - cset), "extra": sorted(cset - pset)})
stats["shensha_reproduction"] = {"paper_items": ss_pairs, "matched": ss_hit,
                                 "rate": round(ss_hit / ss_pairs, 4) if ss_pairs else None,
                                 "mismatch_events": len(ss_detail), "detail": ss_detail}

# 以论文星命月为准的神煞/黄黑道复现
pm_pairs = pm_hit = 0
pm_detail = []
hpm = [e for e in song_ok if e.get("huanghei_match_paper_month") is not None]
for e in song_ok:
    pset = set(e["shensha_paper"]) & set(MONTH_SHENSHA)
    cset = set(e["shensha_calc_paper_month"])
    pm_pairs += len(pset)
    pm_hit += len(pset & cset)
    if pset != cset:
        pm_detail.append({"id": e["id"], "paper": sorted(pset), "calc": sorted(cset),
                          "missing": sorted(pset - cset), "extra": sorted(cset - pset)})
stats["shensha_reproduction_paper_month"] = {
    "paper_items": pm_pairs, "matched": pm_hit,
    "recall": round(pm_hit / pm_pairs, 4) if pm_pairs else None,
    "mismatch_events": len(pm_detail), "detail": pm_detail,
}
stats["huanghei_reproduction_paper_month"] = {
    "n": len(hpm), "match": sum(1 for e in hpm if e["huanghei_match_paper_month"]),
    "mismatch_ids": [e["id"] for e in hpm if not e["huanghei_match_paper_month"]],
}

# 规则版本分项
rule_stats = {}
for ver in ("T_tang_official", "D_dunhuang", "S_song_official"):
    d = {}
    for per in ("北宋", "南宋"):
        rows = [e for e in song_ok if e["period"] == per]
        d[per] = {"n": len(rows), "pass": sum(1 for e in rows if e["rule_versions"][ver]),
                  "rate": round(sum(1 for e in rows if e["rule_versions"][ver]) / len(rows), 4) if rows else None}
    rows = [e for e in song_ok]
    d["全体"] = {"n": len(rows), "pass": sum(1 for e in rows if e["rule_versions"][ver]),
                 "rate": round(sum(1 for e in rows if e["rule_versions"][ver]) / len(rows), 4)}
    rule_stats[ver] = d
stats["rule_versions"] = rule_stats

# 事件类型构成
types = {}
for per in ("北宋", "南宋"):
    c = {}
    for e in song_ok:
        if e["period"] != per:
            continue
        c[e["event_type"]] = c.get(e["event_type"], 0) + 1
    types[per] = c
stats["event_type_composition"] = types

# 分层置换检验：控制事项类型后，北宋/南宋 b 率差是否仍显著
def perm_test(rows, n_perm=20000, seed=0):
    import random
    rng = random.Random(seed)
    obs_rows = rows
    def diff(rs):
        k1 = sum(1 for e in rs if e["period"] == "北宋" and e["shenzai_b_calc"])
        n1 = sum(1 for e in rs if e["period"] == "北宋")
        k2 = sum(1 for e in rs if e["period"] == "南宋" and e["shenzai_b_calc"])
        n2 = sum(1 for e in rs if e["period"] == "南宋")
        if not n1 or not n2:
            return 0.0
        return k1 / n1 - k2 / n2
    obs = diff(obs_rows)
    strata = {}
    for e in rows:
        strata.setdefault(e["event_type"], []).append(e)
    cnt = 0
    for _ in range(n_perm):
        perm = []
        for t, es in strata.items():
            labels = [e["period"] for e in es]
            rng.shuffle(labels)
            for e, lab in zip(es, labels):
                perm.append({**e, "period": lab})
        if abs(diff(perm)) >= abs(obs) - 1e-12:
            cnt += 1
    return {"observed_diff": round(obs, 4), "perm_p": round((cnt + 1) / (n_perm + 1), 6),
            "strata": {t: len(es) for t, es in strata.items()}, "n_perm": n_perm}
stats["period_stratified_permutation"] = perm_test([e for e in song_ok if e.get("shenzai_b_calc") is not None])

# 分期（20年）
dec = {}
for e in song_ok:
    b = (e["year"] // 20) * 20
    dec.setdefault(b, [0, 0])
    dec[b][1] += 1
    if e["shenzai_b_calc"]:
        dec[b][0] += 1
stats["by_20year"] = [{"start": k, "n": v[1], "shenzai_b": v[0],
                       "rate": round(v[0] / v[1], 3)} for k, v in sorted(dec.items())]

# 月煞与权停
cancelled = [e for e in song_ok if e["kind"] == "cancelled"]
with_yuesha = [e for e in song_ok if "月煞" in e.get("shensha_calc", [])]
cancel_yuesha = [e for e in cancelled if "月煞" in e.get("shensha_calc", [])]
a = len(cancel_yuesha); b = len(cancelled) - a
c = len(with_yuesha) - a; d = len(song_ok) - a - b - c
stats["yuesha_cancel"] = {
    "cancelled_n": len(cancelled), "cancelled_ids": [e["id"] for e in cancelled],
    "cancelled_with_yuesha": [e["id"] for e in cancel_yuesha],
    "yuesha_events": len(with_yuesha), "table": [[a, b], [c, d]],
    "fisher_p": round(fisher_exact(a, b, c, d), 6),
    "note": "2x2=[权停且有月煞, 权停且无月煞; 未停且有月煞, 未停且无月煞]",
}


def yuesha_table(rows):
    cancel = [e for e in rows if e["kind"] == "cancelled"]
    ys = [e for e in rows if "月煞" in e.get("shensha_calc_paper_month", [])]
    cy = [e for e in cancel if "月煞" in e.get("shensha_calc_paper_month", [])]
    aa = len(cy); bb = len(cancel) - aa
    cc = len(ys) - aa; dd = len(rows) - aa - bb - cc
    return {"cancelled": len(cancel), "cancelled_with_yuesha": [e["id"] for e in cy],
            "yuesha_events": len(ys), "table": [[aa, bb], [cc, dd]],
            "fisher_p": round(fisher_exact(aa, bb, cc, dd), 6) if (aa + bb + cc + dd) else None}


stats["yuesha_cancel_sensitivity"] = {
    "all": yuesha_table(song_ok),
    "exclude_1188_related_pair": yuesha_table([e for e in song_ok if e["id"] != "SONG-1188-0426"]),
    "northern_song_only": yuesha_table([e for e in song_ok if e["period"] == "北宋"]),
    "southern_song_only": yuesha_table([e for e in song_ok if e["period"] == "南宋"]),
    "caveat": "1188-04-26 权停与 1188-04-20 祔高宗同月且可能相关；剔除后月煞关联仅剩1007一例。",
}

# 明堂
mt = [e for e in song_ok if e["id"] in MINGTANG]
mt_stats = []
for e in mt:
    non_sz = [x["gz"] for x in e["feasible_set"] if not x["shenzai_b"]]
    mt_stats.append({
        "id": e["id"], "year": e["year"], "actual": e["claimed_gz"],
        "actual_day": e["lunar_day"], "feasible": [(x["gz"], x["lunar_day"]) for x in e["feasible_set"]],
        "feasible_n": e["feasible_n"], "shenzai_in_feasible": e["feasible_shenzai_b"],
        "actual_in_feasible": e["actual_in_feasible"],
        "non_shenzai_n": len(non_sz),
        "random_non_shenzai_prob": round(len(non_sz) / e["feasible_n"], 4) if e["feasible_n"] else None,
    })
stats["mingtang"] = mt_stats

# 明堂：各规则子集是否仍含实际选择日
mt_rules = []
for e in mt:
    days = []
    for x in e["feasible_set"]:
        ss = set(shensha_for(9, x["gz"]))
        god, hl = huanghei(10, ZHI_IDX[x["gz"][1]])
        days.append({**x, "shensha": sorted(ss), "huanghei": hl,
                     "is_actual": x["gz"] == e["claimed_gz"],
                     "b": x["shenzai_b"],
                     "no_tian_he": not ({"天罡", "河魁"} & ss),
                     "no_jian_po": not ({"建", "破"} & ss),
                     "no_yuesha": "月煞" not in ss})
    def subset(cond):
        return [d["gz"] for d in days if cond(d)]
    actual = e["claimed_gz"]
    mt_rules.append({
        "id": e["id"], "actual": actual, "days": days,
        "R0_feasible": subset(lambda d: True),
        "R1_shenzai": subset(lambda d: d["b"]),
        "R2_no_tian_he_jian_po": subset(lambda d: d["no_tian_he"] and d["no_jian_po"]),
        "R3_shenzai_no_tian_he_jian_po": subset(lambda d: d["b"] and d["no_tian_he"] and d["no_jian_po"]),
        "R4_no_yuesha": subset(lambda d: d["no_yuesha"]),
        "actual_in": {k: actual in subset(v) for k, v in {
            "R0": lambda d: True, "R1": lambda d: d["b"],
            "R2": lambda d: d["no_tian_he"] and d["no_jian_po"],
            "R3": lambda d: d["b"] and d["no_tian_he"] and d["no_jian_po"],
            "R4": lambda d: d["no_yuesha"]}.items()},
    })
stats["mingtang_rule_sets"] = mt_rules
p_random = 1.0
for x in mt_stats:
    p_random *= x["random_non_shenzai_prob"]
stats["mingtang_joint_random_prob"] = round(p_random, 6)

# 关联/重复
stats["related"] = [
    {"ids": ["SONG-1032-1111", "SONG-1032-1106"], "type": "疑似同一事异日记载",
     "reason": "同一年内修大内成、恭谢天地、谒太庙，甲戌6与己卯11相差5日；史源不同。"},
    {"ids": ["SONG-1006-0112"], "type": "同事件原定/改期", "reason": "乙卯12→辛酉18。"},
    {"ids": ["SONG-1017-0109"], "type": "同日行事多日", "reason": "己酉9、庚戌10、辛亥11。"},
    {"ids": ["SONG-1056-0911"], "type": "同日行事多日", "reason": "庚寅11、辛卯12。"},
    {"ids": ["SONG-1188-0420", "SONG-1188-0426"], "type": "同月关联但不同仪式",
     "reason": "祔高宗4/20；孟夏荐飨拟4/26权停。"},
    {"ids": ["SONG-1226-1222", "SONG-1200-1221"], "type": "同干支异年", "reason": "均癸卯十二月，非同一日。"},
]

INSTITUTIONAL = [
    {"id": "TANG-YUAN-ANNULAR", "type": "改期", "reason_class": "天象/日食",
     "text": "舊儀注無日蝕廢祭之文。元年建丑月，祠部奏：來年建寅月一日祈穀祀昊天上帝，是月司天臺預奏其日太陽虧……望下太常別擇日。制曰可。",
     "source": "《唐会要》卷23《缘祀裁制》",
     "analysis": "可预测日食触发的主动改期；非神煞。原定建寅月一日，实际别择日未载。"},
    {"id": "TANG-KAICHENG-840", "type": "改仪不改日", "reason_class": "忌日",
     "text": "開成四年五月：今月二十二日祀先農於東郊，其日與穆宗皇帝忌日同……宜令其日懸而不樂。從之。",
     "source": "《唐会要》卷23",
     "analysis": "忌日冲突只去乐、不改日期；与择吉日属不同约束层。"},
    {"id": "TANG-TAIHE-833", "type": "改仪不改日", "reason_class": "忌日",
     "text": "太和七年十二月八日季冬蜡祭與敬宗忌日同，懸而不樂。",
     "source": "《唐会要》卷23",
     "analysis": "同上，日期不变。"},
    {"id": "TANG-ZHENYUAN-799", "type": "制度演变", "reason_class": "行政/废务日",
     "text": "舊儀注：筮日皆於太廟南門之外，卜吉而往之；其遇廢務日，並不迴避。貞元十五年齊抗奏：其或有別禱祭，即是太卜署擇日，並請准四月六日敕，廢務日不用。",
     "source": "《唐会要》卷23",
     "analysis": "就太卜署择日类祭祀而言，废务日由不回避改为避开；不能外推为全部祭祀。"},
]

payload = {
    "meta": {
        "date": "2026-12-05",
        "version": "v1.0",
        "scope": "唐宋择日事件库：唐51（继承）+宋60（表五57+明堂3）=111。",
        "calendar_warning": "sxtwl 对1582-10-15以前返回儒略历日期；JDN 用儒略/格里高利分段公式。旧 song_sacrifice_events_20261205.json 的JDN用格里高利公式，1582前偏6-7日，已在本库修正。",
        "paper_a_warning": "论文a列为《太平兴国三年》神在日表，原表未取得，不能独立复算；本库只复算b列（《历事明原》35神在日）。",
        "source": "吴羽《唐宋曆日祭祀吉日鋪注的變化與適用範圍》表二、表五；正史/会要卷次随条。",
    },
    "events": tang_events + SONG,
    "song_events": SONG,
    "institutional_cases": INSTITUTIONAL,
    "stats": stats,
    "conclusions": [
        "宋表五57行+明堂3例全部结构化；唐51条继承，共111条。",
        "b列（35神在日）可由干支独立复算；黄黑道可由节气月与日支独立复算；星命月=节气月（以立春为正月），与原始月名分开登记。",
        "旧库JDN在1582年前用格里高利公式，偏6-7日；本库改用儒略/格里高利分段JDN。",
        "论文a列所据《太平兴国三年》表未取得，不能把a列当作独立可复算数据。",
        "北宋/南宋b率与月煞-权停关联见stats；后者仅为假设，权停原因史多未明。",
    ],
}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1, default=str)

print("events", len(payload["events"]), "song", len(SONG), "tang", len(tang_events))
for key in ("b_reproduction", "huanghei_reproduction", "xingming_month_reproduction", "shensha_reproduction"):
    print(key, {k: v for k, v in stats[key].items() if k not in ("detail", "mismatches")})
print("period", stats["北宋"], stats["南宋"], "fisher", stats["北宋_vs_南宋_fisher_p"])
print("yuesha", stats["yuesha_cancel"])
print("mingtang")
for x in mt_stats:
    print(" ", x)
print("joint", stats["mingtang_joint_random_prob"])
print("mismatches")
for e in SONG:
    if e.get("status") != "ok":
        print(" status", e["id"], e.get("status"), e.get("conversion"), e.get("claimed_gz"), e.get("gz_calc"))
print("wrote", OUT)
