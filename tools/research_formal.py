# -*- coding: utf-8 -*-
"""正式干支统计研究（v0.9.0 · 2026-06-16 审计后修复版）。

本次修复的核心方法问题：

1. 旧 `global_chi2_block()` 把事件计数 C[i] 与干支标签 G[i] 绑定重采样，
   零假设下无法打断“事件—干支”关联，不能作为无关联检验（极端模拟下仍 p=1）。
   本版保留年份块自助**仅用于率比区间**，不再用它作全局 p 值。
2. 新增零假设随机化检验：固定年份与干支，在连续独立时间块内随机循环移动
   年度事件序列，块长 60/120/180，主检验 9999 次随机化。
3. 增加无关联/弱关联/强关联模拟，报告假阳性率与检验力。
4. 按历史时期 × 事件类别分层检验，并按**检验族**分别做 BH-FDR。
5. 专题库（战争、NOAA 地震、1583—1911 地震）独立分析，不混入综合主库。
6. 所有报告数字由本脚本输出 JSON 自动生成。

不追求显著性、不预设干支有效或无效；保留未验证信号。
历法算法、主库架构与 UI 本轮均未改动。
"""
import os
import sys
import json
import math
import io
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import research_common as rc  # noqa: E402

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

STEMS = rc.STEMS
BRANCHES = rc.BRANCHES
JIAZI = rc.JIAZI

SEED = rc.SEED
WINDOW_LO, WINDOW_HI = rc.WINDOW_LO, rc.WINDOW_HI
PERM_BLOCKS = rc.PERM_BLOCKS
N_PERM = rc.N_PERM
ALPHA = rc.ALPHA
MIN_STRATUM_N = 30

COHORTS = ["ALL", "ELIGIBLE", "VERIFIED", "ORIG300", "NEW703"]
COHORT_LABEL = {
    "ALL": "全部（有年干支）",
    "ELIGIBLE": "扩展探索（stats_eligible）",
    "VERIFIED": "A级已核验（stats_verified）",
    "ORIG300": "原始300条",
    "NEW703": "新增703条",
}

GROUPS = ["天灾", "人祸", "文明", "综合"]
GROUP_OF_CAT = {
    "灾害": "天灾",
    "战争": "人祸",
    "文化": "文明", "科技": "文明", "经济": "文明", "改革": "文明",
}
GROUP_CATS = {
    "天灾": "灾害",
    "人祸": "战争",
    "文明": "文化/科技/经济/改革",
    "综合": "全部（含政治/外交/社会）",
}


# ---------- 数据 ----------
def load_events():
    with open(os.path.join(ROOT, "events.sample.json"), encoding="utf-8") as f:
        return json.load(f)["events"]


def load_dataset(rel):
    with open(os.path.join(ROOT, "datasets", rel), encoding="utf-8") as f:
        return json.load(f)["events"]


def score(e):
    return (e.get("evaluation") or {}).get("score")


def group_of(e):
    return GROUP_OF_CAT.get(e.get("category"))


def in_group(e, g):
    return True if g == "综合" else group_of(e) == g


def cohort_list(name, events):
    out = []
    for e in events:
        if not rc.gz_of_event(e):
            continue
        if name == "ALL":
            out.append(e)
        elif name == "ELIGIBLE" and e.get("stats_eligible"):
            out.append(e)
        elif name == "VERIFIED" and e.get("stats_verified"):
            out.append(e)
        elif name == "ORIG300" and rc.idnum(e) is not None and rc.idnum(e) <= 300:
            out.append(e)
        elif name == "NEW703" and rc.idnum(e) is not None and rc.idnum(e) > 300:
            out.append(e)
    return out


