# -*- coding: utf-8 -*-
"""
五运六气基础模型与五/六步动态结构 · 2026-12-03

独立复算：
  - 中运、太过不及、主运/客运五步、主气/客气六步、司天/在泉
  - 天符、岁会、太乙天符、同天符、同岁会
  - 60 年核心状态的重复周期（30 vs 60）
  - 五步运与六步气的联合分段：等步模型与传统交司（sxtwl 节气）两口径
  - 土/火特殊结构、纳音六类/五行司天口径的信息损失

只读仓库既有 60 年表作对照；不赋吉凶、不作疾病/灾害预测。
输出: research/yunqi_dynamic_20261203.json
运行: python tools/yunqi_dynamic_20261203.py
"""

import datetime
import json
import math
import os
from collections import Counter, defaultdict

import sxtwl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "yunqi_dynamic_20261203.json")

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
WUXING = ["木", "火", "土", "金", "水"]
CODE = {x: i for i, x in enumerate(WUXING)}
NAME = {i: x for i, x in enumerate(WUXING)}

# 中运：甲己土、乙庚金、丙辛水、丁壬木、戊癸火（element code）
YUN = [2, 3, 4, 0, 1, 2, 3, 4, 0, 1]

# 司天：q=b%6；少阴、太阴、少阳、阳明、太阳、厥阴
QI_NAMES = ["少陰君火", "太陰濕土", "少陽相火", "陽明燥金", "太陽寒水", "厥陰風木"]
QI_E = [CODE["火"], CODE["土"], CODE["火"], CODE["金"], CODE["水"], CODE["木"]]

# 客气六序（三阴三阳次序）；司天锚第三步
C_ORDER = ["厥陰風木", "少陰君火", "太陰濕土", "少陽相火", "陽明燥金", "太陽寒水"]
# 主气固定次序（君、相、土、金、水、木）
MAIN_QI = ["厥陰風木", "少陰君火", "少陽相火", "太陰濕土", "陽明燥金", "太陽寒水"]

# 五音：角徵宫商羽，对应木火土金水
WUYIN = ["角", "徵", "宫", "商", "羽"]
YUN_STEP_NAMES = ["初运", "二运", "三运", "四运", "五运"]
QI_STEP_NAMES = ["初之气", "二之气", "三之气", "四之气", "五之气", "终之气"]
WUYIN_E = {"角": 0, "徵": 1, "宫": 2, "商": 3, "羽": 4}
QI_NAME_E = {QI_NAMES[i]: QI_E[i] for i in range(6)}


def rel(a, b):
    d = (b - a) % 5
    return {0: "同", 1: "生", 2: "克", 3: "被克", 4: "被生"}[d]

BRANCH_E = [CODE[x] for x in "水土木木土火火土金金土水"]

# 岁会正位：木临卯、火临午、土临四季、金临酉、水临子
SUIHUI = {
    (0, 3),                 # 木-卯
    (1, 6),                 # 火-午
    (3, 9),                 # 金-酉
    (4, 0),                 # 水-子
    (2, 1), (2, 4), (2, 7), (2, 10),  # 土-辰戌丑未
}
assert len(SUIHUI) == 8

CHECKS = []


def check(cid, desc, cond, detail=""):
    CHECKS.append({"id": cid, "desc": desc, "pass": bool(cond), "detail": detail})
    assert cond, "%s: %s" % (cid, desc)


def taishao(is_tai):
    return "太" if is_tai else "少"


def annual_row(n):
    """n=0..59 对应甲子..癸亥。"""
    s, b = n % 10, n % 12
    u = YUN[s]
    p = s % 2
    q = b % 6
    upper = QI_NAMES[q]
    lower = QI_NAMES[(q + 3) % 6]
    sidx = (q + 1) % 6
    guest = [C_ORDER[(sidx + j - 2) % 6] for j in range(6)]

    # 主运：固定角徵宫商羽；太少由中运上推至角，再交替
    start_tai = (p == (u % 2))
    zhu_yun = []
    for i, elem in enumerate([0, 1, 2, 3, 4]):
        is_tai = start_tai if i % 2 == 0 else not start_tai
        zhu_yun.append(taishao(is_tai) + WUYIN[elem])

    # 客运：中运为初运，太少相生，五行按相生序
    ke_yun = []
    for i in range(5):
        elem = (u + i) % 5
        is_tai = (p == 0) if i % 2 == 0 else (p != 0)
        ke_yun.append(taishao(is_tai) + WUYIN[elem])

    align = []
    if u == QI_E[q]:
        align.append("天符")
    if (u, b) in SUIHUI:
        align.append("歲會")
    if u == QI_E[q] and (u, b) in SUIHUI:
        align.append("太乙天符")
    if u == QI_E[(q + 3) % 6] and p == 0:
        align.append("同天符")
    if u == QI_E[(q + 3) % 6] and p == 1:
        align.append("同歲會")

    third_main = MAIN_QI[2]
    third_guest = guest[2]
    if third_guest == "少陰君火":
        third_note = "君临相"
    elif third_guest == "少陽相火":
        third_note = "相居原位"
    else:
        third_note = "其他"

    return {
        "n": n, "jiazi": STEMS[s] + BRANCHES[b],
        "s": s, "b": b, "stem": STEMS[s], "branch": BRANCHES[b],
        "u": u, "u_name": NAME[u],
        "p": p, "p_name": "阳" if p == 0 else "阴",
        "excess": "太過" if p == 0 else "不及",
        "q": q, "upper": upper, "lower": lower,
        "sitian_e": NAME[QI_E[q]], "zaiquan_e": NAME[QI_E[(q + 3) % 6]],
        "guest_steps": guest, "main_steps": list(MAIN_QI),
        "zhu_yun": zhu_yun, "ke_yun": ke_yun,
        "alignments": align,
        "third_main": third_main, "third_guest": third_guest,
        "third_note": third_note,
    }


ANNUAL = [annual_row(n) for n in range(60)]

# ---------------------------------------------------------------- 60 年表对照
with open(os.path.join(ROOT, "codex-research", "象数与运气状态复核.json"),
          encoding="utf-8") as f:
    REPO = json.load(f)["yunqi"]["rows"]
assert len(REPO) == 60
for n, r in enumerate(ANNUAL):
    rr = REPO[n]
    assert rr["index_from_jiazi"] == n
    assert rr["year"] == r["jiazi"]
    assert rr["annual_movement"] == r["u_name"]
    assert rr["excess_or_deficiency"] == r["excess"]
    assert rr["upper_qi"] == r["upper"]
    assert rr["lower_qi"] == r["lower"]
    assert rr["guest_steps"] == r["guest_steps"]
    assert set(rr["year_alignments"]) == set(r["alignments"]), (r["jiazi"], rr["year_alignments"], r["alignments"])
