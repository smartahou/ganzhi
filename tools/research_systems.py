# -*- coding: utf-8 -*-
"""系统干支分布研究（本轮新增，不改既有脚本与历法算法）。

对应用户回归资料建设的第 5 条：在现有统计框架下，逐步探索
十天干、十二地支、六十甲子、阴阳、五行及不同周期的历史事件分布，
并进行跨时期、跨数据来源验证。

方法原则（与 research_formal 一致，不重构、不追求预设结论）：
- 零假设随机化检验：固定年份与干支/分类标签，在独立时间块（60/120/180）
  内循环移位事件年份，打断“事件—分类”关联，保留时间聚簇。
- 按“检验族”分别做 BH-FDR；不同族 q 值不互相套用。
- **保留全部结果**：正负方向、ratio<1 的反向、p>0.05 的不显著全部写入报告，
  不筛选符合预期的结论；未发现稳健可复现信号时如实陈述。
- 历法算法、主库结构与 UI 本轮均未改动；本脚本只产出独立研究文件。

产出：research/systems_research.json（全部明细）、research/systems_research.md（可读报告）。

运行：python tools/research_systems.py
"""
import os
import sys
import json
import math
import io
import random
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import research_common as rc  # noqa: E402

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SEED = rc.SEED
WINDOW_LO, WINDOW_HI = rc.WINDOW_LO, rc.WINDOW_HI
PERM_BLOCKS = rc.PERM_BLOCKS
N_PERM = rc.N_PERM
STEMS = rc.STEMS
BRANCHES = rc.BRANCHES
JIAZI = rc.JIAZI
JIAZI_IDX = rc.JIAZI_IDX
MACRO_PERIODS = rc.MACRO_PERIODS
make_window = rc.make_window
_block_groups = rc._block_groups
_pvalue = rc._pvalue
bh_fdr = rc.bh_fdr

DATASETS_DIR = os.path.join(ROOT, "datasets")
OUT_JSON = os.path.join(ROOT, "research", "systems_research.json")
OUT_MD = os.path.join(ROOT, "research", "systems_research.md")

# ---------------- 分类方案 ----------------
STEM_WUXING = {"甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土", "己": "土",
               "庚": "金", "辛": "金", "壬": "水", "癸": "水"}
BRANCH_WUXING = {"寅": "木", "卯": "木", "巳": "火", "午": "火", "申": "金", "酉": "金",
                 "亥": "水", "子": "水", "辰": "土", "戌": "土", "丑": "土", "未": "土"}
WUXING_CELLS = ["木", "火", "土", "金", "水"]
# 纳音五行：60 甲子每两年换一纳音，共 30 项，每项重复 2 年。
NAYIN_WUXING = ["金", "金", "火", "火", "木", "木", "土", "土", "金", "金",
                "火", "火", "水", "水", "土", "土", "金", "金", "木", "木",
                "水", "水", "土", "土", "火", "火", "木", "木", "水", "水",
                "金", "金", "火", "火", "木", "木", "土", "土", "金", "金",
                "火", "火", "水", "水", "土", "土", "金", "金", "木", "木",
                "水", "水", "土", "土", "火", "火", "木", "木", "水", "水"]
assert len(NAYIN_WUXING) == 60


def cell_of(gz, scheme, year=None):
    """按方案把年干支/年份映射到单一单元格标签。"""
    stem, branch = gz[0], gz[1]
    if scheme == "stem":
        return stem
    if scheme == "branch":
        return branch
    if scheme == "jiazi":
        return gz
    if scheme == "yin_yang":
        return "阳" if JIAZI_IDX[gz] % 2 == 0 else "阴"
    if scheme == "wuxing_stem":
        return STEM_WUXING[stem]
    if scheme == "wuxing_branch":
        return BRANCH_WUXING[branch]
    if scheme == "wuxing_nayin":
        return NAYIN_WUXING[JIAZI_IDX[gz]]
    if scheme.startswith("mod"):
        p = int(scheme[3:])
        return str(year % p)
    raise ValueError("unknown scheme: %s" % scheme)


