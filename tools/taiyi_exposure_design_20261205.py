# -*- coding: utf-8 -*-
"""
太乙宏观历史暴露分布与研究设计 · 2026-12-05

只做暴露分布、重叠、样本量与检验力；不读取任何历史结果，不跑C类。

状态：以72局周期生成阳/阴各72个岁计状态；360年=5个72局，叠加干支60。
格局：掩太乙、掩主大将、掩客大将、掩主目、囚、迫、关（程序完整定义）、
      门杜（主/客）、三才（主/客）、阴阳和、阳绝/绝阴/易气/绝气。

输出：research/taiyi_exposure_design_20261205.json
"""

import importlib.util
import json
import math
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

spec = importlib.util.spec_from_file_location(
    "ext", os.path.join(ROOT, "tools", "taiyi_extended_20261204.py"))
EXT = importlib.util.module_from_spec(spec)
spec.loader.exec_module(EXT)
A = EXT.ALG

spec2 = importlib.util.spec_from_file_location(
    "e2e", os.path.join(ROOT, "tools", "taiyi_end_to_end_20261204.py"))
E2E = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(E2E)

PAL_TO_POS = A.PAL_TO_POS


def state_row(p, section):
    st = E2E.state_from_jiyuan(p, section)
    tm_pos = A.SHEN_TO_POS.get(st["tianmu"])
    cand = A.shiji_candidates(st["jishen"], tm_pos) if tm_pos else {}
    sp = cand.get("rotate_plus")
    taiji_pos = PAL_TO_POS.get(st["palace"])
    zhu = A.path_sum(tm_pos, st["palace"]) if tm_pos else None
    ke = A.path_sum(sp, st["palace"]) if sp else None
    zd = A.ten_drop(zhu) if zhu is not None else None
    zc = A.ten_drop(zd * 3) if zd is not None else None
    kd = A.ten_drop(ke) if ke is not None else None
    kc = A.ten_drop(kd * 3) if kd is not None else None
    row = {
        "p": p, "section": section,
        "taiji": st["palace"], "taiji_pos": taiji_pos,
        "tianmu": st["tianmu"], "tianmu_pos": tm_pos,
        "shiji": A.POS_TO_SHEN.get(sp) if sp else None, "shiji_pos": sp,
        "jishen": st["jishen"],
        "zhu_suan": zhu, "ke_suan": ke,
        "zhu_da": zd, "zhu_can": zc, "ke_da": kd, "ke_can": kc,
        "zhu_da_pos": PAL_TO_POS.get(zd), "zhu_can_pos": PAL_TO_POS.get(zc),
        "ke_da_pos": PAL_TO_POS.get(kd), "ke_can_pos": PAL_TO_POS.get(kc),
    }
    flags = EXT.pattern_flags(row)
    for pref in ("掩", "击", "囚", "迫", "关", "格", "对"):
        flags[pref] = EXT.aggregate(flags, pref)
    row["flags"] = flags
    # 门杜/三才/阴阳和/绝气
    row["zhu_dumen"] = zhu in (5, 15, 25, 35) if zhu else False
    row["ke_dumen"] = ke in (5, 15, 25, 35) if ke else False
    row["zhu_sancai"] = zhu in (16, 26, 36, 17, 27, 37, 18, 28, 38) if zhu else False
    row["ke_sancai"] = ke in (16, 26, 36, 17, 27, 37, 18, 28, 38) if ke else False
    yy = "阳" if st["palace"] in (8, 3, 4, 9) else "阴"
    row["zhu_yinyang_he"] = ((yy == "阳" and zhu % 2 == 0) or (yy == "阴" and zhu % 2 == 1)) if zhu else None
    row["ke_yinyang_he"] = ((yy == "阳" and ke % 2 == 0) or (yy == "阴" and ke % 2 == 1)) if ke else None
    # 绝气：太乙与天目/始击/四将同宫
    same = any([
        row["flags"].get("囚_天目"), row["flags"].get("囚_主大"),
        row["flags"].get("囚_主参"), row["flags"].get("囚_客大"),
        row["flags"].get("囚_客参"), row["flags"].get("掩_太乙"),
    ])
    if same:
        if st["palace"] == 1:
            row["jueqi"] = "阳绝"
        elif st["palace"] == 9:
            row["jueqi"] = "绝阴"
        elif st["palace"] in (4, 6):
            row["jueqi"] = "绝气"
        elif st["palace"] in (2, 8):
            row["jueqi"] = "易气"
        else:
            row["jueqi"] = "其他同宫"
    else:
        row["jueqi"] = None
    return row