check("annual_repo_60", "60 年表中运/太少/司天/在泉/客气/会合全部一致",
      True, "中运、太过不及、司天、在泉、六步客气、五类会合 60/60")

align_counts = Counter(a for r in ANNUAL for a in r["alignments"])
check("align_counts", "五类会合计数：天符12/岁会8/太乙4/同天符6/同岁会6",
      dict(align_counts) == {"天符": 12, "歲會": 8, "太乙天符": 4, "同天符": 6, "同歲會": 6},
      str(dict(align_counts)))
unique_align = [r["jiazi"] for r in ANNUAL if r["alignments"]]
check("align_unique", "会合标签合计36、去重唯一年份26",
      sum(align_counts.values()) == 36 and len(unique_align) == 26,
      "unique=%d; labels=%d" % (len(unique_align), sum(align_counts.values())))

# 岁会放宽版（仅同五行）与正位版差异
strict_suihui = [r["jiazi"] for r in ANNUAL if (r["u"], r["b"]) in SUIHUI]
relaxed_suihui = [r["jiazi"] for r in ANNUAL if r["u"] == BRANCH_E[r["b"]]]
extra_suihui = [x for x in relaxed_suihui if x not in strict_suihui]
check("suihui_strict", "正位岁会 8 年；放宽为同五行多出 4 年",
      len(strict_suihui) == 8 and len(relaxed_suihui) == 12 and
      set(extra_suihui) == {"癸巳", "壬寅", "辛亥", "庚申"},
      "strict=%s; extra=%s" % (strict_suihui, extra_suihui))

# 原典规则例（非留出、非统计样本）
RULE_CASES = []
for jiazi in ["戊子", "戊寅", "丙子"]:
    r = next(x for x in ANNUAL if x["jiazi"] == jiazi)
    RULE_CASES.append({
        "id": "YQ-" + jiazi, "year": jiazi,
        "u": r["u_name"], "p": r["p_name"], "excess": r["excess"],
        "upper": r["upper"], "lower": r["lower"],
        "alignments": r["alignments"],
        "third_main": r["third_main"], "third_guest": r["third_guest"],
        "third_note": r["third_note"],
        "wuyin_rows": r["ke_yun"],
        "source": "codex-research/53-五运六气的主客位与失期.md",
        "note": "规则复现，非独立留出；不作气象/疾病预测。",
    })
check("rule_cases", "戊子/戊寅/丙子规则例与 53 号研究一致",
      RULE_CASES[0]["alignments"] == ["天符"] and
      RULE_CASES[0]["third_note"] == "君临相" and
      RULE_CASES[1]["alignments"] == ["天符"] and
      RULE_CASES[1]["third_note"] == "相居原位" and
      RULE_CASES[2]["alignments"] == ["歲會"],
      "戊子天符君临相；戊寅天符相居原位；丙子岁会")

check("wuyin_wuzi", "戊年五音行与《六元正纪》所录一致",
      next(r for r in ANNUAL if r["stem"] == "戊")["ke_yun"] ==
      ["太徵", "少宫", "太商", "少羽", "太角"])

VARIANTS = [
    {"topic": "岁会", "implemented": "正位支：木卯、火午、金酉、水子、土辰戌丑未",
     "alternative": "若放宽为‘中运与年支同五行’，会多出癸巳/壬寅/辛亥/庚申 4 年",
     "status": "已对照 repo 60 年表；本模型采用正位版"},
    {"topic": "主运/客运五音行列",
     "implemented": "《类经图翼》：主运固定角徵宫商羽，太少由中运上推；客运以中运为初运，太少相生",
     "alternative": "刘温舒/张介宾对五音行列属主运或客运的释法有别；未见可完全形式化的统一异说",
     "status": "未形式化，保留待原典核对"},
    {"topic": "五运/六气起点",
     "implemented": "同起大寒；等步 73.05/60.875；传统交司按《类经图翼》日数",
     "alternative": "若起点有相位差，lag 可增至 2；不得默认同步",
     "status": "已做相位差分析"},
    {"topic": "司天口径", "implemented": "六类（君火/相火分列）",
     "alternative": "压缩为五行后纳音有 5 格碰撞，H(Ne|u,Q五行)=0.3333 bit",
     "status": "六类不可由五行替代"},
    {"topic": "土三合", "implemented": "四局；土不设独立局",
     "alternative": "《淮南子》土=火局；土长生申→水局；土长生寅→火局",
     "status": "文本异说并存，不裁"},
]

# 主运/客运例：类经图翼
examples_zhu = {r["stem"]: r["zhu_yun"] for r in ANNUAL}
examples_ke = {r["stem"]: r["ke_yun"] for r in ANNUAL}
check("zhuyun_examples", "主运太少与《类经图翼》四例一致",
      examples_zhu["甲"] == ["太角", "少徵", "太宫", "少商", "太羽"] and
      examples_zhu["己"] == ["少角", "太徵", "少宫", "太商", "少羽"] and
      examples_zhu["乙"] == ["太角", "少徵", "太宫", "少商", "太羽"] and
      examples_zhu["庚"] == ["少角", "太徵", "少宫", "太商", "少羽"],
      "甲/乙起太角，己/庚起少角")
check("keyun_examples", "客运太少与《类经图翼》二例一致",
      examples_ke["甲"] == ["太宫", "少商", "太羽", "少角", "太徵"] and
      examples_ke["己"] == ["少宫", "太商", "少羽", "太角", "少徵"],
      "甲太宫起初运，己少宫起初运")

# ---------------------------------------------------------------- 年度状态周期
def period_of(vals):
    """完整循环位移检验：周期必须整除长度，且全部 60 位循环相等。"""
    n = len(vals)
    return [d for d in range(1, n + 1)
            if n % d == 0 and all(vals[i] == vals[(i + d) % n] for i in range(n))]


def keys_of(kind):
    out = []
    for r in ANNUAL:
        core = (r["u"], r["p"], r["q"], r["upper"], r["lower"],
                tuple(r["guest_steps"]), tuple(r["main_steps"]))
        if kind == "core":
            out.append(core)
        elif kind == "core_uq":
            out.append((r["u"], r["q"]))
        elif kind == "core_align":
            out.append(core + (tuple(r["alignments"]),))
        elif kind == "wuyin":
            out.append((tuple(r["zhu_yun"]), tuple(r["ke_yun"]),
                        tuple(r["main_steps"]), tuple(r["guest_steps"])))
        elif kind == "branch":
            out.append(core + (r["b"],))
        elif kind == "full":
            out.append(core + (tuple(r["alignments"]), r["b"]))
    return out