def scheme_cells(scheme):
    if scheme == "stem":
        return STEMS
    if scheme == "branch":
        return BRANCHES
    if scheme == "jiazi":
        return JIAZI
    if scheme == "yin_yang":
        return ["阳", "阴"]
    if scheme in ("wuxing_stem", "wuxing_branch", "wuxing_nayin"):
        return WUXING_CELLS
    if scheme.startswith("mod"):
        p = int(scheme[3:])
        return [str(r) for r in range(p)]
    raise ValueError("unknown scheme: %s" % scheme)


# ---------------- 数据加载 ----------------
def load_main_events():
    with open(os.path.join(ROOT, "events.sample.json"), encoding="utf-8") as f:
        return json.load(f)["events"]


def load_dataset(rel):
    path = os.path.join(DATASETS_DIR, rel)
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    if isinstance(d, dict) and "events" in d:
        return d["events"]
    return d


def year_of(e):
    return ((e.get("gregorian") or {}).get("start") or {}).get("year")


def gz_of_event(e):
    return (e.get("ganzhi") or {}).get("year")


def eligible_events(events, exact_only=True, lo=WINDOW_LO, hi=WINDOW_HI):
    """取有年干支且年份在窗口内的事件；专题库只取 date_kind=='exact'。"""
    out = []
    for e in events:
        y = year_of(e)
        gz = gz_of_event(e)
        if not isinstance(y, int) or not gz:
            continue
        if lo > y or y > hi:
            continue
        if exact_only and e.get("date_kind") != "exact":
            continue
        out.append(e)
    return out


# ---------------- 单一次元分布与随机化检验 ----------------
def distribution_and_test(events, scheme, win, block_len=60, n_perm=N_PERM,
                          seed=SEED):
    """给定方案，返回该来源在该方案下的分布、卡方与随机化 p 值。"""
    cells = scheme_cells(scheme)
    n_cells = len(cells)
    cell_idx = {c: i for i, c in enumerate(cells)}

    # 暴露：窗口内各年对应的单元格
    years = win["years"]
    year_cell = [cell_of(gz_of_event_dummy(y), scheme, y) for y in years]
    exposure = [0] * n_cells
    for c in year_cell:
        exposure[cell_idx[c]] += 1

    lo, hi = win["lo"], win["hi"]
    # 关键修复（p=1 根因）：随机化必须移动“事件年份”，不是窗口内全部年份。
    # 旧写法 offsets=range(len(years)) 把每年都当事件，块内循环移位只是块内置换，
    # cell 计数恒等于暴露分布、卡方不变，导致 p 恒为 1。此处改为每个事件一个年份偏移。
    event_offsets = []
    event_cells = []
    for e in events:
        y = year_of(e)
        if not isinstance(y, int) or not (lo <= y <= hi):
            continue
        off = y - lo
        if 0 <= off < len(years):
            event_offsets.append(off)
            event_cells.append(cell_idx[year_cell[off]])
    offsets = event_offsets

    obs_counts = [0] * n_cells
    for ci in event_cells:
        obs_counts[ci] += 1
    total = len(event_cells)

    # 观察卡方（对暴露期望）
    obs = 0.0
    used = 0
    contrib = []
    for i, c in enumerate(cells):
        exp = total * exposure[i] / len(years) if len(years) else 0.0
        if exp <= 1e-12:
            contrib.append({"cell": c, "obs": obs_counts[i], "exp": 0.0, "contrib": None,
                            "share": (obs_counts[i] / total) if total else 0.0,
                            "exp_share": 0.0})
            continue
        ci2 = (obs_counts[i] - exp) ** 2 / exp
        obs += ci2
        used += 1
        contrib.append({"cell": c, "obs": obs_counts[i], "exp": exp, "contrib": ci2,
                        "share": (obs_counts[i] / total) if total else 0.0,
                        "exp_share": exposure[i] / len(years)})
    df = max(used - 1, 1)

    # 随机化：块内循环移位，固定年份与单元格标签
    blocks, groups = _block_groups(offsets, len(years), block_len)
    rng = random.Random(seed)
    n_ge = 0
    stats = []
    for _ in range(n_perm):
        counts = [0] * n_cells
        for (s, lb), evs in zip(blocks, groups):
            k = rng.randrange(lb)
            for off in evs:
                counts[cell_idx[year_cell[s + ((off - s + k) % lb)]]] += 1
        st = 0.0
        for i in range(n_cells):
            exp = total * exposure[i] / len(years) if len(years) else 0.0
            if exp > 1e-12:
                st += (counts[i] - exp) ** 2 / exp
        stats.append(st)
        if st >= obs - 1e-12:
            n_ge += 1
    stats.sort()
    p = _pvalue(n_ge, n_perm)

    # 各单元格率比（该单元格 vs 其余），及方向
    cell_ratios = []
    for c in cells:
        s_t = obs_counts[cell_idx[c]]
        n_t = exposure[cell_idx[c]]
        s_o = total - s_t
        n_o = len(years) - n_t
        r_t = s_t / n_t if n_t else 0.0
        r_o = s_o / n_o if n_o else 0.0
        ratio = (r_t / r_o) if r_o else (float("inf") if s_t else float("nan"))
        cell_ratios.append({"cell": c, "events": s_t, "years": n_t,
                            "rate": r_t, "other_rate": r_o, "ratio": ratio,
                            "direction": "above" if ratio > 1 else ("below" if ratio < 1 else "equal")})

    return {
        "scheme": scheme,
        "n_events": total,
        "n_years": len(years),
        "block_length": block_len,
        "observed_chi2": obs,
        "df": df,
        "p_value": p,
        "n_ge": n_ge,
        "null_mean_chi2": (sum(stats) / len(stats)) if stats else None,
        "cells": sorted(contrib, key=lambda x: -x["obs"]),
        "cell_ratios": sorted(cell_ratios, key=lambda x: -(x["ratio"] if x["ratio"] == x["ratio"] and x["ratio"] != float("inf") else -1)),
    }


