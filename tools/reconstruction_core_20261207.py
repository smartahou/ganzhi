# -*- coding: utf-8 -*-
"""从零重建：生成核与"为何是 5/10/12/60" · 2026-12-07 (r10)

思想实验：已知自然观察(昼夜→2，可见行星/五材→5，朔望月/岁星→12)与算术，
能否**导出**干支诸结构？哪些必然、哪些约定？

核心结果：
 1. 天干 Z10 ≅ Z2 × Z5（阴阳 × 五行）——严格 CRT（gcd(2,5)=1）；天干编码 i↦(i mod2, ⌊i/2⌋) 即为(阴阳,五行)。
 2. 地支 Z12 来自 12 月/岁星；其"五行分布"(寅卯木…)非 CRT，是**约定**(土散四季)。
 3. 干支 Z60 = lcm(10,12)，且合法组合仅 60（(g,z) 同奇偶）——必然。
 4. **为何是 5 而不是 3/4/6/7**：唯一使{+1(生),+2(克)}的 ± 集 {±1,±2} 恰好铺满全部非零差、
    且 克非自逆(2²≠0, 2≠−2) 的模数就是 n=5——五行=Z5 是**数学唯一**的二元关系整洁结构。
 5. 地支关系的"必然vs可选"：三合=step4唯一循环三元分解(N)；六合/六害=反射偏移(c=1,7)中"用哪两个"是可选。
输出：research/reconstruction_core_20261207.json
"""
import json
import os
from math import gcd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "reconstruction_core_20261207.json")


def z10_is_z2xz5():
    GAN = list("甲乙丙丁戊己庚辛壬癸")
    base = list("木火土金水")
    rows = []
    ok = True
    for i, g in enumerate(GAN):
        yinyang = ["阳", "阴"][i % 2]
        wx = base[(i // 2) % 5]
        rows.append({"干": g, "i": i, "阴阳": yinyang, "五行": wx})
    # 验证: 传统 甲乙木、丙丁火、戊己土、庚辛金、壬癸水
    trad = {"甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土", "己": "土",
            "庚": "金", "辛": "金", "壬": "水", "癸": "水"}
    ok = all(r["五行"] == trad[r["干"]] for r in rows)
    return {"gan": rows, "gan_wuxing_matches_tradition": ok,
            "claim": "天干 i↦(i mod2=阴阳, ⌊i/2⌋=五行) 即 Z10≅Z2×Z5；天干=阴阳×五行，算术必然(CRT)。"}


def why_five():
    """检验模数 n: 生=+1, 克=+2, 被生=−1, 被克=−2。
    要求四关系 {生,克,被生,被克}={±1,±2} **互异**且**恰等于全部非零差** → 每元素对每种关系各有一对象。"""
    res = {}
    for n in (3, 4, 5, 6, 7, 8):
        types = {(1) % n, (2) % n, (-1) % n, (-2) % n}
        four_distinct = (len(types) == 4)
        covers_all = (types == set(range(1, n)))
        valid = four_distinct and covers_all
        res[n] = {"四关系互异(生≠克≠被生≠被克)": four_distinct,
                  "覆盖全部非零差": covers_all,
                  "有效二元五行结构": valid,
                  "四类型": sorted(types)}
    passed = [n for n, v in res.items() if v["有效二元五行结构"]]
    return {"by_modulus": res, "valid_moduli": passed,
            "claim": "唯一使 {生,克,被生,被克}={±1,±2} 四类互异且铺满全部非零差的模数是 n=5"
                     f"（实测有效={{ {','.join(map(str,passed))} }}）。"
                     "n=3 时 克=被生(仅2类,退化)，n=4 克自逆，n≥6 覆盖不全。故五行=Z5 是关系整洁性的数学唯一解。"}


def ganzhi_60():
    GAN = list("甲乙丙丁戊己庚辛壬癸")
    ZHI = list("子丑寅卯辰巳午未申酉戌亥")
    pairs = [(g, z) for i in range(60) for g, z in [(GAN[i % 10], ZHI[i % 12])]]
    valid = [(g, z) for g in GAN for z in ZHI
             if (GAN.index(g) % 2) == (ZHI.index(z) % 2)]
    return {"lcm(10,12)": 60, "sync_pairs_count": len(valid),
            "claim": "干支=Z60=lcm(10,12)；合法组合仅 60（天干地支同奇偶，阳配阳阴配阴）——必然。"}


def dizhi_relations_forced_vs_optional():
    n = 12
    # 三元循环分解：step s 使 +s 的轨道大小=3 → gcd(12,s)=4 → s∈{4,8}(同陪集)
    step_decomps = sorted({s for s in range(1, 12) if 12 // gcd(12, s) == 3})  # 给出 order-3
    # 反射偏移 c：关系 i+j≡c。传统六合用 c=1、六害用 c=7(=1+6)；可为任一 c
    reflection_offsets = list(range(12))
    # 连续三块(三会) 起点
    return {
        "sanhe_step_decompositions(order3)": step_decomps,
        "sanhe_unique_partition": "step 4/8 给出同一 4 组三元陪集 ⇒ 三合分组唯一(N)",
        "reflection_offsets_possible": reflection_offsets,
        "wuxing_used_offsets": {"六合": 1, "六害": 7},
        "claim": "三合分组由 Z12 除数结构强制(唯一)；六合/六害的反射偏移 c 可为 0..11 任取，"
                 "传统取 1 与 7(=1+6) 属**约定**(虽 7 与 1 差 6=冲，具结构美感但非唯一)。",
    }


def main():
    payload = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r10",
                 "topic": "从零重建：生成核 Z2/Z5/Z10/Z12/Z60 与 必然/约定分类"},
        "gan_z10_z2xz5": z10_is_z2xz5(),
        "why_five_unique": why_five(),
        "ganzhi_60": ganzhi_60(),
        "dizhi_relations": dizhi_relations_forced_vs_optional(),
        "generative_core": {
            "primitives": ["Z2(阴阳:昼夜)", "Z5(五行:五材/五行星)", "Z12(地支:朔望月/岁星近似)"],
            "derived": {"Z10": "Z2×Z5=天干", "Z60": "lcm(10,12)=干支"},
            "claim": "全部纪日/关系结构由 {Z2,Z5,Z12} 三个循环群 + 若干 step/反射算子生成；"
                     "其余(神煞/救应/旺衰/空亡)是叠在其上的独立层(见 C5 报告)。",
        },
    }
    json.dump(payload, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("天干=Z2×Z5 验证(五行符合传统):", payload["gan_z10_z2xz5"]["gan_wuxing_matches_tradition"])
    wf = payload["why_five_unique"]
    print("有效五行模数:", wf["valid_moduli"], "(应为 [5])")
    for n, v in wf["by_modulus"].items():
        print(f"  n={n}: 四关系互异={v['四关系互异(生≠克≠被生≠被克)']} 覆盖={v['覆盖全部非零差']} 有效={v['有效二元五行结构']} 类型={v['四类型']}")
    print("干支同步组合:", payload["ganzhi_60"]["sync_pairs_count"])
    print("三合step分解(order3):", payload["dizhi_relations"]["sanhe_step_decompositions(order3)"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