PERIOD = {}
for kind in ["core", "core_uq", "core_align", "wuyin", "branch", "full"]:
    vals = keys_of(kind)
    PERIOD[kind] = {
        "distinct": len(set(vals)),
        "periods": period_of(vals),
        "n30_same": sum(1 for n in range(30) if vals[n] == vals[n + 30]),
    }
check("period_core30", "中运/司天/在泉/主客六气核心状态周期 30",
      PERIOD["core"]["periods"][0] == 30 and PERIOD["core"]["n30_same"] == 30,
      str(PERIOD["core"]))
check("period_align60", "加入岁会/太乙后会合状态周期 60",
      PERIOD["core_align"]["periods"][0] == 60 and PERIOD["core_align"]["n30_same"] == 26,
      str(PERIOD["core_align"]))
align_diff = []
for n in range(30):
    if ANNUAL[n]["alignments"] != ANNUAL[n + 30]["alignments"]:
        align_diff.append({
            "a": ANNUAL[n]["jiazi"], "a_align": ANNUAL[n]["alignments"],
            "b": ANNUAL[n + 30]["jiazi"], "b_align": ANNUAL[n + 30]["alignments"],
        })
check("period_align_diff4", "n 与 n+30 的会合差异为 4 组",
      len(align_diff) == 4, str(align_diff))
check("period_cyclic", "period_of 用完整循环位移，拒绝非整除/尾部未检周期",
      period_of([i % 30 for i in range(60)]) == [30, 60] and
      period_of([0] * 59 + [1]) == [60],
      "合成序列 [0]*59+[1] 只接受 60；30-周期序列接受 30/60")

# ---------------------------------------------------------------- 节气与交司
JIEQI_INDEX = {
    "冬至": 0, "小寒": 1, "大寒": 2, "立春": 3, "雨水": 4, "惊蛰": 5,
    "春分": 6, "清明": 7, "谷雨": 8, "立夏": 9, "小满": 10, "芒种": 11,
    "夏至": 12, "小暑": 13, "大暑": 14, "立秋": 15, "处暑": 16, "白露": 17,
    "秋分": 18, "寒露": 19, "霜降": 20, "立冬": 21, "小雪": 22, "大雪": 23,
}


def jd_date(jd):
    """JD 转日期；仅用于展示日级分段，不声明时刻精度。"""
    return (datetime.datetime(1970, 1, 1) +
            datetime.timedelta(days=jd - 2440587.5)).strftime("%Y-%m-%d")


def find_jieqi(year, month, day, name):
    idx = JIEQI_INDEX[name]
    for delta in range(-3, 4):
        d = datetime.date(year, month, day) + datetime.timedelta(days=delta)
        x = sxtwl.fromSolar(d.year, d.month, d.day)
        if x.hasJieQi() and x.getJieQi() == idx:
            return float(x.getJieQiJD())
    raise AssertionError("节气未找到: %s-%s-%s %s" % (year, month, day, name))


def solar_terms(year):
    return {
        "大寒": find_jieqi(year, 1, 20, "大寒"),
        "春分": find_jieqi(year, 3, 20, "春分"),
        "小满": find_jieqi(year, 5, 20, "小满"),
        "芒种": find_jieqi(year, 6, 5, "芒种"),
        "大暑": find_jieqi(year, 7, 22, "大暑"),
        "处暑": find_jieqi(year, 8, 22, "处暑"),
        "秋分": find_jieqi(year, 9, 22, "秋分"),
        "立冬": find_jieqi(year, 11, 7, "立冬"),
        "小雪": find_jieqi(year, 11, 22, "小雪"),
        "next大寒": find_jieqi(year + 1, 1, 20, "大寒"),
    }


def day_start_jd(jd):
    """取节气所在历日的 00:00（与 jd_date 同一展示口径）。"""
    return math.floor(jd + 0.5) - 0.5


# 类经图翼四组初运时辰的“名义十进制小时”。仅用于排序/展示，
# 不是经考证的古代刻制换算；结构结论不依赖这些小时值。
GROUP_KE_NOMINAL = {
    0: [3.0, 4.24, 5.48, 6.72, 7.96],      # 申子辰：寅初初→辰初四
    1: [9.0, 10.24, 11.48, 12.72, 13.96],  # 巳酉丑
    2: [15.0, 16.24, 17.48, 18.72, 19.96], # 寅午戌
    3: [21.0, 22.24, 23.48, 24.72, 25.96], # 亥卯未（子/丑跨日）
}


def wuyun_boundaries(year, b, convention="ke_nominal"):
    """五运交司边界。

    convention:
      - term: 节气即时 + 日数（无时辰刻）
      - day:  节气所在历日 00:00 + 日数（无时辰刻）
      - ke_nominal: 历日 00:00 + 日数 + 名义时辰刻（仅排序）
    """
    t = solar_terms(year)
    h = GROUP_KE_NOMINAL[b % 4]
    h_next = GROUP_KE_NOMINAL[(b + 1) % 4]
    d = {k: day_start_jd(v) for k, v in t.items()}
    offsets = [0, 13, (11 if b % 4 == 3 else 10), 7, 4, 0]
    if convention == "term":
        base = [t["大寒"], t["春分"], t["芒种"], t["处暑"],
                t["立冬"], t["next大寒"]]
        return [base[i] + offsets[i] for i in range(6)]
    if convention == "day":
        base = [d["大寒"], d["春分"], d["芒种"], d["处暑"],
                d["立冬"], d["next大寒"]]
        return [base[i] + offsets[i] for i in range(6)]
    if convention == "ke_nominal":
        base = [d["大寒"], d["春分"], d["芒种"], d["处暑"],
                d["立冬"], d["next大寒"]]
        out = [base[i] + offsets[i] + h[i] / 24.0 for i in range(5)]
        out.append(base[5] + h_next[0] / 24.0)
        return out
    raise ValueError("unknown wuyun convention: %s" % convention)


def liuqi_boundaries(year, convention="term"):
    t = solar_terms(year)
    if convention == "term":
        return [t["大寒"], t["春分"], t["小满"], t["大暑"],
                t["秋分"], t["小雪"], t["next大寒"]]
    if convention == "day":
        return [day_start_jd(t[k]) for k in
                ["大寒", "春分", "小满", "大暑", "秋分", "小雪", "next大寒"]]
    raise ValueError("unknown liuqi convention: %s" % convention)


def equal_boundaries(start, days=365.25):
    yun = [start + k * days / 5.0 for k in range(6)]
    qi = [start + j * days / 6.0 for j in range(7)]
    return yun, qi