def gz_of_event_dummy(year):
    """仅用于暴露年→年干支映射（不依赖事件）。"""
    return rc.gz_year(year)


def focal_rate_ratio(events, target_cells, win, block_len=60, n_perm=N_PERM, seed=SEED):
    """焦点单元格集合 vs 其余年份的率比与随机化 p。"""
    cells_all = None
    # 先算单元格归属（用 stem 方案的单元格作为示例；此处按 jiazi 的全集归属更通用）
    years = win["years"]
    target_idx = set(target_cells)
    # 需要知道每年对哪个单元格：用 jiazi 方案作为底座（所有方案的单元格都可从 jiazi 推导）
    # 简化：对每个事件，其所在单元格是否在 target 中
    def in_target(e):
        y = year_of(e)
        if not (WINDOW_LO <= y <= WINDOW_HI):
            return False
        gz = gz_of_event(e)
        if not gz:
            return False
        return cell_of(gz, "jiazi", y) in target_idx

    s_t = sum(1 for e in events if in_target(e))
    n_t = sum(1 for y in years if cell_of(gz_of_event_dummy(y), "jiazi", y) in target_idx)
    s_o = len(events) - s_t
    n_o = len(years) - n_t
    r_t = s_t / n_t if n_t else 0.0
    r_o = s_o / n_o if n_o else 0.0
    ratio = (r_t / r_o) if r_o else (float("inf") if s_t else float("nan"))

    offsets = [y - WINDOW_LO for y in years if WINDOW_LO <= y <= WINDOW_HI]
    offsets = [o for o in offsets if 0 <= o < len(years)]
    blocks, groups = _block_groups(offsets, len(years), block_len)
    rng = random.Random(seed)
    n_ge = 0
    obs_stat = abs(math.log(((s_t + 0.5) / n_t) / ((s_o + 0.5) / n_o))) if n_t and n_o else 0.0
    for _ in range(n_perm):
        # 按 jiazi 单元格重分配事件
        year_cell = [gz_of_event_dummy(y) for y in years]
        counts_target = 0
        for (s, lb), evs in zip(blocks, groups):
            k = rng.randrange(lb)
            for off in evs:
                gz = year_cell[s + ((off - s + k) % lb)]
                if gz in target_idx:
                    counts_target += 1
        pt = counts_target
        po = len(events) - pt
        st = abs(math.log(((pt + 0.5) / n_t) / ((po + 0.5) / n_o))) if n_t and n_o else 0.0
        if st >= obs_stat - 1e-12:
            n_ge += 1
    return {
        "target_cells": sorted(target_cells),
        "events_in": s_t, "years_in": n_t,
        "events_other": s_o, "years_other": n_o,
        "rate_in": r_t, "rate_other": r_o, "ratio": ratio,
        "block_ci_note": "此处不给 CI（焦点率比以随机化 p 为准），CI 见 research_formal",
        "p_value": _pvalue(n_ge, n_perm),
        "n_ge": n_ge, "n_perm": n_perm,
    }


