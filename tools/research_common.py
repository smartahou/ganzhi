# -*- coding: utf-8 -*-
"""干支统计研究的共享工具（零依赖，固定随机种子可复算）。

本模块集中实现 2026-06-16 审计后确认的正确方法：

- 零假设随机化检验：固定年份与干支标签，把年度事件计数序列在**独立时间块**内
  随机循环移位（块长 60/120/180 年），从而在保留“同年/邻年事件聚簇”的同时
  打断“事件—干支”关联。原 `global_chi2_block()` 把 C[i] 与 G[i] 绑定重采样，
  只能复现观察值，不能作为无关联检验，本模块不再提供该错误用法。
- 年份块自助（block bootstrap）：仅用于率比的不确定区间，不直接当作 p 值。
- BH-FDR：按**检验族**分别校正；不同族的 q 值不可互相套用。
- 模拟校准：无关联 / 弱关联 / 强关联场景下的假阳性率与检验力。

依赖仅为 Python 标准库与仓库内 `tools/ganzhi.py`（历法算法本轮未改动）。
"""
import math
import random
from collections import Counter

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from ganzhi import year_ganzhi  # noqa: E402

STEMS = list("甲乙丙丁戊己庚辛壬癸")
BRANCHES = list("子丑寅卯辰巳午未申酉戌亥")
JIAZI = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]
JIAZI_IDX = {g: i for i, g in enumerate(JIAZI)}

# 主研究窗口：前 841 年（天文计年 -840）至 2022 年。
WINDOW_LO, WINDOW_HI = -840, 2022
WINDOW_YEARS = WINDOW_HI - WINDOW_LO + 1

SEED = 20260616
BLOCK_CI = 47          # 仅用于率比区间：约 60 年周期 0.78 倍且非 60 整数倍
NBOOT = 4000           # 块自助重采样次数
PERM_BLOCKS = (60, 120, 180)   # 零假设随机化块长
N_PERM = 9999          # 每个主检验的随机化次数（≥9999）
ALPHA = 0.05

FOCAL_TARGETS = {
    "丙午": {"丙午"},
    "丁未": {"丁未"},
    "丙午丁未": {"丙午", "丁未"},
}


def gz_year(y):
    """公历年 -> 年干支（沿用仓库现有历法算法）。"""
    return year_ganzhi(y)[0]


def gz_of_event(e):
    return (e.get("ganzhi") or {}).get("year")


def year_of(e):
    return ((e.get("gregorian") or {}).get("start") or {}).get("year")


def idnum(e):
    try:
        return int(str(e.get("id", "")).split("-")[1])
    except (IndexError, ValueError):
        return None


def make_window(lo=WINDOW_LO, hi=WINDOW_HI):
    """返回窗口内逐年干支标签、甲子索引与暴露年计数。"""
    years = list(range(lo, hi + 1))
    labels = [gz_year(y) for y in years]
    gidx = [JIAZI_IDX[g] for g in labels]
    exposure = Counter(labels)
    return {"lo": lo, "hi": hi, "n_years": len(years),
            "years": years, "labels": labels, "gidx": gidx,
            "exposure": exposure}


def event_offsets(events, lo=WINDOW_LO, hi=WINDOW_HI):
    """事件年份转为窗口内偏移；窗口外事件被排除（并可由调用方统计）。"""
    out = []
    for e in events:
        y = year_of(e)
        if isinstance(y, int) and lo <= y <= hi:
            out.append(y - lo)
    return out


def chi2_counts(counts, exposure, n_years, cells=JIAZI):
    """六十甲子计数对“暴露年占比”期望的卡方统计量。"""
    total = sum(counts)
    chi = 0.0
    for i, g in enumerate(cells):
        exp = total * exposure.get(g, 0) / n_years if n_years else 0.0
        if exp > 0:
            chi += (counts[i] - exp) ** 2 / exp
    return chi


