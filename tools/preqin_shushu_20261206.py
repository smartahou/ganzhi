# -*- coding: utf-8 -*-
"""先秦秦汉术数结构：周期、相位与等价性（2026-12-06，批次 r3）

对象：
  1) 建除十二神：睡虎地秦简《日书》甲种《除》篇 vs 后世通书/协纪；
  2) 二十八宿：睡虎地《日书》甲种《星》篇 vs 后世二十八宿值日；
  3) 黄黑道十二神：与建除同为 12 周期，但是否同构/同相位；
  4) 刑德：七舍/二十日两种周期假设的组合周期（文本未完整编码，标为待核）。

输出：research/preqin_shushu_structures_20261206.json
不预设后世术数源自同一个完整先秦体系；只比较可复算的结构。
"""
import json
import math
import os
from itertools import product

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "preqin_shushu_structures_20261206.json")

BRANCH = "子丑寅卯辰巳午未申酉戌亥"

# 睡虎地秦简《日书》甲种《除》篇的十二神名（“盈”后世作“满”，“启”避讳作“开”；待原简核对）
JIANCHU_QIN = ["建", "除", "盈", "平", "定", "执", "破", "危", "成", "收", "启", "闭"]
JIANCHU_LATER = ["建", "除", "满", "平", "定", "执", "破", "危", "成", "收", "开", "闭"]
JIANCHU_SYNONYM = {"盈": "满", "启": "开"}

# 二十八宿：睡虎地《星》篇名 vs 后世通名；同序，仅名称/写法差异
XIU_QIN = ["角", "亢", "氐", "房", "心", "尾", "箕", "斗", "牵牛", "婺女", "虚", "危",
           "营室", "东壁", "奎", "娄", "胃", "昴", "毕", "觜巂", "参", "东井", "舆鬼",
           "柳", "七星", "张", "翼", "轸"]
XIU_LATER = ["角", "亢", "氐", "房", "心", "尾", "箕", "斗", "牛", "女", "虚", "危",
             "室", "壁", "奎", "娄", "胃", "昴", "毕", "觜", "参", "井", "鬼",
             "柳", "星", "张", "翼", "轸"]
XIU_SYNONYM = {"牵牛": "牛", "婺女": "女", "营室": "室", "东壁": "壁",
               "觜巂": "觜", "东井": "井", "舆鬼": "鬼", "七星": "星"}

# 黄黑道十二神（青龙起，固定黄/黑）
HUANGHEI = ["青龙", "明堂", "天刑", "朱雀", "金匮", "天德",
            "白虎", "玉堂", "天牢", "玄武", "司命", "勾陈"]
HUANGHEI_COLOR = ["黄", "黄", "黑", "黑", "黄", "黄", "黑", "黄", "黑", "黑", "黄", "黑"]

# 后世建除黄黑歌诀：“建满平收黑，除危定执黄，成开皆可用，闭破不相当”
JIANCHU_COLOR = ["黑", "黄", "黑", "黑", "黄", "黄", "黑", "黄", "黄", "黑", "黄", "黑"]


def lcm(a, b):
    return a * b // math.gcd(a, b)


def cyclic_shift_equiv(a, b):
    if len(a) != len(b):
        return {"equivalent": False, "reason": "length differs"}
    n = len(a)
    shifts = []
    for k in range(n):
        if all(a[(i + k) % n] == b[i] for i in range(n)):
            shifts.append(k)
    return {"equivalent": bool(shifts), "shifts": shifts, "n": n}


def name_normalize(seq, syn):
    return [syn.get(x, x) for x in seq]


def jianchu_phase(month_branch, day_branch):
    """建除：月建上起建，顺行。返回 (神名, 序号0-11)。"""
    m = BRANCH.index(month_branch)
    d = BRANCH.index(day_branch)
    k = (d - m) % 12
    return JIANCHU_LATER[k], k


def binary_runs(seq):
    """连续 1 的长度列表（循环）。"""
    n = len(seq)
    if all(x == 1 for x in seq):
        return [n]
    if all(x == 0 for x in seq):
        return []
    # 找一个 0 起点
    start = next(i for i, x in enumerate(seq) if x == 0)
    runs, cur = [], 0
    for i in range(n):
        x = seq[(start + i) % n]
        if x == 1:
            cur += 1
        elif cur:
            runs.append(cur)
            cur = 0
    if cur:
        runs.append(cur)
    return runs