ROWS = []
for sec in ("阳", "阴"):
    for p in range(72):
        ROWS.append(state_row(p, sec))


def rate(rows, key):
    vals = [r for r in rows if r[key] is not None]
    ok = sum(1 for r in vals if r[key])
    return {"n": len(vals), "ok": ok, "rate": round(ok / len(vals), 4) if vals else None}


EXPOSURES = {
    "掩太乙": lambda r: r["flags"].get("掩_太乙"),
    "掩主大": lambda r: r["flags"].get("掩_主大"),
    "掩客大": lambda r: r["flags"].get("掩_客大"),
    "掩主目": lambda r: r["flags"].get("掩_天目"),
    "囚": lambda r: r["flags"].get("囚"),
    "迫": lambda r: r["flags"].get("迫"),
    "关_完整": lambda r: r["flags"].get("关"),
    "门杜_主": lambda r: r["zhu_dumen"],
    "门杜_客": lambda r: r["ke_dumen"],
    "三才_主": lambda r: r["zhu_sancai"],
    "三才_客": lambda r: r["ke_sancai"],
    "阴阳和_主": lambda r: r["zhu_yinyang_he"],
    "阴阳和_客": lambda r: r["ke_yinyang_he"],
    "阳绝": lambda r: r["jueqi"] == "阳绝",
    "绝阴": lambda r: r["jueqi"] == "绝阴",
    "绝气": lambda r: r["jueqi"] == "绝气",
    "易气": lambda r: r["jueqi"] == "易气",
}

SUMMARY = {}
for sec in ("阳", "阴", "合"):
    rows = ROWS if sec == "合" else [r for r in ROWS if r["section"] == sec]
    SUMMARY[sec] = {name: rate(rows, name) if False else {
        "ok": sum(1 for r in rows if fn(r)),
        "n": len(rows),
        "rate": round(sum(1 for r in rows if fn(r)) / len(rows), 4) if rows else None,
    } for name, fn in EXPOSURES.items()}

# 重叠矩阵：条件概率 P(B|A)
names = list(EXPOSURES)
overlap = {}
for a in names:
    overlap[a] = {}
    seta = {i for i, r in enumerate(ROWS) if EXPOSURES[a](r)}
    for b in names:
        setb = {i for i, r in enumerate(ROWS) if EXPOSURES[b](r)}
        inter = len(seta & setb)
        overlap[a][b] = {
            "n": inter,
            "p_b_given_a": round(inter / len(seta), 4) if seta else None,
            "jaccard": round(inter / len(seta | setb), 4) if (seta | setb) else None,
        }

