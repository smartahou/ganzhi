"""R47 跨轮对照。只复算合杀目标与制伏程度，不修改历史预测。

python -B -m yuanhai.tools.r47_compare
"""
import json
from collections import Counter
from pathlib import Path

if __name__ == "__main__" and not __package__:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from yuanhai.engine import experimental_r13 as r13, experimental_r45 as r45
from yuanhai.engine import experimental_r46 as r46, experimental_r47 as r47, experimental_r47b as r47b
from yuanhai.tools import r13f_audit, r46_audit
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT = Path(__file__).resolve().parents[1]
MONTH = ["丙午", "丙申", "甲寅", "丁卯"]


def _read(path):
    return json.loads((ROOT / path).read_text(encoding="utf8"))


def _degrees(p):
    c, g, _, worlds = r13f_audit.predict(p)
    return {m: r13.killer_degree(c, g, worlds[m]) for m in ("H11", "H13")}


def _s8(record):
    p = record["四柱"]
    stage = record["预测"]["各阶段"][0]
    if p != ["丁巳", "丁未", "辛巳", "壬辰"] or stage != r47.assess(p)["各阶段"][0]:
        raise ValueError("S8 输入或封存预测变化")
    _, graph, _, _ = r13f_audit.predict(p)
    js = r13.combination_worlds(graph)
    group = r13.group_killer_remedy(graph, None, js)["逐组"]["透干七杀"]
    cap = r47b.capacity(stage)["双透"]
    old = r45.assess(p)["分层"][0]
    if sorted(old["合杀"]) != sorted(stage["首选合"]["双透"]) or group["范围边数"] != 2:
        raise ValueError("两透丁位置未对齐")
    pairs = {}
    for m, world in js.items():
        # J1 接受全边，不以该图的一对一最大匹配数作为约束。
        joint = (world["有效合杀数"] if m == "J1" else world["最大配对数"])
        pairs[m] = {"确定边": world["有效合杀数"], "逐边未决": world["未决合杀数"],
                    "至少一丁被合": group["模型"][m]["组配对"],
                    "可同时配对数": joint, "同时合两透丁强读": "相容" if joint >= 2 else "冲突"}
    return {
        "四柱": p, "节号": record["来源节号"], "读法": "一壬合二丁为制",
        "R13合杀": pairs, "R13比例": {m: d["模型"] for m, d in _degrees(p).items()},
        "R45合杀": old["合杀"], "R45遍制目标": old["杀"],
        "R45分配": {k: {f: old[k][f] for f in ("制源", "分配")} for k in r45.READINGS},
        "R47双透单源容量下限": cap["全覆盖最低单源上限"],
        "R47合克同对": cap["同对兼克"],
        "限制": "J2、J3只保证至少合一丁，互斥假设不容两对同时成立。"
              "R45合杀两边仅为候选，遍制另含未中丁；R13比例也不回答壬能否兼合两透丁。"
              "合克同对不能拆成两个来源。兼合不推出合去、化气或全局制伏得宜。",
    }


def _score(v, over):
    if v in ("欠定", "不适用"):
        return "欠定"
    ok = v in ("太过", "过制候选") if over else v in ("有制但不足", "无有效制伏", "不敌月杀候选")
    return "方向相容" if ok else "冲突"


def _degree_case(p, over):
    if not calendar_consistent(p):
        raise ValueError("制杀程度对照须先核干支")
    original = r45.assess(p)
    old = original["分层"][0]
    group = r46.assess(p)["三合"]["火"]
    stage = r47.assess(p)["各阶段"][0]
    trial = stage["原局制伏"]
    if stage["偏官"] != ["月本气庚"] or len(trial["明制"]) != 3:
        raise ValueError("明制或月杀条件变化")
    degrees = {}
    for m, d in _degrees(p).items():
        grid = Counter()
        for (lo, hi), (_, _, _, a, b) in zip(d["Q3逐参数区间"], r13.DEGREE_GRID):
            x, y = r13.degree_bin(lo, a, b), r13.degree_bin(hi, a, b)
            grid[x if x == y else "跨档"] += 1
        degrees[m] = {"模型": d["模型"], "评价": {k: _score(v, over) for k, v in d["模型"].items()},
                      "制源": d["确定制神数"], "生杀源范围": [d["确定生杀源数"], d["可能生杀源数"]],
                      "Q3范围": d["Q3比例区间"], "逐参数": dict(grid)}
    old_marks = {k: old[k]["多明制会局过制候选"] for k in r45.READINGS}
    return {
        "四柱": list(p), "G17": original["原局G17"], "杀": stage["偏官"], "明制": trial["明制"],
        "R13": degrees, "R45过制候选": old_marks,
        "R45评价": {k: _score("过制候选" if v else "欠定", over) for k, v in old_marks.items()},
        "R46火局条件": r46_audit._tests(group), "缺支": group["缺支"], "受冲支": group["受冲支"],
        "R47试判": trial["试判"], "R47评价": _score(trial["试判"], over),
    }


