# -*- coding: utf-8 -*-
"""格局生死引用与岁运引发（YH-A-021，依据 YH-P-066、YH-P-083；岁运引动 YH-A-032）。

原典（YH-P-083 格局生死引用）：格有定论，凶由『原局病根 × 岁运冲合死绝并临 × 有无救应』：
  「印綬见财，行财运、又兼死绝，必入黄泉；如柱有比肩，庶几有解。」
  「正官见杀，及伤官刑冲破害，岁运相併必死。」
  「正财偏财，见比肩分夺、劫财阳刃，又见岁运冲合必死。」
  「伤官之格、财旺身弱、官杀重见、混杂冲刃，岁运又见必死；活则残伤。」
  「杀官大忌，岁运相併必死……官星太岁、财多身弱，元犯七杀，身轻有救则吉，无救则凶。」

本版相较此前（R4）之改进：把『岁运触发』由『待补』落为**可计算**——
  · 岁运（大运支/流年干支）并入原局后，用明本卷一冲合判据（YH-A-025）检出**岁运冲合**；
  · 用十二长生（YH-A-032，据 YH-P-066 十干死地）检出**死绝**；
  · 以岁运十神（透干＋支藏）判病根关键神是否**再现/相併**。
纪律：病根→引动脉络之对应为**推导**（据原文字面『行财运/岁运相併/又见岁运冲合/又见』），
      原文给的是条件清单而非机械映射；原文生死断语仅用于历史文献对照，不输出个人风险等级、现实生死或医学判断。
"""
from . import shishen_profile
from . import shishen
from . import canggan
from . import heju
from . import changsheng, relations, print_effect


def _n(profile, name):
    alias = {"七杀": "偏官", "倒食": "偏印", "枭神": "偏印"}
    name = alias.get(name, name)
    return profile["counts"].get(name, {}).get("total", 0)


def _suiyun_ten_gods(chart, liunian_gz, dayun_gz):
    """岁运（流年干支 + 大运干支）所含十神（透干 + 支藏）之集合与明细。"""
    dm = chart["day_master"]["stem"]
    names = set()
    detail = []
    for src, gz in (("流年", liunian_gz), ("大运", dayun_gz)):
        if not gz:
            continue
        s, b = gz[0], gz[1]
        tg = shishen.ten_god(dm, s)["name"]
        names.add(tg)
        detail.append({"源": src, "干支": gz, "干": s, "十神": tg, "位": "干"})
        for h in canggan.hidden_of(b):
            tg_h = shishen.ten_god(dm, h["stem"])["name"]
            names.add(tg_h)
            detail.append({"源": src, "干支": gz, "支": b, "藏": h["stem"],
                           "十神": tg_h, "位": h["qi"]})
    return names, detail


def _suiyun_chonghe(chart, liunian_gz, dayun_gz):
    """岁运支与原局支之间的六冲/六合，及其它原局冲合中是否被岁运加临。"""
    phases = [(name, gz) for name, gz in (("大运", dayun_gz), ("流年", liunian_gz)) if gz]
    if not phases:
        return {"六冲": [], "六合": [], "逐载体": []}
    full = heju.inspect_clash_scope(chart, [gz[1] for _, gz in phases])
    natal_count = len(chart["pillars"])
    nodes = {n["id"]: dict(n) for n in full["载体"]}
    for i, (name, gz) in enumerate(phases, natal_count):
        nodes[i]["柱"] = name
        nodes[i]["干支"] = gz
    result = {"六冲": [], "六合": [], "逐载体": []}
    for kind, field, key in (("六冲", "结构冲对", "冲"), ("六合", "结构六合对", "合")):
        for pair in full[field]:
            ids = pair["两载体"]
            if all(i < natal_count for i in ids):
                continue
            branches = {nodes[i]["支"] for i in ids}
            canonical = next("".join(x) for x in (heju.LIUCHONG if kind == "六冲" else heju.LIUHE)
                             if set(x) == branches)
            if canonical not in result[kind]:
                result[kind].append(canonical)
            result["逐载体"].append({"关系": kind, "载体": [nodes[i] for i in ids],
                                    "范围": "岁运之间" if all(i >= natal_count for i in ids) else "岁运与原局",
                                    "实际效力": "欠定"})
    return result


def _suiyun_sijue(chart, liunian_gz, dayun_gz):
    """日主在岁运地支之十二长生是否为死/绝（据 YH-P-066 十干死地、YH-A-032）。"""
    dm = chart["day_master"]["stem"]
    out = []
    for src, gz in (("流年", liunian_gz), ("大运", dayun_gz)):
        if not gz:
            continue
        st = changsheng.stage(dm, gz[1])[0]
        if st in ("死", "绝"):
            out.append({"源": src, "支": gz[1], "日主": dm, "长生": st})
    return out