# 360年窗口内的暴露计数（72局重复5次；这里按72周期重复近似）
def window_counts(window, exposure):
    """在360年上滑动窗口；state按72周期，干支不影响格局。"""
    arr = [1 if EXPOSURES[exposure](state_row(i % 72, "阳")) else 0 for i in range(360)]
    counts = [sum(arr[i:i + window]) for i in range(0, 360 - window + 1)]
    counts_sorted = sorted(counts)
    return {
        "window": window,
        "min": min(counts), "max": max(counts),
        "mean": round(sum(counts) / len(counts), 3),
        "median": counts_sorted[len(counts_sorted) // 2],
    }


WINDOWS = {name: [window_counts(w, name) for w in (60, 100, 360)] for name in names}


def norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def power_two_prop(n_total, frac, p0, p1, alpha=0.05):
    """两比例检验的近似功效；frac=暴露组比例。"""
    n1 = max(1.0, n_total * frac)
    n0 = max(1.0, n_total * (1 - frac))
    z = 1.959963984540054 if alpha == 0.05 else 1.6448536269514722
    se0 = math.sqrt(p0 * (1 - p0) / n1 + p0 * (1 - p0) / n0)
    se1 = math.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
    return round(norm_cdf((abs(p1 - p0) - z * se0) / se1), 4)


POWER = {}
for name in ("掩太乙", "掩主大", "门杜_主", "关_完整", "阳绝"):
    f = SUMMARY["阳"][name]["rate"]
    POWER[name] = {
        "exposure_rate": f,
        "N60": {f"p0=0.10,rr=2.0": power_two_prop(60, f, 0.10, 0.20),
                f"p0=0.10,rr=1.5": power_two_prop(60, f, 0.10, 0.15)},
        "N100": {f"p0=0.10,rr=2.0": power_two_prop(100, f, 0.10, 0.20),
                 f"p0=0.10,rr=1.5": power_two_prop(100, f, 0.10, 0.15)},
        "N360": {f"p0=0.10,rr=2.0": power_two_prop(360, f, 0.10, 0.20),
                 f"p0=0.10,rr=1.5": power_two_prop(360, f, 0.10, 0.15)},
    }

# 历元/起算偏移：p 与 p+1 的暴露集合差异
shift = {}
for name in names:
    s0 = {i for i, r in enumerate(ROWS) if EXPOSURES[name](r)}
    s1 = {i for i, r in enumerate(ROWS) if EXPOSURES[name](state_row(r["p"] + 1, r["section"]))}
    shift[name] = {
        "same": len(s0 & s1),
        "jaccard": round(len(s0 & s1) / len(s0 | s1), 4) if (s0 | s1) else None,
    }

PAYLOAD = {
    "meta": {
        "date": "2026-12-05",
        "scope": "太乙暴露分布、重叠、窗口样本量、近似功效与起算偏移敏感性；不读历史结果，不跑C类。",
        "base": "72局阳/阴各72状态；360年=5个72局+干支60；窗口计数按72周期重复。",
        "warning": "功效为两比例检验近似，未计事件聚集、记录密度、朝代趋势；只作设计参考。",
    },
    "summary": SUMMARY,
    "overlap": overlap,
    "window_counts": WINDOWS,
    "power": POWER,
    "epoch_shift": shift,
    "conclusions": [
        "掩太乙阳4/72、阴4/72；掩主大将/客大将/主目频率不同，不能合并。",
        "门杜与大将同宫在72局中不共现，但抽象上可共存；历史暴露标签须分开。",
        "60/100年窗口的罕见格局暴露数很小，年度二分类功效不足；TY-M1应优先事件内/匹配设计。",
        "起算相位偏移1年即可改变部分暴露分类；历元版本差异必须先做暴露分类敏感性分析。",
        "阳绝/绝阴与掩/囚大量重叠，不是独立暴露；不能相加当两个样本。",
        "本阶段只做暴露分布与设计，不读取历史结果；TY-M1继续冻结。",
    ],
}

if __name__ == "__main__":
    with open(os.path.join(ROOT, "research", "taiyi_exposure_design_20261205.json"),
              "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=str)
    for sec in ("阳", "阴"):
        print(sec, {k: v["rate"] for k, v in SUMMARY[sec].items() if v["rate"] is not None})
    print("power", json.dumps(POWER, ensure_ascii=False, indent=1))
    print("shift", {k: v["jaccard"] for k, v in shift.items()})
    print("wrote research/taiyi_exposure_design_20261205.json")
