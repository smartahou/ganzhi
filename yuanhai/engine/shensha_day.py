# -*- coding: utf-8 -*-
"""YH-A-014 日柱/时柱神煞静态识别。

依据（P2 批，均为原文固定清单）：
- 日刃（YH-P-027）：丙午、戊午、壬子
- 日贵（YH-P-028）：丁酉、丁亥、癸巳、癸卯
- 日德（YH-P-029）：甲寅、戊辰、丙辰、庚辰、壬戌
- 魁罡（YH-P-030）：壬辰、庚戌、戊戌、庚辰
- 金神（YH-P-031）：癸酉、己巳、乙丑 —— 以【时柱】论
- 七日主杀（YH-P-020）：甲申、乙酉、丁丑、戊寅、己卯、辛未、癸未

纪律：仅静态识别与互忌提示，不落吉凶生死；金神以时论，不与日柱神煞混计；
      日贵昼夜贵之昼夜对应表底本未列，暂不实现（登记为缺口）。
"""

DAY_REN = {"丙午", "戊午", "壬子"}
DAY_GUI = {"丁酉", "丁亥", "癸巳", "癸卯"}
DAY_DE = {"甲寅", "戊辰", "丙辰", "庚辰", "壬戌"}
KUI_GANG = {"壬辰", "庚戌", "戊戌", "庚辰"}
JIN_SHEN_TIME = {"癸酉", "己巳", "乙丑"}   # 时柱
QI_SHA_DAY = {"甲申", "乙酉", "丁丑", "戊寅", "己卯", "辛未", "癸未"}


def _gz(p):
    return p["stem"] + p["branch"]


def locate_day_shensha(pillars, chart=None):
    """pillars: paipan 的 pillars 列表（含 position/stem/branch）。返回识别结果。"""
    by_pos = {p["position"]: p for p in pillars}
    day_gz = _gz(by_pos["日"])
    hour_gz = _gz(by_pos["时"]) if "时" in by_pos else None

    hits = []

    def _add(name, gz, ref, note=""):
        hits.append({"name": name, "pillar": gz, "ref": ref, "note": note})

    if day_gz in DAY_REN:
        _add("日刃", day_gz, "YH-P-027", "丙午/戊午/壬子；与阳刃同法，忌刑冲破害")
    if day_gz in DAY_GUI:
        _add("日贵", day_gz, "YH-P-028", "丁酉/丁亥/癸巳/癸卯；忌刑冲破害、空亡、魁罡")
    if day_gz in DAY_DE:
        _add("日德", day_gz, "YH-P-029", "甲寅/戊辰/丙辰/庚辰/壬戌；忌魁罡、官星、财旺、空亡")
    if day_gz in KUI_GANG:
        _add("魁罡", day_gz, "YH-P-030", "壬辰/庚戌/戊戌/庚辰；忌财官显露、刑冲")
    if day_gz in QI_SHA_DAY:
        _add("七日主杀", day_gz, "YH-P-020", "此日主杀，性急伶俐、心巧聪明")
    if hour_gz in JIN_SHEN_TIME:
        _add("金神", hour_gz, "YH-P-031", "癸酉/己巳/乙丑（时柱论）；喜火制、忌水")

    # 互忌：日德/日贵 忌见魁罡。
    # R6 修复：原实现只看「别柱」之魁罡，漏了「日柱本身既为日德/日贵又属魁罡」之同柱互忌
    #   （庚辰既在日德又在魁罡，戊辰属日德；旧代码 kg_in_chart 变量算出却从未使用）。
    mutual = []
    day_is_de = day_gz in DAY_DE
    day_is_gui = day_gz in DAY_GUI
    day_is_kg = day_gz in KUI_GANG
    other_gz = [_gz(p) for p in pillars if p["position"] != "日"]
    kg_other = [gz for gz in other_gz if gz in KUI_GANG]
    # 日德忌魁罡（含日柱同株庚辰之两属，及别柱见魁罡）
    if day_is_de and (day_is_kg or kg_other):
        where = "日柱同属魁罡" if day_is_kg else "别柱见魁罡：" + "、".join(kg_other)
        mutual.append("日德见魁罡（化成杀曜，大忌；{}）".format(where))
    # 日贵忌魁罡（日贵四日丁酉/丁亥/癸巳/癸卯与魁罡无交集，仅别柱加会）
    if day_is_gui and kg_other:
        mutual.append("日贵见魁罡（加会不要魁罡；别柱见" + "、".join(kg_other) + "）")

    # 金神火/水倾向（仅当命中金神）
    jin_note = None
    if hour_gz in JIN_SHEN_TIME and chart is not None:
        wc = chart.get("wuxing", {}).get("weighted_counts", {})
        fire = wc.get("火", 0.0)
        water = wc.get("水", 0.0)
        if fire > water:
            jin_note = "金神喜火：命局火({:.1f})>水({:.1f})，倾向制伏得宜".format(fire, water)
        elif water > 0:
            jin_note = "金神忌水：命局水({:.1f})≥火({:.1f})，原文‘遇水相生立困穷’提示".format(water, fire)

    return {
        "day_gz": day_gz,
        "hour_gz": hour_gz,
        "hits": hits,
        "mutual_aversion": mutual,
        "jin_shen_note": jin_note,
        "gaps": ["日贵昼夜贵之昼夜对应表底本未列，暂不实现"],
    }
