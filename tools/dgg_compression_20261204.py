# -*- coding: utf-8 -*-
"""
DGG v0.2：规则压缩、相邻偏移与新关系 · 2026-12-04

在算子审计之后，做三件事：
  1. 从同一 5×12 长生表推出此前未列的关系：
       九空 = 大败 + 1；蚕官 = 蚕命 − 1。
  2. 比较直接查表 / 固定公式 / 算子组合的描述成本（按表项与参数计数）。
  3. 区分生成等价、作用语义等价、裁决等价；给出反例。
不判吉凶；不把参数计数当信息熵。
输出：research/dgg_compression_20261204.json
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "dgg_compression_20261204.json")
ZJ = json.load(open(os.path.join(ROOT, "research", "zeri_xieji_20261203.json"),
                    encoding="utf-8"))
B = list("子丑寅卯辰巳午未申酉戌亥")
BI = {b: i for i, b in enumerate(B)}

D = ZJ["derivations"]
DABAI = D["大败(三合五行沐浴)"]
JIUKONG = D["九空(三合库冲)"]
CANGUAN = D["蚕官(岁五行养地)"]
CANMING = D["蚕命(岁五行长生)"]


def plus(b, k):
    return B[(BI[b] + k) % 12]


def rel_checks():
    rows = []
    for wx in DABAI:
        rows.append({
            "group": wx, "dabai": DABAI[wx], "jiukong": JIUKONG[wx],
            "jiukong_eq_dabai_plus1": JIUKONG[wx] == plus(DABAI[wx], 1),
        })
    assert all(x["jiukong_eq_dabai_plus1"] for x in rows)
    rows2 = []
    # 岁五行代表支：木寅、火巳、金申、水亥
    for year_b, wx in (("寅", "木"), ("巳", "火"), ("申", "金"), ("亥", "水")):
        rows2.append({
            "year_branch": year_b, "wx": wx,
            "canming": CANMING[year_b], "canguan": CANGUAN[year_b],
            "canguan_eq_canming_minus1": CANGUAN[year_b] == plus(CANMING[year_b], -1),
        })
    assert all(x["canguan_eq_canming_minus1"] for x in rows2)
    return rows, rows2


R1, R2 = rel_checks()

# 直接查表项数：10 族按原表规模（岁德10、岁破/丧门/太阴/复日/六合各12）
DIRECT_ENTRIES = 4 + 4 + 4 + 4 + 10 + 12 + 12 + 12 + 12 + 12  # 86

# 参数计数（不是熵）：1 长生表(5 起点+12 档名) + 4 偏移 + 3 平移 + 5 五合 + 1 六合轴 + 12 复日映射
PARAMS = 5 + 12 + 4 + 3 + 5 + 1 + 12  # 42

# 三等价层级
EQUIV = [
    {
        "level": "生成等价",
        "definition": "同一锚点+算子+偏移，输出集合相同。",
        "examples": [
            {"a": "月破", "b": "建除破", "status": "等价（同日集）"},
            {"a": "三煞", "b": "劫煞∪灾煞∪{w+7}", "status": "等价（同集合）"},
            {"a": "九空", "b": "大败+1", "status": "不生成等价（不同集合），仅相邻偏移关系"},
        ],
    },
    {
        "level": "作用语义等价",
        "definition": "在同一对象/范围/事项上给出相同作用。",
        "examples": [
            {"a": "月破", "b": "建除破", "status": "若同书同事项同力度，可等价；需宜忌表核"},
            {"a": "三煞", "b": "劫煞/灾煞", "status": "不等价：整体三支与单支的 scope/力度不同"},
            {"a": "大败", "b": "九空", "status": "不等价：不同日集、不同名目"},
        ],
    },
    {
        "level": "裁决等价",
        "definition": "经吉神解凶/专忌/主从/优先级后，最终宜忌相同。",
        "examples": [
            {"a": "月破", "b": "建除破", "status": "待核（需协纪月表）"},
            {"a": "三煞", "b": "劫煞∪灾煞∪{w+7}", "status": "未证；整体煞与分解支的裁决未必相同"},
        ],
    },
]

# 不可由 Z12 算子简洁生成
NON_GEN = [
    {"rule": "四废", "reason": "Z60 层两个特定日干支 + 季节；不是 Z12 单支类，不能由 T/R 生成。"},
    {"rule": "蚕命历注表", "reason": "与五行长生派生 10/12 不符；原书自陈‘恐有悞’，需要独立历注表或判为误。"},
    {"rule": "复日", "reason": "支→干的跨域映射（月建支到同五行同阴阳干），不是分支 T/R。"},
    {"rule": "岁德", "reason": "十干五合配对（阳自得/阴从合），需十干层。"},
]

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "DGG v0.2 规则压缩；不判吉凶；参数计数不是信息熵。",
        "source": "research/zeri_xieji_20261203.json（10族28检查）",
    },
    "new_relations": {
        "jiukong_eq_dabai_plus1": R1,
        "canguan_eq_canming_minus1": R2,
        "note": "两关系由同一长生表的档位差推出，再在4/4上核对；属于结构推导，不是独立样本验证。",
    },
    "description_cost": {
        "direct_table_entries": DIRECT_ENTRIES,
        "operator_params": PARAMS,
        "compression_ratio_entries_over_params": round(DIRECT_ENTRIES / PARAMS, 2),
        "counts": {
            "longsheng_start_points": 5,
            "longsheng_stage_labels": 12,
            "offset_selectors": 4,
            "translation_offsets": 3,
            "wuhe_pairs": 5,
            "liuhe_axis": 1,
            "furi_map": 12,
        },
        "warning": "参数计数只说明表项可被少量选择器+一张共享表替代；不说明原典作者只需这些参数，也不说明语义/裁决可压缩。",
    },
    "equivalence_levels": EQUIV,
    "non_generable": NON_GEN,
    "conclusions": [
        "九空=大败+1（4/4）；蚕官=蚕命−1（4/4）：四个神煞共用一个 5×12 长生表，只是档位/锚点不同。",
        "10族28检查的直接表项约86项；以1张长生表+少量选择器/映射计约42参数。压缩约2倍，但含五行标签、长生起点、五合、六合轴、复日映射等隐藏配属。",
        "生成等价≠作用语义等价≠裁决等价：三煞与劫煞/灾煞同集合/包含，但整体与单支的 scope/力度不同；月破与建除破同日集，裁决等价仍待月表。",
        "不能由 Z12 T/R 简洁生成：四废（Z60）、蚕命历注表（10/12矛盾）、复日（支→干）、岁德（十干五合）。",
        "参数压缩不等于理论统一；DGG v0.2 只主张‘共享长生表+少量选择器’的局部压缩，不主张全部神煞可压缩。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    print("jiukong=dabai+1", R1)
    print("canguan=canming-1", R2)
    print("direct", DIRECT_ENTRIES, "params", PARAMS,
          "ratio", round(DIRECT_ENTRIES / PARAMS, 2))
    print("wrote", OUT)