# ---------- 基础统计 ----------
def stats_cells(events, keyfn, cells):
    total = len(events)
    acc = {k: {"n": 0, "pos": 0, "neg": 0, "zero": 0, "nscored": 0, "ssum": 0.0}
           for k in cells}
    for e in events:
        k = keyfn(e)
        if k not in acc:
            continue
        d = acc[k]
        d["n"] += 1
        s = score(e)
        if s is not None:
            d["nscored"] += 1
            d["ssum"] += s
            if s > 0:
                d["pos"] += 1
            elif s < 0:
                d["neg"] += 1
            else:
                d["zero"] += 1
    out = {}
    for k in cells:
        d = acc[k]
        mean = (d["ssum"] / d["nscored"]) if d["nscored"] else None
        posneg = (d["pos"] / d["neg"]) if d["neg"] else (
            float("inf") if d["pos"] else None)
        out[k] = {
            "n": d["n"],
            "share": (d["n"] / total) if total else 0,
            "mean": mean,
            "pos": d["pos"],
            "neg": d["neg"],
            "zero": d["zero"],
            "nscored": d["nscored"],
            "posneg": posneg,
        }
    return out, total


def detail_for(events, win):
    st, total = stats_cells(events, lambda e: rc.gz_of_event(e)[0], STEMS)
    br, _ = stats_cells(events, lambda e: rc.gz_of_event(e)[1], BRANCHES)
    jz, _ = stats_cells(events, rc.gz_of_event, JIAZI)

    def chi_block(cell_stats, cells):
        obs = [cell_stats[k]["n"] for k in cells]
        frac = [win["exposure"].get(k, 0) / win["n_years"] for k in cells]
        chi = 0.0
        used = 0
        for o, p in zip(obs, frac):
            exp = total * p
            if exp <= 1e-9:
                continue
            used += 1
            chi += (o - exp) ** 2 / exp
        df = max(used - 1, 1)
        return {
            "chi2": chi,
            "df": df,
            "p": chi2_sf(chi, df),
            "V": (math.sqrt(chi / (total * (used - 1))) if total and used > 1 else None),
        }

    return {
        "n": total,
        "stem": st,
        "branch": br,
        "jz": jz,
        "chi2_stem": chi_block(st, STEMS),
        "chi2_branch": chi_block(br, BRANCHES),
        "chi2_jz": chi_block(jz, JIAZI),
    }


def chi2_sf(x, df):
    """卡方尾概率（零依赖，正则化上不完全伽马）。"""
    if df <= 0:
        return float("nan")
    return _gammainc_upper_reg(df / 2.0, x / 2.0)


def _gammainc_upper_reg(s, x):
    if s <= 0 or x < 0:
        return float("nan")
    if x == 0.0:
        return 1.0
    if x < s + 1.0:
        term = 1.0 / s
        total = term
        n = 0
        while True:
            n += 1
            term *= x / (s + n)
            total += term
            if abs(term) < abs(total) * 1e-15 or n > 100000:
                break
        p = math.exp(-x + s * math.log(x) - math.lgamma(s)) * total
        return max(0.0, min(1.0, 1.0 - p))
    b = x + 1.0 - s
    c = 1e300
    d = 1.0 / b
    h = d
    for i in range(1, 100000):
        an = -i * (i - s)
        b += 2.0
        d = an * d + b
        if abs(d) < 1e-300:
            d = 1e-300
        c = b + an / c
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    q = math.exp(-x + s * math.log(x) - math.lgamma(s)) * h
    return max(0.0, min(1.0, q))


def norm_cdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


# ---------- 全局随机化 ----------
def global_for(events, win):
    offsets = rc.event_offsets(events, win["lo"], win["hi"])
    out = {}
    for L in PERM_BLOCKS:
        out[str(L)] = rc.permutation_global(
            offsets, L, n_perm=N_PERM, seed=SEED + L, win=win)
    return out


# ---------- 焦点检验 ----------
def focal_for(events, win, sensitivity=False):
    offsets = rc.event_offsets(events, win["lo"], win["hi"])
    C, G = rc.year_series(events, win["lo"], win["hi"])
    out = {}
    for name, target_set in rc.FOCAL_TARGETS.items():
        ratio, s_t, n_t, s_o, n_o = rc.rate_ratio(C, G, target_set)
        bb = rc.block_bootstrap_ratio(C, G, target_set)
        out[name] = {
            "events_in": s_t,
            "years_in": n_t,
            "events_other": s_o,
            "years_other": n_o,
            "rate_in": (s_t / n_t) if n_t else None,
            "rate_other": (s_o / n_o) if n_o else None,
            "ratio": ratio,
            "block_ci": [bb["lo"], bb["hi"]] if bb else None,
            "block_ci_note": "年份块自助 95% 区间，仅描述不确定性，不是无关联检验",
        }
    multi = rc.permutation_focal_multi(
        offsets, rc.FOCAL_TARGETS, block_len=60, n_perm=N_PERM,
        seed=SEED + 60, win=win)
    for name in rc.FOCAL_TARGETS:
        out[name]["perm_p_60"] = multi[name]["p_value"]
        out[name]["perm_n_ge_60"] = multi[name]["n_ge"]
    if sensitivity:
        for L in (120, 180):
            m = rc.permutation_focal_multi(
                offsets, {"丙午丁未": rc.FOCAL_TARGETS["丙午丁未"]},
                block_len=L, n_perm=N_PERM, seed=SEED + L, win=win)
            out["丙午丁未"]["perm_p_%d" % L] = m["丙午丁未"]["p_value"]
    return out