def merge_segments(yun, qi, yun0=1, qi0=1):
    """合并两组边界；yun/qi 为含终点的长度 6/7 列表。"""
    events = [(t, "y", i + 1) for i, t in enumerate(yun[:-1])]
    events += [(t, "q", j + 1) for j, t in enumerate(qi[:-1])]
    events.sort(key=lambda x: (x[0], 0 if x[1] == "y" else 1))
    start = min(yun[0], qi[0])
    end = max(yun[-1], qi[-1])
    if abs(yun[0] - qi[0]) < 1e-9:
        yi, qj = 1, 1
    elif yun[0] < qi[0]:
        yi, qj = 1, 0
    else:
        yi, qj = 0, 1
    prev = start
    segs = []
    for t, typ, idx in events:
        if t > prev + 1e-9:
            segs.append({"start": prev, "end": t, "i": yi, "j": qj,
                         "dur": t - prev})
        if typ == "y":
            yi = idx
        else:
            qj = idx
        prev = t
    if end > prev + 1e-9:
        segs.append({"start": prev, "end": end, "i": yi, "j": qj,
                     "dur": end - prev})
    return segs


def summarize(segs):
    states = [(s["i"], s["j"]) for s in segs]
    lags = [j - i for i, j in states]
    trans = Counter()
    for a, b in zip(states, states[1:]):
        trans[(a, b)] += 1
    nxt = defaultdict(set)
    for (a, b) in trans:
        nxt[a].add(b)
    deterministic = all(len(v) == 1 for v in nxt.values())
    steady = [(i, j) for i, j in states if i > 0 and j > 0]
    steady_lags = [j - i for i, j in steady]
    return {
        "segments": len(segs),
        "states": states,
        "pre_states": sorted(set((i, j) for i, j in states if i == 0 or j == 0)),
        "steady_segments": len(steady),
        "steady_states": steady,
        "lags": sorted(set(lags)),
        "lag_counts": dict(Counter(lags)),
        "steady_lags": sorted(set(steady_lags)),
        "steady_lag_counts": dict(Counter(steady_lags)),
        "durations": [round(s["dur"], 3) for s in segs],
        "min_dur": round(min(s["dur"] for s in segs), 3),
        "max_dur": round(max(s["dur"] for s in segs), 3),
        "deterministic": deterministic,
        "next": {str(k): sorted(list(v)) for k, v in nxt.items()},
    }


# 等步模型：同起点大寒，365.25 日
EQ_YEAR = 2024
EQ_START = solar_terms(EQ_YEAR)["大寒"]
eq_yun, eq_qi = equal_boundaries(EQ_START)
EQ = summarize(merge_segments(eq_yun, eq_qi))
check("equal_10", "等步模型：5+6-1=10 段，状态为阶梯", EQ["segments"] == 10)
check("equal_lag", "等步模型：lag∈{0,1}，且下一段类型由 lag 决定",
      EQ["lags"] == [0, 1] and EQ["deterministic"])

def handoff_info(year):
    """跨年交接：旧年终步与新年初步并存的短段。"""
    b = (year - 1984) % 12
    yb = wuyun_boundaries(year, b, "ke_nominal")
    qb = liuqi_boundaries(year, "term")
    y0, q0 = yb[0], qb[0]
    if abs(y0 - q0) < 1e-9:
        return None
    old_row = ANNUAL[(year - 1 - 1984) % 60]
    new_row = ANNUAL[(year - 1984) % 60]
    if y0 < q0:
        orientation = "new_yun_first"
        old_phase = "六气终之气"
        old_label = old_row["guest_steps"][5]
        new_phase = "五运初运"
        new_label = new_row["zhu_yun"][0]
    else:
        orientation = "new_qi_first"
        old_phase = "五运五运"
        old_label = old_row["zhu_yun"][4]
        new_phase = "六气初之气"
        new_label = new_row["guest_steps"][0]
    return {
        "old_year": year - 1, "old_jiazi": old_row["jiazi"],
        "new_year": year, "new_jiazi": new_row["jiazi"],
        "orientation": orientation,
        "old_phase": old_phase, "old_label": old_label,
        "new_phase": new_phase, "new_label": new_label,
        "start_date": jd_date(min(y0, q0)),
        "end_date": jd_date(max(y0, q0)),
        "duration": abs(y0 - q0),
        "note": "旧年状态延续与新年初状态并存，不是‘运气不存在’。",
    }


def traditional_year(y):
    b = (y - 1984) % 12
    r = ANNUAL[(y - 1984) % 60]
    yb = wuyun_boundaries(y, b)
    qb = liuqi_boundaries(y)
    segs = merge_segments(yb, qb)
    for s in segs:
        s["start_date"] = jd_date(s["start"])
        s["end_date"] = jd_date(s["end"])
        if s["i"] == 0:
            s["yun_step"] = "未起运"
            s["zhu_yun"] = s["ke_yun"] = "—"
            s["zhu_yun_e"] = s["ke_yun_e"] = "—"
        else:
            s["yun_step"] = YUN_STEP_NAMES[s["i"] - 1]
            s["zhu_yun"] = r["zhu_yun"][s["i"] - 1]
            s["ke_yun"] = r["ke_yun"][s["i"] - 1]
            s["zhu_yun_e"] = NAME[WUYIN_E[s["zhu_yun"][-1]]]
            s["ke_yun_e"] = NAME[WUYIN_E[s["ke_yun"][-1]]]
        if s["j"] == 0:
            s["qi_step"] = "未起气"
            s["main_qi"] = s["guest_qi"] = "—"
            s["main_qi_e"] = s["guest_qi_e"] = "—"
        else:
            s["qi_step"] = QI_STEP_NAMES[s["j"] - 1]
            s["main_qi"] = r["main_steps"][s["j"] - 1]
            s["guest_qi"] = r["guest_steps"][s["j"] - 1]
            s["main_qi_e"] = NAME[QI_NAME_E[s["main_qi"]]]
            s["guest_qi_e"] = NAME[QI_NAME_E[s["guest_qi"]]]
        if s["i"] > 0 and s["j"] > 0:
            s["relations"] = {
                "主运-主气": rel(WUYIN_E[s["zhu_yun"][-1]], QI_NAME_E[s["main_qi"]]),
                "客运-客气": rel(WUYIN_E[s["ke_yun"][-1]], QI_NAME_E[s["guest_qi"]]),
            }
        else:
            s["relations"] = {"主运-主气": "—", "客运-客气": "—"}
        s["pre"] = (s["i"] == 0 or s["j"] == 0)
    rel_counts = Counter((s["relations"]["主运-主气"], s["relations"]["客运-客气"])
                         for s in segs)
    return {
        "year": y, "jiazi": r["jiazi"], "u_name": r["u_name"],
        "p_name": r["p_name"], "excess": r["excess"],
        "upper": r["upper"], "lower": r["lower"],
        "alignments": r["alignments"],
        "zhu_yun": r["zhu_yun"], "ke_yun": r["ke_yun"],
        "yun_boundaries": [round(x, 4) for x in yb],
        "qi_boundaries": [round(x, 4) for x in qb],
        "handoff": handoff_info(y),
        "segments": segs,
        "summary": summarize(segs),
        "relation_counts": {"%s/%s" % k: v for k, v in rel_counts.items()},
    }


