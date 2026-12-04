# -*- coding: utf-8 -*-
"""
太乙历元反演与周期辨识 · 2026-12-05

核心：
  对目标年 Y，岁计状态只依赖相位 p=(积年-Y) 或等价地 p=积年 mod360（取决于口径）。
  本脚本统一用 p∈Z360 表示“该年积年相位”，枚举 p 并与古籍记录比对，
  输出所有兼容相位及不可辨识范围。

真实记录：
  《太乙秘书》万历戊子（1588）阳遁：太乙一宫、文昌巽、计神寅、始击辰；
  阴遁：太乙九宫、文昌乾、计神申、始击辰。

同时：
  - 计算各神将状态的最小周期；
  - 核验 360/240/225/288/4560/456 的 lcm=136800 只是候选共同倍数；
  - 用单神将/多神将组合展示可辨识性；
  - 不把周期等价当作历史历元相同。

输出：research/taiyi_epoch_inversion_20261205.json
"""

import importlib.util
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

spec = importlib.util.spec_from_file_location(
    "e2e", os.path.join(ROOT, "tools", "taiyi_end_to_end_20261204.py"))
E2E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E2E)
A = E2E.A

BR = "子丑寅卯辰巳午未申酉戌亥"
PERIODS = [360, 240, 225, 288, 4560, 456]


def lcm(a, b):
    from math import gcd
    return a // gcd(a, b) * b


def lcm_all(xs):
    r = 1
    for x in xs:
        r = lcm(r, x)
    return r


def state(p, year, section, offset=-1):
    """p=该年积年相位（0..359）；offset=-1 对应《太乙秘书》局号49=0-index 48 的口径。"""
    return E2E.state_from_jiyuan(p + year + offset, section)


def shiji_pos(st):
    tm_pos = A.SHEN_TO_POS.get(st["tianmu"])
    if not tm_pos:
        return None
    cand = A.shiji_candidates(st["jishen"], tm_pos)
    return cand.get("rotate_plus")


def state_fields(p, year, section, offset=-1):
    st = state(p, year, section, offset)
    tm_pos = A.SHEN_TO_POS.get(st["tianmu"])
    sp = shiji_pos(st)
    return {
        "palace": st["palace"],
        "tianmu_pos": tm_pos,
        "tianmu_name": st["tianmu"],
        "jishen": st["jishen"],
        "shiji_pos": sp,
        "shiji_name": A.POS_TO_SHEN.get(sp) if sp else None,
        "zhu_suan": A.path_sum(tm_pos, st["palace"]) if tm_pos else None,
        "ke_suan": A.path_sum(sp, st["palace"]) if sp else None,
    }


def minimal_period(field):
    """在 360 相位上找该字段的最小周期（枚举 p 与 360 的因子）。"""
    for T in range(1, 361):
        if 360 % T != 0:
            continue
        ok = True
        for p in range(360):
            a = state_fields(p, 0, "阳")[field]
            b = state_fields((p + T) % 360, 0, "阳")[field]
            if a != b:
                ok = False
                break
        if ok:
            return T
    return None


# 单神将可辨识性：给定年份与观测值，兼容相位个数
def compatible_phases(year, section, obs):
    out = []
    for p in range(360):
        f = state_fields(p, year, section)
        if all(f.get(k) == v for k, v in obs.items()):
            out.append(p)
    return out


REAL = [
    {
        "id": "WL-WZ-YANG-1588",
        "year": 1588, "section": "阳",
        "obs": {"palace": 1, "tianmu_pos": "巽", "jishen": "寅", "shiji_pos": "辰"},
        "source": "《太乙秘书》行526/531/533/535：万历戊子阳遁一宫，文昌巽，计神寅，始击辰。",
    },
    {
        "id": "WL-WZ-YIN-1588",
        "year": 1588, "section": "阴",
        "obs": {"palace": 9, "tianmu_pos": "乾", "jishen": "申", "shiji_pos": "辰"},
        "source": "《太乙秘书》行526/531/533/535：万历戊子阴遁九宫，文昌乾，计神申，始击辰。",
    },
]

def compatible_q(year, section, obs):
    """q=p+offset 是可识别量；这里固定 offset=0 枚举 q。"""
    return [q for q in range(360)
            if all(state_fields(q, year, section, 0).get(k) == v for k, v in obs.items())]