def _wealth_arrivals(chart, detail):
    """YH-P-023 月令生身，财从岁运来。只标来处与可见性，不反写原局。"""
    month = chart["pillars"][1]
    if relations.SHENG[month["branch_element"]] != chart["day_master"]["element"]:
        return []
    arrivals = []
    for src in ("大运", "流年"):
        hits = [x for x in detail if x["源"] == src and x["十神"] in ("正财", "偏财")]
        if not hits:
            continue
        visible = any(x["位"] in ("干", "本气") for x in hits)
        arrivals.append({
            "病根": "月令印綬，岁运财来破印（候选）", "源": src, "干支": hits[0]["干支"],
            "印支": month["branch"], "财位": hits,
            "引动岁运十神": sorted({x["十神"] for x in hits}), "附加": [],
            "级别": "破印线索，旺衰待辨" if visible else "财仅藏中余气，破印欠定",
            "救": "待辨", "basis": "YH-P-023（推导，岁运临财乡）",
            "待证条件": ["印实际为用", "岁运财实际伤印", "救应"], "实际引动": "欠定",
        })
    return arrivals


def geju_life_death(chart, liunian_gz=None, dayun_gz=None):
    profile = shishen_profile.build_profile(chart)
    yin = _n(profile, "正印") + _n(profile, "偏印")
    guan = _n(profile, "正官")
    sha = _n(profile, "偏官")
    cai = _n(profile, "正财") + _n(profile, "偏财")
    shi = _n(profile, "食神")
    shang = _n(profile, "伤官")
    has_bijian = _n(profile, "比肩") > 0
    bijie = _n(profile, "比肩") + _n(profile, "劫财")
    cai_level = shishen_profile.visibility_level(
        shishen_profile.star_presence(profile, "正财", "偏财"))

    roots = []  # 原局病根（(病根, 关键十神类别, 救))
    if yin > 0 and cai_level in ("tou", "ben"):
        roots.append({"病根": "印綬见财", "key": "财",
                      "判": "财印结构共见，实际破印待辨", "救": "柱有比肩庶几有解" if has_bijian else "未见比肩",
                      "有比肩": has_bijian, "evidence": "YH-P-083"})
    if guan > 0 and sha > 0:
        roots.append({"病根": "正官见杀（官杀混杂）", "key": "官杀",
                      "判": "结构共见，原文其余条件待辨", "救": "", "evidence": "YH-P-083"})
    if cai > 0 and bijie > 0:
        roots.append({"病根": "正财偏财见比肩劫财（分夺）", "key": "比劫",
                      "判": "财与比劫共见，实际分夺待辨", "救": "", "evidence": "YH-P-083"})
    if shang > 0 and (cai > 0 or guan > 0 or sha > 0):
        roots.append({"病根": "伤官与财官杀共见（伤官格待证）", "key": "官杀财",
                      "判": "伤官与财官杀共见，格局及旺衰待辨", "救": "", "evidence": "YH-P-083"})
    if guan > 0 and cai > 0 and sha > 0:
        roots.append({"病根": "杀官大忌（财官杀并见）", "key": "官杀",
                      "判": "结构共见，原文其余条件待辨", "救": "", "evidence": "YH-P-083"})
    if sha > 0 and shi == 0 and yin == 0:
        roots.append({"病根": "七杀见而食神印未见", "key": "杀财",
                      "判": "七杀存在，未见食神及印；其他制化待辨", "救": "", "evidence": "YH-P-082"})

    # These rows are screens, never demonstrated natal pathology.
    requirements = {
        "财": (["印实际为用", "财实际伤印", "行财运并兼死绝", "比肩救应效力"], ("正印","偏印","正财","偏财","比肩")),
        "官杀": (["官杀格及实际混杂", "伤官刑冲破害等具体原文条件", "岁运相并口径及作用", "救应"], ("正官","偏官","伤官","正财","偏财")),
        "比劫": (["财实际为用", "比劫实际分夺或阳刃条件", "岁运冲合实际效力", "救应"], ("正财","偏财","比肩","劫财")),
        "官杀财": (["实际伤官格", "财旺身弱", "官杀重见及混杂冲刃的适用条件", "岁运重见及救应"], ("伤官","正财","偏财","正官","偏官")),
        "杀财": (["七杀实际轻重", "食伤、印、合杀等制化效力", "岁运实际作用及救应"], ("偏官","食神","伤官","正印","偏印")),
    }
    for r in roots:
        conditions, gods = requirements[r["key"]]
        r["已见载体"] = [{**p, "十神": god} for god in gods
                         for p in profile["positions"].get(god, [])]
        r["待证条件"] = list(conditions)
        r["实际病根"] = "欠定"
        r["实际救应"] = "欠定"

    # ---- 岁运触发（可计算） ----
    print_positions = [p for name in ("正印", "偏印")
                       for p in profile["positions"].get(name, [])]
    phases = [("大运", dayun_gz), ("流年", liunian_gz)]
    has_suiyun = bool(liunian_gz or dayun_gz)
    if not has_suiyun:
        trigger = {"状态": "无岁运数据（仅论原局）", "引动病根": [], "岁运冲合": {"六冲": [], "六合": [], "逐载体": []},
                   "死绝": [], "印绶死绝对照": print_effect.death_scope(
                       chart["day_master"]["stem"], print_positions, [], [], changsheng.stage),
                   "note": "提供大运/流年干支方可检查岁运引动。"}
    else:
        tg_names, tg_detail = _suiyun_ten_gods(chart, liunian_gz, dayun_gz)
        scope = print_effect.death_scope(chart["day_master"]["stem"], print_positions,
                                         phases, tg_detail, changsheng.stage)
        chonghe = _suiyun_chonghe(chart, liunian_gz, dayun_gz)
        sijue = _suiyun_sijue(chart, liunian_gz, dayun_gz)
        sijue_hit = bool(sijue)

        # 病根 key 与岁运十神集合之对应（推导，据原文字面）
        key_map = {
            "财": {"正财", "偏财"},
            "官杀": {"正官", "偏官"},
            "比劫": {"比肩", "劫财"},
            "官杀财": {"正官", "偏官", "正财", "偏财"},
            "杀财": {"偏官", "正财", "偏财"},
        }
        dong = []
        for r in roots:
            need = key_map.get(r["key"], set())
            hit = sorted(need & tg_names)
            # 死绝/冲合对『印綬见财』类破印之病另有加重
            extra_hit = []
            if r["病根"] == "印綬见财":
                for label in ("日主口径", "印干口径"):
                    for phase, matched in scope[label].items():
                        if matched:
                            extra_hit.append(label + "·" + phase + "死绝条件线索")
            if r["key"] == "比劫" and (chonghe["六冲"] or chonghe["六合"]):
                extra_hit.append("岁运冲合结构线索（未证关联财载体）")
            # 原文各条有各自的并见条件，不能把任一冲合当成所有病根的触发器。
            if r["key"] == "财":
                years = [x for x in tg_detail if x["十神"] in need and x["位"] in ("干", "本气")]
                if not years:
                    continue
                hit = sorted({x["十神"] for x in years})
                # “行财运、又兼死绝”两项分开检查。流年见财不冒充大运。
                combined = any(v for label in ("日主口径", "印干口径")
                               for v in scope[label].values())
                lvl = ("见财；死绝对象与阶段分口径，实际破印待辨" if combined
                       else "见财，财运兼死绝条件不足（当前检索口径）")
                if r["有比肩"]:
                    lvl += "（比肩有救候选）"
            elif hit or (r["key"] == "比劫" and extra_hit):
                lvl = "结构重见，成格与救应待辨" if hit else "岁运冲合，分夺待辨"
            else:
                continue
            matched = [x for x in tg_detail if x["十神"] in hit and
                       (r["key"] != "财" or x["位"] in ("干", "本气"))]
            dong.append({"病根": r["病根"], "引动岁运十神": hit, "附加": extra_hit,
                         "逐阶段重见": {name: [x for x in matched if x["源"] == name]
                                      for name, gz in phases if gz},
                         "待证条件": list(r["待证条件"]), "实际引动": "欠定",
                         "级别": lvl, "救": r["救"] or "待辨", "basis": "YH-P-083（推导映射）"})
        if cai_level in ("none", "zhong_yu"):
            dong.extend(_wealth_arrivals(chart, tg_detail))
        trigger = {
            "状态": "已检查" + ("（含死绝）" if sijue_hit else ""),
            "岁运十神": sorted(tg_names),
            "引动病根": dong,
            "岁运冲合": chonghe,
            "死绝": sijue,  # 兼容：仅日主口径
            "印绶死绝对照": scope,
            "note": "病根→引动之对应为推导（据原文字面『行财运/岁运相併/又见岁运冲合/又见』）；"
                    "冲合据 OS 明本-YH-A-025；死绝据 YH-P-066/YH-A-032。",
        }

    return {
        "调候用法": "格局生死引用",
        "原局病根": roots,
        "岁运触发": trigger,
        "救应": {"柱有比肩": has_bijian, "身轻有救提示": "须另辨身强弱与救应"},
        "财可见性": cai_level,
        "候选": [
            "仅检索原典条件线索；实际成格、病根、引动及救应待证",
            "比肩仅为印綬见财一条的救应线索，其他条文另考",
        ],
        "声明": "古籍生死断语仅为文献研究，不输出个人风险等级、生死、残伤或疾病预测。",
        "note": "原局病根、引动病根及级别为兼容字段，仅指结构线索或条件状态，不是实际病根或风险等级。",
    }