TRAD_EXAMPLES = [traditional_year(y) for y in [2024, 2025, 2026]]
TRAD_YEARS = [traditional_year(y) for y in range(2024, 2034)]
check("trad_examples", "2024-2026 传统交司：稳态10段、lag∈{0,1}；允许交接状态",
      all(e["summary"]["steady_segments"] == 10 and
          e["summary"]["steady_lags"] == [0, 1]
          for e in TRAD_EXAMPLES),
      str([(e["year"], e["summary"]["segments"], e["summary"]["pre_states"])
           for e in TRAD_EXAMPLES]))
check("trad_years", "2024-2033 传统交司：稳态10段、lag 0/1；允许交接段",
      all(e["summary"]["steady_segments"] == 10 and
          e["summary"]["steady_lags"] == [0, 1]
          for e in TRAD_YEARS),
      str(Counter(e["summary"]["segments"] for e in TRAD_YEARS)))
check("handoff", "跨年交接为旧年终步+新年初步并存，不是0状态",
      all(e["handoff"] is not None for e in TRAD_EXAMPLES) and
      all(e["handoff"]["old_jiazi"] != e["handoff"]["new_jiazi"]
          for e in TRAD_EXAMPLES),
      str([(e["year"], e["handoff"]["orientation"])
           for e in TRAD_EXAMPLES]))

# 首运 h[0] 使用检查
_yb_ke = wuyun_boundaries(2024, 4, "ke_nominal")
_yb_day = wuyun_boundaries(2024, 4, "day")
check("h0_used", "初运使用 GROUP_KE_NOMINAL h[0]",
      abs((_yb_ke[0] - _yb_day[0]) - 3.0 / 24.0) < 1e-9,
      "2024 申子辰组：ke_nominal 初运 = 日级 + 3h")

# 不同交司口径对照（2024）
CONV_VARIANTS = [
    ("term+term", "term", "term"),
    ("day+term", "day", "term"),
    ("ke_nominal+term", "ke_nominal", "term"),
    ("ke_nominal+day", "ke_nominal", "day"),
]
CONV_COMPARISON = []
_primary = None
for name, cy, cq in CONV_VARIANTS:
    yb = wuyun_boundaries(2024, 4, cy)
    qb = liuqi_boundaries(2024, cq)
    segs = merge_segments(yb, qb)
    summ = summarize(segs)
    row = {
        "name": name, "yun_convention": cy, "qi_convention": cq,
        "yun_dates": [jd_date(x) for x in yb],
        "qi_dates": [jd_date(x) for x in qb],
        "segments": summ["segments"], "lags": summ["lags"],
        "pre_states": summ["pre_states"],
        "steady_segments": summ["steady_segments"],
        "sequence": summ["states"], "steady_sequence": summ["steady_states"],
        "min_dur": summ["min_dur"], "max_dur": summ["max_dur"],
    }
    if name == "ke_nominal+term":
        _primary = row
    CONV_COMPARISON.append(row)
for row in CONV_COMPARISON:
    row["steady_same_as_primary"] = (
        row["steady_sequence"] == _primary["steady_sequence"])
check("conventions", "交司口径：稳态序列相同、稳态10段；全长可10或11段",
      all(r["steady_segments"] == 10 and r["steady_same_as_primary"] and
          r["segments"] in (10, 11) for r in CONV_COMPARISON),
      str([(r["name"], r["segments"], r["pre_states"],
            r["min_dur"], r["max_dur"]) for r in CONV_COMPARISON]))

# 1900-2100：日级 vs 节气即时，边界日期差
conv_day_diff = Counter()
for y in range(1900, 2101):
    b = (y - 1984) % 12
    a = wuyun_boundaries(y, b, "day")
    c = wuyun_boundaries(y, b, "term")
    for i in range(6):
        if jd_date(a[i]) != jd_date(c[i]):
            conv_day_diff["yun"] += 1
    aq = liuqi_boundaries(y, "day")
    cq = liuqi_boundaries(y, "term")
    for i in range(7):
        if jd_date(aq[i]) != jd_date(cq[i]):
            conv_day_diff["qi"] += 1
check("convention_dates", "1900-2100 日级与节气即时边界日期差可统计",
      True, str(dict(conv_day_diff)))

# 1900-2100 稳定性
seqs_steady = Counter()
seqs_full = Counter()
lag_counts = Counter()
seg_counts = Counter()
pre_counts = Counter()
handoff_counts = Counter()
handoff_durs = []
all_durs = []
steady_durs = []
for y in range(1900, 2101):
    b = (y - 1984) % 12
    segs = merge_segments(wuyun_boundaries(y, b), liuqi_boundaries(y))
    h = handoff_info(y)
    if h:
        handoff_counts[h["orientation"]] += 1
        handoff_durs.append(h["duration"])
    st_full = tuple((s["i"], s["j"]) for s in segs)
    st_steady = tuple((s["i"], s["j"]) for s in segs
                      if s["i"] > 0 and s["j"] > 0)
    seqs_full[st_full] += 1
    seqs_steady[st_steady] += 1
    seg_counts[len(segs)] += 1
    for s in segs:
        if s["i"] > 0 and s["j"] > 0:
            lag_counts[s["j"] - s["i"]] += 1
            steady_durs.append(s["dur"])
        else:
            pre_counts[(s["i"], s["j"])] += 1
        all_durs.append(s["dur"])
check("trad_1900_2100", "1900-2100 传统交司：稳态序列唯一、10段、lag 0/1；全长可10/11",
      len(seqs_steady) == 1 and set(seg_counts).issubset({10, 11}) and
      set(lag_counts) == {0, 1} and
      sum(seqs_steady.values()) == 201,
      "稳态序列变体 %d；全长段数 %s；全长序列变体 %d；交接状态 %s；lag %s；时长 %.2f–%.2f 日" % (
          len(seqs_steady), dict(seg_counts), len(seqs_full),
          dict(pre_counts), dict(lag_counts),
          min(all_durs), max(all_durs)))