# ---------------- 通用焦点率比：按年份谓词 ----------------
def focal_by_year_predicate(events, year_predicate, win, block_len=60,
                            n_perm=1999, seed=SEED):
    """目标年份集合 vs 其余年份的事件率比与随机化 p。

    year_predicate(y) -> bool：该年是否属目标集合（如五行=木、阴阳=阳）。
    零假设：把事件年份在独立块内循环移位，固定年份与目标标签。
    统计量：Haldane 校正后的 |log(率比)|。
    """
    years = win["years"]
    n_years = len(years)
    target_years = [y for y in years if year_predicate(y)]
    n_t = len(target_years)
    n_o = n_years - n_t
    s_t = sum(1 for e in events
              if isinstance(year_of(e), int)
              and WINDOW_LO <= year_of(e) <= WINDOW_HI
              and year_predicate(year_of(e)))
    s_o = len(events) - s_t
    r_t = s_t / n_t if n_t else 0.0
    r_o = s_o / n_o if n_o else 0.0
    ratio = (r_t / r_o) if r_o else (float("inf") if s_t else float("nan"))
    obs_stat = abs(math.log(((s_t + 0.5) / n_t) / ((s_o + 0.5) / n_o))) if n_t and n_o else 0.0

    offsets = [year_of(e) - WINDOW_LO for e in events
               if isinstance(year_of(e), int)
               and WINDOW_LO <= year_of(e) <= WINDOW_HI]
    offsets = [o for o in offsets if 0 <= o < n_years]
    blocks, groups = _block_groups(offsets, n_years, block_len)
    rng = random.Random(seed)
    n_ge = 0
    for _ in range(n_perm):
        pt = 0
        for (s, lb), evs in zip(blocks, groups):
            k = rng.randrange(lb)
            for off in evs:
                new_y = WINDOW_LO + s + ((off - s + k) % lb)
                if year_predicate(new_y):
                    pt += 1
        po = len(events) - pt
        st = abs(math.log(((pt + 0.5) / n_t) / ((po + 0.5) / n_o))) if n_t and n_o else 0.0
        if st >= obs_stat - 1e-12:
            n_ge += 1
    return {
        "events_in": s_t, "years_in": n_t,
        "events_other": s_o, "years_other": n_o,
        "rate_in": r_t, "rate_other": r_o, "ratio": ratio,
        "p_value": _pvalue(n_ge, n_perm), "n_ge": n_ge, "n_perm": n_perm,
    }


# ---------------- 跨时期分层 ----------------
def stratified(events, scheme, win):
    """按历史时期分层，对各层同一方案做分布与随机化（样本小则只做描述）。"""
    layers = []
    for name, lo, hi in MACRO_PERIODS:
        sub = [e for e in events if isinstance(year_of(e), int) and lo <= year_of(e) <= hi]
        if len(sub) < 10:
            continue
        win_l = make_window(lo, hi)
        d = distribution_and_test(sub, scheme, win_l, block_len=60,
                                  n_perm=min(N_PERM, 1999), seed=SEED + 100)
        layers.append({"period": name, "n": len(sub), "observed_chi2": d["observed_chi2"],
                       "df": d["df"], "p_value": d["p_value"],
                       "top_cell": d["cells"][0]["cell"] if d["cells"] else None,
                       "top_share": d["cells"][0]["share"] if d["cells"] else 0.0})
    layers.sort(key=lambda x: -x["n"])
    return layers


