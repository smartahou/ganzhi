# -*- coding: utf-8 -*-
"""原创理论·术数关系的「模算术核」 · 2026-12-07 (r9)

假说 H：地支诸关系（冲/会/合/刑/六合/六害/长生）多数是 Z12 的模算术必然结构；
        天干五合/冲 是 Z10 的模算术；凡不能表为 i±j≡c 或 i+j≡c 的，必是"约定/经验"附加。
分类：N=数学必然(由 12/10 的除数结构强制) / C=约定(偏移/标签/五行赋值) / E=经验附加(违反算术)。

并给出可检验的派生预测：
 P1 六害 = 六合 与 六冲 的复合（offset 相差 6）。
 P2 Z12 的三元循环分解只有 step∈{4,8}(=三合)，故"三合"是唯一的循环三元分解；
    "三会"是连续块(step1)分解；"刑"的寅巳申/丑戌未是 step3 的 3选4，非强制→标记 C/E。
输出：research/dizhi_modcore_20261207.json
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "dizhi_modcore_20261207.json")

ZHI = list("子丑寅卯辰巳午未申酉戌亥")
GAN = list("甲乙丙丁戊己庚辛壬癸")
zi = lambda x: ZHI.index(x)
gi = lambda x: GAN.index(x)

# ---- 实测传统关系（endash 列表）----
CHONG = [("子", "午"), ("丑", "未"), ("寅", "申"), ("卯", "酉"), ("辰", "戌"), ("巳", "亥")]
LIUHE = [("子", "丑"), ("寅", "亥"), ("卯", "戌"), ("辰", "酉"), ("巳", "申"), ("午", "未")]
LIUHAI = [("子", "未"), ("丑", "午"), ("寅", "巳"), ("卯", "辰"), ("申", "亥"), ("酉", "戌")]
SANHE = {"申子辰": "水", "亥卯未": "木", "寅午戌": "火", "巳酉丑": "金"}
SANHUI = {"寅卯辰": "木", "巳午未": "火", "申酉戌": "金", "亥子丑": "水"}
SANXING = [["寅", "巳", "申"], ["丑", "戌", "未"], ["子", "卯"], ["辰", "午", "酉", "亥"]]


def check_chong():
    return all((zi(b) - zi(a)) % 12 == 6 for a, b in CHONG), "j−i≡6 mod12"


def check_liuhe():
    return all((zi(a) + zi(b)) % 12 == 1 for a, b in LIUHE), "i+j≡1 mod12 (关于0.5反射)"


def check_liuhai():
    return all((zi(a) + zi(b)) % 12 == 7 for a, b in LIUHAI), "i+j≡7 mod12"


def check_sanhe():
    ok = True
    detail = []
    for grp in SANHE:
        idx = sorted(zi(c) % 12 for c in grp)
        # 检查是否步长4三元（同一 <4> 陪集）
        s = set((zi(grp[0]) + 4 * k) % 12 for k in range(3))
        detail.append({"grp": grp, "step4_coset": s, "actual": set(idx), "match": s == set(idx)})
        ok = ok and (s == set(idx))
    return ok, detail


def check_sanhui():
    ok = True
    for grp in SANHUI:
        idx = [zi(c) for c in grp]
        if not ((idx[1] - idx[0]) % 12 == 1 and (idx[2] - idx[1]) % 12 == 1):
            ok = False
    return ok, "模12连续三支(step1, 含回绕)"


def check_xing():
    detail = []
    for grp in SANXING:
        idx = [zi(c) for c in grp]
        diffs = [(idx[i + 1] - idx[i]) % 12 for i in range(len(idx) - 1)]
        step3 = all(d % 12 in (3, 9) for d in diffs) and len(idx) == 3
        detail.append({"grp": grp, "diffs": diffs, "step3_triple": step3,
                       "len": len(idx)})
    return detail


def check_changsheng():
    # 五行长生起点
    cs = {"木": "亥", "火": "寅", "金": "巳", "水": "申", "土(变)": "午/申"}
    starts = {k: zi(v.split("/")[0]) for k, v in cs.items() if "/" not in v}
    # 木火金水 是否 step3 陪集
    vals = sorted(starts.values())
    step3 = all((vals[i + 1] - vals[i]) % 12 == 3 for i in range(len(vals) - 1))
    return {"starts": cs, "four_indices": vals, "step3_lattice": step3,
            "note": "木火金水长生=亥寅巳申(步3); 土长生午/申为变体→约定"}


def predict_liuhai_from_he_chong():
    # 害 = 合(反射1) 后接 冲(+6): j = (1 - i) + 6 = 7 - i
    pred = set()
    for i in range(12):
        j = (1 - i + 6) % 12
        pred.add(frozenset((ZHI[i], ZHI[j])))
    actual = set(frozenset(p) for p in LIUHAI)
    return pred == actual


def gan_relations():
    wuhe = [("甲", "己"), ("乙", "庚"), ("丙", "辛"), ("丁", "壬"), ("戊", "癸")]
    he_ok = all((gi(b) - gi(a)) % 10 == 5 for a, b in wuhe)
    chong = [("甲", "庚"), ("乙", "辛"), ("丙", "壬"), ("丁", "癸")]
    chong_ok = all((gi(b) - gi(a)) % 10 == 6 for a, b in chong)
    return {"wuhe_step5": he_ok, "chong_step6": chong_ok,
            "note": "戊己居中无冲→例外(约定); 五合化五行(甲己土…)为约定赋值"}


def main():
    ch_ok, ch_f = check_chong()
    lh_ok, lh_f = check_liuhe()
    hh_ok, hh_f = check_liuhai()
    sh_ok, sh_det = check_sanhe()
    hu_ok, hu_f = check_sanhui()
    xing_det = check_xing()
    cs = check_changsheng()
    p1 = predict_liuhai_from_he_chong()
    gan = gan_relations()

    classification = [
        {"rel": "六冲", "formula": ch_f, "holds": ch_ok, "class": "N"},
        {"rel": "六合", "formula": lh_f, "holds": lh_ok, "class": "N+C(reflection1偏移为约定)"},
        {"rel": "六害", "formula": hh_f, "holds": hh_ok, "class": "N+C(7=1+6)"},
        {"rel": "三合", "formula": "step4 coset", "holds": sh_ok, "class": "N(唯一循环三元分解)"},
        {"rel": "三会", "formula": "step1 连续块", "holds": hu_ok, "class": "N(块分解)+C(五行赋值)"},
        {"rel": "三刑(寅巳申/丑戌未)", "formula": "step3 三元", "holds": all(d["step3_triple"] for d in xing_det if d["len"] == 3), "class": "部分N"},
        {"rel": "三刑(子卯/自刑)", "formula": "不能表为 i±j≡c", "holds": False, "class": "E(经验附加)"},
        {"rel": "长生(木火金水)", "formula": "step3 lattice 亥寅巳申", "holds": cs["step3_lattice"], "class": "N"},
        {"rel": "长生(土)", "formula": "午/申 变体", "holds": False, "class": "C(约定)"},
        {"rel": "天干五合", "formula": "j−i≡5 mod10", "holds": gan["wuhe_step5"], "class": "N+C(化五行)"},
        {"rel": "天干冲", "formula": "j−i≡6 mod10", "holds": gan["chong_step6"], "class": "N+E(戊己无冲例外)"},
    ]

    payload = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r9",
                 "theory": "地支/天干关系的模算术核 H",
                 "legend": "N=数学必然 C=约定 E=经验附加"},
        "checks": {
            "六冲": ch_ok, "六合": lh_ok, "六害": hh_ok, "三合": sh_ok, "三会": hu_ok,
        },
        "sanhe_detail": sh_det, "xing_detail": xing_det, "changsheng": cs,
        "prediction_P1_liuhai=he∘chong": p1,
        "gan": gan,
        "classification": classification,
        "core_claim": "地支关系的骨是 Z12 模算术：冲+6、合(反射1)、害(反射7)、"
                      "三合=step4、三会=step1块、长生=step3；凡不符合模式的(子卯刑/自刑/土长生/土无冲)"
                      "必为约定或经验附加。天干同理于 Z10(五合step5、冲step6)。",
        "falsifiable": [
            "P1: 六害 必等于 六合∘六冲(offset+6) — 已验 true。",
            "P2: Z12 三元循环分解唯 step∈{4,8}⇒'三合'唯一; 若另有等价的循环三元'合'则 H 失败。",
            "P3: 任何'合/害/冲'关系必须是 i+j≡c 或 i−j≡c; 若发现某传统'合'无法表为此式, 则其为约定层, H 限用于必然层。",
        ],
        "anti_evidence_condition": "若'三合'局可被证明非 step4 陪集、或六冲非 +6，则 H 的 N 层被推翻。",
    }
    json.dump(payload, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)

    print("六冲 j−i≡6:", ch_ok)
    print("六合 i+j≡1:", lh_ok)
    print("六害 i+j≡7:", hh_ok)
    print("三合 step4:", sh_ok)
    print("三会 step1:", hu_ok)
    print("三刑:", [(d["grp"], d["diffs"], d["step3_triple"]) for d in xing_det])
    print("长生 step3:", cs["step3_lattice"], cs["four_indices"])
    print("P1 六害=合∘冲:", p1)
    print("天干五合 step5 / 冲 step6:", gan["wuhe_step5"], gan["chong_step6"])
    print("--- 分类 ---")
    for c in classification:
        print(f"  {c['rel']:<16} holds={c['holds']!s:<5} {c['class']}")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