# ---------- 六十甲子逐格排名（独立检验族） ----------
def ranking_for(events, win):
    C, G = rc.year_series(events, win["lo"], win["hi"])
    rows = []
    for j in JIAZI:
        ratio, s_t, n_t, s_o, n_o = rc.rate_ratio(C, G, {j})
        p = None
        if s_t > 0 and s_o > 0 and n_t > 0 and n_o > 0:
            se = math.sqrt(1 / s_t + 1 / s_o)
            z = math.log(ratio) / se
            p = 2 * (1 - norm_cdf(abs(z)))
        rows.append({"jiazi": j, "events": s_t, "years": n_t,
                     "ratio": ratio, "p": p})
    q = rc.bh_fdr([(r["jiazi"], r["p"]) for r in rows])
    for r in rows:
        r["q"] = q.get(r["jiazi"])
    rows.sort(key=lambda r: -(r["ratio"] if r["ratio"] != float("inf") else 1e9))
    return rows


# ---------- 分层 ----------
def stratified_for(events, win):
    strata = []
    for gname in GROUPS:
        for pname, lo, hi in rc.MACRO_PERIODS:
            sub = [e for e in events
                   if in_group(e, gname) and lo <= rc.year_of(e) <= hi]
            if len(sub) < MIN_STRATUM_N:
                continue
            offsets = rc.event_offsets(sub, win["lo"], win["hi"])
            gtest = rc.permutation_global(
                offsets, 60, n_perm=N_PERM, seed=SEED + 11, win=win)
            ftest = rc.permutation_focal_multi(
                offsets, {"丙午丁未": rc.FOCAL_TARGETS["丙午丁未"]},
                block_len=60, n_perm=N_PERM, seed=SEED + 12, win=win)["丙午丁未"]
            C, G = rc.year_series(sub, win["lo"], win["hi"])
            ratio, s_t, n_t, s_o, n_o = rc.rate_ratio(
                C, G, rc.FOCAL_TARGETS["丙午丁未"])
            bb = rc.block_bootstrap_ratio(C, G, rc.FOCAL_TARGETS["丙午丁未"])
            strata.append({
                "group": gname,
                "period": pname,
                "n": len(sub),
                "global_p": gtest["p_value"],
                "global_chi2": gtest["observed_chi2"],
                "focal_p": ftest["p_value"],
                "focal_ratio": ratio,
                "focal_ci": [bb["lo"], bb["hi"]] if bb else None,
                "focal_events_in": s_t,
                "focal_years_in": n_t,
                "focal_events_other": s_o,
                "focal_years_other": n_o,
            })
    qg = rc.bh_fdr([("%s|%s" % (s["group"], s["period"]), s["global_p"])
                    for s in strata])
    qf = rc.bh_fdr([("%s|%s" % (s["group"], s["period"]), s["focal_p"])
                    for s in strata])
    for s in strata:
        key = "%s|%s" % (s["group"], s["period"])
        s["global_q"] = qg.get(key)
        s["focal_q"] = qf.get(key)
    strata.sort(key=lambda s: (-s["n"], s["group"], s["period"]))
    return {
        "min_stratum_n": MIN_STRATUM_N,
        "block_length": 60,
        "strata": strata,
        "family_global": "stratified_global_60jiazi",
        "family_focal": "stratified_focal_bingwu_dingwei",
    }