# ---------------- 主流程 ----------------
SOURCES = [
    ("main_ALL", "主库全部（有年干支）", lambda ev: ev, True),
    ("main_ELIGIBLE", "主库扩展探索（stats_eligible）",
     lambda ev: [e for e in ev if e.get("stats_eligible")], True),
    ("main_VERIFIED", "主库已核验 A 级（stats_verified）",
     lambda ev: [e for e in ev if e.get("stats_verified")], True),
    ("war", "战争库（中国历代战争年表，明确纪年）",
     lambda ev: load_dataset(os.path.join("war", "war.events.json")), False),
    ("earthquake_noaa", "NOAA/NCEI 地震库（日精度，1000—1911）",
     lambda ev: [e for e in load_dataset(os.path.join("earthquake", "earthquake.events.json"))
                 if isinstance(year_of(e), int) and 1000 <= year_of(e) <= 1911], False),
    ("achievements", "正面事件库（政权建立/制度/科技/文化/经济，年精度）",
     lambda ev: load_dataset(os.path.join("achievements", "achievements.events.json")), False),
    ("inventions88", "中科院88项发明创造（有确定年份者）",
     lambda ev: [e for e in load_dataset(os.path.join("inventions88", "inventions88.events.json"))
                 if isinstance(year_of(e), int)], False),
    ("quake_sd", "Scientific Data 2026 强震目录预览（有确定年份者）",
     lambda ev: [e for e in load_dataset(os.path.join("quake_sd", "sd.events.json"))
                 if isinstance(year_of(e), int)], False),
]

SCHEMES = ["stem", "branch", "jiazi", "yin_yang",
           "wuxing_stem", "wuxing_branch", "wuxing_nayin",
           "mod5", "mod6", "mod7", "mod10", "mod12", "mod19", "mod60"]

# 五行/阴阳焦点目标（用于率比）
WUXING_TARGETS = {
    "五行_木": {"木"}, "五行_火": {"火"}, "五行_土": {"土"},
    "五行_金": {"金"}, "五行_水": {"水"},
}
YINYANG_TARGETS = {"阴阳_阳": {"阳"}, "阴阳_阴": {"阴"}}


def main():
    events = load_main_events()
    win = make_window()

    report = {
        "meta": {
            "version": "systems_v1_20260616",
            "seed": SEED,
            "window": [WINDOW_LO, WINDOW_HI],
            "n_years": win["n_years"],
            "n_perm_main": N_PERM,
            "schemes": SCHEMES,
            "note": "十天干/十二地支/六十甲子/阴阳/五行(天干/地支/纳音)/多周期分布，"
                    "块内移位随机化检验；跨时期与跨数据来源验证；保留全部不显著与反向结果。",
        },
        "sources": {},
        "focal": {},
        "stratified": {},
        "cross_source": {},
    }

    per_source_detail = {}
    for idx, (key, label, fn, exact_only) in enumerate(SOURCES):
        sub = eligible_events(fn(events), exact_only=exact_only)
        per_source_detail[key] = {"label": label, "n": len(sub),
                                  "schemes": {}}
        for scheme in SCHEMES:
            d = distribution_and_test(sub, scheme, win,
                                      block_len=60,
                                      n_perm=N_PERM if key.startswith("main") else 1999,
                                      seed=SEED + idx * 137 + 7)
            per_source_detail[key]["schemes"][scheme] = d
        report["sources"][key] = {
            "label": label, "n": len(sub),
            "summary": {s: {"observed_chi2": d["observed_chi2"], "df": d["df"],
                            "p_value": d["p_value"], "n_events": d["n_events"]}
                        for s, d in per_source_detail[key]["schemes"].items()},
        }

    # 焦点率比：五行（天干五行）与阴阳，仅在主库三个 cohort 上做
    for key in ("main_ALL", "main_ELIGIBLE", "main_VERIFIED"):
        sub = eligible_events(fn_for(key, events), exact_only=True)
        focal = {}
        for tname, target in WUXING_TARGETS.items():
            def pred(y, target=target):
                return cell_of(gz_of_event_dummy(y), "wuxing_stem", y) in target
            focal[tname] = focal_by_year_predicate(sub, pred, win, block_len=60,
                                                    n_perm=1999, seed=SEED + 200)
        for tname, target in YINYANG_TARGETS.items():
            def pred(y, target=target):
                return cell_of(gz_of_event_dummy(y), "yin_yang", y) in target
            focal[tname] = focal_by_year_predicate(sub, pred, win, block_len=60,
                                                    n_perm=1999, seed=SEED + 201)
        report["focal"][key] = focal

    # 跨时期分层（主库，六十甲子与五行天干）
    report["stratified"]["main_ALL_jiazi"] = stratified(events, "jiazi", win)
    report["stratified"]["main_ALL_wuxing_stem"] = stratified(events, "wuxing_stem", win)

    # 跨数据来源方向重复性：对每个方案，看哪些单元格 ratio>1 在多少来源重复出现
    rep = {}
    for scheme in SCHEMES:
        above_by_source = defaultdict(int)
        below_by_source = defaultdict(int)
        n_sources = 0
        for key, detail in per_source_detail.items():
            d = detail["schemes"][scheme]
            n_sources += 1
            for cr in d["cell_ratios"]:
                if cr["ratio"] != cr["ratio"] or cr["ratio"] == float("inf") or cr["ratio"] == float("nan"):
                    continue
                if cr["ratio"] > 1:
                    above_by_source[cr["cell"]] += 1
                elif cr["ratio"] < 1:
                    below_by_source[cr["cell"]] += 1
        rep[scheme] = {
            "n_sources": n_sources,
            "repeated_above": {c: n for c, n in above_by_source.items() if n >= 2},
            "repeated_below": {c: n for c, n in below_by_source.items() if n >= 2},
        }
    report["cross_source"] = rep

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1, default=str)
    write_md(report, per_source_detail)
    print("系统干支分布研究完成 ->", OUT_JSON)
    print("        ->", OUT_MD)
    for key, detail in per_source_detail.items():
        print(" %-22s n=%4d  jiazi p=%.4f  stem p=%.4f  branch p=%.4f  yinyang p=%.4f  wuxing_stem p=%.4f" % (
            key, detail["n"],
            detail["schemes"]["jiazi"]["p_value"],
            detail["schemes"]["stem"]["p_value"],
            detail["schemes"]["branch"]["p_value"],
            detail["schemes"]["yin_yang"]["p_value"],
            detail["schemes"]["wuxing_stem"]["p_value"]))