def _bound(pa, pb):
    # 两例均申月甲日独庚。锚点指明干或本气，次藏统一乘 h。壬印不在分子内。
    for p, expected in ((pa, (4, 2)), (pb, (4, 1))):
        _, g, _, _ = r13f_audit.predict(p)
        controls = [n for n in g["载体"] if n["十神"] in ("食神", "伤官")]
        main = sum(map(r13.anchor, controls))
        if (main, len(controls) - main) != expected:
            raise ValueError("比例式的制源发生变化")
    da, db = _degrees(pa), _degrees(pb)
    for m in da:
        for i, (h, s, f, lower, upper) in enumerate(r13.DEGREE_GRID):
            a = (4 + 2 * h) / (s + f * (1 + 3 * h))
            b = (4 + h) / s
            if (da[m]["Q3逐参数区间"][i] != [a, a if m == "H11" else (4 + 2 * h) / s]
                    or db[m]["Q3逐参数区间"][i] != [b, b] or upper < 2 * lower):
                raise ValueError("需重审旧比例式或阈值")
    return {
        "每世界参数组": len(r13.DEGREE_GRID), "最小阈值倍数": min(hi / lo for _, _, _, lo, hi in r13.DEGREE_GRID),
        "推导": "设次藏权h≥0、月令权s>0、生杀权f≥0。两例均有三枚透干和一枚本气食伤。"
              "R11U-05另有两枚次藏，生杀源只会增大分母，比例≤(4+2h)/s。"
              "R47-02另有一枚次藏，无接入的生杀源，比例=(4+h)/s。前后比值≤(4+2h)/(4+h)<2。"
              "若同一阈值要求前者高于上界而后者低于下界，比值必须大于上界/下界，旧设定该比至少2。",
        "限制": "仅反驳两例共用R13接入、权重与上述阈值比例的解释。依赖评注两句确实可对读为整体制伏过与不及。",
    }


def _panel(cases):
    charts = {tuple(v["四柱"]) for v in _read("docs/r24_results.json")["窗口"]}
    labels, multiple = Counter(), 0
    for p in sorted(charts):
        stage = r47.assess(p)["各阶段"][0]
        labels[stage["原局制伏"]["试判"]] += 1
        multiple += int(r47b.capacity(stage)["双透"]["全覆盖最低单源上限"] > 1)
    return {"去重盘数": len(charts), "试判分布": dict(labels), "双透一对一不足": multiple,
            "原局同盘": {k: tuple(v) in charts for k, v in cases.items()}}


def run():
    frozen, = (r for r in _read("docs/r47_frozen.json")["封存"] if r["序"] == 8)
    old, = (r for r in _read("kb/supplemental/effect_challenge_r11u.json")["cases"] if r["id"] == "R11U-05")
    first = old["pillars"]
    return {
        "S8": _s8(frozen),
        "程度": {"R11U-05": {"引文": old["anchor"], "校读": old["note"], **_degree_case(first, True)},
               "R47-02": {"引文": "丙丁虽多，不敌月令之煞", **_degree_case(MONTH, False)}},
        "阈值反证": _bound(first, MONTH),
        "旧盘": _panel({"S8": frozen["四柱"], "R11U-05": first, "R47-02": MONTH}),
        "口径": "S8只复核双透兼合。R11U-05为已见评注，七然字待校。R47-02按本轮所给节文，未列入S8所在封存表。"
              "不敌仅看不足方向，不推出某条边已生效。R45不触发只计欠定，R46只比较局名入口。"
              "两例均寅申冲，能区别两盘的火局条件为三支齐。相容不构成独立有效性验证。",
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
