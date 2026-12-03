# -*- coding: utf-8 -*-
"""
生成 research.html：历史干支实验室 · 研究工作台

只读现有仓库数据，不修改主库、不重算实证结论：
  - codex-research/术数学核心理论知识库.json   （结构/规则/案例/数学抽象/假说）
  - codex-research/象数动力复算.json           （十二消息、最短路径、五六步叠加、延迟校正）
  - codex-research/象数与运气状态复核.json      （六十四卦一格、六十甲子五运六气）
  - codex-research/yb01/yb02/fy01 数据          （前瞻登记与历史校准）
  - research/ 下的正式统计、假说检验、案例簿    （实证结果）

运行: python tools/build_research.py
输出: research.html（单文件，可双击打开）
"""

import datetime
import hashlib
import json
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from three_dim import load as load_three  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research.html")


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


# 通行本六十四卦名。仅用于界面显示，不参与任何统计或结论；
# 构建时会与仓库内已有卦名逐条核对，不一致即报错。
GUA_NAMES = {
    "111111": "乾", "000000": "坤", "100010": "屯", "010001": "蒙",
    "111010": "需", "010111": "訟", "010000": "師", "000010": "比",
    "111011": "小畜", "110111": "履", "111000": "泰", "000111": "否",
    "101111": "同人", "111101": "大有", "001000": "謙", "000100": "豫",
    "100110": "隨", "011001": "蠱", "110000": "臨", "000011": "觀",
    "100101": "噬嗑", "101001": "賁", "000001": "剝", "100000": "復",
    "100111": "無妄", "111001": "大畜", "100001": "頤", "011110": "大過",
    "010010": "坎", "101101": "離", "001110": "咸", "011100": "恆",
    "001111": "遯", "111100": "大壯", "000101": "晉", "101000": "明夷",
    "101011": "家人", "110101": "睽", "001010": "蹇", "010100": "解",
    "110001": "損", "100011": "益", "111110": "夬", "011111": "姤",
    "000110": "萃", "011000": "升", "010110": "困", "011010": "井",
    "101110": "革", "011101": "鼎", "100100": "震", "001001": "艮",
    "001011": "漸", "110100": "歸妹", "101100": "豐", "001101": "旅",
    "011011": "巽", "110110": "兌", "010011": "渙", "110010": "節",
    "110011": "中孚", "001100": "小過", "101010": "既濟", "010101": "未濟",
}

# 六气主气固定次序（R29：主气从木起，不随司天换）
MAIN_QI = ["厥陰風木", "少陰君火", "少陽相火", "太陰濕土", "陽明燥金", "太陽寒水"]

# 十二消息月建（R26：子复起，逐月自初向上增阳至巳乾，再增阴至亥坤）
MESSAGE_BRANCHES = list("子丑寅卯辰巳午未申酉戌亥")

# 候选理论 v0.1 的六种规则表读取口径。名称只作界面标签，
# 具体输入与计算见 64-术数学候选理论v0.1.md 与 候选理论v0.1复算.json。
CAND_SCHEMES = [
    {"key": "desk", "label": "年干 + 司天", "hint": "同盘键：只看年干与司天"},
    {"key": "desk_plus_suihui", "label": "同盘键 + 岁会", "hint": "再看岁会有无"},
    {"key": "suihui_only", "label": "仅岁会", "hint": "只看岁会有无"},
    {"key": "five_mark_set", "label": "五类岁标集合", "hint": "天符 / 岁会 / 太乙天符 / 同天符 / 同岁会"},
    {"key": "quarter_day_phase_only", "label": "交刻相位", "hint": "四年交刻的相位（4 组）"},
    {"key": "desk_plus_quarter_day_phase", "label": "同盘键 + 交刻", "hint": "同盘键加交刻相位"},
]

# 作用范围案例：只摘录原典或复核案例已有的层次与输出，不新增学术判断。
SCOPES = [
    {
        "id": "TY42",
        "label": "太乙四十二局",
        "summary": "全方许大举，但主大直囚、乘囚；原文只给委办许可。",
        "layers": [
            {"name": "全方", "status": "允许大举", "tone": "allow",
             "note": "卷中方计允许大举。"},
            {"name": "原将", "status": "仅运筹遣将", "tone": "limited",
             "note": "主大直囚、乘囚；未许本人亲任。"},
            {"name": "委办 / 策应", "status": "委办他将", "tone": "limited",
             "note": "原文仅给委办许可，未复得一位具名、已行动的受命者。"},
        ],
        "auto_invalid": "把“全方允许大举”直接当作“原将可亲任”",
        "lesson": "集体可执行 ∃i 不推出指定原将合格，也不推出人人合格；大举、委办、亲任须分开。",
        "refs": [
            {"label": "64-术数学候选理论v0.1.md", "href": "codex-research/64-术数学候选理论v0.1.md"},
            {"label": "知识库 K21", "href": "#node-K21"},
            {"label": "35-旺衰制化与救应的适用边界.md", "href": "codex-research/35-旺衰制化与救应的适用边界.md"},
        ],
    },
    {
        "id": "TY19",
        "label": "太乙十九局",
        "summary": "不许方级大举，但仍可许主参有限策应。",
        "layers": [
            {"name": "全方", "status": "不许大举", "tone": "deny",
             "note": "方级行动被否定。"},
            {"name": "原将", "status": "未明", "tone": "unknown",
             "note": "原将是否亲任未由该条直接给出。"},
            {"name": "主参 / 策应", "status": "有限策应", "tone": "limited",
             "note": "十九局反向说明：不许方级大举仍可许主参有限策应。"},
        ],
        "auto_invalid": "把“全方不许大举”自动下传为“所有层级一律禁止”",
        "lesson": "高层否定不自动等于各层禁止；有限动作、执行者与阶段须另判。",
        "refs": [
            {"label": "64-术数学候选理论v0.1.md", "href": "codex-research/64-术数学候选理论v0.1.md"},
            {"label": "知识库 K04", "href": "#node-K04"},
        ],
    },
    {
        "id": "TY39",
        "label": "太乙三十九局",
        "summary": "明示发，但乘囚气；原断只许陈兵拒敌、禁远出。",
        "layers": [
            {"name": "发 / 气", "status": "明示发，乘囚气", "tone": "limited",
             "note": "“发”不等同于无限行动许可。"},
            {"name": "原将", "status": "无远出亲任许可", "tone": "deny",
             "note": "只许陈兵拒敌，禁远出。"},
            {"name": "策应", "status": "未许", "tone": "unknown",
             "note": "该条未给策应许可。"},
        ],
        "auto_invalid": "把“明示发”直接读成“可亲任远出”",
        "lesson": "发、规模、执行者是不同输出；K21 将此列为狭义强式的明确反例。",
        "refs": [
            {"label": "知识库 K21", "href": "#node-K21"},
            {"label": "E-GT02 研究检验", "href": "#hyp-E-GT02"},
        ],
    },
    {
        "id": "XJ",
        "label": "协纪铺注",
        "summary": "宜、忌都可撤，专忌仍留；开市与立券交易可连带处理。",
        "layers": [
            {"name": "日课整体", "status": "宜 / 忌俱撤", "tone": "allow",
             "note": "原书明示某些事项可以连带处理。"},
            {"name": "专忌事项", "status": "仍忌", "tone": "deny",
             "note": "撤忌不等于宜；专忌保留。"},
            {"name": "关联事项", "status": "可连带", "tone": "limited",
             "note": "如开市与立券交易；跨事项传递须原文明示。"},
        ],
        "auto_invalid": "把“撤忌”直接读成“宜”或“全部无忌”",
        "lesson": "宜、忌、专忌与未刊注是不同状态；跨事项传递另需明文条件。",
        "refs": [
            {"label": "64-术数学候选理论v0.1.md", "href": "codex-research/64-术数学候选理论v0.1.md"},
            {"label": "16-协纪宜忌与条件冲突.md", "href": "codex-research/16-协纪宜忌与条件冲突.md"},
            {"label": "知识库 K07", "href": "#node-K07"},
        ],
    },
    {
        "id": "LR",
        "label": "六壬迍福",
        "summary": "中传克末，末巳获救后生初未；书仍保留先忧。",
        "layers": [
            {"name": "初传", "status": "先忧", "tone": "limited",
             "note": "书保留先忧的判断。"},
            {"name": "中传", "status": "克末", "tone": "deny",
             "note": "中传子克末巳。"},
            {"name": "末传", "status": "获救后生初", "tone": "allow",
             "note": "末巳获救后生初未；救援与阶段分别记录。"},
        ],
        "auto_invalid": "把“末传获救”直接读成“先忧不存在”",
        "lesson": "作用指向与阶段条件分开；后续救应不抹去先前判断。",
        "refs": [
            {"label": "44-有限救应与前瞻检验.md", "href": "codex-research/44-有限救应与前瞻检验.md"},
            {"label": "知识库 K22", "href": "#node-K22"},
        ],
    },
]

LAYERS = [
    {
        "key": "classic",
        "tag": "古代学说",
        "title": "原典规则",
        "desc": "有明确原文入口、输入与适用条件的术数规则。只陈述古说及其版本边界，不把它们当作已验证的因果。",
        "count_key": "rules",
    },
    {
        "key": "math",
        "tag": "数学证明",
        "title": "形式复算",
        "desc": "在明示假定下可重复计算的结论。数学反例只否定模型内的全称命题，不转作历史或自然的实测。",
        "count_key": "math",
    },
    {
        "key": "hypothesis",
        "tag": "实验假说",
        "title": "待验命题",
        "desc": "已写明比较范围、输出与反证条件的命题。未执行或未确立之前，不称“已证明”“已证伪”。",
        "count_key": "hyps",
    },
    {
        "key": "empirical",
        "tag": "经验研究结果",
        "title": "样本与效应",
        "desc": "来自历史样本或现代观测的结果。样本量、效应量、置信区间、覆盖率与反例必须同时列出。",
        "count_key": "empirical",
    },
]


def pct(x, digits=1):
    return None if x is None else round(x * 100, digits)


def build_core():
    kb = load("codex-research/术数学核心理论知识库.json")
    dyn = load("codex-research/象数动力复算.json")
    state = load("codex-research/象数与运气状态复核.json")

    structures = kb["共同结构"]
    notes = kb["共同结构续证"]
    rules = kb["原典规则"]
    cases = kb["复核案例"]
    math_abs = kb["数学抽象"]
    kb_hyps = kb["待验假说"]

    rule_ids = {r["编号"] for r in rules}
    case_ids = {c["编号"] for c in cases}
    kt_ids = {s["编号"] for s in structures}
    assert len(rule_ids) == len(rules), "原典规则编号重复"
    assert len(case_ids) == len(cases), "复核案例编号重复"

    for s in structures:
        for rid in s.get("规则", []):
            assert rid in rule_ids, "结构 %s 引用未知规则 %s" % (s["编号"], rid)
        for kid in s.get("案例", []):
            assert kid in case_ids, "结构 %s 引用未知案例 %s" % (s["编号"], kid)
    for n in notes:
        assert n["结构"] in kt_ids, "续证引用未知结构 %s" % n["结构"]
        for rid in n.get("规则", []):
            assert rid in rule_ids, "续证引用未知规则 %s" % rid
        for kid in n.get("案例", []):
            assert kid in case_ids, "续证引用未知案例 %s" % kid
    for c in cases:
        for rid in c.get("依据", []):
            assert rid in rule_ids, "案例 %s 引用未知规则 %s" % (c["编号"], rid)
    for m in math_abs:
        for kid in m.get("已复算", []):
            # K 开头的是案例编号，必须存在；M22/M23 另用“共同代数结构”
            # “deepseek_verify”等外部复核标签，不是案例，不参与此断言。
            if str(kid).startswith("K"):
                assert kid in case_ids, "数学抽象 %s 引用未知案例 %s" % (m["编号"], kid)
    for h in kb_hyps:
        for kid in h.get("阶段证据", []) + h.get("依据", []):
            # 同 M22/M23：K 开头才按案例编号校验；其余为外部证据/待办标签。
            if str(kid).startswith("K"):
                assert kid in case_ids, "假说 %s 引用未知案例 %s" % (h["编号"], kid)

    # 卦名与仓库内已有名称核对
    rows = state["gua"]["rows"]
    assert len(rows) == 64, "六十四卦表应有 64 行"
    assert len({r["lines"] for r in rows}) == 64, "六十四卦爻画重复"
    for r in rows:
        assert r["lines"] in GUA_NAMES, "未知爻画 %s" % r["lines"]
        assert r["yang_count"] == r["lines"].count("1"), "阳数不一致 %s" % r["lines"]
        if r.get("name"):
            assert r["name"] == GUA_NAMES[r["lines"]], "卦名不一致 %s: %s" % (
                r["lines"], r["name"])
    for phase in dyn["messages"]["orbit"]:
        assert GUA_NAMES[phase["bits"]] == phase["gua"], "消息卦名不一致 %s" % phase["gua"]
        assert phase["yang"] == phase["bits"].count("1")

    # 五运六气 60 年
    yunqi = state["yunqi"]
    yrows = yunqi["rows"]
    assert len(yrows) == 60, "五运六气表应有 60 年"
    assert [r["index_from_jiazi"] for r in yrows] == list(range(60))
    assert len({r["year"] for r in yrows}) == 60
    for r in yrows:
        assert len(r["guest_steps"]) == 6
        assert r["annual_movement"] in "木火土金水"
        assert r["excess_or_deficiency"] in ("太過", "不及")

    # 最短路径：复核仓库给出的临→小过 4 条路径
    routes = enumerate_routes("110000", "001100")
    assert len(routes) == 4, "临→小过最短路径应为 4 条"
    repo_routes = {r["intermediate"] for r in dyn["minimal_routes"]["routes"]}
    assert {p[1] for p in routes} == repo_routes, "最短路径中间态与仓库不一致"
    assert total_route_count(2) == 4

    # 延迟校正：复核 K58 的三组预设
    for a, key in ((0.5, "1/2"), (1.0, "1"), (1.25, "5/4")):
        computed = [format_frac(x) for x in delay_series(a, 13)]
        assert computed == dyn["delay_synthetic"]["gain_series"][key], \
            "延迟校正序列不一致 a=%s" % key

    return {
        "updated_at": kb.get("更新日期", ""),
        "structures": structures,
        "structure_notes": notes,
        "rules": rules,
        "cases": cases,
        "math": math_abs,
        "kb_hypotheses": kb_hyps,
        "evidence_types": kb["证据类型"],
        "notes_index": kb["笔记"],
        "messages": dyn["messages"],
        "minimal_routes": dyn["minimal_routes"],
        "equal_year_5x6": dyn["equal_year_5x6"],
        "delay_synthetic": dyn["delay_synthetic"],
        "gua_rows": [dict(r, name=GUA_NAMES[r["lines"]]) for r in rows],
        "yunqi": {
            "anchor": yunqi["anchor"],
            "rule": yunqi["rule"],
            "mark_counts": yunqi["mark_counts"],
            "year_union_count": yunqi["year_union_count"],
            "pairs_split_by_suihui": yunqi["pairs_split_by_suihui"],
            "base_groups": yunqi["base_groups"],
            "after_suihui": yunqi["after_suihui"],
            "after_phase": yunqi["after_phase"],
            "rows": yrows,
        },
        "main_qi": MAIN_QI,
        "message_branches": MESSAGE_BRANCHES,
    }


def format_frac(x):
    from fractions import Fraction
    f = Fraction(x).limit_denominator(4096)
    return str(f.numerator) if f.denominator == 1 else "%d/%d" % (f.numerator, f.denominator)


def delay_series(a, n):
    """K58：e_t = e_{t-1} - a e_{t-2}，e0=e1=1。"""
    out = [1.0, 1.0]
    for _ in range(2, n):
        out.append(out[-1] - a * out[-2])
    return out


def enumerate_routes(start, goal, limit=48):
    """一次交换一阴一阳；返回所有最短路径（中间态序列，含起点与终点）。"""
    assert len(start) == len(goal) == 6
    if start.count("1") != goal.count("1"):
        return []
    surplus = [i for i in range(6) if start[i] == "1" and goal[i] == "0"]
    deficit = [i for i in range(6) if start[i] == "0" and goal[i] == "1"]
    m = len(surplus)
    if m == 0:
        return [[start]]
    assert m == len(deficit)
    routes = []

    def rec2(cur, used_s, used_d, mids):
        if len(routes) >= limit:
            return
        if len(mids) == m:
            # 第 m 次交换后的状态即 goal，不再重复附加
            routes.append([start] + mids[:-1] + [goal])
            return
        for si, s in enumerate(surplus):
            if si in used_s:
                continue
            for di, d in enumerate(deficit):
                if di in used_d:
                    continue
                arr = list(cur)
                arr[s], arr[d] = "0", "1"
                rec2("".join(arr), used_s | {si}, used_d | {di}, mids + ["".join(arr)])

    rec2(start, set(), set(), [])
    return routes


def total_route_count(m):
    return math.factorial(m) ** 2 if m >= 0 else 0


def build_meta():
    meta = load("events.sample.json")["meta"]
    return {
        "title": meta["title"],
        "version": meta["version"],
        "generated_at": meta["generated_at"],
        "time_range": meta["time_range"],
        "counts": meta["counts"],
        "conventions": {
            k: meta["conventions"][k]
            for k in ("calendar", "precision", "ganzhi_year", "ganzhi_month",
                      "ganzhi_day", "evaluation", "strict_stats")
            if k in meta["conventions"]
        },
    }


def build_deduction(core):
    yb02 = load("codex-research/yb02_calendar_2030_2037.json")
    seasons = {"DJF": 0, "MAM": 0, "JJA": 0, "SON": 0}
    for ev in yb02["events"]:
        seasons[ev["season"]] += 1
    return {
        "messages": core["messages"],
        "message_branches": core["message_branches"],
        "gua_rows": core["gua_rows"],
        "minimal_routes": core["minimal_routes"],
        "equal_year_5x6": core["equal_year_5x6"],
        "delay_synthetic": core["delay_synthetic"],
        "yunqi": core["yunqi"],
        "main_qi": core["main_qi"],
        "yb02_seasons": seasons,
        "route_total_by_m": {str(m): total_route_count(m) for m in range(0, 7)},
    }


def build_nayin():
    """纳支合冲的轻量数据：64 盘、六支、整盘类别与两支关系。"""
    raw = load("codex-research/纳支合冲复算.json")
    cols = raw["全盘列"]
    ix = {k: i for i, k in enumerate(cols)}
    hexes = []
    for r in raw["全盘"]:
        hexes.append({
            "name": r[ix["卦"]],
            "bits": r[ix["卦画"]],
            "lower": r[ix["下卦"]],
            "upper": r[ix["上卦"]],
            "nayin": r[ix["纳支"]],
            "palace": r[ix["宫"]],
            "generation": r[ix["世次"]],
            "shi": r[ix["世爻"]],
            "ying": r[ix["应爻"]],
            "whole": r[ix["整卦合冲"]],
            "yang": r[ix["阳爻数"]],
        })
    assert len(hexes) == 64, "纳支全盘应为 64 卦"
    assert len({h["name"] for h in hexes}) == 64, "纳支卦名重复"
    assert len({h["bits"] for h in hexes}) == 64, "纳支卦画重复"
    for h in hexes:
        assert len(h["bits"]) == 6 and len(h["nayin"]) == 6
        assert h["whole"] in ("六冲", "六合", "其余")
    by_bits = {h["bits"]: h for h in hexes}

    he_pairs = [["子", "丑"], ["寅", "亥"], ["卯", "戌"], ["辰", "酉"], ["巳", "申"], ["午", "未"]]
    chong_pairs = [["子", "午"], ["丑", "未"], ["寅", "申"], ["卯", "酉"], ["辰", "戌"], ["巳", "亥"]]

    def relation(a, b):
        if [a, b] in he_pairs or [b, a] in he_pairs:
            return "合"
        if [a, b] in chong_pairs or [b, a] in chong_pairs:
            return "冲"
        return "—"

    def flip(bits, moving):
        arr = list(bits)
        for m in moving:
            assert 1 <= m <= 6
            arr[m - 1] = "1" if arr[m - 1] == "0" else "0"
        return "".join(arr)

    cases = []
    for name, moving in (("大壮", [4]), ("乾", [4])):
        h = next(x for x in hexes if x["name"] == name)
        nh = by_bits[flip(h["bits"], moving)]
        a, b = h["nayin"][moving[0] - 1], nh["nayin"][moving[0] - 1]
        cases.append({
            "name": name, "moving": moving, "changed": nh["name"],
            "whole_before": h["whole"], "whole_after": nh["whole"],
            "local": relation(a, b), "branch_before": a, "branch_after": b,
        })
    assert cases[0]["changed"] == "泰" and cases[0]["whole_before"] == "六冲" and cases[0]["whole_after"] == "六合"
    assert cases[1]["changed"] == "小畜" and cases[1]["whole_before"] == "六冲" and cases[1]["whole_after"] == "其余"
    # 大壮四爻午→丑不在合冲表；乾四爻午→未为合。本入口只判合/冲。
    assert cases[0]["local"] == "—" and cases[1]["local"] == "合"

    return {
        "hexagrams": hexes,
        "he_pairs": he_pairs,
        "chong_pairs": chong_pairs,
        "cases": cases,
        "source": "codex-research/纳支合冲复算.json",
        "source_urls": raw.get("原始参照", []),
        "counts": {
            "hexagrams": len(hexes),
            "single_move_pairs": len(raw.get("只动一爻的冲合对", [])),
            "examples": len(raw.get("例证", [])),
        },
        "evidence": {
            "rule": "传统规则：纳支、世应、六冲六合",
            "formal": "形式推导：全盘三对归约、单爻换类、状态区分下界",
            "text": "原书例证：大壮之巽、大壮之泰、乾之小畜等",
            "boundary": "只复原规则与形式关系；不是现实预测，也不是统计检验。",
        },
    }


def build_scope():
    """作用对象与承变：固定一条火克金路径的条件读法（v0.2 第十五节）。

    只复算已冻结的布尔模型 Q = P ∧ ¬D ∧ (¬J ∨ U)、10 条原条实例、
    17 个可达状态与顺序见证；不新增预测，不把原条释读当作独立结果。
    """
    raw = load("codex-research/作用对象与承变复算.json")
    refs = raw["原典"]
    cols = ["id", "system", "ref", "when", "p", "j", "d", "u", "basis", "native"]
    cases = []
    for row in raw["条件实例"]:
        assert len(row) == len(cols), "作用承变条件实例列数不符"
        c = dict(zip(cols, row))
        assert c["ref"] in refs, "未知原典键 %s" % c["ref"]
        for k in ("p", "j", "d", "u", "native"):
            assert c[k] in (0, 1), "条件实例 %s 的 %s 非 0/1" % (c["id"], k)
        cases.append(c)
    assert len(cases) == 10, "作用承变条件实例应为 10 条"
    assert len({c["id"] for c in cases}) == 10, "作用承变条件实例编号重复"

    def current(p, j, d, u):
        return int(bool(p) and not d and (not j or u))

    actions = ("直止", "开护")

    def transition(state, action):
        p, j, d, u, h = state
        d = int(d or action == "直止")
        u = int(u or action == "开护")
        return (p, j, d, u, max(h, current(p, j, d, u)))

    full = sum(current(c["p"], c["j"], c["d"], c["u"]) == c["native"] for c in cases)
    phase_only = sum(c["native"] == 1 for c in cases)
    no_release = sum(current(c["p"], c["j"], c["d"], 0) == c["native"] for c in cases)
    missed = [c["id"] for c in cases if current(c["p"], c["j"], c["d"], 0) != c["native"]]
    expected = raw["预期校验"]
    assert len(cases) == expected["识读条目"]
    assert full == expected["逐条件模型吻合"] == 10, "逐条件模型应 10/10"
    assert phase_only == expected["只看火克金吻合"] == 5, "只看火克金应 5/10"
    assert no_release == expected["省去U吻合"] == 7, "省去 U 应 7/10"
    assert missed == expected["省U失配"] == ["Y2b", "L1b", "L1c"], "省 U 失配项不符"

    def reachable():
        states = {(p, j, 0, 0, current(p, j, 0, 0)) for p in (0, 1) for j in (0, 1)}
        frontier = set(states)
        while frontier:
            frontier = {transition(s, a) for s in frontier for a in actions} - states
            states |= frontier
        return sorted(states)

    def partition(states, observe, refine):
        def group_by(key):
            groups = {}
            for state in states:
                groups.setdefault(key(state), []).append(state)
            return list(groups.values())

        blocks = group_by(observe)
        if not refine:
            return blocks
        while True:
            block_of = {state: i for i, block in enumerate(blocks) for state in block}
            next_blocks = group_by(
                lambda state: (block_of[state],) + tuple(
                    block_of[transition(state, a)] for a in actions))
            if len(next_blocks) == len(blocks):
                return next_blocks
            blocks = next_blocks

    states = reachable()
    sizes = {
        "只问当下": len(partition(states, lambda s: current(*s[:4]), False)),
        "问当下与后继": len(partition(states, lambda s: current(*s[:4]), True)),
        "问当下、后继与曾经": len(partition(states, lambda s: (current(*s[:4]), s[-1]), True)),
    }
    model = raw["有限状态模型"]
    assert len(states) == model["可达编码"] == 17, "作用承变可达状态应为 17"
    assert sizes == model["闭包同余类"], "作用承变闭包类数不符"

    witness = model["顺序见证"]
    initial = tuple(witness["初态"])
    release_first = transition(transition(initial, "开护"), "直止")
    stop_first = transition(transition(initial, "直止"), "开护")
    assert list(release_first) == witness["开护再直止"]
    assert list(stop_first) == witness["直止再开护"]

    # 结构反例：内部纳支整体平移 +6 保留全部六冲/六合名录，但外部月建合失配。
    cast = load("codex-research/纳支合冲复算.json")
    cix = {k: i for i, k in enumerate(cast["全盘列"])}
    branches = cast["地支次序"]

    def whole(nayin, offset):
        idx = [(branches.index(b) + offset) % 12 for b in nayin]
        pairs = list(zip(idx[:3], idx[3:]))
        if all((u - l) % 12 == 6 for l, u in pairs):
            return "六冲"
        if all((u + l) % 12 == 1 for l, u in pairs):
            return "六合"
        return "其余"

    charts = {r[cix["卦"]]: r for r in cast["全盘"]}
    offsets = [k for k in range(12)
               if all(whole(charts[n][cix["纳支"]], k) == charts[n][cix["整卦合冲"]]
                      for n in charts)]
    boundary = raw["结构不足以识别时位的反例"]
    mismatch = boundary["外部合失配"]
    assert offsets == boundary["保持全部卦名录的平移量"] == [0, 6], "纳支平移反例不符"
    kan = charts[mismatch["卦"]]
    kan_shi = kan[cix["纳支"]][kan[cix["世爻"]] - 1]
    shifted = branches[(branches.index(kan_shi) + 6) % 12]
    assert kan_shi == mismatch["原世支"] == "子"
    assert shifted == mismatch["平移后世支"] == "午"
    month = mismatch["月支"]
    assert (branches.index(month) + branches.index(kan_shi)) % 12 == 1
    assert (branches.index(month) + branches.index(shifted)) % 12 != 1

    # 五行候选方向：A 克 B 的唯一中介 I=A+1，唯一反制 R=B+1，且 R−I=2。
    seq = raw["五行生序"]
    assert len(seq) == 5 and len(set(seq)) == 5
    for a in range(5):
        b = (a + 2) % 5
        inter = [i for i in range(5) if (i - a) % 5 == 1 and (b - i) % 5 == 1]
        counter = [i for i in range(5) if (a - i) % 5 == 2]
        assert inter == [(a + 1) % 5]
        assert counter == [(b + 1) % 5]
        assert (counter[0] - inter[0]) % 5 == 2

    # 生克分流：同一施者直克受者，或经一个中介生扶受者（三候选模型）。
    relay = load("codex-research/生克分流复算.json")
    rseq = relay["五行生序"]
    assert rseq == seq, "生克分流的五行次序与作用承变不一致"
    offsets = relay["关系"]
    assert offsets == {"生": 1, "克": 2}
    rel_name = {v: k for k, v in offsets.items()}
    steps = relay["递传两步"]
    assert len(steps) == 4
    for names, endpoint, direct, reverse in steps:
        assert endpoint == sum(offsets[n] for n in names) % 5
        assert direct == rel_name.get(endpoint)
        assert reverse == rel_name.get(-endpoint % 5)
    assert [names for names, _, direct, _ in steps if direct] == ["生生"]

    roles = relay["相对用神"]
    assert roles == {"用神": 0, "元神": 4, "忌神": 3, "仇神": 2, "制忌候选": 1}
    for target in range(5):
        role_phase = {name: (target + rel) % 5 for name, rel in roles.items()}
        yuan, ji, chou = (role_phase[n] for n in ("元神", "忌神", "仇神"))
        assert (target - yuan) % 5 == offsets["生"]
        assert (target - ji) % 5 == offsets["克"]
        assert (yuan - ji) % 5 == offsets["生"]
        assert [x for x in range(5) if (yuan - x) % 5 == offsets["克"]] == [chou]
        assert (ji - role_phase["制忌候选"]) % 5 == offsets["克"]

    branch_phase = dict(zip("子丑寅卯辰巳午未申酉戌亥", "水土木木土火火土金金土水"))
    relay_cases = []
    for case in relay["六爻复原"]:
        before, after = (charts[n] for n in case["卦"])
        changes = [i for i, (a, b) in enumerate(zip(before[cix["卦画"]], after[cix["卦画"]]), 1)
                   if a != b]
        assert changes == case["明动"], "生克分流案例 %s 动爻不符" % case["卦"]
        assert [after[cix["纳支"]][i - 1] for i in changes] == case["明动爻所化"]
        nodes = []
        for index, branch in case["原盘三节点施中受"]:
            assert before[cix["纳支"]][index - 1] == branch
            nodes.append(rseq.index(branch_phase[branch]))
        assert [(y - x) % 5 for x, y in zip(nodes, nodes[1:])] == [1, 1]
        assert (nodes[-1] - nodes[0]) % 5 == 2
        assert case["原典"] in relay["原典"]
        assert len(case["读数"]) >= 1
        relay_cases.append({
            "hex": " → ".join(case["卦"]), "when": case["时位"],
            "moving": case["明动"], "nodes": case["原盘三节点施中受"],
            "changed": case["明动爻所化"], "readings": case["读数"],
            "ref": case["原典"],
        })
    assert len(relay_cases) == 3

    def direct(p, u, v):
        return (p * (1 - u), p * (1 - u * v), p)

    grid = relay["P为1的四格"]
    assert len(grid) == 4
    for u, v, sent, expected in grid:
        assert sent == u * v
        assert list(direct(1, u, v)) == expected
    signatures = [list(x) for x in zip(
        *(direct(1, u, v) for u, v in relay["最低分辨组合"]))]
    assert signatures == relay["按组合的三模型签名"] == [[0, 0], [1, 0], [1, 1]]
    assert len({tuple(s) for s in signatures}) == 3
    for u in (0, 1):
        for v in (0, 1):
            assert len(set(direct(1, u, v))) <= 2
    for p in (0, 1):
        for u in (0, 1):
            for v in (0, 1):
                for z in (0, 1):
                    early, late, _ = direct(p, u, v)
                    assert late - early == p * u * (1 - v)
                    assert max(z, late) - max(z, early) == (1 - z) * p * u * (1 - v)
    counter = relay["连续反制结构"]
    chain = [rseq[(rseq.index(counter["起始被克"]) - 2 * n) % 5] for n in range(1, 7)]
    assert counter["往后反制链"] == chain
    assert len(set(chain[:5])) == 5
    assert relay["模型序"] == ["上游即停", "送达才停", "允许并行"]
    assert relay["模型条件"] == ["D=P且非U", "D=P且非(U且V)", "D=P"]

    return {
        "relay": {
            "sequence": rseq,
            "steps": [{"names": n, "endpoint": e, "direct": d, "reverse": r}
                      for n, e, d, r in steps],
            "roles": roles,
            "cases": relay_cases,
            "grid": [{"u": u, "v": v, "sent": s, "models": e} for u, v, s, e in grid],
            "discriminating": relay["最低分辨组合"],
            "models": relay["模型序"],
            "conditions": relay["模型条件"],
            "aggregate": relay["聚合边界"],
            "counter": counter,
            "source": "codex-research/生克分流复算.json",
        },
        "cases": cases,
        "refs": refs,
        "expected": {
            "total": len(cases), "full": full, "phase_only": phase_only,
            "no_release": no_release, "missed": missed,
        },
        "model": {
            "reachable": len(states), "classes": sizes,
            "initial": list(initial),
            "release_first": list(release_first),
            "stop_first": list(stop_first),
        },
        "boundary": {
            "offsets": offsets, "chart": mismatch["卦"], "month": month,
            "branch": kan_shi, "shifted": shifted,
        },
        "paths": {
            "sequence": seq, "attacker": "火", "target": "金",
            "mediator": "土", "counter": "水",
        },
        "source": "codex-research/作用对象与承变复算.json",
        "source_py": "codex-research/作用对象与承变复算.py",
        "doc": "codex-research/65-术数学候选理论v0.2.md",
    }


def build_triad():
    """三合补位与六旬空位：只读本轮独立枚举结果。"""
    raw = load("research/independent_recheck_20261202.json")
    states = raw["triad_states"]
    xun = raw["triad_xun"]
    groups = {int(k): v for k, v in states["groups"].items()}
    assert sorted(groups) == [0, 1, 2, 3]
    assert all(len(v) == 3 for v in groups.values())
    assert states["counts_missing_only"] == [1, 4, 12]
    assert states["counts_with_full"] == [2, 13, 16]
    assert xun["triads"] == 24
    assert xun["counts"] == [2, 12, 24]
    assert xun["empty_cells"] == {"none": 72, "one_sky_one_ground": 72}
    pairs = xun["pairs"]
    assert len(pairs) == 12
    for p in pairs:
        assert len(p["a"]) == 3 and len(p["b"]) == 3
        assert len(p["pattern"]) == 6
        assert p["a_group"] != p["b_group"]
    assert len(xun["strict_triads"]) == 24
    names = {0: "水", 1: "金", 2: "火", 3: "木"}
    return {
        "groups": [{"r": r, "name": names[r], "branches": v}
                   for r, v in sorted(groups.items())],
        "pairs": pairs,
        "strict_triads": xun["strict_triads"],
        "counts": {
            "missing_only": states["counts_missing_only"],
            "with_full": states["counts_with_full"],
            "xun": xun["counts"],
        },
        "empty": xun["empty_cells"],
        "source": "research/independent_recheck_20261202.json",
        "doc": "research/DeepSeek独立复算_20261202.md",
    }


def build_zhihua():
    """制化推演：五行生克、旺衰、动静、中介与条件的逐步判定。"""
    elements = ["木", "火", "土", "金", "水"]
    states = ["旺", "相", "休", "囚", "死"]
    season_master = [("春", "木"), ("夏", "火"), ("六月", "土"),
                     ("秋", "金"), ("冬", "水")]
    seasons = []
    for name, master in season_master:
        m = elements.index(master)
        table = {
            elements[m]: "旺", elements[(m + 1) % 5]: "相",
            elements[(m - 1) % 5]: "休", elements[(m - 2) % 5]: "囚",
            elements[(m + 2) % 5]: "死",
        }
        assert set(table.values()) == set(states)
        seasons.append({"name": name, "master": master, "states": table})
    for e in elements:
        assert len({s["states"][e] for s in seasons}) == 5
    return {
        "elements": elements,
        "states": states,
        "seasons": seasons,
        "source": "《五行大义》论四时休王；生克索引为形式整理",
    }


def build_foundations():
    d = load("research/foundations_20261203.json")
    assert d["z10_z12"]["parity_subgroup"] == 60
    assert d["z10_z12"]["crt_5x12_bijective"] is True
    assert d["wuxing"]["ke_equals_sheng_squared"] is True
    assert len(d["branch_v4"]["orbits"]) == 3
    assert d["nayin_loss"]["distinct_nayin_tuples"] == 49
    assert d["no_go"]["isomorphic"] is False
    return {
        "z10_z12": d["z10_z12"],
        "wuxing": d["wuxing"],
        "branch_v4": d["branch_v4"],
        "nayin_loss": d["nayin_loss"],
        "no_go": d["no_go"],
        "hexagram_palace": d["hexagram_palace"],
        "source": "research/foundations_20261203.json",
        "report": "research/共同代数结构与作用权限_20261203.md",
    }


def build_cross_system():
    """干支多重属性：只读跨体系映射底稿；界面不做吉凶判断。"""
    d = load("research/cross_system_20261203.json")
    assert len(d["jiazi"]) == 60
    assert len(d["checks"]) >= 28
    assert all(c["pass"] for c in d["checks"]), "跨体系底稿存在未通过断言"
    assert len(d["stem"]["wuhe"]) == 5
    assert len(d["nayin"]["uq_table"]) == 30

    rows = []
    for r in d["jiazi"]:
        rows.append({
            "n": r["n"], "gz": r["jiazi"],
            "e": r["e_name"], "p": r["p_name"], "u": r["u_name"],
            "B": r["B_name"], "H": r["H_name"], "He": r["H_e_name"],
            "Q": r["Q_name"], "Qe": r["Qe_name"],
            "Ne": r["Ne_name"], "Nn": r["Nn_name"],
        })
    sources = [{"id": s["id"], "text": s["text"], "section": s.get("section", ""),
                "url": s["url"]} for s in d["meta"]["sources"]]
    return {
        "rows": rows,
        "summary": d["summary"],
        "theorems": [{"id": t["id"], "tag": t["tag"],
                      "statement": t["statement"]} for t in d["theorems"]],
        "wuhe": d["stem"]["wuhe"],
        "wuhudun": d["stem"]["wuhudun"],
        "conversion": d["conversion"]["examples"],
        "sources": sources,
        "report": "research/跨体系映射与信息保留_20261203.md",
        "source_manifest": "research/sources/原典资料清单_20261203.json",
    }


def build_yunqi_dynamic():
    """五运六气动态：只读本轮底稿；界面只展示规则与结构，不预测。"""
    d = load("research/yunqi_dynamic_20261203.json")
    assert len(d["annual"]) == 60
    assert len(d["checks"]) >= 20
    assert all(c["pass"] for c in d["checks"]), "运气底稿存在未通过断言"
    assert len(d["traditional"]["years"]) >= 5
    assert len(d["theorems"]) >= 10

    years = []
    for y in d["traditional"]["years"]:
        segs = []
        for s in y["segments"]:
            if s.get("pre"):
                continue
            segs.append({
                "i": s["i"], "j": s["j"],
                "yun_step": s["yun_step"], "qi_step": s["qi_step"],
                "start": s["start_date"], "end": s["end_date"],
                "dur": s["dur"], "pre": s.get("pre", False),
                "zhu": s["zhu_yun"], "ke": s["ke_yun"],
                "main": s["main_qi"], "guest": s["guest_qi"],
                "zhu_e": s["zhu_yun_e"], "ke_e": s["ke_yun_e"],
                "main_e": s["main_qi_e"], "guest_e": s["guest_qi_e"],
                "rel_zhu": s["relations"]["主运-主气"],
                "rel_ke": s["relations"]["客运-客气"],
            })
        years.append({
            "year": y["year"], "jiazi": y["jiazi"],
            "u": y["u_name"], "p": y["p_name"], "excess": y["excess"],
            "upper": y["upper"], "lower": y["lower"],
            "alignments": y["alignments"],
            "zhu_yun": y["zhu_yun"], "ke_yun": y["ke_yun"],
            "handoff": y.get("handoff"),
            "segments": segs,
            "summary": y["summary"],
            "relation_counts": y["relation_counts"],
        })
    return {
        "years": years,
        "period": d["period"],
        "suihui": d["suihui"],
        "phase": d["phase"],
        "nayin": d["nayin_compress"],
        "tuhuo": d["tu_huo"],
        "rule_cases": d["rule_cases"],
        "variants": d["variants"],
        "theorems": d["theorems"],
        "sources": [{"id": s["id"], "text": s["text"], "section": s.get("section", ""),
                     "url": s["url"]} for s in d["meta"]["sources"]],
        "stable": d["traditional"]["stable"],
        "conventions": d["traditional"]["conventions"],
        "convention_diff": d["traditional"]["convention_date_diff_1900_2100"],
        "report": "research/五运六气动态结构与周期耦合_20261203.md",
        "source_manifest": "research/sources/运气原典清单_20261203.json",
    }


def build_oracle():
    """原典案例：30 条 v2 自动轨道；答案默认隐藏，v1 结果保留。"""
    ev = load("research/oracle_v2_v2corpus_eval_20261203.json")
    feats = load("research/oracle_v2_v2corpus_features_20261203.json")
    lib = load("research/oracle_cases/原典六爻案例库_v2_20260616.json")
    by_id = {c["id"]: c for c in lib["cases"]}
    fa = {f["id"]: f for f in feats["auto"]}
    cases = []
    for split in ("calib", "holdout"):
        for r in ev["rows"]["auto"][split]:
            c = by_id[r["id"]]
            f = fa[r["id"]]
            src = c.get("source") or {}
            unknown = list(f.get("diagnostics") or [])
            if f.get("sanhe_pending"):
                unknown.append("三合边界")
            if r["id"] in ("ZX-026", "ZX-029"):
                unknown.append("校勘待核")
            if not unknown:
                unknown = ["无"]
            cases.append({
                "id": r["id"], "split": split, "question": r["q"],
                "source": "%s·%s" % (src.get("book", ""), src.get("chapter", "")),
                "yongshen": r.get("target") or "未定位",
                "unknown": "；".join(unknown),
                "input": {"T": f.get("T"), "Y": f.get("Y"),
                          "J": f.get("J"), "R": f.get("R"),
                          "edges": f.get("edges")},
                "models": r["models"], "judge": r["judge"],
                "answer": {"verdict": r["verdict"], "outcome_type": "主断/结果",
                           "text": c.get("原文断", ""), "outcome": c.get("原文结果", "")},
            })
    assert len(cases) == 30
    assert all(set(c["models"]) == {"B0", "B1", "B2", "B3", "B4", "H1"}
               for c in cases)

    def norm(s):
        return {"n": s["n_comparable"], "judged": s["judged"],
                "correct": s["correct"], "wrong": s["wrong"],
                "abstain": s["abstain"],
                "accuracy_judged": s["accuracy_judged"]}

    names = ["B0", "B1", "B2", "B3", "B4", "H1"]
    summary = {m: norm(ev["summary"]["auto"]["calib"][m]) for m in names}
    holdout = {m: norm(ev["summary"]["auto"]["holdout"][m]) for m in names}
    return {
        "cases": cases, "summary": summary, "holdout": holdout,
        "meta": {"n": 30, "calib": 22, "holdout": 8,
                 "version": "v2 corrected corpus",
                 "agreement": ev["meta"]["auto_manual_target_agreement"],
                 "note": "自动轨道只读原始卦象/月日/所问；留出答案已阅，本轮为复现/诊断，非严格盲测。"},
        "source": "research/oracle_v2_v2corpus_eval_20261203.json",
        "input": "research/oracle_cases/原典六爻案例库_留出输入_v2_20260616.json",
        "answer": "research/oracle_cases/原典六爻案例库_v2_20260616.json",
        "report": "research/六爻模型修正与留出诊断_20261203.md",
    }


def rate(label, est, lo, hi, unit="RR", p=None, n=None, source="", note=""):
    return {
        "label": label, "est": est, "lo": lo, "hi": hi,
        "unit": unit, "p": p, "n": n, "source": source, "note": note,
    }


def metric(label, value, note=""):
    return {"label": label, "value": value, "note": note}


def build_stats():
    formal = load("research/formal_research_stats.json")
    census = load("research/E-HJ02咸运普查.json")
    survey = load("research/术数对照统计.json")
    casebook = load("research/术数预判案例簿.json")
    gt01 = load("research/E-GT01完整复核.json")
    hj02 = load("research/E-HJ02咸运实证.json")
    ty03 = load("research/E-TY03双窗宜忌实证.json")
    three = load("research/交Claude三假说实证.json")
    yb01 = load("codex-research/yb01_calendar_2027_2029.json")
    yb02 = load("codex-research/yb02_calendar_2030_2037.json")
    fy01 = load("codex-research/fy01_calibration_1991_2020.json")

    global_q = {
        t["key"]: t["q"]
        for t in formal["families"]["cohort_global_primary_60"]["tests"]
    }
    focal_q = {
        t["key"]: t["q"]
        for t in formal["families"]["focal_randomization_comprehensive"]["tests"]
    }
    cohort_rows = []
    for key in ("ALL", "ELIGIBLE", "VERIFIED", "ORIG300", "NEW703"):
        c = formal["cohorts"][key]
        g = c["global_randomization"]["60"]
        f = c["focal"]["综合"]["丙午丁未"]
        cohort_rows.append({
            "key": key,
            "label": c["label"],
            "n": c["effective_n"],
            "total": c["total_records"],
            "chi2": round(g["observed_chi2"], 2),
            "p": g["p_value"],
            "q": global_q.get(key),
            "focal_ratio": round(f["ratio"], 4),
            "focal_ci": [round(x, 4) for x in f["block_ci"]],
            "focal_p": f["perm_p_60"],
            "focal_q": focal_q.get("%s|综合|丙午丁未" % key),
        })

    strata = []
    for s in formal["stratified"]["strata"]:
        strata.append({
            "group": s["group"], "period": s["period"], "n": s["n"],
            "global_p": s["global_p"], "global_q": s["global_q"],
            "focal_ratio": round(s["focal_ratio"], 3),
            "focal_ci": [round(x, 3) for x in s["focal_ci"]],
            "focal_p": s["focal_p"], "focal_q": s["focal_q"],
        })

    families = []
    for k, v in formal["families"].items():
        families.append({
            "key": k, "desc": v.get("description", ""),
            "m": v.get("m"), "nq": v.get("n_q_lt_0.05"),
        })

    thematic = []
    for key, lib in formal["thematic"]["libraries"].items():
        for target in ("丙午", "丁未", "丙午丁未"):
            t = lib["targets"][target]
            thematic.append({
                "library": lib["name"], "key": key, "target": target,
                "n": lib["n"], "window": lib["window"],
                "events_in": t["events_in"], "years_in": t["years_in"],
                "ratio": round(t["ratio"], 3),
                "ci": [round(x, 3) for x in t["block_ci"]],
                "p": t["perm_p_60"], "q": t["perm_q_family_thematic"],
            })

    sim = []
    for key, label in (("null_uniform", "无关联·均匀"), ("null_clustered", "无关联·时间聚簇"),
                       ("weak", "弱关联（×1.5）"), ("strong", "强关联（×4.0）")):
        row = {"label": label}
        for bl in ("60", "120", "180"):
            row[bl] = formal["simulations"][key][bl]["rejection_rate"]
        sim.append(row)

    forest = []
    focal_all = formal["cohorts"]["ALL"]["focal"]["综合"]["丙午丁未"]
    focal_new = formal["cohorts"]["NEW703"]["focal"]["综合"]["丙午丁未"]
    focal_orig = formal["cohorts"]["ORIG300"]["focal"]["综合"]["丙午丁未"]
    for label, f, note in (
        ("主库·丙午丁未（全部综合）", focal_all, "p=0.3561 · q=0.5017"),
        ("主库·丙午丁未（原始300）", focal_orig, "p=0.2691 · q=0.5017"),
        ("主库·丙午丁未（新增703）", focal_new, "p=0.0525 · q=0.2625"),
    ):
        forest.append({
            "label": label, "est": round(f["ratio"], 4),
            "lo": round(f["block_ci"][0], 4), "hi": round(f["block_ci"][1], 4),
            "note": note, "group": "主库",
        })
    war = formal["thematic"]["libraries"]["war_explicit_841BCE_1911"]["targets"]["丙午丁未"]
    quake = formal["thematic"]["libraries"]["noaa_earthquake_1000_1911"]["targets"]["丙午丁未"]
    forest.append({
        "label": "战争库·丙午丁未", "est": round(war["ratio"], 4),
        "lo": round(war["block_ci"][0], 4), "hi": round(war["block_ci"][1], 4),
        "note": "p=0.4812 · q=0.6427 · n=3702", "group": "专题库",
    })
    forest.append({
        "label": "地震库·丙午丁未", "est": round(quake["ratio"], 4),
        "lo": round(quake["block_ci"][0], 4), "hi": round(quake["block_ci"][1], 4),
        "note": "p=0.5539 · q=0.6427 · n=229", "group": "专题库",
    })
    for label, key, note in (
        ("咸运·日历年全普查", "日历年_全普查", "P=0.40 · n=69"),
        ("咸运·政权-年高置信", "政权年_仅高置信", "P=0.061 · 反保守口径"),
    ):
        r = census["结果"][key]
        forest.append({
            "label": label, "est": r["RR"], "lo": r["RR95CI"][0], "hi": r["RR95CI"][1],
            "note": note, "group": "历史回溯",
        })

    return {
        "formal": {
            "version": formal["meta"]["version"],
            "window": formal["meta"]["window"],
            "n_years": formal["meta"]["n_years"],
            "n_events_total": formal["meta"]["n_events_total"],
            "n_events_effective": formal["meta"]["n_events_effective"],
            "seed": formal["meta"]["seed"],
            "cohorts": cohort_rows,
            "strata": strata,
            "families": families,
            "simulations": sim,
            "method_note": formal["meta"]["method_note"],
            "forest": forest,
        },
        "thematic": thematic,
        "survey": survey,
        "casebook": casebook,
        "gt01": gt01,
        "hj02": {"query": hj02, "census": census},
        "ty03": ty03,
        "three": three,
        "yb01": yb01,
        "yb02": {"calendar": yb02, "seasons": {
            s: sum(1 for e in yb02["events"] if e["season"] == s)
            for s in ("DJF", "MAM", "JJA", "SON")
        }},
        "fy01": fy01,
    }


def power_table():
    from math import erf, sqrt
    z = 1.6448536269514722

    def power(n, delta=0.10, sd=0.49):
        return 0.5 * (1.0 + erf((delta * sqrt(n) / sd - z) / sqrt(2.0)))

    return [{"n": n, "power": round(power(n), 2)} for n in (15, 20, 30, 50, 100, 150, 200)]


def build_hypotheses(stats, core):
    kb_hyps = {h["编号"]: h for h in core["kb_hypotheses"]}
    gt01 = stats["gt01"]
    census = stats["hj02"]["census"]
    hj02q = stats["hj02"]["query"]
    ty03 = stats["ty03"]
    three = stats["three"]
    yb01 = stats["yb01"]
    yb02 = stats["yb02"]["calendar"]
    fy01 = stats["fy01"]

    def kb_base(hid):
        h = kb_hyps[hid]
        return {
            "id": hid,
            "title": short_prop(h.get("命题", hid)),
            "group": "kb",
            "kind": "文本复现" if hid.startswith("E-GT") else (
                "前瞻预注册" if hid in ("E-YB01", "E-YB02") else "文献核验"),
            "status": h.get("状态", ""),
            "status_tag": status_tag(h.get("状态", "")),
            "proposition": h.get("命题", ""),
            "scope": h.get("比较范围", ""),
            "counter": h.get("反证", ""),
            "stage": h.get("阶段证据", []) + h.get("依据", []),
            "metrics": [],
            "bars": [],
            "coverage": [],
            "effects": [],
            "counterexamples": [],
            "limitations": [],
            "refs": [],
            "note": "",
        }

    out = []

    # ---- E-GT01 太乙成局文本复现 ----
    h = kb_base("E-GT01")
    h["title"] = "太乙成局：有限救应模型能否复现原书断语"
    h["status_tag"] = "unsettled"
    h["status"] = "共同可判项有改善，但覆盖明显降低（B 29/64），整体准确率 B 反低于 A；跨书与历史预测待验"
    h["metrics"] = [
        metric("原断行", gt01["N"], "有效原文角色 63/64"),
        metric("A 覆盖", "%d/%d" % (gt01["any"]["A"]["覆盖"], gt01["N"]), "只看旺相"),
        metric("B 覆盖", "%d/%d" % (gt01["any"]["B"]["覆盖"], gt01["N"]),
               "弃判 %d；K16 另记 %d 行本有主动许可" % (
                   gt01["any"]["B"]["弃判"], 13)),
        metric("整体准确 A", "%.1f%%" % (gt01["any"]["A"]["整体准确率(正确/64)"] * 100),
               "any 口径；self 口径 %.1f%%" % (gt01["self"]["A"]["整体准确率(正确/64)"] * 100)),
        metric("整体准确 B", "%.1f%%" % (gt01["any"]["B"]["整体准确率(正确/64)"] * 100),
               "any 口径；self 口径 %.1f%%" % (gt01["self"]["B"]["整体准确率(正确/64)"] * 100)),
    ]
    h["bars"] = [
        {"label": "A · 整体准确率 (any)", "value": gt01["any"]["A"]["整体准确率(正确/64)"],
         "note": "31/64"},
        {"label": "B · 整体准确率 (any)", "value": gt01["any"]["B"]["整体准确率(正确/64)"],
         "note": "26/64；覆盖仅 29/64"},
        {"label": "A · 覆盖准确率", "value": gt01["any"]["A"]["覆盖准确率"], "note": "31/57"},
        {"label": "B · 覆盖准确率", "value": gt01["any"]["B"]["覆盖准确率"],
         "note": "26/29；弃判后子集，不可当整体"},
    ]
    h["coverage"] = [
        {"label": "A 覆盖", "hit": gt01["any"]["A"]["覆盖"], "total": gt01["N"]},
        {"label": "B 覆盖", "hit": gt01["any"]["B"]["覆盖"], "total": gt01["N"]},
    ]
    h["counterexamples"] = [
        "B 错例 30 客大 / 34 主大 / 36 客大：原断均为“本人守而遣人”（委办口径）。",
        "B 在覆盖子集上 26/29=89.7%，但弃判 34 行；整体准确率反低于 A，不能以子集准确率代替整体。",
    ]
    h["limitations"] = [
        "文本复现检验的是“规则能否重现已有断语”，不是现实预测；二者不可互代。",
        "只限《图书集成》卷六九四时计成局 64 行；跨书、跨卷与历史预测未验。",
    ]
    h["refs"] = [
        {"label": "E-GT01完整复核.json", "href": "research/E-GT01完整复核.json"},
        {"label": "E-GT01完整复核.md", "href": "research/E-GT01完整复核.md"},
        {"label": "知识库 K16/K21", "href": "#node-K16"},
    ]
    out.append(h)

    # ---- E-GT02 ----
    k21 = next(c for c in core["cases"] if c["编号"] == "K21")["可核输出"]
    h = kb_base("E-GT02")
    h["title"] = "明示“发”能否识别行动入口"
    h["status_tag"] = "counter"
    h["metrics"] = [
        metric("明示发角色", k21.get("明示发数"), "卷六九五 37–54 局文本段"),
        metric("有主动许可", k21.get("严定义有主动许可"), "严定义"),
        metric("宽防务口径", "16/16", "仅敏感性，不作强式证据"),
        metric("共同样本", k21.get("共同样本发版"),
               "旺相法 %s；发法多正确 %s 条" % (
                   k21.get("共同样本旺相版"),
                   (k21.get("共同样本发版") or 0) - (k21.get("共同样本旺相版") or 0))),
    ]
    h["coverage"] = [{"label": "明示发 → 主动许可",
                      "hit": k21.get("严定义有主动许可"), "total": k21.get("明示发数")}]
    h["counterexamples"] = [
        "39 局客参：明示发、乘囚气，原断只许陈兵拒敌、禁远出——狭义强式的明确反例。",
        "另有 15 条未明示发却许主动动作，说明“发”不是主动许可的必要条件。",
    ]
    h["limitations"] = [
        "狭义强式出现反例；宽义在本段暂未被反驳，但共同可判样本只多正确 2 条。",
        "旺衰对阶段权限的增量仍待独立留出。",
    ]
    h["refs"] = [{"label": "知识库 K21", "href": "#node-K21"},
                 {"label": "E-GT02_LJ01_ZY01留出检验.md",
                  "href": "research/E-GT02_LJ01_ZY01留出检验.md"}]
    out.append(h)

    # ---- E-GT03 ----
    k33 = next(c for c in core["cases"] if c["编号"] == "K33")["可核输出"]
    h = kb_base("E-GT03")
    h["title"] = "全方许大举而大将受制：是否存在亲任许可"
    h["status_tag"] = "noinput"
    h["metrics"] = [
        metric("时局", k33.get("时局数"), "卷六九六 55–72，排除 69"),
        metric("方数", k33.get("方数")),
        metric("严格合取为真", k33.get("严格合取为真"), "无合格输入，不能判通过"),
        metric("不合 / 规模未明", "%s / %s" % (k33.get("不合"), k33.get("规模未明"))),
        metric("宽读限守 / 执行人未明 / 亲任",
               "%s / %s / %s" % (k33.get("宽读限守"), k33.get("宽读执行人未明"), k33.get("宽读亲任"))),
    ]
    h["counterexamples"] = ["严格口径下没有任何一行同时满足“全方许大举 + 本大将居囚/被掩”。"]
    h["limitations"] = [
        "无合格输入不等于命题成立；宽口径只作敏感性。",
        "岁计不外推，卷六九六只作时计文本段。",
    ]
    h["refs"] = [{"label": "知识库 K33", "href": "#node-K33"}]
    out.append(h)

    # ---- E-ZY01（知识库登记 + 研究执行补充）----
    h = kb_base("E-ZY01")
    h["title"] = "灾异定位对象与针对性措施（建始三年）"
    h["status_tag"] = "executed"
    h["status"] = "已执行：可核政策行为成立；具体继嗣后果不可核（知识库原登记为待独立核验）"
    h["metrics"] = [
        metric("主案", "汉成帝建始三年（前29）", "十二月戊申朔日食 + 夜殿震"),
        metric("对照", "文帝二年（前178）/ 昭公七年（前535）"),
        metric("可核政策行为", "责许后、节用、求言、举贤良等", "针对性措施有史可核"),
        metric("具体继嗣后果", "不可核", "许后、赵昭仪、定陶王的时间与对象皆不符"),
    ]
    h["counterexamples"] = [
        "把“许后生男女皆失 / 赵昭仪害皇子 / 绥和立定陶王”归给建始对策不成立：当事者与年代皆不符。",
    ]
    h["limitations"] = [
        "可见结果=行为，不可见=预测；两者分账。",
        "史书编次的事前发言不等于独立事前文书（本簿独立文书=0）。",
    ]
    h["refs"] = [{"label": "E-GT02_LJ01_ZY01留出检验.md",
                  "href": "research/E-GT02_LJ01_ZY01留出检验.md"},
                 {"label": "知识库 K18", "href": "#node-K18"}]
    out.append(h)

    # ---- E-HJ01 ----
    hj = three["E-HJ01"]
    h = {
        "id": "E-HJ01", "group": "research", "kind": "历史回溯",
        "title": "皇极年卦触发是否标出强制中枢更替（960–1023）",
        "status": "无正向证据；960 陈桥逼禅为明确反例；976 存疑，功效低",
        "status_tag": "counter",
        "proposition": "皇极经世年卦落入十二象触发集时，是否对应强制中枢更替。",
        "scope": hj["判定"],
        "counter": "明确强制更替落在非触发年即反驳；争议事件单列，不计入命中。",
        "stage": ["K39", "K42"],
        "metrics": [
            metric("观察窗", "960–1023"),
            metric("触发年", len(hj["触发年"]), "13 个"),
            metric("明确强制 / 争议", "1 / 1", "960 陈桥兵变；976 烛影斧声"),
            metric("命中", 0, "13 个触发年均无强制中枢更替"),
            metric("相位对照", "12/59", "960、976 各自在 59 个平移相位中的可命中数"),
        ],
        "bars": [], "coverage": [{"label": "触发年覆盖", "hit": 13, "total": 64}],
        "effects": [],
        "counterexamples": [
            "960 陈桥兵变（周恭帝逼禅于赵匡胤）：年卦“升”，非触发年——明确反例。",
            "976 太祖之崩：争议事件，年卦非触发，不并入明确命中。",
        ],
        "limitations": [
            "明确事件仅 2 例，功效极低；0 命中在随机相位下约占 69.5%，不能强证伪。",
            "年卦推导涉及圆图值序、剔除四正与注家取法，版本边界须随结论保留。",
        ],
        "refs": [{"label": "交Claude三假说实证.json",
                  "href": "research/交Claude三假说实证.json"},
                 {"label": "太乙综合裁决与年卦相位实证.md",
                  "href": "research/太乙综合裁决与年卦相位实证.md"}],
        "note": "",
    }
    out.append(h)

    # ---- E-TY01 ----
    ty = three["E-TY01"]
    h = {
        "id": "E-TY01", "group": "research", "kind": "历史回溯",
        "title": "太乙十七局是否稳定预测“先起不利”",
        "status": "无一致方向：1 命中、1 反例、1 混合、1 未知",
        "status_tag": "counter",
        "proposition": "同一太乙岁局下，先行动一方的败局是否可被稳定预测。",
        "scope": ty["判定"],
        "counter": "同一局出现相反结局，或主动方达成初始目标，即反驳“先起必不利”。",
        "stage": ["K39"],
        "metrics": [
            metric("触发年", 4, "332 / 404 / 476 / 548"),
            metric("命中 / 反例", "1 / 1", "476 景素败；404 刘裕胜"),
            metric("混合 / 未知", "1 / 1", "548 跨 180/365 窗；332 无符合事件"),
            metric("同局异结局", "Q17", "404 与 476 同为局 17，主动方结局相反"),
        ],
        "bars": [], "coverage": [], "effects": [],
        "counterexamples": [
            "404 刘裕讨桓玄：约 90–120 日逐桓玄、安帝复位，主动方达成目标。",
            "404 与 476 同为 Q17，结局相反；单凭局号不能定向。",
        ],
        "limitations": [
            "4 个触发年、样本极小；548 的结果依赖 180/365 窗口选择。",
            "触发年无事件（332）不能算命中，也不能算落空。",
        ],
        "refs": [{"label": "交Claude三假说实证.json",
                  "href": "research/交Claude三假说实证.json"}],
        "note": "",
    }
    out.append(h)

    # ---- E-HJ02 ----
    res = census["结果"]
    h = {
        "id": "E-HJ02", "group": "research", "kind": "历史回溯",
        "title": "皇极咸运触发与明确强制更替（304–663）",
        "status": "未确立：方向略正、幅度小、区间含 1；排除事后点名年后 RR≈1.0",
        "status_tag": "unsettled",
        "proposition": "咸运逐年触发是否对应明确废、弑、逼禅或武装终止。",
        "scope": "30 个政权、1147 政权-年、80 条明确更替（69 事件年，高置信 54）；72 个触发年。",
        "counter": "主口径率比区间含 1；排除事后点名年后关联消失；相位平移不显著。",
        "stage": ["K39", "K42"],
        "metrics": [
            metric("政权 / 政权-年", "30 / 1147"),
            metric("明确更替 / 事件年", "80 / 69", "高置信 54"),
            metric("触发年", 72, "12 象触发集，实得 72"),
            metric("主口径命中", "%d / %d" % (res["日历年_全普查"]["命中"], res["日历年_全普查"]["事件年"]),
                   "日历年；期望 13.8"),
        ],
        "bars": [], "coverage": [{"label": "触发年占 360 年", "hit": 72, "total": 360}],
        "effects": [
            rate("日历年·全普查", 1.11, 0.67, 1.85, p=0.40, n=69,
                 source="E-HJ02咸运普查.json"),
            rate("日历年·仅高置信", 1.14, 0.64, 2.06, p=0.30, n=54,
                 source="E-HJ02咸运普查.json"),
            rate("日历年·排除事后年", 1.00, 0.58, 1.73, p=0.556, n=66,
                 source="E-HJ02咸运普查.json"),
            rate("政权-年·仅高置信", 1.62, 0.94, 2.80, p=0.061, n=59,
                 source="E-HJ02咸运普查.json",
                 note="同年多政权相关，口径反保守"),
        ],
        "counterexamples": [
            "排除事后点名的 439/528/576/577 后，日历年 RR=1.00 [0.58,1.73]。",
            "上一轮“8 命中 / 超几何 P=0.065”主要来自事件枚举不全；完整普查后不再成立。",
        ],
        "limitations": [
            "主口径为日历年（每年 1 次判定），掩盖同年多政权结构；政权-年口径反保守。",
            "事件据正史人工整理；十六国载记年份、并立归属与“被俘 vs 亡国”有裁量。",
            "不写作“已证伪”：正确表述是方向略正、幅度小、未达确立。",
        ],
        "refs": [{"label": "E-HJ02咸运实证.md", "href": "research/E-HJ02咸运实证.md"},
                 {"label": "E-HJ02咸运普查.json", "href": "research/E-HJ02咸运普查.json"}],
        "note": "",
    }
    out.append(h)

    # ---- E-TY03 ----
    h = {
        "id": "E-TY03", "group": "research", "kind": "历史回溯",
        "title": "太乙综合裁决：胜负预测与行动宜忌分开检验",
        "status": "胜负≈随机（9/18）；宜忌只有方向提示（RR≈2.0，n=3），未确立",
        "status_tag": "unsettled",
        "proposition": "助主客能否预测胜负；将发/旺衰/关囚能否预测行动宜忌。",
        "scope": "317–589 中央权力争夺 18 例；主=在位，客=发起公开行动的挑战方。",
        "counter": "胜负命中不高于多数类基线；宜忌判别在可判样本上无增量。",
        "stage": ["K10", "K16"],
        "metrics": [
            metric("样本", 18),
            metric("A 胜负命中", "9/18 = 50.0%", "全猜客基线 10/18 = 55.6%"),
            metric("综合可判", "6/18", "4/6 命中；二项 p≈0.34，不显著"),
            metric("客 can_act", 3, "453/494/499"),
            metric("宜忌判别", "2/3 vs 5/15", "RR≈2.0；Fisher p≈0.5"),
        ],
        "bars": [
            {"label": "A 胜负命中", "value": 0.5, "baseline": 10 / 18,
             "note": "9/18；基线为全猜客"},
            {"label": "B 宜忌整体", "value": 12 / 18, "baseline": 11 / 18,
             "note": "12/18；基线为全猜 N"},
            {"label": "P(客达成 | can_act)", "value": 2 / 3,
             "baseline": 5 / 15, "note": "n=3；高度不确定"},
        ],
        "coverage": [{"label": "综合可判覆盖", "hit": 6, "total": 18}],
        "effects": [
            rate("can_act → 客 180 日达成", 2.0, None, None, p=0.5, n=3,
                 source="E-TY03双窗宜忌实证.json",
                 note="RR≈2.0；Fisher p≈0.5；无 CI"),
        ],
        "counterexamples": [
            "322 王敦之乱：简单预测主，实际客；576 周灭齐：简单预测主，实际客。",
            "404 与 476 同为 Q17，胜负相反；439 北魏“局判不宜大举而仍成功”是宜忌≠败的反例。",
        ],
        "limitations": [
            "can_act 仅用大将一档，未纳掩、迫、提挟与三门具；不是完整太乙理论验证。",
            "n=18，综合可判仅 6；多为“未显示”，不是强证伪。",
            "胜负与宜忌分母不同，禁止合并算命中率。",
        ],
        "refs": [{"label": "E-TY03双窗宜忌实证.json",
                  "href": "research/E-TY03双窗宜忌实证.json"},
                 {"label": "太乙综合裁决与年卦相位实证.md",
                  "href": "research/太乙综合裁决与年卦相位实证.md"}],
        "note": "",
    }
    out.append(h)

    # ---- E-XJ01 ----
    h = {
        "id": "E-XJ01", "group": "research", "kind": "文献核验",
        "title": "协纪宜忌是否改变清代修缮择日",
        "status": "未知（材料不足）：规则层已复算，行为层不可检验",
        "status_tag": "noinput",
        "proposition": "清代宫室修缮择日是否因避忌/取德而改变候选日。",
        "scope": "清代内务府/工部修缮档案；需计划日、改期日、实作日三类日期。",
        "counter": "缺档案则不能以完工好坏替代择日行为。",
        "stage": ["K07"],
        "metrics": [
            metric("规则算例", 4, "申月乙亥/癸亥/丁亥，亥月丙寅"),
            metric("行为档案", 0, "本库无清代修缮择日档案"),
        ],
        "bars": [], "coverage": [], "effects": [],
        "counterexamples": [],
        "limitations": [
            "规则层已复算，行为层不可检验；不以完工好坏替代择日行为。",
            "待档案到位后按“平日遇德与否 vs 亥月平日”比较候选日比例。",
        ],
        "refs": [{"label": "交Claude三假说实证.json",
                  "href": "research/交Claude三假说实证.json"}],
        "note": "",
    }
    out.append(h)

    # ---- E-FY01 ----
    m = fy01["metrics"]
    h = kb_base("E-FY01")
    h["title"] = "冬至后第 105/135 日东南风是否增量（横澜岛历史校准）"
    h["status_tag"] = "unsettled"
    h["status"] = "历史校准完成：19 个完整年，三组区间均含 0，未见清楚增量；未来正式检验待定"
    h["metrics"] = [
        metric("完整年 / 总年", "%d / %d" % (m["eligible_years"],
               m["eligible_years"] + m["missing_years"]), "缺测 11 年"),
        metric("A 早序增量", "%.2f pp" % (m["A"]["delta_mean"] * 100),
               "95%% 区间 [%.2f, %.2f] pp" % tuple(x * 100 for x in m["A"]["percentile_95"])),
        metric("B 晚序增量", "%.2f pp" % (m["B"]["delta_mean"] * 100),
               "95%% 区间 [%.2f, %.2f] pp" % tuple(x * 100 for x in m["B"]["percentile_95"])),
        metric("A − B", "%.2f pp" % (m["A_minus_B"]["delta_mean"] * 100),
               "95%% 区间 [%.2f, %.2f] pp" % tuple(x * 100 for x in m["A_minus_B"]["percentile_95"])),
    ]
    h["bars"] = [
        {"label": "A 早序 +", "value": m["A"]["delta_mean"], "baseline": 0.0,
         "scale": 0.10, "unit": "pp", "note": "pp 增量；区间含 0"},
        {"label": "B 晚序 +", "value": m["B"]["delta_mean"], "baseline": 0.0,
         "scale": 0.10, "unit": "pp", "note": "pp 增量；区间含 0"},
        {"label": "A − B", "value": m["A_minus_B"]["delta_mean"], "baseline": 0.0,
         "scale": 0.10, "unit": "pp", "note": "候选间差；区间含 0"},
    ]
    h["limitations"] = [
        "只适用横澜岛本站与既有日风档口径；未来检验尚未运行。",
        "同一古序与现代定气存在日差；“清明风”两种日序不可合并成一个日期。",
        "候选未来日期已算，但正式登记与验证待定。",
    ]
    h["refs"] = [{"label": "fy01_calibration_1991_2020.json",
                  "href": "codex-research/fy01_calibration_1991_2020.json"},
                 {"label": "知识库 K36", "href": "#node-K36"}]
    out.append(h)

    # ---- E-YB01 ----
    h = kb_base("E-YB01")
    h["title"] = "月近毕宿五后香港日雨≥10mm 是否增加（2027–2029）"
    h["status_tag"] = "sealed"
    h["status"] = "预注册已封存；原窗双算零触发，雨量检验不启动。“零事件”是未生成/未观测，不等于观测为零"
    h["metrics"] = [
        metric("窗口", "2027–2029", "未来验证期"),
        metric("逐时网格", yb01["hourly_points"], "UTC 小时"),
        metric("窗口内事件组", yb01["groups_in_window"], "双算一致"),
        metric("最近角距", "%.2f°" % yb01["closest_minimum_to_threshold_deg"],
               "阈值 6°；未触发"),
    ]
    h["power"] = power_table()
    h["counterexamples"] = []
    h["limitations"] = [
        "零触发使雨量检验无法启动；这是覆盖失败，不是“术数无效”的证据。",
        "若未来窗口约 15–25 组，对 10pp 效应仅约 20–30% 功效；需约 150 组才达 80%。",
        "在线 Horizons 与独立封存哈希的确认仍待补。",
    ]
    h["refs"] = [{"label": "yb01_calendar_2027_2029.json",
                  "href": "codex-research/yb01_calendar_2027_2029.json"},
                 {"label": "48-E-YB01正式预注册.md",
                  "href": "codex-research/48-E-YB01正式预注册.md"}]
    out.append(h)

    # ---- E-YB02 ----
    h = kb_base("E-YB02")
    h["title"] = "月近毕宿五后香港日雨≥10mm 是否增加（2030–2037）"
    h["status_tag"] = "sealed"
    h["status"] = "预注册已封存；主窗 100 组、2030–2032 子窗 33 组；两套星历逐组日期与小时一致，雨量待未来"
    season = stats["yb02"]["seasons"]
    h["metrics"] = [
        metric("主窗事件组", yb02["groups_in_window"], "2030–2037"),
        metric("描述子窗", 33, "2030–2032"),
        metric("季节分布", "DJF %d / MAM %d / JJA %d / SON %d" % (
            season["DJF"], season["MAM"], season["JJA"], season["SON"])),
        metric("最近角距", "%.3f°" % yb02["closest_minimum_to_threshold_deg"],
               "阈值 6°"),
        metric("逐时网格", yb02["hourly_points"], "UTC 小时"),
    ]
    h["power"] = power_table()
    h["counterexamples"] = []
    h["limitations"] = [
        "主窗与子窗不是独立验证：子窗是主窗子集。",
        "100 组对 10pp 约 0.65 功效，仍不足 80%；宜检出 ≥15–20pp 的中大效应。",
        "原外部 Swiss 日期表未见；算法与输入一致性须继续保留核对记录。",
    ]
    h["refs"] = [{"label": "yb02_calendar_2030_2037.json",
                  "href": "codex-research/yb02_calendar_2030_2037.json"},
                 {"label": "51-E-YB02正式预注册.md",
                  "href": "codex-research/51-E-YB02正式预注册.md"}]
    out.append(h)

    # ---- 待执行假说 ----
    for hid in ("E-LJ01", "E-ST01", "E-SZ01", "E-BY01", "E-LQ01", "E-HF01"):
        h = kb_base(hid)
        h["status_tag"] = "pending"
        h["metrics"] = [metric("阶段证据", ", ".join(h["stage"]) if h["stage"] else "—",
                               "尚无可报告的独立结果")]
        h["limitations"] = [h.get("counter", "")]
        if hid == "E-LJ01":
            h["title"] = "同题未决是否更易追加一种占筮"
            h["limitations"] = ["《左传》襄公 1–15 原典本地无、外网不可达；协议已冻结，未执行。",
                                "不以训练段冒充留出；不以结局反推当时判断是否已定。"]
            h["refs"] = [{"label": "E-GT02_LJ01_ZY01留出检验.md",
                          "href": "research/E-GT02_LJ01_ZY01留出检验.md"}]
        elif hid == "E-ST01":
            h["title"] = "先秦相对时限数：首尾兼数是否优于单位差"
        elif hid == "E-SZ01":
            h["title"] = "青苗案中局部调整是否更易获准"
        elif hid == "E-BY01":
            h["title"] = "彖传刚柔语句能否缩小卦变来源集合"
        elif hid == "E-LQ01":
            h["title"] = "具注历断简能否复现大衍发敛位置"
        elif hid == "E-HF01":
            h["title"] = "封口前未解风险能否提高同址再决辨识"
        h["refs"] = h.get("refs") or [{"label": "知识库 %s" % hid,
                                       "href": "#node-%s" % hid}]
        out.append(h)

    # 研究状态总表（独立实证负责人）对部分命题的状态校准。
    # 只转写项目最新状态，不替研究人员改结论；原始 KB 状态仍保留在节点详情。
    exw_path = os.path.join(ROOT, "research", "exw01_result_20260616.json")
    exw = load("research/exw01_result_20260616.json") if os.path.exists(exw_path) else {}
    exw_w = (exw.get("wuchen_wuxu") or {})
    exw_f = (exw.get("falsify") or {})
    status_supp = {
        "E-XW01": {
            "executed": True,
            "kind": "独立形式复验",
            "title": "独立重排运气六十格：v0.1 读取窗口是否可复现",
            "status_tag": "executed",
            "status": "独立复算已运行：五项读取窗口与 v0.1 表一致；戊辰/戊戌第 9 次分出；逐年 8 格 57 组、隔三年 40 组（研究状态总表：理论未被证伪）",
            "metrics": [
                metric("读取口径", "5 / 5 一致", "同盘 / 同盘+岁会 / 仅岁会 / 五标集合 / 同盘+交刻"),
                metric("同盘+岁会", "60 组 @9 次", "隔三年 40 组 @3 次"),
                metric("仅岁会", "60 组 @18 次", "隔三年 26 组 @12 次"),
                metric("戊辰 / 戊戌", "第 %s 次分出" % exw_w.get("first_n_distinguish", "—"),
                       "读至丙子 / 丙午"),
                metric("证伪检查", "逐年 8 格 %s 组" % exw_f.get("year8_groups", "—"),
                       "隔三年最多 %s 组" % exw_f.get("d3_max_groups", "—")),
            ],
            "coverage": [{"label": "读取窗口复现", "hit": 5, "total": 5}],
            "limitations": [
                "独立复算只检验规则表与读取窗口；不证明岁会对自然或人事的效应。",
                "算法复验与传本文字分别建证据；原典未声称以九年辨相位。",
            ],
            "refs": [
                {"label": "候选理论 v0.1 交互", "href": "#candidate"},
                {"label": "exw01_result_20260616.json", "href": "research/exw01_result_20260616.json"},
                {"label": "exw01_yunqi60.py", "href": "tools/exw01_yunqi60.py"},
                {"label": "研究状态总表", "href": "research/研究状态总表_20260616.md"},
                {"label": "知识库 E-XW01", "href": "#node-E-XW01"},
            ],
            "note": "KB 原状态为“Claude 独立重排待执行”；本卡片按研究状态总表更新。",
        },
        "E-ST01": {
            "status_tag": "insufficient",
            "status": "样本不足：仅 1 例可分析（<4 门槛），无双盲；未确立",
            "metrics": [metric("可分析例", "1 / 4", "低于预设门槛"),
                        metric("盲评", 0, "未执行")],
            "limitations": ["样本不足，不能估计方向或幅度；不以个别例作结论。"],
            "refs": [{"label": "研究状态总表", "href": "research/研究状态总表_20260616.md"},
                     {"label": "知识库 E-ST01", "href": "#node-E-ST01"}],
        },
        "E-SZ01": {
            "status_tag": "insufficient",
            "status": "样本不足：仅 3 个试例，且《长编》文本本地不可得；未确立",
            "metrics": [metric("试例", 3, "未达可比样本"), metric("文本", "本地不可得", "未完成独立编码")],
            "limitations": ["仅关于可见审查与行政处分；不能推到民户负担或行政因果。"],
            "refs": [{"label": "研究状态总表", "href": "research/研究状态总表_20260616.md"},
                     {"label": "知识库 E-SZ01", "href": "#node-E-SZ01"}],
        },
        "E-JD01": {
            "status_tag": "notrun",
            "status": "未执行：四库本月表 60 干支 × 4 项目文本未取得，分母未知",
            "metrics": [metric("月表文本", "未取得", "分母未知"), metric("盲录", "未执行")],
            "limitations": ["缺候选月表文本；不以零分母判通过。"],
            "refs": [{"label": "研究状态总表", "href": "research/研究状态总表_20260616.md"},
                     {"label": "知识库 E-JD01", "href": "#node-E-JD01"}],
        },
        "E-FB01": {
            "status_tag": "notrun",
            "status": "未执行：文本可定位，但需逐条编码具名工址的首日期指令 A/C/B；尚未完成",
            "metrics": [metric("编码", "未完成", "需独立方核 C 与动作"), metric("合格文书", "未知")],
            "limitations": ["可能零分母；不以计划替代实际编码结果。"],
            "refs": [{"label": "研究状态总表", "href": "research/研究状态总表_20260616.md"},
                     {"label": "知识库 E-FB01", "href": "#node-E-FB01"}],
        },
    }

    # 知识库新增而本脚本未专门展开的假说，自动兜底登记，避免漏项
    covered = {h["id"] for h in out}
    for hid, src in kb_hyps.items():
        if hid in covered:
            continue
        h = kb_base(hid)
        h["kind"] = src.get("类型") or h["kind"]
        h["title"] = short_prop(src.get("命题", hid))
        h["status_tag"] = "pending"
        h["metrics"] = [
            metric("类型", src.get("类型", "待验假说")),
            metric("阶段证据", ", ".join(h["stage"]) if h["stage"] else "—",
                   "尚无可报告的独立结果"),
        ]
        h["limitations"] = [src.get("反证", "")]
        refs = []
        if src.get("出处"):
            refs.append({"label": src["出处"],
                         "href": "codex-research/" + src["出处"]})
        refs.append({"label": "知识库 %s" % hid, "href": "#node-%s" % hid})
        h["refs"] = refs
        out.append(h)

    # 应用研究状态总表的校准，再进入统一排序
    for h in out:
        if h["id"] in status_supp:
            h.update(status_supp[h["id"]])
            if not h.get("note"):
                h["note"] = "状态按 research/研究状态总表_20260616.md 校准；原 KB 状态仍保留在知识库节点。"

    # 组别、排序
    executed_ids = {
        "E-GT01", "E-GT02", "E-GT03", "E-ZY01", "E-HJ01", "E-TY01",
        "E-HJ02", "E-TY03", "E-XJ01", "E-FY01", "E-YB01", "E-YB02",
        "E-XW01",
    }
    for h in out:
        h.setdefault("bars", [])
        h.setdefault("coverage", [])
        h.setdefault("effects", [])
        h.setdefault("counterexamples", [])
        h.setdefault("limitations", [])
        h.setdefault("refs", [])
        h.setdefault("note", "")
        h["executed"] = h["id"] in executed_ids
        for b in h["bars"]:
            b.setdefault("scale", 1.0)
            b.setdefault("unit", "ratio")
        h["anchor"] = "hyp-" + h["id"]
    order = {"E-GT01": 0, "E-GT02": 1, "E-GT03": 2, "E-ZY01": 3,
             "E-HJ01": 4, "E-TY01": 5, "E-HJ02": 6, "E-TY03": 7,
             "E-XJ01": 8, "E-FY01": 9, "E-YB01": 10, "E-YB02": 11}
    out.sort(key=lambda x: (0 if x["group"] == "research" else 1, order.get(x["id"], 99)))
    return out


def short_prop(text, limit=22):
    t = text.strip().replace("\n", "")
    return t if len(t) <= limit else t[:limit] + "…"


def status_tag(text):
    if any(k in text for k in ("反例", "反驳", "削弱")):
        return "counter"
    if any(k in text for k in ("无法评估", "无合格", "材料不足", "不可检验", "未知")):
        return "noinput"
    if any(k in text for k in ("封存", "零触发", "预注册")):
        return "sealed"
    if any(k in text for k in ("未确立", "未显示", "方向略正", "待验")):
        return "unsettled"
    if any(k in text for k in ("已执行", "已查", "可核")):
        return "executed"
    return "pending"


def candidate_reading(row, scheme):
    """候选理论 v0.1 的规则表读取口径。返回值只作签名字符串。"""
    stem = row["year"][0]
    upper = row["upper_qi"]
    marks = row.get("year_alignments", []) or []
    suihui = any(x in ("歲會", "岁会") for x in marks)
    phase = row.get("seasonal_stage_phase_ke")
    if scheme == "desk":
        return stem + "|" + upper
    if scheme == "desk_plus_suihui":
        return stem + "|" + upper + "|" + ("岁会" if suihui else "无岁会")
    if scheme == "suihui_only":
        return "岁会" if suihui else "无岁会"
    if scheme == "five_mark_set":
        return "+".join(sorted(marks)) if marks else "无标记"
    if scheme == "quarter_day_phase_only":
        return str(phase)
    if scheme == "desk_plus_quarter_day_phase":
        return stem + "|" + upper + "|" + str(phase)
    raise ValueError("未知读取方案: %s" % scheme)


def candidate_group_count(rows, scheme, stride, n):
    groups = set()
    for t in range(len(rows)):
        sig = tuple(candidate_reading(rows[(t + k * stride) % len(rows)], scheme)
                    for k in range(n))
        groups.add(sig)
    return len(groups)


def open_closed_series(a, r, eps, n=16):
    """候选理论 v0.1 的开环 / 闭环同轨迹反例（浮点）。"""
    ref = [1.0, 1.0]
    for t in range(1, n - 1):
        ref.append(ref[t] - a * ref[t - 1])
    # 开环：动作由参考轨迹预先给定；未扰动时与闭环逐步相同
    open_loop = [1.0, 1.0]
    for t in range(1, n - 1):
        action = -a * ref[t - 1]
        open_loop.append(open_loop[t] + action)
    closed = list(ref)
    if 0 <= r < n:
        open_loop[r] += eps
        closed[r] += eps
        for t in range(r, n - 1):
            action = -a * ref[t - 1]
            open_loop[t + 1] = open_loop[t] + action
            closed[t + 1] = closed[t] - a * closed[t - 1]
    return ref, open_loop, closed


def recovery_sets(transition, target, horizons):
    """有限自治转移下，持续保持在目标集合内的前向不变集合。"""
    target = set(target)
    sets = [sorted(target)]
    cur = set(target)
    for _ in range(horizons):
        nxt = {s for s in cur if transition.get(s) in cur}
        if nxt == cur:
            break
        cur = nxt
        sets.append(sorted(cur))
    return sets


def build_candidate(core):
    raw = load("codex-research/候选理论v0.1复算.json")
    rows = core["yunqi"]["rows"]
    n_rows = len(rows)
    assert n_rows == 60

    # 1) 十二消息：只留阳数的聚合分组
    msg_groups = []
    for n in range(1, 5):
        groups = set()
        for i in range(12):
            sig = tuple(core["messages"]["orbit"][(i + k) % 12]["yang"] for k in range(n))
            groups.add(sig)
        msg_groups.append(len(groups))
    stored_msg = raw["messages_yang"]
    assert msg_groups[:2] == stored_msg["groups_by_observation_count_until_stable"], \
        "十二消息归约与仓库复算不一致: %s vs %s" % (
            msg_groups, stored_msg["groups_by_observation_count_until_stable"])
    assert msg_groups[1] == stored_msg["stable_group_count"] == 12

    # 2) 六种读取口径 × 八个步长：逐项复核仓库给出的分组数
    projection_checked = 0
    for scheme, items in raw["yunqi_fixed_stride_by_projection"].items():
        for item in items:
            target = item["groups_by_observation_count_until_stable"]
            got = [candidate_group_count(rows, scheme, item["stride"], n)
                   for n in range(1, len(target) + 1)]
            assert got == target, "候选理论投影不一致 %s stride=%s: %s vs %s" % (
                scheme, item["stride"], got, target)
            projection_checked += 1

    # 3) 开环 / 闭环反例
    loop = raw["identical_trajectory_counterexample"]
    a = float(FractionStr(loop["one_step_delayed_gain"]))
    eps = float(FractionStr(loop["additive_disturbance"]))
    ref, op, cl = open_closed_series(a, loop["disturbance_at_index"], eps, 10)
    assert [format_frac(x) for x in ref] == loop["unperturbed_both"], "开环参考轨迹不一致"
    assert [format_frac(x) for x in op] == loop["perturbed_open_loop"], "开环扰动轨迹不一致"
    assert [format_frac(x) for x in cl] == loop["perturbed_closed_loop"], "闭环扰动轨迹不一致"

    # 4) 持续恢复：前向不变集合
    rec = raw["sustained_recovery_synthetic"]
    rec_sets = recovery_sets(rec["transition"], rec["instant_target"], 3)
    assert rec_sets == rec["sets_by_horizon_until_stability"], \
        "持续恢复集合不一致: %s vs %s" % (rec_sets, rec["sets_by_horizon_until_stability"])

    return {
        "purpose": raw["purpose"],
        "history_definition": raw["history_definition"],
        "input_sources": raw["input_sources"],
        "messages_yang": raw["messages_yang"],
        "messages_groups": msg_groups,
        "projections": raw["yunqi_fixed_stride_by_projection"],
        "witnesses": raw["suihui_within_desk_pairs"],
        "loop": raw["identical_trajectory_counterexample"],
        "recovery": raw["sustained_recovery_synthetic"],
        "schemes": CAND_SCHEMES,
        "scope_cases": SCOPES,
        "checked": {
            "projections": projection_checked,
            "messages": True,
            "loop": True,
            "recovery": True,
        },
    }


def xieji_formula(rank, d):
    """《协纪》六等：g(r,d)=[r≥1+2d]+[r≥2+2d]+[r≥4+d]。"""
    return (1 if rank >= 1 + 2 * d else 0) + \
           (1 if rank >= 2 + 2 * d else 0) + \
           (1 if rank >= 4 + d else 0)


def build_taiyi_metrics():
    """按 E-GT01 的 64 行原断逐行补算多数类基准与平衡准确率。

    只读取 codex-research/太乙成局留出核验数据.json 与既有评分定义；
    弃判在平衡准确率中计为错误，覆盖率单列。结果用于阅读对照，不改变原报告结论。
    """
    raw = load("codex-research/太乙成局留出核验数据.json")
    wang = {"王", "旺", "相"}
    fei = {"休", "囚", "死"}
    conf = ("关", "迫", "挟", "格")

    def rel(r):
        return r.get("关系") or ""

    def juqiu(r):
        return "囚" in rel(r)

    def shouyan(r):
        s = rel(r)
        return ("掩" in s) and ("掩主" not in s) and ("掩客" not in s)

    def conflict(r):
        return any(k in rel(r) for k in conf)

    def wei(r):
        return any(k in r["断"] for k in ["遣", "自己不出", "不亲征"])

    rows = []
    for ju in raw["局"]:
        for i, zi in enumerate(raw["各将顺序"]):
            qi, fa, rl, per, line, duan = ju["各将"][i]
            rows.append({"局": ju["号"], "将": zi, "气": qi, "发": fa, "关系": rl,
                         "许可": per, "断": duan, "委": wei({"断": duan})})

    def outcome(r, mode):
        if r["许可"] == "未定":
            return None
        if mode == "any":
            return r["许可"] in ("大", "限")
        if r["许可"] == "大":
            return True
        if r["许可"] == "限":
            return not r["委"]
        return False

    def pred_a(r):
        if r["气"] in wang:
            return True
        if r["气"] in fei:
            return False
        return None

    def pred_b(r):
        if juqiu(r) or shouyan(r):
            return False
        if r["气"] in wang and r["发"] == 1 and not conflict(r):
            return True
        if r["气"] in fei and r["发"] == 0 and not conflict(r):
            return False
        return None

    def pred_c(r):
        b = pred_b(r)
        return b if b is not None else pred_a(r)

    out = {"n_total": len(rows), "modes": {}}
    for mode in ("any", "self"):
        ys = [outcome(r, mode) for r in rows]
        scorable = [y for y in ys if y is not None]
        positives = sum(scorable)
        negatives = len(scorable) - positives
        majority_correct = max(positives, negatives)
        models = {}
        for name, pf in [("A", pred_a), ("B", pred_b), ("C", pred_c)]:
            tp = tn = fp = fn = abstain = 0
            for r, y in zip(rows, ys):
                if y is None:
                    continue
                p = pf(r)
                if p is None:
                    abstain += 1
                elif p and y:
                    tp += 1
                elif (not p) and (not y):
                    tn += 1
                elif p and not y:
                    fp += 1
                else:
                    fn += 1
            covered = tp + tn + fp + fn
            balanced = (tp / positives + tn / negatives) / 2
            covered_balanced = (tp / (tp + fn) + tn / (tn + fp)) / 2 \
                if (tp + fn) and (tn + fp) else None
            models[name] = {
                "coverage": covered,
                "coverage_rate": round(covered / len(scorable), 3),
                "correct": tp + tn,
                "accuracy": round((tp + tn) / len(scorable), 3),
                "balanced": round(balanced, 3),
                "covered_accuracy": round((tp + tn) / covered, 3) if covered else None,
                "covered_balanced": round(covered_balanced, 3) if covered_balanced is not None else None,
                "tp": tp, "tn": tn, "fp": fp, "fn": fn, "abstain": abstain,
            }
        out["modes"][mode] = {
            "n_scorable": len(scorable),
            "positives": positives,
            "negatives": negatives,
            "majority_correct": majority_correct,
            "majority": round(majority_correct / len(scorable), 3),
            "majority_balanced": 0.5,
            "scoring": "覆盖内计分；弃判不计入准确率/平衡准确率，覆盖率与弃判单列",
            "models": models,
        }

    ref = load("research/E-GT01完整复核.json")
    for mode in ("any", "self"):
        m = out["modes"][mode]
        assert m["models"]["A"]["coverage"] == ref[mode]["A"]["覆盖"]
        assert m["models"]["A"]["correct"] == ref[mode]["A"]["正确"]
        assert m["models"]["B"]["coverage"] == ref[mode]["B"]["覆盖"]
        assert m["models"]["B"]["correct"] == ref[mode]["B"]["正确"]
    assert out["modes"]["any"]["models"]["C"]["correct"] == 38
    assert out["modes"]["self"]["models"]["C"]["correct"] == 43
    assert (out["modes"]["any"]["models"]["A"]["covered_accuracy"],
            out["modes"]["any"]["models"]["B"]["covered_accuracy"],
            out["modes"]["any"]["models"]["C"]["covered_accuracy"]) == (0.544, 0.897, 0.667)
    assert (out["modes"]["self"]["models"]["A"]["covered_accuracy"],
            out["modes"]["self"]["models"]["B"]["covered_accuracy"],
            out["modes"]["self"]["models"]["C"]["covered_accuracy"]) == (0.632, 1.0, 0.754)
    return out


def build_yindun_fixed():
    """E-TF02 订正指标：全体准确率按可判 N 计（弃判=未中），平衡仅基于覆盖样本。

    保留委办 main / alt 两套标签；页面表格用 main，alt 摘要单列，不合并为一种。
    """
    raw = load("research/E-TF02_metrics_fixed_20260616.json")
    by = raw["by"]

    def subset(name, block):
        models = {}
        for k in "ABC":
            m = block["模型"][k]
            models[k] = {
                "coverage": m["覆盖"],
                "abstain": m["弃判"],
                "accuracy": m["全体准确(弃判=未中)"],
                "covered_accuracy": m["覆盖准确"],
                "balanced": m["平衡准确"],
                "tp": m["TP"], "tn": m["TN"], "fp": m["FP"], "fn": m["FN"],
            }
        return {
            "n": block["可判N"],
            "positives": block["亲任许"],
            "negatives": block["无"],
            "majority": block["多数类_全判无_准确=neg/N"],
            "models": models,
        }

    out = {
        "scoring": "全体准确率=正确/可判N，弃判计为未中；平衡准确率按覆盖行计；覆盖率单列",
        "by_mode": {},
    }
    for mode in ("any", "self"):
        main = by[mode + "|委办main"]
        alt = by[mode + "|委办alt"]
        out["by_mode"][mode] = {
            "subsets": {name: subset(name, main[name]) for name in ("合计72", "主大+客大", "参将")},
            "alt": subset("合计72", alt["合计72"]),
        }

    any_main = out["by_mode"]["any"]["subsets"]["合计72"]
    self_main = out["by_mode"]["self"]["subsets"]["合计72"]
    self_alt = out["by_mode"]["self"]["alt"]
    assert any_main["n"] == self_main["n"] == 70
    assert any_main["majority"] == 0.757
    assert self_main["majority"] == 0.786
    assert self_alt["majority"] == 0.8
    for block, expected in [
        (any_main, ((62, 0.671, 0.778), (25, 0.343, 0.958), (62, 0.714, 0.812))),
        (self_main, ((62, 0.671, 0.795), (25, 0.357, 1.0), (62, 0.714, 0.827))),
        (self_alt, ((62, 0.657, 0.783), (25, 0.357, 1.0), (62, 0.7, 0.814))),
    ]:
        for key, exp in zip("ABC", expected):
            m = block["models"][key]
            assert (m["coverage"], m["accuracy"], m["balanced"]) == exp
    assert by["any|委办main"]["合计72"]["模型"]["C"]["覆盖准确"] == 0.806
    return out


def build_ezx():
    """E-ZX01 / E-ZX02 首轮结果与 Codex 原口径复核。

    只读已归档 JSON；构建期断言关键数值，避免页面与报告漂移。
    复核是已见首轮结果后的规格敏感性，不是独立留出。
    """
    z1 = load("research/E-ZX01_result_20260616.json")
    z2 = load("research/E-ZX02_result_20260616.json")
    audit = load("codex-research/E-ZX两题口径审计.json")
    mada = load("codex-research/E-ZX02-MADA2010输入.json")

    def valid(block):
        return block["valid"]

    # 首轮报告值：E-ZX01 六个竞争模型的留出对数损失
    assert abs(valid(z1["B0"]) - 0.6308780415080956) < 1e-9
    assert abs(valid(z1["ADD"]) - 0.6332610786026168) < 1e-9
    assert abs(valid(z1["PRODUCT"]) - 0.6326792655693839) < 1e-9
    assert abs(valid(z1["FREE_k1k11"]) - 0.6336648017945292) < 1e-9

    # 首轮报告值：E-ZX02 连续压力、对比量与配对差分
    assert abs(z2["Ic"] + 0.5878769533638163) < 1e-9
    assert abs(z2["Ig"] + 0.19608619284496923) < 1e-9
    assert abs(valid(z2["logloss"]["M_ind"]) - 0.5157508819303683) < 1e-9
    assert abs(valid(z2["logloss"]["M_consec"]) - 0.5191574646336233) < 1e-9
    assert abs(valid(z2["logloss"]["M_cont"]) - 0.5141290468726615) < 1e-9
    delta = z2["d_consec_minus_ind"]["mean"]
    delta_ci = z2["d_consec_minus_ind"]["ci"]
    assert abs(delta - 0.003406582703255001) < 1e-9
    assert delta_ci[0] > 0 and delta_ci[1] > 0

    # Codex 原口径复核：E-ZX01 按前态分层；E-ZX02 使用完整 011+111 触发
    p0 = audit["phase_by_previous_record"]["0"]
    p1 = audit["phase_by_previous_record"]["1"]
    p2 = audit["path_with_registered_trigger"]
    assert p0["holdout_n"] == 968 and p1["holdout_n"] == 232
    assert p2["holdout_n"] == 1200
    z1_blocks = p1["block_logloss_change_from_first_model"]["product"]
    z2_blocks = p2["block_logloss_change_from_first_model"]["continuous"]
    assert len(z1_blocks) == len(z2_blocks) == 5
    z1_improved = sum(1 for x in z1_blocks if x < 0)
    assert z1_improved == 2
    assert all(x < 0 for x in z2_blocks), "连续 PDSI 对照应在 5 块中均优于二值独立滞后"
    audit_delta = p2["holdout_logloss"]["reset_011_and_111"] - p2["holdout_logloss"]["independent"]
    assert 0 < audit_delta < 1e-4, "注册触发下的留出差应接近零"

    # 101 路径样本量直接从 MADA 输入计数，不引用二手文字
    holdout_paths = mada["paths_by_window"]["holdout"]
    n_101 = sum(v["patterns"]["101"] for v in holdout_paths.values())
    n_011 = sum(v["patterns"]["011"] for v in holdout_paths.values())
    years_101 = mada["distinct_years_by_path"]["holdout"]["101"]
    gap = mada["optimistic_gap_precision"]
    assert n_101 == 11 and n_011 == 20 and years_101 == 10
    assert gap["n101"] == n_101
    assert abs(gap["minimum_asymptotic_95_half_width"] - 1.1819244707448333) < 1e-9
    assert abs(gap["equivalence_margin_log_odds"] - 0.09531017980432493) < 1e-9

    return {
        "window": "1604–1903",
        "audit_scope": audit["scope"],
        "z1": {
            "b0": valid(z1["B0"]),
            "add": valid(z1["ADD"]),
            "product": valid(z1["PRODUCT"]),
            "free": valid(z1["FREE_k1k11"]),
            "audit_holdout_n": p1["holdout_n"],
            "audit_b0": p1["holdout_logloss"]["baseline"],
            "audit_product": p1["holdout_logloss"]["product"],
            "audit_free": p1["holdout_logloss"]["free_both"],
            "audit_b0_prev0": p0["holdout_logloss"]["baseline"],
            "audit_product_prev0": p0["holdout_logloss"]["product"],
            "audit_free_prev0": p0["holdout_logloss"]["free_both"],
            "audit_blocks_improved": z1_improved,
            "audit_blocks_total": len(z1_blocks),
        },
        "z2": {
            "ind": valid(z2["logloss"]["M_ind"]),
            "consec": valid(z2["logloss"]["M_consec"]),
            "cont": valid(z2["logloss"]["M_cont"]),
            "delta": delta,
            "delta_ci": delta_ci,
            "ic": z2["Ic"],
            "ig": z2["Ig"],
            "audit_ic": p2["calibration_contrasts"]["Ic"],
            "audit_ig": p2["calibration_contrasts"]["Ig"],
            "audit_unconstrained": p2["calibration_contrasts"]["unconstrained_reset_coefficient"],
            "audit_ind": p2["holdout_logloss"]["independent"],
            "audit_reset": p2["holdout_logloss"]["reset_011_and_111"],
            "audit_cont": p2["holdout_logloss"]["continuous"],
            "audit_delta": audit_delta,
            "audit_older": p2["calibration_contrasts"]["older"],
            "audit_triple": p2["calibration_contrasts"]["triple"],
            "n_101": n_101,
            "n_011": n_011,
            "years_101": years_101,
            "half_width": gap["minimum_asymptotic_95_half_width"],
            "near_zero": gap["equivalence_margin_log_odds"],
        },
    }


def build_candidate_v02():
    """候选理论 v0.2：只读复算 JSON，并在构建期逐项复核其算术。"""
    raw = load("codex-research/候选理论v0.2复算.json")

    # 1) 协纪六等：12 行均须与三门槛公式一致；单一减免只作竞争模型。
    x = raw["xieji"]
    rows = x["ordinary_source_table_rows"]
    assert len(rows) == 12, "协纪表应为 12 行"
    assert sorted({r["rank"] for r in rows}) == list(range(6))
    for r in rows:
        d = 1 if r["virtue_applies"] else 0
        g = xieji_formula(r["rank"], d)
        assert r["source_grade"] == g, "协纪原文等级与公式不一致: %s" % r
        assert r["threshold_grade"] == g, "协纪门槛等级与公式不一致: %s" % r
    reduction = {}
    for c in range(4):
        reduction[str(c)] = sum(
            1 for r in rows
            if r["virtue_applies"] and max(0, xieji_formula(r["rank"], 0) - c) == r["source_grade"])
    assert reduction == x["constant_reduction_matches"], \
        "协纪单一减免试算不一致: %s vs %s" % (reduction, x["constant_reduction_matches"])
    assert max(reduction.values()) == x["best_constant_reduction_with_virtue_matches_out_of_six"] == 4
    synth = x["synthetic_annotation_checks"]
    assert len(synth) == 4
    synth_map = {(item["case"], item["protected_taboo_applies"]): item["final_note_flags"]
                 for item in synth}
    assert synth_map[("有宜", False)] == [1, 0]
    assert synth_map[("有宜", True)] == [0, 1]
    assert synth_map[("宜忌相抵", False)] == [0, 0]
    assert synth_map[("宜忌相抵", True)] == [0, 1]

    # 2) 六壬杜传：21 例逐条核对；简化规则只漏三条子卯回转例。
    l = raw["liuren"]
    cases = l["duchuan_source_cases"]
    assert len(cases) == 21, "杜传原例应为 21 条"
    wrong = []
    for c in cases:
        assert c["first"] + c["middle"] + c["final"] == c["source_transmissions"]
        assert c["generic_equal_pan_rotation"] == c["first"] * 3, \
            "常用逐上在同一盘时应三传皆初"
        simplified = c["first"] + c["middle"] + ("卯" if c["detects_return_via_zi_mao"] else c["final"])
        assert simplified == c["without_return_check"], \
            "简化规则重算不一致: %s" % c["day"]
        if c["without_return_check"] != c["source_transmissions"]:
            wrong.append(c["day"])
    assert wrong == l["without_return_check_wrong_days"] == ["丁卯", "己卯", "辛卯"]
    complete_hits = sum(1 for c in cases if c["first"] + c["middle"] + c["final"] == c["source_transmissions"])
    simplified_hits = sum(1 for c in cases if c["without_return_check"] == c["source_transmissions"])
    generic_hits = sum(1 for c in cases if c["generic_equal_pan_rotation"] == c["source_transmissions"])
    assert (complete_hits, simplified_hits, generic_hits) == (21, 18, 0)
    middles = {c["middle"] for c in cases}
    states = {(c["middle"], c["final"]) for c in cases}
    assert len(middles) == l["distinct_middles"] == 12
    assert len(states) == l["middle_and_final_distinct_states"] == 13
    assert l["while_at_middle_sufficient_states"] == 13
    ordinary = l["ordinary_cases_separate_from_duchuan_count"]
    assert len(ordinary) == 3
    for c in ordinary:
        assert c["first"] + c["middle"] + c["final"] == c["source_transmissions"]

    # 2b) 六十日遍历：模型恰好取到原列 21 个日柱，三传逐项相同。
    r60 = l["reachability_60"]
    assert r60["checked_day_pillars"] == 60
    assert r60["already_listed_duchuan_day_pillars"] == 21
    assert r60["model_duchuan_day_pillars"] == 21
    assert r60["exact_set_and_path_match_to_list"] is True
    assert r60["first_is_zi_count"] == 0
    assert sum(r60["first_transmission_occurrences"].values()) == 60
    assert "子" not in r60["first_transmission_occurrences"]
    assert len(r60["all_day_pillars"]) == 60
    assert r60["initial_self_to_other_anchor_count"] == 18
    assert len(r60["second_self_after_switch_day_pillars"]) == 4

    # 3) 太乙 A/B/C：C 为看过 64 例后的机械合成，只校验算数，不当作留出成绩。
    t = raw["taiyi_retrospective"]
    for mode in ("any", "self"):
        m = t["counts"][mode]
        assert m["priority_b_fallback_a_correct"] == \
            m["a_correct"] - m["shared_a_correct"] + m["shared_b_correct"], \
            "太乙 %s C 计数不一致" % mode
        assert m["priority_b_fallback_a_covered"] == m["a_covered"]
        assert m["not_covered_out_of_64_including_one_unscorable_reference"] == 64 - m["a_covered"] == 7
    anyc = t["counts"]["any"]
    selfc = t["counts"]["self"]
    assert (anyc["a_correct"], anyc["b_correct"], anyc["shared_a_correct"],
            anyc["shared_b_correct"], anyc["priority_b_fallback_a_correct"]) == (31, 26, 19, 26, 38)
    assert (selfc["a_correct"], selfc["b_correct"], selfc["shared_a_correct"],
            selfc["shared_b_correct"], selfc["priority_b_fallback_a_correct"]) == (36, 29, 22, 29, 43)
    assert t["counts"]["any"]["a_covered"] == t["counts"]["self"]["a_covered"] == 57
    assert "not executed" in t["qualification"]

    s = raw["taiyi_scoped_examples"]
    decisions = s["scoped_decisions"]
    assert len(decisions) == 9
    scorable = [d for d in decisions if d["source_permit"] is not None]
    assert len(scorable) == s["scorable_count"] == 8
    by_case = {}
    for d in scorable:
        by_case.setdefault(d["case"], []).append(bool(d["source_permit"]))
    upper = sum(max(sum(v), len(v) - sum(v)) for v in by_case.values())
    assert upper == s["upper_bound_for_one_binary_per_case"] == 5
    assert any(d["source_permit"] is None for d in decisions)

    # 4) E-TF02 阴遁 19–36：已有单人初录，仍待第二方盲录；只校验初录算数。
    et = load("research/E-TF02_result_20260616.json")
    assert et["N"] == 36 and len(et["rows"]) == 36
    for mode in ("any", "self"):
        sm = et["score"][mode]
        assert (sm["A"]["cover"], sm["A"]["correct"], sm["B"]["cover"],
                sm["B"]["correct"], sm["C"]["cover"], sm["C"]["correct"]) == (31, 23, 11, 11, 31, 26)
        assert sm["common"] == {"A": 8, "B": 11, "C": 11, "n": 11}
        assert sm["C"]["correct"] > sm["A"]["correct"]
        assert round(sm["C"]["overall"], 3) == 0.722
        assert round(sm["A"]["overall"], 3) == 0.639

    # 4b) E-TF02 完整 72 项：单执行人转录，非双盲；补齐参将与合计指标。
    full = load("research/E-TF02_full72_20260616.json")
    fa = full["by_mode"]["any"]["合计72"]
    fs = full["by_mode"]["self"]["合计72"]
    assert fa["n"] == fs["n"] == 70
    assert fa["majority_acc(全判无)"] == 0.757
    assert fs["majority_acc(全判无)"] == 0.8
    assert (fa["models"]["A"]["覆盖"], fa["models"]["A"]["准确率"],
            fa["models"]["A"]["平衡准确率"]) == (62, 0.758, 0.778)
    assert (fa["models"]["B"]["覆盖"], fa["models"]["B"]["平衡准确率"]) == (25, 0.958)
    assert (fa["models"]["C"]["覆盖"], fa["models"]["C"]["准确率"],
            fa["models"]["C"]["平衡准确率"]) == (62, 0.806, 0.812)
    assert (fs["models"]["C"]["覆盖"], fs["models"]["C"]["平衡准确率"]) == (62, 0.814)
    main_a = full["by_mode"]["any"]["主大客大"]["models"]["A"]
    main_c = full["by_mode"]["any"]["主大客大"]["models"]["C"]
    assert (main_a["TP"] + main_a["TN"], main_c["TP"] + main_c["TN"]) == (23, 26)

    # 5) v0.2 续核：年卦转移、胜复边界与阴遁敏感性；只作摘要，不另立面板。
    lt = raw["layered_year_transition"]
    kun = lt["kun_summary"]
    xian = lt["xian_summary"]
    assert (kun["evaluated_transitions"], kun["ring_only_correct"]) == (295, 291)
    assert (xian["evaluated_transitions"], xian["ring_only_correct"]) == (359, 354)
    assert kun["upper_bound_any_deterministic_next_from_annual_only"] == 291
    assert xian["upper_bound_any_deterministic_next_from_annual_only"] == 354
    assert kun["annual_and_reset_flag_can_define_single_step_on_this_span"] is True
    assert xian["annual_and_reset_flag_can_define_single_step_on_this_span"] is True
    sf = raw["shengfu_scoped_continuations"]
    assert len(sf["phases_in_original_text"]) == 4
    assert len(sf["paired_year_inputs"]) == 4
    assert sf["model_one_label_for_branch_best"] == 2
    assert sf["comparison_of_competition_models"]["known_win_and_counter"] == 3
    assert sf["comparison_of_competition_models"]["if_and_only_if_win_expected_counter_agrees"] == 2
    yin = s["claude_yin_provisional"]
    assert yin["registrations"] == {"full_registered_roles": 72, "claude_initial_roles": 36}
    sens = yin["sensitivity_all_guan_or_po_blocks"]
    assert sens["score"] == {"coverage": 31, "correct": 29}
    assert [33, "客大"] in sens["new_errors_created"]
    metrics = build_taiyi_metrics()
    yindun_fixed = build_yindun_fixed()

    return {
        "method": raw["method"],
        "xieji": {
            "codes": x["grade_codes"],
            "rows": rows,
            "formula": "g(r,d) = [r ≥ 1+2d] + [r ≥ 2+2d] + [r ≥ 4+d]",
            "constant_best": x["best_constant_reduction_with_virtue_matches_out_of_six"],
            "constant_matches": x["constant_reduction_matches"],
            "synthetic": synth,
            "checked": "12/12 与公式一致；单一减免最佳 4/6",
            "pending": "E-JD01：独立读卷十月表、核事项例外，尚未执行",
        },
        "liuren": {
            "source_chapter": l["source_chapter"],
            "cases": cases,
            "ordinary": ordinary,
            "wrong_days": l["without_return_check_wrong_days"],
            "distinct_middles": l["distinct_middles"],
            "states": l["middle_and_final_distinct_states"],
            "methods": [
                {"key": "full", "label": "完整规则", "hits": complete_hits,
                 "note": "初自刑换锚；中自刑取冲；含子卯回转检查"},
                {"key": "simplified", "label": "删回转检查", "hits": simplified_hits,
                 "note": "其余同完整规则；漏丁卯、己卯、辛卯"},
                {"key": "generic", "label": "常用逐上（d=0）", "hits": generic_hits,
                 "note": "天盘不移动，三传皆初"},
            ],
            "rotation_examples": l["forward_rotation_on_normal_plane_examples"],
            "reachability": {
                "days": r60["checked_day_pillars"],
                "model_days": r60["model_duchuan_day_pillars"],
                "exact": r60["exact_set_and_path_match_to_list"],
                "first_is_zi": r60["first_is_zi_count"],
                "switch_anchor": r60["initial_self_to_other_anchor_count"],
                "second_self": r60["second_self_after_switch_day_pillars"],
            },
            "checked": "21/21 文本表重排；60 日遍历恰好 21 个；简化 18/21；常用逐上 0/21",
            "pending": "独立转录复核 21 条与三类条件；其余 39 日尚未逐日核异本原断",
        },
        "taiyi": {
            "counts": t["counts"],
            "qualification": t["qualification"],
            "scoped": decisions,
            "scorable": s["scorable_count"],
            "upper": s["upper_bound_for_one_binary_per_case"],
            "metrics": metrics,
            "yindun": {
                "n": et["N"],
                "score": et["score"],
                "scope": "仅主大、客大 36 条；未含参将",
                "status": "单人初录，待 Codex 第二方盲录复核",
            },
            "yindun_fixed": {
                "n": 72,
                "scorable": 70,
                "by_mode": yindun_fixed["by_mode"],
                "subsets": ["合计72", "主大+客大", "参将"],
                "default": "合计72",
                "scoring": yindun_fixed["scoring"],
                "note": "委办 main=遣/自己不出/不亲征+卒兵为之；alt 另加运谋/运筹/设策/按伏。主大/客大重录非双盲，参将新录。",
                "status": "单执行人转录，待第二方盲录复核；A/B/C 冻结",
            },
            "checked": "A/B/C 计数按 64 例回算；42/51 局 8 项可判；阴遁 72 项订正（全体/平衡/覆盖）",
            "pending": "E-TF02 第二方盲录（72 项单人转录）尚未完成；E-JD01 独立月表；六壬独立转录",
        },
        "continuations": {
            "year_transition": {
                "kun": {"evaluated": kun["evaluated_transitions"], "ring": kun["ring_only_correct"],
                        "classes": kun["present_and_next_occupied_pairs"]},
                "xian": {"evaluated": xian["evaluated_transitions"], "ring": xian["ring_only_correct"],
                         "classes": xian["present_and_next_occupied_pairs"]},
                "note": "只存今卦的上界；加换组位可复得 295/295，连续计步仍需距换组年数或等价历位。",
                "href": "codex-research/65-术数学候选理论v0.2.md",
            },
            "shengfu": {
                "cases": len(sf["phases_in_original_text"]),
                "fixed_best": sf["model_one_label_for_branch_best"],
                "tracking_note": "正文另记追踪岁支所佐 4/4",
                "note": "固定胜判断回看最佳 2/4；正文另记追踪岁支之气所佐 4/4。无独立留出。",
                "href": "codex-research/65-术数学候选理论v0.2.md",
            },
            "yindun_sensitivity": {
                "coverage": sens["score"]["coverage"],
                "correct": sens["score"]["correct"],
                "note": "把“关/迫”并入阻断的敏感性：+3 正确、新增 1 反例（33 局客大）；事后规则。",
                "href": "research/E-TF02_阴遁与六壬范围_20260616.md",
            },
        },
        "checked": {
            "xieji_rows": 12,
            "liuren_cases": len(cases),
            "liuren_simplified": simplified_hits,
            "liuren_days": r60["checked_day_pillars"],
            "taiyi_any_c": anyc["priority_b_fallback_a_correct"],
            "taiyi_self_c": selfc["priority_b_fallback_a_correct"],
            "taiyi_scoped": len(scorable),
            "taiyi_yindun": et["N"],
            "taiyi_yindun_72": 72,
            "taiyi_scorable": metrics["modes"]["any"]["n_scorable"],
            "taiyi_majority_any": metrics["modes"]["any"]["majority"],
            "taiyi_majority_self": metrics["modes"]["self"]["majority"],
        },
    }


def build_history_chains():
    """只把仓库中已有直接文献与事件对上两条研究链，不补造事件与规则映射。"""
    raw = load("events.sample.json")
    events = raw["events"] if isinstance(raw, dict) else raw
    index = {e["id"]: e for e in events}

    def event(eid):
        e = index[eid]
        g = e.get("ganzhi") or {}
        src = []
        for s in e.get("sources", []):
            if s.get("url"):
                src.append({
                    "label": (s.get("work") or "来源") + (" · " + s["chapter"] if s.get("chapter") else ""),
                    "href": s["url"],
                    "verified": bool(s.get("verified")),
                })
        return {
            "id": e["id"],
            "name": e["name"],
            "period": e.get("period") or "—",
            "category": e.get("category") or "—",
            "display": (e.get("gregorian") or {}).get("display") or "—",
            "year": g.get("year") or "—",
            "month": g.get("month") or "—",
            "day": g.get("day") or "—",
            "year_lichun": g.get("year_lichun") or "—",
            "year_lunar": g.get("year_lunar") or "—",
            "grade": e.get("evidence_grade") or "—",
            "stats_verified": bool(e.get("stats_verified")),
            "sources": src,
            "viewer": "index.html?gz=" + (g.get("year") or "") + "&dim=year",
        }

    chains = [
        {
            "id": "xuanwumen",
            "title": "玄武门之变：盘算成立，不等于事前预测",
            "status": "史实已核 · 解释属事后",
            "tone": "bronze",
            "event": event("EVT-0020"),
            "steps": [
                {"k": "历史事件", "t": "武德九年六月庚申，李世民伏兵玄武门",
                 "p": "《通鉴》记庚申日事发，癸亥立太子听政，八月甲子太宗即位；日干支与 JDN 重算一致。",
                 "refs": [{"label": "《资治通鉴》卷191", "href": "https://zh.wikisource.org/wiki/資治通鑑/卷191"}]},
                {"k": "原典 / 规则", "t": "《宝鉴》卷十六以岁局、星孛解释宫变",
                 "p": "626 年运爻窗口、太乙九宫巽、文昌乾等可逐步重排；R10 提醒同局可因观测方位不同而给出相反先后。",
                 "refs": [{"label": "R10 规则节点", "href": "#node-R10"},
                          {"label": "30-太乙的分野灾象与分层应期.md", "href": "codex-research/30-太乙的分野灾象与分层应期.md"}]},
                {"k": "复算与边界", "t": "能复算盘面，缺事发前的完整占辞",
                 "p": "二月星孛到六月宫变相隔 98 日，岁局与政事先后可核；但未见一份事发前把彗星、两地与应期连在一起的太乙占辞。",
                 "refs": [{"label": "30-太乙的分野灾象与分层应期.md", "href": "codex-research/30-太乙的分野灾象与分层应期.md"}]},
                {"k": "当前结论", "t": "可作事后解释，不能算独立事前预测",
                 "p": "同一岁盘在宋《福应经》中另有读法；626 年传位也不等于高祖崩亡。结论停在“盘算成立、事前预测未建立”。",
                 "refs": [{"label": "候选理论 v0.2 · 太乙边界", "href": "#candidate"}]},
            ],
        },
        {
            "id": "jingkang",
            "title": "靖康城陷：丙午丁未的纪年口径与样本",
            "status": "史实已核 · 周期假说未确立",
            "tone": "steel",
            "event": event("EVT-0182"),
            "steps": [
                {"k": "历史事件", "t": "靖康元年闰十一月丙辰，汴京城破",
                 "p": "推算格里历 1127-01-16；《宋史·钦宗纪》原文与 JDN 重算一致。城陷、掳迁与南宋建立是随后不同节点。",
                 "refs": [{"label": "《宋史》卷23·钦宗纪", "href": "https://zh.wikisource.org/wiki/宋史/卷023"}]},
                {"k": "原典 / 假说", "t": "洪迈《丙午丁未》把围城与城陷列入该组",
                 "p": "H19 核对指出：宋代纪年为丙午，现代公元年标签为丁未；同一事件因纪年口径不同会落入不同组。",
                 "refs": [{"label": "01-洪迈《丙午丁未》.md", "href": "codex-research/01-洪迈《丙午丁未》.md"}]},
                {"k": "复核与计数", "t": "北宋君主更替：1/6 对 6/162",
                 "p": "丙午三年 0/3、丁未三年 1/3，合计 1/6；其他年 6/162。作者已注明该计数对窗口、支系与个别皇帝高度敏感。",
                 "refs": [{"label": "04-北宋君主更替与甲申乙酉.md", "href": "codex-research/04-北宋君主更替与甲申乙酉.md"}]},
                {"k": "当前结论", "t": "描述性计数成立，周期预测未确立",
                 "p": "1/6 对 6/162 的分母很小，不能当留出检验或因果证据；本页不把靖康一例升级为“丙午丁未必灾”。",
                 "refs": [{"label": "实证成果", "href": "#empirical"},
                          {"label": "研究局限", "href": "#limits"}]},
            ],
        },
    ]
    return {"chains": chains, "event_total": len(events)}


def build_event_index(history_chains):
    """建立 A 级日精度事件入口；规则/研究只挂仓库已有明确对应者。"""
    raw = load("events.sample.json")
    events = raw["events"] if isinstance(raw, dict) else raw
    chain_by_event = {c["event"]["id"]: c for c in history_chains["chains"]}
    dim = load_three(ROOT, events)
    three_by_id = dim["by_id"]

    month_note = {
        "computed_exact": "节气月 · 精确",
        "undetermined": "月干支未定",
        "insufficient_precision": "精度不足，未定",
    }

    def sources(e):
        out = []
        for s in e.get("sources", []):
            if s.get("url"):
                out.append({
                    "label": (s.get("work") or "来源") + (" · " + s["chapter"] if s.get("chapter") else ""),
                    "href": s["url"],
                    "verified": bool(s.get("verified")),
                })
        return out

    rows = []
    for e in events:
        g = e.get("gregorian") or {}
        start = g.get("start") or {}
        if g.get("precision") != "day" or e.get("date_kind") != "exact":
            continue
        if e.get("evidence_grade") != "A":
            continue
        y, m, d = start.get("year"), start.get("month"), start.get("day")
        if not (isinstance(y, int) and isinstance(m, int) and isinstance(d, int)):
            continue
        gz = e.get("ganzhi") or {}
        yl, ylu = gz.get("year_lichun") or "—", gz.get("year_lunar") or "—"
        yg = gz.get("year") or "—"
        same_year = (yg == yl == ylu)
        rows.append({
            "id": e["id"],
            "name": e["name"],
            "period": e.get("period") or "—",
            "category": e.get("category") or "—",
            "display": g.get("display") or "—",
            "dateKey": "%04d-%02d-%02d" % (y, m, d),
            "year": yg,
            "month": gz.get("month") or "—",
            "day": gz.get("day") or "—",
            "month_note": month_note.get(gz.get("month_certainty"), "月干支口径见正本"),
            "year_lichun": yl,
            "year_lunar": ylu,
            "year_note": "公历年、立春年、农历年同" if same_year
                         else "立春年 " + yl + " · 农历年 " + ylu,
            "year_alt": "同年" if same_year else "立春 " + yl + " / 农历 " + ylu,
            "grade": e.get("evidence_grade") or "—",
            "stats_verified": bool(e.get("stats_verified")),
            "score": (e.get("evaluation") or {}).get("score"),
            "impact_weight": e.get("impact_weight"),
            "contested": bool((e.get("evaluation") or {}).get("contested")),
            "three": three_by_id.get(e["id"]),
            "sources": sources(e),
            "viewer": "index.html?gz=" + (gz.get("year") or "") + "&dim=year",
            "rules": [], "research": [], "review": None, "deduction": None,
        })

    by_id = {r["id"]: r for r in rows}

    def attach(eid, rules=None, research=None, review=None, deduction=None):
        if eid not in by_id:
            return
        r = by_id[eid]
        r["rules"] = rules or []
        r["research"] = research or []
        r["review"] = review
        r["deduction"] = deduction
        c = chain_by_event.get(eid)
        if c:
            r["chain"] = {"title": c["title"], "status": c["status"],
                          "tone": c["tone"], "steps": c["steps"]}

    attach("EVT-0020",
           rules=[{"label": "R10 太岁太乙相格与运爻例", "href": "#node-R10"}],
           research=[{"label": "30-太乙的分野灾象与分层应期.md",
                      "href": "codex-research/30-太乙的分野灾象与分层应期.md"}],
           deduction={"label": "去太乙 A/B/C 面板", "href": "#candidate", "panel": "taiyi"})
    attach("EVT-0182",
           research=[{"label": "01-洪迈《丙午丁未》.md",
                      "href": "codex-research/01-洪迈《丙午丁未》.md"},
                     {"label": "04-北宋君主更替与甲申乙酉.md",
                      "href": "codex-research/04-北宋君主更替与甲申乙酉.md"}],
           deduction={"label": "去实证成果", "href": "#empirical"})
    review_doc = "codex-research/主库复核记录.md"
    attach("EVT-0019", review={
        "label": "主库复核记录 · 《旧唐书·高祖纪》",
        "href": review_doc,
        "note": "原文明确五月甲子即位；可补原始日干支，并注明改元后的追称。",
    })
    attach("EVT-0195", review={
        "label": "主库复核记录 · 《明史·英宗后纪》",
        "href": review_doc,
        "note": "原文明确正月壬午复辟、丙戌改元、丁亥杀于谦与王文；复辟与五日后清洗分列。",
    })

    rows.sort(key=lambda r: (r["dateKey"], r["id"]))
    assert rows, "事件入口不得为空"
    assert any(r["id"] == "EVT-0020" for r in rows)
    years = [int(r["dateKey"][:4]) for r in rows]
    three_meta = dict(dim["meta"])
    three_meta["index_registered"] = sum(
        1 for r in rows if r.get("three") and r["three"].get("turbulence") is not None)
    three_meta["index_total"] = len(rows)
    three_meta["index_score_known"] = sum(1 for r in rows if r.get("score") is not None)
    three_meta["index_impact_known"] = sum(1 for r in rows if r.get("impact_weight") is not None)
    three_meta["total"] = len(events)
    return {
        "criteria": "A 级 · 日精度 · 精确日期",
        "event_total": len(events),
        "total_indexed": len(rows),
        "date_range": "%d–%d" % (min(years), max(years)),
        "default": "EVT-0020",
        "quick": ["EVT-0020", "EVT-0182", "EVT-0195"],
        "date_min": "0001-01-01",
        "date_max": "9999-12-31",
        "three_meta": three_meta,
        "three_axes": dim["axes"],
        "events": rows,
    }


def git_info():
    """读取当前 Git 状态；失败时返回占位，不阻断构建。"""
    def run(args):
        try:
            p = subprocess.run(["git", "-C", ROOT] + args, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, timeout=10)
            return p.stdout.decode("utf-8", "replace").strip() if p.returncode == 0 else ""
        except Exception:
            return ""
    dirty = run(["status", "--porcelain"])
    return {
        "head": run(["rev-parse", "--short", "HEAD"]) or "—",
        "branch": run(["rev-parse", "--abbrev-ref", "HEAD"]) or "—",
        "commit_date": run(["log", "-1", "--format=%cI"]) or "—",
        "dirty": bool(dirty),
        "dirty_files": len([x for x in dirty.splitlines() if x.strip()]),
    }


def FractionStr(s):
    from fractions import Fraction
    return Fraction(s)


def file_sha(rel, n=12):
    h = hashlib.sha256()
    with open(os.path.join(ROOT, rel), "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


def build_audit(core, stats, hyps, candidate, candidate_v02, history_chains, ezx, three_meta):
    local = {}
    external = set()

    def add(href, label):
        if not href:
            return
        if href.startswith("#"):
            return
        if href.startswith("http://") or href.startswith("https://"):
            external.add(href)
            return
        local.setdefault(href, label)

    def add_codex(href, label):
        if href and not href.startswith(("#", "http://", "https://", "codex-research/")):
            href = "codex-research/" + href
        add(href, label)

    for r in core["rules"]:
        add(r.get("原文入口"), "规则 " + r["编号"])
    for c in core["cases"]:
        for key in ("原文入口", "补例原文", "论文"):
            add(c.get(key), "案例 " + c["编号"] + " " + key)
        for key in ("复核数据", "出处"):
            add_codex(c.get(key), "案例 " + c["编号"] + " " + key)
    for h in core["kb_hypotheses"]:
        add_codex(h.get("出处"), "假说 " + h["编号"] + " 出处")
    for h in hyps:
        for ref in h.get("refs", []):
            add(ref.get("href"), "假说 " + h["id"])
    add("codex-research/64-术数学候选理论v0.1.md", "候选理论 v0.1")
    add("codex-research/候选理论v0.1复算.json", "候选理论复算")
    add("codex-research/65-术数学候选理论v0.2.md", "候选理论 v0.2")
    add("codex-research/候选理论v0.2复算.json", "候选理论 v0.2 复算")
    add("codex-research/纳支合冲复算.json", "纳支合冲复算")
    add("codex-research/作用对象与承变复算.json", "作用对象与承变复算")
    add("codex-research/作用对象与承变复算.py", "作用对象与承变复算脚本")
    add("codex-research/生克分流复算.json", "生克分流复算")
    add("research/independent_recheck_20261202.json", "纳支与三合独立复算底稿")
    add("research/DeepSeek独立复算_20261202.md", "纳支与三合独立复算报告")
    add("tools/independent_recheck_20261202.py", "纳支与三合独立复算脚本")
    add("research/h1_countermodels_20261203.json", "H1 竞争模型反例底稿")
    add("research/H1竞争模型与反例_20261203.md", "H1 竞争模型与反例报告")
    add("tools/h1_countermodels_20261203.py", "H1 反例搜索脚本")
    add("research/H1原典案例集_冻结_20260616.json", "H1 冻结协议与规则锚")
    add("research/H1制化闭包_修订_四层_模型比较_裁决_20260616.md", "H1 四层模型裁决")
    add("research/六爻独立验证集_输入_20261203.json", "六爻独立验证输入")
    add("research/六爻独立验证集_答案_20261203.json", "六爻独立验证答案")
    add("research/oracle_eval_20261203.json", "六爻独立验证评价")
    add("research/原典独立验证与模型取舍_20261203.md", "原典独立验证报告")
    add("tools/oracle_eval_20261203.py", "六爻独立验证程序")
    add("research/oracle_cases/原典六爻案例库.json", "Claude 30 条六爻案例库")
    add("research/oracle_cases/原典六爻案例库_留出输入.json", "六爻留出输入")
    add("research/oracle_cases/原典六爻案例库_校勘_20261203.json", "六爻案例校勘")
    add("research/oracle_v2_features_20261203.json", "六爻 v2 自动编码特征")
    add("research/oracle_v2_eval_20261203.json", "六爻 v2 评价")
    add("research/六爻模型修正与留出诊断_20261203.md", "六爻模型修正报告")
    add("tools/sixyao.py", "六爻基础计算模块")
    add("tools/oracle_v2.py", "六爻 v2 自动编码与评价")
    add("tools/test_oracle_v2.py", "六爻 v2 单元测试")
    add("research/oracle_cases/原典六爻案例库_v2_20260616.json", "Claude 订正案例库 v2")
    add("research/oracle_cases/原典六爻案例库_留出输入_v2_20260616.json", "留出输入 v2")
    add("research/oracle_cases/原典六爻案例库_审计报告_v2_20260616.md", "Claude 装卦审计 v2")
    add("research/oracle_cases/订正日志_v2_20260616.json", "Claude 订正日志 v2")
    add("research/oracle_cases/原典六爻案例库_版本冻结_20261203.json", "案例库版本冻结")
    add("research/oracle_v2_v2corpus_features_20261203.json", "v2 订正语料特征")
    add("research/oracle_v2_v2corpus_eval_20261203.json", "v2 订正语料评价")
    add("research/foundations_20261203.json", "共同代数结构底稿")
    add("research/共同代数结构与作用权限_20261203.md", "共同代数结构报告")
    add("tools/foundations_20261203.py", "共同代数结构程序")
    add("research/生克旺衰制化_边界与反例_20260616.md", "生克旺衰边界与反例")
    add("research/竞争理论_状态机关系代数批判与裁决_20260616.md", "竞争理论与裁决")
    add("research/原典复核_卜筮结构与数学派生_20260616.md", "卜筮结构独立复核")
    add("codex-research/35-旺衰制化与救应的适用边界.md", "旺衰制化适用边界")
    add("codex-research/44-有限救应与前瞻检验.md", "有限救应与前瞻检验")
    add("codex-research/49-作用对象中介与观测假说.md", "作用对象中介与观测")
    add("codex-research/61-郁发承制与恢复条件.md", "郁发承制与恢复")
    add("codex-research/63-状态路径周期叠加与恢复.md", "状态路径与恢复")
    add("codex-research/10-相生相胜与旺衰的分层.md", "相生相胜与旺衰分层")
    add("codex-research/11-刑冲合害与关系重叠.md", "刑冲合害与关系重叠")
    add("codex-research/60-易占状态与取辞规则.md", "卦变取辞")
    add("codex-research/象数与运气状态复核.json", "运气状态复核")
    add("codex-research/象数动力复算.json", "象数动力复算")
    add("codex-research/30-太乙的分野灾象与分层应期.md", "玄武门研究链")
    add("codex-research/01-洪迈《丙午丁未》.md", "靖康研究链")
    add("codex-research/04-北宋君主更替与甲申乙酉.md", "靖康计数")
    add("research/E-GT01完整复核.md", "太乙回看复核")
    add("research/E-GT01完整复核.json", "太乙回看算数")
    add("codex-research/太乙成局留出核验数据.json", "太乙 64 行原断")
    add("research/E-TF02_阴遁与六壬范围_20260616.md", "E-TF02 初录")
    add("research/E-TF02_result_20260616.json", "E-TF02 算数")
    add("research/E-TF02_full72_20260616.md", "E-TF02 72 项转录")
    add("research/E-TF02_full72_20260616.json", "E-TF02 72 项算数")
    add("research/E-TF02_metrics_fixed_20260616.json", "E-TF02 指标订正")
    add("research/E-TF02_订正与暂结_20260616.md", "E-TF02 订正说明")
    add("research/E-ZX01_result_20260616.md", "E-ZX01 结果说明")
    add("research/E-ZX01_result_20260616.json", "E-ZX01 算数")
    add("research/E-ZX02_result_20260616.md", "E-ZX02 结果说明")
    add("research/E-ZX02_result_20260616.json", "E-ZX02 算数")
    add("research/E-ZX_审计吸收与结论修正_20260616.md", "E-ZX 结论修正")
    add("codex-research/E-ZX两题口径审计.json", "E-ZX 规格复核")
    add("codex-research/E-ZX02-MADA2010输入.json", "E-ZX02 气候输入")
    add("codex-research/交Claude实证复核.md", "Codex 实证复核")
    add("research/three_dim_extended.json", "事件级过程剧烈度底表")
    add("research/three_dim_extended.md", "事件级过程剧烈度说明")
    add("research/三维评价与影响归属.md", "旧三轴定义与归属")
    add("research/动荡度量_三维修正_20260616.md", "三维修正口径")
    add("research/动荡度量_数据覆盖与功效评估_20260616.md", "动荡度量覆盖评估")
    add("research/turning_points_3d.json", "重大转折三维")
    add("codex-research/主库复核记录.md", "事件入口原典对读")
    add("research/研究状态总表_20260616.md", "研究状态总表")
    for c in history_chains["chains"]:
        for s in c["event"]["sources"]:
            add(s.get("href"), "事件 " + c["event"]["id"])
        for step in c["steps"]:
            for r in step.get("refs", []):
                add(r.get("href"), c["id"] + " " + step["k"])

    missing = []
    for href, label in local.items():
        if not os.path.exists(os.path.join(ROOT, href)):
            missing.append({"href": href, "label": label})

    sources = [
        {
            "path": "events.sample.json", "role": "事件正本",
            "version": "v" + build_meta()["version"],
            "date": build_meta()["generated_at"],
            "counts": "%d 条 · A %d · 已核验 %d" % (
                build_meta()["counts"]["total"],
                build_meta()["counts"]["grade"].get("A", 0),
                build_meta()["counts"].get("stats_verified", 0)),
            "used": "正本元信息与样本口径",
        },
        {
            "path": "research/formal_research_stats.json", "role": "正式统计",
            "version": stats["formal"]["version"],
            "date": "2026-06-16",
            "counts": "有效 %d · A 级 %d · 战争 %d · 地震 %d" % (
                stats["formal"]["n_events_effective"],
                next((c["n"] for c in stats["formal"]["cohorts"] if c["key"] == "VERIFIED"), 0),
                next((t["n"] for t in stats["thematic"] if t["key"] == "war_explicit_841BCE_1911"), 0),
                next((t["n"] for t in stats["thematic"] if t["key"] == "noaa_earthquake_1000_1911"), 0),
            ),
            "used": "主库与专题统计",
        },
        {
            "path": "research/research_stats.json", "role": "早期专题统计",
            "version": "无版本字段", "date": "—",
            "counts": "战争 3735 · 地震 229 · 合计 3964",
            "used": "存档，不混入本页",
        },
        {
            "path": "research/systems_research.json", "role": "早期干支分布",
            "version": "systems_v1_20260616", "date": "2026-06-16",
            "counts": "主库 943",
            "used": "存档，不混入本页",
        },
        {
            "path": "codex-research/术数学核心理论知识库.json", "role": "知识库",
            "version": "更新 " + (core.get("updated_at") or "—"),
            "date": core.get("updated_at") or "—",
            "counts": "%d 规则 · %d 案例 · %d 抽象 · %d 假说" % (
                len(core["rules"]), len(core["cases"]), len(core["math"]),
                len(core["kb_hypotheses"])),
            "used": "图谱、规则与假说",
        },
        {
            "path": "codex-research/候选理论v0.1复算.json", "role": "候选理论 v0.1",
            "version": "v0.1", "date": "2026-12-01",
            "counts": "%d 组投影复算 · %d 对逐年见证" % (
                candidate["checked"]["projections"],
                len(candidate["witnesses"]["one_year_stride_witnesses"])),
            "used": "候选理论交互",
        },
        {
            "path": "codex-research/候选理论v0.2复算.json", "role": "候选理论 v0.2",
            "version": "v0.2", "date": "2026-12-02",
            "counts": "协纪 %d 行 · 六壬 %d 例 · 太乙 C %d/%d" % (
                candidate_v02["checked"]["xieji_rows"],
                candidate_v02["checked"]["liuren_cases"],
                candidate_v02["checked"]["taiyi_any_c"],
                candidate_v02["checked"]["taiyi_self_c"]),
            "used": "协纪六等 / 六壬杜传 / 太乙 A/B/C / 续核摘要",
        },
        {
            "path": "codex-research/太乙成局留出核验数据.json", "role": "太乙 64 行原断",
            "version": "37 批", "date": "2026-06-16",
            "counts": "64 行 · 63 可评分",
            "used": "多数类基准 / 平衡准确率",
        },
        {
            "path": "codex-research/65-术数学候选理论v0.2.md", "role": "候选理论 v0.2 正文",
            "version": "v0.2", "date": "2026-12-02",
            "counts": "六节 · 含修订条件",
            "used": "面板读法与边界",
        },
        {
            "path": "codex-research/纳支合冲复算.json", "role": "纳支合冲复算",
            "version": "64 卦/14 对", "date": "2026-12-02",
            "counts": "64 盘 · 14 单爻对 · 7 例",
            "used": "纳支合冲轻量入口",
        },
        {
            "path": "research/E-TF02_result_20260616.json", "role": "E-TF02 阴遁初录",
            "version": "2026-06-16 初录", "date": "2026-12-02",
            "counts": "N=36 · A 23/31 · B 11/11 · C 26/31",
            "used": "太乙阴遁对照；待第二方盲录",
        },
        {
            "path": "research/E-TF02_阴遁与六壬范围_20260616.md", "role": "E-TF02 初录说明",
            "version": "2026-06-16 初录", "date": "2026-12-02",
            "counts": "36 行 · 两类反例 · 六壬范围",
            "used": "初录边界与待核项",
        },
        {
            "path": "research/E-TF02_full72_20260616.json", "role": "E-TF02 72 项转录",
            "version": "2026-06-16 转录", "date": "2026-12-02",
            "counts": "72 项 · 70 可评分",
            "used": "单人转录原表",
        },
        {
            "path": "research/E-TF02_metrics_fixed_20260616.json", "role": "E-TF02 指标订正",
            "version": "2026-06-16 订正", "date": "2026-12-02",
            "counts": "72 项 · 可判 70 · main/alt",
            "used": "全体准确率 / 平衡准确率 / 覆盖",
        },
        {
            "path": "research/exw01_result_20260616.json", "role": "E-XW01 独立复算",
            "version": "2026-12-02", "date": "2026-12-02",
            "counts": "5/5 读取窗口一致 · 8 格 57 组 · 隔三年 40 组",
            "used": "候选理论独立复验",
        },
        {
            "path": "codex-research/主库复核记录.md", "role": "主库原典复核",
            "version": "2026-06-16", "date": "2026-06-16",
            "counts": "逐条复核记录",
            "used": "事件入口原典对读",
        },
        {
            "path": "research/E-ZX01_result_20260616.json", "role": "E-ZX01 首轮结果",
            "version": "2026-06-16", "date": "2026-12-02",
            "counts": "验证 1200 地区年 · B0 %.4f · 乘积 %.4f" % (
                ezx["z1"]["b0"], ezx["z1"]["product"]),
            "used": "10×12 短层耦合的独立留出",
        },
        {
            "path": "research/E-ZX02_result_20260616.json", "role": "E-ZX02 首轮结果",
            "version": "2026-06-16", "date": "2026-12-02",
            "counts": "验证 1200 地区年 · 独立 %.4f · 连续项 %.4f" % (
                ezx["z2"]["ind"], ezx["z2"]["consec"]),
            "used": "连续干旱压力的独立留出",
        },
        {
            "path": "codex-research/E-ZX两题口径审计.json", "role": "E-ZX 规格复核",
            "version": "2026-12-02", "date": "2026-12-02",
            "counts": "前态分层 232 地区年 · 5 个 60 年块 · 已见首轮",
            "used": "规格敏感性与原口径对照",
        },
        {
            "path": "research/E-ZX_审计吸收与结论修正_20260616.md", "role": "E-ZX 结论修正",
            "version": "2026-06-16", "date": "2026-12-02",
            "counts": "E-ZX01 方向维持 · E-ZX02 撤回证伪改判不可判",
            "used": "结论表述与规格差异说明",
        },
        {
            "path": "codex-research/E-ZX02-MADA2010输入.json", "role": "E-ZX02 气候输入",
            "version": "MADA 2010", "date": "2026-12-02",
            "counts": "534 格点 · 101 路径 11 地区年 / 10 年",
            "used": "干旱路径分母与精度界",
        },
        {
            "path": "research/three_dim_extended.json", "role": "事件级过程剧烈度底表",
            "version": three_meta.get("schema", "three_dim_extended/2"),
            "date": three_meta.get("generated_at", "2026-12-02"),
            "counts": "%d 条 · 过程已登记 %d · 空评分 %d" % (
                three_meta.get("counts", {}).get("rows", 0),
                three_meta.get("counts", {}).get("process_known", 0),
                three_meta.get("counts", {}).get("sign_unknown", 0)),
            "used": "事件级方向 / 规模 / 过程剧烈度" +
                    ("；底表与主库版本需重生成" if three_meta.get("stale") else ""),
        },
        {
            "path": "research/三维评价与影响归属.md", "role": "旧三轴定义与归属",
            "version": "2026-11-30", "date": "2026-11-30",
            "counts": "方向 / 规模 / 过程 · 母子去重",
            "used": "旧三轴口径；动荡维度由三维修正版重定义",
        },
        {
            "path": "research/动荡度量_三维修正_20260616.md", "role": "三维修正口径",
            "version": "三维修正版", "date": "2026-06-16",
            "counts": "方向 / 规模 / 动荡独立；动荡=区域-时间",
            "used": "事件级过程 ≠ 社会动荡的边界",
        },
        {
            "path": "research/动荡度量_数据覆盖与功效评估_20260616.md", "role": "动荡度量覆盖评估",
            "version": "评估稿", "date": "2026-06-16",
            "counts": "数据覆盖 / 功效 / 竞争基准",
            "used": "第 4 节被三维修正版取代",
        },
        {
            "path": "research/研究状态总表_20260616.md", "role": "研究状态总表",
            "version": "2026-06-16", "date": "2026-12-02",
            "counts": "E-XW01 完成 · TF02 初录待盲核 · JD01/FB01 未执行 · ZX01/02 未获支持",
            "used": "命题状态校准",
        },
    ]
    for s in sources:
        if os.path.exists(os.path.join(ROOT, s["path"])):
            s["sha"] = file_sha(s["path"])
        else:
            s["sha"] = "缺失"

    master = build_meta()
    formal = stats["formal"]
    verified = next((c["n"] for c in formal["cohorts"] if c["key"] == "VERIFIED"), None)

    def has_link(rel, target):
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            return False
        with open(p, encoding="utf-8", errors="ignore") as f:
            return target in f.read()

    nav = {
        "index": has_link("index.html", "research.html"),
        "dial": has_link("dial.html", "research.html"),
        "research": has_link("research.html", "index.html") and has_link("research.html", "dial.html"),
    }
    return {
        "built_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "sources": sources,
        "local_refs": len(local),
        "missing": missing,
        "external_refs": len(external),
        "nav": nav,
        "formal_vs_master": {
            "formal": {"n": formal["n_events_effective"], "a": verified},
            "master": {
                "total": master["counts"]["total"],
                "eligible": master["counts"].get("stats_eligible"),
                "verified": master["counts"].get("stats_verified"),
            },
        },
        "candidate_checked": candidate["checked"],
        "candidate_v02_checked": candidate_v02["checked"],
        "git": git_info(),
    }


def build_payload():
    core = build_core()
    stats = build_stats()
    hyps = build_hypotheses(stats, core)
    candidate = build_candidate(core)
    candidate_v02 = build_candidate_v02()
    ezx = build_ezx()
    history_chains = build_history_chains()
    event_entry = build_event_index(history_chains)
    audit = build_audit(core, stats, hyps, candidate, candidate_v02, history_chains, ezx,
                        event_entry["three_meta"])
    payload = {
        "meta": build_meta(),
        "layers": LAYERS,
        "evidence_types": core["evidence_types"],
        "structures": core["structures"],
        "structure_notes": core["structure_notes"],
        "rules": core["rules"],
        "cases": core["cases"],
        "math": core["math"],
        "hypotheses": hyps,
        "deduction": build_deduction(core),
        "nayin": build_nayin(),
        "scope": build_scope(),
        "triad": build_triad(),
        "zhihua": build_zhihua(),
        "oracle": build_oracle(),
        "foundations": build_foundations(),
        "cross_system": build_cross_system(),
        "yunqi_dynamic": build_yunqi_dynamic(),
        "candidate": candidate,
        "candidate_v02": candidate_v02,
        "event_entry": event_entry,
        "three_axes": event_entry.get("three_axes", {}),
        "stats": stats,
        "ezx": ezx,
        "audit": audit,
        "gua_names": GUA_NAMES,
        "notes_index": core["notes_index"],
    }
    return payload


TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<link rel="icon" href="data:,">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>历史干支实验室 · 研究工作台</title>
<style>
  :root {
    --bg: #0b0d11;
    --bg2: #0f1218;
    --panel: #131720;
    --panel2: #181d27;
    --line: #242b37;
    --line2: #303848;
    --text: #e7e2d6;
    --muted: #99a1ae;
    --faint: #6f7887;
    --gold: #c9a96e;
    --gold-soft: #e0c894;
    --gold-dim: #7d6743;
    --jade: #7fa99b;
    --jade-dim: #4f7168;
    --steel: #7f94ad;
    --steel-dim: #4f6076;
    --bronze: #b08a63;
    --bronze-dim: #755c43;
    --mono: "JetBrains Mono", Consolas, "Courier New", monospace;
    --serif: "Noto Serif SC", "Source Han Serif SC", "Songti SC", STSong, SimSun, serif;
  }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  html, body { margin: 0; padding: 0; background: var(--bg); color: var(--text); }
  body {
    font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans SC", system-ui, sans-serif;
    font-size: 14px;
    line-height: 1.75;
    background:
      radial-gradient(1100px 520px at 16% -12%, rgba(201,169,110,.065), transparent 62%),
      radial-gradient(900px 480px at 92% -4%, rgba(127,169,155,.045), transparent 58%),
      var(--bg);
  }
  h1, h2, h3, h4, .serif { font-family: var(--serif); font-weight: 500; }
  a { color: var(--gold); text-decoration: none; }
  a:hover { text-decoration: underline; text-underline-offset: 3px; }
  button { font: inherit; }
  .mono { font-family: var(--mono); }
  .fine { color: var(--faint); font-size: 11.5px; line-height: 1.8; }
  .muted { color: var(--muted); }
  .wrap { max-width: 1220px; margin: 0 auto; padding: 0 22px; }

  .topline { border-bottom: 1px solid var(--line); }
  .topbar { max-width: 1220px; margin: 0 auto; padding: 13px 22px; display: flex; align-items: center; gap: 18px; }
  .brand { font-family: var(--serif); font-size: 15px; letter-spacing: .16em; color: var(--gold); }
  .brand small { font-family: var(--mono); font-size: 10px; letter-spacing: .12em; color: var(--faint); margin-left: 10px; }
  .nav { margin-left: auto; display: flex; gap: 18px; font-size: 12.5px; }
  .nav a { color: var(--muted); }
  .nav a:hover { color: var(--gold); text-decoration: none; }

  .hero { max-width: 1220px; margin: 0 auto; padding: 54px 22px 34px; display: grid; grid-template-columns: 1.45fr .8fr; gap: 44px; align-items: end; }
  .eyebrow { font-family: var(--mono); font-size: 10.5px; letter-spacing: .22em; color: var(--gold-dim); text-transform: uppercase; }
  .hero h1 { font-size: clamp(34px, 4.4vw, 54px); line-height: 1.14; margin: 12px 0 16px; letter-spacing: .06em; }
  .hero h1 .thin { color: var(--muted); }
  .lead { color: var(--muted); max-width: 660px; font-size: 14px; }
  .lead b { color: #d9d3c4; font-weight: 500; }
  .hero-side { border-left: 1px solid var(--line); padding-left: 26px; }
  .hero-note { color: var(--faint); font-size: 11.5px; margin-bottom: 14px; }
  .hero-stat { display: flex; align-items: baseline; gap: 10px; padding: 7px 0; border-bottom: 1px solid rgba(36,43,55,.7); }
  .hero-stat:last-child { border-bottom: 0; }
  .hero-stat .n { font-family: var(--serif); font-size: 22px; color: var(--gold-soft); min-width: 42px; text-align: right; }
  .hero-stat .k { color: var(--muted); font-size: 12px; }
  .hero-stat .k em { display: block; color: var(--faint); font-style: normal; font-size: 10.5px; }

  .layers { max-width: 1220px; margin: 0 auto; padding: 0 22px; }
  .layers-inner { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px; background: var(--line); border: 1px solid var(--line); }
  .layer { background: var(--bg2); padding: 14px 16px 13px; }
  .layer .tag { display: inline-block; font-size: 10.5px; letter-spacing: .08em; border: 1px solid; border-radius: 999px; padding: 1px 8px; }
  .layer.classic .tag { color: var(--gold); border-color: var(--gold-dim); }
  .layer.math .tag { color: var(--jade); border-color: var(--jade-dim); }
  .layer.hypothesis .tag { color: var(--steel); border-color: var(--steel-dim); }
  .layer.empirical .tag { color: var(--bronze); border-color: var(--bronze-dim); }
  .layer h3 { font-size: 14px; margin: 8px 0 3px; color: #ddd7c8; }
  .layer p { margin: 0; color: var(--faint); font-size: 11px; line-height: 1.6; }

  .tabs { position: sticky; top: 0; z-index: 30; margin-top: 30px; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); background: rgba(11,13,17,.86); backdrop-filter: blur(12px); }
  .tabs-inner { max-width: 1220px; margin: 0 auto; padding: 0 22px; display: flex; gap: 4px; overflow-x: auto; }
  .tabs a { flex: none; padding: 13px 14px 11px; font-size: 12.5px; color: var(--muted); border-bottom: 2px solid transparent; }
  .tabs a:hover { color: var(--gold-soft); text-decoration: none; }
  .tabs a.on { color: var(--gold); border-bottom-color: var(--gold); }
  .tabs .idx { font-family: var(--mono); font-size: 9.5px; color: var(--faint); margin-right: 6px; }

  .section { max-width: 1220px; margin: 0 auto; padding: 54px 22px 16px; scroll-margin-top: 58px; }
  .sec-head { display: grid; grid-template-columns: 58px minmax(0, 1fr) auto; gap: 18px; align-items: start; border-top: 1px solid var(--line); padding-top: 26px; }
  .sec-index { font-family: var(--mono); font-size: 10.5px; letter-spacing: .18em; color: var(--gold-dim); padding-top: 7px; }
  .sec-title h2 { font-size: 27px; margin: 0 0 6px; letter-spacing: .08em; }
  .sec-desc { color: var(--muted); max-width: 820px; font-size: 13px; margin: 0; }
  .sec-desc b { color: #d4cec0; font-weight: 500; }
  .sec-layer { font-size: 10.5px; color: var(--faint); border: 1px solid var(--line); padding: 2px 9px; border-radius: 999px; white-space: nowrap; }

  .subtabs { display: flex; flex-wrap: wrap; gap: 2px; margin: 24px 0 18px; border-bottom: 1px solid var(--line); }
  .subtabs button { background: none; border: 0; border-bottom: 1px solid transparent; color: var(--muted); padding: 9px 13px; cursor: pointer; font-size: 12.5px; }
  .subtabs button:hover { color: var(--gold-soft); }
  .subtabs button.on { color: var(--gold); border-bottom-color: var(--gold); }
  .panel { display: none; }
  .panel.on { display: block; }

  .graph-toolbar { display: flex; flex-wrap: wrap; gap: 7px; align-items: center; margin: 24px 0 14px; }
  .chip { background: transparent; border: 1px solid var(--line); color: var(--muted); padding: 4px 10px; border-radius: 999px; font-size: 11.5px; cursor: pointer; white-space: nowrap; }
  .chip:hover { color: var(--gold-soft); border-color: var(--gold-dim); }
  .chip.on { color: var(--gold); border-color: var(--gold-dim); background: rgba(201,169,110,.08); }
  .search-wrap { margin-left: auto; position: relative; }
  .search-wrap input { width: 280px; background: var(--panel2); border: 1px solid var(--line); color: var(--text); padding: 7px 11px; border-radius: 5px; font-size: 12px; outline: none; }
  .search-wrap input:focus { border-color: var(--gold-dim); }
  .search-results { position: absolute; top: calc(100% + 4px); right: 0; width: 360px; max-height: 330px; overflow: auto; background: var(--panel2); border: 1px solid var(--line2); border-radius: 6px; z-index: 40; display: none; box-shadow: 0 16px 40px rgba(0,0,0,.45); }
  .search-results.on { display: block; }
  .search-item { padding: 8px 12px; border-bottom: 1px solid var(--line); cursor: pointer; font-size: 12px; color: var(--muted); }
  .search-item:last-child { border-bottom: 0; }
  .search-item:hover { background: rgba(201,169,110,.07); color: var(--text); }
  .search-item b { color: var(--gold-soft); font-weight: 500; font-family: var(--mono); font-size: 11px; margin-right: 8px; }

  .graph-grid { display: grid; grid-template-columns: minmax(0, 1.55fr) minmax(330px, .85fr); gap: 18px; }
  .graph-stage { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 6px; overflow-x: auto; }
  .graph-stage svg { width: 100%; min-width: 720px; height: auto; display: block; }
  .gnode { cursor: pointer; }
  .gnode rect { fill: #171c25; stroke: #2b3341; stroke-width: 1; }
  .gnode:hover rect { stroke: var(--gold-dim); }
  .gnode.sel rect { stroke: var(--gold); fill: #1d212b; }
  .gnode .nid { fill: var(--gold); font-family: var(--mono); font-size: 9.5px; letter-spacing: .06em; }
  .gnode .nt { fill: #ddd7c8; font-size: 11.5px; }
  .gnode .ns { fill: #77808f; font-size: 9.5px; }
  .gedge { fill: none; stroke: #2a3240; stroke-width: 1.1; }
  .gedge.rule { stroke: rgba(201,169,110,.34); }
  .gedge.right { stroke: rgba(127,169,155,.34); }
  .gedge.active { stroke: var(--gold); stroke-width: 1.7; }
  .gcol { fill: #6f7887; font-size: 10px; letter-spacing: .16em; }
  .hub rect { fill: #1a1e27; stroke: var(--gold-dim); }
  .hub .hid { fill: var(--gold); font-family: var(--mono); font-size: 12px; letter-spacing: .08em; }
  .hub .ht { fill: #e2dccd; font-family: var(--serif); font-size: 16px; letter-spacing: .16em; }
  .hub .hs { fill: var(--faint); font-size: 9.5px; }

  .detail { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 20px 22px; max-height: 660px; overflow: auto; position: sticky; top: 64px; }
  .detail::-webkit-scrollbar { width: 8px; }
  .detail::-webkit-scrollbar-thumb { background: #2a3240; border-radius: 4px; }
  .pill { display: inline-block; font-size: 10.5px; letter-spacing: .08em; color: var(--gold); border: 1px solid var(--gold-dim); border-radius: 999px; padding: 1px 9px; }
  .detail h3 { font-size: 20px; margin: 10px 0 4px; line-height: 1.45; letter-spacing: .03em; }
  .detail .sub { color: var(--faint); font-size: 11.5px; margin-bottom: 14px; }
  .detail h4 { font-size: 12px; color: #d3cdbf; margin: 18px 0 7px; letter-spacing: .06em; }
  .detail p { margin: 6px 0 10px; color: #c8c2b4; font-size: 12.5px; }
  .kv { display: grid; grid-template-columns: 76px minmax(0, 1fr); gap: 7px 13px; margin: 10px 0 4px; }
  .kv dt { color: var(--faint); font-size: 11px; padding-top: 2px; }
  .kv dd { margin: 0; color: #d4cec0; font-size: 12.5px; }
  .block { border-top: 1px solid var(--line); margin-top: 16px; padding-top: 4px; }
  .notice { border-left: 2px solid var(--bronze-dim); background: rgba(176,138,99,.055); padding: 9px 12px; color: #cbbfa9; font-size: 12px; border-radius: 0 4px 4px 0; margin: 10px 0; }
  .notice.jade { border-left-color: var(--jade-dim); background: rgba(127,169,155,.05); color: #b7c7c1; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 6px 0 2px; }
  .node-chip { background: transparent; border: 1px solid var(--line2); color: var(--muted); padding: 2px 8px; border-radius: 4px; font-size: 11px; cursor: pointer; font-family: var(--mono); }
  .node-chip:hover { color: var(--gold-soft); border-color: var(--gold-dim); }
  .node-chip.case { font-family: inherit; }
  .refs { display: flex; flex-wrap: wrap; gap: 4px 14px; }
  .refs a { font-size: 11.5px; overflow-wrap: anywhere; }
  .output-table { width: 100%; border-collapse: collapse; margin: 8px 0 2px; }
  .output-table th { text-align: left; vertical-align: top; font-weight: 400; color: var(--faint); font-size: 11px; padding: 4px 10px 4px 0; width: 42%; border-bottom: 1px solid var(--line); }
  .output-table td { color: #cfc9bb; font-size: 11.5px; padding: 4px 0; border-bottom: 1px solid var(--line); }
  .src-list { margin: 0; padding: 0; list-style: none; }
  .src-list li { font-size: 11.5px; color: #bdb7a9; padding: 3px 0; }
  .src-list li::before { content: "·"; color: var(--gold-dim); margin-right: 7px; }

  .ded-grid { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(320px, .75fr); gap: 18px; align-items: start; }
  .panel-box { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 18px; }
  .panel-box h3 { font-size: 16px; margin: 0 0 4px; }
  .controls { display: flex; flex-wrap: wrap; align-items: center; gap: 10px 14px; margin: 10px 0 14px; }
  .controls label { color: var(--faint); font-size: 11.5px; }
  select { background: var(--panel2); color: var(--text); border: 1px solid var(--line); border-radius: 5px; padding: 6px 9px; font-size: 12px; outline: none; max-width: 220px; }
  select:focus { border-color: var(--gold-dim); }
  input[type=range] { accent-color: var(--gold); width: 230px; }
  .ghost { background: transparent; color: var(--muted); border: 1px solid var(--line); border-radius: 5px; padding: 5px 10px; font-size: 11.5px; cursor: pointer; }
  .ghost:hover { color: var(--gold); border-color: var(--gold-dim); }
  .ghost.on { color: var(--gold); border-color: var(--gold-dim); background: rgba(201,169,110,.07); }

  .msg-grid { display: grid; grid-template-columns: repeat(6, 1fr); gap: 7px; }
  .msg-card { background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 10px 4px 8px; cursor: pointer; text-align: center; color: #bbb5a7; }
  .msg-card:hover { border-color: var(--gold-dim); }
  .msg-card.on { border-color: var(--gold); background: rgba(201,169,110,.075); color: var(--text); }
  .glyph { display: block; color: currentColor; }
  .glyph rect { fill: currentColor; }
  .msg-card .glyph { width: 36px; height: 36px; margin: 0 auto 6px; color: #a49d8d; }
  .msg-card.on .glyph { color: var(--gold-soft); }
  .msg-card .nm { display: block; font-family: var(--serif); font-size: 15px; color: #ded8c9; line-height: 1.3; }
  .msg-card .br { display: block; font-family: var(--mono); font-size: 9.5px; color: var(--faint); }
  .chart-box { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 14px; margin-top: 10px; }
  .chart-box svg { width: 100%; height: auto; display: block; }
  .msg-detail { display: grid; grid-template-columns: 108px minmax(0, 1fr); gap: 18px; background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 20px; }
  .msg-detail .glyph { width: 100px; height: 100px; color: var(--gold); }
  .msg-detail h3 { font-size: 28px; margin: 0 0 4px; letter-spacing: .1em; }
  .msg-detail .phase { font-family: var(--mono); font-size: 10.5px; color: var(--gold-dim); letter-spacing: .12em; }
  .msg-detail .kv { grid-template-columns: 64px minmax(0, 1fr); }

  .path-view { margin-top: 8px; }
  .path-layout { display: grid; grid-template-columns: minmax(0, 1.55fr) minmax(260px, .75fr); gap: 18px; align-items: start; }
  .path-aside { background: var(--panel2); border: 1px solid var(--line); border-radius: 6px; padding: 14px 16px; }
  .path-aside h4 { margin: 0 0 6px; font-family: var(--mono); font-size: 10.5px; color: var(--gold-dim); letter-spacing: .1em; font-weight: 400; }
  .path-aside p { margin: 0 0 8px; color: #bdb7a9; font-size: 11.5px; }
  @media (max-width: 900px) { .path-layout { grid-template-columns: 1fr; } }
  .ny-controls { gap: 8px 14px; }
  .ny-line-btns { display: flex; flex-wrap: wrap; gap: 4px; }
  .ny-line { background: transparent; border: 1px solid var(--line); color: var(--muted); border-radius: 4px; padding: 4px 8px; font-size: 11px; cursor: pointer; }
  .ny-line:hover { color: var(--gold-soft); border-color: var(--gold-dim); }
  .ny-line.on { color: var(--gold); border-color: var(--gold-dim); background: rgba(201,169,110,.08); }
  .ny-layout { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(240px, .75fr); gap: 16px; align-items: start; margin-top: 12px; }
  .ny-pair { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  .ny-card { background: var(--panel2); border: 1px solid var(--line); border-radius: 6px; padding: 10px 12px; min-width: 0; }
  .ny-card h4 { margin: 0; font-size: 14px; color: #ded8c9; }
  .ny-card .sub { color: var(--faint); font-size: 10.5px; }
  .ny-table { width: 100%; border-collapse: collapse; margin-top: 8px; font-size: 11px; }
  .ny-table th { color: var(--faint); font-weight: 400; font-size: 10px; padding: 4px 5px; border-bottom: 1px solid var(--line); text-align: center; }
  .ny-table td { padding: 4px 5px; border-bottom: 1px solid var(--line); text-align: center; color: #d3cdbf; }
  .ny-table tr.moving { background: rgba(201,169,110,.07); }
  .ny-table td.pos { color: var(--faint); font-family: var(--mono); }
  .ny-rel.he { color: var(--gold-soft); }
  .ny-rel.chong { color: var(--bronze); }
  .ny-rel.none { color: var(--faint); }
  .ny-whole { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; font-size: 11px; color: var(--muted); }
  .ny-whole b { color: var(--gold-soft); font-weight: 500; }
  .ny-side { background: var(--panel2); border: 1px solid var(--line); border-radius: 6px; padding: 12px 14px; }
  .ny-side h4 { margin: 0 0 6px; font-family: var(--mono); font-size: 10.5px; color: var(--gold-dim); letter-spacing: .1em; font-weight: 400; }
  .ny-side p { margin: 0 0 8px; color: #bdb7a9; font-size: 11.5px; line-height: 1.75; }
  .ny-case { margin-top: 12px; border-top: 1px solid var(--line); padding-top: 10px; }
  .ny-case-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .ny-case-card { background: var(--bg2); border: 1px solid var(--line); border-radius: 6px; padding: 9px 11px; }
  .ny-case-card .k { color: var(--gold-dim); font-family: var(--mono); font-size: 10px; letter-spacing: .08em; }
  .ny-case-card p { margin: 4px 0 0; color: var(--muted); font-size: 11px; line-height: 1.7; }
  .sc-controls { display: flex; flex-wrap: wrap; gap: 10px 16px; align-items: center; margin-top: 12px; }
  .sc-switches { display: flex; flex-wrap: wrap; gap: 6px; }
  .sc-switch { background: transparent; border: 1px solid var(--line); color: var(--muted); border-radius: 5px; padding: 6px 10px; font-size: 11px; cursor: pointer; text-align: left; }
  .sc-switch b { display: block; color: #ded8c9; font-family: var(--mono); font-size: 10px; letter-spacing: .08em; font-weight: 400; }
  .sc-switch.on { border-color: var(--gold-dim); background: rgba(201,169,110,.09); color: var(--gold-soft); }
  .sc-switch.on b { color: var(--gold); }
  .sc-switch.locked { opacity: .7; }
  .sc-layout { display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(250px, .8fr); gap: 16px; align-items: start; margin-top: 12px; }
  .sc-read { background: var(--panel2); border: 1px solid var(--line); border-radius: 6px; padding: 14px 16px; }
  .sc-read .q { font-family: var(--mono); font-size: 34px; color: var(--gold); line-height: 1.1; }
  .sc-read .q.off { color: var(--faint); }
  .sc-read .lab { color: var(--muted); font-size: 12px; margin-top: 2px; }
  .sc-formula { margin-top: 10px; font-family: var(--mono); font-size: 11.5px; color: #c8c1b2; }
  .sc-path { display: grid; grid-template-columns: 1fr auto 1fr; gap: 8px; align-items: center; margin-top: 12px; }
  .sc-node { border: 1px solid var(--line); border-radius: 6px; padding: 8px; text-align: center; background: var(--bg2); font-size: 12px; color: #ded8c9; }
  .sc-node .s { display: block; color: var(--faint); font-size: 10px; }
  .sc-edge { color: var(--faint); font-size: 10.5px; text-align: center; line-height: 1.6; }
  .sc-flags { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
  .sc-flag { border: 1px solid var(--line); border-radius: 999px; padding: 3px 8px; font-size: 10.5px; color: var(--faint); }
  .sc-flag.on { color: var(--gold-soft); border-color: var(--gold-dim); }
  .sc-flag.off { text-decoration: line-through; opacity: .7; }
  .sc-side { background: var(--panel2); border: 1px solid var(--line); border-radius: 6px; padding: 12px 14px; }
  .sc-side h4 { margin: 0 0 6px; font-family: var(--mono); font-size: 10.5px; color: var(--gold-dim); letter-spacing: .1em; font-weight: 400; }
  .sc-side p { margin: 0 0 8px; color: #bdb7a9; font-size: 11.5px; line-height: 1.75; }
  .sc-block { margin-top: 16px; border-top: 1px solid var(--line); padding-top: 12px; }
  .sc-block h4 { margin: 0 0 4px; font-size: 12px; color: #ded8c9; font-weight: 500; }
  .sc-table { width: 100%; border-collapse: collapse; font-size: 10.5px; }
  .sc-table th { color: var(--faint); font-weight: 400; font-size: 10px; padding: 5px; border-bottom: 1px solid var(--line); text-align: left; }
  .sc-table td { padding: 5px; border-bottom: 1px solid var(--line); color: #d3cdbf; vertical-align: top; }
  .sc-table tbody tr { cursor: pointer; }
  .sc-table tbody tr:hover td { background: rgba(201,169,110,.05); }
  .sc-table tbody tr.on td { background: rgba(201,169,110,.09); }
  .sc-bits { font-family: var(--mono); letter-spacing: .12em; }
  .sc-hit { color: var(--gold-soft); }
  .sc-miss { color: var(--bronze); }
  .sc-compare { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
  .sc-compare span { border: 1px solid var(--line); border-radius: 5px; padding: 4px 8px; font-size: 10.5px; color: var(--muted); }
  .sc-compare b { color: var(--gold-soft); font-weight: 500; }
  .sc-order-out { margin-top: 10px; font-family: var(--mono); font-size: 11px; color: #c8c1b2; line-height: 1.9; }
  .sc-order-out .bad { color: var(--bronze); }
  .sc-relay-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 8px; }
  .sc-sub { margin: 14px 0 6px; font-size: 11px; color: var(--muted); font-weight: 500; }
  .sc-relay-note { margin-top: 8px; color: var(--muted); font-size: 11px; line-height: 1.75; }
  .sc-chain { margin-top: 10px; font-family: var(--mono); font-size: 11px; color: var(--gold-soft); }
  .sc-chain .arrow { color: var(--faint); margin: 0 6px; }
  .sc-table tr.disc td { background: rgba(201,169,110,.09); }
  #scCases table, #scRelayCases table { min-width: 640px; }
  #scRelayPaths table, #scRelayModels table { min-width: 360px; }
  .tj-controls { gap: 8px 12px; }
  .tj-result { margin-top: 10px; padding: 12px 14px; border: 1px solid var(--line); border-radius: 6px; background: var(--panel2); font-size: 12px; line-height: 1.8; color: #c8c1b2; }
  .tj-result b { color: var(--gold-soft); font-weight: 500; }
  .tj-grid { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(240px, .75fr); gap: 16px; margin-top: 12px; align-items: start; }
  #tjPairs table { min-width: 620px; }
  .zh-controls { gap: 8px 12px; }
  .zh-flags { display: flex; flex-wrap: wrap; gap: 8px 14px; margin-top: 10px; color: var(--muted); font-size: 11.5px; }
  .zh-flags label { display: inline-flex; align-items: center; gap: 5px; cursor: pointer; }
  .zh-steps { margin-top: 12px; border-top: 1px solid var(--line); }
  .zh-step { display: grid; grid-template-columns: 92px 76px 1fr; gap: 10px; padding: 8px 0; border-bottom: 1px solid var(--line); font-size: 11.5px; color: #c8c1b2; }
  .zh-step .k { color: var(--gold-dim); font-family: var(--mono); font-size: 10px; letter-spacing: .06em; }
  .zh-step .s { font-family: var(--mono); font-size: 10.5px; }
  .zh-step .s.ok { color: var(--jade); }
  .zh-step .s.block { color: var(--bronze); }
  .zh-step .s.unknown { color: var(--faint); }
  .zh-step .n { color: var(--muted); line-height: 1.65; }
  .zh-verdict { margin-top: 12px; padding: 12px 14px; border: 1px solid var(--line); border-radius: 6px; background: var(--panel2); font-size: 13px; line-height: 1.8; color: #ded8c9; }
  .zh-verdict b { color: var(--gold-soft); font-weight: 500; }
  .zh-verdict .fine { display: block; margin-top: 4px; }
  .or-layout { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(240px, .75fr); gap: 16px; margin-top: 12px; align-items: start; }
  .or-answer { margin-top: 10px; padding: 10px 12px; border: 1px dashed var(--bronze-dim); border-radius: 6px; background: rgba(176,138,99,.05); font-size: 11.5px; line-height: 1.75; color: #cbbfa9; }
  .or-hidden { margin-top: 10px; padding: 10px 12px; border: 1px dashed var(--line); border-radius: 6px; color: var(--faint); font-size: 11.5px; }
  .evidence-strip { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0 2px; }
  .ev-tag { font-size: 9.5px; border: 1px solid; border-radius: 999px; padding: 0 7px; line-height: 17px; }
  .ev-tag.rule { color: var(--gold); border-color: var(--gold-dim); }
  .ev-tag.math { color: var(--jade); border-color: var(--jade-dim); }
  .ev-tag.text { color: var(--steel); border-color: var(--steel-dim); }
  .ev-tag.hyp { color: var(--bronze); border-color: var(--bronze-dim); }
  .ev-tag.none { color: var(--faint); border-color: var(--line2); }
  @media (max-width: 900px) {
    .ny-layout { grid-template-columns: 1fr; }
    .ny-pair, .ny-case-grid { grid-template-columns: 1fr; }
    .sc-layout, .sc-relay-grid, .tj-grid { grid-template-columns: 1fr; }
    .zh-step { grid-template-columns: 72px 60px 1fr; }
    .or-layout { grid-template-columns: 1fr; }
  }
  .path-stats { display: flex; flex-wrap: wrap; gap: 8px 22px; color: var(--muted); font-size: 12px; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); padding: 10px 0; margin: 12px 0 16px; }
  .path-stats b { color: var(--gold-soft); font-family: var(--mono); font-weight: 400; }
  .path-flow { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
  .path-step { background: var(--panel2); border: 1px solid var(--line); border-radius: 6px; padding: 8px 10px; text-align: center; min-width: 76px; }
  .path-step .glyph { width: 40px; height: 40px; margin: 0 auto 4px; color: #b9b2a2; }
  .path-step .nm { display: block; font-family: var(--serif); font-size: 13px; color: #ddd7c8; }
  .path-step .bits { display: block; font-family: var(--mono); font-size: 9px; color: var(--faint); }
  .path-step.goal { border-color: var(--gold-dim); }
  .path-step.goal .glyph { color: var(--gold); }
  .arrow { color: var(--gold-dim); font-family: var(--mono); font-size: 14px; }
  .moves { margin-top: 12px; color: var(--muted); font-size: 12px; }

  .yq-grid { display: grid; grid-template-columns: repeat(10, 1fr); gap: 4px; }
  .yq-cell { background: var(--panel); border: 1px solid var(--line); border-radius: 4px; padding: 6px 2px; text-align: center; font-family: var(--serif); font-size: 12px; color: var(--muted); cursor: pointer; }
  .yq-cell:hover { border-color: var(--gold-dim); }
  .yq-cell.has { color: var(--gold-soft); border-color: var(--gold-dim); }
  .yq-cell.on { background: var(--gold); color: #15120c; border-color: var(--gold); }
  .yq-summary { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1px; background: var(--line); border: 1px solid var(--line); margin: 12px 0 14px; }
  .yqd-strip { display: flex; height: 32px; border: 1px solid var(--line); border-radius: 4px; overflow: hidden; margin: 10px 0 12px; }
  .yqd-strip .seg { display: flex; align-items: center; justify-content: center; min-width: 18px; border-right: 1px solid var(--line); background: var(--panel2); color: var(--muted); font-family: var(--mono); font-size: 9.5px; cursor: pointer; }
  .yqd-strip .seg:last-child { border-right: 0; }
  .yqd-strip .seg.pre { background: rgba(201,169,110,.13); color: var(--faint); }
  .yqd-strip .seg.on { background: var(--gold); color: #15120c; }
  .yq-summary .cell { background: var(--panel2); padding: 10px 12px; }
  .yq-summary .k { color: var(--faint); font-size: 10.5px; }
  .yq-summary .v { color: var(--gold-soft); font-family: var(--serif); font-size: 18px; }
  .yq-summary .s { color: var(--muted); font-size: 10.5px; }
  .yq-steps { width: 100%; border-collapse: collapse; }
  .yq-steps th { text-align: left; font-weight: 400; color: var(--faint); font-size: 10.5px; padding: 6px 8px; border-bottom: 1px solid var(--line2); }
  .yq-steps td { padding: 6px 8px; border-bottom: 1px solid var(--line); font-size: 12px; color: #d3cdbf; }
  .yq-steps tr.step3 td { background: rgba(201,169,110,.055); }
  .yq-steps td.mono { font-family: var(--mono); font-size: 11px; color: var(--muted); }
  .legend-inline { display: flex; flex-wrap: wrap; gap: 4px 14px; color: var(--faint); font-size: 10.5px; }

  .cycle-stage { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 12px; overflow-x: auto; }
  .cycle-stage svg { width: 100%; min-width: 760px; height: auto; display: block; }
  .cycle-detail { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px; background: var(--line); border: 1px solid var(--line); margin: 14px 0; }
  .cycle-detail .cell { background: var(--panel2); padding: 10px 12px; }
  .cycle-detail .k { color: var(--faint); font-size: 10.5px; }
  .cycle-detail .v { color: var(--gold-soft); font-family: var(--serif); font-size: 18px; }
  .cycle-detail .s { color: var(--muted); font-size: 10.5px; }
  .mech-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1px; background: var(--line); border: 1px solid var(--line); margin-top: 10px; }
  .mech-card { background: var(--panel2); padding: 10px 12px; min-width: 0; }
  .mech-card .k { color: var(--gold-dim); font-size: 10.5px; letter-spacing: .08em; }
  .mech-card p { margin: 4px 0 0; color: var(--muted); font-size: 11px; line-height: 1.7; }

  .delay-chart { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 12px; margin-top: 12px; }
  .delay-chart svg { width: 100%; height: auto; display: block; }
  .delay-readout { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 12px; }
  .delay-readout .box { background: var(--panel2); border: 1px solid var(--line); border-radius: 6px; padding: 12px 14px; }
  .delay-readout .box h4 { margin: 0 0 4px; font-family: var(--mono); font-size: 10.5px; color: var(--gold-dim); letter-spacing: .1em; }
  .delay-readout .box p { margin: 0; color: #c8c2b4; font-size: 12px; }
  .delay-readout .box .v { font-family: var(--mono); color: var(--gold-soft); }

  .phase-stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px; background: var(--line); border: 1px solid var(--line); margin: 12px 0; }
  .phase-stats .cell { background: var(--panel2); padding: 9px 11px; }
  .phase-stats .k { color: var(--faint); font-size: 10px; }
  .phase-stats .v { color: var(--gold-soft); font-family: var(--serif); font-size: 18px; }
  .phase-stats .s { color: var(--muted); font-size: 10px; }
  .ph-grid { display: grid; grid-template-columns: repeat(10, 1fr); gap: 3px; }
  .ph-cell { background: var(--panel); border: 1px solid var(--line); border-radius: 3px; padding: 5px 1px; text-align: center; font-family: var(--serif); font-size: 10.5px; color: var(--muted); cursor: pointer; }
  .ph-cell:hover { border-color: var(--gold-dim); }
  .ph-cell.start { background: var(--gold); border-color: var(--gold); color: #15120c; }
  .ph-cell.cand { border-color: var(--jade); color: #bfd7cf; background: rgba(127,169,155,.11); }
  .ph-cell.out { opacity: .42; }
  .ph-note { border-top: 1px solid var(--line); padding: 7px 0; font-size: 11px; color: #bdb7a9; }
  .ph-note:first-of-type { border-top: 0; }
  .ph-note b { color: var(--gold-soft); font-weight: 400; }
  .mini-chart { margin-top: 8px; }
  .mini-chart svg { width: 100%; height: auto; display: block; }

  .red-card { position: relative; }
  .red-card .grp { display: block; font-family: var(--mono); font-size: 9px; color: var(--faint); }
  .red-card.dim { opacity: .3; }
  .red-card.g0 { border-left: 2px solid var(--gold); }
  .red-card.g1 { border-left: 2px solid var(--jade); }
  .red-card.g2 { border-left: 2px solid var(--steel); }
  .red-card.g3 { border-left: 2px solid var(--bronze); }
  .red-group-list { display: grid; gap: 4px; margin-top: 8px; }
  .red-group { display: flex; gap: 8px; align-items: baseline; border-top: 1px solid var(--line); padding: 5px 0; font-size: 11.5px; color: var(--muted); }
  .red-group .gid { font-family: var(--mono); color: var(--gold-dim); font-size: 10px; min-width: 28px; }
  .red-group .gn { color: #d8d2c4; font-family: var(--serif); }

  .scope-layout { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(300px, .75fr); gap: 18px; align-items: start; }
  .scope-flow { display: grid; grid-template-columns: 1fr auto 1fr auto 1fr; gap: 7px; align-items: stretch; margin-top: 14px; }
  .scope-card { background: var(--panel2); border: 1px solid var(--line); border-radius: 6px; padding: 12px 11px; min-height: 120px; }
  .scope-card h4 { margin: 0 0 7px; font-family: var(--serif); font-size: 14px; color: #ddd7c8; }
  .scope-card .st { display: inline-block; border: 1px solid; border-radius: 999px; padding: 0 7px; font-size: 10px; margin-bottom: 7px; }
  .scope-card.allow { border-color: var(--jade-dim); }
  .scope-card.allow .st { color: var(--jade); border-color: var(--jade-dim); }
  .scope-card.limited { border-color: var(--gold-dim); }
  .scope-card.limited .st { color: var(--gold-soft); border-color: var(--gold-dim); }
  .scope-card.deny { border-color: var(--bronze-dim); }
  .scope-card.deny .st { color: var(--bronze); border-color: var(--bronze-dim); }
  .scope-card.unknown .st { color: var(--steel); border-color: var(--steel-dim); }
  .scope-card p { margin: 0; color: var(--muted); font-size: 10.5px; line-height: 1.65; }
  .scope-arrow { display: flex; flex-direction: column; justify-content: center; align-items: center; gap: 3px; color: var(--faint); font-size: 9px; text-align: center; min-width: 46px; }
  .scope-arrow .a { font-family: var(--mono); font-size: 16px; }
  .scope-arrow.invalid { color: var(--bronze); }
  .scope-warning { border-left: 2px solid var(--bronze-dim); background: rgba(176,138,99,.06); padding: 8px 11px; color: #cbbfa9; font-size: 11.5px; border-radius: 0 4px 4px 0; margin-top: 10px; }
  .switch { display: inline-flex; align-items: center; gap: 6px; color: var(--muted); font-size: 11.5px; cursor: pointer; }

  .rec-flow { display: flex; flex-direction: column; gap: 10px; margin-top: 16px; }
  .rec-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .rec-node { width: 46px; height: 46px; border: 1px solid var(--line2); border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-family: var(--mono); font-size: 15px; color: var(--muted); }
  .rec-node.in { border-color: var(--jade); background: rgba(127,169,155,.1); color: var(--jade); }
  .rec-node.target { outline: 1px solid var(--gold-dim); outline-offset: 2px; }
  .rec-node.dim { opacity: .3; }
  .rec-arrow { color: var(--faint); font-family: var(--mono); font-size: 14px; }
  .rec-legend { display: flex; gap: 14px; flex-wrap: wrap; color: var(--faint); font-size: 10.5px; margin-top: 10px; }

  /* 认识术数 · 历史链 · 术语 */
  .learn-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 20px 0 6px; }
  .learn-card { display: block; background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 17px 18px 15px; color: inherit; }
  .learn-card:hover { border-color: var(--gold-dim); text-decoration: none; }
  .learn-card .num { font-family: var(--mono); font-size: 10px; letter-spacing: .16em; color: var(--gold-dim); }
  .learn-card h3 { font-size: 17px; margin: 6px 0 5px; color: #e0dacb; }
  .learn-card p { margin: 0; color: var(--muted); font-size: 11.5px; line-height: 1.75; }
  .learn-card .go { display: block; margin-top: 9px; font-family: var(--mono); font-size: 10px; color: var(--gold-dim); letter-spacing: .06em; }
  .learn-flow { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1px; background: var(--line); border: 1px solid var(--line); margin: 18px 0; }
  .learn-flow .cell { background: var(--bg2); padding: 13px 16px; }
  .learn-flow .k { color: var(--faint); font-size: 10.5px; }
  .learn-flow .v { color: var(--gold-soft); font-family: var(--serif); font-size: 19px; }
  .learn-flow .s { color: var(--muted); font-size: 10.5px; }
  .chain-top { display: flex; align-items: center; gap: 9px; flex-wrap: wrap; }
  .chain-top h3 { font-size: 18px; margin: 0; color: #e0dacb; line-height: 1.45; }
  .chain-status { margin-left: auto; font-size: 10px; border: 1px solid; border-radius: 999px; padding: 0 8px; white-space: nowrap; }
  .chain-status.bronze { color: var(--bronze); border-color: var(--bronze-dim); }
  .chain-status.steel { color: var(--steel); border-color: var(--steel-dim); }
  .chain-event { background: var(--panel2); border-left: 2px solid var(--gold-dim); padding: 9px 12px; margin: 11px 0 12px; }
  .chain-event .ev-name { font-family: var(--serif); font-size: 15px; color: #ded8c9; }
  .chain-event .ev-meta { color: var(--faint); font-size: 10.5px; line-height: 1.65; }
  .chain-event .ev-meta b { color: var(--gold-soft); font-weight: 400; font-family: var(--mono); }
  .chain-steps { margin: 0; }
  .chain-step { position: relative; padding: 8px 0 8px 17px; border-left: 1px solid var(--line2); }
  .chain-step::before { content: ""; position: absolute; left: -3.5px; top: 16px; width: 6px; height: 6px; border-radius: 50%; background: var(--gold-dim); }
  .chain-step .sk { font-family: var(--mono); font-size: 9px; letter-spacing: .1em; color: var(--gold-dim); }
  .chain-step .st { font-size: 12.5px; color: #d8d2c4; margin: 1px 0 2px; }
  .chain-step p { margin: 0 0 3px; color: var(--muted); font-size: 11px; line-height: 1.7; }
  .chain-step .refs a { font-size: 10.5px; }
  input[type=date] { background: var(--panel2); color: var(--text); border: 1px solid var(--line); border-radius: 5px; padding: 5px 8px; font-size: 12px; outline: none; }
  input[type=date]:focus { border-color: var(--gold-dim); }
  .event-entry { margin-top: 12px; scroll-margin-top: 64px; }
  .event-picks { display: flex; flex-wrap: wrap; gap: 5px; margin-left: auto; }
  .event-matches { display: flex; flex-wrap: wrap; gap: 5px; margin: -2px 0 10px; }
  .event-head { display: flex; align-items: center; gap: 9px; flex-wrap: wrap; border-top: 1px solid var(--line); padding-top: 12px; }
  .event-head h3 { font-size: 22px; margin: 0; color: #e0dacb; }
  .event-meta { color: var(--faint); font-size: 11px; margin: 2px 0 11px; }
  .event-data { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px; background: var(--line); border: 1px solid var(--line); margin: 10px 0 12px; }
  .event-data .cell { background: var(--panel2); padding: 9px 11px; min-width: 0; }
  .event-data .k { color: var(--faint); font-size: 10px; }
  .event-data .v { color: var(--gold-soft); font-family: var(--serif); font-size: 21px; line-height: 1.3; }
  .event-data .s { color: var(--muted); font-size: 10px; line-height: 1.5; }
  .event-three { margin: 10px 0 12px; border: 1px solid var(--line); border-radius: 6px; background: var(--panel); padding: 10px 12px; }
  .event-three-head { display: flex; align-items: baseline; gap: 8px; flex-wrap: wrap; }
  .event-three-head b { font-size: 11px; color: #d8d2c4; letter-spacing: .04em; }
  .event-three-head span { color: var(--faint); font-size: 10px; }
  .event-three-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px; background: var(--line); border: 1px solid var(--line); margin-top: 8px; }
  .et-cell { background: var(--panel2); padding: 8px 10px; min-width: 0; }
  .et-cell .k { color: var(--faint); font-size: 10px; }
  .et-cell .v { font-size: 18px; line-height: 1.35; color: var(--gold-soft); font-family: var(--serif); }
  .et-cell .v.neg { color: var(--bronze); }
  .et-cell .v.pos { color: var(--jade); }
  .et-cell .v.neu { color: var(--muted); }
  .et-cell .v.unknown { color: var(--faint); font-size: 15px; }
  .et-cell .s { color: var(--muted); font-size: 10px; line-height: 1.5; }
  .et-note { color: var(--faint); font-size: 10.5px; line-height: 1.7; margin-top: 7px; }
  .event-links { display: flex; flex-wrap: wrap; gap: 6px 14px; align-items: baseline; border-top: 1px solid var(--line); padding-top: 8px; }
  .event-links b { color: var(--faint); font-size: 10.5px; font-weight: 400; }
  .event-timeline { margin: 8px 0 12px; border: 1px solid var(--line); border-radius: 6px; background: var(--bg2); padding: 4px 8px 2px; }
  .event-timeline svg { width: 100%; height: auto; display: block; }
  .event-timeline .tl-axis { stroke: var(--line2); stroke-width: 1; }
  .event-timeline .tl-tick { stroke: #5c6373; stroke-width: 1.4; opacity: .75; }
  .event-timeline .tl-hit { stroke: transparent; stroke-width: 8; pointer-events: stroke; }
  .event-timeline .tl-ev { cursor: pointer; }
  .event-timeline .tl-ev:hover .tl-tick { stroke: var(--gold); opacity: 1; }
  .event-timeline .tl-ev:focus-visible { outline: none; }
  .event-timeline .tl-ev:focus-visible .tl-tick { stroke: var(--gold); stroke-width: 2.4; }
  .event-timeline .tl-ev.cur .tl-tick { stroke: var(--gold); stroke-width: 2.6; opacity: 1; }
  .event-timeline .tl-dot { fill: var(--gold); }
  .event-timeline .tl-label { fill: var(--faint); font-size: 9px; font-family: var(--mono); }
  .event-timeline .tl-cap { color: var(--faint); font-size: 10px; padding: 0 2px 4px; }
  .event-nearby { display: flex; flex-wrap: wrap; gap: 5px; align-items: center; margin: -4px 0 10px; }
  .event-nearby .lbl { color: var(--faint); font-size: 10px; letter-spacing: .08em; margin-right: 2px; }
  .event-nearby .chip { padding: 3px 9px; font-size: 10.5px; }
  .event-nearby .chip.cur { cursor: default; }
  .event-cols { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 12px; }
  .event-col { border-top: 1px solid var(--line); padding-top: 8px; min-width: 0; }
  .event-col h4 { margin: 0 0 5px; font-size: 10.5px; color: var(--gold-dim); font-family: var(--mono); letter-spacing: .08em; font-weight: 400; }
  .event-blank { color: var(--faint); font-size: 11px; border: 1px dashed var(--line2); border-radius: 5px; padding: 7px 9px; }
  .event-chain { margin-top: 12px; border-top: 1px solid var(--line); padding-top: 10px; }
  .event-chain .chain-top h3 { font-size: 16px; }
  .event-jump { margin-top: 10px; }
  .event-jump a { display: inline-block; border: 1px solid var(--gold-dim); border-radius: 5px; padding: 5px 10px; font-size: 11px; }
  .event-jump a:hover { background: rgba(201,169,110,.08); text-decoration: none; }
  .glossary { display: grid; grid-template-columns: 1fr 1fr; gap: 0 26px; }
  .glossary .g { border-top: 1px solid var(--line); padding: 7px 0 6px; }
  .glossary dt { color: var(--gold-soft); font-size: 12px; font-family: var(--serif); }
  .glossary dd { margin: 1px 0 0; color: var(--muted); font-size: 11px; line-height: 1.7; }

  /* 候选理论 v0.2 */
  .ver-switch { display: flex; gap: 6px; margin: 20px 0 0; }
  .ver-switch button { background: transparent; border: 1px solid var(--line); color: var(--muted); border-radius: 5px; padding: 6px 13px; font-size: 12px; cursor: pointer; }
  .ver-switch button:hover { color: var(--gold-soft); border-color: var(--gold-dim); }
  .ver-switch button.on { color: var(--gold); border-color: var(--gold-dim); background: rgba(201,169,110,.08); }
  .cand-version { display: none; }
  .cand-version.on { display: block; }
  .v2-status { display: grid; grid-template-columns: 1fr 1fr; gap: 1px; background: var(--line); border: 1px solid var(--line); margin: 16px 0 0; }
  .v2-item { background: var(--bg2); padding: 10px 14px; }
  .v2-item b { display: block; font-family: var(--mono); font-size: 9.5px; letter-spacing: .1em; font-weight: 400; }
  .v2-item.done b { color: var(--jade); }
  .v2-item.pending b { color: var(--bronze); }
  .v2-item span { color: var(--muted); font-size: 11.5px; line-height: 1.65; }
  .cont-strip { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1px; background: var(--line); border: 1px solid var(--line); margin: 10px 0 0; }
  .cont-item { background: var(--bg2); padding: 9px 12px; min-width: 0; }
  .cont-item .k { color: var(--faint); font-size: 9.5px; letter-spacing: .08em; }
  .cont-item .v { color: var(--gold-soft); font-family: var(--mono); font-size: 14px; line-height: 1.5; }
  .cont-item .s { color: var(--muted); font-size: 10px; line-height: 1.55; }
  .cont-item a { font-size: 9.5px; }
  .v2-grid { display: grid; grid-template-columns: minmax(0, 1.3fr) minmax(300px, .7fr); gap: 18px; align-items: start; }
  .v2-grid > *, .learn-grid > *, .learn-flow > *, .chain-grid > *, .panel-box { min-width: 0; }
  .grade-out { display: flex; align-items: center; gap: 18px; background: var(--panel2); border: 1px solid var(--line); border-radius: 7px; padding: 13px 16px; margin: 10px 0 14px; }
  .grade-big { font-family: var(--serif); font-size: 48px; line-height: 1; color: var(--gold-soft); min-width: 60px; text-align: center; }
  .grade-label { font-family: var(--serif); font-size: 19px; color: #e0dacb; }
  .grade-formula { font-family: var(--mono); font-size: 10.5px; color: var(--muted); margin-top: 3px; word-break: break-word; }
  .rank-btns { display: flex; gap: 4px; flex-wrap: wrap; }
  .rank-btn { background: var(--panel); border: 1px solid var(--line); color: var(--muted); border-radius: 4px; padding: 5px 12px; font-family: var(--mono); font-size: 12px; cursor: pointer; }
  .rank-btn:hover { border-color: var(--gold-dim); color: var(--gold-soft); }
  .rank-btn.on { background: var(--gold); border-color: var(--gold); color: #15120c; }
  .table tr.cur td { background: rgba(201,169,110,.08); }
  .tag-yi, .tag-ji { display: inline-block; border: 1px solid; border-radius: 3px; font-size: 9.5px; padding: 0 4px; margin-right: 2px; }
  .tag-yi { color: var(--jade); border-color: var(--jade-dim); }
  .tag-ji { color: var(--bronze); border-color: var(--bronze-dim); }
  .syn-row { display: flex; flex-wrap: wrap; gap: 6px 12px; align-items: center; border-top: 1px solid var(--line); padding: 6px 0; font-size: 11px; color: var(--muted); }
  .syn-row b { color: #d8d2c4; font-weight: 400; }
  .lr-days { display: grid; grid-template-columns: repeat(7, 1fr); gap: 4px; margin: 10px 0 14px; }
  .lr-day { background: var(--panel); border: 1px solid var(--line); color: var(--muted); border-radius: 4px; padding: 5px 2px; font-family: var(--serif); font-size: 11.5px; cursor: pointer; }
  .lr-day:hover { border-color: var(--gold-dim); color: var(--gold-soft); }
  .lr-day.on { background: var(--gold); border-color: var(--gold); color: #15120c; }
  .lr-day.warn { border-color: var(--bronze-dim); color: #d3b089; }
  .lr-day.warn.on { background: var(--bronze); border-color: var(--bronze); color: #15120c; }
  .lr-courses { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin: 10px 0 14px; }
  .course-card { background: var(--panel2); border: 1px solid var(--line); border-radius: 5px; padding: 7px 10px; }
  .course-card .ck { color: var(--faint); font-size: 9.5px; }
  .course-card .cv { font-family: var(--serif); font-size: 17px; color: #ded8c9; }
  .course-card .cv .arr { color: var(--gold-dim); font-family: var(--mono); font-size: 11px; margin: 0 5px; }
  .lr-path { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin: 12px 0; }
  .lr-node { width: 58px; height: 58px; border: 1px solid var(--gold-dim); border-radius: 50%; display: inline-flex; flex-direction: column; align-items: center; justify-content: center; background: rgba(201,169,110,.04); }
  .lr-node .k { font-size: 9px; color: var(--faint); }
  .lr-node .v { font-family: var(--serif); font-size: 22px; color: var(--gold-soft); line-height: 1.1; }
  .lr-arrow { color: var(--gold-dim); font-family: var(--mono); font-size: 15px; }
  .method-ok { color: var(--jade); }
  .method-no { color: var(--bronze); }
  .ty-table tr.baseline td { color: var(--faint); border-top: 1px solid var(--line2); background: rgba(255,255,255,.018); }
  .ty-table td, .ty-table th { white-space: nowrap; }
  .ty-formula { background: var(--panel2); border: 1px solid var(--line); border-radius: 6px; padding: 10px 12px; font-family: var(--mono); font-size: 11px; color: var(--muted); line-height: 1.8; }
  .ty-switch { display: flex; gap: 4px; }
  .ty-switch button { background: transparent; border: 1px solid var(--line); color: var(--muted); border-radius: 4px; padding: 4px 11px; font-size: 11.5px; cursor: pointer; }
  .ty-switch button.on { color: var(--gold); border-color: var(--gold-dim); background: rgba(201,169,110,.07); }

  .appendix { border: 1px solid var(--line); border-radius: 7px; background: var(--panel); margin-top: 24px; }
  .appendix > summary { padding: 12px 15px; cursor: pointer; color: var(--muted); font-size: 12px; list-style: none; }
  .appendix > summary::-webkit-details-marker { display: none; }
  .appendix > summary::before { content: "＋"; color: var(--gold-dim); margin-right: 8px; font-family: var(--mono); }
  .appendix[open] > summary::before { content: "－"; }
  .appendix > summary:hover { color: var(--gold-soft); }
  .appendix-body { padding: 0 15px 15px; }

  .stat-strip { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px; background: var(--line); border: 1px solid var(--line); margin: 22px 0 14px; }
  .stat { background: var(--bg2); padding: 14px 16px 12px; }
  .stat .k { color: var(--faint); font-size: 10.5px; }
  .stat .v { color: var(--gold-soft); font-family: var(--serif); font-size: 24px; line-height: 1.35; }
  .stat .n { color: var(--muted); font-size: 10.5px; }
  .subhead { font-size: 16px; margin: 30px 0 10px; color: #ddd7c8; letter-spacing: .04em; }
  .table-wrap { border: 1px solid var(--line); border-radius: 7px; overflow: auto; background: var(--panel); max-width: 100%; }
  .table { width: 100%; border-collapse: collapse; min-width: 620px; }
  .table.compact { min-width: 0; }
  .table.compact th, .table.compact td { padding: 7px 7px; }
  .table th { text-align: left; font-weight: 400; color: var(--faint); font-size: 10.5px; padding: 9px 11px; border-bottom: 1px solid var(--line2); white-space: nowrap; }
  .table td { padding: 8px 11px; border-bottom: 1px solid var(--line); font-size: 12px; color: #d0cabc; vertical-align: top; }
  .table tr:last-child td { border-bottom: 0; }
  .table td.num, .table th.num { text-align: right; font-family: var(--mono); font-size: 11px; white-space: nowrap; }
  .table tr.hl td { background: rgba(201,169,110,.045); }
  .table .muted { color: var(--faint); }
  .cross1 { color: var(--bronze); }
  .cross0 { color: var(--jade); }

  .forest { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 16px 16px 10px; overflow-x: auto; }
  .forest svg { width: 100%; min-width: 700px; height: auto; display: block; }
  .forest-legend { display: flex; flex-wrap: wrap; gap: 6px 16px; color: var(--faint); font-size: 10.5px; padding: 6px 2px 0; }
  .forest-legend i { display: inline-block; width: 14px; height: 2px; background: var(--steel); vertical-align: middle; margin-right: 5px; }

  .hyp-toolbar { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin: 16px 0 12px; }
  .hyp-toolbar .sep { color: var(--line2); margin: 0 4px; }
  .hyp-group { margin-top: 22px; }
  .hyp-group-title { display: flex; align-items: baseline; gap: 12px; border-bottom: 1px solid var(--line); padding-bottom: 8px; margin-bottom: 12px; }
  .hyp-group-title h3 { font-size: 15px; margin: 0; color: #d8d2c4; }
  .hyp-group-title span { color: var(--faint); font-size: 11px; }
  .hyp-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
  .hyp-card { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 17px 18px 15px; scroll-margin-top: 80px; }
  .hyp-card.compact { padding: 13px 15px 12px; }
  .hyp-card.compact h3 { font-size: 16px; margin: 7px 0 4px; }
  .hyp-card.compact .hyp-prop { font-size: 11.5px; margin-bottom: 8px; }
  .hyp-card:hover { border-color: #333c4b; }
  .hyp-top { display: flex; align-items: center; gap: 10px; margin-bottom: 2px; }
  .hyp-id { font-family: var(--mono); font-size: 11px; color: var(--gold); letter-spacing: .08em; }
  .status { margin-left: auto; font-size: 10px; border: 1px solid; border-radius: 999px; padding: 0 8px; white-space: nowrap; }
  .st-unsettled { color: #d6b77e; border-color: #6e5b3b; }
  .st-counter { color: #c9a07a; border-color: #705841; }
  .st-noinput { color: #9aa6b8; border-color: #46536a; }
  .st-insufficient { color: #aeb8c7; border-color: #4d5a6e; }
  .st-notrun { color: #8f97a5; border-color: #3f4653; }
  .st-sealed { color: #8fa8bf; border-color: #41566a; }
  .st-executed { color: #8fb7a8; border-color: #42645a; }
  .st-pending { color: #9aa1ae; border-color: #3d4451; }
  .hyp-kind { font-size: 10px; color: var(--faint); border: 1px solid var(--line); border-radius: 3px; padding: 0 5px; }
  .hyp-card h3 { font-size: 18px; margin: 8px 0 6px; line-height: 1.45; letter-spacing: .02em; }
  .hyp-prop { color: #bdb7a9; font-size: 12px; margin: 0 0 12px; }
  .hyp-status { color: var(--faint); font-size: 11px; margin: 0 0 10px; }
  .hyp-metrics { display: grid; grid-template-columns: 1fr 1fr; gap: 9px 14px; border-top: 1px solid var(--line); padding-top: 11px; }
  .hm .k { color: var(--faint); font-size: 10.5px; }
  .hm .v { color: #ded8c9; font-size: 12.5px; font-family: var(--mono); line-height: 1.45; }
  .hm .n { color: var(--faint); font-size: 10.5px; line-height: 1.5; }
  .bar-row { display: grid; grid-template-columns: 138px minmax(0,1fr) 68px; gap: 8px; align-items: center; margin: 5px 0; font-size: 11px; }
  .bar-label { color: var(--muted); }
  .bar-track { height: 6px; background: rgba(255,255,255,.05); border-radius: 2px; position: relative; }
  .bar-fill { height: 100%; background: var(--gold); opacity: .72; border-radius: 2px; }
  .bar-base { position: absolute; top: -3px; bottom: -3px; width: 1px; background: #9aa1ae; }
  .bar-val { text-align: right; color: var(--muted); font-family: var(--mono); font-size: 10.5px; }
  .coverage-row { display: grid; grid-template-columns: 138px minmax(0,1fr) 68px; gap: 8px; align-items: center; margin: 5px 0; font-size: 11px; }
  .coverage-track { height: 6px; background: rgba(255,255,255,.05); border-radius: 2px; overflow: hidden; }
  .coverage-fill { height: 100%; background: var(--jade); opacity: .65; }
  .coverage-val { text-align: right; color: var(--muted); font-family: var(--mono); font-size: 10.5px; }
  .effect-row { display: flex; flex-wrap: wrap; gap: 4px 10px; align-items: baseline; padding: 5px 0; border-top: 1px solid rgba(36,43,55,.6); font-size: 11.5px; }
  .effect-row .lab { color: var(--muted); min-width: 150px; }
  .effect-row .val { color: var(--gold-soft); font-family: var(--mono); }
  .effect-row .note { color: var(--faint); font-size: 10.5px; }
  .hyp-details { margin-top: 11px; border-top: 1px solid var(--line); padding-top: 8px; }
  .hyp-details summary { cursor: pointer; color: var(--faint); font-size: 11px; outline: none; }
  .hyp-details summary:hover { color: var(--gold-soft); }
  .hyp-details h4 { font-size: 10.5px; color: var(--faint); margin: 12px 0 4px; letter-spacing: .08em; font-weight: 400; }
  .hyp-details ul { margin: 4px 0 0; padding-left: 17px; }
  .hyp-details li { font-size: 11.5px; color: #bdb7a9; margin: 3px 0; }
  .hyp-details li::marker { color: var(--bronze); }
  .hyp-details .refs { margin-top: 8px; }
  .evidence-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2px 22px; margin-top: 8px; }
  .evidence-grid .e { border-top: 1px solid var(--line); padding: 7px 0 5px; }
  .evidence-grid .k { color: var(--gold-soft); font-size: 11.5px; }
  .evidence-grid .v { color: var(--muted); font-size: 11px; line-height: 1.65; }
  @media (max-width: 720px) { .evidence-grid { grid-template-columns: 1fr; } }
  .power-table { width: 100%; border-collapse: collapse; margin-top: 6px; }
  .power-table td { padding: 3px 6px; border-bottom: 1px solid var(--line); font-family: var(--mono); font-size: 10px; color: var(--muted); }
  .power-table td:first-child { color: var(--faint); }

  .ezx-lead { color: #c9c3b4; font-size: 12.5px; line-height: 1.8; margin: 4px 0 12px; }
  .ezx-status { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px; background: var(--line); border: 1px solid var(--line); margin: 12px 0 14px; }
  .ezx-s { background: var(--panel2); padding: 10px 12px; min-width: 0; border-top: 2px solid var(--line2); }
  .ezx-s.unsupported { border-top-color: var(--bronze); }
  .ezx-s.sample { border-top-color: var(--steel); }
  .ezx-s.spec { border-top-color: var(--gold-dim); }
  .ezx-s.formal { border-top-color: var(--jade); }
  .ezx-s .k { font-size: 10.5px; letter-spacing: .06em; color: #d8d2c4; }
  .ezx-s.unsupported .k { color: var(--bronze); }
  .ezx-s.sample .k { color: var(--steel); }
  .ezx-s.spec .k { color: #d6b77e; }
  .ezx-s.formal .k { color: var(--jade); }
  .ezx-s p { margin: 4px 0 0; color: var(--muted); font-size: 10.5px; line-height: 1.65; }
  .ezx-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
  .ezx-card { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 15px 17px 13px; min-width: 0; }
  .ezx-card h4 { margin: 0; font-size: 16px; color: #ded8c9; line-height: 1.5; }
  .ezx-id { font-family: var(--mono); font-size: 10.5px; color: var(--gold); letter-spacing: .08em; }
  .ezx-badges { display: flex; flex-wrap: wrap; gap: 4px; margin: 6px 0 8px; }
  .ezx-badge { font-size: 9.5px; border: 1px solid; border-radius: 999px; padding: 0 7px; line-height: 17px; }
  .ezx-badge.unsupported { color: var(--bronze); border-color: var(--bronze-dim); }
  .ezx-badge.sample { color: var(--steel); border-color: var(--steel-dim); }
  .ezx-badge.spec { color: #d6b77e; border-color: #6e5b3b; }
  .ezx-badge.formal { color: var(--jade); border-color: var(--jade-dim); }
  .ezx-conclusion { border-left: 2px solid var(--gold-dim); padding-left: 9px; margin: 8px 0 9px; color: #d3cdbf; font-size: 12px; line-height: 1.7; }
  .ezx-evidence { list-style: none; margin: 8px 0 0; padding: 0; }
  .ezx-evidence li { position: relative; padding-left: 12px; margin: 5px 0; color: var(--muted); font-size: 11px; line-height: 1.7; }
  .ezx-evidence li::before { content: "·"; position: absolute; left: 1px; color: var(--gold-dim); }
  .ezx-evidence b { color: #d8d2c4; font-weight: 400; }
  .ezx-links { display: flex; flex-wrap: wrap; gap: 4px 11px; margin-top: 10px; border-top: 1px solid var(--line); padding-top: 8px; font-size: 10.5px; }
  .ezx-links a { color: var(--muted); }
  .ezx-links a:hover { color: var(--gold); }
  .ezx-note { margin-top: 12px; }

  .two-col { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 16px; }
  .two-col > * { min-width: 0; }
  .two-col .panel-box { padding: 15px 16px; }
  .two-col h4 { margin: 0 0 8px; font-size: 12px; color: #d3cdbf; }
  .case-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px; background: var(--line); border: 1px solid var(--line); margin: 12px 0 14px; }
  .case-cell { background: var(--bg2); padding: 12px 14px; }
  .case-cell .k { color: var(--faint); font-size: 10.5px; }
  .case-cell .v { color: var(--gold-soft); font-family: var(--serif); font-size: 19px; }
  .case-cell .s { color: var(--muted); font-size: 10px; }
  .notice-block { border: 1px dashed var(--gold-dim); background: rgba(201,169,110,.045); border-radius: 7px; padding: 12px 15px; color: #d0c6b0; font-size: 12px; margin: 12px 0; }
  .limits-list { counter-reset: lim; display: grid; grid-template-columns: 1fr 1fr; gap: 1px 30px; }
  .limits-list article { border-top: 1px solid var(--line); padding: 14px 0 12px; counter-increment: lim; }
  .limits-list article::before { content: counter(lim, decimal-leading-zero); font-family: var(--mono); font-size: 9.5px; color: var(--gold-dim); display: block; margin-bottom: 3px; }
  .limits-list h4 { margin: 0 0 4px; font-size: 13.5px; color: #d8d2c4; }
  .limits-list p { margin: 0; color: var(--muted); font-size: 11.5px; }

  footer { max-width: 1220px; margin: 40px auto 0; padding: 24px 22px 50px; border-top: 1px solid var(--line); color: var(--faint); font-size: 11px; line-height: 1.9; }
  footer b { color: var(--muted); font-weight: 400; }
  footer .cols { display: grid; grid-template-columns: 1.2fr .8fr; gap: 30px; }
  footer a { color: var(--muted); }
  footer a:hover { color: var(--gold); }

  :focus-visible { outline: 1px solid var(--gold-dim); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } * { transition: none !important; } }
  @media (max-width: 1040px) {
    .hero { grid-template-columns: 1fr; gap: 24px; }
    .hero-side { border-left: 0; border-top: 1px solid var(--line); padding-left: 0; padding-top: 18px; display: grid; grid-template-columns: 1fr 1fr; gap: 0 24px; }
    .layers-inner { grid-template-columns: 1fr 1fr; }
    .graph-grid, .ded-grid, .scope-layout, .v2-grid { grid-template-columns: 1fr; }
    .detail { position: static; max-height: none; }
    .hyp-grid { grid-template-columns: 1fr; }
    .ezx-status { grid-template-columns: 1fr 1fr; }
    .ezx-grid { grid-template-columns: 1fr; }
    .two-col { grid-template-columns: 1fr; }
    .limits-list { grid-template-columns: 1fr; }
    .event-cols { grid-template-columns: 1fr; }
  }
  @media (max-width: 720px) {
    .hero { padding-top: 36px; }
    .layers-inner { grid-template-columns: 1fr; }
    .stat-strip { grid-template-columns: 1fr 1fr; }
    .ezx-status { grid-template-columns: 1fr; }
    .case-grid { grid-template-columns: 1fr 1fr; }
    .msg-grid { grid-template-columns: repeat(4, 1fr); }
    .yq-grid { grid-template-columns: repeat(6, 1fr); }
    .hyp-metrics { grid-template-columns: 1fr; }
    .cycle-detail { grid-template-columns: 1fr 1fr; }
    .mech-grid { grid-template-columns: 1fr; }
    .phase-stats { grid-template-columns: 1fr 1fr; }
    .ph-grid { grid-template-columns: repeat(6, 1fr); }
    .scope-flow { grid-template-columns: 1fr; }
    .scope-arrow { flex-direction: row; min-height: 22px; }
    .delay-readout { grid-template-columns: 1fr; }
    .search-wrap { margin-left: 0; width: 100%; }
    .search-wrap input { width: 100%; }
    .search-results { width: 100%; }
    .hero-side { grid-template-columns: 1fr; }
    .learn-grid, .learn-flow, .glossary { grid-template-columns: 1fr; }
    .v2-status, .cont-strip { grid-template-columns: 1fr; }
    .event-picks { margin-left: 0; }
    .event-data { grid-template-columns: 1fr 1fr; }
    .event-three-grid { grid-template-columns: 1fr 1fr; }
    .lr-days { grid-template-columns: repeat(5, 1fr); }
    .lr-courses { grid-template-columns: 1fr; }
    footer .cols { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>

<div class="topline">
  <div class="topbar">
    <div class="brand">历史干支实验室<small>RESEARCH WORKBENCH</small></div>
    <nav class="nav">
      <a href="index.html">数据视图</a>
      <a href="dial.html">六十甲子圆盘</a>
      <a href="research.html" class="on">研究工作台</a>
    </nav>
  </div>
</div>

<header class="hero">
  <div>
    <div class="eyebrow">CHINESE DIVINATION · KNOWLEDGE &amp; EVIDENCE</div>
    <h1>术数知识、<span class="thin">推演</span>与实证</h1>
    <p class="lead">
      本工作台把仓库中的<strong>原典规则、形式复算、待验假说与经验研究</strong>放在同一张桌面上，
      并按<strong>认识术数 → 推演术数 → 研究术数</strong>三层展开：
      先知道这些体系在用什么坐标和规则，再在明示假定下操作模型，最后核对样本量、区间、反例与覆盖率。
      古代学说、数学证明、实验假说与经验结果<strong>分层标注，不互相冒充</strong>。
    </p>
  </div>
  <aside class="hero-side">
    <div class="hero-note">当前载入 · <span id="heroVersion" class="mono">—</span> · <a href="#auditPanel" id="auditJump">版本与审计 ↓</a></div>
    <div id="heroCounts"></div>
  </aside>
</header>

<div class="layers">
  <div class="layers-inner" id="layers"></div>
</div>

<nav class="tabs" id="tabs">
  <div class="tabs-inner">
    <a href="#learn" class="on"><span class="idx">I</span>认识术数</a>
    <a href="#deduction"><span class="idx">II</span>推演术数</a>
    <a href="#empirical"><span class="idx">III</span>研究术数</a>
  </div>
</nav>

<main>
  <section class="section" id="learn">
    <div class="sec-head">
      <div class="sec-index">01 / ORIENT</div>
      <div class="sec-title">
        <h2>认识术数：先看它在算什么</h2>
        <p class="sec-desc">
          术数不是单一体系，而是一类以<strong>时间坐标</strong>（干支、节气、将时）和<strong>象数关系</strong>为输入，
          按原典规则给出宜忌、吉凶或局势判断的传统技术。第一次接触可先走下面三步，也可<a href="#eventEntry">直接从一个历史日期开始 ↓</a>。
        </p>
      </div>
      <span class="sec-layer">认识术数 · 入口</span>
    </div>

    <div class="learn-grid">
      <a class="learn-card" href="#eventEntry">
        <div class="num">STEP 01</div>
        <h3>认识：坐标、规则、证据</h3>
        <p>先分清年、月、日、时干支与节气月；再看一条规则读哪些对象、在哪个阶段生效；最后看它属于原典、复算还是经验结果。</p>
        <span class="go">从史事入口与术语开始 ↓</span>
      </a>
      <a class="learn-card" href="#deduction">
        <div class="num">STEP 02</div>
        <h3>推演：在明示假定下操作</h3>
        <p>十二消息、五运六气、候选理论的协纪/六壬/太乙面板都可改参数。推演只展示模型内的算术与路径，不是历史预测。</p>
        <span class="go">进入交互推演 →</span>
      </a>
      <a class="learn-card" href="#empirical">
        <div class="num">STEP 03</div>
        <h3>研究：样本、区间、反例</h3>
        <p>把模型输出放回史料与样本：看分母、覆盖率、置信区间、未执行状态与反例。区间含 1 或未达阈值时，写作“未确立”。</p>
        <span class="go">进入实证与局限 →</span>
      </a>
    </div>

    <div class="learn-flow">
      <div class="cell"><div class="k">历史事实</div><div class="v" id="learnEvents">—</div><div class="s">条正本事件 · A 级与已核验分开计</div></div>
      <div class="cell"><div class="k">原典与结构</div><div class="v" id="learnRules">—</div><div class="s">条规则 · 个复核案例 · 项数学抽象</div></div>
      <div class="cell"><div class="k">研究检验</div><div class="v" id="learnHyps">—</div><div class="s">张假说卡 · 已执行与待执行分列</div></div>
    </div>

    <h3 class="subhead">史事入口：从日期或事件进入</h3>
    <p class="fine" style="margin-top:-4px;">
      只索引正本中 <strong>A 级、日精度、exact</strong> 的事件。年/月/日干支按记录原样读取；方向与规模由评分/影响权重直接读取，过程剧烈度为事件级旧底表，社会动荡按区域-时间口径未登记；未登记项保持未知。适用规则或研究未登记的，留空并明确标注，不自动补设，也不生成历史吉凶结论。
    </p>
    <div class="panel-box event-entry" id="eventEntry">
      <div class="controls">
        <label for="eventDate">日期</label>
        <input id="eventDate" type="date" min="0001-01-01" max="9999-12-31">
        <label for="eventSelect">事件</label>
        <select id="eventSelect"></select>
        <div class="event-picks" id="eventPicks"></div>
      </div>
      <div class="fine" id="eventCount" style="margin-top:-4px;"></div>
      <div class="event-timeline" id="eventTimeline"></div>
      <div class="event-nearby" id="eventNearby"></div>
      <div class="event-matches" id="eventMatches"></div>
      <div id="eventResult"></div>
    </div>

    <details class="appendix" style="margin-top:16px;">
      <summary>术语小词典：干支、节气、五运六气、四课三传、太乙、协纪</summary>
      <div class="appendix-body">
        <dl class="glossary">
          <div class="g"><dt>干支</dt><dd>十天干（甲乙丙丁…）与十二地支（子丑寅…）两两相配，形成 60 个循环标记；年、月、日、时都可标。</dd></div>
          <div class="g"><dt>六十甲子</dt><dd>干支组合的最小公倍数周期。本页的相位辨识、太乙局与六壬日柱都以它为时间数轴。</dd></div>
          <div class="g"><dt>节气 / 月建</dt><dd>术数多用节气月而非农历月；月建以寅为正月，节气界决定月干支切换，交节时刻缺记时只能保留候选。</dd></div>
          <div class="g"><dt>五运六气</dt><dd>以年干定中运、年支定司天与在泉，再按固定次序推岁内气候段；属规则模型，不等于现代气象预报。</dd></div>
          <div class="g"><dt>四课三传</dt><dd>六壬从日干支与将时起四课，再按贼克、比用等选初传，继取中传、末传；三传是推演路径，不是事件全过程。</dd></div>
          <div class="g"><dt>太乙</dt><dd>以积年、九宫、主客算与十六神等排局，讨论方国、将帅、许可与应期；同一局可因观测方位或版本不同而异读。</dd></div>
          <div class="g"><dt>协纪</dt><dd>清代《协纪辨方书》整理择日宜忌；卷十〈平日〉把通用吉凶合参为六等，再由铺注按事项处理。</dd></div>
          <div class="g"><dt>已复算 / 待验证</dt><dd>“已复算”指按明示表或公式重复计算一致；“待验证”指独立转录、留出试验或事前预测尚未完成。两者不互相代替。</dd></div>
        </dl>
      </div>
    </details>

    <p class="fine" style="margin-top:14px;">
      想按干支筛选史料：<a href="index.html">打开数据视图</a>；想按周期看分布：<a href="dial.html">打开六十甲子圆盘</a>。
      本页不修改正本、规则与实证结论。
    </p>
  </section>

  <section class="section" id="graph">
    <div class="sec-head">
      <div class="sec-index">02 / MAP</div>
      <div class="sec-title">
        <h2>结构地图：规则、案例与假说</h2>
        <p class="sec-desc">
          以九项<strong>共同结构</strong>为入口，两跳查看它们关联的<strong>原典规则、复核案例、数学抽象与研究假说</strong>。
          点击节点查看依据、适用条件与原始资料；顶部检索可直达任一编号。
        </p>
      </div>
      <span class="sec-layer">认识术数 · 结构比较</span>
    </div>
    <p class="fine" style="margin:14px 0 -8px;">先点一个共同结构，再点图中的规则、案例或抽象节点；右侧会显示原文入口与适用条件。</p>
    <div class="graph-toolbar">
      <div id="ktChips" style="display:flex;flex-wrap:wrap;gap:6px;"></div>
      <div class="search-wrap">
        <input id="nodeSearch" type="search" placeholder="检索编号 / 主题 / 原典 / 关键词…" autocomplete="off">
        <div class="search-results" id="searchResults"></div>
      </div>
    </div>
    <div class="graph-grid">
      <div class="graph-stage" id="graphStage"></div>
      <aside class="detail" id="graphDetail"></aside>
    </div>
    <p class="fine" style="margin-top:10px;">
      图示只展开当前结构的两跳关系，不声称是完整知识网络。左列为原典规则（R），中列为复核案例（K），右列为数学抽象（M）或待验假说（E）；
      边表示结构归属、案例依据或证据引用。节点位置由布局算法决定，不承载额外含义。
    </p>
    <details class="hyp-details" id="evidenceLegend" style="margin-top:12px;"></details>
  </section>

  <section class="section" id="deduction">
    <div class="sec-head">
      <div class="sec-index">03 / MODEL</div>
      <div class="sec-title">
        <h2>推演术数：规则如何运行</h2>
        <p class="sec-desc">
          以下均为<strong>仓库已有规则或形式模型</strong>的可操作呈现。十二消息与卦变路径用于观察状态与最短路径；
          五运六气按年干支读取；周期叠加与迟一格校正展示模型内的算术关系。本区只展示传统规则与形式模型；
          原创候选假说见候选理论区，现实实证见实证区。推演结果不是历史预测，形式推导不能当作现实预测已经成立。
        </p>
      </div>
      <span class="sec-layer">推演术数 · 规则模型</span>
    </div>
    <div class="subtabs" id="dedTabs">
      <button data-panel="msg" class="on">十二消息</button>
      <button data-panel="path">卦变路径</button>
      <button data-panel="nayin">纳支合冲</button>
      <button data-panel="scope">作用承变</button>
      <button data-panel="triad">三合补位</button>
      <button data-panel="zhihua">制化推演</button>
      <button data-panel="oracle">原典案例</button>
      <button data-panel="foundations">基础结构</button>
      <button data-panel="cross">干支多重属性</button>
      <button data-panel="yunqi">五运六气</button>
      <button data-panel="yqdynamic">运气动态</button>
      <button data-panel="cycle">周期叠加</button>
      <button data-panel="delay">动态校正</button>
    </div>

    <div class="panel on" id="panel-msg">
      <div class="ded-grid">
        <div>
          <div class="panel-box">
            <h3>十二消息卦</h3>
            <p class="fine">子复起，逐月自初向上增阳至巳乾，再自初向上增阴至亥坤（R26）。点击任一相位查看爻画、阳数与后继。</p>
            <div class="msg-grid" id="msgGrid"></div>
            <div class="chart-box" id="yangChart"></div>
          </div>
        </div>
        <div id="msgDetail"></div>
      </div>
    </div>

    <div class="panel" id="panel-path">
      <div class="panel-box">
        <h3>卦变最短路径</h3>
        <p class="fine">按 M01 的模型：每步交换一条阴爻与一条阳爻，保持阳数。选择同阳数的起讫两卦，查看最少步数与全部最短路径。</p>
        <div class="path-layout">
          <div>
            <div class="controls">
              <label>起点</label><select id="pathStart"></select>
              <label>终点</label><select id="pathGoal"></select>
              <button class="ghost" id="pathPrev">上一条</button>
              <button class="ghost" id="pathNext">下一条</button>
            </div>
            <div class="path-view" id="pathView"></div>
          </div>
          <aside class="path-aside">
            <h4>模型边界 · K56 / M01</h4>
            <p>最短路径数只据“每步交换一阴一阳”的明定模型；它不还原古注的实际卦变路径，也不证明某条路径在史事中被采用。</p>
            <p>只保留阳数会丢失爻位：阳数 1–5 各有两种可能后继。不同本卦与动位也可产生同一之卦。</p>
            <p>当两个端点阳数不同，模型不适用；页面会直接提示，不强行给路径。</p>
          </aside>
        </div>
      </div>
    </div>

    <div class="panel" id="panel-nayin">
      <div class="panel-box">
        <h3>纳支合冲：整盘与局部</h3>
        <p class="fine">选本卦与动爻，查看六爻纳支、变卦、整卦合冲与动爻本位的局部关系。纳支与六冲六合是传统规则；全盘归约与换类约束是形式推导；原书案例只复原作者的判断，不是现实预测。</p>
        <div class="evidence-strip">
          <span class="ev-tag rule">传统规则</span><span class="ev-tag math">形式推导</span>
          <span class="ev-tag text">原书例证</span><span class="ev-tag none">非现实预测</span>
        </div>
        <div class="controls ny-controls">
          <label for="nyHex">本卦</label><select id="nyHex"></select>
          <div class="ny-line-btns" id="nyLines"></div>
          <button class="ghost" id="nyClear">清除动爻</button>
        </div>
        <div class="ny-layout">
          <div id="nyBoard"></div>
          <aside class="ny-side" id="nySide"></aside>
        </div>
        <div class="ny-case" id="nyCase"></div>
      </div>
    </div>

    <div class="panel" id="panel-scope">
      <div class="panel-box">
        <h3>作用与承变：同一火克金路径的条件读法</h3>
        <p class="fine">固定“火克金”这一条已指认路径，只问它是否仍入断。P 作用资格、J 护层、D 直止、U 解护；读数为 Q = P ∧ ¬D ∧ (¬J ∨ U)。条件是原典条文或章内时点的释读，不是独立预测。</p>
        <div class="evidence-strip">
          <span class="ev-tag rule">传统规则</span><span class="ev-tag math">形式推导</span>
          <span class="ev-tag text">原条案例</span><span class="ev-tag none">非独立预测</span>
        </div>
        <div class="sc-controls">
          <div class="sc-switches" id="scSwitches"></div>
          <button class="ghost" id="scReset">复位为初态</button>
        </div>
        <div class="sc-layout">
          <div id="scBoard"></div>
          <aside class="sc-side" id="scSide"></aside>
        </div>
        <div class="sc-block">
          <h4>10 条原条条件实例</h4>
          <p class="fine">点击任意一行载入该时点的 P/J/D/U。D、U 在冻结模型里只由 0 置 1；需要回退时点“复位为初态”。</p>
          <div class="table-wrap" id="scCases"></div>
          <div class="sc-compare" id="scCompare"></div>
        </div>
        <div class="sc-block">
          <h4>顺序见证：开护与直止不可交换</h4>
          <p class="fine">从初态 P=1、J=1、D=0、U=0 出发，两种操作次序得到相同的 P/J/D/U，但“曾经是否入断”H 不同。仅存结局不能重建顺序。</p>
          <div class="controls">
            <button class="ghost" id="scOrderRelease">先开护，再直止</button>
            <button class="ghost" id="scOrderStop">先直止，再开护</button>
          </div>
          <div class="sc-order-out" id="scOrderOut"></div>
        </div>
        <div class="sc-block">
          <h4>生克分流：直克与经中介生扶</h4>
          <p class="fine">同一施者既可直克受者，又可经一个中介生扶受者。第一段能生、第二段可到、原路仍克是三个命题；下表是结构分类与三种候选模型，不作现实预测。</p>
          <div class="evidence-strip" style="margin:2px 0 4px;">
            <span class="ev-tag rule">原条条件</span>
            <span class="ev-tag math">形式推导</span>
            <span class="ev-tag hyp">候选模型</span>
            <span class="ev-tag none">非现实预测</span>
          </div>
          <div class="sc-relay-grid">
            <div class="table-wrap" id="scRelayPaths"></div>
            <div class="table-wrap" id="scRelayModels"></div>
          </div>
          <div class="sc-relay-note" id="scRelayNote"></div>
          <h5 class="sc-sub">三个原条复原案例（原条三值可为空，表示未明）</h5>
          <div class="table-wrap" id="scRelayCases"></div>
          <div class="sc-chain" id="scRelayChain"></div>
        </div>
      </div>
    </div>

    <div class="panel" id="panel-triad">
      <div class="panel-box">
        <h3>三合补位：缺一支与六旬空位</h3>
        <p class="fine">三合组按模四同余；任取同组两支，第三支唯一。六旬空位表是固定三传的形式对照，不是跨旬重新起课。三合与补位属传统规则；类数与配对为形式推导；不作现实预测。</p>
        <div class="evidence-strip">
          <span class="ev-tag rule">传统规则</span>
          <span class="ev-tag math">形式推导</span>
          <span class="ev-tag hyp">独立枚举</span>
          <span class="ev-tag none">非现实预测</span>
        </div>
        <div class="controls tj-controls">
          <label for="tjGroup">三合组</label><select id="tjGroup"></select>
          <label for="tjA">已有一支</label><select id="tjA"></select>
          <label for="tjB">另一支</label><select id="tjB"></select>
        </div>
        <div class="tj-result" id="tjResult"></div>
        <div class="tj-grid">
          <div class="table-wrap" id="tjPairs"></div>
          <aside class="sc-side" id="tjSide"></aside>
        </div>
      </div>
    </div>

    <div class="panel" id="panel-zhihua">
      <div class="panel-box">
        <h3>制化推演：一条生克路径为何生效或失效</h3>
        <p class="fine">选择施者、受者、月令、动静、中介与条件，逐步查看路径是否发动、能否传递、是否被护层或直止阻断。输出只判“此路是否入断”，不判吉凶；未定规则标候选或未知。</p>
        <div class="evidence-strip">
          <span class="ev-tag rule">传统规则</span>
          <span class="ev-tag math">形式推导</span>
          <span class="ev-tag hyp">候选规则</span>
          <span class="ev-tag none">不判吉凶</span>
        </div>
        <div class="controls zh-controls">
          <label for="zhA">施者</label><select id="zhA"></select>
          <label for="zhB">受者</label><select id="zhB"></select>
          <label for="zhSeason">月令</label><select id="zhSeason"></select>
          <label for="zhAMove">施者动静</label><select id="zhAMove"><option value="动">动</option><option value="静">静</option></select>
          <label for="zhBMove">受者动静</label><select id="zhBMove"><option value="动">动</option><option value="静">静</option></select>
          <label for="zhM">中介</label><select id="zhM"></select>
        </div>
        <div class="zh-flags">
          <label><input type="checkbox" id="zhJ"> 护层 J</label>
          <label><input type="checkbox" id="zhU"> 解护 U</label>
          <label><input type="checkbox" id="zhD"> 直止 D</label>
          <label><input type="checkbox" id="zhEmpty"> 空破</label>
          <label><input type="checkbox" id="zhBound"> 合绊</label>
        </div>
        <div class="zh-steps" id="zhSteps"></div>
        <div class="zh-verdict" id="zhVerdict"></div>
      </div>
    </div>

    <div class="panel" id="panel-oracle">
      <div class="panel-box">
        <h3>原典案例：检索、复现与模型对照</h3>
        <p class="fine">30 条《增删卜易》v2 订正案例（校准 22 / 留出 8）；自动轨道只读原始卦象、月日与所问，默认隐藏原文断语与结果。留出答案已阅，本轮为复现/诊断，非严格盲测；v1 六条历史结果保留。</p>
        <div class="evidence-strip">
          <span class="ev-tag rule">传统规则</span>
          <span class="ev-tag math">形式推导</span>
          <span class="ev-tag text">原典案例</span>
          <span class="ev-tag none">非现实预测</span>
        </div>
        <div class="controls">
          <label for="orCase">案例</label><select id="orCase"></select>
          <button class="ghost" id="orReveal">揭示原文与结果</button>
        </div>
        <div class="or-layout">
          <div id="orDetail"></div>
          <aside class="sc-side" id="orSide"></aside>
        </div>
        <div class="table-wrap" id="orSummary"></div>
      </div>
    </div>

    <div class="panel" id="panel-foundations">
      <div class="panel-box">
        <h3>基础结构：数学必然与额外规则</h3>
        <p class="fine">只列可复核的结构结果；不赋吉凶。传统配属表（纳甲、八宫、六亲、三刑等）另列，不冒充数学必然。</p>
        <div class="table-wrap" id="fdTable"></div>
        <p class="fine" id="fdNote"></p>
      </div>
    </div>

    <div class="panel" id="panel-cross">
      <div class="ded-grid">
        <div class="panel-box">
          <h3>干支多重属性：同一甲子的不同体系</h3>
          <p class="fine">选一个甲子，查看天干本五行/阴阳/五运、地支本五行/三合/司天、纳音名与纳音五行。只做属性对照与来源标注，不判断吉凶。</p>
          <div class="yq-grid" id="csGrid"></div>
          <div class="legend-inline" style="margin-top:10px;">
            <span>五运 = 十干化气表</span><span>三合 = b mod 4</span>
            <span>司天 = b mod 6</span><span>纳音 = 两柱一名</span>
          </div>
        </div>
        <div class="panel-box" id="csDetail"></div>
      </div>
      <div class="panel-box" style="margin-top:14px;">
        <h3>结构结果与边界</h3>
        <div class="table-wrap" id="csTheorems"></div>
        <p class="fine" id="csNote" style="margin-top:10px;"></p>
      </div>
    </div>

    <div class="panel" id="panel-yunqi">
      <div class="ded-grid">
        <div class="panel-box">
          <h3>六十甲子 · 五运六气</h3>
          <p class="fine">按干取中运，按支定司天与在泉，客气随司天旋转；主气从木起不换（R29）。金色边框表示该年带岁会/天符类标记。</p>
          <div class="yq-grid" id="yqGrid"></div>
          <div class="legend-inline" style="margin-top:10px;">
            <span>天符 = 中运同司天</span><span>岁会 = 中运合年支规定</span>
            <span>太乙天符 = 天符 + 岁会</span><span>同天符 / 同岁会另依在泉与太少（R36）</span>
          </div>
        </div>
        <div class="panel-box" id="yqDetail"></div>
      </div>
    </div>

    <div class="panel" id="panel-yqdynamic">
      <div class="panel-box">
        <h3>运气动态：五步运 × 六步气</h3>
        <p class="fine">选年份，查看该年 10 个联合分段的主运/客运、主气/客气、司天在泉与日期。主客运气标签按《类经图翼》与《素问》规则；只展示结构，不作疾病、灾害或吉凶预测。</p>
        <div class="controls">
          <label for="yqdYear">年份</label>
          <select id="yqdYear"></select>
          <span class="mono muted" id="yqdMeta"></span>
        </div>
        <div class="notice" id="yqdHandoff" style="margin:10px 0;"></div>
        <div class="yqd-strip" id="yqdStrip"></div>
        <div class="table-wrap" id="yqdTable"></div>
      </div>
      <div class="panel-box" id="yqdDetail" style="margin-top:14px;"></div>
      <div class="panel-box" style="margin-top:14px;">
        <h3>结构结果与边界</h3>
        <div class="table-wrap" id="yqdTheorems"></div>
        <h4 style="margin-top:14px;">交司口径对照（2024）</h4>
        <div class="table-wrap" id="yqdConventions"></div>
        <p class="fine" id="yqdNote" style="margin-top:10px;"></p>
      </div>
    </div>

    <div class="panel" id="panel-cycle">
      <div class="panel-box">
        <h3>五运 / 六气同周年叠加</h3>
        <p class="fine">把 365.25 日周年 30 等分：五运每 6 格切换（73.05 日），六气每 5 格切换（60.875 日）。点击任一格或拖动滑块查看联合段。</p>
        <div class="cycle-stage" id="cycleStage"></div>
        <div class="controls" style="margin-top:10px;">
          <label for="cycleRange">位置</label>
          <input id="cycleRange" type="range" min="0" max="29" value="0">
          <span class="mono muted" id="cycleReadout">—</span>
        </div>
        <div class="cycle-detail" id="cycleDetail"></div>
        <div class="ded-grid">
          <div class="table-wrap" id="cycleTable"></div>
          <div class="notice jade" style="margin:0;">
            M02 / K57：同起点时，30 格中只有 0 与 30 两条交界完全重合；五运与六气形成 10 个联合段（固定偏移下可能 11 个配对）。
            这只是等步模型，不代作非均匀现代定气或实测物候。
          </div>
        </div>
        <details class="appendix" style="margin-top:14px;">
          <summary>多层周期与历史状态演变 · 理论机制（未实证）</summary>
          <div class="appendix-body">
            <div class="mech-grid">
              <div class="mech-card">
                <div class="k">周期叠加</div>
                <p>年、月、日柱各有独立的六十甲子相位；把多条周期叠在一起，只能先得到记号层面的对齐与错位，是否对应可检验的历史效应尚未验证。</p>
              </div>
              <div class="mech-card">
                <div class="k">历史事件序列</div>
                <p>把已索引事件按日期排序，可观察相邻事件在干支、评价与争议标记上的承接或反转；序列邻接本身不是因果链，页面只提供浏览与定位。</p>
              </div>
              <div class="mech-card">
                <div class="k">压力累积</div>
                <p>若把连续负面评价或争议视作“压力”，须先定义窗口、权重与阈值，并预先固定判据；目前尚未定义，故不展示任何累积读数或结果。</p>
              </div>
            </div>
            <p class="fine" style="margin:10px 0 0;">以上是后续研究的设计假设与展示边界，不是已经完成的实验结果；不进入实证统计，也不改变现有 A/B/C 与主库结论。</p>
          </div>
        </details>
      </div>
    </div>

    <div class="panel" id="panel-delay">
      <div class="panel-box">
        <h3>迟一格校正的稳定性对照</h3>
        <p class="fine">M03 / K58：即时校正 e<sub>t+1</sub> = (1−a)e<sub>t</sub>；迟一格 e<sub>t+1</sub> = e<sub>t</sub> − a·e<sub>t−1</sub>，初值 e<sub>0</sub>=e<sub>1</sub>=1。拖动增益 a 观察轨迹。</p>
        <div class="controls">
          <label for="gainRange">增益 a</label>
          <input id="gainRange" type="range" min="0" max="2" step="0.01" value="1">
          <span class="mono" id="gainValue" style="color:var(--gold-soft);">1.00</span>
          <button class="ghost" data-gain="0.5">a = 1/2</button>
          <button class="ghost" data-gain="1">a = 1</button>
          <button class="ghost" data-gain="1.25">a = 5/4</button>
        </div>
        <div class="delay-chart" id="delayChart"></div>
        <div class="delay-readout" id="delayReadout"></div>
        <div class="notice" style="margin-top:14px;">
          K58：这是完全合成的数学示例，古书没有可用来估计这些参数的资料；单次过零不是稳定证据。
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="candidate">
    <div class="sec-head">
      <div class="sec-index">04 / THEORY</div>
      <div class="sec-title">
        <h2>候选理论：从规则作用范围到状态转移</h2>
        <p class="sec-desc">
          v0.2 把 v0.1 的两条主轴合为一个可检验过程：<strong>先定位规则读写哪些对象、在哪个阶段生效，再判断哪些历史在下一阶段可以丢掉</strong>。
          本区只展开三项重点：协纪六等、六壬杜传与太乙 A/B/C；v0.2 其余条目留在正文与审计。v0.1 的相位、归约与扰动实验仍可切换查看。
        </p>
      </div>
      <span class="sec-layer">推演术数 · 已复算 / 待验证</span>
    </div>

    <div class="ver-switch" id="candVer">
      <button data-ver="v02" class="on">v0.2 · 当前</button>
      <button data-ver="v01">v0.1 · 保留</button>
    </div>

    <div class="cand-version on" id="candV02">
      <div class="v2-status">
        <div class="v2-item done"><b>已复算</b><span>协纪 12 项与公式一致；六壬 21/18/0 与 60 日遍历 21 个；太乙 any/self 的 C 为 38/43；阴遁 72 项订正后 C 全体 71.4%、平衡 81.2%/82.7%。均由构建脚本逐项断言。</span></div>
        <div class="v2-item pending"><b>待验证</b><span>E-JD01 独立月表、六壬独立转录、E-TF02 第二方盲录（72 项单人转录）尚未完成；A/B/C 已冻结，C 仍不是留出成绩。</span></div>
      </div>
      <div class="cont-strip" id="v2Cont"></div>

      <div class="subtabs" id="candV2Tabs">
        <button data-v2panel="xieji" class="on">协纪六等</button>
        <button data-v2panel="liuren">六壬杜传</button>
        <button data-v2panel="taiyi">太乙 A/B/C</button>
      </div>

      <div class="panel on" id="v2panel-xieji">
        <div class="v2-grid">
          <div class="panel-box">
            <h3>《协纪》六等：r 与 d 如何合成输出码</h3>
            <p class="fine">卷十〈平日〉把其余合参归为六等。r=0…5 为原文有序等级；d=1 表示该条确实允许所遇德起作用。输出码 0 从宜、1 宜忌并列、2 从忌、3 诸事皆忌。</p>
            <div class="controls">
              <label>原文等级 r</label>
              <div class="rank-btns" id="xrBtns"></div>
              <label class="switch"><input id="xD" type="checkbox"> 该条允许德起作用（d=1）</label>
            </div>
            <div class="grade-out" id="xOut"></div>
            <div class="table-wrap"><table class="table compact" id="xTable"></table></div>
          </div>
          <aside class="panel-box" id="xNotes"></aside>
        </div>
      </div>

      <div class="panel" id="v2panel-liuren">
        <div class="v2-grid">
          <div class="panel-box">
            <h3>六壬杜传：21 组日柱的路径依赖</h3>
            <p class="fine">伏吟时天盘不移动。初传取自课内克或干上/支上；中、末传按有向刑推进，遇到子卯回转或自刑时另有补条。选择日柱查看四课、三传与三种算法的差异。</p>
            <div class="lr-days" id="lrDays"></div>
            <div class="lr-courses" id="lrCourses"></div>
            <div class="lr-path" id="lrPath"></div>
            <div class="table-wrap"><table class="table compact" id="lrMethods"></table></div>
          </div>
          <aside class="panel-box" id="lrNotes"></aside>
        </div>
      </div>

      <div class="panel" id="v2panel-taiyi">
        <div class="v2-grid">
          <div class="panel-box">
            <h3>太乙 A/B/C：回看 64 例的机械对照</h3>
            <p class="fine">A 为旺相基线，B 为同坐标专断优先；C 是看过现有 64 例后形成的机械合成：B 有预测就用 B，否则用 A。切换“含委办 / 亲任”查看两套输出口径。</p>
            <div class="controls"><div class="ty-switch" id="tySwitch"></div></div>
            <div class="table-wrap" id="tyTable"></div>
            <p class="fine" id="tyScoreNote" style="margin-top:7px;"></p>
            <div class="ty-formula" id="tyFormula"></div>
          </div>
          <aside class="panel-box" id="tyNotes"></aside>
        </div>
        <h3 class="subhead">42 / 51 局：分项许可与单值上界</h3>
        <div class="table-wrap" id="tyScoped"></div>
        <p class="fine" style="margin-top:8px;">8 项可判 + 1 项未知。若每局只输出一个“许／禁”并把同一值用于该局全部问题，即使回看挑最佳单值也最多复得 5 项；42 局最多 2 项，51 局最多 3 项。</p>
        <h3 class="subhead">阴遁 19–36：E-TF02 72 项（单人转录）</h3>
        <div class="controls">
          <div class="ty-switch" id="tyYinSwitch"></div>
          <span class="fine" id="tyYinMeta"></span>
        </div>
        <div class="table-wrap" id="tyYindun"></div>
        <p class="fine" id="tyYindunNote" style="margin-top:8px;"></p>
      </div>
    </div>

    <div class="cand-version" id="candV01">
    <div class="notice-block" style="margin-top:18px;">
      <b>读法：</b>v0.1 只提出两条研究原则——状态只在同一问题与同一后续判断下合并；规则先落实到对象、事项和阶段。
      页面中的分组、候选集与偏差均由规则表或明示递推计算；改变参数可观察模型内变化，但不替研究人员判断古说是否成立。
      <span class="fine" style="display:block;margin-top:5px;">版本：本区保留 v0.1 冻结内容；v0.2 见上方默认面板，版本与哈希见页脚审计。</span>
    </div>

    <div class="subtabs" id="candTabs">
      <button data-cpanel="phase" class="on">相位辨识</button>
      <button data-cpanel="reduce">状态归约</button>
      <button data-cpanel="scope">作用范围</button>
      <button data-cpanel="loop">开环 / 闭环</button>
      <button data-cpanel="recover">恢复判据</button>
    </div>

    <div class="panel on" id="cpanel-phase">
      <div class="panel-box">
        <h3>规则表内的相位辨识</h3>
        <p class="fine">选择读取口径、间隔与起始年，观察候选集合如何随读数收缩。读数只来自规则表；改变间隔或字段，才可能拆开某些永久同读的相位。</p>
        <div class="controls">
          <label>读取</label><select id="phScheme"></select>
          <label>间隔</label><select id="phStride"></select>
          <label>起始年</label><select id="phStart"></select>
          <label>读数 n</label><input id="phN" type="range" min="1" max="20" step="1" value="8">
          <span class="mono" id="phNVal"></span>
        </div>
        <div class="phase-stats" id="phStats"></div>
        <div class="ph-grid" id="phGrid"></div>
        <p class="fine" style="margin-top:8px;">金色 = 起始年；青色 = 与起始年读数相同的候选；暗色 = 已排除。候选多于 1 个，表示当前读数还不能区分这些相位。</p>
      </div>
      <div class="ded-grid" style="margin-top:14px;">
        <div class="panel-box" id="phReadout"></div>
        <aside class="panel-box" id="phNotes"></aside>
      </div>
    </div>

    <div class="panel" id="cpanel-reduce">
      <div class="ded-grid">
        <div class="panel-box">
          <h3>十二消息：状态归约</h3>
          <p class="fine">当前输出只取阳数。先把相同输出放入同组，再看后续一步是否分开；只有保留同一当前与后续判断时，状态才可合并。</p>
          <div class="controls">
            <label>观察长度 n</label>
            <input id="redN" type="range" min="1" max="4" step="1" value="1">
            <span class="mono" id="redNVal"></span>
          </div>
          <div class="msg-grid" id="redGrid"></div>
        </div>
        <aside class="panel-box" id="redReadout"></aside>
      </div>
    </div>

    <div class="panel" id="cpanel-scope">
      <div class="scope-layout">
        <div class="panel-box">
          <h3>作用范围：先定位，再裁决</h3>
          <p class="fine">选择案例，观察全方、原将、委办/策应各自保留的输出。勾选“自动下传”只用于显示被原典或案例排除的推断，不改变各层原始输出。</p>
          <div class="controls">
            <label>案例</label><select id="scopeCase"></select>
            <label class="switch"><input id="scopeAuto" type="checkbox"> 把上层许可自动下传</label>
          </div>
          <div id="scopeFlow" class="scope-flow"></div>
        </div>
        <aside class="panel-box" id="scopeDetail"></aside>
      </div>
    </div>

    <div class="panel" id="cpanel-loop">
      <div class="panel-box">
        <h3>开环 / 闭环：同一轨迹的可辨识性</h3>
        <p class="fine">参考轨迹相同；扰动前两模型逐步一致。扰动后可比较开环（预设动作）与闭环（迟一格反馈）的偏差。参数是合成假设，不是从史料估得。</p>
        <div class="controls">
          <label>增益 a</label><input id="loopA" type="range" min="0.1" max="1.9" step="0.01" value="0.5">
          <span class="mono" id="loopAVal"></span>
          <label>扰动 r</label><input id="loopR" type="range" min="2" max="12" step="1" value="3">
          <span class="mono" id="loopRVal"></span>
          <label>扰动 ε</label><input id="loopE" type="range" min="0.05" max="0.5" step="0.05" value="0.25">
          <span class="mono" id="loopEVal"></span>
          <label class="switch"><input id="loopRef" type="checkbox" checked> 显示未扰动参考</label>
        </div>
        <div class="delay-chart" id="loopChart"></div>
        <div class="delay-readout" id="loopReadout"></div>
        <div class="notice" style="margin-top:14px;">M05 / K58：完全合成的数学例，古书没有可用来估计这些参数的资料；仅见原轨迹不能识别反馈，扰动后才可比较。</div>
      </div>
    </div>

    <div class="panel" id="cpanel-recover">
      <div class="ded-grid">
        <div class="panel-box">
          <h3>恢复判据：进入 ≠ 持续保持</h3>
          <p class="fine">目标集合 B 事先给定；R<sub>H</sub> 是在 B 内还能维持 H 步的前向不变集合。有限状态下它会逐轮缩小并停定。</p>
          <div class="controls">
            <label>保持步数 H</label>
            <input id="recH" type="range" min="0" max="3" step="1" value="0">
            <span class="mono" id="recHVal"></span>
          </div>
          <div id="recFlow" class="rec-flow"></div>
        </div>
        <aside class="panel-box" id="recDetail"></aside>
      </div>
    </div>
    </div>
  </section>

  <section class="section" id="empirical">
    <div class="sec-head">
      <div class="sec-index">05 / EVIDENCE</div>
      <div class="sec-title">
        <h2>实证成果</h2>
        <p class="sec-desc">
          主库统计、专题库、假说检验、预判案例簿分账呈现。所有结果<strong>保留方向、效应量、区间、覆盖率与反例</strong>；
          区间含 1 或未达预注册阈值时，一律写作“未确立”，不写作“已证伪”。
        </p>
      </div>
      <span class="sec-layer">研究术数 · 样本与效应</span>
    </div>

    <div class="stat-strip" id="empStatStrip"></div>

    <div class="notice-block">
      <b>统计指标口径（全页统一）：</b>覆盖率 = 覆盖 / 可判 N；全体准确率 = 正确 / 可判 N（弃判计为未中）；
      平衡准确率 =（TPR + TNR）/ 2，<strong>仅基于覆盖样本</strong>，覆盖外不计；覆盖准确率 = 正确 / 覆盖。
      多数类基线覆盖全部可判样本，因此覆盖率 100%、平衡准确率 50%。部分覆盖模型的覆盖准确率不能替代全体准确率。
    </div>

    <h3 class="subhead">专题结论：E-ZX01 / E-ZX02（周期耦合与干旱压力）</h3>
    <div id="ezxBlock"></div>

    <h3 class="subhead">主库六十甲子：全局随机化检验</h3>
    <div class="table-wrap" id="cohortTable"></div>
    <p class="fine" id="versionNote" style="margin-top:8px;"></p>

    <h3 class="subhead">焦点率比：森林图</h3>
    <div class="forest" id="forest"></div>
    <p class="fine" style="margin-top:8px;">
      森林图只并列展示率比，不合并不同样本或检验族。竖线 = 1（无关联）；区间跨过 1 即未确立。
      主库为“收录事件记录率”，不是历史事件真实发生率。
    </p>

    <h3 class="subhead">假说台账</h3>
    <div class="hyp-toolbar" id="hypFilters"></div>
    <div id="hypGroups"></div>

    <p class="fine" style="margin-top:16px;">预判案例簿四类（古代事前 / 古代事后 / 现代回溯 / 行为效应）禁止混算；本簿“独立事前文书”为 0。明细见下方附录。</p>

    <details class="appendix" id="researchAppendix">
      <summary>研究附录：分层、检验族、模拟校准、案例簿与先秦普查</summary>
      <div class="appendix-body">
        <div class="two-col" id="statsExtra"></div>
        <div id="casebook" style="margin-top:18px;"></div>
        <div class="notice-block">
          <b>四类禁止混算：</b>古代事前预判、古代事后解释、现代回溯推演、行为效应各有自己的分母与证据等级。
          本簿“独立事前文书”为 0——所有“事前”均为史书编次，成文晚于事件，天然受已知结果筛选。
        </div>
      </div>
    </details>
  </section>

  <section class="section" id="limits">
    <div class="sec-head">
      <div class="sec-index">06 / LIMITS</div>
      <div class="sec-title">
        <h2>研究局限</h2>
        <p class="sec-desc">
          以下限制适用于本页所有结果。它们不是脚注，而是判读结论的前提；
          任何“某干支更吉/更凶”的断言，缺一项即未成立。
        </p>
      </div>
      <span class="sec-layer">研究术数 · 判读前提</span>
    </div>
    <div class="limits-list" id="limitsList"></div>
  </section>
</main>

<footer>
  <div class="cols">
    <div>
      <b>数据来源（只读）</b><br>
      <span class="mono">codex-research/术数学核心理论知识库.json</span> · 结构 / 规则 / 案例 / 数学抽象 / 假说<br>
      <span class="mono">codex-research/象数动力复算.json</span> · 十二消息 / 最短路径 / 五六步叠加 / 延迟校正<br>
      <span class="mono">codex-research/象数与运气状态复核.json</span> · 六十四卦一格 / 六十甲子运气<br>
      <span class="mono">codex-research/候选理论v0.1复算.json</span> · 相位辨识 / 状态归约 / 开环闭环 / 恢复<br>
      <span class="mono">codex-research/候选理论v0.2复算.json</span> · 协纪六等 / 六壬杜传 / 太乙 A/B/C<br>
      <span class="mono">codex-research/65-术数学候选理论v0.2.md</span> · 读法、边界与修订条件<br>
      <span class="mono">research/formal_research_stats.json</span> · 主库正式统计（v0.9.0 审计修复版）<br>
      <span class="mono">research/E-TF02_result_20260616.json</span> · 太乙阴遁初录（单人，待盲核）<br>
      <span class="mono">research/E-TF02_full72_20260616.json</span> · 阴遁 72 项单人转录<br>
      <span class="mono">research/E-TF02_metrics_fixed_20260616.json</span> · 全体/平衡/覆盖订正<br>
      <span class="mono">codex-research/太乙成局留出核验数据.json</span> · 64 行原断 / 多数类基准<br>
      <span class="mono">research/</span> 下的 E-GT01 / E-HJ02 / E-TY03 / 三假说 / 案例簿 / 先秦普查等<br>
      <span class="mono">events.sample.json</span> · 正本元信息与样本口径<br>
      六十四卦名（通行本）与六气主气次序仅作界面标签；卦名与仓库内已有名称的一致性由构建脚本校验，不参与统计或结论。
    </div>
    <div>
      <b>重建</b><br>
      <span class="mono">python tools\build_research.py</span><br>
      输出 <span class="mono">research.html</span>。本页不修改正本、规则与实证结论；<br>
      统计报告与当前正本生成时点不同，样本数以各自文件为准，不合并分母。<br><br>
      <b>导航</b> · <a href="index.html">数据视图</a> · <a href="dial.html">六十甲子圆盘</a> · <a href="research.html">研究工作台</a>
    </div>
  </div>
  <details id="auditPanel" class="hyp-details" style="margin-top:18px;"></details>
</footer>

<script>
const D = __PAYLOAD__;
</script>
<script>
(function () {
  "use strict";

  /* ------------------------------------------------------------------ */
  /* 基础工具                                                           */
  /* ------------------------------------------------------------------ */
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.prototype.slice.call((r || document).querySelectorAll(s));
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[c]));
  const fmt = (x, d) => (x == null || Number.isNaN(Number(x))) ? "—" : Number(x).toFixed(d == null ? 2 : d);
  const pct = (x, d) => (x == null) ? "—" : (Number(x) * 100).toFixed(d == null ? 1 : d) + "%";
  const fmtP = (p) => {
    if (p == null) return "—";
    const n = Number(p);
    if (n < 0.001) return "<0.001";
    const s = String(n);
    const dec = (s.split(".")[1] || "").length;
    return dec < 2 ? n.toFixed(2) : s;
  };
  const trunc = (s, n) => {
    s = String(s == null ? "" : s).replace(/\s+/g, " ");
    return s.length > n ? s.slice(0, n) + "…" : s;
  };
  const POS = ["初", "二", "三", "四", "五", "上"];

  function fmtVal(v) {
    if (v == null) return "—";
    if (typeof v === "boolean") return v ? "是" : "否";
    if (Array.isArray(v)) return v.map(fmtVal).join("；");
    if (typeof v === "object") {
      return Object.keys(v).map((k) => k + "：" + fmtVal(v[k])).join("；");
    }
    return String(v);
  }

  const TYPE_LABEL = {
    kt: "共同结构", rule: "原典规则", case: "复核案例",
    math: "数学抽象", hyp: "待验假说"
  };
  const STATUS_LABEL = {
    unsettled: "未确立", counter: "出现反例", noinput: "无法检验",
    insufficient: "样本不足", notrun: "未执行",
    sealed: "已封存", executed: "已执行", pending: "待执行"
  };

  function typeLabel(type, obj) {
    if (type === "hyp") return obj && obj.executed ? "研究检验" : "待验假说";
    return TYPE_LABEL[type];
  }

  /* ------------------------------------------------------------------ */
  /* 节点索引与关系                                                     */
  /* ------------------------------------------------------------------ */
  const nodes = new Map();

  function register(type, obj, title, sub, text) {
    const key = obj["编号"] || obj.id;
    nodes.set(key, {
      type: type, obj: obj, title: title || key,
      sub: sub || "", text: text || JSON.stringify(obj)
    });
  }

  function caseLabel(c) {
    const keys = Object.keys(c["可核输出"] || {});
    if (keys.length) return keys.slice(0, 2).join(" / ");
    return trunc(c["输入"] || "复核案例", 12);
  }

  D.structures.forEach((s) => register("kt", s, s["主题"], s["比较结论"],
    [s["编号"], s["主题"], s["比较结论"], s["失配警示"], (s["规则"] || []).join(" "), (s["案例"] || []).join(" ")].join(" ")));
  D.rules.forEach((r) => register("rule", r, r["体系"], r["原典"],
    [r["编号"], r["体系"], r["原典"], r["输入"], r["规则与适用"]].join(" ")));
  D.cases.forEach((c) => register("case", c, caseLabel(c), (c["依据"] || []).join(" · ") || "独立案例",
    [c["编号"], c["输入"], JSON.stringify(c["可核输出"] || {}), (c["证据"] || []).join(" "), c["限制"]].join(" ")));
  D.math.forEach((m) => register("math", m, m["名称"], "已复算 " + (m["已复算"] || []).join(" · "),
    [m["编号"], m["名称"], m["假定"], m["判据"], m["限制"]].join(" ")));
  D.hypotheses.forEach((h) => register("hyp", h, h.title || h["命题"], h.status || "",
    [h.id, h.title, h.proposition, h.scope, h.counter, h.status, (h.stage || []).join(" ")].join(" ")));

  function nodeById(id) { return nodes.get(id); }

  function ktViaCases(cases) {
    for (const s of D.structures) {
      if ((cases || []).some((k) => (s["案例"] || []).indexOf(k) >= 0)) return s["编号"];
    }
    return null;
  }

  function ktOf(type, id) {
    if (type === "kt") return id;
    if (type === "rule") {
      const s = D.structures.find((x) => (x["规则"] || []).indexOf(id) >= 0);
      return s ? s["编号"] : null;
    }
    if (type === "case") {
      const s = D.structures.find((x) => (x["案例"] || []).indexOf(id) >= 0);
      return s ? s["编号"] : null;
    }
    if (type === "math") {
      const m = D.math.find((x) => x["编号"] === id);
      return m ? ktViaCases(m["已复算"]) : null;
    }
    if (type === "hyp") {
      const h = D.hypotheses.find((x) => x.id === id);
      return h ? ktViaCases([].concat(h.stage || [], h["依据"] || [])) : null;
    }
    return null;
  }

  function refLinks(refs) {
    if (!refs || !refs.length) return '<span class="fine">未登记</span>';
    return '<div class="refs">' + refs.map((r) => {
      const href = r.href || "#";
      const ext = /^https?:/i.test(href);
      return '<a href="' + esc(href) + '"' + (ext ? ' target="_blank" rel="noopener"' : '') + '>' +
        esc(r.label || href) + "</a>";
    }).join("") + "</div>";
  }

  /* ------------------------------------------------------------------ */
  /* 页首与分层说明                                                     */
  /* ------------------------------------------------------------------ */
  function renderEvidenceLegend() {
    const entries = Object.keys(D.evidence_types || {});
    $("#evidenceLegend").innerHTML = "<summary>证据类型定义（" + entries.length + " 类）</summary>" +
      '<div class="evidence-grid">' + entries.map((k) =>
        '<div class="e"><div class="k">' + esc(k) + '</div><div class="v">' +
        esc(D.evidence_types[k]) + "</div></div>").join("") + "</div>";
  }

  function renderHero() {
    $("#heroVersion").textContent = "v" + D.meta.version + " · " + D.meta.time_range;
    const rows = [
      ["原典规则", D.rules.length, "含原文入口与适用条件"],
      ["复核案例", D.cases.length, "可核输出与限制"],
      ["数学抽象", D.math.length, "假定、判据与反例"],
      ["研究假说", D.hypotheses.length, "含已执行与待执行"]
    ];
    $("#heroCounts").innerHTML = rows.map((r) =>
      '<div class="hero-stat"><span class="n">' + r[1] + "</span><span class=\"k\">" +
      esc(r[0]) + "<em>" + esc(r[2]) + "</em></span></div>").join("");

    const counts = {
      classic: D.rules.length + " 条规则",
      math: D.math.length + " 项抽象",
      hypothesis: D.hypotheses.length + " 个命题",
      empirical: D.stats.formal.n_events_effective + " 条主库样本"
    };
    $("#layers").innerHTML = D.layers.map((l) =>
      '<div class="layer ' + l.key + '"><span class="tag">' + esc(l.tag) + "</span>" +
      "<h3>" + esc(l.title) + " · " + esc(counts[l.key] || "") + "</h3>" +
      "<p>" + esc(l.desc) + "</p></div>").join("");
  }

  function renderLearn() {
    const m = D.meta.counts;
    $("#learnEvents").textContent = m.total + " / A " + (m.grade.A || 0) + " / 已核验 " + (m.stats_verified || 0);
    $("#learnRules").textContent = D.rules.length + " / " + D.cases.length + " / " + D.math.length;
    $("#learnHyps").textContent = D.hypotheses.length;
  }

  const EVENT_ENTRY = D.event_entry;

  function eventCell(k, v, s) {
    return '<div class="cell"><div class="k">' + esc(k) + '</div><div class="v">' + esc(v) +
      '</div><div class="s">' + esc(s) + "</div></div>";
  }

  function eventSources(e) {
    return e.sources.map((s) => ({ label: s.label + (s.verified ? " ✓" : ""), href: s.href }));
  }

  function eventChainHtml(e) {
    if (!e.chain) {
      return '<div class="event-blank" style="margin-top:12px;">本库尚未登记该事件的规则推演或研究链。' +
        "年/月/日干支可读取；吉凶判断与推演留空，不自动补设。" +
        '<div class="refs" style="margin-top:5px;">' +
        '<a href="#graph">去结构地图看规则</a><a href="#deduction">看推演示例</a>' +
        '<a href="' + esc(e.viewer) + '">看同年记录</a></div></div>';
    }
    const steps = e.chain.steps.map((s) =>
      '<div class="chain-step"><div class="sk">' + esc(s.k) + '</div><div class="st">' + esc(s.t) + "</div>" +
      "<p>" + esc(s.p) + "</p>" + refLinks(s.refs) + "</div>").join("");
    return '<div class="event-chain"><div class="chain-top"><h3>' + esc(e.chain.title) +
      '</h3><span class="chain-status ' + esc(e.chain.tone) + '">' + esc(e.chain.status) +
      '</span></div><div class="chain-steps">' + steps + "</div></div>";
  }

  function renderEventTimeline(currentId) {
    const list = EVENT_ENTRY.events;
    const years = list.map((e) => parseInt(e.dateKey.slice(0, 4), 10));
    const minY = Math.min.apply(null, years), maxY = Math.max.apply(null, years);
    const W = 1000, H = 62, L = 24, R = 24, TOP = 16, BOT = 40;
    const x = (y) => L + (y - minY) / Math.max(1, maxY - minY) * (W - L - R);
    const ticks = list.map((e) => {
      const cur = e.id === currentId;
      const xx = x(parseInt(e.dateKey.slice(0, 4), 10)).toFixed(1);
      return '<g class="tl-ev' + (cur ? " cur" : "") + '" data-event="' + esc(e.id) +
        '" tabindex="0" role="button" aria-label="' + esc(e.name + " " + e.dateKey) + '">' +
        "<title>" + esc(e.dateKey + " · " + e.name) + "</title>" +
        '<line class="tl-hit" x1="' + xx + '" y1="10" x2="' + xx + '" y2="46"></line>' +
        '<line class="tl-tick" x1="' + xx + '" y1="' + TOP + '" x2="' + xx + '" y2="' + BOT + '"></line>' +
        (cur ? '<circle class="tl-dot" cx="' + xx + '" cy="' + (TOP - 5) + '" r="3"></circle>' : "") +
        "</g>";
    }).join("");
    const step = maxY - minY > 1400 ? 500 : 200;
    let labels = "";
    for (let y = Math.ceil(minY / step) * step; y <= maxY; y += step) {
      labels += '<text class="tl-label" x="' + x(y).toFixed(1) + '" y="' + (H - 4) +
        '" text-anchor="middle">' + (y <= 0 ? "前" + (-y) : y) + "</text>";
    }
    $("#eventTimeline").innerHTML =
      '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="A 级日精度事件时间轴">' +
      '<line class="tl-axis" x1="' + L + '" y1="' + BOT + '" x2="' + (W - R) + '" y2="' + BOT + '"></line>' +
      ticks + labels + "</svg>" +
      '<div class="tl-cap">' + list.length + " 条已索引事件的时序位置（公元 " + minY + "–" + maxY +
      "）· 点击刻度切换事件；仅示先后，不作密度或因果结论。</div>";
  }

  function renderEventNearby(e) {
    const list = EVENT_ENTRY.events;
    if (!e) { $("#eventNearby").innerHTML = ""; return; }
    const i = list.findIndex((x) => x.id === e.id);
    if (i < 0) { $("#eventNearby").innerHTML = ""; return; }
    const out = [];
    for (let k = Math.max(0, i - 2); k <= Math.min(list.length - 1, i + 2); k++) {
      const x = list[k];
      const label = x.dateKey.slice(0, 4) + " · " + trunc(x.name, 11);
      if (x.id === e.id) {
        out.push('<span class="chip on cur" aria-current="true">' + esc(label) + "</span>");
      } else {
        out.push('<button class="chip" data-event="' + esc(x.id) + '">' + esc(label) + "</button>");
      }
    }
    $("#eventNearby").innerHTML = '<span class="lbl">邻近</span>' + out.join("");
  }

  const AX3 = D.three_axes || {};
  const ET_DIR = (AX3.direction || {}).labels || {};
  const ET_MAG = (AX3.scale || {}).labels || {};
  const ET_TURB = (AX3.process || {}).labels || {};
  const ET_BASIS = (AX3.basis || {}).labels || {};

  function etCell(k, v, cls, s) {
    return '<div class="et-cell"><div class="k">' + esc(k) + '</div><div class="v ' + (cls || "") +
      '">' + esc(v) + '</div><div class="s">' + esc(s) + "</div></div>";
  }

  function eventThreeHtml(e) {
    const reg = e.three || null;
    const sc = e.score;
    const sign = sc == null ? null : (sc > 0 ? 1 : sc < 0 ? -1 : 0);
    const s = reg ? reg.sign : sign;
    const mag = reg ? reg.magnitude : e.impact_weight;
    const turb = reg ? reg.turbulence : null;
    const basis = reg ? reg.basis : "derived";
    const meta = EVENT_ENTRY.three_meta || {};
    const dir = s == null ? "未知" : ET_DIR[s];
    const dirCls = s === -1 ? "neg" : s === 1 ? "pos" : s === 0 ? "neu" : "unknown";
    const basisNote = (reg && turb != null)
      ? "依据：" + (ET_BASIS[basis] || basis) + (reg.turb_note ? " · " + reg.turb_note : "") +
        " · 过程已登记 " + (meta.index_registered == null ? 0 : meta.index_registered) +
        "/" + (meta.index_total == null ? 0 : meta.index_total)
      : "过程评级未登记；方向/规模由研究默认评分与影响权重直接读取，不推断。";
    return '<div class="event-three">' +
      '<div class="event-three-head"><b>三维影响</b><span>方向 · 规模 · 过程 · 社会动荡；证据等级单列</span></div>' +
      '<div class="event-three-grid">' +
        etCell("方向", dir, dirCls, sc == null ? "未评价 · 不并入中性" :
          "净后果" + (e.contested ? " · 评分有争议" : "")) +
        etCell("影响规模", mag == null ? "—" : mag + "/5", mag == null ? "unknown" : "",
          mag == null ? "未评估" : (ET_MAG[mag] || "") + " · 长期影响") +
        etCell("过程剧烈度", turb == null ? "未登记" : turb + "/5", turb == null ? "unknown" : "",
          turb == null ? "不推断" : (ET_TURB[turb] || "") + " · 事件级过程") +
        etCell("社会动荡", "未登记", "unknown", "区域-时间口径 · 待构造") +
      "</div>" +
      '<div class="et-note">空评分记未知，不并入中性；过程是事件级旧底表，不等于社会动荡；社会动荡按修正版区域-时间口径尚未登记；概念独立不等于统计不相关。' +
        esc(basisNote) + "</div>" +
      '<div class="et-note">证据等级 ' + esc(e.grade) +
        " 只表示来源/日期可靠性，不是历史重要性。</div>" +
      '<div class="et-note"><a href="research/动荡度量_三维修正_20260616.md" target="_blank" rel="noopener">三维修正口径</a> · ' +
        '<a href="research/三维评价与影响归属.md" target="_blank" rel="noopener">旧三轴定义</a> · ' +
        '<a href="research/three_dim_extended.md" target="_blank" rel="noopener">事件级底表</a></div>' +
      "</div>";
  }

  function renderEventResult(e) {
    if (!e) return;
    const research = e.research.length ? refLinks(e.research) :
      '<div class="event-blank">本库尚未登记该事件的研究链；不自动生成结论。</div>';
    const rules = e.rules.length ? refLinks(e.rules) :
      '<div class="event-blank">本库尚未登记该事件的适用规则；不做自动匹配。</div>';
    const review = e.review
      ? '<div class="notice jade"><b>数据复核</b> · <a href="' + esc(e.review.href) +
        '" target="_blank" rel="noopener">' + esc(e.review.label) + "</a><br>" + esc(e.review.note) + "</div>"
      : "";
    const jump = e.deduction
      ? '<div class="event-jump"><a href="' + esc(e.deduction.href) + '"' +
        (e.deduction.panel ? ' data-jump-cand="' + esc(e.deduction.panel) + '"' : "") + ">" +
        esc(e.deduction.label) + " →</a></div>"
      : "";
    const list = EVENT_ENTRY.events;
    const idx = list.findIndex((x) => x.id === e.id);
    const prev = list[(idx - 1 + list.length) % list.length];
    const next = list[(idx + 1) % list.length];
    const nav = '<div class="event-matches" style="margin-top:10px;">' +
      '<button class="chip" data-event="' + esc(prev.id) + '">← ' + esc(prev.name) + "</button>" +
      '<button class="chip" data-event="' + esc(next.id) + '">' + esc(next.name) + " →</button></div>";
    $("#eventResult").innerHTML =
      '<div class="event-head"><h3>' + esc(e.name) + '</h3><span class="fine mono">' + esc(e.id) + "</span>" +
      '<span class="status ' + (e.stats_verified ? "st-executed" : "st-insufficient") + '">A 级' +
      (e.stats_verified ? " · 已核验" : " · 未入主统计") + "</span></div>" +
      '<div class="event-meta">' + esc(e.period) + " · " + esc(e.category) + " · " + esc(e.display) +
      "（推算格里历） · 日期精度 日</div>" +
      '<div class="event-data">' +
      eventCell("年干支", e.year, e.year_note) +
      eventCell("月干支", e.month, e.month_note) +
      eventCell("日干支", e.day, e.day === "—" ? "未计算" : "JDN 连续日序") +
      eventCell("纪年差异", e.year_alt, "公历年 / 立春年 / 农历年") +
      "</div>" +
      eventThreeHtml(e) +
      '<div class="event-links"><b>原文入口</b>' +
      (e.sources.length ? refLinks(eventSources(e)) : '<span class="event-blank">未登记</span>') +
      '<a href="' + esc(e.viewer) + '">数据视图 · 同年记录 →</a>' +
      (e.year && e.year !== "—" ? '<a href="dial.html?gz=' + encodeURIComponent(e.year) + '">圆盘 · 该年干支 →</a>' : "") +
      "</div>" +
      '<div class="event-cols"><div class="event-col"><h4>适用规则</h4>' + rules +
      '</div><div class="event-col"><h4>相关研究</h4>' + research + "</div></div>" +
      review + eventChainHtml(e) + jump + nav;
    renderEventTimeline(e.id);
    renderEventNearby(e);
  }

  function renderEventEmpty(dateKey) {
    $("#eventMatches").innerHTML = "";
    const list = EVENT_ENTRY.events;
    let idx = list.findIndex((e) => e.dateKey > dateKey);
    if (idx < 0) idx = list.length;
    const prev = list[(idx - 1 + list.length) % list.length];
    const next = list[idx % list.length];
    $("#eventResult").innerHTML =
      '<div class="event-head"><h3>该日期暂无索引记录</h3></div>' +
      '<div class="event-meta">' + esc(dateKey) + '</div>' +
      '<div class="event-blank">本库 A 级、日精度事件中没有这一日期。年/月/日干支不在此处补算，规则与结论留空。' +
      "可改选最近的前后记录，或到数据视图检索。</div>" +
      '<div class="event-matches" style="margin-top:10px;">' +
      '<button class="chip" data-event="' + esc(prev.id) + '">← ' + esc(prev.name) + " · " + esc(prev.dateKey) + "</button>" +
      '<button class="chip" data-event="' + esc(next.id) + '">' + esc(next.name) + " · " + esc(next.dateKey) + " →</button></div>" +
      '<div class="event-links"><a href="index.html">打开数据视图 →</a></div>';
    renderEventTimeline(null);
    renderEventNearby(null);
  }

  function selectEvent(eid) {
    const e = EVENT_ENTRY.events.find((x) => x.id === eid);
    if (!e) return;
    $("#eventSelect").value = eid;
    $("#eventDate").value = e.dateKey;
    $("#eventMatches").innerHTML = "";
    renderEventResult(e);
  }

  function renderEventEntry() {
    const sel = $("#eventSelect");
    sel.innerHTML = EVENT_ENTRY.events.map((e) =>
      '<option value="' + esc(e.id) + '">' + esc(e.name) + " · " + esc(e.display) + "</option>").join("");
    $("#eventPicks").innerHTML = EVENT_ENTRY.quick.map((id) => {
      const e = EVENT_ENTRY.events.find((x) => x.id === id);
      return e ? '<button class="chip" data-event="' + esc(id) + '">' + esc(e.name) + "</button>" : "";
    }).join("");
    $("#eventDate").min = EVENT_ENTRY.date_min;
    $("#eventDate").max = EVENT_ENTRY.date_max;
    $("#eventCount").textContent = "已索引 " + EVENT_ENTRY.total_indexed + " / " +
      EVENT_ENTRY.event_total + " 条 · " + EVENT_ENTRY.criteria + " · 公元 " +
      EVENT_ENTRY.date_range + " 年 · 日期为推算格里历";
    selectEvent(EVENT_ENTRY.default);
    const wanted = new URLSearchParams(location.search).get("event");
    if (wanted && EVENT_ENTRY.events.some((x) => x.id === wanted)) selectEvent(wanted);

    sel.addEventListener("change", function () { selectEvent(this.value); });
    $("#eventTimeline").addEventListener("keydown", (ev) => {
      if (ev.key !== "Enter" && ev.key !== " ") return;
      const g = ev.target.closest("[data-event]");
      if (!g) return;
      ev.preventDefault();
      selectEvent(g.getAttribute("data-event"));
    });
    $("#eventDate").addEventListener("change", function () {
      const key = this.value;
      const matches = EVENT_ENTRY.events.filter((e) => e.dateKey === key);
      if (!matches.length) {
        renderEventEmpty(key);
        return;
      }
      selectEvent(matches[0].id);
      $("#eventDate").value = key;
      if (matches.length > 1) {
        $("#eventMatches").innerHTML = matches.map((e) =>
          '<button class="chip" data-event="' + esc(e.id) + '">' + esc(e.name) + "</button>").join("");
      }
    });
    $("#eventEntry").addEventListener("click", (ev) => {
      const eventBtn = ev.target.closest("[data-event]");
      if (eventBtn) {
        selectEvent(eventBtn.getAttribute("data-event"));
        return;
      }
      const jump = ev.target.closest("[data-jump-cand]");
      if (jump) {
        ev.preventDefault();
        const panel = jump.getAttribute("data-jump-cand");
        const v02 = $("#candVer button[data-ver='v02']");
        if (v02) v02.click();
        const tab = $("#candV2Tabs button[data-v2panel='" + panel + "']");
        if (tab) tab.click();
        $("#candidate").scrollIntoView({ behavior: "smooth", block: "start" });
        return;
      }
      const a = ev.target.closest("a[href^='#node-']");
      if (!a) return;
      ev.preventDefault();
      const id = a.getAttribute("href").slice(6);
      const n = nodeById(id);
      if (n) {
        selectNode(n.type, id);
        $("#graph").scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
  }

  /* ------------------------------------------------------------------ */
  /* 知识图谱                                                           */
  /* ------------------------------------------------------------------ */
  let currentKT = D.structures[0]["编号"];
  let selected = { type: "kt", id: currentKT };

  function renderKtChips() {
    $("#ktChips").innerHTML = D.structures.map((s) =>
      '<button class="chip' + (s["编号"] === currentKT ? " on" : "") +
      '" data-kt="' + esc(s["编号"]) + '">' + esc(s["编号"]) + " · " + esc(s["主题"]) + "</button>").join("");
    $$("#ktChips .chip").forEach((b) => b.addEventListener("click", () => {
      currentKT = b.getAttribute("data-kt");
      selected = { type: "kt", id: currentKT };
      renderKtChips(); renderGraph(); renderDetail("kt", currentKT);
    }));
  }

  function nodeSvg(type, obj, x, y) {
    const id = obj["编号"] || obj.id;
    const n = nodeById(id) || { title: id, sub: "" };
    let title, sub;
    if (type === "rule") { title = obj["体系"]; sub = trunc(obj["原典"], 18); }
    else if (type === "case") { title = caseLabel(obj); sub = (obj["依据"] || []).join(" · ") || "独立案例"; }
    else if (type === "math") { title = obj["名称"]; sub = "已复算 " + (obj["已复算"] || []).join(" · "); }
    else { title = obj.title || obj["命题"]; sub = STATUS_LABEL[obj.status_tag] || trunc(obj["状态"] || "", 12); }
    const sel = (selected.id === id ? " sel" : "");
    const aria = typeLabel(type, obj) + " " + id + " " + title;
    return '<g class="gnode' + sel + '" data-type="' + type + '" data-id="' + esc(id) +
      '" tabindex="0" role="button" aria-label="' + esc(aria) + '">' +
      "<title>" + esc(typeLabel(type, obj) + " " + id + " · " + title) + "</title>" +
      '<rect x="' + (x - 80) + '" y="' + (y - 22) + '" width="160" height="44" rx="5"></rect>' +
      '<text x="' + (x - 70) + '" y="' + (y - 4) + '"><tspan class="nid">' + esc(id) +
      '</tspan><tspan dx="7" class="nt">' + esc(trunc(title, 10)) + "</tspan></text>" +
      '<text x="' + (x - 70) + '" y="' + (y + 12) + '" class="ns">' + esc(trunc(sub, 13)) + "</text></g>";
  }

  function edgePath(x1, y1, x2, y2) {
    const mx = (x1 + x2) / 2;
    return "M" + x1 + "," + y1 + " C" + mx + "," + y1 + " " + mx + "," + y2 + " " + x2 + "," + y2;
  }

  function renderGraph() {
    const kt = D.structures.find((s) => s["编号"] === currentKT);
    const ruleItems = (kt["规则"] || []).map((id) => nodeById(id)).filter(Boolean).map((n) => n.obj);
    const caseItems = (kt["案例"] || []).map((id) => nodeById(id)).filter(Boolean).map((n) => n.obj);
    const rightAll = [];
    D.math.forEach((m) => {
      if ((m["已复算"] || []).some((k) => (kt["案例"] || []).indexOf(k) >= 0)) rightAll.push({ type: "math", obj: m });
    });
    D.hypotheses.forEach((h) => {
      const ks = [].concat(h.stage || [], h["依据"] || []);
      if (ks.some((k) => (kt["案例"] || []).indexOf(k) >= 0)) rightAll.push({ type: "hyp", obj: h });
    });
    const seen = {};
    const rightItems = [];
    rightAll.forEach((x) => {
      const id = x.obj["编号"] || x.obj.id;
      const key = x.type + ":" + id;
      if (!seen[key]) { seen[key] = 1; rightItems.push(x); }
    });
    rightItems.sort((a, b) => (a.type === b.type ? 0 : (a.type === "math" ? -1 : 1)));
    const rightShown = rightItems.slice(0, 5);
    const overflow = rightItems.length - rightShown.length;

    const W = 760, H = 500, top = 160, bottom = 468;
    const cols = [
      { x: 112, items: ruleItems, type: "rule" },
      { x: 380, items: caseItems, type: "case" },
      { x: 650, items: rightShown.map((x) => x.obj), type: "right" }
    ];
    const maxRows = Math.max(ruleItems.length, caseItems.length, rightShown.length, 1);
    const step = maxRows > 1 ? Math.min(62, (bottom - top) / (maxRows - 1)) : 0;
    const startY = top + (bottom - top - (maxRows - 1) * step) / 2;
    const yOf = (i, n) => n <= 1 ? (top + bottom) / 2 : startY + i * step;

    let svg = '<svg viewBox="0 0 760 500" role="img" aria-label="知识图谱：' + esc(kt["主题"]) + '">';

    // 结构中心
    svg += '<g class="hub gnode' + (selected.type === "kt" ? " sel" : "") + '" data-type="kt" data-id="' +
      esc(kt["编号"]) + '" tabindex="0" role="button" aria-label="共同结构 ' + esc(kt["编号"]) + ' ' + esc(kt["主题"]) + '">' +
      "<title>" + esc("共同结构 " + kt["编号"] + " · " + kt["主题"]) + "</title>" +
      '<rect x="300" y="20" width="160" height="70" rx="7"></rect>' +
      '<text x="380" y="44" text-anchor="middle" class="hid">' + esc(kt["编号"]) + "</text>" +
      '<text x="380" y="62" text-anchor="middle" class="ht">' + esc(kt["主题"]) + "</text>" +
      '<text x="380" y="80" text-anchor="middle" class="hs">共同结构</text></g>';

    const rulePos = {};
    ruleItems.forEach((r, i) => { rulePos[r["编号"]] = yOf(i, ruleItems.length); });
    caseItems.forEach((c, i) => {
      const y = yOf(i, caseItems.length);
      // 中心 → 案例
      svg += '<path class="gedge" data-a="' + esc(kt["编号"]) + '" data-b="' + esc(c["编号"]) +
        '" d="M380,90 C380,112 380,112 380,' + (y - 22) + '"></path>';
      // 案例 → 规则（仅本结构列出的规则）
      (c["依据"] || []).forEach((rid) => {
        if (rulePos[rid] != null) {
          svg += '<path class="gedge rule" data-a="' + esc(c["编号"]) + '" data-b="' + esc(rid) +
            '" d="' + edgePath(300, y, 190, rulePos[rid]) + '"></path>';
        }
      });
    });
    ruleItems.forEach((r, i) => {
      const y = yOf(i, ruleItems.length);
      svg += '<path class="gedge" data-a="' + esc(kt["编号"]) + '" data-b="' + esc(r["编号"]) +
        '" d="M380,90 C380,114 112,114 112,' + (y - 22) + '"></path>';
    });

    // 右侧节点与连线
    rightShown.forEach((x, i) => {
      const y = yOf(i, rightShown.length);
      const id = x.obj["编号"] || x.obj.id;
      const linked = x.type === "math" ? (x.obj["已复算"] || []) : [].concat(x.obj.stage || [], x.obj["依据"] || []);
      caseItems.forEach((c, ci) => {
        if (linked.indexOf(c["编号"]) >= 0) {
          svg += '<path class="gedge right" data-a="' + esc(c["编号"]) + '" data-b="' + esc(id) +
            '" d="' + edgePath(460, yOf(ci, caseItems.length), 570, y) + '"></path>';
        }
      });
    });

    // 节点
    ruleItems.forEach((r, i) => { svg += nodeSvg("rule", r, 112, yOf(i, ruleItems.length)); });
    caseItems.forEach((c, i) => { svg += nodeSvg("case", c, 380, yOf(i, caseItems.length)); });
    rightShown.forEach((x, i) => { svg += nodeSvg(x.type, x.obj, 650, yOf(i, rightShown.length)); });

    if (!rightShown.length) {
      svg += '<text x="650" y="' + yOf(0, 1) + '" text-anchor="middle" class="gcol" style="letter-spacing:0;">暂无直接关联</text>';
    }
    if (overflow > 0) {
      svg += '<text x="650" y="496" text-anchor="middle" class="gcol" style="letter-spacing:0;">另有 ' + overflow + ' 个节点未展开</text>';
    }
    svg += "</svg>";
    $("#graphStage").innerHTML = svg;

    $$("#graphStage .gnode").forEach((g) => {
      g.addEventListener("click", () => selectNode(g.getAttribute("data-type"), g.getAttribute("data-id")));
      g.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          selectNode(g.getAttribute("data-type"), g.getAttribute("data-id"));
        }
      });
    });
    highlightGraph();
  }

  function highlightGraph() {
    $$("#graphStage .gnode").forEach((g) => {
      g.classList.toggle("sel", g.getAttribute("data-id") === selected.id);
    });
    $$("#graphStage .gedge").forEach((p) => {
      p.classList.toggle("active",
        p.getAttribute("data-a") === selected.id || p.getAttribute("data-b") === selected.id);
    });
  }

  function nodeChip(id, type, label) {
    return '<button class="node-chip' + (type === "case" ? " case" : "") +
      '" data-node-type="' + type + '" data-node-id="' + esc(id) + '">' + esc(label || id) + "</button>";
  }

  function outputTable(obj) {
    const keys = Object.keys(obj || {});
    if (!keys.length) return '<p class="fine">无逐项输出。</p>';
    return '<table class="output-table">' + keys.map((k) =>
      "<tr><th>" + esc(k) + "</th><td>" + esc(fmtVal(obj[k])) + "</td></tr>").join("") + "</table>";
  }

  function renderDetail(type, id) {
    const n = nodeById(id);
    if (!n) { $("#graphDetail").innerHTML = '<p class="fine">未找到节点 ' + esc(id) + "。</p>"; return; }
    const o = n.obj;
    let h = '<div class="pill">' + typeLabel(type, o) + " · " + esc(id) + "</div>";

    if (type === "kt") {
      h += "<h3>" + esc(o["主题"]) + '</h3><div class="sub">共同结构 · 比较归纳</div>';
      h += "<h4>比较结论</h4><p>" + esc(o["比较结论"]) + "</p>";
      h += '<div class="notice">' + esc(o["失配警示"]) + "</div>";
      h += "<h4>关联规则</h4><div class=\"chips\">" +
        (o["规则"] || []).map((x) => nodeChip(x, "rule", x)).join("") + "</div>";
      h += "<h4>复核案例</h4><div class=\"chips\">" +
        (o["案例"] || []).map((x) => nodeChip(x, "case", x)).join("") + "</div>";
      const notes = D.structure_notes.filter((x) => x["结构"] === id);
      if (notes.length) {
        h += '<div class="block"><h4>共同结构续证</h4>' + notes.map((x) =>
          "<p>" + esc(x["归纳"]) + '</p><div class="legend-inline">' +
          (x["规则"] || []).map((r) => nodeChip(r, "rule", r)).join("") +
          (x["案例"] || []).map((k) => nodeChip(k, "case", k)).join("") + "</div>").join("") + "</div>";
      }
      h += '<div class="block"><h4>说明</h4><p class="fine">共同结构是项目对读后的比较归纳，不指单一原典；具体判断须回到下列规则与案例的版本、输入和适用条件。</p></div>';
    } else if (type === "rule") {
      h += "<h3>" + esc(o["体系"]) + '</h3><div class="sub">' + esc(o["原典"]) + "</div>";
      h += '<dl class="kv"><dt>输入</dt><dd>' + esc(o["输入"]) + "</dd>" +
        "<dt>规则与适用</dt><dd>" + esc(o["规则与适用"]) + "</dd></dl>";
      const cs = D.cases.filter((c) => (c["依据"] || []).indexOf(id) >= 0);
      h += "<h4>引用此规则的案例</h4><div class=\"chips\">" +
        (cs.length ? cs.map((c) => nodeChip(c["编号"], "case", c["编号"])).join("") : '<span class="fine">暂无</span>') + "</div>";
      h += '<div class="block"><h4>原始资料</h4>' + refLinks(o["原文入口"] ? [{ label: "原文入口", href: o["原文入口"] }] : []) + "</div>";
    } else if (type === "case") {
      h += "<h3>" + esc(caseLabel(o)) + '</h3><div class="sub">复核案例 · ' + esc(o["编号"]) + "</div>";
      h += '<dl class="kv"><dt>依据</dt><dd><div class="chips">' +
        ((o["依据"] || []).length ? o["依据"].map((r) => nodeChip(r, "rule", r)).join("") : '<span class="fine">无直接规则</span>') +
        "</div></dd><dt>输入</dt><dd>" + esc(o["输入"]) + "</dd></dl>";
      h += "<h4>可核输出</h4>" + outputTable(o["可核输出"]);
      h += "<h4>证据类型</h4><div class=\"chips\">" +
        (o["证据"] || []).map((e) => '<span class="hyp-kind">' + esc(e) + "</span>").join("") + "</div>";
      h += "<h4>限制</h4><p>" + esc(o["限制"]) + "</p>";
      const refs = [];
      if (o["原文入口"]) refs.push({ label: "原文入口", href: o["原文入口"] });
      if (o["补例原文"]) refs.push({ label: "补例原文", href: o["补例原文"] });
      if (o["复核数据"]) refs.push({ label: o["复核数据"], href: "codex-research/" + o["复核数据"] });
      if (o["论文"]) refs.push({ label: "论文", href: o["论文"] });
      if (o["出处"]) refs.push({ label: o["出处"], href: "codex-research/" + o["出处"] });
      h += '<div class="block"><h4>原始资料</h4>' + refLinks(refs) + "</div>";
      const hs = D.hypotheses.filter((x) => [].concat(x.stage || [], x["依据"] || []).indexOf(id) >= 0);
      if (hs.length) {
        h += "<h4>涉及假说</h4><div class=\"chips\">" +
          hs.map((x) => nodeChip(x.id, "hyp", x.id)).join("") + "</div>";
      }
    } else if (type === "math") {
      h += "<h3>" + esc(o["名称"]) + '</h3><div class="sub">数学抽象 · ' + esc(o["编号"]) + "</div>";
      h += '<dl class="kv"><dt>假定</dt><dd>' + esc(o["假定"]) + "</dd>" +
        "<dt>判据</dt><dd>" + esc(o["判据"]) + "</dd>" +
        "<dt>限制</dt><dd>" + esc(o["限制"]) + "</dd></dl>";
      h += "<h4>已复算</h4><div class=\"chips\">" +
        (o["已复算"] || []).map((k) => nodeChip(k, "case", k)).join("") + "</div>";
      const refs = [];
      if (o["现代出处"]) refs.push({ label: "现代出处", href: o["现代出处"] });
      h += '<div class="block"><h4>原始资料</h4>' + refLinks(refs) + "</div>";
    } else if (type === "hyp") {
      h += "<h3>" + esc(o.title || o["命题"]) + '</h3><div class="sub">' +
        (o.group === "research" ? "研究检验" : "知识库假说") + " · " + esc(o.kind || "") + "</div>";
      h += "<p>" + esc(o.proposition || o["命题"]) + "</p>";
      if (o.note) h += '<p class="fine">' + esc(o.note) + "</p>";
      h += '<dl class="kv"><dt>状态</dt><dd>' + esc(o.status || o["状态"]) + "</dd>" +
        "<dt>比较范围</dt><dd>" + esc(o.scope || o["比较范围"]) + "</dd>" +
        "<dt>反证条件</dt><dd>" + esc(o.counter || o["反证"]) + "</dd></dl>";
      h += "<h4>阶段证据</h4><div class=\"chips\">" +
        ((o.stage || []).length ? o.stage.map((k) => nodeChip(k, "case", k)).join("") : '<span class="fine">暂无</span>') + "</div>";
      h += '<div class="block"><h4>原始资料</h4>' + refLinks(o.refs) +
        '<p style="margin-top:8px;"><a href="#' + esc(o.anchor || ("hyp-" + o.id)) + '">在实证台账中查看此命题 →</a></p></div>';
    }
    $("#graphDetail").innerHTML = h;
    $$("#graphDetail [data-node-type]").forEach((b) => {
      b.addEventListener("click", () => selectNode(b.getAttribute("data-node-type"), b.getAttribute("data-node-id")));
    });
    $$('#graphDetail a[href^="#node-"]').forEach((a) => {
      a.addEventListener("click", (e) => {
        e.preventDefault();
        const id2 = a.getAttribute("href").slice(6);
        const n2 = nodeById(id2);
        if (n2) selectNode(n2.type, id2);
      });
    });
  }

  function selectNode(type, id) {
    selected = { type: type, id: id };
    if (type === "kt") {
      currentKT = id;
      renderKtChips(); renderGraph();
    } else {
      const kt = ktOf(type, id);
      if (kt && kt !== currentKT) {
        currentKT = kt;
        renderKtChips(); renderGraph();
      } else {
        highlightGraph();
      }
    }
    renderDetail(type, id);
  }

  function initSearch() {
    const input = $("#nodeSearch");
    const box = $("#searchResults");
    const items = Array.from(nodes.values());
    input.addEventListener("input", function () {
      const q = input.value.trim().toLowerCase();
      if (!q) { box.classList.remove("on"); box.innerHTML = ""; return; }
      const rank = (n) => {
        const id = String(n.obj["编号"] || n.obj.id || "").toLowerCase();
        if (id === q) return 0;
        if (id.indexOf(q) === 0) return 1;
        if (n.title.toLowerCase().indexOf(q) === 0) return 2;
        if (n.title.toLowerCase().indexOf(q) >= 0) return 3;
        return 4;
      };
      const hits = items.filter((n) =>
        (n.obj["编号"] || n.obj.id || "").toLowerCase().indexOf(q) >= 0 ||
        n.title.toLowerCase().indexOf(q) >= 0 ||
        n.sub.toLowerCase().indexOf(q) >= 0 ||
        n.text.toLowerCase().indexOf(q) >= 0
      ).sort((a, b) => rank(a) - rank(b)).slice(0, 14);
      box.innerHTML = hits.length ? hits.map((n) =>
        '<div class="search-item" data-type="' + n.type + '" data-id="' +
        esc(n.obj["编号"] || n.obj.id) + '"><b>' + esc(n.obj["编号"] || n.obj.id) + "</b>" +
        esc(typeLabel(n.type, n.obj)) + " · " + esc(trunc(n.title, 26)) + "</div>").join("")
        : '<div class="search-item">没有匹配项</div>';
      box.classList.add("on");
      $$(".search-item", box).forEach((el) => el.addEventListener("click", () => {
        const type = el.getAttribute("data-type");
        const id = el.getAttribute("data-id");
        if (type) {
          selectNode(type, id);
          $("#graph").scrollIntoView({ behavior: "smooth", block: "start" });
        }
        box.classList.remove("on");
        input.value = "";
      }));
    });
    document.addEventListener("click", (e) => {
      if (!e.target.closest(".search-wrap")) box.classList.remove("on");
    });
  }

  /* ------------------------------------------------------------------ */
  /* 十二消息                                                           */
  /* ------------------------------------------------------------------ */
  const MSG = D.deduction.messages.orbit;
  let msgIndex = 0;

  function glyph(bits) {
    let s = '<svg class="glyph" viewBox="0 0 44 44" aria-hidden="true">';
    for (let i = 0; i < 6; i++) {
      const y = 38 - i * 7;
      if (bits[i] === "1") {
        s += '<rect x="4" y="' + y + '" width="36" height="3" rx="1.2"></rect>';
      } else {
        s += '<rect x="4" y="' + y + '" width="15.5" height="3" rx="1.2"></rect>';
        s += '<rect x="24.5" y="' + y + '" width="15.5" height="3" rx="1.2"></rect>';
      }
    }
    return s + "</svg>";
  }

  function renderMsgGrid() {
    $("#msgGrid").innerHTML = MSG.map((m, i) =>
      '<button class="msg-card' + (i === msgIndex ? " on" : "") + '" data-i="' + i +
      '" aria-pressed="' + (i === msgIndex) + '">' + glyph(m.bits) +
      '<span class="nm">' + esc(m.gua) + '</span><span class="br">' +
      esc(D.deduction.message_branches[i]) + " · 阳" + m.yang + "</span></button>").join("");
    $$("#msgGrid .msg-card").forEach((b) => b.addEventListener("click", () => selectMsg(Number(b.getAttribute("data-i")))));
  }

  function renderMsgDetail() {
    const m = MSG[msgIndex];
    const prev = MSG[(msgIndex + 11) % 12];
    const next = MSG[(msgIndex + 1) % 12];
    const opts = D.deduction.messages.next_yang_options[String(m.yang)] || [];
    $("#msgDetail").innerHTML = '<div class="msg-detail">' +
      "<div>" + glyph(m.bits) + "</div>" +
      "<div><div class=\"phase\">PHASE " + String(msgIndex).padStart(2, "0") +
      " · 月建 " + esc(D.deduction.message_branches[msgIndex]) + "</div>" +
      "<h3>" + esc(m.gua) + "</h3>" +
      '<div class="fine mono">爻画 ' + m.bits + "（初至上） · 阳数 " + m.yang + "</div>" +
      '<dl class="kv"><dt>前一位</dt><dd>' + esc(prev.gua) + "（阳" + prev.yang + "）</dd>" +
      "<dt>后一位</dt><dd>" + esc(next.gua) + "（阳" + next.yang + "）</dd>" +
      "<dt>阳数后继</dt><dd>" + (opts.length ? opts.join(" 或 ") : "—") + "</dd></dl>" +
      '<div class="notice" style="margin-top:12px;">只保留阳数时，阳数 ' + m.yang +
      " 对应 " + opts.length + " 个可能后继；具体是哪一卦，须由爻位与操作规则决定（K56 / M01）。</div>" +
      '<div class="controls" style="margin-top:12px;"><button class="ghost" id="msgPrev">← 上一相位</button>' +
      '<button class="ghost" id="msgNext">下一相位 →</button></div></div></div>';
    $("#msgPrev").addEventListener("click", () => selectMsg((msgIndex + 11) % 12));
    $("#msgNext").addEventListener("click", () => selectMsg((msgIndex + 1) % 12));
  }

  function renderYangChart() {
    const W = 640, H = 150, padL = 32, padR = 14, padT = 14, padB = 28;
    const step = (W - padL - padR) / 11;
    const pts = MSG.map((m, i) => ({
      x: padL + i * step,
      y: H - padB - (m.yang / 6) * (H - padT - padB)
    }));
    let s = '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="十二消息阳数轨迹">';
    [0, 3, 6].forEach((v) => {
      const y = H - padB - (v / 6) * (H - padT - padB);
      s += '<line x1="' + padL + '" y1="' + y + '" x2="' + (W - padR) + '" y2="' + y +
        '" stroke="#242b37" stroke-width="1"></line>';
      s += '<text x="' + (padL - 8) + '" y="' + (y + 3) + '" text-anchor="end" fill="#6f7887" font-size="9">' + v + "</text>";
    });
    s += '<path d="' + pts.map((p, i) => (i ? "L" : "M") + p.x + "," + p.y).join(" ") +
      '" fill="none" stroke="#c9a96e" stroke-width="1.4"></path>';
    pts.forEach((p, i) => {
      const on = i === msgIndex;
      s += '<circle cx="' + p.x + '" cy="' + p.y + '" r="' + (on ? 4 : 2.4) +
        '" fill="' + (on ? "#e0c894" : "#8f8878") + '"></circle>';
      s += '<text x="' + p.x + '" y="' + (H - 10) + '" text-anchor="middle" fill="' +
        (on ? "#e0c894" : "#6f7887") + '" font-size="9">' + esc(MSG[i].gua) + "</text>";
    });
    s += "</svg>";
    $("#yangChart").innerHTML = s;
  }

  function selectMsg(i) {
    msgIndex = (i + 12) % 12;
    renderMsgGrid(); renderMsgDetail(); renderYangChart();
  }

  /* ------------------------------------------------------------------ */
  /* 卦变最短路径                                                       */
  /* ------------------------------------------------------------------ */
  const GUAS = Object.keys(D.gua_names).map((bits) => ({ bits: bits, name: D.gua_names[bits] }));
  function popcount(bits) { return bits.split("").filter((x) => x === "1").length; }
  function nameOf(bits) { return D.gua_names[bits] || bits; }
  let pathIndex = 0;
  let lastPathInfo = null;

  function setupPathSelects() {
    const startSel = $("#pathStart"), goalSel = $("#pathGoal");
    startSel.innerHTML = GUAS.map((g) => '<option value="' + g.bits + '">' + g.name + " · " + g.bits + "</option>").join("");
    startSel.value = "110000";
    syncGoalOptions();
    goalSel.value = "001100";
    startSel.addEventListener("change", () => { pathIndex = 0; syncGoalOptions(); renderPath(); });
    goalSel.addEventListener("change", () => { pathIndex = 0; renderPath(); });
    $("#pathPrev").addEventListener("click", () => { if (lastPathInfo) { pathIndex = (pathIndex + lastPathInfo.paths.length - 1) % lastPathInfo.paths.length; renderPath(); } });
    $("#pathNext").addEventListener("click", () => { if (lastPathInfo) { pathIndex = (pathIndex + 1) % lastPathInfo.paths.length; renderPath(); } });
  }

  function syncGoalOptions() {
    const start = $("#pathStart").value;
    const n = popcount(start);
    const goalSel = $("#pathGoal");
    const old = goalSel.value;
    const list = GUAS.filter((g) => popcount(g.bits) === n);
    goalSel.innerHTML = list.map((g) => '<option value="' + g.bits + '">' + g.name + " · " + g.bits + "</option>").join("");
    if (list.some((g) => g.bits === old)) goalSel.value = old;
    else goalSel.value = list.filter((g) => g.bits !== start)[0] ? list.filter((g) => g.bits !== start)[0].bits : list[0].bits;
  }

  function routeData(start, goal) {
    const surplus = [], deficit = [];
    for (let i = 0; i < 6; i++) {
      if (start[i] === "1" && goal[i] === "0") surplus.push(i);
      if (start[i] === "0" && goal[i] === "1") deficit.push(i);
    }
    const m = surplus.length;
    const total = D.deduction.route_total_by_m[String(m)] || 0;
    if (m === 0) return { m: m, total: 1, paths: [[start]], cap: 36, surplus: surplus, deficit: deficit };
    const paths = [];
    const cap = 36;
    function rec(cur, usedS, usedD, mids) {
      if (paths.length >= cap) return;
      if (mids.length === m) {
        paths.push([start].concat(mids.slice(0, -1), [goal]));
        return;
      }
      for (let si = 0; si < surplus.length; si++) {
        if (usedS[si]) continue;
        for (let di = 0; di < deficit.length; di++) {
          if (usedD[di]) continue;
          const arr = cur.split("");
          arr[surplus[si]] = "0"; arr[deficit[di]] = "1";
          const usedS2 = usedS.slice(); usedS2[si] = 1;
          const usedD2 = usedD.slice(); usedD2[di] = 1;
          rec(arr.join(""), usedS2, usedD2, mids.concat([arr.join("")]));
        }
      }
    }
    rec(start, [], [], []);
    return { m: m, total: total, paths: paths, cap: cap, surplus: surplus, deficit: deficit };
  }

  function renderPath() {
    const start = $("#pathStart").value, goal = $("#pathGoal").value;
    const view = $("#pathView");
    if (popcount(start) !== popcount(goal)) {
      lastPathInfo = null;
      view.innerHTML = '<div class="notice">两卦阳数不同，不在“一次交换一阴一阳”的模型内；请选择同阳数的终点。</div>';
      return;
    }
    const info = routeData(start, goal);
    lastPathInfo = info;
    if (pathIndex >= info.paths.length) pathIndex = 0;
    const path = info.paths[pathIndex] || [start];
    const bitsLabel = path.map((b) => nameOf(b)).join(" → ");
    let flow = "";
    path.forEach((b, i) => {
      if (i) flow += '<span class="arrow">→</span>';
      flow += '<div class="path-step' + (i === path.length - 1 ? " goal" : "") + '">' +
        glyph(b) + '<span class="nm">' + esc(nameOf(b)) + '</span><span class="bits">' + b + "</span></div>";
    });
    const moveLabels = [];
    for (let i = 1; i < path.length; i++) {
      const a = path[i - 1], b = path[i];
      const changed = [];
      for (let j = 0; j < 6; j++) if (a[j] !== b[j]) changed.push(j);
      if (changed.length === 2) moveLabels.push(POS[changed[0]] + "↔" + POS[changed[1]]);
    }
    view.innerHTML = '<div class="path-stats">' +
      "<span>阳数 <b>" + popcount(start) + "</b></span>" +
      "<span>最少 <b>" + info.m + "</b> 步</span>" +
      "<span>最短路径 <b>" + info.total + "</b> 条</span>" +
      "<span>当前第 <b>" + (pathIndex + 1) + "</b> / " + info.paths.length + " 条</span>" +
      (info.total > info.cap ? "<span>仅展开前 <b>" + info.cap + "</b> 条</span>" : "") +
      '</div><div class="fine" style="margin-bottom:10px;">' + esc(bitsLabel) + "</div>" +
      '<div class="path-flow">' + flow + "</div>" +
      '<div class="moves">交换位置：' + moveLabels.join(" · ") +
      '（初 = 最下，上 = 最上）</div>' +
      (start === "110000" && goal === "001100"
        ? '<div class="notice jade" style="margin-top:12px;">K56 复核：临 → 小过，最少 2 步，共 4 条最短路径；此处与仓库数据一致。</div>'
        : "");
  }

  /* ------------------------------------------------------------------ */
  /* 五运六气                                                           */
  /* ------------------------------------------------------------------ */
  const YQ = D.deduction.yunqi.rows;
  let yqIndex = 0;

  const NY = D.nayin || { hexagrams: [], he_pairs: [], chong_pairs: [], cases: [], counts: {} };
  const NY_BY_BITS = {}, NY_BY_NAME = {};
  NY.hexagrams.forEach((h) => { NY_BY_BITS[h.bits] = h; NY_BY_NAME[h.name] = h; });
  let nyName = NY.cases.length ? NY.cases[0].name : (NY.hexagrams[0] || {}).name;
  const nyMoving = new Set(NY.cases.length ? NY.cases[0].moving : [4]);
  const NY_POS = ["初", "二", "三", "四", "五", "上"];

  function nyRelation(a, b) {
    const hit = (p) => (p[0] === a && p[1] === b) || (p[0] === b && p[1] === a);
    if ((NY.he_pairs || []).some(hit)) return { t: "合", cls: "he" };
    if ((NY.chong_pairs || []).some(hit)) return { t: "冲", cls: "chong" };
    return { t: "—", cls: "none" };
  }

  function nyFlip(bits, moving) {
    const arr = bits.split("");
    moving.forEach((m) => { arr[m - 1] = arr[m - 1] === "1" ? "0" : "1"; });
    return arr.join("");
  }

  function nyCard(h, label) {
    return '<div class="ny-card"><h4>' + esc(h.name) + ' <span class="sub">' + esc(label) + "</span></h4>" +
      '<div class="sub">' + esc(h.palace) + "宫 · " + esc(h.generation) + " · 世 " + h.shi + " 应 " + h.ying + "</div>" +
      '<div class="sub" style="margin-top:4px;">卦画（初→上）<span class="mono">' + esc(h.bits) + "</span></div>" +
      '<div class="sub">纳支（初→上）<span class="serif">' + esc(h.nayin.split("").join(" ")) + "</span></div>" +
      '<div class="sub">整盘 <b style="color:var(--gold-soft);font-weight:400;">' + esc(h.whole) +
      "</b> · 阳爻 " + h.yang + "</div></div>";
  }

  function renderNayin() {
    if (!NY.hexagrams.length) return;
    const h = NY_BY_NAME[nyName] || NY.hexagrams[0];
    const moving = Array.from(nyMoving).sort((a, b) => a - b);
    const nh = NY_BY_BITS[nyFlip(h.bits, moving)] || h;

    $("#nyLines").innerHTML = NY_POS.map((p, i) => {
      const n = i + 1;
      return '<button class="ny-line' + (nyMoving.has(n) ? " on" : "") + '" data-line="' + n +
        '" aria-pressed="' + (nyMoving.has(n) ? "true" : "false") + '">' + p + "爻</button>";
    }).join("");

    const rows = [6, 5, 4, 3, 2, 1].map((n) => {
      const i = n - 1, isMoving = nyMoving.has(n);
      const rel = isMoving ? nyRelation(h.nayin[i], nh.nayin[i]) : { t: "—", cls: "none" };
      return '<tr class="' + (isMoving ? "moving" : "") + '"><td class="pos">' + NY_POS[i] + "</td>" +
        "<td>" + esc(h.nayin[i]) + "</td><td>" + (isMoving ? "动" : "—") + "</td>" +
        "<td>" + esc(nh.nayin[i]) + '</td><td class="ny-rel ' + rel.cls + '">' + rel.t + "</td></tr>";
    }).join("");

    $("#nyBoard").innerHTML =
      '<div class="ny-pair">' + nyCard(h, "本卦") + nyCard(nh, moving.length ? "变卦" : "同盘") + "</div>" +
      '<div class="ny-whole">整盘：<b>' + esc(h.whole) + "</b> → <b>" + esc(nh.whole) +
      "</b> · 动爻 " + (moving.length ? moving.map((n) => NY_POS[n - 1]).join("、") : "无") + "</div>" +
      '<table class="ny-table"><thead><tr><th>爻位</th><th>本卦纳支</th><th>动</th><th>变卦纳支</th><th>局部</th></tr></thead><tbody>' +
      rows + "</tbody></table>";

    $("#nySide").innerHTML = "<h4>读法 · 规则与边界</h4>" +
      "<p>整盘合冲看三对同位纳支：任一对相冲则整盘六冲，任一对相合则整盘六合，其余为单盘“其余”。</p>" +
      "<p>动爻只翻转本爻阴阳；变卦重取六位。局部关系只看本爻地支与变爻地支。</p>" +
      "<p>同动四爻也可能落到不同整盘类别；类别不能由当前标签与动爻数唯一推出。本入口只判合/冲，其余标为非合冲，不细分六害等关系。</p>" +
      '<div class="fine">' + (NY.counts.hexagrams || "—") + " 盘 · " +
      (NY.counts.single_move_pairs || "—") + " 对单爻冲合 · " +
      (NY.counts.examples || "—") + " 条原书例证。传统规则 + 形式推导 + 文本例证；不含原创候选假说或现实实证结论。" +
      '<br>来源：<a href="codex-research/纳支合冲复算.json" target="_blank" rel="noopener">纳支合冲复算.json</a> · ' +
      '<a href="codex-research/65-术数学候选理论v0.2.md" target="_blank" rel="noopener">v0.2 第十四节</a></div>';

    $("#nyCase").innerHTML = '<div class="ny-case-grid">' + NY.cases.map((c) =>
      '<button class="ny-case-card" data-ny-case="' + esc(c.name) + '" style="text-align:left;cursor:pointer;color:inherit;font:inherit">' +
      '<div class="k">' + esc(c.name) + " · 四爻动</div>" +
      "<p>" + esc(c.name) + " → " + esc(c.changed) + "：" + esc(c.whole_before) + " → " + esc(c.whole_after) +
      "；四爻 " + esc(c.branch_before) + "→" + esc(c.branch_after) + "，局部 " +
      (c.local === "—" ? "非合冲" : esc(c.local)) + "。</p>" +
      '<span class="fine">载入此例 →</span></button>').join("") + "</div>" +
      '<p class="fine" style="margin:8px 0 0;">两例同动四爻，整盘一为六合、一为其余；局部一为非合冲、一为合。整盘类别不能由单爻关系或动爻数推出，局部也不能替代整盘。</p>';
  }

  function setupNayin() {
    const sel = $("#nyHex");
    if (!sel || !NY.hexagrams.length) return;
    sel.innerHTML = NY.hexagrams.map((h) =>
      '<option value="' + esc(h.name) + '">' + esc(h.name) + " · " + esc(h.upper) + "上" + esc(h.lower) + "下</option>").join("");
    sel.value = nyName;
    sel.addEventListener("change", function () { nyName = this.value; renderNayin(); });
    $("#nyClear").addEventListener("click", () => { nyMoving.clear(); renderNayin(); });
    $("#nyLines").addEventListener("click", (ev) => {
      const b = ev.target.closest("[data-line]");
      if (!b) return;
      const n = Number(b.getAttribute("data-line"));
      if (nyMoving.has(n)) nyMoving.delete(n); else nyMoving.add(n);
      renderNayin();
    });
    $("#nyCase").addEventListener("click", (ev) => {
      const b = ev.target.closest("[data-ny-case]");
      if (!b) return;
      nyName = b.getAttribute("data-ny-case");
      nyMoving.clear(); nyMoving.add(4);
      sel.value = nyName;
      renderNayin();
    });
    renderNayin();
  }

  /* ------------------------------------------------------------------ */
  /* 作用对象与承变                                                     */
  /* ------------------------------------------------------------------ */
  const SC = D.scope || { cases: [], model: {}, expected: {}, boundary: {}, paths: {}, refs: {} };
  const SC_META = {
    p: { k: "P", name: "作用资格", desc: "此路具备原条所指的火克金作用资格" },
    j: { k: "J", name: "护层", desc: "存在约束该路径的护层" },
    d: { k: "D", name: "直止", desc: "原条确认直接停止或此次路径闭止" },
    u: { k: "U", name: "解护", desc: "原条确认解去护层" },
  };
  const SC_INIT = (SC.model && SC.model.initial) || [1, 1, 0, 0, 0];
  let scState = { p: SC_INIT[0], j: SC_INIT[1], d: SC_INIT[2], u: SC_INIT[3] };
  let scLoaded = null;

  function scQ(s) {
    return (s.p && !s.d && (!s.j || s.u)) ? 1 : 0;
  }

  function scClass(s) {
    if (scQ(s)) return "当前有效";
    if (!s.p) return "未具资格";
    if (s.d) return "已停止";
    return "受护层约束";
  }

  function scTransition(s, action) {
    const d = (s.d || action === "直止") ? 1 : 0;
    const u = (s.u || action === "开护") ? 1 : 0;
    const q = scQ({ p: s.p, j: s.j, d: d, u: u });
    return { p: s.p, j: s.j, d: d, u: u, h: Math.max(s.h || 0, q) };
  }

  function renderScopeModel() {
    if (!SC.cases || !SC.cases.length) return;
    const q = scQ(scState);
    const p = scState.p, j = scState.j, d = scState.d, u = scState.u;
    const deltaD = p * ((!j || u) ? 1 : 0);
    const deltaU = p * (1 - d) * j;

    $("#scSwitches").innerHTML = ["p", "j", "d", "u"].map((k) => {
      const on = !!scState[k];
      const locked = (k === "d" || k === "u") && on;
      return '<button class="sc-switch' + (on ? " on" : "") + (locked ? " locked" : "") +
        '" data-sc="' + k + '" aria-pressed="' + on + '" title="' + esc(SC_META[k].desc) + '">' +
        "<b>" + SC_META[k].k + " · " + SC_META[k].name + "</b>" + (on ? "1" : "0") + "</button>";
    }).join("");

    $("#scBoard").innerHTML =
      '<div class="sc-read"><div class="q' + (q ? "" : " off") + '">Q = ' + q + "</div>" +
      '<div class="lab">' + (q ? "此路仍入断" : "此路不入断") + " · " + scClass(scState) + "</div>" +
      '<div class="sc-formula">Q = P ∧ ¬D ∧ (¬J ∨ U) = ' + p + " ∧ ¬" + d + " ∧ (¬" + j + " ∨ " + u + ")</div>" +
      '<div class="sc-formula">' +
      (d ? "D 已置 1（冻结模型不可回退）" : "若置 D=1 → ΔQ = −" + deltaD) + " · " +
      (u ? "U 已置 1（冻结模型不可回退）" : "若置 U=1 → ΔQ = +" + deltaU) + "</div></div>" +
      '<div class="sc-path">' +
      '<div class="sc-node">火<span class="s">施克者 A</span></div>' +
      '<div class="sc-edge">克<br>' + (j ? (u ? "护层已解" : "护层遮蔽") : "无护层") +
      "<br>" + (d ? "直止" : "未直止") + "</div>" +
      '<div class="sc-node">金<span class="s">受克者 B</span></div></div>' +
      '<div class="sc-flags">' +
      '<span class="sc-flag ' + (p ? "on" : "off") + '">P 作用资格</span>' +
      '<span class="sc-flag ' + (j ? "on" : "off") + '">J 护层</span>' +
      '<span class="sc-flag ' + (d ? "on" : "off") + '">D 直止</span>' +
      '<span class="sc-flag ' + (u ? "on" : "off") + '">U 解护</span>' +
      "</div>";

    $("#scSide").innerHTML = "<h4>读法与边界 · v0.2 第十五节</h4>" +
      "<p>Q 只问这一条已指认的火克金路径是否仍入断，不判五行总体强弱，也不给统一量纲。</p>" +
      "<p>P / J / D / U 是原典条文或章内时点的释读；10 行含同案多时点，用于原条复算，不是 10 个独立预测。</p>" +
      "<p>固定火克金时，唯一中介为土，唯一反制为水；这只限定候选方向。某个土位是否真的泄火助金、水是否制火，仍须查实际配位与触发。</p>" +
      "<p>结构边界：纳支整体平移 +6 仍保留全部六冲六合名录，但外部" +
      esc(SC.boundary.month || "丑") + "月与" + esc(SC.boundary.chart || "坎") + "世" +
      esc(SC.boundary.branch || "子") + "的合会失配（平移后为" + esc(SC.boundary.shifted || "午") +
      "）；盘内标签不足以唯一反求时位。</p>" +
      '<div class="fine">来源：<a href="' + esc(SC.source) + '" target="_blank" rel="noopener">作用对象与承变复算.json</a> · ' +
      '<a href="' + esc(SC.source_py) + '" target="_blank" rel="noopener">复算脚本</a> · ' +
      '<a href="' + esc(SC.doc) + '" target="_blank" rel="noopener">v0.2 第十五节</a><br>' +
      '<a href="research/生克旺衰制化_边界与反例_20260616.md" target="_blank" rel="noopener">生克旺衰边界与反例</a> · ' +
      '<a href="research/竞争理论_状态机关系代数批判与裁决_20260616.md" target="_blank" rel="noopener">竞争理论与裁决</a><br>' +
      Object.keys(SC.refs || {}).map((k) =>
        '<a href="' + esc(SC.refs[k]) + '" target="_blank" rel="noopener">' + esc(k) + "</a>").join(" · ") +
      "</div>";

    const rows = SC.cases.map((c) => {
      const rule = scQ(c);
      const ok = rule === c.native;
      return '<tr data-sc-case="' + esc(c.id) + '"' + (scLoaded === c.id ? ' class="on"' : "") + ">" +
        '<td class="sc-bits">' + esc(c.id) + "</td>" +
        "<td>" + esc(c.system) + "</td>" +
        "<td>" + esc(c.when) + "</td>" +
        '<td class="sc-bits">' + [c.p, c.j, c.d, c.u].join(" ") + "</td>" +
        '<td class="' + (ok ? "sc-hit" : "sc-miss") + '">' + c.native + "</td>" +
        '<td class="' + (ok ? "sc-hit" : "sc-miss") + '">' + rule + "</td></tr>";
    }).join("");
    $("#scCases").innerHTML =
      '<table class="sc-table"><thead><tr><th>编号</th><th>体系</th><th>时点 / 条件</th>' +
      "<th>P J D U</th><th>原条</th><th>规则</th></tr></thead><tbody>" + rows + "</tbody></table>";

    const e = SC.expected || {};
    $("#scCompare").innerHTML =
      "<span>逐条件模型 <b>" + e.full + "/" + e.total + "</b></span>" +
      "<span>只看火克金 <b>" + e.phase_only + "/" + e.total + "</b></span>" +
      "<span>省去 U <b>" + e.no_release + "/" + e.total + "</b>（失配 " +
      esc((e.missed || []).join("、")) + "）</span>";
  }

  function renderScopeRelay() {
    const R = SC.relay;
    if (!R) return;
    const phase = (i) => (R.sequence || [])[i] || i;
    $("#scRelayPaths").innerHTML =
      '<table class="sc-table"><thead><tr><th>两步关系</th><th>终点相对施者</th>' +
      "<th>同向直接关系</th><th>逆向直接关系</th></tr></thead><tbody>" +
      R.steps.map((s) =>
        '<tr><td class="sc-bits">' + esc(s.names) + "</td><td>" + esc(phase(s.endpoint)) +
        "</td><td>" + (s.direct ? esc(s.direct) : "—") + "</td><td>" +
        (s.reverse ? esc(s.reverse) : "—") + "</td></tr>").join("") +
      "</tbody></table>";

    $("#scRelayModels").innerHTML =
      '<table class="sc-table"><thead><tr><th>U</th><th>V</th><th>送达 S</th>' +
      "<th>上游即停</th><th>送达才停</th><th>允许并行</th></tr></thead><tbody>" +
      R.grid.map((g) => {
        const disc = (R.discriminating || []).some((d) => d[0] === g.u && d[1] === g.v);
        return '<tr' + (disc ? ' class="disc"' : "") + "><td>" + g.u + "</td><td>" + g.v +
          "</td><td>" + g.sent + "</td><td>" + g.models[0] + "</td><td>" + g.models[1] +
          "</td><td>" + g.models[2] + "</td></tr>";
      }).join("") + "</tbody></table>";

    $("#scRelayNote").innerHTML =
      "<p>P=1 时，三模型分别为 D=P∧¬U（上游即停）、D=P∧¬(U∧V)（送达才停）、D=P（允许并行）。" +
      "高亮两行 U=1/V=0 与 U=1/V=1 是最低分辨组合：只有这两行能区分三模型；U=0 时三模型同判。</p>" +
      "<p>" + esc(R.aggregate || "") + "</p>" +
      '<div class="fine">来源：<a href="' + esc(R.source) + '" target="_blank" rel="noopener">' +
      "生克分流复算.json</a> · 复算见 作用对象与承变复算.py 的 check_relay</div>";

    $("#scRelayCases").innerHTML =
      '<table class="sc-table"><thead><tr><th>卦</th><th>时位</th><th>动爻</th>' +
      "<th>三节点</th><th>变爻</th><th>原条读数（时点 · U/V/D · 边界）</th></tr></thead><tbody>" +
      R.cases.map((c) => {
        const nodes = c.nodes.map((n) => n[0] + n[1]).join("→");
        const readings = c.readings.map((r) =>
          esc(r[0]) + " · U/V/D " + [r[2], r[3], r[4]].map((x) => x === null ? "—" : x).join("/") +
          " · " + esc(r[1])).join("<br>");
        return "<tr><td>" + esc(c.hex) + "</td><td>" + esc(c.when) + "</td><td>" +
          c.moving.join("、") + "</td><td>" + esc(nodes) + "</td><td>" +
          esc(c.changed.join("、")) + "</td><td>" + readings + "</td></tr>";
      }).join("") + "</tbody></table>";

    const chain = (R.counter && R.counter["往后反制链"]) || [];
    $("#scRelayChain").innerHTML =
      "连续反制：" + chain.map((x) => esc(x)).join('<span class="arrow">→</span>') +
      '<div class="fine" style="margin-top:4px;">' +
      esc((R.counter && R.counter["限定"]) || "") + "</div>";
  }

  function scOrder(kind) {
    const order = kind === "release" ? ["开护", "直止"] : ["直止", "开护"];
    let s = { p: SC_INIT[0], j: SC_INIT[1], d: SC_INIT[2], u: SC_INIT[3], h: SC_INIT[4] };
    const steps = [{ ...s, act: "初态" }];
    order.forEach((a) => { s = scTransition(s, a); steps.push({ ...s, act: a }); });
    const target = kind === "release" ? SC.model.release_first : SC.model.stop_first;
    const same = [s.p, s.j, s.d, s.u, s.h].join(",") === (target || []).join(",");
    $("#scOrderOut").innerHTML = steps.map((st) =>
      '<div>' + esc(st.act) + " · P=" + st.p + " J=" + st.j + " D=" + st.d + " U=" + st.u +
      " · Q=" + scQ(st) + " · H=" + st.h + "</div>").join("") +
      '<div class="' + (same ? "" : "bad") + '">末态 P/J/D/U=' +
      [s.p, s.j, s.d, s.u].join("/") + "，H=" + s.h +
      (same ? "（与仓库顺序见证一致）" : "（与仓库见证不符）") + "</div>" +
      '<div class="bad">两种次序末态 P/J/D/U 相同而 H 不同：只存结局不能重建顺序。</div>';
  }

  function setupScopeModel() {
    if (!SC.cases || !SC.cases.length) return;
    $("#scReset").addEventListener("click", () => {
      scState = { p: SC_INIT[0], j: SC_INIT[1], d: SC_INIT[2], u: SC_INIT[3] };
      scLoaded = null;
      renderScopeModel();
    });
    $("#scSwitches").addEventListener("click", (ev) => {
      const b = ev.target.closest("[data-sc]");
      if (!b) return;
      const k = b.getAttribute("data-sc");
      if ((k === "d" || k === "u") && scState[k]) return;
      scState[k] = scState[k] ? 0 : 1;
      scLoaded = null;
      renderScopeModel();
    });
    $("#scCases").addEventListener("click", (ev) => {
      const tr = ev.target.closest("[data-sc-case]");
      if (!tr) return;
      const c = SC.cases.find((x) => x.id === tr.getAttribute("data-sc-case"));
      if (!c) return;
      scState = { p: c.p, j: c.j, d: c.d, u: c.u };
      scLoaded = c.id;
      renderScopeModel();
    });
    $("#scOrderRelease").addEventListener("click", () => scOrder("release"));
    $("#scOrderStop").addEventListener("click", () => scOrder("stop"));
    renderScopeModel();
    renderScopeRelay();
  }

  /* ------------------------------------------------------------------ */
  /* 三合补位                                                           */
  /* ------------------------------------------------------------------ */
  const TJ = D.triad || { groups: [], pairs: [], counts: {}, empty: {} };
  const TJ_POS = { 0: "—", 1: "初", 2: "中", 3: "末" };
  let tjGroup = 0, tjA = "", tjB = "";

  function tjGroupData() {
    return TJ.groups.find((g) => g.r === tjGroup) || TJ.groups[0] || { branches: [] };
  }

  function tjGroupName(r) {
    const g = TJ.groups.find((x) => x.r === r);
    return g ? g.name : String(r);
  }

  function renderTriad() {
    if (!TJ.groups.length) return;
    const g = tjGroupData();
    const groupSel = $("#tjGroup");
    groupSel.innerHTML = TJ.groups.map((x) =>
      '<option value="' + x.r + '">' + esc(x.name) + "局 · " + esc(x.branches.join(" ")) + "</option>").join("");
    groupSel.value = String(tjGroup);

    const aSel = $("#tjA"), bSel = $("#tjB");
    aSel.innerHTML = g.branches.map((b) => '<option value="' + esc(b) + '">' + esc(b) + "</option>").join("");
    bSel.innerHTML = '<option value="">（再选一支）</option>' +
      g.branches.map((b) => '<option value="' + esc(b) + '">' + esc(b) + "</option>").join("");
    if (!g.branches.includes(tjA)) tjA = g.branches[0] || "";
    if (tjB && !g.branches.includes(tjB)) tjB = "";
    aSel.value = tjA;
    bSel.value = tjB;

    let result;
    if (!tjB) {
      result = "已有一支 <b>" + esc(tjA) + "</b>；再选一支同组支，才能唯一确定第三支。";
    } else if (tjA === tjB) {
      result = "两支须不同；当前都是 <b>" + esc(tjA) + "</b>，不能补出第三支。";
    } else {
      const third = g.branches.filter((b) => b !== tjA && b !== tjB);
      result = "已有 <b>" + esc(tjA) + "、" + esc(tjB) + "</b>；唯一补支 <b>" +
        esc(third.join("")) + "</b>；局行 <b>" + esc(g.name) + "</b>。补入后三支为 " +
        esc(g.branches.join("、")) + "。";
    }
    $("#tjResult").innerHTML = result;

    const rows = TJ.pairs.map((p) => {
      const sig = p.pattern.map((x) => TJ_POS[x] || "—").join(" · ");
      return "<tr><td>" + esc(p.a.join(" ")) + "</td><td>" + esc(tjGroupName(p.a_group)) +
        "</td><td>" + esc(p.b.join(" ")) + "</td><td>" + esc(tjGroupName(p.b_group)) +
        "</td><td>" + esc(sig) + "</td></tr>";
    }).join("");
    $("#tjPairs").innerHTML =
      '<table class="sc-table"><thead><tr><th>三合 A</th><th>局</th><th>三合 B</th>' +
      "<th>局</th><th>六旬空位（甲子 · 甲戌 · 甲申 · 甲午 · 甲辰 · 甲寅）</th></tr></thead><tbody>" +
      rows + "</tbody></table>";

    const c = TJ.counts || {};
    $("#tjSide").innerHTML = "<h4>状态类数与边界 · 独立枚举</h4>" +
      "<p>两支虚一：只问齐否 / 问局行 / 逐支试补 = <b>" +
      (c.missing_only || []).join(" / ") + "</b> 类；纳入四种已齐状态后，今齐否 / 试补结果 / 再问局行 = <b>" +
      (c.with_full || []).join(" / ") + "</b> 类。</p>" +
      "<p>固定三传比较六旬：是否有空 / 空在初中末 / 再问局行 = <b>" +
      (c.xun || []).join(" / ") + "</b> 类。144 格中 " +
      (TJ.empty.none || "—") + " 无空、" + (TJ.empty.one_sky_one_ground || "—") +
      " 一旬空一坐空；初/中/末旬空各 24。</p>" +
      "<p>空位签名只识别到相邻组对（水/金、火/木）的同排列；局行须另加。坐空由循环下一位推出，不单列。</p>" +
      "<p>边界：补支限“同组两支、其余条件固定”；六旬表是固定三传的对照，不等于跨旬重起课。</p>" +
      '<div class="fine">来源：<a href="' + esc(TJ.source) + '" target="_blank" rel="noopener">' +
      '独立复算 JSON</a> · <a href="' + esc(TJ.doc) + '" target="_blank" rel="noopener">独立复算报告</a></div>';
  }

  function setupTriad() {
    if (!TJ.groups.length) return;
    tjGroup = TJ.groups[0].r;
    tjA = TJ.groups[0].branches[0] || "";
    tjB = "";
    $("#tjGroup").addEventListener("change", function () {
      tjGroup = Number(this.value);
      const g = tjGroupData();
      tjA = g.branches[0] || "";
      tjB = "";
      renderTriad();
    });
    $("#tjA").addEventListener("change", function () { tjA = this.value; renderTriad(); });
    $("#tjB").addEventListener("change", function () { tjB = this.value; renderTriad(); });
    renderTriad();
  }

  /* ------------------------------------------------------------------ */
  /* 制化推演                                                           */
  /* ------------------------------------------------------------------ */
  const ZH = D.zhihua || { elements: [], seasons: [] };
  const ZH_REL = ["同", "施生受", "施克受", "受克施", "受生施"];

  function zhRel(a, b) {
    const d = (ZH.elements.indexOf(b) - ZH.elements.indexOf(a) + 5) % 5;
    return { d: d, t: ZH_REL[d] };
  }

  function zhSeasonData() {
    const name = $("#zhSeason").value;
    return ZH.seasons.find((s) => s.name === name) || ZH.seasons[0] || { states: {} };
  }

  function zhStep(k, s, cls, basis, note) {
    return '<div class="zh-step"><div class="k">' + esc(k) + '</div><div class="s ' + cls + '">' +
      esc(String(s)) + '</div><div class="n">' + esc(note) +
      (basis ? ' <span class="fine">[' + esc(basis) + "]</span>" : "") + "</div></div>";
  }

  function renderZhihua() {
    if (!ZH.elements.length) return;
    const a = $("#zhA").value, b = $("#zhB").value, m = $("#zhM").value;
    if (!a || !b) return;
    const rel = zhRel(a, b);
    const season = zhSeasonData();
    const sa = season.states[a], sb = season.states[b];
    const aMove = $("#zhAMove").value, bMove = $("#zhBMove").value;
    const J = $("#zhJ").checked, U = $("#zhU").checked, D = $("#zhD").checked;
    const empty = $("#zhEmpty").checked, bound = $("#zhBound").checked;
    const steps = [];
    const blocks = [];

    steps.push(zhStep("关系", rel.t, rel.d === 2 ? "block" : "ok", "形式推导",
      a + " → " + b + "；" + (rel.d === 2 ? "克路径" : rel.d === 1 ? "生路径" : "非生克路径")));
    if (rel.d !== 1 && rel.d !== 2) {
      $("#zhSteps").innerHTML = steps.join("");
      $("#zhVerdict").innerHTML = "<b>非生/克路径</b>：本工具只判生克路径是否入断，不对同、被生、被克关系给吉凶。" +
        '<span class="fine">关系索引为形式推导；原典生克语义另查。</span>';
      return;
    }

    steps.push(zhStep("旺衰", sa + " / " + sb, "unknown", "传统规则 + 候选",
      "施者" + sa + "、受者" + sb + "；旺相者力强，休囚死者力弱。具体权重未定，标候选。"));

    if (aMove === "静" && bMove === "动") {
      blocks.push("施者静、受者动");
      steps.push(zhStep("动静", "阻断", "block", "传统规则", "静爻不能主动生克动爻；例外待核。"));
    } else {
      steps.push(zhStep("动静", "可发动", "ok", "传统规则",
        "施者" + aMove + "、受者" + bMove + "；未触发静不生动。"));
    }

    if (!m) {
      steps.push(zhStep("中介", "未设", "unknown", "形式推导", "只看直接路径；未设中介时不判通关。"));
    } else {
      const am = zhRel(a, m), mb = zhRel(m, b);
      if (rel.d === 2 && am.d === 1 && mb.d === 1) {
        steps.push(zhStep("中介", "通关链", "ok", "候选规则",
          a + "生" + m + "、" + m + "生" + b + "；结构上构成通关，原典准入条件另查。"));
      } else if (rel.d === 1) {
        steps.push(zhStep("中介", "传递候选", "unknown", "候选规则",
          a + "生" + b + "已有直路；" + m + "只作传递候选，不额外改判。"));
      } else {
        steps.push(zhStep("中介", "不构成", "unknown", "形式推导",
          a + "生" + m + "=" + (am.d === 1 ? "是" : "否") + "，" +
          m + "生" + b + "=" + (mb.d === 1 ? "是" : "否") + "；不构成通关链。"));
      }
    }

    if (J && !U) {
      blocks.push("护层遮蔽");
      steps.push(zhStep("护层", "阻断", "block", "形式推导", "J=1 且 U=0；护层未解，路径被遮。"));
    } else if (J && U) {
      steps.push(zhStep("护层", "已解", "ok", "形式推导", "J=1 且 U=1；护层解除。"));
    } else {
      steps.push(zhStep("护层", "无", "ok", "形式推导", "未设护层。"));
    }
    if (D) {
      blocks.push("直止");
      steps.push(zhStep("直止", "阻断", "block", "形式推导", "D=1；原条确认直止，先于生克关闭此路。"));
    } else {
      steps.push(zhStep("直止", "未止", "ok", "形式推导", "D=0。"));
    }
    if (empty) {
      blocks.push("空破");
      steps.push(zhStep("空破", "阻断", "block", "传统规则", "空破期间此路暂不生效；出空/填实另判。"));
    }
    if (bound) {
      blocks.push("合绊");
      steps.push(zhStep("合绊", "阻断", "block", "候选规则", "施者被合住则不生克；合绊优先级与例外待核。"));
    }

    $("#zhSteps").innerHTML = steps.join("");
    if (blocks.length) {
      $("#zhVerdict").innerHTML = "<b>此路不入断</b>：阻断项 " + esc(blocks.join("、")) +
        '。<span class="fine">只判路径，不判吉凶；未列条件不自动补设。</span>';
    } else {
      $("#zhVerdict").innerHTML = "<b>此路可入断</b>：关系为" + esc(rel.t) +
        '，未触发已登记阻断。<span class="fine">这只表示路径在当前条件下可进入判断，不等于吉；旺衰权重、合绊优先级等仍为候选。</span>';
    }
  }

  function setupZhihua() {
    if (!ZH.elements.length) return;
    const opts = ZH.elements.map((e) => '<option value="' + esc(e) + '">' + esc(e) + "</option>").join("");
    $("#zhA").innerHTML = opts;
    $("#zhB").innerHTML = opts;
    $("#zhM").innerHTML = '<option value="">（无）</option>' + opts;
    $("#zhSeason").innerHTML = ZH.seasons.map((s) =>
      '<option value="' + esc(s.name) + '">' + esc(s.name) + "（" + esc(s.master) + "王）</option>").join("");
    $("#zhA").value = "火";
    $("#zhB").value = "金";
    $("#zhSeason").value = "秋";
    $("#zhM").value = "";
    ["zhA", "zhB", "zhSeason", "zhAMove", "zhBMove", "zhM"].forEach((id) =>
      $("#" + id).addEventListener("change", renderZhihua));
    ["zhJ", "zhU", "zhD", "zhEmpty", "zhBound"].forEach((id) =>
      $("#" + id).addEventListener("change", renderZhihua));
    renderZhihua();
  }

  /* ------------------------------------------------------------------ */
  /* 原典案例                                                           */
  /* ------------------------------------------------------------------ */
  const OR = D.oracle || { cases: [], summary: {}, rules: {} };
  const OR_NAMES = { B0: "B0 直接生克", B1: "B1 简单旺衰", B2: "B2 静态可达",
                     B3: "B3 门控", B4: "B4 顺序", H1: "H1" };
  let orId = OR.cases.length ? OR.cases[0].id : null;
  let orRevealed = false;

  function orEl(x) { return x == null ? "—" : esc(String(x)); }

  function renderOracle() {
    if (!OR.cases.length) return;
    const c = OR.cases.find((x) => x.id === orId) || OR.cases[0];
    const inp = c.input || {};
    const t = inp.T || {}, y = inp.Y || {}, j = inp.J || {}, r = inp.R || {};
    const modelRows = Object.keys(OR_NAMES).map((k) => {
      const out = c.models[k] || "—";
      const jd = c.judge[k] || "—";
      const cls = jd === "正确" ? "sc-hit" : jd === "错误" ? "sc-miss" : "";
      return "<tr><td>" + OR_NAMES[k] + "</td><td>" + esc(out) +
        '</td><td class="' + cls + '">' + esc(jd) + "</td></tr>";
    }).join("");
    const inputLine = "T " + orEl(t.element) + "(" + orEl(t.state) + ")" +
      " · Y " + (y.element ? orEl(y.element) + "(" + orEl(y.state) + ")" : "无") +
      " · J " + (j.element ? orEl(j.element) + "(" + orEl(j.state) + ")" : "无") +
      " · R " + (r.element ? orEl(r.element) : "无");
    const edgeLine = Object.keys(inp.edges || {}).map((k) => {
      const e = inp.edges[k];
      return k + " " + (e.present ? (e.gate ? "有效" : "阻断(" + (e.reason || "—") + ")") : "缺");
    }).join("；");
    $("#orDetail").innerHTML =
      '<div class="sc-read"><div class="lab">' + esc(c.id) + " · " + esc(c.question) + "</div>" +
      '<div class="sc-formula">' + esc(c.source) + "</div>" +
      '<div class="sc-formula">用神：' + esc(c.yongshen) + "</div>" +
      '<div class="sc-formula">' + inputLine + "</div>" +
      '<div class="sc-formula">作用路径：' + esc(edgeLine) + "</div></div>" +
      '<table class="sc-table"><thead><tr><th>模型</th><th>输出</th><th>对照原文</th></tr></thead><tbody>' +
      modelRows + "</tbody></table>" +
      (orRevealed
        ? '<div class="or-answer"><b>原文断语</b>：' + esc(c.answer.text) + "<br><b>记载结果</b>：" +
          esc(c.answer.outcome) + "<br><b>主断</b>：" + esc(c.answer.verdict) +
          "（" + esc(c.answer.outcome_type) + "）</div>"
        : '<div class="or-hidden">原文断语与结果已隐藏。先看模型输出，再点“揭示”。</div>') +
      '<div class="fine" style="margin-top:8px;">未知项：' + esc(c.unknown) + "</div>";

    const s = OR.summary || {};
    const srows = Object.keys(OR_NAMES).map((k) => {
      const x = s[k] || {};
      return "<tr><td>" + OR_NAMES[k] + "</td><td>" + (x.judged || 0) + "/" + (x.n || 0) +
        "</td><td>" + (x.correct || 0) + "</td><td>" + (x.wrong || 0) + "</td><td>" +
        (x.abstain || 0) + "</td><td>" + (x.accuracy_judged == null ? "—" : x.accuracy_judged) +
        "</td></tr>";
    }).join("");
    $("#orSide").innerHTML = "<h4>模型对照 · 冻结结果</h4>" +
      '<div class="table-wrap" style="border:0;background:transparent;"><table class="sc-table"><thead><tr>' +
      "<th>模型</th><th>可判</th><th>对</th><th>错</th><th>弃</th><th>准确</th></tr></thead><tbody>" +
      srows + "</tbody></table></div>" +
      "<p>校准 " + (OR.meta.calib || "—") + " 条、留出 " + (OR.meta.holdout || "—") +
      " 条；自动/人工用神一致 " + esc(OR.meta.agreement || "—") + "。留出为复现/诊断（答案已阅），非严格盲测。</p>" +
      "<p>留出自动轨道：" + Object.keys(OR_NAMES).map((k) =>
        OR_NAMES[k] + " " + (OR.holdout[k] ? OR.holdout[k].judged + "/" + OR.holdout[k].correct : "—")
      ).join("；") + "。</p>" +
      "<p>H1=B4，与 B3 只差 D；D 自动不可得，顺序模块未检验。三合与多爻竞争超出单路径。</p>" +
      '<div class="fine">来源：<a href="' + esc(OR.source) + '" target="_blank" rel="noopener">评价 JSON</a> · ' +
      '<a href="' + esc(OR.report) + '" target="_blank" rel="noopener">报告</a></div>';

    $("#orSummary").innerHTML = '<table class="sc-table"><thead><tr><th>编号</th><th>划分</th><th>所问</th>' +
      "<th>主断</th><th>B1</th><th>B2</th><th>B3</th><th>H1</th></tr></thead><tbody>" +
      OR.cases.map((x) => "<tr><td>" + esc(x.id) + "</td><td>" + esc(x.split) +
        "</td><td>" + esc(x.question) + "</td><td>" +
        (orRevealed ? esc(x.answer.verdict) : "隐藏") + "</td><td>" + esc(x.models.B1) +
        "</td><td>" + esc(x.models.B2) + "</td><td>" + esc(x.models.B3) + "</td><td>" +
        esc(x.models.H1) + "</td></tr>").join("") + "</tbody></table>";
  }

  function setupOracle() {
    if (!OR.cases.length) return;
    orId = OR.cases[0].id;
    $("#orCase").innerHTML = OR.cases.map((c) => '<option value="' + esc(c.id) + '">' +
      esc(c.id) + " · " + esc(c.question) + "</option>").join("");
    $("#orCase").value = orId;
    $("#orCase").addEventListener("change", function () {
      orId = this.value;
      orRevealed = false;
      $("#orReveal").textContent = "揭示原文与结果";
      renderOracle();
    });
    $("#orReveal").addEventListener("click", function () {
      orRevealed = !orRevealed;
      this.textContent = orRevealed ? "隐藏原文与结果" : "揭示原文与结果";
      renderOracle();
    });
    renderOracle();
  }

  /* ------------------------------------------------------------------ */
  /* 基础结构                                                           */
  /* ------------------------------------------------------------------ */
  const FD = D.foundations || {};

  function renderFoundations() {
    if (!FD.z10_z12) return;
    const z = FD.z10_z12, w = FD.wuxing, v = FD.branch_v4,
          n = FD.nayin_loss, g = FD.no_go;
    const BR = "子丑寅卯辰巳午未申酉戌亥";
    const orbits = (v.orbits || []).map((o) => o.map((i) => BR[i]).join("")).join("；");
    const rows = [
      ["六十甲子", "Z10×Z12 指数2子群，" + z.parity_subgroup +
        "元循环；Z60≅Z5×Z12；6旬空亡", "数学必然（给定奇偶约定）"],
      ["五行生克", "克=生²；生、克同属5阶循环；K=S∘S", "数学必然；配属表额外"],
      ["十二支", "冲、合、害生成 V4；3个四元轨道：" + orbits, "数学必然"],
      ["三刑", "寅巳申、丑戌未、子卯、辰午酉亥在冲/合下均不闭", "额外规则，不是 V4 派生"],
      ["64卦→纳支", n.distinct_nayin_tuples + "/64 个不同六元组；" +
        n.collision_tuples + " 个碰撞；最大原像 " + n.max_preimage, "信息损失；纳支不可反推卦画"],
      ["64 vs 60", "Z2^6 与 Z60 不同构；同态像只在 {0,30}；共同商仅 Z2", "不可作为同一群统一"],
    ];
    $("#fdTable").innerHTML = '<table class="sc-table"><thead><tr><th>结构</th><th>结果</th><th>性质</th></tr></thead><tbody>' +
      rows.map((r) => "<tr><td>" + esc(r[0]) + "</td><td>" + esc(r[1]) + "</td><td>" + esc(r[2]) + "</td></tr>").join("") +
      "</tbody></table>";
    $("#fdNote").textContent = "数学结构解释 60、64、5、12、V4 为何出现；不解释哪一干配哪一支、纳甲起支、八宫世应、六亲、用神。后者是额外规则或原典依据。";
  }

  /* ------------------------------------------------------------------ */
  /* 干支多重属性                                                       */
  /* ------------------------------------------------------------------ */
  const CS = D.cross_system || {};
  let csIndex = 0;
  const CS_WX_COLOR = {木: "var(--jade)", 火: "#c96a5a", 土: "var(--gold-soft)",
                      金: "var(--steel)", 水: "#6f9fc9"};

  function csElements(r) {
    return Array.from(new Set([r.e, r.u, r.B, r.He, r.Qe, r.Ne]));
  }

  function renderCsGrid() {
    if (!CS.rows) return;
    $("#csGrid").innerHTML = CS.rows.map(function (r, i) {
      return '<button class="yq-cell' + (i === csIndex ? " on" : "") +
        '" data-i="' + i + '" title="' + esc(r.gz) + '">' + esc(r.gz) + "</button>";
    }).join("");
    $$("#csGrid .yq-cell").forEach(function (b) {
      b.addEventListener("click", function () {
        selectCs(Number(b.getAttribute("data-i")));
      });
    });
  }

  function csChip(x) {
    return '<span class="hyp-kind" style="color:' + (CS_WX_COLOR[x] || "var(--muted)") +
      ';border-color:currentColor;">' + esc(x) + "</span>";
  }

  function renderCsDetail() {
    if (!CS.rows) return;
    const r = CS.rows[csIndex];
    const elems = csElements(r);
    const keyName = {u: "五运", b: "地支", H: "三合", Q: "司天", e: "本五行",
                     p: "阴阳", B: "支本五行", Ne: "纳音", Nn: "纳音名"};
    const conv = (CS.conversion || []).slice(0, 5).map(function (c) {
      const known = c.known_label || Object.keys(c.known).map(function (k) {
        return (keyName[k] || k) + "=" + c.known[k];
      }).join("，");
      const out = c.status === "unique" ? "唯一：" + c.candidates.join("")
        : "歧义：" + c.candidates.join(" / ");
      return "<tr><td>" + esc(known) + "</td><td>" + esc(out) + "</td></tr>";
    }).join("");
    const src = (CS.sources || []).map(function (s) {
      return '<a href="' + esc(s.url) + '" target="_blank" rel="noopener">' + esc(s.text) + "</a>";
    }).join(" · ");
    $("#csDetail").innerHTML = "<h3>" + esc(r.gz) + ' <span class="sub">甲子序位 ' + r.n + "</span></h3>" +
      '<div class="yq-summary">' +
      '<div class="cell"><div class="k">天干</div><div class="v">' +
      esc(r.gz.charAt(0) + " · " + r.e) +
      '</div><div class="s">' + esc(r.p) + "</div></div>" +
      '<div class="cell"><div class="k">五运 / 化气</div><div class="v">' + esc(r.u) +
      '</div><div class="s">' + (r.p === "阳" ? "太过" : "不及") + "</div></div>" +
      '<div class="cell"><div class="k">地支</div><div class="v">' +
      esc(r.gz.charAt(1) + " · " + r.B) +
      '</div><div class="s">本五行</div></div>' +
      '<div class="cell"><div class="k">三合局</div><div class="v" style="font-size:14px;">' +
      esc(r.H) + '</div><div class="s">五行 ' + esc(r.He) + " · b mod 4</div></div>" +
      '<div class="cell"><div class="k">司天</div><div class="v" style="font-size:14px;">' +
      esc(r.Q) + '</div><div class="s">五行 ' + esc(r.Qe) + " · b mod 6</div></div>" +
      '<div class="cell"><div class="k">纳音</div><div class="v" style="font-size:14px;">' +
      esc(r.Nn) + '</div><div class="s">五行 ' + esc(r.Ne) + "</div></div>" +
      "</div>" +
      "<h4>本甲子的五行覆盖 · " + elems.length + "/5</h4>" +
      '<div class="chips">' + elems.map(csChip).join("") + "</div>" +
      '<p class="fine" style="margin-top:8px;">同一甲子在六项配属中可出现不同五行；' +
      (elems.length === 5
        ? "本例六项覆盖全部五行，说明“甲子属什么”必须先指定体系。"
        : "本例覆盖 " + elems.length + " 种五行。") + "</p>" +
      "<h4>全局转换示例（与当前甲子无关）</h4>" +
      '<table class="output-table"><tbody>' + conv + "</tbody></table>" +
      '<p class="fine" style="margin-top:8px;">纳音五行 = G(五运, 司天)；阴阳 + 纳音名 = 唯一甲子；五运 + 地支 = 唯一甲子。以上只做表内重建，不判吉凶。</p>' +
      '<p class="fine">来源：' + src + "</p>";
  }

  function selectCs(i) {
    csIndex = (i + 60) % 60;
    renderCsGrid(); renderCsDetail();
  }

  function renderCsTheorems() {
    if (!CS.theorems) return;
    $("#csTheorems").innerHTML = '<table class="sc-table"><thead><tr><th>命题</th><th>标签</th><th>结论</th></tr></thead><tbody>' +
      CS.theorems.map(function (t) {
        return "<tr><td>" + esc(t.id) + "</td><td>" + esc(t.tag) + "</td><td>" +
          esc(t.statement) + "</td></tr>";
      }).join("") + "</tbody></table>";
    const b = (CS.summary || {}).entropy_bits || {};
    $("#csNote").innerHTML = "全属性联合 60 状态 = " + (b.full_joint || "—") +
      " bit；个别熵和 " + (b.sum_individual || "—") + " bit；冗余 " +
      (b.redundancy || "—") + " bit。元素级最少 3 属性，计入纳音名后最少 2 属性。详见 " +
      '<a href="' + esc(CS.report || "#") + '">研究报告</a> 与 ' +
      '<a href="' + esc(CS.source_manifest || "#") + '">原典清单</a>。';
  }

  /* ------------------------------------------------------------------ */
  /* 运气动态                                                           */
  /* ------------------------------------------------------------------ */
  const YQD = D.yunqi_dynamic || {};
  let yqdYearIndex = 0;
  let yqdSegIndex = 0;

  function yqdYear() {
    return (YQD.years || [])[yqdYearIndex] || null;
  }

  function firstSteadyIndex(y) {
    if (!y || !y.segments) return 0;
    for (let i = 0; i < y.segments.length; i++) {
      if (!y.segments[i].pre) return i;
    }
    return 0;
  }

  function renderYqdYears() {
    if (!YQD.years || !YQD.years.length) return;
    $("#yqdYear").innerHTML = YQD.years.map(function (y, i) {
      return '<option value="' + i + '"' + (i === yqdYearIndex ? " selected" : "") +
        ">" + esc(y.year + " " + y.jiazi) + "</option>";
    }).join("");
    $("#yqdYear").onchange = function () {
      yqdYearIndex = Number(this.value);
      yqdSegIndex = firstSteadyIndex(yqdYear());
      renderYqdTable(); renderYqdDetail();
    };
  }

  function renderYqdTable() {
    const y = yqdYear();
    if (!y) return;
    $("#yqdMeta").textContent = y.jiazi + " · " + y.u + "运" + y.excess +
      " · 司天 " + y.upper + " · 在泉 " + y.lower;
    const rows = y.segments.map(function (s, i) {
      return '<tr data-i="' + i + '" class="' + (i === yqdSegIndex ? "on" : "") +
        (s.pre ? " disc" : "") + '">' +
        "<td>" + esc(s.yun_step) + "</td><td>" + esc(s.qi_step) + "</td>" +
        "<td>" + esc(s.start) + " → " + esc(s.end) +
        (s.pre ? ' <span class="hyp-kind">交接</span>' : "") + "</td>" +
        "<td>" + esc(s.zhu) + "</td><td>" + esc(s.ke) + "</td>" +
        "<td>" + esc(s.main) + "</td><td>" + esc(s.guest) + "</td>" +
        "<td>" + esc(s.rel_zhu) + "</td><td>" + esc(s.rel_ke) + "</td></tr>";
    }).join("");
    $("#yqdTable").innerHTML = '<table class="sc-table"><thead><tr>' +
      "<th>运步</th><th>气步</th><th>日期</th><th>主运</th><th>客运</th>" +
      "<th>主气</th><th>客气</th><th>主运/主气</th><th>客运/客气</th>" +
      "</tr></thead><tbody>" + rows + "</tbody></table>";
    const h = y.handoff;
    $("#yqdHandoff").innerHTML = h
      ? "跨年交接：" + esc(h.old_year + " " + h.old_jiazi + " " + h.old_phase + " " + h.old_label) +
        " 延续；" + esc(h.new_year + " " + h.new_jiazi + " " + h.new_phase + " " + h.new_label) +
        " 起始；同日约 " + esc(Number(h.duration).toFixed(3)) +
        " 日（名义）。旧新并存，不是“运气不存在”。"
      : "";
    $("#yqdStrip").innerHTML = y.segments.map(function (s, i) {
      return '<div class="seg' + (s.pre ? " pre" : "") +
        (i === yqdSegIndex ? " on" : "") + '" data-i="' + i +
        '" style="flex-grow:' + Math.max(Number(s.dur) || 0.01, 0.01) +
        ';" title="' + esc(s.yun_step + " · " + s.qi_step + " · " + s.start + "→" + s.end) +
        '">' + esc(s.i + "/" + s.j) + "</div>";
    }).join("");
    $$("#yqdStrip .seg").forEach(function (el) {
      el.addEventListener("click", function () {
        yqdSegIndex = Number(el.getAttribute("data-i"));
        renderYqdTable(); renderYqdDetail();
      });
    });
    $$("#yqdTable tbody tr").forEach(function (tr) {
      tr.addEventListener("click", function () {
        yqdSegIndex = Number(tr.getAttribute("data-i"));
        renderYqdTable(); renderYqdDetail();
      });
    });
  }

  function renderYqdDetail() {
    const y = yqdYear();
    if (!y) return;
    const s = y.segments[yqdSegIndex] || {};
    const chips = (y.alignments || []).map(function (a) {
      return '<span class="hyp-kind" style="color:var(--gold-soft);border-color:var(--gold-dim);">' +
        esc(a) + "</span>";
    }).join("");
    const preNote = s.pre
      ? '<div class="notice" style="margin:8px 0 12px;">交接状态：旧年状态延续与新年状态起始并存，不是“未起/不存在”；它影响全长段数，不改变稳态 10 段序列。</div>'
      : "";
    $("#yqdDetail").innerHTML = "<h3>" + esc(y.year + " " + y.jiazi) +
      ' <span class="sub">' + esc(s.yun_step || "") + " · " + esc(s.qi_step || "") + "</span></h3>" + preNote +
      '<div class="yq-summary">' +
      '<div class="cell"><div class="k">中运</div><div class="v">' + esc(y.u) +
      '</div><div class="s">' + esc(y.p) + " · " + esc(y.excess) + "</div></div>" +
      '<div class="cell"><div class="k">司天</div><div class="v" style="font-size:14px;">' +
      esc(y.upper) + '</div><div class="s">在泉 ' + esc(y.lower) + "</div></div>" +
      '<div class="cell"><div class="k">当前分段</div><div class="v" style="font-size:14px;">' +
      esc((s.start || "") + " → " + (s.end || "")) + '</div><div class="s">' +
      esc(s.zhu || "") + " / " + esc(s.main || "") + "</div></div>" +
      '<div class="cell"><div class="k">主运 / 客运</div><div class="v" style="font-size:15px;">' +
      esc(s.zhu || "—") + " / " + esc(s.ke || "—") + '</div><div class="s">五行 ' +
      esc(s.zhu_e || "—") + " / " + esc(s.ke_e || "—") + "</div></div>" +
      '<div class="cell"><div class="k">主气 / 客气</div><div class="v" style="font-size:14px;">' +
      esc(s.main || "—") + " / " + esc(s.guest || "—") + '</div><div class="s">五行 ' +
      esc(s.main_e || "—") + " / " + esc(s.guest_e || "—") + "</div></div>" +
      '<div class="cell"><div class="k">分段关系</div><div class="v" style="font-size:14px;">' +
      esc(s.rel_zhu || "—") + " / " + esc(s.rel_ke || "—") +
      '</div><div class="s">主运-主气 / 客运-客气</div></div>' +
      "</div>" +
      "<h4>全年五步主运 / 客运</h4>" +
      '<div class="chips">' + (y.zhu_yun || []).map(function (x, i) {
        return '<span class="hyp-kind">' + esc((i + 1) + "运 " + x) + "</span>";
      }).join("") + (y.ke_yun || []).map(function (x, i) {
        return '<span class="hyp-kind" style="color:var(--gold-soft);">' +
          esc("客 " + (i + 1) + " " + x) + "</span>";
      }).join("") + "</div>" +
      (chips ? "<h4>会合</h4><div class=\"chips\">" + chips + "</div>" : "") +
      '<p class="fine" style="margin-top:10px;">同一年内，运步与气步不同，主客运/主客气的五行关系会随分段变化；本页只列关系与日期，不把关系读成吉凶或疾病预测。</p>';
  }

  function renderYqdTheorems() {
    if (!YQD.theorems) return;
    $("#yqdTheorems").innerHTML = '<table class="sc-table"><thead><tr><th>命题</th><th>标签</th><th>结论</th></tr></thead><tbody>' +
      YQD.theorems.map(function (t) {
        return "<tr><td>" + esc(t.id) + "</td><td>" + esc(t.tag) + "</td><td>" +
          esc(t.statement) + "</td></tr>";
      }).join("") + "</tbody></table>";
    const conv = YQD.conventions || [];
    $("#yqdConventions").innerHTML = conv.length
      ? '<table class="sc-table"><thead><tr><th>口径</th><th>全长段</th><th>交接方向</th><th>稳态</th><th>最短全长段</th><th>稳态序列同</th></tr></thead><tbody>' +
        conv.map(function (c) {
          const dir = (c.pre_states || []).map(function (x) {
            return x[0] === 1 ? "新五运先" : (x[1] === 1 ? "新六气先" : "(" + x.join(",") + ")");
          }).join(" ") || "同起";
          return "<tr><td>" + esc(c.name) + "</td><td>" + esc(c.segments) +
            "</td><td>" + esc(dir) +
            "</td><td>" + esc(c.steady_segments) + "</td><td>" + esc(c.min_dur) +
            "</td><td>" + (c.steady_same_as_primary ? "是" : "否") + "</td></tr>";
        }).join("") + "</tbody></table>"
      : "";
    const p = YQD.period || {};
    const stable = YQD.stable || {};
    const phase = YQD.phase || [];
    const maxLag = Math.max.apply(null, phase.map(function (x) { return x.max_abs_lag || 0; }));
    const segCounts = Object.keys(stable.segment_counts || {}).map(function (k) {
      return k + "段×" + stable.segment_counts[k];
    }).join("，");
    const handoffCounts = Object.keys(stable.handoff_counts || {}).map(function (k) {
      return (k === "new_yun_first" ? "新五运先" :
        (k === "new_qi_first" ? "新六气先" : k)) + "×" + stable.handoff_counts[k];
    }).join("，");
    $("#yqdNote").innerHTML = "核心年度状态周期 " +
      ((p.core || {}).periods || ["—"])[0] + " 年；加入岁会/太乙后会合状态周期 " +
      ((p.core_align || {}).periods || ["—"])[0] + " 年。1900–2100 类经交司：" +
      esc(segCounts) + "（1 交接 + 10 稳态；交接方向 " + esc(handoffCounts) +
      "），稳态 10 段、lag 0/1；稳态段长约 " +
      (stable.steady_duration_min || "—") + "–" + (stable.steady_duration_max || "—") +
      " 日。日级 vs 节气即时边界日期差 0/0。相位差分析中最大 |lag| = " +
      (isFinite(maxLag) ? maxLag : "—") +
      "；同步循环是额外假设，不能默认。h[0]/刻制为名义值，不作古代刻制换算。详见 " +
      '<a href="' + esc(YQD.report || "#") + '">研究报告</a> 与 ' +
      '<a href="' + esc(YQD.source_manifest || "#") + '">原典清单</a>。';
  }

  function initYqd() {
    if (!YQD.years || !YQD.years.length) return;
    yqdSegIndex = firstSteadyIndex(YQD.years[0]);
    renderYqdYears(); renderYqdTable(); renderYqdDetail(); renderYqdTheorems();
  }

  function renderYqGrid() {
    $("#yqGrid").innerHTML = YQ.map((r, i) =>
      '<button class="yq-cell' + (r.year_alignments && r.year_alignments.length ? " has" : "") +
      (i === yqIndex ? " on" : "") + '" data-i="' + i + '" title="' +
      esc(r.year + " · " + r.annual_movement + r.excess_or_deficiency + " · " + r.upper_qi) + '">' +
      esc(r.year) + "</button>").join("");
    $$("#yqGrid .yq-cell").forEach((b) => b.addEventListener("click", () => selectYq(Number(b.getAttribute("data-i")))));
  }

  function renderYqDetail() {
    const r = YQ[yqIndex];
    const third = r.guest_steps[2] || "";
    let thirdNote;
    if (third.indexOf("少陰君火") >= 0 || third.indexOf("少阴君火") >= 0) {
      thirdNote = "第三步客为少阴君火，主气为少阳相火：君临相，不是相居原位。";
    } else if (third.indexOf("少陽相火") >= 0 || third.indexOf("少阳相火") >= 0) {
      thirdNote = "第三步客为少阳相火，与主气同气：相居原位。";
    } else {
      thirdNote = "第三步客为" + third + "；与主气少阳相火不同气。";
    }
    const aligns = (r.year_alignments || []).map((a) =>
      '<span class="hyp-kind" style="color:var(--gold-soft);border-color:var(--gold-dim);">' + esc(a) + "</span>").join("");
    let rows = "";
    for (let i = 0; i < 6; i++) {
      rows += '<tr class="' + (i === 2 ? "step3" : "") + '"><td class="mono">' + (i + 1) +
        "</td><td>" + esc(D.deduction.main_qi[i]) + "</td><td>" + esc(r.guest_steps[i]) + "</td></tr>";
    }
    $("#yqDetail").innerHTML = "<h3>" + esc(r.year) + '</h3><div class="sub">甲子序位 ' + r.index_from_jiazi + "</div>" +
      '<div class="yq-summary">' +
      '<div class="cell"><div class="k">中运</div><div class="v">' + esc(r.annual_movement) +
      '</div><div class="s">' + esc(r.excess_or_deficiency) + "</div></div>" +
      '<div class="cell"><div class="k">司天</div><div class="v" style="font-size:15px;">' + esc(r.upper_qi) + "</div></div>" +
      '<div class="cell"><div class="k">在泉</div><div class="v" style="font-size:15px;">' + esc(r.lower_qi) + "</div></div></div>" +
      "<h4>会合标记</h4>" + (aligns ? '<div class="chips">' + aligns + "</div>" : '<p class="fine">本年无岁会/天符类标记。</p>') +
      '<table class="yq-steps"><thead><tr><th>步</th><th>主气（固定）</th><th>客气（随司天）</th></tr></thead><tbody>' +
      rows + "</tbody></table>" +
      '<div class="notice" style="margin-top:12px;">' + esc(thirdNote) + "</div>" +
      '<p class="fine" style="margin-top:8px;">' + esc(D.deduction.yunqi.rule) + "</p>";
  }

  function selectYq(i) {
    yqIndex = (i + 60) % 60;
    renderYqGrid(); renderYqDetail();
  }

  /* ------------------------------------------------------------------ */
  /* 周期叠加                                                           */
  /* ------------------------------------------------------------------ */
  const EQ = D.deduction.equal_year_5x6;
  const SEGS = EQ.joint_segments;
  const UNIT = EQ.unit_days;
  let cycleIndex = 0;

  function segAt(i) {
    for (const s of SEGS) if (i >= s.lo && i < s.hi) return s;
    return SEGS[SEGS.length - 1];
  }

  function renderCycle() {
    const W = 900, left = 54, right = 14, top = 34, ch = 38, cellW = (W - left - right) / 30;
    let s = '<svg viewBox="0 0 900 170" role="img" aria-label="五运六气三十格叠加">';
    s += '<text x="6" y="' + (top + 20) + '" fill="#7d6743" font-size="9.5">五运</text>';
    s += '<text x="6" y="' + (top + ch + 22) + '" fill="#4f7168" font-size="9.5">六气</text>';
    for (let i = 0; i < 30; i++) {
      const seg = segAt(i);
      const x = left + i * cellW;
      const mf = "rgba(201,169,110," + (0.07 + seg.movement * 0.055).toFixed(3) + ")";
      const qf = "rgba(127,169,155," + (0.07 + seg.qi * 0.05).toFixed(3) + ")";
      s += '<rect x="' + x + '" y="' + top + '" width="' + cellW + '" height="' + ch + '" fill="' + mf + '" stroke="#242b37" stroke-width="0.6"></rect>';
      s += '<text x="' + (x + cellW / 2) + '" y="' + (top + 24) + '" text-anchor="middle" fill="#d8d2c4" font-size="8.5">M' + seg.movement + "</text>";
      s += '<rect x="' + x + '" y="' + (top + ch) + '" width="' + cellW + '" height="' + ch + '" fill="' + qf + '" stroke="#242b37" stroke-width="0.6"></rect>';
      s += '<text x="' + (x + cellW / 2) + '" y="' + (top + ch + 24) + '" text-anchor="middle" fill="#b7c7c1" font-size="8.5">Q' + seg.qi + "</text>";
      s += '<rect class="cyc-hit" data-i="' + i + '" x="' + x + '" y="' + top + '" width="' + cellW + '" height="' + (ch * 2) + '" fill="transparent" style="cursor:pointer"></rect>';
    }
    const hl = left + cycleIndex * cellW;
    s += '<rect x="' + hl + '" y="' + (top - 3) + '" width="' + cellW + '" height="' + (ch * 2 + 6) + '" fill="none" stroke="#c9a96e" stroke-width="1.6" pointer-events="none"></rect>';
    [0, 5, 6, 10, 12, 15, 18, 20, 24, 25, 30].forEach((b) => {
      const x = left + b * cellW;
      s += '<line x1="' + x + '" y1="' + (top - 6) + '" x2="' + x + '" y2="' + (top + ch * 2 + 4) + '" stroke="' + (b % 5 === 0 ? "#4a5262" : "#333b49") + '" stroke-width="' + (b % 5 === 0 ? 1.1 : 0.7) + '"></line>';
      s += '<text x="' + x + '" y="155" text-anchor="middle" fill="#6f7887" font-size="8.5">' + b + "</text>";
    });
    s += '<text x="' + (left + 15 * cellW) + '" y="167" text-anchor="middle" fill="#4f5868" font-size="8">格（每格 ' + UNIT + " 日）</text>";
    s += "</svg>";
    $("#cycleStage").innerHTML = s;
    $$("#cycleStage .cyc-hit").forEach((el) => el.addEventListener("click", () => selectCycle(Number(el.getAttribute("data-i")))));
  }

  function renderCycleDetail() {
    const seg = segAt(cycleIndex);
    const days = (seg.hi - seg.lo) * UNIT;
    $("#cycleDetail").innerHTML =
      '<div class="cell"><div class="k">当前格</div><div class="v">' + cycleIndex + '</div><div class="s">第 ' + (cycleIndex + 1) + " / 30 格</div></div>" +
      '<div class="cell"><div class="k">五运</div><div class="v">第 ' + seg.movement + ' 步</div><div class="s">73.05 日 / 步</div></div>' +
      '<div class="cell"><div class="k">六气</div><div class="v">第 ' + seg.qi + ' 步</div><div class="s">60.875 日 / 步</div></div>' +
      '<div class="cell"><div class="k">联合段</div><div class="v">' + seg.lo + "–" + seg.hi + '</div><div class="s">' + fmt(days, 2) + " 日</div></div>";
    $("#cycleReadout").textContent = "格 " + cycleIndex + " · 五运 " + seg.movement + " · 六气 " + seg.qi;
    $("#cycleRange").value = cycleIndex;

    let rows = "";
    SEGS.forEach((s, i) => {
      rows += '<tr class="' + (s.lo === seg.lo ? "hl" : "") + '" data-lo="' + s.lo + '" style="cursor:pointer;">' +
        '<td class="mono">' + s.lo + "–" + s.hi + "</td><td>第 " + s.movement + " 步</td><td>第 " + s.qi +
        ' 步</td><td class="num">' + fmt(s.length_days, 2) + "</td></tr>";
    });
    $("#cycleTable").innerHTML = '<table class="table"><thead><tr><th>格区间</th><th>五运</th><th>六气</th><th class="num">日数</th></tr></thead><tbody>' + rows + "</tbody></table>";
    $$("#cycleTable tr[data-lo]").forEach((tr) => tr.addEventListener("click", () => selectCycle(Number(tr.getAttribute("data-lo")))));
  }

  function selectCycle(i) {
    cycleIndex = Math.max(0, Math.min(29, i));
    renderCycle(); renderCycleDetail();
  }

  /* ------------------------------------------------------------------ */
  /* 迟一格校正                                                         */
  /* ------------------------------------------------------------------ */
  let gain = 1.0;

  function immediateSeries(a, n) {
    const out = []; let v = 1;
    for (let i = 0; i < n; i++) { out.push(v); v *= (1 - a); }
    return out;
  }

  function delayedSeries(a, n) {
    const out = [1, 1];
    for (let i = 2; i < n; i++) out.push(out[out.length - 1] - a * out[out.length - 2]);
    return out;
  }

  function classifyImmediate(a) {
    if (a === 0) return "无校正：偏差保持";
    if (a > 0 && a < 1) return "单调收敛（0 < a < 1）";
    if (a === 1) return "一步归零（a = 1）";
    if (a > 1 && a < 2) return "交替衰减（1 < a < 2）";
    if (a === 2) return "交替等幅（a = 2）";
    return "振幅增长（a > 2）";
  }

  function classifyDelayed(a) {
    if (a === 0) return "无校正：偏差保持";
    if (a > 0 && a < 1) return "衰减振荡 / 过零后收敛（0 < a < 1）";
    if (a === 1) return "等幅周期 6（临界）";
    return "包络增长（a > 1）";
  }

  function renderDelay() {
    $("#gainValue").textContent = gain.toFixed(2);
    const n = 30;
    const imm = immediateSeries(gain, n);
    const del = delayedSeries(gain, n);
    const maxAbs = Math.max(1.3, Math.min(8, Math.max.apply(null,
      imm.map(Math.abs).concat(del.map(Math.abs)))));
    const W = 680, H = 250, padL = 44, padR = 16, padT = 14, padB = 28;
    const x = (i) => padL + i * (W - padL - padR) / (n - 1);
    const y = (v) => padT + (maxAbs - Math.max(-maxAbs, Math.min(maxAbs, v))) / (2 * maxAbs) * (H - padT - padB);
    let s = '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="即时与迟一格校正轨迹">';
    [-maxAbs, 0, maxAbs].forEach((v) => {
      s += '<line x1="' + padL + '" y1="' + y(v) + '" x2="' + (W - padR) + '" y2="' + y(v) +
        '" stroke="' + (v === 0 ? "#4a5262" : "#242b37") + '" stroke-width="' + (v === 0 ? 1.2 : 0.8) + '"></line>';
      s += '<text x="' + (padL - 8) + '" y="' + (y(v) + 3) + '" text-anchor="end" fill="#6f7887" font-size="9">' + fmt(v, 1) + "</text>";
    });
    [0, 10, 20, 29].forEach((i) => {
      s += '<text x="' + x(i) + '" y="' + (H - 8) + '" text-anchor="middle" fill="#6f7887" font-size="9">t=' + i + "</text>";
    });
    s += '<path d="' + imm.map((v, i) => (i ? "L" : "M") + x(i) + "," + y(v)).join(" ") +
      '" fill="none" stroke="#c9a96e" stroke-width="1.3" stroke-dasharray="4 3"></path>';
    s += '<path d="' + del.map((v, i) => (i ? "L" : "M") + x(i) + "," + y(v)).join(" ") +
      '" fill="none" stroke="#7fa99b" stroke-width="1.5"></path>';
    s += "</svg>";
    $("#delayChart").innerHTML = s +
      '<div class="forest-legend"><span><i style="background:#c9a96e;"></i>即时 (1−a)t</span>' +
      '<span><i style="background:#7fa99b;"></i>迟一格 e<sub>t</sub>=e<sub>t−1</sub>−a·e<sub>t−2</sub></span></div>';

    $("#delayReadout").innerHTML =
      '<div class="box"><h4>即时校正</h4><p>' + esc(classifyImmediate(gain)) + '</p>' +
      '<p class="v">e10 = ' + fmt(imm[10], 3) + " · e20 = " + fmt(imm[20], 3) + "</p>" +
      '<p class="fine">稳定条件 0 &lt; a &lt; 2；a = 1 时一步归零。</p></div>' +
      '<div class="box"><h4>迟一格校正</h4><p>' + esc(classifyDelayed(gain)) + '</p>' +
      '<p class="v">e10 = ' + fmt(del[10], 3) + " · e20 = " + fmt(del[20], 3) + "</p>" +
      '<p class="fine">稳定条件 0 &lt; a &lt; 1；a = 1 反复过零且周期 6。</p></div>';
  }

  /* ------------------------------------------------------------------ */
  /* 实证：主库、森林图、假说台账                                       */
  /* ------------------------------------------------------------------ */
  /* ------------------------------------------------------------------ */
  /* 候选理论 v0.1                                                      */
  /* ------------------------------------------------------------------ */
  const CAND = D.candidate;
  const YROWS = D.deduction.yunqi.rows;
  const Y_NAMES = YROWS.map((r) => r.year);
  const CAND_SCHEMES = CAND.schemes;

  function candRead(row, scheme) {
    const stem = row.year[0], upper = row.upper_qi;
    const marks = row.year_alignments || [];
    const suihui = marks.some((x) => x === "歲會" || x === "岁会");
    const phase = row.seasonal_stage_phase_ke;
    if (scheme === "desk") return stem + "|" + upper;
    if (scheme === "desk_plus_suihui") return stem + "|" + upper + "|" + (suihui ? "岁会" : "无岁会");
    if (scheme === "suihui_only") return suihui ? "岁会" : "无岁会";
    if (scheme === "five_mark_set") return marks.length ? marks.slice().sort().join("+") : "无标记";
    if (scheme === "quarter_day_phase_only") return String(phase);
    if (scheme === "desk_plus_quarter_day_phase") return stem + "|" + upper + "|" + phase;
    return "";
  }

  function candSig(t, scheme, stride, n) {
    const arr = [];
    for (let k = 0; k < n; k++) arr.push(candRead(YROWS[(t + k * stride) % 60], scheme));
    return arr.join("‖");
  }

  function candCandidates(t0, scheme, stride, n) {
    const target = candSig(t0, scheme, stride, n);
    const out = [];
    for (let t = 0; t < 60; t++) if (candSig(t, scheme, stride, n) === target) out.push(t);
    return out;
  }

  function candGroupCount(scheme, stride, n) {
    const set = new Set();
    for (let t = 0; t < 60; t++) set.add(candSig(t, scheme, stride, n));
    return set.size;
  }

  function candProjection(scheme, stride) {
    return (CAND.projections[scheme] || []).find((x) => x.stride === stride) || null;
  }

  function candDisplay(sig) {
    return String(sig).split("|").join(" · ");
  }

  let phScheme = "desk_plus_suihui", phStride = 1, phStart = 4, phN = 8;

  function setupPhase() {
    $("#phScheme").innerHTML = CAND_SCHEMES.map((s) =>
      '<option value="' + s.key + '">' + esc(s.label) + "</option>").join("");
    $("#phStride").innerHTML = [1, 2, 3, 5, 6, 10, 15, 30].map((d) =>
      '<option value="' + d + '">' + d + " 年</option>").join("");
    $("#phStart").innerHTML = YROWS.map((r, i) =>
      '<option value="' + i + '">' + esc(r.year) + "</option>").join("");
    $("#phScheme").value = phScheme;
    $("#phStride").value = String(phStride);
    $("#phStart").value = String(phStart);
    $("#phN").value = String(phN);
    $("#phScheme").addEventListener("change", function () { phScheme = this.value; renderPhase(); });
    $("#phStride").addEventListener("change", function () { phStride = Number(this.value); renderPhase(); });
    $("#phStart").addEventListener("change", function () { phStart = Number(this.value); renderPhase(); });
    $("#phN").addEventListener("input", function () { phN = Number(this.value); renderPhase(); });
    renderPhase();
  }

  function phaseMiniChart(proj, n) {
    if (!proj) return "";
    const counts = proj.groups_by_observation_count_until_stable;
    const W = 360, H = 92, padL = 22, padR = 8, padT = 10, padB = 18;
    const maxN = Math.max(counts.length, n);
    const x = (i) => padL + (i / Math.max(1, maxN - 1)) * (W - padL - padR);
    const y = (v) => padT + (1 - v / 60) * (H - padT - padB);
    let s = '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="分组数随读数变化">';
    [0, 30, 60].forEach((v) => {
      s += '<line x1="' + padL + '" y1="' + y(v) + '" x2="' + (W - padR) + '" y2="' + y(v) + '" stroke="#242b37"></line>';
      s += '<text x="' + (padL - 6) + '" y="' + (y(v) + 3) + '" text-anchor="end" fill="#6f7887" font-size="8">' + v + "</text>";
    });
    s += '<path d="' + counts.map((v, i) => (i ? "L" : "M") + x(i) + "," + y(v)).join(" ") +
      '" fill="none" stroke="#c9a96e" stroke-width="1.3"></path>';
    counts.forEach((v, i) => {
      s += '<circle cx="' + x(i) + '" cy="' + y(v) + '" r="2" fill="#c9a96e"></circle>';
    });
    const ci = Math.min(n, counts.length) - 1;
    if (ci >= 0) {
      s += '<line x1="' + x(ci) + '" y1="' + padT + '" x2="' + x(ci) + '" y2="' + (H - padB) +
        '" stroke="#7fa99b" stroke-dasharray="3 3"></line>';
      s += '<text x="' + x(ci) + '" y="' + (H - 5) + '" text-anchor="middle" fill="#7fa99b" font-size="8">' +
        (n > counts.length ? "n=" + n + "（稳定）" : "n=" + n) + "</text>";
    }
    s += "</svg>";
    return s;
  }

  function renderPhase() {
    const cands = candCandidates(phStart, phScheme, phStride, phN);
    const proj = candProjection(phScheme, phStride);
    const groupsNow = candGroupCount(phScheme, phStride, phN);
    const stable = proj ? proj.stable_group_count : "—";
    const first = proj ? proj.first_observation_count_at_stability : "—";
    $("#phNVal").textContent = "n = " + phN;
    $("#phStats").innerHTML =
      '<div class="cell"><div class="k">候选 / 60</div><div class="v">' + cands.length +
      '</div><div class="s">当前读数下不可区分</div></div>' +
      '<div class="cell"><div class="k">本页分组</div><div class="v">' + groupsNow +
      '</div><div class="s">60 个相位</div></div>' +
      '<div class="cell"><div class="k">仓库稳定</div><div class="v">' + stable +
      '</div><div class="s">该口径最终组数</div></div>' +
      '<div class="cell"><div class="k">首次稳定</div><div class="v">n=' + first +
      '</div><div class="s">最少读数</div></div>';

    $("#phGrid").innerHTML = YROWS.map((r, i) => {
      const isStart = i === phStart;
      const isCand = cands.indexOf(i) >= 0;
      return '<button class="ph-cell' + (isStart ? " start" : (isCand ? " cand" : " out")) +
        '" data-i="' + i + '" title="' + esc(r.year) + " · " +
        esc(candDisplay(candRead(r, phScheme))) + '">' + esc(r.year) + "</button>";
    }).join("");
    $$("#phGrid .ph-cell").forEach((b) => b.addEventListener("click", () => {
      phStart = Number(b.getAttribute("data-i"));
      $("#phStart").value = String(phStart);
      renderPhase();
    }));

    let rows = "";
    for (let k = 0; k < phN; k++) {
      const idx = (phStart + k * phStride) % 60;
      rows += "<tr><td class=\"mono\">" + (k + 1) + "</td><td>" + esc(Y_NAMES[idx]) +
        '</td><td class="mono">' + esc(candDisplay(candRead(YROWS[idx], phScheme))) + "</td></tr>";
    }
    const listed = cands.slice(0, 30).map((i) => Y_NAMES[i]).join("、");
    const more = cands.length > 30 ? "…共 " + cands.length + " 个" : "";
    $("#phReadout").innerHTML = "<h3>读数与候选</h3>" +
      '<p class="fine">起始 ' + esc(Y_NAMES[phStart]) + " · 间隔 " + phStride +
      " 年 · 读数 " + phN + " 次。每次读数对应一个已知间隔的格位，不含现实时间估计。</p>" +
      '<div class="table-wrap"><table class="table"><thead><tr><th>#</th><th>年</th><th>读取值</th></tr></thead><tbody>' +
      rows + "</tbody></table></div>" +
      '<p class="fine" style="margin-top:8px;">候选：' + esc(listed + more) + "</p>";

    let witness = "";
    if (phScheme === "desk_plus_suihui" && phStride === 1) {
      const w = CAND.witnesses.one_year_stride_witnesses.find((x) =>
        x.start_indices.indexOf(phStart) >= 0);
      if (w) {
        witness = '<div class="ph-note"><b>仓库见证</b>：' + esc(w.start_year_names.join(" / ")) +
          "，第 " + (w.first_year_offset_with_different_suihui + 1) + " 次读至 " +
          esc(w.witness_year_names.join(" / ")) + " 才分出岁会与否。</div>";
      }
    }
    $("#phNotes").innerHTML = "<h3>口径与边界</h3>" +
      '<div class="ph-note"><b>当前候选</b>：' + (cands.length === 1
        ? "已唯一识别。" : "仍有 " + cands.length + " 个相位同签名；增加读数、改变间隔或增加字段才可能拆开。") + "</div>" +
      '<div class="ph-note"><b>规则表</b>：' + esc((CAND_SCHEMES.find((s) => s.key === phScheme) || {}).hint || "") + "</div>" +
      witness +
      '<div class="ph-note"><b>仓库复算</b>：' + CAND.checked.projections +
      " 组“读取口径 × 步长”已由构建脚本逐项核对；本页分组数应与仓库一致。</div>" +
      '<div class="ph-note"><b>独立复算</b>：E-XW01 脚本已运行，五项读取窗口与 v0.1 表一致；' +
      '戊辰/戊戌第 9 次分出，逐年 8 格仅 57 组、隔三年 40 组。独立确认不等于自然或人事效应。</div>' +
      '<div class="ph-note"><b>关联</b>：<a href="#node-K61">K61</a>（同盘 + 岁会识别） · ' +
      '<a href="#node-K62">K62</a>（恢复） · <a href="#hyp-E-XW01">E-XW01</a>（独立重排） · ' +
      '<a href="#node-R29">R29</a>（运气规则）</div>' +
      '<div class="mini-chart">' + phaseMiniChart(proj, phN) + "</div>" +
      '<div class="notice jade" style="margin-top:10px;">这里辨识的是规则表内的相位，不是自然相位或人事结局；未定义的表项不作补设。</div>';
  }

  let redN = 1, redSel = null;
  function messageSignature(i, n) {
    const a = [];
    for (let k = 0; k < n; k++) a.push(MSG[(i + k) % 12].yang);
    return a.join(",");
  }

  function renderReduce() {
    const groups = new Map();
    const gid = [];
    for (let i = 0; i < 12; i++) {
      const sig = messageSignature(i, redN);
      if (!groups.has(sig)) groups.set(sig, groups.size);
      gid[i] = groups.get(sig);
    }
    $("#redNVal").textContent = "n = " + redN;
    $("#redGrid").innerHTML = MSG.map((m, i) => {
      const g = gid[i];
      const dim = redSel != null && redSel !== g ? " dim" : "";
      return '<button class="msg-card red-card g' + (g % 4) + dim + '" data-i="' + i +
        '" data-g="' + g + '">' + glyph(m.bits) +
        '<span class="nm">' + esc(m.gua) + '</span><span class="br">阳' + m.yang +
        '</span><span class="grp">组 ' + (g + 1) + "</span></button>";
    }).join("");
    $$("#redGrid .red-card").forEach((b) => b.addEventListener("click", () => {
      const g = Number(b.getAttribute("data-g"));
      redSel = redSel === g ? null : g;
      renderReduce();
    }));

    let list = "";
    groups.forEach((g, sig) => {
      const names = [];
      for (let i = 0; i < 12; i++) if (gid[i] === g) names.push(MSG[i].gua);
      list += '<div class="red-group"><span class="gid">组 ' + (g + 1) + '</span><span class="gn">' +
        esc(names.join(" · ")) + "</span></div>";
    });
    const selectedYang = redSel == null ? null : MSG.find((m, i) => gid[i] === redSel);
    const opts = selectedYang ? (D.deduction.messages.next_yang_options[String(selectedYang.yang)] || []) : null;
    $("#redReadout").innerHTML = "<h3>归约结果</h3>" +
      '<p class="fine">初始只看阳数：7 组；再看一步后继：12 组并稳定（仓库复算 [7, 12]）。</p>' +
      '<div class="phase-stats" style="grid-template-columns:1fr 1fr;">' +
      '<div class="cell"><div class="k">当前 n</div><div class="v">' + groups.size +
      '</div><div class="s">组</div></div>' +
      '<div class="cell"><div class="k">稳定</div><div class="v">12</div><div class="s">每状态一组</div></div></div>' +
      '<div class="red-group-list">' + list + "</div>" +
      (selectedYang ? '<div class="notice" style="margin-top:10px;">选中组阳数 ' + selectedYang.yang +
        "；若只保留阳数，下一阳数可为 " + opts.join(" 或 ") + "。具体后继仍需爻位与操作规则（K56 / M01）。</div>" : "") +
      '<div class="ph-note"><b>关联</b>：<a href="#node-K56">K56</a> · <a href="#node-M01">M01</a> · ' +
      '<a href="#hyp-E-BY01">E-BY01</a></div>' +
      '<p class="fine" style="margin-top:10px;">当前输出相同的状态只有在保留同一后续判断时才可合并；改变问题、操作表或观测尺度须重算。</p>';
  }

  let scopeId = "TY42", scopeAuto = false;
  function setupScope() {
    $("#scopeCase").innerHTML = CAND.scope_cases.map((x) =>
      '<option value="' + x.id + '">' + esc(x.label) + "</option>").join("");
    $("#scopeCase").value = scopeId;
    $("#scopeCase").addEventListener("change", function () { scopeId = this.value; renderScope(); });
    $("#scopeAuto").addEventListener("change", function () { scopeAuto = this.checked; renderScope(); });
    renderScope();
  }

  function renderScope() {
    const c = CAND.scope_cases.find((x) => x.id === scopeId) || CAND.scope_cases[0];
    let flow = "";
    c.layers.forEach((l, i) => {
      if (i) {
        flow += '<div class="scope-arrow' + (scopeAuto ? " invalid" : "") + '"><span class="a">→</span><span>' +
          (scopeAuto ? "自动下传" : "逐层核验") + "</span></div>";
      }
      flow += '<div class="scope-card ' + esc(l.tone) + '"><h4>' + esc(l.name) +
        '</h4><span class="st">' + esc(l.status) + "</span><p>" + esc(l.note) + "</p></div>";
    });
    flow += scopeAuto
      ? '<div class="scope-warning" style="grid-column:1 / -1;">无效推断：' + esc(c.auto_invalid) + "。原典或案例保留各层自己的输出，不把上层许可自动下推。</div>"
      : '<div class="notice jade" style="grid-column:1 / -1;margin:10px 0 0;">有效读法：各层分别核验；未明、专忌与资料不足均单独记录。</div>';
    $("#scopeFlow").innerHTML = flow;
    $("#scopeDetail").innerHTML = "<h3>" + esc(c.label) + "</h3><p>" + esc(c.summary) + "</p>" +
      '<div class="notice">' + esc(c.lesson) + "</div>" +
      "<h4>状态口径</h4><div class=\"chips\">" +
      '<span class="hyp-kind" style="color:var(--jade);border-color:var(--jade-dim);">可判 / 允许</span>' +
      '<span class="hyp-kind" style="color:var(--gold-soft);border-color:var(--gold-dim);">有限</span>' +
      '<span class="hyp-kind" style="color:var(--bronze);border-color:var(--bronze-dim);">明示不适用</span>' +
      '<span class="hyp-kind" style="color:var(--steel);border-color:var(--steel-dim);">未明 / 资料不足</span></div>' +
      '<div class="block"><h4>原始资料</h4>' + refLinks(c.refs) + "</div>";
  }

  let loopA = 0.5, loopR = 3, loopE = 0.25, loopShowRef = true;
  function loopSeries(a, r, eps, n) {
    const ref = [1, 1], open = [1, 1];
    for (let t = 1; t < n - 1; t++) ref.push(ref[t] - a * ref[t - 1]);
    for (let t = 1; t < n - 1; t++) open.push(open[t] - a * ref[t - 1]);
    const closed = ref.slice();
    if (r >= 0 && r < n) {
      open[r] += eps; closed[r] += eps;
      for (let t = r; t < n - 1; t++) {
        open[t + 1] = open[t] - a * ref[t - 1];
        closed[t + 1] = closed[t] - a * closed[t - 1];
      }
    }
    return { ref: ref, open: open, closed: closed };
  }

  function renderLoop() {
    const n = 16;
    const s = loopSeries(loopA, loopR, loopE, n);
    $("#loopAVal").textContent = loopA.toFixed(2);
    $("#loopRVal").textContent = "r=" + loopR;
    $("#loopEVal").textContent = "ε=" + loopE.toFixed(2);
    const all = s.open.concat(s.closed, loopShowRef ? s.ref : []);
    const maxAbs = Math.max(1.3, Math.min(8, Math.max.apply(null, all.map(Math.abs))));
    const W = 680, H = 260, padL = 44, padR = 16, padT = 14, padB = 28;
    const x = (i) => padL + i * (W - padL - padR) / (n - 1);
    const y = (v) => padT + (maxAbs - Math.max(-maxAbs, Math.min(maxAbs, v))) / (2 * maxAbs) * (H - padT - padB);
    let svg = '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="开环与闭环扰动轨迹">';
    [-maxAbs, 0, maxAbs].forEach((v) => {
      svg += '<line x1="' + padL + '" y1="' + y(v) + '" x2="' + (W - padR) + '" y2="' + y(v) +
        '" stroke="' + (v === 0 ? "#4a5262" : "#242b37") + '" stroke-width="' + (v === 0 ? 1.2 : 0.8) + '"></line>';
      svg += '<text x="' + (padL - 8) + '" y="' + (y(v) + 3) + '" text-anchor="end" fill="#6f7887" font-size="9">' + fmt(v, 1) + "</text>";
    });
    [0, 5, 10, 15].forEach((i) => {
      svg += '<text x="' + x(i) + '" y="' + (H - 8) + '" text-anchor="middle" fill="#6f7887" font-size="9">t=' + i + "</text>";
    });
    svg += '<line x1="' + x(loopR) + '" y1="' + padT + '" x2="' + x(loopR) + '" y2="' + (H - padB) +
      '" stroke="#b08a63" stroke-dasharray="3 3"></line>';
    svg += '<text x="' + (x(loopR) + 4) + '" y="' + (padT + 10) + '" fill="#b08a63" font-size="8.5">扰动 r</text>';
    if (loopShowRef) {
      svg += '<path d="' + s.ref.map((v, i) => (i ? "L" : "M") + x(i) + "," + y(v)).join(" ") +
        '" fill="none" stroke="#6f7887" stroke-width="1.1" stroke-dasharray="3 3"></path>';
    }
    svg += '<path d="' + s.open.map((v, i) => (i ? "L" : "M") + x(i) + "," + y(v)).join(" ") +
      '" fill="none" stroke="#c9a96e" stroke-width="1.4"></path>';
    svg += '<path d="' + s.closed.map((v, i) => (i ? "L" : "M") + x(i) + "," + y(v)).join(" ") +
      '" fill="none" stroke="#7fa99b" stroke-width="1.6"></path>';
    svg += "</svg>";
    $("#loopChart").innerHTML = svg +
      '<div class="forest-legend"><span><i style="background:#6f7887;"></i>未扰动参考</span>' +
      '<span><i style="background:#c9a96e;"></i>开环（预设动作）</span>' +
      '<span><i style="background:#7fa99b;"></i>闭环（迟一格反馈）</span></div>';

    const d1o = s.open[loopR + 1] - s.ref[loopR + 1];
    const d1c = s.closed[loopR + 1] - s.ref[loopR + 1];
    const d2o = s.open[loopR + 2] - s.ref[loopR + 2];
    const d2c = s.closed[loopR + 2] - s.ref[loopR + 2];
    $("#loopReadout").innerHTML =
      '<div class="box"><h4>扰动前</h4><p>两模型与参考轨迹逐步一致；仅见原轨迹不能识别是否存在反馈。</p>' +
      '<p class="v">max |开环−参考| = 0</p><p class="fine">对应 M05：开环与闭环的同轨迹不可辨识例。</p></div>' +
      '<div class="box"><h4>扰动后偏差</h4><p>r+1：开环 ' + fmt(d1o, 3) + " · 闭环 " + fmt(d1c, 3) +
      '</p><p>r+2：开环 ' + fmt(d2o, 3) + " · 闭环 " + fmt(d2c, 3) + "</p>" +
      '<p class="fine">理论值：r+1 均为 ε；r+2 开环 ε，闭环 (1−a)ε。样本参数为合成假设，不作史料估计。</p></div>' +
      '<div class="ph-note" style="grid-column:1 / -1;"><b>关联</b>：<a href="#node-M05">M05</a> · ' +
      '<a href="#node-K58">K58</a> · <a href="#node-K62">K62</a> · <a href="#hyp-E-FB01">E-FB01</a></div>';
  }

  let recH = 0;
  function renderRecover() {
    const sets = CAND.recovery.sets_by_horizon_until_stability;
    const target = sets[0];
    const stable = sets[sets.length - 1];
    const current = sets[Math.min(recH, sets.length - 1)];
    const rows = [["a", "b", "c"], ["d", "e"]];
    let flow = "";
    rows.forEach((row) => {
      flow += '<div class="rec-row">';
      row.forEach((state, i) => {
        if (i) flow += '<span class="rec-arrow">→</span>';
        const inSet = current.indexOf(state) >= 0;
        const isTarget = target.indexOf(state) >= 0;
        flow += '<span class="rec-node' + (inSet ? " in" : " dim") + (isTarget ? " target" : "") +
          '">' + state + "</span>";
      });
      flow += "</div>";
    });
    flow += '<div class="rec-legend"><span>青 = 当前 R<sub>H</sub></span><span>金环 = 目标 B</span><span>暗 = 已不在 R<sub>H</sub></span></div>';
    $("#recHVal").textContent = "H = " + recH;
    $("#recFlow").innerHTML = flow;
    $("#recDetail").innerHTML = "<h3>前向不变集合</h3>" +
      '<p class="fine">目标 B = {' + esc(target.join(", ")) + "}；H 增加时只保留“下一 state 仍在 B 内”的状态。</p>" +
      '<div class="phase-stats" style="grid-template-columns:1fr 1fr;">' +
      '<div class="cell"><div class="k">当前 R<sub>H</sub></div><div class="v" style="font-size:16px;">{' +
      esc(current.join(", ")) + '}</div><div class="s">H=' + recH + " · " + current.length + " 个状态</div></div>" +
      '<div class="cell"><div class="k">稳定集合</div><div class="v" style="font-size:16px;">{' +
      esc(stable.join(", ")) + '}</div><div class="s">两个状态</div></div></div>' +
      '<p>进入 B 不等于可以一直保持；数学结论只在给定转移、容差和观察期下成立。真实个案缺后续记录时，不能按此填成不变。</p>' +
      '<div class="notice">转移：' + esc(Object.keys(CAND.recovery.transition || {}).map((k) =>
        k + "→" + CAND.recovery.transition[k]).join(" · ")) +
      "。这是有限合成转移，不对应具体历史事件。</div>" +
      '<div class="ph-note"><b>关联</b>：<a href="#node-M06">M06</a> · <a href="#node-K62">K62</a> · ' +
      '<a href="#hyp-E-HF01">E-HF01</a></div>';
  }

  /* ------------------------------------------------------------------ */
  /* 候选理论 v0.2                                                      */
  /* ------------------------------------------------------------------ */
  const CV2 = D.candidate_v02;
  const XV2 = CV2.xieji;
  const LV2 = CV2.liuren;
  const TV2 = CV2.taiyi;

  function xiejiGrade(r, d) {
    return (r >= 1 + 2 * d ? 1 : 0) + (r >= 2 + 2 * d ? 1 : 0) + (r >= 4 + d ? 1 : 0);
  }

  let xr = 0, xd = 0;

  function renderXieji() {
    const d = xd;
    const g = xiejiGrade(xr, d);
    const label = XV2.codes[String(g)];
    const row = XV2.rows.find((x) => x.rank === xr && x.virtue_applies === !!d);
    const terms = [xr >= 1 + 2 * d, xr >= 2 + 2 * d, xr >= 4 + d];
    $("#xrBtns").innerHTML = [0, 1, 2, 3, 4, 5].map((r) =>
      '<button class="rank-btn' + (r === xr ? " on" : "") + '" data-r="' + r + '">' + r + "</button>").join("");
    $$("#xrBtns .rank-btn").forEach((b) => b.addEventListener("click", () => {
      xr = Number(b.getAttribute("data-r"));
      renderXieji();
    }));
    $("#xOut").innerHTML =
      '<div class="grade-big">' + g + "</div>" +
      '<div><div class="grade-label">' + esc(label) + "</div>" +
      '<div class="grade-formula">r=' + xr + " · d=" + d + " · 门槛 [" +
      terms.map((t) => t ? "1" : "0").join(" + ") + "] = " + g +
      " · 原文等级 " + row.source_grade + " / 门槛复算 " + row.threshold_grade +
      " " + (row.source_grade === g && row.threshold_grade === g ? "✓" : "✗") + "</div></div>";

    let trs = "";
    XV2.rows.forEach((row) => {
      const cur = row.rank === xr && row.virtue_applies === !!d;
      trs += '<tr class="' + (cur ? "cur" : "") + '"><td class="mono">' + row.rank + "</td>" +
        '<td>' + (row.virtue_applies ? "有德 d=1" : "无德 d=0") + "</td>" +
        '<td class="num">' + row.source_grade + '</td><td class="num">' + row.threshold_grade +
        '</td><td>' + esc(XV2.codes[String(row.source_grade)]) + "</td></tr>";
    });
    $("#xTable").innerHTML = '<thead><tr><th>r</th><th>德</th>' +
      '<th class="num">原文 g</th><th class="num">公式 g</th><th>输出码</th></tr></thead><tbody>' + trs + "</tbody>";

    const synth = XV2.synthetic.map((item) => {
      const flags = item.final_note_flags;
      return '<div class="syn-row"><b>' + esc(item.case) + "</b><span>专忌" +
        (item.protected_taboo_applies ? "适用" : "不适用") + "</span><span>宜 " +
        (flags[0] ? '<span class="tag-yi">保留</span>' : '<span class="fine">撤</span>') + "</span><span>忌 " +
        (flags[1] ? '<span class="tag-ji">保留</span>' : '<span class="fine">撤</span>') + "</span></div>";
    }).join("");

    $("#xNotes").innerHTML = "<h3>读法与边界</h3>" +
      '<p class="fine">输出码只以原文次序和用语为据；《协纪》未给吉凶强度单位，也未规定先数名称求 r。月厌遇月德却从建、专忌例不进入本表。</p>' +
      '<div class="ph-note"><b>公式</b>：g(r,d) = [r ≥ 1+2d] + [r ≥ 2+2d] + [r ≥ 4+d]。无德过门槛在 1,2,4；有德在 3,4,5。</div>' +
      '<div class="ph-note"><b>已复算</b>：12 个输出表项均与上式一致；构建期断言通过。减少的是表项，不是上游为每个日期决定 r,d 的知识量。</div>' +
      '<div class="ph-note"><b>竞争模型</b>：单一减免 max(0,g₀(r)−c) 在有德六项中最佳只合 ' +
      XV2.constant_best + "/6（c=1）；第 4、5 级在有德时分成 2 与 3，不能由 g₀ 平移得到。</div>" +
      '<div class="ph-note"><b>写回次序</b>：合成注记只核四个分支——有宜 / 宜忌相抵 × 专忌是否适用。专忌适用时宜可撤、忌保留；不适用时按相抵撤两项。</div>' +
      '<div class="syn-row" style="border-top:0;padding-top:0;color:var(--faint);">' + synth + "</div>" +
      '<div class="notice">待验证：E-JD01 仍须独立读卷十月表并核事项例外；若出现清楚反例，优先改溯适用范围，不以额外加分维护公式。</div>' +
      '<div class="ph-note"><b>关联</b>：<a href="#node-E-JD01">E-JD01</a> · ' +
      '<a href="codex-research/65-术数学候选理论v0.2.md" target="_blank" rel="noopener">v0.2 正文</a> · ' +
      '<a href="https://www.shidianguji.com/zh/book/SK1619/chapter/1l9llrodhe0q0" target="_blank" rel="noopener">《协纪》卷十</a></div>';
  }

  let lrIdx = 0;

  function renderLiuren() {
    const c = LV2.cases[lrIdx];
    $("#lrDays").innerHTML = LV2.cases.map((x, i) =>
      '<button class="lr-day' + (x.detects_return_via_zi_mao ? " warn" : "") +
      (i === lrIdx ? " on" : "") + '" data-i="' + i + '" title="' +
      (x.detects_return_via_zi_mao ? "子卯回转补条" : "常规杜传") + '">' + esc(x.day) + "</button>").join("");
    $$("#lrDays .lr-day").forEach((b) => b.addEventListener("click", () => {
      lrIdx = Number(b.getAttribute("data-i"));
      renderLiuren();
    }));

    const labels = ["一课 · 干上", "二课 · 干上之上", "三课 · 支上", "四课 · 支上之上"];
    $("#lrCourses").innerHTML = c.course_pairs.map((p, i) =>
      '<div class="course-card"><div class="ck">' + labels[i] + '</div><div class="cv">' +
      esc(p[0]) + '<span class="arr">→</span>' + esc(p[1]) + "</div></div>").join("");

    $("#lrPath").innerHTML =
      '<div class="lr-node"><span class="k">初传</span><span class="v">' + esc(c.first) + "</span></div>" +
      '<span class="lr-arrow">→</span>' +
      '<div class="lr-node"><span class="k">中传</span><span class="v">' + esc(c.middle) + "</span></div>" +
      '<span class="lr-arrow">→</span>' +
      '<div class="lr-node"><span class="k">末传</span><span class="v">' + esc(c.final) + "</span></div>" +
      '<span class="fine" style="margin-left:8px;">原文：' + esc(c.source_transmissions) +
      " · 起于" + esc(c.source_initial_anchor) + " · " + esc(c.directed_relation) +
      (c.detects_return_via_zi_mao ? " · 触发子卯回转补条" : "") + "</span>";

    const methods = [
      { label: "完整规则", text: c.first + c.middle + c.final, ok: true, note: "初自刑换锚；中自刑取冲；含子卯回转检查" },
      { label: "删回转检查", text: c.without_return_check, ok: c.without_return_check === c.source_transmissions,
        note: c.detects_return_via_zi_mao ? "中传子将回卯，未改取子之冲午" : "与完整规则相同" },
      { label: "常用逐上（d=0）", text: c.generic_equal_pan_rotation, ok: false, note: "天盘不移动，三传皆初" }
    ];
    $("#lrMethods").innerHTML = '<thead><tr><th>算法</th><th>三传</th><th>与原例</th><th>说明</th></tr></thead><tbody>' +
      methods.map((m) => "<tr><td>" + esc(m.label) + '</td><td class="mono">' + esc(m.text) +
        '</td><td class="' + (m.ok ? "method-ok" : "method-no") + '">' + (m.ok ? "✓ 合" : "✗ 不合") +
        "</td><td>" + esc(m.note) + "</td></tr>").join("") + "</tbody>";

    const examples = LV2.rotation_examples.map((x) =>
      "<tr><td>" + esc(x.case) + '</td><td class="mono">' + esc(x.first) +
      '</td><td class="mono">' + (x.offset > 0 ? "+" : "") + x.offset +
      '</td><td class="mono">' + esc(x.transmissions) + "</td></tr>").join("");

    $("#lrNotes").innerHTML = "<h3>路径依赖</h3>" +
      '<div class="phase-stats" style="grid-template-columns:1fr 1fr;">' +
      '<div class="cell"><div class="k">完整规则</div><div class="v">21/21</div><div class="s">原例重排</div></div>' +
      '<div class="cell"><div class="k">删回转检查</div><div class="v">18/21</div><div class="s">漏三例</div></div>' +
      '<div class="cell"><div class="k">常用逐上</div><div class="v">0/21</div><div class="s">三传皆初</div></div>' +
      '<div class="cell"><div class="k">六十日遍历</div><div class="v">' + LV2.reachability.model_days +
      "/" + LV2.reachability.days + '</div><div class="s">与原列完全吻合</div></div></div>' +
      '<p class="fine">伏吟时 d=0，只留初传不够：壬子与壬寅都从亥起，下步分别转子和寅。中传到末时，21 例出现 12 种中传、13 种中末组合；只在子位保留“来自亥还是卯”的一位信息，就以 13 个状态达到下界。</p>' +
      '<div class="notice">六十日遍历：按卷五取初规则与寄宫，60 个合法日柱中模型恰好取到原列 21 个，名单与三传逐项相同。该规则取不到子作初传，故“子→卯→子”不在本支课头；反向补条只留在待核范围。</div>' +
      '<div class="notice">简化规则的三个漏项正是丁卯、己卯、辛卯：卯→子→卯被原书“子卯两刑不复再传”截断，改取子之冲午。反向应用仍须原例校订。</div>' +
      '<div class="table-wrap" style="margin-top:8px;"><table class="table"><thead><tr><th>常规课</th><th>初传</th>' +
      '<th>位移 d</th><th>三传</th></tr></thead><tbody>' + examples + "</tbody></table></div>" +
      '<p class="fine" style="margin-top:6px;">乙酉与乙未都以申发用，位移不同，三传分别为申未午与申戌子：只留初传也不够。</p>' +
      '<div class="ph-note"><b>已复算</b>：21 组日柱 21/21；60 日遍历恰好取到同一 21 个，三传逐项相同；均由构建脚本断言。</div>' +
      '<div class="ph-note"><b>待验证</b>：独立转录复核 21 条及“换锚、改冲、不回初”三类条件；其余 39 日尚未逐日核异本原断。</div>' +
      '<div class="ph-note"><b>关联</b>：<a href="codex-research/65-术数学候选理论v0.2.md" target="_blank" rel="noopener">v0.2 正文</a> · ' +
      '<a href="https://zh.wikisource.org/wiki/六壬大全_(四庫全書本)/卷05" target="_blank" rel="noopener">《六壬大全》卷五</a></div>';
  }

  let tyMode = "any";
  let tyYinSubset = "合计72";

  function taiyiTable(rows, n, majority) {
    const pct = (x) => (x * 100).toFixed(1) + "%";
    return '<table class="table compact ty-table"><thead><tr><th>模型</th><th class="num">覆盖</th>' +
      '<th class="num">覆盖率</th><th class="num">全体准确率</th>' +
      '<th class="num">平衡准确率</th><th class="num">弃判</th></tr></thead><tbody>' +
      rows.map((r) =>
        "<tr><td>" + esc(r.name) + '</td><td class="num">' + r.coverage + "/" + n +
        '</td><td class="num">' + pct(r.coverage / n) + '</td><td class="num">' + pct(r.accuracy) +
        '</td><td class="num">' + pct(r.balanced) + '</td><td class="num">' + r.abstain + "</td></tr>").join("") +
      '<tr class="baseline"><td>多数类</td><td class="num">' + n + "/" + n +
      '</td><td class="num">100.0%</td><td class="num">' + pct(majority) +
      '</td><td class="num">50.0%</td><td class="num">0</td></tr>' +
      "</tbody></table>";
  }

  function renderTaiyi() {
    const m = TV2.counts[tyMode];
    const c = m.priority_b_fallback_a_correct;
    const modeLabel = tyMode === "any" ? "含委办（any）" : "亲任（self）";
    $("#tySwitch").innerHTML = [
      ["any", "含委办"], ["self", "亲任"]
    ].map((x) => '<button data-m="' + x[0] + '" class="' + (tyMode === x[0] ? "on" : "") + '">' +
      x[1] + "</button>").join("");
    $$("#tySwitch button").forEach((b) => b.addEventListener("click", () => {
      tyMode = b.getAttribute("data-m");
      renderTaiyi();
    }));

    const mm = TV2.metrics.modes[tyMode];
    const am = mm.models.A, bm = mm.models.B, cm = mm.models.C;
    const pct = (x) => (x * 100).toFixed(1) + "%";
    const diff = (x) => (x >= 0 ? "+" : "") + (x * 100).toFixed(1) + "pp";
    $("#tyTable").innerHTML = taiyiTable([
      { name: "A 旺相", coverage: am.coverage, accuracy: am.accuracy,
        balanced: am.covered_balanced, abstain: am.abstain },
      { name: "B 专断", coverage: bm.coverage, accuracy: bm.accuracy,
        balanced: bm.covered_balanced, abstain: bm.abstain },
      { name: "C 合成", coverage: cm.coverage, accuracy: cm.accuracy,
        balanced: cm.covered_balanced, abstain: cm.abstain }
    ], mm.n_scorable, mm.majority);
    $("#tyScoreNote").innerHTML = "统一口径：全体准确率 = 正确 / 可判 N，弃判计为未中；平衡准确率 = (TPR+TNR)/2，仅基于覆盖样本（覆盖外不计）；覆盖率与弃判单列。" +
      " 多数类行按全判多数类计，平衡准确率 50.0%。原报告的覆盖准确率保留：A " +
      pct(am.covered_accuracy) + "、B " + pct(bm.covered_accuracy) + "、C " + pct(cm.covered_accuracy) +
      "；原报告整体（/64）A " + am.correct + "/64、B " + bm.correct + "/64，C 派生 " + cm.correct +
      "/64；本表按可判 63 计，差异来自 1 条原断未定。覆盖准确率高不能替代全体准确率。";

    $("#tyFormula").innerHTML =
      "C = A − 共同 A + 共同 B<br>" +
      "&nbsp;&nbsp;= " + m.a_correct + " − " + m.shared_a_correct + " + " + m.shared_b_correct +
      " = <b style=\"color:var(--gold-soft);font-weight:400;\">" + c + "</b> / 64<br>" +
      "多数类基准 = " + mm.majority_correct + " / " + mm.n_scorable + " = " + pct(mm.majority) + "<br>" +
      "C 全体 " + pct(cm.accuracy) + " · 较多数类 " + diff(cm.accuracy - mm.majority) +
      "；平衡 " + pct(cm.covered_balanced) + "；覆盖 " + cm.coverage + "/" + mm.n_scorable +
      "。C 为回看合成，不作留出结论。";

    const scoped = TV2.scoped.map((d) => {
      const permit = d.source_permit === null ? '<span class="tag-ji" style="color:var(--steel);border-color:var(--steel-dim);">未知</span>'
        : (d.source_permit ? '<span class="tag-yi">许</span>' : '<span class="tag-ji">禁</span>');
      return "<tr><td>" + d.case + " 局</td><td>" + esc(d.stage) + "</td><td>" + esc(d.subject) +
        "</td><td>" + esc(d.action) + "</td><td>" + permit + "</td></tr>";
    }).join("");
    $("#tyScoped").innerHTML = '<table class="table"><thead><tr><th>局</th><th>阶段</th><th>主体</th>' +
      "<th>行动</th><th>原条</th></tr></thead><tbody>" + scoped + "</tbody></table>";

    const yf = TV2.yindun_fixed;
    $("#tyYinSwitch").innerHTML = yf.subsets.map((s) =>
      '<button data-s="' + esc(s) + '" class="' + (tyYinSubset === s ? "on" : "") + '">' +
      esc(s === "合计72" ? "合计 72" : (s === "主大+客大" ? "主大客大" : s)) + "</button>").join("");
    $$("#tyYinSwitch button").forEach((b) => b.addEventListener("click", () => {
      tyYinSubset = b.getAttribute("data-s");
      renderTaiyi();
    }));
    const yset = yf.by_mode[tyMode].subsets[tyYinSubset];
    $("#tyYinMeta").textContent = "统一口径：全体准确率按可判 N 计（弃判=未中） · 平衡准确率仅基于覆盖样本 · 可判 N " +
      yset.n + " · 多数类 " + pct(yset.majority) + "（" + yset.negatives + "/" + yset.n + " 全判无） · " +
      (tyMode === "any" ? "含委办" : "亲任");
    const yRows = ["A", "B", "C"].map((k) => ({
      name: k === "A" ? "A 旺相" : (k === "B" ? "B 专断" : "C 合成"),
      coverage: yset.models[k].coverage,
      accuracy: yset.models[k].accuracy,
      balanced: yset.models[k].balanced,
      abstain: yset.models[k].abstain
    }));
    $("#tyYindun").innerHTML = taiyiTable(yRows, yset.n, yset.majority);
    const yTotal = yf.by_mode[tyMode].subsets["合计72"];
    $("#tyYindunNote").textContent = "全体准确率按可判 " + yTotal.n +
      " 计（弃判=未中），平衡准确率仅基于覆盖样本（覆盖外不计）。E-TF02 已暂结：合计 A/B/C 全体 " +
      pct(yTotal.models.A.accuracy) + "/" + pct(yTotal.models.B.accuracy) + "/" +
      pct(yTotal.models.C.accuracy) + "，均不高于多数类 " + pct(yTotal.majority) +
      "；覆盖 " + yTotal.models.A.coverage + "/" + yTotal.models.B.coverage + "/" +
      yTotal.models.C.coverage + "。原 JSON 覆盖准确率 " +
      pct(yTotal.models.A.covered_accuracy) + "/" + pct(yTotal.models.B.covered_accuracy) + "/" +
      pct(yTotal.models.C.covered_accuracy) + " 保留，但不再作为整体优劣依据。";

    $("#tyNotes").innerHTML = "<h3>回看口径</h3>" +
      '<p class="fine">当前显示：' + esc(modeLabel) + "。A/C 覆盖 " + am.coverage + "/" + mm.n_scorable +
      "，B 覆盖 " + bm.coverage + "/" + mm.n_scorable + "；B 的覆盖落在 A 的可判范围内，C 不增加覆盖。</p>" +
      '<div class="notice">C 是在看过现有 64 例及评分定义后形成的机械合成；阳遁没有独立留出，阴遁初录虽已出现，仍待第二方盲录。38/43 不是留出表现，也不能据此说 A 可以解释原文矛盾。</div>' +
      '<div class="ph-note"><b>统一计分</b>：全体准确率按可判 N 计（弃判=未中），平衡准确率仅基于覆盖样本，覆盖率单列。C 全体 ' +
      pct(cm.accuracy) + " 对多数类 " + pct(mm.majority) + "；平衡 " + pct(cm.covered_balanced) +
      "；覆盖 " + cm.coverage + "/" + mm.n_scorable +
      "。多数类覆盖全样本，不能与部分覆盖模型直接等同。</div>" +
      '<div class="ph-note"><b>委办标签争议</b>：30客大、34主大、36客大等断语含“遣/自己不出”，B 判“无”；按 any（含委办）计错，按 self（本人亲出）计对。原报告保留两套口径，不用一种覆盖另一种。</div>' +
      '<div class="ph-note"><b>错误结构</b>：订正版区分囚气与居囚、施掩与受掩；含委办与亲任两套分母不可混算。</div>' +
      '<div class="ph-note"><b>已回算</b>：阳遁 any 口径 A 31 / B 26 / C 38；self 口径 A 36 / B 29 / C 43；两套 C 计数均由构建脚本断言。</div>' +
      '<div class="ph-note"><b>阴遁订正</b>：全体准确率 A 67.1%、B 34.3%、C 71.4%（any），均不高于多数类 75.7%；self 多数类 78.6%，A/C 67.1%/71.4%、B 35.7%。覆盖 A/C 62/70、B 25/70；平衡 A 77.8%/79.5%、B 95.8%/100%、C 81.2%/82.7%。A/B/C 已冻结，不再据样本调参。</div>' +
      '<div class="ph-note"><b>委办 main/alt</b>：main=遣/自己不出/不亲征+卒兵为之；alt 另加运谋/运筹/设策/按伏。any 两套相同；self alt 多数类 80.0%，C 全体 70.0%/平衡 81.4%。两套均保留，不用一种覆盖另一种。</div>' +
      '<div class="ph-note"><b>待验证</b>：72 项为单执行人转录（主大/客大重录、参将新录），非双盲；以第二方盲录为准。两类反例提示“关/迫”可并入阻断、“发+明许”可作限许可，留待 v0.3 评估。</div>' +
      '<div class="ph-note"><b>分项与单值</b>：42/51 局记录 8 项可判 + 1 项未知；每局只给一个二值最多复得 5 项。旧模型的错误可追到丢失的具体坐标。</div>' +
      '<div class="ph-note"><b>关联</b>：<a href="#node-R06">R06</a> · ' +
      '<a href="research/E-TF02_阴遁与六壬范围_20260616.md" target="_blank" rel="noopener">E-TF02 初录</a> · ' +
      '<a href="research/E-GT01完整复核.md" target="_blank" rel="noopener">E-GT01 完整复核</a> · ' +
      '<a href="codex-research/65-术数学候选理论v0.2.md" target="_blank" rel="noopener">v0.2 正文</a></div>';
  }

  function renderContinuations() {
    const C = CV2.continuations;
    const y = C.year_transition, s = C.shengfu, e = C.yindun_sensitivity;
    const items = [
      { k: "年际转移", v: y.kun.ring + "/" + y.kun.evaluated + " · " + y.xian.ring + "/" + y.xian.evaluated,
        s: y.note, href: y.href },
      { k: "胜复边界", v: s.fixed_best + "/" + s.cases,
        s: s.note, href: s.href },
      { k: "阴遁敏感性", v: "C " + e.correct + "/" + e.coverage, s: e.note, href: e.href }
    ];
    $("#v2Cont").innerHTML = items.map((x) =>
      '<div class="cont-item"><div class="k">' + esc(x.k) + '</div><div class="v">' + esc(x.v) +
      '</div><div class="s">' + esc(x.s) + ' <a href="' + esc(x.href) + '">原文 →</a></div></div>').join("");
  }

  function initCandidateV02() {
    $$("#candVer button").forEach((b) => b.addEventListener("click", () => {
      const ver = b.getAttribute("data-ver");
      $$("#candVer button").forEach((x) => x.classList.toggle("on", x === b));
      $("#candV02").classList.toggle("on", ver === "v02");
      $("#candV01").classList.toggle("on", ver === "v01");
    }));
    $$("#candV2Tabs button").forEach((b) => b.addEventListener("click", () => {
      $$("#candV2Tabs button").forEach((x) => x.classList.toggle("on", x === b));
      $$("#candV02 .panel").forEach((p) => p.classList.toggle("on",
        p.id === "v2panel-" + b.getAttribute("data-v2panel")));
    }));
    $("#xD").addEventListener("change", function () { xd = this.checked ? 1 : 0; renderXieji(); });
    renderContinuations();
    renderXieji();
    renderLiuren();
    renderTaiyi();
  }

  function initCandidate() {
    $("#candidate").addEventListener("click", (e) => {
      const a = e.target.closest("a[href^='#node-']");
      if (!a) return;
      e.preventDefault();
      const id = a.getAttribute("href").slice(6);
      const n = nodeById(id);
      if (n) {
        selectNode(n.type, id);
        $("#graph").scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
    $$("#candTabs button").forEach((b) => b.addEventListener("click", () => {
      $$("#candTabs button").forEach((x) => x.classList.toggle("on", x === b));
      $$("#panel-msg, #cpanel-phase, #cpanel-reduce, #cpanel-scope, #cpanel-loop, #cpanel-recover").forEach((p) => {
        if (p.id.indexOf("cpanel-") === 0) p.classList.toggle("on", p.id === "cpanel-" + b.getAttribute("data-cpanel"));
      });
    }));
    setupPhase();
    $("#redN").addEventListener("input", function () { redN = Number(this.value); redSel = null; renderReduce(); });
    renderReduce();
    setupScope();
    $("#loopA").addEventListener("input", function () { loopA = Number(this.value); renderLoop(); });
    $("#loopR").addEventListener("input", function () { loopR = Number(this.value); renderLoop(); });
    $("#loopE").addEventListener("input", function () { loopE = Number(this.value); renderLoop(); });
    $("#loopRef").addEventListener("change", function () { loopShowRef = this.checked; renderLoop(); });
    renderLoop();
    $("#recH").addEventListener("input", function () { recH = Number(this.value); renderRecover(); });
    renderRecover();
    initCandidateV02();
  }

  function renderAudit() {
    const a = D.audit;
    const rows = a.sources.map((s) =>
      "<tr><td>" + esc(s.role) + '<div class="fine mono">' + esc(s.path) + "</div></td>" +
      "<td>" + esc(s.version) + '<div class="fine">' + esc(s.date) + "</div></td>" +
      "<td>" + esc(s.counts) + "</td><td>" + esc(s.used) + "</td>" +
      '<td class="mono">' + esc(s.sha) + "</td></tr>").join("");
    const missing = a.missing.length
      ? '<div class="notice">缺失本地引用：' + a.missing.map((m) =>
        esc(m.href) + "（" + esc(m.label) + "）").join("；") + "</div>"
      : '<div class="notice jade">本地引用全部存在；外部链接未逐条抓取，仅保留仓库记录。</div>';
    const navOk = Object.keys(a.nav).filter((k) => a.nav[k]).length;
    const git = a.git || {};
    $("#auditPanel").innerHTML = "<summary>版本与数据审计 · 本地引用 " +
      (a.local_refs - a.missing.length) + "/" + a.local_refs + " · 外部 " + a.external_refs +
      " · 导航 " + navOk + "/3 · Git " + esc(git.head || "—") +
      (git.dirty ? "（未提交 " + git.dirty_files + "）" : "（干净）") +
      " · 构建 " + esc(a.built_at) + "</summary>" +
      '<div class="appendix-body">' +
      '<div class="table-wrap"><table class="table"><thead><tr><th>文件 / 角色</th><th>版本</th><th>计数</th><th>用途</th><th>sha256</th></tr></thead><tbody>' +
      rows + "</tbody></table></div>" + missing +
      '<p class="fine" style="margin-top:8px;">导航检查：数据视图 ' + (a.nav.index ? "✓" : "✗") +
      " · 六十甲子圆盘 " + (a.nav.dial ? "✓" : "✗") +
      " · 研究工作台 " + (a.nav.research ? "✓" : "✗") + "。</p>" +
      '<p class="fine" style="margin-top:8px;">正式统计 ' + a.formal_vs_master.formal.n +
      " / A级 " + a.formal_vs_master.formal.a + "；当前正本 " +
      a.formal_vs_master.master.total + " / 扩展 " + a.formal_vs_master.master.eligible +
      " / 已核验 " + a.formal_vs_master.master.verified +
      "。两者生成时点不同，本页分别保存、并列展示，不重跑、不合并分母。</p>" +
      '<p class="fine">Git 追溯：HEAD <span class="mono">' + esc(git.head || "—") +
      "</span> · 分支 " + esc(git.branch || "—") + " · 提交 " + esc(git.commit_date || "—") +
      " · 工作区 " + (git.dirty ? "有 " + git.dirty_files + " 项未提交改动" : "干净") +
      "。页面内嵌 JSON 与下方文件 sha256 可用于复现构建。</p>" +
      '<p class="fine">候选理论复算核对：v0.1 投影 ' + a.candidate_checked.projections +
      " 组 · 消息归约 · 开环闭环 · 持续恢复；v0.2 协纪 " + a.candidate_v02_checked.xieji_rows +
      " 行 · 六壬 " + a.candidate_v02_checked.liuren_cases + " 例（简化 " +
      a.candidate_v02_checked.liuren_simplified + "/21，六十日遍历 " +
      a.candidate_v02_checked.liuren_days + " 日）· 太乙 C " +
      a.candidate_v02_checked.taiyi_any_c + "/" + a.candidate_v02_checked.taiyi_self_c +
      " · 分项 " + a.candidate_v02_checked.taiyi_scoped + " 项 · 阴遁 " +
      a.candidate_v02_checked.taiyi_yindun_72 + " 项（单人转录）· 阳遁多数类 " +
      (a.candidate_v02_checked.taiyi_majority_any * 100).toFixed(1) + "% / " +
      (a.candidate_v02_checked.taiyi_majority_self * 100).toFixed(1) +
      "%，均通过构建期断言。</p>" +
      '<p class="fine">构建期断言：' + D.rules.length + " 规则 · " + D.cases.length + " 案例 · " +
      D.math.length + " 抽象 · " + D.hypotheses.length + " 假说 · " +
      D.deduction.gua_rows.length + " 卦 · " + D.deduction.yunqi.rows.length +
      " 运气年 · 事件入口 " + D.event_entry.total_indexed + "/" + D.event_entry.event_total +
      "（" + esc(D.event_entry.criteria) + "）· 本地引用 " +
      (a.local_refs - a.missing.length) + "/" + a.local_refs + "。</p>" +
      '<p class="fine">假说卡片：知识库 ' +
      D.hypotheses.filter((h) => h.group === "kb").length + " + 研究检验 " +
      D.hypotheses.filter((h) => h.group === "research").length + " = " +
      D.hypotheses.length + "。</p></div>";
    const jump = document.getElementById("auditJump");
    if (jump) jump.addEventListener("click", (e) => {
      e.preventDefault();
      const d = document.getElementById("auditPanel");
      d.open = true;
      d.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  function renderEzx() {
    const z = D.ezx, z1 = z.z1, z2 = z.z2;
    const num = (x, d) => fmt(x, d).replace("-", "−");
    const auditDeltaText = fmt(z2.audit_delta, 5);
    const status = [
      { cls: "unsupported", k: "未获支持", p: "E-ZX01 在正确前态分层下仍无迁移增益；E-ZX02 已撤回“证伪”，改判样本不足 / 不可判。" },
      { cls: "sample", k: "样本不足", p: "E-ZX02 注册触发下 Δ≈+" + auditDeltaText + "（约 5×10⁻⁵）、自由重置系数 " + num(z2.audit_unconstrained, 3) + "；101 路径仅 11 个地区年 / 10 年，等效性不可判。" },
      { cls: "spec", k: "规格偏差", p: "E-ZX02 首轮仅触发 011、最近中心分区、逐年块、合并前态；修正后负结果撤回。E-ZX01 首轮亦未按前态分层。" },
      { cls: "formal", k: "形式推导成立", p: "幅相约束与七格饱和对比可复算；约束的形式关系成立，但预测优劣在分层复核中不稳定。只证明模型内关系，不证明历史效应。" }
    ];
    const card1 =
      '<article class="ezx-card">' +
      '<div class="ezx-id">E-ZX01 · 10×12 短层耦合 → 战事续存</div>' +
      '<h4>短层耦合未留下可迁移的转移增益</h4>' +
      '<div class="ezx-badges"><span class="ezx-badge unsupported">未获支持</span><span class="ezx-badge formal">形式成立</span><span class="ezx-badge spec">规格偏差</span></div>' +
      '<p class="ezx-conclusion">在正确前态分层下，干支谐波及其单项乘积仍未超过“近期战事 + 长期密度”基线；方向维持，不写作已证伪。</p>' +
      '<ul class="ezx-evidence">' +
      '<li><b>首轮留出</b>：B0 ' + num(z1.b0, 4) + ' / PRODUCT ' + num(z1.product, 4) + ' / ADD ' + num(z1.add, 4) + '；配对差分区间均跨零。</li>' +
      '<li><b>原口径复核</b>：prev=1（' + z1.audit_holdout_n + ' 地区年）PRODUCT ' + num(z1.audit_product, 4) + ' vs B0 ' + num(z1.audit_b0, 4) + '；prev=0（968 地区年）B0 ' + num(z1.audit_b0_prev0, 4) + ' 最优；prev=1 的 ' + z1.audit_blocks_total + ' 块中仅 ' + z1.audit_blocks_improved + ' 块改善。</li>' +
      '<li><b>形式</b>：乘积约束参数更少；首轮 ' + num(z1.product, 4) + ' vs 自由 ' + num(z1.free, 4) + '，分层复核 prev=1 ' + num(z1.audit_product, 4) + ' vs ' + num(z1.audit_free, 4) + '、prev=0 ' + num(z1.audit_product_prev0, 4) + ' vs ' + num(z1.audit_free_prev0, 4) + '，互有胜负，均未超过基线。</li>' +
      '<li><b>保持未知</b>：政权岁龄、史源阶段未独立编码，同年条件似然未评分；这些项不补设结论。</li>' +
      '</ul>' +
      '<div class="ezx-links"><a href="research/E-ZX01_result_20260616.md" target="_blank" rel="noopener">首轮结果</a><a href="codex-research/E-ZX两题口径审计.json" target="_blank" rel="noopener">规格复核</a><a href="research/E-ZX_审计吸收与结论修正_20260616.md" target="_blank" rel="noopener">结论修正</a><a href="codex-research/65-术数学候选理论v0.2.md" target="_blank" rel="noopener">v0.2 正文</a></div>' +
      '</article>';
    const card2 =
      '<article class="ezx-card">' +
      '<div class="ezx-id">E-ZX02 · 连续干旱压力 → 次年交战</div>' +
      '<h4>连续压力项不可判：样本不足，方向混杂</h4>' +
      '<div class="ezx-badges"><span class="ezx-badge sample">样本不足</span><span class="ezx-badge spec">规格偏差</span></div>' +
      '<p class="ezx-conclusion">注册触发（011∧111）下，加入连续中断项后的留出损失几乎不变（Δ≈+' + auditDeltaText + '，约 5×10⁻⁵），自由重置系数 ' + num(z2.audit_unconstrained, 3) + '；当前样本量不足以确认或证伪连续压力额外效应。</p>' +
      '<ul class="ezx-evidence">' +
      '<li><b>注册触发</b>：independent ' + num(z2.audit_ind, 5) + ' / reset 011∧111 ' + num(z2.audit_reset, 5) + '（Δ≈+' + auditDeltaText + '）；自由重置系数 ' + num(z2.audit_unconstrained, 3) + '≈0。</li>' +
      '<li><b>校准对比</b>：I_c ' + num(z2.audit_ic, 3) + '、I_g +' + fmt(z2.audit_ig, 3) + '、older +' + fmt(z2.audit_older, 3) + '、triple +' + fmt(z2.audit_triple, 3) + '；方向混杂、不确定度大 → 不可判。</li>' +
      '<li><b>首轮实现（结论已撤回）</b>：Δ +' + fmt(z2.delta, 5) + '，95%CI [+' + fmt(z2.delta_ci[0], 5) + ', +' + fmt(z2.delta_ci[1], 5) + ']；但仅触发 011、最近中心分区、逐年块、合并前态，不能作为规格正确结果。</li>' +
      '<li><b>样本</b>：101 路径仅 ' + z2.n_101 + ' 个地区年（' + z2.years_101 + ' 个年份）；理想二项 95% 半宽下界约 ' + fmt(z2.half_width, 2) + '，远大于原近零阈值 ' + fmt(z2.near_zero, 3) + ' → 等效性不可判。</li>' +
      '<li><b>对照</b>：连续 PDSI ' + num(z2.audit_cont, 5) + ' 略优于独立滞后 ' + num(z2.audit_ind, 5) + '，但块间变异同量级；保留为主要对照，不足以确认机制。</li>' +
      '</ul>' +
      '<div class="ezx-links"><a href="research/E-ZX02_result_20260616.md" target="_blank" rel="noopener">首轮结果</a><a href="codex-research/E-ZX两题口径审计.json" target="_blank" rel="noopener">规格复核</a><a href="research/E-ZX_审计吸收与结论修正_20260616.md" target="_blank" rel="noopener">结论修正</a><a href="codex-research/E-ZX02-MADA2010输入.json" target="_blank" rel="noopener">气候输入</a><a href="research/研究状态总表_20260616.md" target="_blank" rel="noopener">状态总表</a></div>' +
      '</article>';
    $("#ezxBlock").innerHTML =
      '<p class="ezx-lead">先看结论：E-ZX01 在正确分层下仍未获支持；E-ZX02 从首轮“显著变差”撤回为“样本不足、不可判”；首轮实现存在规格偏差；形式约束/对比可复算，但不等于历史效应成立。</p>' +
      '<div class="ezx-status">' + status.map((s) =>
        '<div class="ezx-s ' + s.cls + '"><div class="k">' + s.k + '</div><p>' + s.p + '</p></div>').join("") + '</div>' +
      '<div class="ezx-grid">' + card1 + card2 + '</div>' +
      '<div class="notice-block ezx-note"><b>共同边界：</b>两题验证窗均为 ' + z.window +
      '，重叠，不能计作两次独立复制；Codex 复核是已见首轮结果后的规格敏感性，不是独立留出。' +
      'E-ZX02 的“不可判”不写作“无效应”或“已证伪”；未登记项保持未知。</div>';
  }

  function renderEmpirical() {
    const f = D.stats.formal;
    const all = f.cohorts[0];
    $("#empStatStrip").innerHTML = [
      ["正本记录", D.meta.counts.total, "v" + D.meta.version + " · " + D.meta.generated_at],
      ["有年干支", f.n_events_effective, "窗口 " + f.window[0] + "—" + f.window[1]],
      ["六十甲子全局 p", all.p, "χ²=" + all.chi2 + " · 块长 60"],
      ["队列族 q<0.05", "0", "5 个队列 · BH 校正"]
    ].map((r) =>
      '<div class="stat"><div class="k">' + esc(r[0]) + '</div><div class="v">' + esc(r[1]) +
      '</div><div class="n">' + esc(r[2]) + "</div></div>").join("");

    $("#cohortTable").innerHTML = '<table class="table"><thead><tr><th>队列</th><th class="num">有效 n</th>' +
      '<th class="num">χ²</th><th class="num">p (60)</th><th class="num">q</th>' +
      '<th class="num">丙午丁未 RR [95% CI]</th><th class="num">焦点 p</th></tr></thead><tbody>' +
      f.cohorts.map((c) =>
        "<tr><td>" + esc(c.label) + '<span class="fine"> · ' + esc(c.key) + "</span></td>" +
        '<td class="num">' + c.n + '</td><td class="num">' + fmt(c.chi2, 2) + "</td>" +
        '<td class="num">' + fmtP(c.p) + '</td><td class="num">' + fmtP(c.q) + "</td>" +
        '<td class="num">' + fmt(c.focal_ratio, 2) + " [" + fmt(c.focal_ci[0], 2) + ", " + fmt(c.focal_ci[1], 2) + "]</td>" +
        '<td class="num">' + fmtP(c.focal_p) + "</td></tr>").join("") + "</tbody></table>";

    $("#versionNote").textContent = "正式统计 " + f.version + "（" + f.n_events_total +
      " 条，有效 " + f.n_events_effective + "）与当前正本 v" + D.meta.version + "（" +
      D.meta.counts.total + " 条，已核验 " + D.meta.counts.stats_verified +
      "）生成时点不同；本页并列标注，不合并分母、不重算。";

    renderEzx();
    renderForest();
    renderHypotheses();
    renderStatsExtra();
    renderCasebook();
  }

  function renderForest() {
    const rows = D.stats.formal.forest;
    const W = 900, rowH = 34, top = 44, left = 260, right = 700;
    const H = top + rows.length * rowH + 26;
    const x = (v) => left + (v / 3) * (right - left);
    let s = '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="焦点率比森林图">';
    [0, 0.5, 1, 1.5, 2, 2.5, 3].forEach((v) => {
      s += '<line x1="' + x(v) + '" y1="' + (top - 12) + '" x2="' + x(v) + '" y2="' + (H - 20) +
        '" stroke="' + (v === 1 ? "#6e5b3b" : "#242b37") + '" stroke-width="' + (v === 1 ? 1.2 : 0.7) +
        '" stroke-dasharray="' + (v === 1 ? "4 4" : "0") + '"></line>';
      s += '<text x="' + x(v) + '" y="' + (H - 6) + '" text-anchor="middle" fill="#6f7887" font-size="9">' + v + "</text>";
    });
    rows.forEach((r, i) => {
      const yy = top + i * rowH;
      const crosses = (r.lo <= 1 && r.hi >= 1);
      const color = crosses ? "#7f94ad" : "#c9a96e";
      s += '<text x="0" y="' + (yy + 4) + '" fill="#bdb7a9" font-size="11">' + esc(r.label) + "</text>";
      s += '<line x1="' + x(r.lo) + '" y1="' + (yy - 1) + '" x2="' + x(r.hi) + '" y2="' + (yy - 1) +
        '" stroke="' + color + '" stroke-width="1.5"></line>';
      s += '<line x1="' + x(r.lo) + '" y1="' + (yy - 5) + '" x2="' + x(r.lo) + '" y2="' + (yy + 3) +
        '" stroke="' + color + '" stroke-width="1"></line>';
      s += '<line x1="' + x(r.hi) + '" y1="' + (yy - 5) + '" x2="' + x(r.hi) + '" y2="' + (yy + 3) +
        '" stroke="' + color + '" stroke-width="1"></line>';
      s += '<circle cx="' + x(r.est) + '" cy="' + (yy - 1) + '" r="3.4" fill="' + color + '">' +
        "<title>" + esc(r.label + " · RR " + r.est + " [" + r.lo + ", " + r.hi + "] · " + r.note) + "</title></circle>";
      s += '<text x="' + (right + 6) + '" y="' + (yy + 4) + '" fill="#8f8878" font-size="9.5">' +
        fmt(r.est, 2) + " [" + fmt(r.lo, 2) + ", " + fmt(r.hi, 2) + "]</text>";
    });
    s += '<text x="0" y="20" fill="#6f7887" font-size="10" letter-spacing="1">率比（RR）· 95% 区间 · 竖线 = 1</text>';
    s += "</svg>";
    $("#forest").innerHTML = s +
      '<div class="forest-legend"><span><i style="background:#7f94ad;"></i>区间含 1（未确立）</span>' +
      '<span><i style="background:#c9a96e;"></i>区间不含 1（仍属探索性，需独立复现）</span></div>';
  }

  let hypKindFilter = "all";
  let hypStatusFilter = "all";

  function renderHypotheses() {
    const kinds = [];
    D.hypotheses.forEach((h) => { if (kinds.indexOf(h.kind) < 0) kinds.push(h.kind); });
    const statuses = [];
    D.hypotheses.forEach((h) => { if (statuses.indexOf(h.status_tag) < 0) statuses.push(h.status_tag); });
    let toolbar = '<button class="chip' + (hypKindFilter === "all" ? " on" : "") + '" data-kind="all">全部类型</button>';
    toolbar += kinds.map((k) => '<button class="chip' + (hypKindFilter === k ? " on" : "") + '" data-kind="' + esc(k) + '">' + esc(k) + "</button>").join("");
    toolbar += '<span class="sep">|</span>';
    toolbar += '<button class="chip' + (hypStatusFilter === "all" ? " on" : "") + '" data-status="all">全部状态</button>';
    toolbar += statuses.map((s) => '<button class="chip' + (hypStatusFilter === s ? " on" : "") + '" data-status="' + s + '">' + (STATUS_LABEL[s] || s) + "</button>").join("");
    $("#hypFilters").innerHTML = toolbar;
    $$("#hypFilters .chip").forEach((b) => b.addEventListener("click", () => {
      if (b.hasAttribute("data-kind")) hypKindFilter = b.getAttribute("data-kind");
      if (b.hasAttribute("data-status")) hypStatusFilter = b.getAttribute("data-status");
      renderHypotheses();
    }));

    const filtered = D.hypotheses.filter((h) =>
      (hypKindFilter === "all" || h.kind === hypKindFilter) &&
      (hypStatusFilter === "all" || h.status_tag === hypStatusFilter));
    const groups = [
      { title: "已执行 / 已登记检验", note: "有样本、效应或明确的不可检验结论", items: filtered.filter((h) => h.executed) },
      { title: "待执行命题", note: "协议与反证条件已冻结，尚无独立结果", items: filtered.filter((h) => !h.executed) }
    ];
    $("#hypGroups").innerHTML = groups.map((g) =>
      '<div class="hyp-group"><div class="hyp-group-title"><h3>' + esc(g.title) + "</h3><span>" +
      esc(g.note) + " · " + g.items.length + " 项</span></div>" +
      (g.items.length ? '<div class="hyp-grid">' + g.items.map(hypCard).join("") + "</div>" :
        '<p class="fine">当前筛选下无条目。</p>') + "</div>").join("");
  }

  function hypCard(h) {
    const metrics = (h.metrics || []).map((m) =>
      '<div class="hm"><div class="k">' + esc(m.label) + '</div><div class="v">' + esc(fmtVal(m.value)) +
      '</div><div class="n">' + esc(m.note || "") + "</div></div>").join("");
    const bars = (h.bars || []).map((b) => {
      const scale = b.scale || 1;
      const w = Math.max(0, Math.min(100, Math.abs(b.value) / scale * 100));
      const base = (b.baseline == null) ? "" : '<span class="bar-base" style="left:' +
        Math.max(0, Math.min(100, b.baseline / scale * 100)) + '%"></span>';
      const val = b.unit === "pp" ? (b.value * 100).toFixed(2) + "pp" : (b.value * 100).toFixed(1) + "%";
      return '<div class="bar-row"><span class="bar-label">' + esc(b.label) + '</span>' +
        '<span class="bar-track">' + base + '<span class="bar-fill" style="width:' + w + '%"></span></span>' +
        '<span class="bar-val">' + val + "</span></div>" +
        (b.note ? '<div class="fine" style="margin:-2px 0 4px 146px;">' + esc(b.note) + "</div>" : "");
    }).join("");
    const coverage = (h.coverage || []).map((c) => {
      const w = c.total ? Math.min(100, c.hit / c.total * 100) : 0;
      return '<div class="coverage-row"><span class="bar-label">' + esc(c.label) + '</span>' +
        '<span class="coverage-track"><span class="coverage-fill" style="display:block;width:' + w + '%"></span></span>' +
        '<span class="coverage-val">' + c.hit + "/" + c.total + "</span></div>";
    }).join("");
    const effects = (h.effects || []).map((e) => {
      let val;
      if (e.lo == null || e.hi == null) {
        val = (e.unit === "RR" ? "RR ≈ " : "") + fmt(e.est, 2) + (e.n != null ? " · n=" + e.n : "");
      } else {
        val = (e.unit === "RR" ? "RR " : "") + fmt(e.est, 2) + " · 95% CI [" + fmt(e.lo, 2) + ", " + fmt(e.hi, 2) + "]" +
          (e.n != null ? " · n=" + e.n : "");
      }
      return '<div class="effect-row"><span class="lab">' + esc(e.label) + '</span><span class="val">' +
        esc(val) + '</span><span class="note">' + (e.p != null ? "P=" + fmtP(e.p) + " " : "") + esc(e.note || "") + "</span></div>";
    }).join("");
    const counters = (h.counterexamples || []).length ?
      "<h4>反例 / 反证</h4><ul>" + h.counterexamples.map((x) => "<li>" + esc(x) + "</li>").join("") + "</ul>" : "";
    const limits = (h.limitations || []).length ?
      "<h4>适用条件与局限</h4><ul>" + h.limitations.filter(Boolean).map((x) => "<li>" + esc(x) + "</li>").join("") + "</ul>" : "";
    const power = (h.power || []).length ?
      "<h4>功效（10pp 效应，SD≈0.49）</h4><table class=\"power-table\">" +
      '<tr><td>组数</td>' + h.power.map((p) => "<td>" + p.n + "</td>").join("") + "</tr>" +
      '<tr><td>功效</td>' + h.power.map((p) => "<td>" + p.power.toFixed(2) + "</td>").join("") + "</tr></table>" : "";
    return '<article class="hyp-card' + (h.executed ? "" : " compact") + '" id="' + esc(h.anchor) + '" data-kind="' + esc(h.kind) +
      '" data-status="' + esc(h.status_tag) + '">' +
      '<div class="hyp-top"><span class="hyp-id">' + esc(h.id) + '</span>' +
      '<span class="hyp-kind">' + esc(h.kind) + '</span>' +
      ((h.counterexamples || []).length ? '<span class="hyp-kind" style="color:var(--bronze);border-color:var(--bronze-dim);">反例 ' + h.counterexamples.length + "</span>" : "") +
      '<span class="status st-' + esc(h.status_tag) + '">' + esc(STATUS_LABEL[h.status_tag] || h.status_tag) + "</span></div>" +
      "<h3>" + esc(h.title) + "</h3>" +
      '<p class="hyp-prop">' + esc(h.proposition) + "</p>" +
      '<p class="hyp-status">' + esc(h.status) + "</p>" +
      (h.note ? '<p class="fine">' + esc(h.note) + "</p>" : "") +
      '<div class="hyp-metrics">' + metrics + "</div>" +
      (bars ? '<div style="margin-top:12px;">' + bars + "</div>" : "") +
      (coverage ? '<div style="margin-top:10px;">' + coverage + "</div>" : "") +
      (effects ? '<div style="margin-top:10px;">' + effects + "</div>" : "") +
      '<details class="hyp-details"><summary>反例、适用条件与原始资料</summary>' +
      counters + limits + power + '<h4>原始资料</h4>' + refLinks(h.refs) + "</details></article>";
  }

  function renderStatsExtra() {
    const f = D.stats.formal;
    const famRows = f.families.map((x) =>
      "<tr><td>" + esc(x.key) + '<div class="fine">' + esc(trunc(x.desc, 42)) + "</div></td>" +
      '<td class="num">' + (x.m == null ? "—" : x.m) + '</td><td class="num">' + (x.nq == null ? "—" : x.nq) + "</td></tr>").join("");
    const simRows = f.simulations.map((x) =>
      "<tr><td>" + esc(x.label) + '</td><td class="num">' + pct(x["60"]) + '</td><td class="num">' +
      pct(x["120"]) + '</td><td class="num">' + pct(x["180"]) + "</td></tr>").join("");
    const strataRows = f.strata.map((x) =>
      "<tr><td>" + esc(x.group) + '</td><td>' + esc(x.period) + '</td><td class="num">' + x.n +
      '</td><td class="num">' + fmtP(x.global_p) + '</td><td class="num">' + fmt(x.focal_ratio, 2) +
      " [" + fmt(x.focal_ci[0], 2) + ", " + fmt(x.focal_ci[1], 2) + ']</td><td class="num">' +
      fmtP(x.focal_p) + '</td><td class="num">' + fmtP(x.focal_q) + "</td></tr>").join("");
    $("#statsExtra").innerHTML =
      '<div class="panel-box"><h4>检验族与 BH-FDR</h4><div class="table-wrap"><table class="table"><thead><tr><th>族</th><th class="num">m</th><th class="num">q&lt;0.05</th></tr></thead><tbody>' +
      famRows + '</tbody></table></div><p class="fine" style="margin-top:8px;">各族分别校正，不互相套用 q 值。六十甲子逐格族使用渐近泊松近似，稀疏小组（天灾 n=36、A级人祸）的单格结果不稳定，不作为结论。</p></div>' +
      '<div class="panel-box"><h4>模拟校准：拒绝率</h4><div class="table-wrap"><table class="table"><thead><tr><th>场景</th><th class="num">60</th><th class="num">120</th><th class="num">180</th></tr></thead><tbody>' +
      simRows + '</tbody></table></div><p class="fine" style="margin-top:8px;">无关联场景应接近 α=0.05；弱关联（×1.5）功效仅 7.5–12.5%。强关联场景功效高，说明检验对强信号有效、对稀疏弱信号有限。</p></div>' +
      '<div style="grid-column:1 / -1;"><details class="hyp-details"><summary>展开 12 个分层（历史时期 × 事件类别）</summary><div class="table-wrap" style="margin-top:8px;"><table class="table"><thead><tr><th>组</th><th>时期</th><th class="num">n</th><th class="num">全局 p</th><th class="num">丙午丁未 RR [CI]</th><th class="num">焦点 p</th><th class="num">焦点 q</th></tr></thead><tbody>' +
      strataRows + "</tbody></table></div></details></div>";
  }

  function renderCasebook() {
    const cb = D.stats.casebook;
    const st = cb["统计_去重"];
    const survey = D.stats.survey;
    const early = st["古代事前预判"];
    const later = st["古代事后解释"];
    const modern = st["现代回溯推演"];
    const behavior = st["行为效应"];
    let rows = (cb["案例"] || []).map((c) =>
      "<tr><td class=\"mono\">" + esc(c.id) + "</td><td>" + esc(c["类别"]) + "</td><td>" +
      esc(trunc(c["对象"], 26)) + "</td><td>" + esc(c["分类"]) + '</td><td class="num">' +
      esc(c["证据"]) + "</td></tr>").join("");
    $("#casebook").innerHTML =
      '<div class="case-grid">' +
      '<div class="case-cell"><div class="k">古代事前预判</div><div class="v">' + early["应验"] + " / " + early["事件群"] +
      '</div><div class="s">事件群；独立事前文书 ' + early["独立事前文书"] + "</div></div>" +
      '<div class="case-cell"><div class="k">古代事后解释</div><div class="v">' + later["条"] +
      '</div><div class="s">条；全部无法验证</div></div>' +
      '<div class="case-cell"><div class="k">现代回溯推演</div><div class="v">' + modern["应验"] + " 应验 / " + modern["落空"] +
      ' 落空</div><div class="s">争议 ' + modern["争议"] + " · 无法验证 " + modern["无法验证"] + "</div></div>" +
      '<div class="case-cell"><div class="k">行为效应</div><div class="v">' + behavior["条"] +
      '</div><div class="s">条；核行为，不核预测</div></div></div>' +
      '<div class="two-col"><div class="panel-box"><h4>先秦至晋 35 例对照</h4><div class="table-wrap"><table class="table"><tbody>' +
      "<tr><td>纯术数应验</td><td class=\"num\">" + survey["纯术数应验"][0] + " / " + survey["纯术数应验"][1] + "</td></tr>" +
      "<tr><td>现实 + 综合应验</td><td class=\"num\">" + survey["现实综合应验"][0] + " / " + survey["现实综合应验"][1] + "</td></tr>" +
      "<tr><td>Fisher p</td><td class=\"num\">" + survey["Fisher_p"] + "</td></tr>" +
      "<tr><td>术数独立增量 = 是</td><td class=\"num\">" + (survey["应验且术数独立增量"] || []).length + "</td></tr>" +
      "<tr><td>增量 否 / 不可判 / 争议</td><td class=\"num\">" + survey["术数增量"]["否"] + " / " +
      survey["术数增量"]["不可判"] + " / " + survey["术数增量"]["争议"] + "</td></tr>" +
      '</tbody></table></div><p class="fine" style="margin-top:8px;">不同事件应验率比较不能证明术数增量；分类与判定为主观编码，非独立测量。</p></div>' +
      '<div class="panel-box"><h4>文书类型</h4><ul class="src-list">' +
      Object.keys(cb["文书类型定义"] || {}).map((k) => "<li><b>" + esc(k) + "</b>：" + esc(cb["文书类型定义"][k]) + "</li>").join("") +
      '</ul><p class="fine" style="margin-top:8px;">本簿“独立事前文书”为 0；史书编次的事前发言不能当作当时独立原件。</p></div></div>' +
      '<details class="hyp-details" style="margin-top:14px;"><summary>展开 ' + (cb["案例"] || []).length + ' 条案例明细</summary>' +
      '<div class="table-wrap" style="margin-top:8px;"><table class="table"><thead><tr><th>编号</th><th>类别</th><th>对象</th><th>分类</th><th class="num">证据</th></tr></thead><tbody>' +
      rows + "</tbody></table></div></details>";
  }

  /* ------------------------------------------------------------------ */
  /* 研究局限                                                           */
  /* ------------------------------------------------------------------ */
  const formalForLimits = D.stats.formal;
  const verifiedCohort = formalForLimits.cohorts.find((c) => c.key === "VERIFIED");
  const LIMITS = [
    ["记录率 ≠ 发生率", "主库统计的是“本库收录的事件记录率”，受史料留存、编纂取舍与近现代记录膨胀影响；不能把记录多寡直接读成历史发生频率。"],
    ["样本量与功效", "天灾 n=36、人祸 n=96，单格期望低；弱关联模拟功效仅 7.5–12.5%。不显著不能反推无关联，强结论需要更大独立样本。"],
    ["统计报告与正本版本差", "正式统计报告生成于 2026-06-16（全部 " + formalForLimits.n_events_effective + "；A 级已核验 " + (verifiedCohort ? verifiedCohort.n : "—") + "），当前正本 v" + D.meta.version + " 的扩展探索 / 已核验为 " + D.meta.counts.stats_eligible + " / " + D.meta.counts.stats_verified + "。本页并列标注，不合并分母，也不以旧报告替代正本口径。"],
    ["多重比较与族选择", "本版按检验族分别 BH 校正，但“族如何划分”仍是研究者自由度；单格名义 p 值不能直接作为结论。"],
    ["史书编次的事前发言", "所有“事前”案例均为史书重编，成文晚于事件，天然受已知结果筛选；独立事前文书为 0。可见的是行为，不可见的是预测。"],
    ["纪年精度与历法口径", "年精度事件不能排除年内日期与干支月的混淆；1582 年前来源历法、建子/建寅岁界、立春年与公历年三种口径须先声明再比较。"],
    ["简化模型与一档冻结", "E-TY03 的 can_act 仅用大将，未纳掩、迫、提挟与三门具；E-HJ02 的年卦推导依赖圆图值序与剔除四正。结论只适用于该冻结口径，不外推到完整体系。"],
    ["行为可核、预测不可核", "灾异进言、择日、迁都、撤军等行为有史可核；具体继嗣、胜负、雨量等预测后果多不可核。两类结果必须分账。"],
    ["盲评层仍是机器草案", "当前盲评层为样例（7 条），完整 1003 条尚待人工复核；不能用于干支推断，也不替代原始评分与个人评分层。"],
    ["数学反例不外推", "M01–M06 的反例只在明示假定下成立；输入可为假设，结论不转作历史或自然的实测，也不用于估计现实参数。"]
  ];

  function renderLimits() {
    $("#limitsList").innerHTML = LIMITS.map((x) =>
      "<article><h4>" + esc(x[0]) + "</h4><p>" + esc(x[1]) + "</p></article>").join("");
  }

  /* ------------------------------------------------------------------ */
  /* 子页签与滚动定位                                                   */
  /* ------------------------------------------------------------------ */
  function initTabs() {
    $$("#dedTabs button").forEach((b) => b.addEventListener("click", () => {
      $$("#dedTabs button").forEach((x) => x.classList.toggle("on", x === b));
      $$("#deduction .panel").forEach((p) => p.classList.toggle("on",
        p.id === "panel-" + b.getAttribute("data-panel")));
    }));

    const links = $$("#tabs a");
    const groups = [
      { href: "#learn", secs: ["learn", "graph"] },
      { href: "#deduction", secs: ["deduction", "candidate"] },
      { href: "#empirical", secs: ["empirical", "limits"] }
    ];
    let raf = 0;
    const update = () => {
      const y = window.scrollY + window.innerHeight * 0.28;
      let idx = 0;
      groups.forEach((g, i) => {
        g.secs.forEach((id) => {
          const s = document.getElementById(id);
          if (s && s.getBoundingClientRect().top + window.scrollY <= y) idx = i;
        });
      });
      links.forEach((a, i) => a.classList.toggle("on", i === idx));
    };
    const onScroll = () => {
      if (raf) return;
      raf = requestAnimationFrame(() => { raf = 0; update(); });
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    update();
  }

  /* ------------------------------------------------------------------ */
  /* 启动                                                               */
  /* ------------------------------------------------------------------ */
  renderHero();
  renderLearn();
  renderEventEntry();
  renderKtChips();
  renderGraph();
  renderDetail("kt", currentKT);
  renderEvidenceLegend();
  initSearch();

  renderMsgGrid(); renderMsgDetail(); renderYangChart();
  setupPathSelects(); renderPath();
  setupNayin();
  setupScopeModel();
  setupTriad();
  setupZhihua();
  setupOracle();
  renderFoundations();
  renderCsGrid(); renderCsDetail(); renderCsTheorems();
  initYqd();
  renderYqGrid(); renderYqDetail();
  renderCycle(); renderCycleDetail();
  renderDelay();
  $("#cycleRange").addEventListener("input", function () { selectCycle(Number(this.value)); });
  $("#gainRange").addEventListener("input", function () {
    gain = Number(this.value); renderDelay();
  });
  $$("[data-gain]").forEach((b) => b.addEventListener("click", () => {
    gain = Number(b.getAttribute("data-gain"));
    $("#gainRange").value = gain;
    renderDelay();
  }));

  initCandidate();
  renderAudit();
  renderEmpirical();
  renderLimits();
  initTabs();
})();
</script>
</body>
</html>
"""


def main():
    payload = build_payload()
    html = TEMPLATE.replace("__PAYLOAD__", json.dumps(payload, ensure_ascii=False))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print("写入 %s" % os.path.abspath(OUT))
    print("  structures %d · rules %d · cases %d · math %d · hypotheses %d" % (
        len(payload["structures"]), len(payload["rules"]), len(payload["cases"]),
        len(payload["math"]), len(payload["hypotheses"])))
    print("  gua %d · yunqi %d · payload %.1f KB · html %.1f KB" % (
        len(payload["deduction"]["gua_rows"]), len(payload["deduction"]["yunqi"]["rows"]),
        len(json.dumps(payload, ensure_ascii=False)) / 1024.0,
        len(html.encode("utf-8")) / 1024.0))


if __name__ == "__main__":
    main()