TRAD_STABLE = {
    "years": [1900, 2100],
    "steady_sequence_variants": len(seqs_steady),
    "steady_sequence": list(list(seqs_steady)[0]),
    "steady_segments": 10,
    "full_sequence_variants": len(seqs_full),
    "segment_counts": dict(seg_counts),
    "pre_state_counts": {"%s" % str(k): v for k, v in pre_counts.items()},
    "handoff_counts": dict(handoff_counts),
    "handoff_duration_min": round(min(handoff_durs), 3),
    "handoff_duration_max": round(max(handoff_durs), 3),
    "lag_counts": dict(lag_counts),
    "duration_min_all": round(min(all_durs), 3),
    "duration_max_all": round(max(all_durs), 3),
    "steady_duration_min": round(min(steady_durs), 3),
    "steady_duration_max": round(max(steady_durs), 3),
}

# ---------------------------------------------------------------- 相位差模型
def phase_segments(delta, days=365.25):
    """六气从 0 起，五运从 delta 起；返回联合段，保留 0 步未起状态。"""
    start = 0.0
    yun = [delta + k * days / 5.0 for k in range(6)]
    qi = [j * days / 6.0 for j in range(7)]
    # 仅保留窗口内的五运起点；终点用 max
    yun = [x for x in yun if x <= days + 1e-9]
    if yun[-1] < days:
        yun.append(days)
    qi[-1] = max(qi[-1], days)
    events = [(t, "y", i + 1) for i, t in enumerate(yun[:-1])]
    events += [(t, "q", j + 1) for j, t in enumerate(qi[:-1])]
    events.sort(key=lambda x: (x[0], 0 if x[1] == "y" else 1))
    yi = qj = 0
    prev = 0.0
    segs = []
    for t, typ, idx in events:
        if t > prev + 1e-9:
            segs.append({"start": prev, "end": t, "i": yi, "j": qj,
                         "dur": t - prev})
        if typ == "y":
            yi = idx
        else:
            qj = idx
        prev = t
    if days > prev + 1e-9:
        segs.append({"start": prev, "end": days, "i": yi, "j": qj,
                     "dur": days - prev})
    return segs


PHASE = []
for delta in [0, 10, 20, 30, 40, 50, 60, 70]:
    segs = phase_segments(delta)
    summ = summarize(segs)
    pre = [(s["i"], s["j"]) for s in segs if s["i"] == 0 or s["j"] == 0]
    steady = [(s["i"], s["j"]) for s in segs if s["i"] > 0 and s["j"] > 0]
    steady_lags = sorted({j - i for i, j in steady})
    PHASE.append({
        "delta_days": delta,
        "segments": summ["segments"],
        "pre_states": pre,
        "steady_lags": steady_lags,
        "all_lags": summ["lags"],
        "max_abs_lag": max(abs(x) for x in summ["lags"]),
    })
check("phase_same_start", "同起点时联合状态 lag 为 0/1",
      PHASE[0]["delta_days"] == 0 and set(PHASE[0]["steady_lags"]) == {0, 1})
check("phase_offset_break", "相位差≥20日可出现 lag 2；不得默认同步",
      any(p["max_abs_lag"] >= 2 for p in PHASE if p["delta_days"] >= 20),
      str([(p["delta_days"], p["segments"], p["pre_states"], p["all_lags"])
           for p in PHASE]))

# ---------------------------------------------------------------- 纳音压缩口径
with open(os.path.join(ROOT, "research", "cross_system_20261203.json"),
          encoding="utf-8") as f:
    CS = json.load(f)
cs_rows = CS["jiazi"]
assert len(cs_rows) == 60


def H(vals):
    c = Counter(vals)
    n = len(vals)
    return -sum((v / n) * math.log2(v / n) for v in c.values())


def cond_H(groups):
    n = sum(sum(c.values()) for c in groups.values())
    return sum(sum(c.values()) / n * H(list(c.elements())) for c in groups.values())


g_full = defaultdict(Counter)
g_comp = defaultdict(Counter)
for r in cs_rows:
    g_full[(r["u"], r["Q"])][r["Ne_name"]] += 1
    g_comp[(r["u"], r["Qe_name"])][r["Ne_name"]] += 1
comp_collisions = {k: sorted(v) for k, v in g_comp.items() if len(v) > 1}
NAYIN_COMP = {
    "H_ne_given_u_q6": round(cond_H(g_full), 6),
    "H_ne_given_u_q5": round(cond_H(g_comp), 6),
    "collision_count": len(comp_collisions),
    "collisions": [{"u": k[0], "qe": k[1], "values": v}
                   for k, v in sorted(comp_collisions.items())],
}
check("nayin_compress", "纳音：六类司天可定，压缩为五行后不可定",
      NAYIN_COMP["H_ne_given_u_q6"] == 0 and
      abs(NAYIN_COMP["H_ne_given_u_q5"] - 1 / 3) < 1e-3 and
      NAYIN_COMP["collision_count"] == 5,
      "H(Ne|u,Q)=0；H(Ne|u,Q五行)=0.3333；碰撞 5 格")

# ---------------------------------------------------------------- 土/火
SANHE_GROUPS = [
    {"element": "水", "branches": ["申", "子", "辰"], "index": "申子辰"},
    {"element": "金", "branches": ["巳", "酉", "丑"], "index": "巳酉丑"},
    {"element": "火", "branches": ["寅", "午", "戌"], "index": "寅午戌"},
    {"element": "木", "branches": ["亥", "卯", "未"], "index": "亥卯未"},
]
TU_VARIANTS = [
    {"name": "土长生申（水土同宫）", "longsheng": "申", "wang": "子", "mu": "辰",
     "triple": "申子辰", "shares": "水局"},
    {"name": "土长生寅（火土同宫）", "longsheng": "寅", "wang": "午", "mu": "戌",
     "triple": "寅午戌", "shares": "火局"},
    {"name": "土寄四季（不设独立局）", "longsheng": None, "wang": None, "mu": None,
     "triple": None, "shares": "四季/坤艮"},
]
FIRE_QI = [q for q in range(6) if QI_E[q] == CODE["火"]]
check("tu_huo_counts", "四组三合、五行五元素、六气二火",
      len(SANHE_GROUPS) == 4 and len(WUXING) == 5 and FIRE_QI == [0, 2],
      "4 组三合；6 气中君火/相火二火；五行只有一火")

JIN_ANOMALY = []
for g in SANHE_GROUPS:
    if g["element"] == "金":
        JIN_ANOMALY.append({
            "group": g["index"], "longsheng": "巳",
            "longsheng_element": "火", "group_element": "金",
            "relation": "火克金",
        })
