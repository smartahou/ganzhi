# -*- coding: utf-8 -*-
"""女命取象与格局（YH-A-020，依据 YH-P-040~046）。

依据《渊海子平》妇人总诀(040)、阴命赋(041)、女命总断歌(042)、女命富贵贫贱篇(043)、滚浪桃花(044)、
女命贵格(045)、女命贱格(046)；兼引八字撮要法(082)、五行元理消息赋(066)。
纪律：只做结构口径输出（夫星状态、官杀纯杂、身强弱倾向、贵贱格候选）；‘淫贱/孤寒’等断语属类比，
      不落现实身份判定；男女命对照标记，引擎以本篇原文口径为准。
"""
from . import shishen_profile


def _n(profile, name):
    alias = {"七杀": "偏官", "倒食": "偏印", "枭神": "偏印"}
    name = alias.get(name, name)
    return profile["counts"].get(name, {}).get("total", 0)


def nvming_profile(chart, gender="M"):
    profile = shishen_profile.build_profile(chart)
    guan = _n(profile, "正官")
    sha = _n(profile, "偏官")
    cai = _n(profile, "正财") + _n(profile, "偏财")
    yin = _n(profile, "正印") + _n(profile, "偏印")
    shi = _n(profile, "食神")
    shang = _n(profile, "伤官")
    guansha = guan + sha
    bijie = _n(profile, "比肩") + _n(profile, "劫财")

    rows = []
    if gender == "F":
        rows.append({"十神": "正官", "六亲": "夫（正夫）", "可见": guan > 0, "数": guan})
        rows.append({"十神": "七杀", "六亲": "偏夫/男友/再嫁之缘", "可见": sha > 0, "数": sha})
        rows.append({"十神": "正财", "六亲": "财（旺生官，夫纳福）", "可见": cai > 0, "数": cai})
        rows.append({"十神": "食神", "六亲": "子/子息", "可见": shi > 0, "数": shi})
        rows.append({"十神": "伤官", "六亲": "女/女孙，克夫", "可见": shang > 0, "数": shang})
    else:
        rows.append({"十神": "正官", "六亲": "子女（男命官杀）", "可见": guan > 0, "数": guan})
        rows.append({"十神": "七杀", "六亲": "子女（男命官杀）", "可见": sha > 0, "数": sha})
        rows.append({"十神": "正财", "六亲": "妻", "可见": cai > 0, "数": cai})
        rows.append({"十神": "偏财", "六亲": "妾/父", "可见": _n(profile, "偏财") > 0, "数": _n(profile, "偏财")})

    cues = []
    if guansha == 1:
        cues.append({"rule": "七杀正官只要一位者良", "evidence": "YH-P-040"})
    if guansha > 1:
        cues.append({"rule": "杀多则夫多", "evidence": "YH-P-040"})
    if guan > 0 and sha > 0:
        cues.append({"rule": "官杀混杂（贱格候选）", "evidence": "YH-P-046"})
    if guansha > 0:
        if guansha == 1 and (shi > 0 or yin > 0):
            cues.append({"rule": "独杀有制（贵格候选）", "evidence": "YH-P-045"})
        if sha > guan and shi == 0 and yin == 0:
            cues.append({"rule": "官杀胜而无制伏（候选：不为娼妓，定作尼姑）", "evidence": "YH-P-043"})
    if cai > 0 and guan > 0:
        cues.append({"rule": "财旺生官，夫纳福", "evidence": "YH-P-040"})
    if shang > 0 and guan > 0:
        cues.append({"rule": "伤官见官，克夫再嫁、身心劳役", "evidence": "YH-P-040"})
    if yin > 0 and cai > 0:
        cues.append({"rule": "贪财坏印（贱格候选）", "evidence": "YH-P-046"})
    if bijie > 0 and cai > 0:
        cues.append({"rule": "比肩犯重（贱格候选）", "evidence": "YH-P-046"})
    if shi > 0 and cai > 0:
        cues.append({"rule": "食神生财（贵格候选）", "evidence": "YH-P-045"})
    if sha > 0 and shi > 0:
        cues.append({"rule": "七杀喜见食神刑（制杀）", "evidence": "YH-P-082"})
    if yin > 0 and sha > 0:
        cues.append({"rule": "印赖杀生（贵格候选）", "evidence": "YH-P-066"})
    if guan > 0 and yin > 0:
        cues.append({"rule": "印綬天德 / 二德扶身（贵格候选）", "evidence": "YH-P-045"})

    return {
        "gender": gender,
        "配属口径": "妇人总诀：取官为夫，七杀偏夫，食神男，伤官女",
        "rows": rows,
        "正官": guan,
        "七杀": sha,
        "官杀合计": guansha,
        "财": cai,
        "印": yin,
        "食神": shi,
        "伤官": shang,
        "比劫": bijie,
        "cues": cues,
        "对照标记": [
            "现代通行：男命官杀=子女、女命食伤=子女（非本书原文口径，仅作对照）",
            "女命‘淫贱/孤寒’断语属类比，不落现实身份判定"
        ],
        "note": "官杀一位良/杀多夫多/官杀混杂无制/独杀有制为原文口径；旺衰为启发式层。",
    }