# ---------- 专题库 ----------
def war_events():
    raw = load_dataset(os.path.join("war", "war.events.json"))
    out = []
    for e in raw:
        y = rc.year_of(e)
        if (e.get("date_kind") == "exact"
                and (e.get("gregorian") or {}).get("precision") == "year"
                and isinstance(y, int) and -840 <= y <= 1911):
            out.append(e)
    return out


def earthquake_events():
    return load_dataset(os.path.join("earthquake", "earthquake.events.json"))


def thematic_one(name, events, lo, hi, win_cache=None):
    win = win_cache or rc.make_window(lo, hi)
    offsets = rc.event_offsets(events, lo, hi)
    C, G = rc.year_series(events, lo, hi)
    targets = {}
    for tname, tset in rc.FOCAL_TARGETS.items():
        ratio, s_t, n_t, s_o, n_o = rc.rate_ratio(C, G, tset)
        bb = rc.block_bootstrap_ratio(C, G, tset)
        targets[tname] = {
            "events_in": s_t,
            "years_in": n_t,
            "events_other": s_o,
            "years_other": n_o,
            "rate_in": (s_t / n_t) if n_t else None,
            "rate_other": (s_o / n_o) if n_o else None,
            "ratio": ratio,
            "block_ci": [bb["lo"], bb["hi"]] if bb else None,
        }
    multi = rc.permutation_focal_multi(
        offsets, rc.FOCAL_TARGETS, block_len=60, n_perm=N_PERM,
        seed=SEED + 21, win=win)
    for tname in rc.FOCAL_TARGETS:
        targets[tname]["perm_p_60"] = multi[tname]["p_value"]
        targets[tname]["perm_n_ge_60"] = multi[tname]["n_ge"]
    gtest = rc.permutation_global(
        offsets, 60, n_perm=N_PERM, seed=SEED + 22, win=win)
    # 块长敏感性：合并目标
    sens = {}
    for L in (120, 180):
        m = rc.permutation_focal_multi(
            offsets, {"丙午丁未": rc.FOCAL_TARGETS["丙午丁未"]},
            block_len=L, n_perm=N_PERM, seed=SEED + 23 + L, win=win)
        sens[str(L)] = m["丙午丁未"]["p_value"]
    return {
        "name": name,
        "n": len(events),
        "window": [lo, hi],
        "n_years": win["n_years"],
        "targets": targets,
        "global_randomization_60": gtest,
        "combined_block_sensitivity": sens,
    }


def thematic_analysis():
    war = war_events()
    noaa = earthquake_events()
    noaa_1583 = [e for e in noaa
                 if isinstance(rc.year_of(e), int) and 1583 <= rc.year_of(e) <= 1911]
    libs = {
        "war_explicit_841BCE_1911": thematic_one(
            "战争库（明确纪年，前841—1911）", war, -840, 1911),
        "noaa_earthquake_1000_1911": thematic_one(
            "NOAA/NCEI 地震库（1000—1911）", noaa, 1000, 1911),
        "earthquake_1583_1911": thematic_one(
            "地震记录子集（1583—1911）", noaa_1583, 1583, 1911),
    }
    # 专题族 BH：3 库 × 3 目标 = 9 个焦点随机化 p
    pairs = []
    for lib_key, lib in libs.items():
        for tname, t in lib["targets"].items():
            pairs.append(("%s|%s" % (lib_key, tname), t["perm_p_60"]))
    q = rc.bh_fdr(pairs)
    for lib_key, lib in libs.items():
        for tname, t in lib["targets"].items():
            t["perm_q_family_thematic"] = q.get("%s|%s" % (lib_key, tname))
    return {
        "note": "专题库独立分析，不混入综合主库；纪年可信度按 date_kind/precision 判定，"
                "不以地点置信度代替纪年可信度。",
        "libraries": libs,
        "family": "thematic_focal_3libraries_x_3targets",
    }


