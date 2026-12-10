# -*- coding: utf-8 -*-
"""P1 静态分析层：疾病脏腑映射（YH-A-016）与性情五行禀性（YH-A-017）。

依据：YH-P-009 论疾病、YH-P-010 论性情（底本 A）。
纪律：脏腑/部位/性情为原文类比映射；病机与旺衰依赖启发式阈值，全部输出标注‘候选’，
      不作医学诊断或确定性断言。
"""
from . import relations as rel

ELEM = ["木", "火", "土", "金", "水"]
SHENG = rel.SHENG
KE = rel.KE

# 五行→脏腑（天干内府归并）/部位（经云病机语）
ELEM_ORGANS = {
    "木": "肝胆", "火": "心、小肠", "土": "脾、胃", "金": "大肠、肺", "水": "膀胱、肾",
}
ELEM_BODY = {
    "木": "筋骨、眼目、四肢（肝主筋、开窍于目）",
    "火": "心神、血脉、眼目（心主血脉）",
    "土": "脾胃、肌肉、口唇",
    "金": "皮毛、鼻、大肠",
    "水": "肾、膀胱、腰、耳",
}
# 经云病机语（受克时）
ELEM_PAIN = {
    "木": "筋骨疼痛，盖因木被金伤。",
    "火": "眼暗目昏，多是火遭水剋。",
    "土": "土虚乘木旺之乡，脾伤定论。",
    "金": "金弱遇火炎之地，血疾无疑。",
    "水": "下元冷疾，只缘水值土伤。",
}

# 天干→内府（逐干原文）
GAN_NEIFU = dict(zip("甲乙丙丁戊己庚辛壬癸",
                     ["肝", "胆", "小肠", "心", "胃", "脾", "大肠", "肺", "膀胱", "肾"]))
GAN_WAIZHI = dict(zip("甲乙丙丁戊己庚辛壬癸",
                      ["头", "项", "肩", "心", "胁", "腹", "脐", "股", "脛", "足"]))

# 性情：五行→五常主德 与 三态叙述
ELEM_VIRTUE = {"木": "仁", "火": "礼", "土": "信", "金": "义", "水": "智"}
ELEM_NORMAL = {
    "木": "恻隐慈祥、济物利人、恬静清高",
    "火": "辞让恭敬、质重淳朴、精神闪烁",
    "土": "诚实敦厚、度量宽厚、言行相顾",
    "金": "仗义疏财、刚毅有决、知廉耻",
    "水": "志足多谋、文学聪明、机关深远",
}
ELEM_TAI_GUO = {
    "木": "太过则折，执物性偏", "火": "太过则性燥鬚赤、足恭聪明",
    "土": "太过则愚朴古执如痴", "金": "太过则好斗贪欲、自无仁心",
    "水": "太过则孤介硬吝、沉毒狠戾",
}
ELEM_BU_JI = {
    "木": "不及少仁、心生妒意", "火": "不及黄瘦、尖巧妒毒、有始无终",
    "土": "不及颜色似忧、朴实执拗", "金": "不及少果决、悭吝挫志",
    "水": "不及胆小无谋、人物瘦小",
}


def _wc(chart):
    return chart.get("wuxing", {}).get("weighted_counts", {})


def _attacker_of(elem):
    """克 elem 的五行 X（KE[X]==elem）。"""
    for x in ELEM:
        if KE[x] == elem:
            return x
    return None


def _strength(chart):
    """启发式日主强弱：同我+生我 加权占比。"""
    dm = chart["day_master"]["element"]
    wc = _wc(chart)
    total = sum(wc.values()) or 1.0
    yin = None
    for x in ELEM:
        if SHENG[x] == dm:
            yin = x
            break
    tong = wc.get(dm, 0.0) + (wc.get(yin, 0.0) if yin else 0.0)
    r = tong / total
    return r, ("偏弱" if r < 0.45 else "偏旺" if r > 0.55 else "中和")


def disease_candidates(chart):
    wc = _wc(chart)
    if not wc:
        return {"candidates": [], "note": "无五行分布"}
    # 受克最重：对每行 W，受克强度≈克者(X)之量 - W 之量（W 越弱、X 越旺越显著）
    scored = []
    for w in ELEM:
        x = _attacker_of(w)
        if not x:
            continue
        pressure = wc.get(x, 0.0) - wc.get(w, 0.0)
        scored.append((pressure, w, x))
    scored.sort(reverse=True)
    cands = []
    p, w, x = scored[0]
    cands.append({
        "kind": "受克最重（伤重）", "五行": w, "克者": x,
        "脏腑": ELEM_ORGANS[w], "部位": ELEM_BODY[w], "病机语": ELEM_PAIN[w],
        "强度": round(p, 2), "level": "原文映射/推导候选",
    })
    # 过旺之候
    strong = max(ELEM, key=lambda e: wc.get(e, 0.0))
    cands.append({
        "kind": "过旺（太旺亦病）", "五行": strong,
        "脏腑": ELEM_ORGANS[strong], "部位": ELEM_BODY[strong],
        "强度": round(wc.get(strong, 0.0), 2), "level": "原文命题/推导候选",
    })
    return {"candidates": cands,
            "note": "脏腑/部位为原文类比映射，病症为候选，不作医学结论。"}


def nature_candidates(chart):
    wc = _wc(chart)
    total = sum(wc.values()) or 1.0
    dm_elem = chart["day_master"]["element"]
    r, band = _strength(chart)
    rows = []
    for e in ELEM:
        share = wc.get(e, 0.0) / total
        if share > 0.30:
            tend = "太过：" + ELEM_TAI_GUO[e]
        elif share < 0.08:
            tend = "不及：" + ELEM_BU_JI[e]
        else:
            tend = "常：" + ELEM_NORMAL[e]
        rows.append({"五行": e, "占比": round(share, 2), "性情": tend})
    return {
        "主德": {dm_elem: ELEM_VIRTUE[dm_elem]},
        "日主强弱": {"r": round(r, 2), "判定": band,
                 "倾向": "弱则退缩怕羞" if band == "偏弱" else ("强则妄诞自傲" if band == "偏旺" else "中和")},
        "各行性情": rows,
        "note": "性情为定性倾向；形貌描写不输出。",
    }