check("jin_anomaly", "四局中只有金局长生巳火克局五行",
      len(JIN_ANOMALY) == 1)

# 分段关系不变量：同一 (i,j) 序列下，主运-主气元素关系固定；客运-客气随年变化
SEQ = [(1, 1), (1, 2), (2, 2), (2, 3), (3, 3), (3, 4), (4, 4), (4, 5), (5, 5), (5, 6)]
zhu_patterns = set()
ke_patterns = set()
for r in ANNUAL:
    zhu_patterns.add(tuple(rel(WUYIN_E[r["zhu_yun"][i - 1][-1]],
                               QI_NAME_E[r["main_steps"][j - 1]]) for i, j in SEQ))
    ke_patterns.add(tuple(rel(WUYIN_E[r["ke_yun"][i - 1][-1]],
                              QI_NAME_E[r["guest_steps"][j - 1]]) for i, j in SEQ))
same_zhuke = [r["stem"] for r in ANNUAL[:10] if r["zhu_yun"] == r["ke_yun"]]
INVARIANTS = {
    "zhu_main_pattern": list(list(zhu_patterns)[0]),
    "n_zhu_main_patterns": len(zhu_patterns),
    "n_ke_guest_patterns": len(ke_patterns),
    "zhuke_same_stems": same_zhuke,
}
check("invariants", "主运-主气关系模式唯一；客运-客气有 30 种；主运=客运仅丁/壬",
      len(zhu_patterns) == 1 and len(ke_patterns) == 30 and
      set(same_zhuke) == {"丁", "壬"},
      str(INVARIANTS))

TUHUO = {
    "tu_u": 2, "huo_u": 1,
    "huo_generates_tu": (1 + 1) % 5 == 2,
    "tu_stems": ["甲", "己"], "huo_stems": ["戊", "癸"],
    "wuxing_sheng_order": ["木", "火", "土", "金", "水"],
    "counts": {"elements": 5, "sanhe_groups": 4, "qi": 6, "fire_qi": 2,
               "independent_tu_triple": 0},
}
check("tuhuo", "火生土；土无独立三合；六气二火",
      TUHUO["huo_generates_tu"] and TUHUO["counts"]["independent_tu_triple"] == 0 and
      TUHUO["counts"]["fire_qi"] == 2)

# ---------------------------------------------------------------- 原典来源
SOURCES = [
    {"id": "SW-TYJ", "text": "《素问·天元纪大论第六十六》",
     "section": "天元纪大论第六十六",
     "quote": "甲己之岁，土运统之；乙庚之岁，金运统之；丙辛之岁，水运统之；丁壬之岁，木运统之；戊癸之岁，火运统之。",
     "quote2": "子午之岁，上见少阴；丑未之岁，上见太阴；寅申之岁，上见少阳；卯酉之岁，上见阳明；辰戌之岁，上见太阳；巳亥之岁，上见厥阴。",
     "url": "https://m.gushiwen.cn/guwen/bookv_125add07829b.aspx",
     "retrieved": "2026-12-03",
     "text_status": "节录；维基文库同名页为空，改用公开古文页"},
    {"id": "SW-LWZ", "text": "《素问·六微旨大论》",
     "section": "六微旨大论",
     "quote": "木运临卯，火运临午，土运临四季，金运临酉，水运临子，所谓岁会，气之平也。",
     "url": "https://www.shidianguji.com/book/DZ1018/chapter/1k85j5gqyu58p",
     "retrieved": "2026-12-03",
     "text_status": "据项目转录与通行本；原刻影印待核"},
    {"id": "SW-LYZJ", "text": "《素问·六元正纪大论》",
     "section": "六元正纪大论",
     "quote": "中运与司天同五行谓天符；中运临卯午酉子及四季土谓岁会；中运与在泉同五行，太过为同天符、不及为同岁会。",
     "url": "https://www.shidianguji.com/zh/book/SBCK072/chapter/1j7xq43selire_96",
     "retrieved": "2026-12-03",
     "text_status": "项目转录概述；网页为影印，逐字待核"},
    {"id": "LJTY", "text": "《类经图翼·卷二·运气下》张介宾",
     "section": "五音五运太少相生解 / 五运主运图说 / 五运客运图说 / 各年五运交司时日",
     "quote": "主运者，四时之常令也……客运者，十年一周……主运之气，每岁相同，故春必始于角，而冬则终于羽；客运之气，各以本年中运为初运而以次相生也。",
     "quote2": "每岁三百六十五日二十五刻，以五分分之，则每运得七十三日零五刻……皆始于大寒日。",
     "quote3": "申子辰年：初运大寒日寅初初刻起；二运春分后第十三日寅正一刻起；三运芒种后第十日卯初二刻起；四运处暑后第七日卯正三刻起；五运立冬后第四日辰初四刻起。",
     "url": "https://m.imarket.qq.com/read/1000789630/3",
     "retrieved": "2026-12-03",
     "text_status": "节录；网页转录，原刻待核"},
    {"id": "LWS", "text": "刘温舒《素问入式运气论奥》",
     "section": "论交六气时 / 论岁中五运 / 论胜复",
     "quote": "六气交司：大寒、春分、小满、大暑、秋分、小雪；五运七十三日零五刻，六气六十日八十七刻半。",
     "url": "https://www.shidianguji.com/zh/book/LSDZ1002/chapter/1m6d6rq6x3wh0",
     "retrieved": "2026-12-03",
     "text_status": "据项目转录概述；逐字待核"},
]


def hash_quote(q):
    import hashlib
    return hashlib.sha256(q.encode("utf-8")).hexdigest()


for s in SOURCES:
    s["quote_sha256"] = hash_quote(s["quote"])
    for k in ("quote2", "quote3"):
        if k in s:
            s[k + "_sha256"] = hash_quote(s[k])