# ---------- 记录密度 ----------
def century_density(events):
    c = Counter()
    for e in events:
        y = rc.year_of(e)
        if isinstance(y, int):
            c[(y // 100) * 100] += 1
    return {str(k): v for k, v in sorted(c.items())}


# ---------- 盲评层摘要 ----------
def blind_eval_summary():
    path = os.path.join(ROOT, "research", "blind_eval_layer_20260616.json")
    if not os.path.exists(path):
        return {"status": "missing", "note": "尚未生成盲评对照层"}
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    return {
        "status": d.get("meta", {}).get("status"),
        "version": d.get("meta", {}).get("version"),
        "n_events": len(d.get("evaluations", {})),
        "counts": d.get("meta", {}).get("counts"),
        "rubric": d.get("meta", {}).get("rubric"),
        "protocol": d.get("meta", {}).get("protocol"),
    }


# ---------- 主流程 ----------
def main():
    events = load_events()
    win = rc.make_window()
    allgz = [e for e in events if rc.gz_of_event(e)]

    report = {
        "meta": {
            "version": "v0.9.0-auditfix-20260616",
            "seed": SEED,
            "window": [WINDOW_LO, WINDOW_HI],
            "n_years": win["n_years"],
            "n_events_total": len(events),
            "n_events_with_year_gz": len(allgz),
            "n_events_effective": len(rc.event_offsets(allgz)),
            "perm_block_lengths": list(PERM_BLOCKS),
            "n_perm": N_PERM,
            "block_ci_length": rc.BLOCK_CI,
            "nboot": rc.NBOOT,
            "alpha": ALPHA,
            "method_note": "全局无关联检验使用块内循环移位随机化；年份块自助仅用于率比区间。",
        },
        "window": {"lo": WINDOW_LO, "hi": WINDOW_HI, "n_years": win["n_years"],
                   "exposure_jiazi": dict(win["exposure"])},
        "score_distribution": {},
        "group_totals": {},
        "cohorts": {},
        "stratified": None,
        "simulations": None,
        "thematic": None,
        "families": {},
        "century_density": century_density(allgz),
        "blind_eval": blind_eval_summary(),
    }

    for cname in COHORTS:
        ev = cohort_list(cname, events)
        sc = Counter(score(e) for e in ev)
        report["score_distribution"][cname] = {
            str(k): sc.get(k, 0) for k in [2, 1, 0, -1, -2, None]
        }

    for gname in GROUPS:
        sub = [e for e in allgz if in_group(e, gname)]
        sc = [score(e) for e in sub if score(e) is not None]
        report["group_totals"][gname] = {
            "n": len(sub),
            "n_scored": len(sc),
            "mean_score": (sum(sc) / len(sc)) if sc else None,
        }

    for cname in COHORTS:
        ev = cohort_list(cname, events)
        ev = [e for e in ev if rc.year_of(e) is not None]
        cohort = {
            "label": COHORT_LABEL[cname],
            "total_records": len(ev),
            "effective_n": len(rc.event_offsets(ev)),
            "global_randomization": global_for(ev, win),
            "focal": {},
            "detail": {},
            "rankings": {},
        }
        for gname in GROUPS:
            sub = [e for e in ev if in_group(e, gname)]
            cohort["detail"][gname] = detail_for(sub, win)
            cohort["rankings"][gname] = ranking_for(sub, win)
            cohort["focal"][gname] = focal_for(
                sub, win, sensitivity=(gname == "综合"))
        report["cohorts"][cname] = cohort

    report["stratified"] = stratified_for(allgz, win)
    report["simulations"] = rc.simulate_calibration(
        n_events=400, reps=200, n_perm=499,
        scenarios=("null_uniform", "null_clustered", "weak", "strong"),
        block_lengths=PERM_BLOCKS, seed=SEED)
    report["thematic"] = thematic_analysis()

    # ---------- 检验族汇总 ----------
    # A. 六十甲子逐格泊松检验（每个 队列×组 内部 60 个，BH 单独做）
    jz_family = {}
    for cname in COHORTS:
        for gname in GROUPS:
            rows = report["cohorts"][cname]["rankings"][gname]
            n_sig = sum(1 for r in rows if r["q"] is not None and r["q"] < 0.05)
            jz_family["%s|%s" % (cname, gname)] = {
                "m": len([r for r in rows if r["p"] is not None]),
                "n_q_lt_0.05": n_sig,
                "min_q": min([r["q"] for r in rows if r["q"] is not None], default=None),
            }
    report["families"]["jiazi_poisson_60"] = {
        "description": "每个 队列×组 内部对 60 甲子逐格做泊松率比检验，BH 在该 60 个检验内校正；不跨族套用。",
        "sets": jz_family,
    }

    # A2. 队列全局主检验（块长 60；120/180 为敏感性，不重复计入本族）
    cohort_tests = [(c, report["cohorts"][c]["global_randomization"]["60"]["p_value"])
                    for c in COHORTS]
    qc = rc.bh_fdr(cohort_tests)
    report["families"]["cohort_global_primary_60"] = {
        "description": "5 个队列的六十甲子全局随机化检验（主块长 60）；120/180 仅作块长敏感性，不重复计入本族。",
        "tests": [{"key": k, "p": p, "q": qc.get(k)} for k, p in cohort_tests],
        "m": len(cohort_tests),
        "n_q_lt_0.05": sum(1 for k, _ in cohort_tests
                           if qc.get(k) is not None and qc[k] < 0.05),
    }

    # B. 焦点随机化（综合组、合并目标；5 队列）
    focal_tests = []
    for cname in COHORTS:
        p = report["cohorts"][cname]["focal"]["综合"]["丙午丁未"]["perm_p_60"]
        focal_tests.append(("%s|综合|丙午丁未" % cname, p))
    qf = rc.bh_fdr(focal_tests)
    report["families"]["focal_randomization_comprehensive"] = {
        "description": "综合组丙午丁未合并率比的块内随机化 p；5 个队列为同一检验族，BH 校正。",
        "tests": [{"key": k, "p": p, "q": qf.get(k)} for k, p in focal_tests],
        "m": len(focal_tests),
        "n_q_lt_0.05": sum(1 for k, _ in focal_tests
                           if qf.get(k) is not None and qf[k] < 0.05),
    }

    # C/D. 分层族
    strata = report["stratified"]["strata"]
    report["families"]["stratified_global_60jiazi"] = {
        "description": "按历史时期×事件类别分层的 60 甲子全局随机化检验；仅 n>=%d 的层进入该族。" % MIN_STRATUM_N,
        "m": len(strata),
        "n_q_lt_0.05": sum(1 for s in strata
                           if s["global_q"] is not None and s["global_q"] < 0.05),
    }
    report["families"]["stratified_focal_bingwu_dingwei"] = {
        "description": "分层内丙午丁未合并率比随机化检验；与全局族分开校正。",
        "m": len(strata),
        "n_q_lt_0.05": sum(1 for s in strata
                           if s["focal_q"] is not None and s["focal_q"] < 0.05),
    }

    # E. 专题族
    thematic_tests = []
    for lib_key, lib in report["thematic"]["libraries"].items():
        for tname, t in lib["targets"].items():
            thematic_tests.append(("%s|%s" % (lib_key, tname),
                                   t["perm_p_60"], t.get("perm_q_family_thematic")))
    report["families"]["thematic_focal"] = {
        "description": "三个专题库 × 三个焦点目标的随机化 p，独立成族；不与主库 60 甲子族混用。",
        "m": len(thematic_tests),
        "tests": [{"key": k, "p": p, "q": q} for k, p, q in thematic_tests],
        "n_q_lt_0.05": sum(1 for _, _, q in thematic_tests
                           if q is not None and q < 0.05),
    }

    out_path = os.path.join(ROOT, "research", "formal_research_stats.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1, default=str)

    print("=== 正式统计完成 ===")
    print("总事件:", len(events), "有年干支:", len(allgz),
          "窗口内有效:", len(rc.event_offsets(allgz)))
    for cname in COHORTS:
        c = report["cohorts"][cname]
        print("%-9s n=%4d  全局p(60/120/180)=%s" % (
            cname, c["effective_n"],
            "/".join("%.4f" % c["global_randomization"][str(L)]["p_value"]
                     for L in PERM_BLOCKS)))
    print("专题:")
    for k, lib in report["thematic"]["libraries"].items():
        t = lib["targets"]["丙午丁未"]
        print("  %-28s n=%4d 合并ratio=%.3f p=%.4f" % (
            k, lib["n"], t["ratio"], t["perm_p_60"]))
    print("JSON:", out_path)


if __name__ == "__main__":
    main()