real_results = []
for rec in REAL:
    phases = compatible_phases(rec["year"], rec["section"], rec["obs"])
    qs = compatible_q(rec["year"], rec["section"], rec["obs"])
    # p 与 offset 完全混淆：只识别 q=p+offset。
    # 固定 offset=-1 时 p=q+1；固定 offset=0 时 p=q。
    ident = {
        "identifiable_quantity": "q=p+offset",
        "q_compatible": qs,
        "offset_-1_p": [((q + 1) % 360) for q in qs],
        "offset_0_p": qs,
        "warning": "数据本身不能选择offset；offset=-1与offset=0只是对同一q的两种参数化。"
                   "不能先用offset=-1选出p，再用该p证明offset=-1正确（循环论证）。",
    }
    real_results.append({**rec, "compatible_count": len(phases),
                         "compatible_phases": phases,
                         "identifiability": ident})

# 单字段/组合的可辨识性（以 1588 阳遁为例）
FIELD_OBS = {}
base = state_fields(0, 1588, "阳")
for field in ("palace", "tianmu_pos", "jishen", "shiji_pos", "zhu_suan", "ke_suan"):
    obs = {field: base[field]}
    phases = compatible_phases(1588, "阳", obs)
    FIELD_OBS[field] = {
        "observed": base[field],
        "compatible_count": len(phases),
        "phases": phases[:24],
    }

# 组合逐步缩小
combos = [
    ("palace", ["palace"]),
    ("palace+tianmu", ["palace", "tianmu_pos"]),
    ("palace+tianmu+jishen", ["palace", "tianmu_pos", "jishen"]),
    ("palace+tianmu+jishen+shiji", ["palace", "tianmu_pos", "jishen", "shiji_pos"]),
    ("all6", ["palace", "tianmu_pos", "jishen", "shiji_pos", "zhu_suan", "ke_suan"]),
]
combo_results = []
for label, fields in combos:
    obs = {k: base[k] for k in fields}
    phases = compatible_phases(1588, "阳", obs)
    combo_results.append({"label": label, "n": len(phases), "phases": phases})

# 跨文本校验：金镜卷06 的局例（不依赖年份，只校验局序状态）
JINJING = [
    {"no": 1, "palace": 1, "tianmu": "武德", "zhu": 7, "zhu_da": 7, "zhu_can": 1,
     "ke": 13, "ke_da": 3, "ke_can": 9, "jishen": "寅", "shiji": "大武"},
    {"no": 22, "palace": 9, "tianmu": "阴德", "zhu": 16, "zhu_da": 6, "zhu_can": 8,
     "ke": 30, "ke_da": 3, "ke_can": 9, "jishen": "巳", "shiji": "天道"},
]
cross = []
for rec in JINJING:
    r = rec["no"] - 1
    st = E2E.state_from_jiyuan(r, "阳")
    tm_pos = A.SHEN_TO_POS.get(st["tianmu"])
    sp = A.POS_TO_SHEN.get(shiji_pos(st))
    zhu = A.path_sum(tm_pos, st["palace"]) if tm_pos else None
    ke = A.path_sum(A.SHEN_TO_POS.get(sp), st["palace"]) if sp else None
    zd = A.ten_drop(zhu) if zhu is not None else None
    zc = A.ten_drop(zd * 3) if zd is not None else None
    kd = A.ten_drop(ke) if ke is not None else None
    kc = A.ten_drop(kd * 3) if kd is not None else None
    six = (st["palace"], st["tianmu"], zhu, ke, st["jishen"], sp)
    six_expected = (rec["palace"], rec["tianmu"], rec["zhu"], rec["ke"], rec["jishen"], rec["shiji"])
    ten = six + (zd, zc, kd, kc)
    ten_expected = six_expected + (rec["zhu_da"], rec["zhu_can"], rec["ke_da"], rec["ke_can"])
    cross.append({
        **rec,
        "calc": {"palace": st["palace"], "tianmu": st["tianmu"], "zhu": zhu,
                 "ke": ke, "jishen": st["jishen"], "shiji": sp,
                 "zhu_da": zd, "zhu_can": zc, "ke_da": kd, "ke_can": kc},
        "six_fields_match": six == six_expected,
        "ten_fields_match": ten == ten_expected,
    })

# 各字段最小周期
periods = {f: minimal_period(f) for f in
           ("palace", "tianmu_pos", "jishen", "shiji_pos", "zhu_suan", "ke_suan")}