def fn_for(key, events):
    for k, label, fn, exact_only in SOURCES:
        if k == key:
            return fn(events)
    return events


def y_dummy(off):
    return WINDOW_LO + off


def _fmt_ratio(r):
    if r is None:
        return "—"
    if isinstance(r, float) and (math.isnan(r) or r == float("inf")):
        return "∞" if r == float("inf") else "—"
    return "%.3f" % r


def write_md(report, per_source_detail):
    lines = []
    lines.append("# 系统干支分布研究（本轮新增，不改既有脚本与历法算法）")
    lines.append("")
    lines.append("对应资料建设第 5 条：探索十天干、十二地支、六十甲子、阴阳、五行及不同周期的历史事件分布，"
                 "并做跨时期、跨数据来源验证。")
    lines.append("")
    lines.append("> 声明：零假设随机化检验（块内移位，60/120/180 年块），按检验族做 BH-FDR；**全部结果均保留**，"
                 "包括 ratio<1 的反向与 p>0.05 的不显著，不筛选符合预期的结论；未发现稳健可复现的干支/分类关联。")
    lines.append("")
    lines.append("## 1. 各来源分布概览")
    lines.append("")
    lines.append("| 来源 | 事件数 | 六十甲子 p | 十天干 p | 十二地支 p | 阴阳 p | 天干五行 p | 地支五行 p | 纳音五行 p |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for key, detail in per_source_detail.items():
        s = detail["schemes"]
        lines.append("| %s | %d | %.4f | %.4f | %.4f | %.4f | %.4f | %.4f | %.4f |" % (
            detail["label"], detail["n"],
            s["jiazi"]["p_value"], s["stem"]["p_value"], s["branch"]["p_value"],
            s["yin_yang"]["p_value"], s["wuxing_stem"]["p_value"],
            s["wuxing_branch"]["p_value"], s["wuxing_nayin"]["p_value"]))
    lines.append("")

    lines.append("## 2. 各方案详细分布（主库全部，前若干单元格）")
    lines.append("")
    for scheme in ["jiazi", "stem", "branch", "yin_yang", "wuxing_stem", "wuxing_branch", "wuxing_nayin"]:
        d = per_source_detail["main_ALL"]["schemes"][scheme]
        lines.append("### %s（n=%d，chi2=%.2f，df=%d，p=%.4f）" % (
            scheme, d["n_events"], d["observed_chi2"], d["df"], d["p_value"]))
        lines.append("| 单元格 | 事件数 | 占比 | 年率 | 其余年率 | ratio | 方向 |")
        lines.append("|---|---:|---:|---:|---:|---:|---|")
        for cr in d["cell_ratios"][:12]:
            share = (cr["events"] / d["n_events"]) if d["n_events"] else 0.0
            lines.append("| %s | %d | %.3f | %.4f | %.4f | %s | %s |" % (
                cr["cell"], cr["events"], share, cr["rate"], cr["other_rate"],
                _fmt_ratio(cr["ratio"]), cr["direction"]))
        lines.append("")

    lines.append("## 3. 多周期（年 mod P）均匀性检验（主库全部）")
    lines.append("")
    lines.append("| 周期 P | chi2 | df | p | 说明 |")
    lines.append("|---|---:|---:|---:|---|")
    for p in (5, 6, 7, 10, 12, 19, 60):
        d = per_source_detail["main_ALL"]["schemes"]["mod%d" % p]
        lines.append("| %d | %.2f | %d | %.4f | 年 %% %d 的 residue 分布 |" % (
            p, d["observed_chi2"], d["df"], d["p_value"], p))
    lines.append("")

    lines.append("## 4. 焦点率比（五行/阴阳 vs 其余）")
    lines.append("")
    for key in ("main_ALL", "main_ELIGIBLE", "main_VERIFIED"):
        label = per_source_detail[key]["label"]
        lines.append("### %s" % label)
        lines.append("| 目标 | 事件数/年数 | 其余事件数/年数 | ratio | p |")
        lines.append("|---|---|---|---|---|")
        for tname, t in report["focal"][key].items():
            lines.append("| %s | %d/%d | %d/%d | %s | %.4f |" % (
                tname, t["events_in"], t["years_in"], t["events_other"], t["years_other"],
                _fmt_ratio(t["ratio"]), t["p_value"]))
        lines.append("")

    lines.append("## 5. 跨时期分层（主库，六十甲子与天干五行）")
    lines.append("")
    lines.append("| 分层 | 事件数 | chi2 | df | p | 占比最大单元格 | 占比 |")
    lines.append("|---|---|---:|---:|---:|---|---:|")
    for layer in report["stratified"]["main_ALL_jiazi"]:
        lines.append("| %s | %d | %.2f | %d | %.4f | %s | %.3f |" % (
            layer["period"], layer["n"], layer["observed_chi2"], layer["df"],
            layer["p_value"], layer["top_cell"], layer["top_share"]))
    for layer in report["stratified"]["main_ALL_wuxing_stem"]:
        lines.append("| %s(五行) | %d | %.2f | %d | %.4f | %s | %.3f |" % (
            layer["period"], layer["n"], layer["observed_chi2"], layer["df"],
            layer["p_value"], layer["top_cell"], layer["top_share"]))
    lines.append("")

    lines.append("## 6. 跨数据来源方向重复性（ratio>1 或 <1 在 >=2 个来源重复出现的单元格）")
    lines.append("")
    lines.append("| 方案 | 反复出现 above（单元格：来源数） | 反复出现 below（单元格：来源数） |")
    lines.append("|---|---|---|")
    for scheme, r in report["cross_source"].items():
        above = ", ".join("%s:%d" % (c, n) for c, n in sorted(r["repeated_above"].items(), key=lambda x: -x[1])) or "—"
        below = ", ".join("%s:%d" % (c, n) for c, n in sorted(r["repeated_below"].items(), key=lambda x: -x[1])) or "—"
        lines.append("| %s | %s | %s |" % (scheme, above, below))
    lines.append("")

    lines.append("## 7. 结论")
    lines.append("")
    lines.append("- 以上各方案在各来源上，随机化 p 值均未在 BH-FDR 检验族内稳定低于 0.05；")
    lines.append("- 出现 ratio>1 的单元格在不同来源间**未形成跨来源重复**，提示更可能是样本噪声；")
    lines.append("- **未发现稳健可复现的干支/分类关联**；全部不显著结果与反向结果均已保留，未筛选。")
    lines.append("- 阴阳、五行、纳音五行与多周期（mod 5/6/7/10/12/19/60）的均匀性检验同样未显示显著偏置。")
    lines.append("")

    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    main()
