# -*- coding: utf-8 -*-
"""共同代数结构：六位卦象、六十甲子、十二支关系、五行生克。

只做数学结构与可派生边界；不把坐标重编码称为原创理论，不赋吉凶。
"""

import json
import os
from itertools import product

import sixyao as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "foundations_20261203.json")


def z10_z12():
    pairs = [(s, b) for s in range(10) for b in range(12)]
    valid = [(s, b) for s, b in pairs if (s - b) % 2 == 0]
    invalid = [p for p in pairs if p not in valid]
    assert len(pairs) == 120 and len(valid) == 60 and len(invalid) == 60
    gen = [(n % 10, n % 12) for n in range(60)]
    assert sorted(gen) == sorted(valid)
    # Z60 -> Z5 x Z12 同构（gcd 5,12=1）；同时给出 n mod 10 的干。
    crt = [(n % 5, n % 12) for n in range(60)]
    assert len(set(crt)) == 60
    xun = []
    for k in range(6):
        start = k * 10
        branches = {(start + i) % 12 for i in range(10)}
        kong = [b for b in range(12) if b not in branches]
        assert len(kong) == 2
        xun.append({"xun": k, "start": start, "kong": kong})
    return {
        "pairs_full": len(pairs), "parity_subgroup": len(valid),
        "parity_invalid": len(invalid), "generator": [1, 1],
        "is_cyclic": True, "crt_5x12_bijective": True,
        "xun": xun,
        "note": "60甲子是Z10×Z12的指数2、60元循环子群；不是120元直积。",
    }


def wuxing():
    S1 = [(x + 1) % 5 for x in range(5)]
    S2 = [(x + 2) % 5 for x in range(5)]
    S2_via_s1 = [S1[S1[x]] for x in range(5)]
    assert S2 == S2_via_s1
    return {
        "sheng": S1, "ke": S2, "ke_equals_sheng_squared": True,
        "generated_group_order": 5,
        "note": "生、克是同一5循环的1次与2次幂；克不是独立生成元。",
    }


def branch_v4():
    C = [(x + 6) % 12 for x in range(12)]
    H = [(1 - x) % 12 for x in range(12)]
    Hai = [(7 - x) % 12 for x in range(12)]
    assert [C[H[x]] for x in range(12)] == Hai
    assert [H[C[x]] for x in range(12)] == Hai
    assert all(C[C[x]] == x and H[H[x]] == x and Hai[Hai[x]] == x
               for x in range(12))
    seen = set()
    orbits = []
    for x in range(12):
        if x in seen:
            continue
        orb = sorted({x, C[x], H[x], Hai[x]})
        assert len(orb) == 4
        seen |= set(orb)
        orbits.append(orb)
    assert len(orbits) == 3
    triads = [sorted({r % 12, (r + 4) % 12, (r + 8) % 12}) for r in range(4)]
    triad_perm = []
    for tri in triads:
        img = sorted({C[x] for x in tri})
        assert img in triads
        triad_perm.append({"triad": tri, "C_image": img})
    xing = [sorted({2, 5, 8}), sorted({1, 10, 7}), sorted({0, 3}),
            sorted({4, 6, 9, 11})]
    xing_v4 = []
    for g in xing:
        imgC = sorted({C[x] for x in g})
        imgH = sorted({H[x] for x in g})
        xing_v4.append({"group": g, "C_image": imgC,
                        "C_is_xing_group": imgC in xing,
                        "H_image": imgH, "H_is_xing_group": imgH in xing})
    return {
        "C_chong": C, "H_he": H, "Hai_composite": Hai,
        "group": "V4 = Z2 x Z2", "orbits": orbits,
        "triad_permutation_by_V4": triad_perm,
        "xing_groups": xing, "xing_v4": xing_v4,
        "note": "冲、合、害生成V4；12支分成3个四元轨道。三合被V4置换；三刑不是V4不变，需额外规则。",
    }


def hexagram_palace():
    bits = [h["bits"] for h in S.HEXES.values()]
    assert len(bits) == 64 and len(set(bits)) == 64
    palaces = {}
    for b in bits:
        p = S.PALACE_INFO[b]["palace"]
        palaces.setdefault(p, []).append(b)
    assert all(len(v) == 8 for v in palaces.values())
    return {"hexagrams": 64, "palaces": {k: len(v) for k, v in palaces.items()},
            "note": "Z2^6有64元；八宫是8个基点+8个翻转掩码的额外划分，不是Z2^6本身唯一给出。"}


def nayin_loss():
    tuples = {}
    for h in S.HEXES.values():
        t = tuple(h["nayin"])
        tuples.setdefault(t, []).append(h["bits"])
    collisions = {k: v for k, v in tuples.items() if len(v) > 1}
    return {"hexagrams": 64, "distinct_nayin_tuples": len(tuples),
            "collision_tuples": len(collisions),
            "max_preimage": max(len(v) for v in tuples.values()),
            "note": "卦画到纳支六元组是多对一；不能由纳支反推唯一卦画，纳支表是额外规则。"}


def no_go():
    # Z2^6 的指数为2；Z60 的指数为60，故不同构。
    assert 2 != 60
    # 同态 Z2^6 -> Z60 的像只能落在2扭元素 {0,30}。
    two_torsion = [x for x in range(60) if (2 * x) % 60 == 0]
    assert two_torsion == [0, 30]
    return {
        "z2_6_exponent": 2, "z60_exponent": 60,
        "isomorphic": False,
        "hom_image_subset": two_torsion,
        "common_quotient": "Z2 (奇偶/阴阳位)",
        "note": "64卦与60甲子不能作为群同构统一；只能有奇偶等弱共同商，或额外结构耦合。",
    }


def main():
    data = {
        "date": "2026-12-03",
        "z10_z12": z10_z12(),
        "wuxing": wuxing(),
        "branch_v4": branch_v4(),
        "hexagram_palace": hexagram_palace(),
        "nayin_loss": nayin_loss(),
        "no_go": no_go(),
        "scope": "数学结构与本项目采用的传统规则；不赋吉凶，不作现实预测。",
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("60甲子:", data["z10_z12"]["parity_subgroup"], "元循环子群")
    print("五行: 克=生^2，生成群阶", data["wuxing"]["generated_group_order"])
    print("十二支 V4 轨道:", data["branch_v4"]["orbits"])
    print("纳支六元组 distinct:", data["nayin_loss"]["distinct_nayin_tuples"], "/64")
    print("Z2^6 与 Z60 同构:", data["no_go"]["isomorphic"])
    print("写入", OUT)


if __name__ == "__main__":
    main()
