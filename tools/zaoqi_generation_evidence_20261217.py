# -*- coding: utf-8 -*-
"""早期术数自然原型扩展检验 · 2026-12-17 (r7)

用户第 II 项：以禹须臾、刑德为起点，检验其他术数规则是否有自然/天文/历法原型。
原则：自然观察 / 历法约定 / 数学推演 / 象征解释 / 经验预测 分别标注，不预设同源。
本脚本只做可计算的生成证据，不扩抽象分类。

输出：research/zaoqi_generation_evidence_20261217.json
"""
import json
import os
import math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "zaoqi_generation_evidence_20261217.json")

GAN = list("甲乙丙丁戊己庚辛壬癸")
ZHI = list("子丑寅卯辰巳午未申酉戌亥")


def xingde_A():
    de_chain = ["木", "金", "火", "水", "土"]
    xing_chain = ["木", "金", "火", "水"]
    rows = []
    for y in range(0, 21):
        de = de_chain[y % 5]
        xg = xing_chain[y % 4]
        if y <= 4 or y in (15, 16, 19, 20):
            rows.append({"year": y, "de": de, "xing": xg, "same_palace": de == xg})
    lcm = 4 * 5 // math.gcd(4, 5)
    return {"de_period": 5, "xing_period": 4, "lcm": lcm,
            "text": "合四岁而离，离十六岁而复合",
            "check": "前四年同宫(n=0..3)后第4年德入土而刑回木，分离16年第20年复合",
            "sample_rows": rows,
            "verdict": "数学推演：合离=min lcm(4,5)=20，与原文明文一致；非自然观察可直接得。"}


def qishe_6n():
    seq = [6 * n - 1 for n in range(0, 7)]
    return {"rule": "上朔/节上朔以 6 日进一位；年首=立春前一日",
            "six_n_minus_1": seq,
            "note": "6 来自 366=6x61、61=1 (mod 60) 的整除关系，是历法约定加数学，不是观测常量。",
            "verdict": "数学/约定；不可当作真实天象恒等式。"}


def jianchu_phase():
    names = ["建", "除", "满", "平", "定", "执", "破", "危", "成", "收", "开", "闭"]
    demo = {}
    for mb in ["寅", "卯", "辰"]:
        mi = ZHI.index(mb)
        demo[mb] = {ZHI[(mi + k) % 12]: names[k] for k in range(12)}
    return {"phase_function": "k=(日支-月建) mod 12",
            "names": names,
            "demo_monthbuild": demo,
            "verdict": "名目=纯数学相位；月建来自斗柄所指(历法约定)。数学稳定，吉凶估值不稳定。"}


def nayin_60():
    wx30 = ["金", "火", "木", "土", "金", "火", "水", "土", "金", "木",
            "水", "土", "火", "木", "水", "金", "火", "木", "土", "金",
            "火", "水", "土", "金", "木", "水", "土", "火", "木", "水"]
    pairs = []
    for i in range(60):
        g = GAN[i % 10]
        z = ZHI[i % 12]
        pairs.append((g + z, wx30[i // 2]))
    return {"count": len(pairs),
            "note": "六十甲子两两成对共 30 纳音，五行按固定序列循环，可由算法确定性生成。",
            "first12": pairs[:12],
            "verdict": "数学/约定：纳音是六十甲子的确定性函数(隔八相生/大衍)，非天文观测。"}


def ershibaxiu():
    du = {"角": 12, "亢": 9, "氐": 15, "房": 5, "心": 5, "尾": 18, "箕": 11,
          "斗": 26, "牛": 8, "女": 12, "虚": 10, "危": 17, "室": 16, "壁": 9,
          "奎": 16, "娄": 12, "胃": 14, "昴": 11, "毕": 16, "觜": 2, "参": 9,
          "井": 33, "鬼": 4, "柳": 15, "星": 7, "张": 18, "翼": 18, "轸": 17}
    vals = list(du.values())
    return {"n": len(vals), "min": min(vals), "max": max(vals),
            "mean": round(sum(vals) / len(vals), 2),
            "equal_28_us": round(365.25 / 28, 2),
            "verdict": "伪：28宿距度极不等(2到33度)，非28等分。28是选取的宿数，不是自然均分。"}


def main():
    payload = {
        "meta": {
            "date": "2026-12-17", "batch": "20261217_r7",
            "scope": "早期术数自然原型的可计算生成证据；分标注 自然/历法约定/数学推演/象征。",
            "warning": "数学可生成不等于自然观察；历法约定不等于天文恒等；不据此推断吉凶效力。",
        },
        "A_xingde_A_lcm": xingde_A(),
        "B_six_day_grid": qishe_6n(),
        "C_jianchu_phase": jianchu_phase(),
        "D_nayin": nayin_60(),
        "E_28xiu_unequal": ershibaxiu(),
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=str)

    print("A lcm", payload["A_xingde_A_lcm"]["lcm"], "|", payload["A_xingde_A_lcm"]["verdict"])
    print("B 6n-1", payload["B_six_day_grid"]["six_n_minus_1"])
    print("C 建除 寅月", payload["C_jianchu_phase"]["demo_monthbuild"]["寅"])
    print("D 纳音前12", payload["D_nayin"]["first12"])
    e = payload["E_28xiu_unequal"]
    print("E 28宿 min/max/mean", e["min"], e["max"], e["mean"], "等分", e["equal_28_us"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