# 文本自载积年直接求状态
STATED = {
    "jinian_10155505": 10155505,
    "zushu_1938145": 1938145,
}
stated_results = {}
for k, jy in STATED.items():
    stated_results[k] = {
        "jiyuan": jy,
        "mod360": jy % 360,
        "offset0_yang": E2E.state_from_jiyuan(jy, "阳"),
        "offset_minus1_yang": E2E.state_from_jiyuan(jy - 1, "阳"),
        "offset0_yin": E2E.state_from_jiyuan(jy, "阴"),
        "offset_minus1_yin": E2E.state_from_jiyuan(jy - 1, "阴"),
    }

# 周期算术
period_lcm = lcm_all(PERIODS)
factor_note = {
    "360": "2^3*3^2*5",
    "240": "2^4*3*5",
    "225": "3^2*5^2",
    "288": "2^5*3^2",
    "4560": "2^4*3*5*19",
    "456": "2^3*3*19；456|4560",
    "lcm": "2^5*3^2*5^2*19 = 136800",
}

PAYLOAD = {
    "meta": {
        "date": "2026-12-05",
        "scope": "历元相位反演：输入年份/神将/宫位，输出所有兼容 p∈Z360；"
                 "核验各字段最小周期与候选周期 lcm；不把周期等价当历史历元相同。",
        "phase_model": "state(Y)=f((p+Y) mod360)，p=该年积年相位；等价于积年 E≡p+Y (mod360)。",
    },
    "real_records": real_results,
    "cross_text_validation": cross,
    "field_identifiability": FIELD_OBS,
    "combo_identifiability": combo_results,
    "minimal_periods": periods,
    "period_findings": {
        "core_state_periods": periods,
        "core_full_period": 72,
        "note_360": "360=lcm(72,60)，是72局状态与干支60的最小共同周期，"
                    "不是lcm(24,18,60)；计神实际为12周期，不是60。",
        "correction": "上一阶段‘360=lcm(24,18,60)’应更正为：太乙宫24、天目18、计神12、"
                      "始击36、主客算72；360=lcm(72,60)。",
    },
    "stated_jiyuan": stated_results,
    "period_arithmetic": {
        "candidates": PERIODS,
        "lcm": period_lcm,
        "factor_note": factor_note,
        "warning": "136800 是这些候选周期的共同倍数，不是已证的完整盘局最小周期；"
                   "若某神将实际最小周期小于候选值，或周期之间不独立，真实 lcm 会更小。",
    },
    "conclusions": [
        "万历戊子阳遁/阴遁实录：在固定 offset=-1（文本局号49=0-index48）时 p=45 可复现四字段；但数据本身只识别 q=p+offset=44，固定 offset=0 时 p=44 给出同一状态。不能先用offset=-1选p、再用该p证明offset=-1正确（循环论证）。",
        "固定任一offset后，单年四字段仍只能把q缩小到5个（相差72年）候选，不能唯一确定360相位；需第二份不同年份的记录或文本自载积年。",
        "单个神将只能把相位缩小到 360/周期 个候选：宫45、天目40、计神30、始击20、主算40、客算10（以1588阳遁为例）；组合后 palace+tianmu+jishen 已缩到5。",
        "核心字段最小周期：太乙宫24、天目18、计神12、始击36、主算72、客算72；完整核心状态72。360=lcm(72,60)，是72局+干支的共同周期，不是lcm(24,18,60)。",
        "周期等价只在同一相位类内成立；E1≡E2 mod360 才有相同核心状态与干支，不能把360等价当历史历元相同。",
        "136800 只是候选周期 360/240/225/288/4560/456 的lcm；456|4560，故由其余五项决定；不能直接称为完整太乙盘最小周期。",
        "日期精度、转录错误和异说会改变观测集；反演应输出兼容集而非单一历元。",
    ],
}

if __name__ == "__main__":
    with open(os.path.join(ROOT, "research", "taiyi_epoch_inversion_20261205.json"),
              "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=str)
    for r in real_results:
        print(r["id"], "compatible", r["compatible_count"], r["compatible_phases"][:12])
    print("field identifiability", {k: v["compatible_count"] for k, v in FIELD_OBS.items()})
    print("combo", [(c["label"], c["n"]) for c in combo_results])
    print("minimal periods", periods)
    print("stated", {k: (v["mod360"], v["offset_minus1_yang"], v["offset_minus1_yin"]) for k, v in stated_results.items()})
    print("lcm", period_lcm)
    print("wrote research/taiyi_epoch_inversion_20261205.json")
