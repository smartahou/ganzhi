# -*- coding: utf-8 -*-
"""R8l: conditional change paths in 群兴论 and 论兴亡, not predictions."""
from . import shishen, canggan, bao_selection, hidden_reveal, luck_direction, officer_retention

GROUPS = {"扶身": ("比肩", "劫财", "正印", "偏印"),
          "财": ("正财", "偏财"), "官": ("正官",), "杀": ("偏官",),
          "印": ("正印", "偏印"), "食伤": ("食神", "伤官"),
          "伤官": ("伤官",), "比劫": ("比肩", "劫财"), "劫财": ("劫财",), "偏印": ("偏印",)}


def inspect(chart, profile, dayun=None, year=None):
    positions = profile["positions"]
    dm = chart["day_master"]["stem"]

    def natal(group):
        return [{"十神": god, **p} for god in GROUPS[group] for p in positions.get(god, [])]

    anchors = bao_selection.inspect(chart["pillars"][1], positions)["月令六格候选"]
    sources = []
    for name, gz in (("大运", dayun), ("流年", year)):
        if not gz:
            continue
        carriers = [{"干": gz[0], "位": "透干", "十神": shishen.ten_god(dm, gz[0])["name"]}]
        carriers += [{"干": h["stem"], "位": h["qi"],
                      "十神": shishen.ten_god(dm, h["stem"])["name"]}
                     for h in canggan.hidden_of(gz[1])]
        for p in carriers:
            orig = positions.get(p["十神"], [])
            p["原局同神"] = bool(orig)
            p["原局同干"] = any(x["stem"] == p["干"] for x in orig)
        sources.append({"阶段": name, "干支": gz, "载体": carriers})

    paths = []

    def add(name, targets, group, required, basis, baseline=None):
        if not targets:
            return
        arrivals = [{"阶段": s["阶段"], "干支": s["干支"],
                     "载体": [dict(p) for p in s["载体"] if p["十神"] in GROUPS[group]]}
                    for s in sources]
        arrivals = [s for s in arrivals if s["载体"]]
        if not arrivals:
            return
        paths.append({"路径": name, "原局对象": targets, "新增来源": arrivals,
                      "原局同类条件": baseline or {}, "仍须核实": required,
                      "依据": basis, "效力": "欠定"})

    for a in anchors:
        group = a["六格类别"]
        if group in ("财", "官", "印", "食神"):
            add("扶身任用", [a], "扶身", ["原局身弱", "原用得位且旺", "原用实际合格",
                "原局不能胜任原用", "扶身实际有效", "后运身健且能任同一原用"],
                "YH-P-054 崛起", {"原局扶身载体": natal("扶身")})
        if group in ("财", "官"):
            # 末兴 describes originally usable 财官 lacking qi, not a
            # second instance of the weak-body 崛起 mechanism.
            add("原财官无气逢运", [a], group,
                ["原局实际以该财官为用", "原用无气", "岁运确实补益原用",
                 "后运原用具备成用条件"], "YH-P-054 末兴",
                {"原局同类载体": natal(group), "原局能否任用": "欠定"})
        if group == "官":
            add("财生官", [a], "财", ["正官实际为用", "财生有效且未党杀"],
                "YH-P-055", {"原局七杀": natal("杀")})
            add("印护官", [a], "印", ["正官实际为用", "印护官有效"], "YH-P-055")
            add("杀临官用", [a], "杀", ["原官为用", "杀旺及官化鬼条件"],
                "YH-P-055", {"原局七杀": natal("杀")})
            add("伤官临官用", [a], "伤官", ["原官为用", "伤官得地", "印制伤是否有效"],
                "YH-P-055", {"原局印": natal("印"),
                              "同阶段印线索": [{"阶段": s["阶段"], "载体": [
                                  dict(p) for p in s["载体"] if p["十神"] in GROUPS["印"]]} for s in sources]})
        elif group == "财":
            add("比劫临财用", [a], "比劫", ["财实际为用", "分夺是否有效"], "YH-P-054")
            if not (natal("官") or natal("杀")):
                add("财用逢官", [a], "官", ["财独旺", "原财为用", "官禄旺"],
                    "YH-P-055", {"全藏口径无官杀": True})
        elif group == "印":
            add("财临印用", [a], "财", ["印实际为用", "财破印及救应是否有效"], "YH-P-054")
        elif group == "食神":
            add("偏印临食用", [a], "偏印", ["食神实际为用", "偏印夺食是否有效"],
                "YH-P-054/024")

        if group == "食神":
            add("食神用逢劫财乡", [a], "劫财",
                ["食神实际为用", "劫财乡的实际资格", "扶身与分财分别核实"],
                "YH-P-068", {"原局财载体": natal("财")})

    if natal("杀"):
        # Existing 印、阳刃、合杀 may also participate; no 食伤 does not prove no 制.
        pure = not natal("官")
        baseline = {"全藏口径纯杀": pure, "原局食伤": natal("食伤"),
                    "原局印": natal("印"), "阳刃线索": chart.get("yang_ren", {}).get("hits", [])}
        if pure:
            add("纯杀待制", natal("杀"), "食伤",
                ["身杀俱旺", "原局无有效制伏", "新食伤实际制杀且不过度"], "YH-P-054/055", baseline)
            add("财党杀", natal("杀"), "财",
                ["杀实际为用", "财助杀有效", "此前是否已有制伏运"], "YH-P-055", baseline)
    if chart.get("yang_ren", {}).get("hits"):
        add("杀制刃", chart["yang_ren"]["hits"], "杀",
            ["身旺刃比争旺", "财官格神虚浮", "七杀实际制刃"],
            "YH-P-054 中兴", {"阳刃例外": chart["yang_ren"].get("exception")})

    return {"原局月令候选": anchors, "阶段": sources, "变化路径": paths,
            "藏干运透": hidden_reveal.inspect(positions, sources, anchors, dm),
            "岁运身关系": luck_direction.inspect(dm, dayun, year),
            "官杀去留后重见": officer_retention.inspect(positions, sources),
            "时序限制": "大运与流年为当前并见层，不是前后两运；缺少前运及效力证据，不判形成、破坏或恢复",
            "说明": "新增来源指岁运载体，非必然原局没有；各路径仅条件线索，不作现实吉凶预测"}