def _block_groups(offsets, n_years, block_len):
    """把窗口切成连续、互不重叠的块，并把事件偏移分到各块。

    返回 [(start, block_len_actual), ...] 与每块内的事件偏移列表。
    """
    blocks = []
    for s in range(0, n_years, block_len):
        blocks.append((s, min(block_len, n_years - s)))
    groups = [[] for _ in blocks]
    for off in offsets:
        groups[off // block_len].append(off)
    return blocks, groups


def _pvalue(n_ge, n_perm):
    # 标准保守估计，避免 p=0；与外部复算的差异在蒙特卡洛误差内。
    return (n_ge + 1) / (n_perm + 1)


def permutation_global(offsets, block_len, n_perm=N_PERM, seed=SEED,
                       lo=WINDOW_LO, hi=WINDOW_HI, win=None):
    """六十甲子全局均匀性的零假设随机化检验。

    零假设：事件年份与干支无关联，但保留事件在时间上的聚簇。
    做法：固定年份与干支标签；把窗口切成连续独立块；每块独立抽取一个
    循环移位量 k，把该块内的事件年份整体循环移动 k 年；重新计算卡方。
    p = 随机化卡方 >= 观察卡方的比例。
    """
    win = win or make_window(lo, hi)
    n_years = win["n_years"]
    gidx = win["gidx"]
    exposure = win["exposure"]
    offsets = [o for o in offsets if 0 <= o < n_years]
    blocks, groups = _block_groups(offsets, n_years, block_len)

    obs_counts = [0] * 60
    for off in offsets:
        obs_counts[gidx[off]] += 1
    obs = chi2_counts(obs_counts, exposure, n_years)

    rng = random.Random(seed)
    n_ge = 0
    stats = []
    for _ in range(n_perm):
        counts = [0] * 60
        for (s, lb), evs in zip(blocks, groups):
            k = rng.randrange(lb)
            for off in evs:
                counts[gidx[s + ((off - s + k) % lb)]] += 1
        st = chi2_counts(counts, exposure, n_years)
        stats.append(st)
        if st >= obs - 1e-12:
            n_ge += 1
    stats.sort()
    return {
        "test": "block_shift_randomization_global_60jiazi",
        "block_length": block_len,
        "n_perm": n_perm,
        "n_blocks": len(blocks),
        "n_events": len(offsets),
        "observed_chi2": obs,
        "p_value": _pvalue(n_ge, n_perm),
        "n_ge": n_ge,
        "null_mean_chi2": sum(stats) / len(stats) if stats else None,
        "null_q95_chi2": stats[int(0.95 * (len(stats) - 1))] if stats else None,
    }


def _haldane_log_rr(s_t, n_t, s_o, n_o):
    return math.log(((s_t + 0.5) / n_t) / ((s_o + 0.5) / n_o))


def permutation_focal(offsets, target_set, block_len=60, n_perm=N_PERM,
                      seed=SEED, lo=WINDOW_LO, hi=WINDOW_HI, win=None):
    """焦点干支（丙午/丁未/合并）率比的零假设随机化检验。

    统计量：Haldane 校正后的 |log(率比)|；随机化方案同全局检验。
    同时返回未校正的观察率比与事件/年数，便于报告。
    """
    win = win or make_window(lo, hi)
    n_years = win["n_years"]
    gidx = win["gidx"]
    exposure = win["exposure"]
    labels = win["labels"]
    offsets = [o for o in offsets if 0 <= o < n_years]
    target_idx = {JIAZI_IDX[g] for g in target_set}
    n_t = sum(exposure.get(g, 0) for g in target_set)
    n_o = n_years - n_t

    s_t = sum(1 for off in offsets if gidx[off] in target_idx)
    s_o = len(offsets) - s_t
    ratio = ((s_t / n_t) / (s_o / n_o)) if n_t and n_o and s_o else (float("inf") if s_t else float("nan"))
    obs_stat = _haldane_log_rr(s_t, n_t, s_o, n_o)

    blocks, groups = _block_groups(offsets, n_years, block_len)
    rng = random.Random(seed)
    n_ge = 0
    for _ in range(n_perm):
        counts = [0] * 60
        for (s, lb), evs in zip(blocks, groups):
            k = rng.randrange(lb)
            for off in evs:
                counts[gidx[s + ((off - s + k) % lb)]] += 1
        pt = sum(counts[i] for i in target_idx)
        po = len(offsets) - pt
        st = abs(_haldane_log_rr(pt, n_t, po, n_o))
        if st >= abs(obs_stat) - 1e-12:
            n_ge += 1
    return {
        "test": "block_shift_randomization_focal_rate_ratio",
        "block_length": block_len,
        "n_perm": n_perm,
        "n_events": len(offsets),
        "events_in": s_t,
        "years_in": n_t,
        "events_other": s_o,
        "years_other": n_o,
        "rate_in": (s_t / n_t) if n_t else None,
        "rate_other": (s_o / n_o) if n_o else None,
        "ratio": ratio,
        "p_value": _pvalue(n_ge, n_perm),
        "n_ge": n_ge,
        "statistic": "abs_log_haldane_rate_ratio",
    }


def permutation_focal_multi(offsets, target_sets, block_len=60, n_perm=N_PERM,
                            seed=SEED, lo=WINDOW_LO, hi=WINDOW_HI, win=None):
    """一次随机化同时检验多个焦点目标（丙午/丁未/合并），共享移位抽样。"""
    win = win or make_window(lo, hi)
    n_years = win["n_years"]
    gidx = win["gidx"]
    exposure = win["exposure"]
    offsets = [o for o in offsets if 0 <= o < n_years]
    blocks, groups = _block_groups(offsets, n_years, block_len)
    n_events = len(offsets)

    prep = {}
    for name, target_set in target_sets.items():
        idx = {JIAZI_IDX[g] for g in target_set}
        n_t = sum(exposure.get(g, 0) for g in target_set)
        n_o = n_years - n_t
        s_t = sum(1 for off in offsets if gidx[off] in idx)
        s_o = n_events - s_t
        ratio = ((s_t / n_t) / (s_o / n_o)) if n_t and n_o and s_o else (
            float("inf") if s_t else float("nan"))
        prep[name] = {
            "idx": idx, "n_t": n_t, "n_o": n_o, "s_t": s_t, "s_o": s_o,
            "ratio": ratio, "obs_stat": abs(_haldane_log_rr(s_t, n_t, s_o, n_o)),
            "n_ge": 0,
        }

    rng = random.Random(seed)
    for _ in range(n_perm):
        counts = [0] * 60
        for (s, lb), evs in zip(blocks, groups):
            k = rng.randrange(lb)
            for off in evs:
                counts[gidx[s + ((off - s + k) % lb)]] += 1
        for name, d in prep.items():
            pt = sum(counts[i] for i in d["idx"])
            po = n_events - pt
            st = abs(_haldane_log_rr(pt, d["n_t"], po, d["n_o"]))
            if st >= d["obs_stat"] - 1e-12:
                d["n_ge"] += 1

    out = {}
    for name, d in prep.items():
        out[name] = {
            "test": "block_shift_randomization_focal_rate_ratio",
            "block_length": block_len,
            "n_perm": n_perm,
            "n_events": n_events,
            "events_in": d["s_t"],
            "years_in": d["n_t"],
            "events_other": d["s_o"],
            "years_other": d["n_o"],
            "rate_in": (d["s_t"] / d["n_t"]) if d["n_t"] else None,
            "rate_other": (d["s_o"] / d["n_o"]) if d["n_o"] else None,
            "ratio": d["ratio"],
            "p_value": _pvalue(d["n_ge"], n_perm),
            "n_ge": d["n_ge"],
            "statistic": "abs_log_haldane_rate_ratio",
        }
    return out


# ---------- 年份块自助：仅用于率比不确定区间 ----------
def year_series(events, lo, hi):
    cnt = Counter()
    for e in events:
        y = year_of(e)
        if isinstance(y, int) and lo <= y <= hi:
            cnt[y] += 1
    C = [cnt.get(y, 0) for y in range(lo, hi + 1)]
    G = [gz_year(y) for y in range(lo, hi + 1)]
    return C, G


def rate_ratio(C, G, target_set):
    n_t = n_o = s_t = s_o = 0
    for c, g in zip(C, G):
        if g in target_set:
            n_t += 1
            s_t += c
        else:
            n_o += 1
            s_o += c
    r_t = s_t / n_t if n_t else 0.0
    r_o = s_o / n_o if n_o else 0.0
    ratio = (r_t / r_o) if r_o else (float("inf") if r_t else float("nan"))
    return ratio, s_t, n_t, s_o, n_o


def block_bootstrap_ratio(C, G, target_set, B=NBOOT, L=BLOCK_CI, seed=SEED):
    """环形年份块自助：保留同年/邻年聚簇，给出率比的 95% 区间。

    注意：该区间是描述性不确定区间，**不是**无关联检验的 p 值。
    """
    n = len(C)
    if n == 0:
        return None
    CC = C + C
    TT = [1 if (g in target_set) else 0 for g in G]
    TT2 = TT + TT
    pre_c = [0] * (2 * n + 1)
    pre_t = [0] * (2 * n + 1)
    pre_tc = [0] * (2 * n + 1)
    for i in range(2 * n):
        pre_c[i + 1] = pre_c[i] + CC[i]
        pre_t[i + 1] = pre_t[i] + TT2[i]
        pre_tc[i + 1] = pre_tc[i] + TT2[i] * CC[i]
    rng = random.Random(seed)
    nblocks = (n + L - 1) // L
    boot = []
    for _ in range(B):
        s_t = s_o = n_t = n_o = 0
        for _b in range(nblocks):
            s = rng.randrange(n)
            e = s + L
            lb = pre_c[e] - pre_c[s]
            tb = pre_t[e] - pre_t[s]
            tcb = pre_tc[e] - pre_tc[s]
            n_t += tb
            s_t += tcb
            n_o += (L - tb)
            s_o += (lb - tcb)
        r_t = s_t / n_t if n_t else 0.0
        r_o = s_o / n_o if n_o else 0.0
        if r_o:
            boot.append(r_t / r_o)
    boot.sort()
    if not boot:
        return None

    def pct(p):
        return boot[min(len(boot) - 1, max(0, int(round(p * (len(boot) - 1)))))]

    return {"lo": pct(0.025), "hi": pct(0.975), "median": pct(0.5),
            "frac_ge1": sum(1 for b in boot if b >= 1) / len(boot)}


# ---------- BH-FDR ----------
def bh_fdr(pairs):
    """pairs: [(key, p), ...]；返回 {key: q}。每个检验族应单独调用。"""
    items = [(k, p) for k, p in pairs
             if p is not None and not (isinstance(p, float) and math.isnan(p))]
    items.sort(key=lambda x: x[1])
    m = len(items)
    q = {}
    prev = 1.0
    for rank in range(m, 0, -1):
        k, p = items[rank - 1]
        val = min(prev, p * m / rank)
        q[k] = val
        prev = val
    return q


# ---------- 历史时期分层 ----------
MACRO_PERIODS = [
    ("先秦(前841—前222)", -840, -222),
    ("秦汉(前221—220)", -221, 220),
    ("魏晋南北朝(221—589)", 221, 589),
    ("隋唐五代(590—960)", 590, 960),
    ("宋辽金元(961—1368)", 961, 1368),
    ("明清(1369—1911)", 1369, 1911),
    ("近现代(1912—2022)", 1912, 2022),
]


def macro_period(y):
    for name, lo, hi in MACRO_PERIODS:
        if lo <= y <= hi:
            return name
    return "窗口外"


# ---------- 模拟校准 ----------
def _clustered_years(rng, years, n, n_hotspots=12, spread=3):
    """时间聚簇但与干支无关的年份生成器。"""
    centers = rng.choices(years, k=n_hotspots)
    out = []
    for _ in range(n):
        if rng.random() < 0.5:
            out.append(rng.choice(years))
        else:
            c = rng.choice(centers)
            y = int(round(rng.gauss(c, spread)))
            out.append(min(years[-1], max(years[0], y)))
    return out


def simulate_calibration(n_events=400, reps=200, n_perm=499,
                         scenarios=("null_uniform", "null_clustered", "weak", "strong"),
                         block_lengths=PERM_BLOCKS, seed=SEED,
                         lo=WINDOW_LO, hi=WINDOW_HI):
    """无关联/弱关联/强关联模拟：验证假阳性率（FPR）与检验力（power）。

    - null_uniform：事件年份在窗口内独立均匀抽取（无关联）。
    - null_clustered：50% 均匀 + 50% 围绕随机热点的聚簇（无关联，但有时间聚簇）。
    - weak：丙午、丁未年权重 1.5（弱关联）。
    - strong：丙午、丁未年权重 4.0（强关联）。
    每个场景对每个块长重复 reps 次，记录 p<=0.05 的比例。
    """
    win = make_window(lo, hi)
    years = win["years"]
    target = {"丙午", "丁未"}
    weights = [1.5 if gz_year(y) in target else 1.0 for y in years]
    weights_strong = [4.0 if gz_year(y) in target else 1.0 for y in years]

    results = {}
    for scenario_idx, scenario in enumerate(scenarios):
        results[scenario] = {}
        for L in block_lengths:
            rng = random.Random(seed + scenario_idx * 7919 + L * 7)
            ps = []
            for rep in range(reps):
                if scenario == "null_uniform":
                    ys = rng.choices(years, k=n_events)
                elif scenario == "null_clustered":
                    ys = _clustered_years(rng, years, n_events)
                elif scenario == "weak":
                    ys = rng.choices(years, weights=weights, k=n_events)
                elif scenario == "strong":
                    ys = rng.choices(years, weights=weights_strong, k=n_events)
                else:
                    raise ValueError("unknown scenario: %s" % scenario)
                offsets = [y - lo for y in ys]
                res = permutation_global(offsets, L, n_perm=n_perm,
                                         seed=seed + rep * 1009 + L,
                                         lo=lo, hi=hi, win=win)
                ps.append(res["p_value"])
            rej = sum(1 for p in ps if p <= ALPHA)
            rate = rej / reps
            se = math.sqrt(rate * (1 - rate) / reps) if reps else None
            results[scenario][str(L)] = {
                "block_length": L,
                "reps": reps,
                "n_perm_per_rep": n_perm,
                "n_events": n_events,
                "alpha": ALPHA,
                "rejection_rate": rate,
                "monte_carlo_se": se,
                "mean_p": sum(ps) / len(ps),
                "min_p": min(ps),
                "max_p": max(ps),
            }
    return results
