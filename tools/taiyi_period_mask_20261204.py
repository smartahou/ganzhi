# -*- coding: utf-8 -*-
"""
太乙积年周期等价与掩格暴露 · 2026-12-04

1. 验证 1,937,281 - 1,561 = 5,377 × 360；两积年在 360 环上同相位。
2. 24/18/60 的 lcm=360；72/60 的 lcm=360；360 是岁计三状态的最小共同周期。
3. 从《太乙秘书》文本提取含“掩”的局号；阳局 33/34/55/68（另有第1局客目掩主大将，另类）。
4. TY-M1 暴露频率与检验力：4/72 ≈ 5.6%，60年约3.3，100年约5.6；暂不跑C类。
输出：research/taiyi_period_mask_20261204.json
"""

import json
import os
import sys
from math import gcd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "taiyi_period_mask_20261204.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import taiyi_basics_20261204 as B  # noqa: E402


def lcm(*args):
    out = 1
    for a in args:
        out = out * a // gcd(out, a)
    return out

TABLE = json.load(open(os.path.join(ROOT, "research", "taiyi_72_table_20261204.json"),
                       encoding="utf-8"))

SHANG = 1937281
SMALL = 1561
DIFF = SHANG - SMALL
K = DIFF // 360
assert DIFF == K * 360
assert SHANG % 360 == SMALL % 360 == 121
assert SHANG % 72 == SMALL % 72 == 49
assert SHANG % 60 == SMALL % 60 == 1

A = B.taiyi_year(SHANG)
C = B.taiyi_year(SMALL)
SAME_STATE = all(A[k] == C[k] for k in ("r360", "r72", "r24", "palace",
                                        "years_in_palace", "tianmu",
                                        "tianmu_index", "jishen_state",
                                        "jishen_reverse_branch"))

PERIODS = {
    "taiyi_palace": 24,
    "tianmu": 18,
    "jishen_state": 60,
    "lcm_24_18_60": lcm(24, 18, 60),
    "lcm_72_60": lcm(72, 60),
    "minimal_common": lcm(24, 18, 60) == 360,
}

MASK_YANG = [r["no"] for r in TABLE["yang"] if "掩" in r["text"]]
MASK_YIN = [r["no"] for r in TABLE["yin"] if "掩" in r["text"]]
# 第1局“客目掩主大将”为另一类；33/34/55/68 与用户候选一致
MASK_YANG_PRIMARY = [x for x in MASK_YANG if x != 1]

EXPOSURE = {
    "yang_primary": MASK_YANG_PRIMARY,
    "yang_primary_n": len(MASK_YANG_PRIMARY),
    "yang_fraction": round(len(MASK_YANG_PRIMARY) / 72, 4),
    "yin_all": MASK_YIN,
    "yin_n": len(MASK_YIN),
    "yin_fraction": round(len(MASK_YIN) / 72, 4),
    "expected_per_60y_yang": round(60 * len(MASK_YANG_PRIMARY) / 72, 2),
    "expected_per_100y_yang": round(100 * len(MASK_YANG_PRIMARY) / 72, 2),
    "expected_per_360y_yang": round(360 * len(MASK_YANG_PRIMARY) / 72, 2),
}

TY_M1 = {
    "status": "frozen_design_only_no_C_run",
    "hypothesis": "阳局掩格年（33/34/55/68）的重大政治/军事动荡概率高于同周期非掩年。",
    "exposure": "阳局掩格 4/72；阴局另列 7/72，不混。",
    "design": "72年周期内掩年 vs 非掩年；按干支/世纪/区域匹配；以周期为簇做置换/精确检验。",
    "power": "60年窗口约3.3个暴露年，100年约5.6个；年度二分类检验对中小效应功效不足。",
    "confounders": ["60年干支耦合", "朝代/战争聚集", "记录密度", "同期其他格局共现"],
    "decision": "暂不跑C类；先建事件级暴露-结果数据与匹配集，或改事件内设计。",
}

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "积年周期等价/掩格暴露频率/TY-M1冻结方案；不跑C类。",
        "warning": "360等价是算术周期，不是历史历元相同；1561不是历史定论。",
    },
    "equivalence": {
        "shangyuan": SHANG, "small": SMALL, "diff": DIFF, "k": K,
        "diff_eq_k360": DIFF == K * 360,
        "mod360": [SHANG % 360, SMALL % 360],
        "mod72": [SHANG % 72, SMALL % 72],
        "mod60": [SHANG % 60, SMALL % 60],
        "same_taiyi_state": SAME_STATE,
        "state": A,
    },
    "periods": PERIODS,
    "mask": {
        "yang_all_mask_rows": MASK_YANG,
        "yang_primary": MASK_YANG_PRIMARY,
        "yin_all_mask_rows": MASK_YIN,
        "note": "第1局含‘客目掩主大将’，与33/34/55/68的掩格是否同型待核；本表分列。",
    },
    "exposure": EXPOSURE,
    "ty_m1": TY_M1,
    "conclusions": [
        "1,937,281 与 1,561 相差 5,377×360；mod360/mod72/mod60 全同，太乙岁计状态相同，干支相位也相同。",
        "360 是 24/18/60 的最小公倍数，也是 72/60 的最小公倍数；但只是岁计状态的共同周期，不包括真实历法朔闰/节气/绝对纪年。",
        "阳局文本掩格行为 33/34/55/68（4/72），与用户候选一致；第1局‘客目掩主大将’另类，不并入。阴局掩格 7/72，需分别建假说。",
        "TY-M1 暴露频率低：60年约3.3、100年约5.6；年度二分类功效不足，暂不跑C类。",
        "360等价不能认定为历史历元相同；只能用于复算时的相位归一化，并须注明起算口径。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    print("diff", DIFF, "k", K, "same", SAME_STATE)
    print("mask", MASK_YANG, MASK_YIN)
    print("exposure", EXPOSURE)
    print("wrote", OUT)