def main():
    out = {
        "meta": {
            "date": "2026-12-06",
            "batch": "20261206_r3",
            "scope": "早期日书建除/二十八宿/黄黑道/刑德的结构比较；可复算部分与待核部分分开。",
            "principle": "不预设后世术数源自同一个完整先秦体系；只比较周期、相位、名称与估值函数。",
            "source_caveats": [
                "简号/释文以原报告为准；本文件不伪造简号。",
                "睡虎地‘盈/启’与后世‘满/开’的对应按通行释读，待原简核对。",
                "刑德七舍/二十日周期未完整编码，只给两种假设的组合周期。",
                "后世建除黄黑歌诀晚出，不能直接当秦汉建除估值。"
            ]
        },
        "sources": [
            {"id": "S1", "text": "睡虎地秦墓竹简《日书》甲种《除》篇", "use": "建除十二神名与月建起例"},
            {"id": "S2", "text": "睡虎地秦墓竹简《日书》甲种《星》篇", "use": "二十八宿名与占辞"},
            {"id": "S3", "text": "孔家坡汉简《日书》建除篇（待核）", "use": "秦汉建除异同"},
            {"id": "S4", "text": "《协纪辨方书》建除十二神/黄黑道", "use": "后世定型规则"},
            {"id": "S5", "text": "马王堆帛书《刑德》", "use": "刑德七舍/运行；本轮未完整编码"},
            {"id": "S6", "text": "后世通书二十八宿值日", "use": "二十八宿周期与相位"}
        ],
        "cycles": {
            "ganzhi": {"length": 60, "generator": "10干×12支，lcm=60"},
            "jianchu": {"length": 12, "phase": "月建上起建，顺行；f(月建,日支)=(日支−月建) mod 12"},
            "xiu28": {"length": 28, "phase": "独立二十八宿日序；不由日支单独决定"},
            "huanghei": {"length": 12, "phase": "黄黑道十二神，另有起例"},
            "xingde_hyp": {"length_candidates": [20, 7], "note": "七舍/二十日待核"}
        },
        "lcm_table": [],
        "jianchu": {},
        "xiu28": {},
        "huanghei": {},
        "xingde": {},
        "findings": []
    }
    for a, b in [(60, 12), (60, 28), (60, 20), (60, 7), (12, 28), (12, 12), (28, 7)]:
        out["lcm_table"].append({"a": a, "b": b, "gcd": math.gcd(a, b), "lcm": lcm(a, b)})

    # 建除：秦/后世名称等价
    qin_norm = name_normalize(JIANCHU_QIN, JIANCHU_SYNONYM)
    out["jianchu"] = {
        "qin": JIANCHU_QIN,
        "later": JIANCHU_LATER,
        "qin_normalized": qin_norm,
        "name_equiv_after_synonym": qin_norm == JIANCHU_LATER,
        "synonym": JIANCHU_SYNONYM,
        "phase_check": {
            "正月建寅：寅日": jianchu_phase("寅", "寅"),
            "正月建寅：卯日": jianchu_phase("寅", "卯"),
            "正月建寅：丑日": jianchu_phase("寅", "丑"),
            "七月建申：申日": jianchu_phase("申", "申"),
        },
        "example_year_2024": {
            "note": "仅演示相位公式；月建按节气月，日支按干支日；未与具体通书逐日对照。",
            "sample": [
                {"month_branch": m, "day_branch": d, "shen": jianchu_phase(m, d)[0]}
                for m in ("寅", "卯") for d in ("子", "丑", "寅", "卯", "辰")
            ]
        },
        "structure": "Z12 循环；秦→清名称/顺序稳定，差异为盈→满、启→开（避讳/用字），不是结构变化。"
    }

    # 二十八宿：名称归一后同序
    xiu_norm = name_normalize(XIU_QIN, XIU_SYNONYM)
    out["xiu28"] = {
        "qin": XIU_QIN,
        "later": XIU_LATER,
        "qin_normalized": xiu_norm,
        "name_equiv_after_synonym": xiu_norm == XIU_LATER,
        "synonym": XIU_SYNONYM,
        "n": 28,
        "gcd_with_12": math.gcd(28, 12),
        "lcm_with_12": lcm(28, 12),
        "lcm_with_60": lcm(28, 60),
        "structure": "Z28 循环；与 12 支的 gcd=4，不能由日支单独定相；与 60 干支 lcm=420，需独立日序/历元。"
    }

    # 黄黑道 vs 后世建除黄黑
    hh_bin = [1 if c == "黄" else 0 for c in HUANGHEI_COLOR]
    jc_bin = [1 if c == "黄" else 0 for c in JIANCHU_COLOR]
    out["huanghei"] = {
        "order": HUANGHEI,
        "color": HUANGHEI_COLOR,
        "binary_yellow1": hh_bin,
        "yellow_runs": binary_runs(hh_bin),
        "jianchu_later_color": JIANCHU_COLOR,
        "jianchu_binary_yellow1": jc_bin,
        "jianchu_yellow_runs": binary_runs(jc_bin),
        "cyclic_shift_equiv_binary": cyclic_shift_equiv(jc_bin, hh_bin),
        "same_length_only": "两者都是 Z12，但黄/黑估值序列不是循环平移等价；12 周期相同只是表面相似。",
        "note": "建除黄黑歌诀晚出；秦汉建除的吉凶随事项而变，不是固定黄/黑二元。"
    }

    # 刑德：两种周期假设
    out["xingde"] = {
        "status": "未完整编码；以下只作组合周期计算，不当史实。",
        "if_cycle_20": {"lcm_with_60": lcm(20, 60), "commensurable": True,
                        "meaning": "若刑德为 20 日周期，则与 60 干支同周期，可由干支+历元决定。"},
        "if_cycle_7": {"lcm_with_60": lcm(7, 60), "commensurable": False,
                       "meaning": "若七舍为 7 日周期，则与 60 干支 lcm=420，需要独立日序。"},
        "text_caveat": "马王堆《刑德》七舍/运行的具体日序待原简释文核对；本轮不据此断言秦汉语数体系。"
    }

    # 发现
    out["findings"] = [
        {"id": "F1", "claim": "建除十二神是 Z12 循环，秦简与后世同序；差异是盈/满、启/开等用字，不是结构变化。",
         "evidence": "JIANCHU_QIN 归一后 == JIANCHU_LATER；相位公式 (日支−月建) mod 12 可复算。"},
        {"id": "F2", "claim": "二十八宿是 Z28 循环，名称归一后秦简与后世同序；但与 12 支 gcd=4、与 60 干支 lcm=420，不能由干支单独决定。",
         "evidence": "XIU_QIN 归一后 == XIU_LATER；gcd(28,12)=4，lcm(28,60)=420。"},
        {"id": "F3", "claim": "黄黑道与建除同为 Z12，但黄/黑估值序列不是循环平移等价；同周期长度不等于同结构。",
         "evidence": "binary cyclic shift equivalence = false；yellow_runs 不同。"},
        {"id": "F4", "claim": "后世建除的固定黄黑估值是后加的估值层；不能反推秦汉建除已有同一黄黑二元。",
         "evidence": "秦汉建除吉凶随事项/日书条目而变；黄黑歌诀晚出。"},
        {"id": "F5", "claim": "刑德若为 20 日周期则可与干支同周期；若为七舍 7 日周期则 lcm=420。文本未定时，不把任一种当既定结构。",
         "evidence": "组合周期计算；原简释文待核。"},
        {"id": "F6", "claim": "后世择日不是从一个完整先秦体系线性推出，而是多个不同周期/估值层的组合：Z12 建除、Z28 宿、Z12 黄黑道、可能的 Z20/Z7 刑德。",
         "evidence": "各周期 gcd/lcm 与估值函数不同；名称相似不等于数学等价。"}
    ]
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("jianchu name equiv", out["jianchu"]["name_equiv_after_synonym"])
    print("xiu28 name equiv", out["xiu28"]["name_equiv_after_synonym"])
    print("huanghei shift equiv", out["huanghei"]["cyclic_shift_equiv_binary"])
    print("runs hh", out["huanghei"]["yellow_runs"], "jc", out["huanghei"]["jianchu_yellow_runs"])
    print("lcm", out["lcm_table"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