# ---------------------------------------------------------------- 命题
THEOREMS = [
    {"id": "Y1", "tag": "形",
     "statement": "五运六气的核心年度状态（中运、太少、司天、在泉、六步客气、六步主气）以 30 年为周期；加入岁会/太乙后会合状态才需 60 年。",
     "proof": "n 与 n+30 同干同司天（30≡0 mod5, 30≡0 mod6），故核心状态全同；岁会取正位支，子午卯酉/辰戌丑未在 +30 后换位，4 组会合状态改变。"},
    {"id": "Y2", "tag": "形",
     "statement": "同起点、同终点的五步运与六步气，在 1<运步长/气步长<2 时，联合状态只能是 (i,i) 或 (i,i+1)，共 10 段；下一段类型由 lag=j-i 决定（0→气，1→运）。",
     "proof": "运步长/气步长=6/5=1.2；每个运段内气至多前进一步、至少前进一步，故 lag∈{0,1}；5 个运段各产生 2 个状态，共 10 段。"},
    {"id": "Y3", "tag": "形+文",
     "statement": "岁会不是‘中运与年支同五行’，而是中运临特定正位支（木卯、火午、金酉、水子、土辰戌丑未）；癸巳、壬寅、辛亥、庚申虽同五行但不为岁会。",
     "proof": "60 年表逐项对照：岁会 8 年；若放宽为同五行会多出 4 年（癸巳/壬寅/辛亥/庚申），与 repo 会合表不符。"},
    {"id": "Y4", "tag": "形",
     "statement": "纳音五行由五运+六类司天唯一决定；压缩为五行司天后，5 个 (u,火) 格碰撞，H(Ne|u,Q五行)=0.3333 bit。",
     "proof": "六类司天保留君火/相火；五行合并后，同一 (u,火) 可对应两种纳音，如甲子金/甲申水。"},
    {"id": "Y5", "tag": "形+文",
     "statement": "四组三合已穷尽 12 支；土不可能有独立第五局。土长生申则与子辰共水局，土长生寅则与午戌共火局；具体选择是原典规则。",
     "proof": "12 支的 mod4 陪集只有 4 个；十二长生步序下，长生+4=旺、+8=墓，土长生申→申子辰，长生寅→寅午戌。"},
    {"id": "Y6", "tag": "形",
     "statement": "静态属性完备不等于动态作用完备：核心年度状态可由 (u,Q) 重建，但当前运步/气步、剩余时长、作用对象与冲突裁决不能由 (u,Q) 重建。",
     "proof": "(u,Q) 只给年度标签；同一年内 10 个联合段共享同一 (u,Q)，故动态状态需 (i,j) 与边界时刻。"},
    {"id": "Y7", "tag": "形+文",
     "statement": "主运初运的太少不由年干阴阳直接决定：乙为阴年而主运起太角，庚为阳年而起少角；须由中运五音上推至角。",
     "proof": "类经图翼四例：甲太角、乙太角、己少角、庚少角；简单‘阳太阴少’在乙/庚处失败。"},
    {"id": "Y8", "tag": "形",
     "statement": "等步模型与传统交司模型在 1900–2100 给出同一 10 段状态序列，仅段长变化（约 9.8–59.6 日）；组合结构不依赖具体节气时刻。",
     "proof": "1900–2100 逐年用 sxtwl 节气+类经交司日计算，序列变体=1；等步模型序列相同。"},
    {"id": "Y9", "tag": "形",
     "statement": "若五运与六气起点有相位差，lag 不再恒为 0/1：相位差≥20 日可产生 lag 2；相位差 70 日时 lag 1/2。同步循环是额外假设，不是默认。",
     "proof": "等步相位模型：δ=0 时 lag {0,1}；δ=20/30/40/50/60 出现 lag 2；δ=70 的稳态 lag {1,2}。"},
    {"id": "Y10", "tag": "形",
     "statement": "同一 (i,j) 分段序列下，主运-主气的五行关系模式逐年不变（唯一 10 段模式）；客运-客气有 30 种模式，随 30 年核心状态周期重复。主运=客运仅丁/壬木运年。",
     "proof": "主运元素固定木火土金水，主气固定六序；客运以中运为初运、客气随司天，二者在 60 年表中产生 30 种关系模式；丁/壬中运为角，主客运同起角。"},
]

# ---------------------------------------------------------------- 输出
payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "五运六气静态规则、年度周期、五/六步动态分段、土火结构",
        "calendar": "运气年以每年大寒为起点；年干支按立春年（1984=甲子）；节气用 sxtwl JD；交司日按类经图翼“节气后日数+时辰刻”近似。"
                    "报告与界面只展示日级日期；时刻与 sxtwl 时区/历法口径未作天文定气精度声明。",
        "note": "只做规则复算与结构分析；不赋吉凶，不作疾病/灾害预测。",
        "sources": SOURCES,
        "source_manifest": "research/sources/运气原典清单_20261203.json",
    },
    "checks": CHECKS,
    "annual": ANNUAL,
    "align_unique": unique_align,
    "align_label_sum": sum(align_counts.values()),
    "period": PERIOD,
    "period_align_diff": align_diff,
    "suihui": {"strict": strict_suihui, "relaxed": relaxed_suihui,
               "extra": extra_suihui},
    "invariants": INVARIANTS,
    "rule_cases": RULE_CASES,
    "variants": VARIANTS,
    "equal_step": {
        "year": EQ_YEAR,
        "start_jd": EQ_START,
        "yun_boundaries": [round(x, 4) for x in eq_yun],
        "qi_boundaries": [round(x, 4) for x in eq_qi],
        "summary": EQ,
    },
    "traditional": {
        "examples": TRAD_EXAMPLES,
        "years": TRAD_YEARS,
        "stable": TRAD_STABLE,
        "conventions": CONV_COMPARISON,
        "convention_date_diff_1900_2100": dict(conv_day_diff),
    },
    "phase": PHASE,
    "nayin_compress": NAYIN_COMP,
    "tu_huo": {
        "sanhe": SANHE_GROUPS,
        "tu_variants": TU_VARIANTS,
        "fire_qi": FIRE_QI,
        "jin_anomaly": JIN_ANOMALY,
        "wuyun_tuhuo": TUHUO,
    },
    "theorems": THEOREMS,
}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

SRC_OUT = os.path.join(ROOT, "research", "sources", "运气原典清单_20261203.json")
os.makedirs(os.path.dirname(SRC_OUT), exist_ok=True)
with open(SRC_OUT, "w", encoding="utf-8") as f:
    json.dump({"meta": {"date": "2026-12-03",
                        "purpose": "五运六气动态模型所引原典的章节、出处与节录校验"},
               "sources": SOURCES}, f, ensure_ascii=False, indent=1)

print("checks %d/%d" % (sum(1 for c in CHECKS if c["pass"]), len(CHECKS)))
print("annual 60; align", dict(align_counts))
print("period", {k: (v["distinct"], v["periods"], v["n30_same"]) for k, v in PERIOD.items()})
print("equal", EQ["segments"], EQ["states"], EQ["lags"], EQ["deterministic"])
print("trad stable", TRAD_STABLE)
for e in TRAD_EXAMPLES:
    print("year", e["year"], e["jiazi"], "segments", e["summary"]["segments"],
          "lags", e["summary"]["lags"], "dur", e["summary"]["min_dur"], e["summary"]["max_dur"])
print("phase", PHASE)
print("nayin", NAYIN_COMP)
print("wrote", OUT)
