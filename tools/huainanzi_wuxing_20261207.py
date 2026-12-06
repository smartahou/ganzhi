# -*- coding: utf-8 -*-
"""《淮南子·天文训》五行关系类型：义保专制困（2026-12-07，批次 r7）

原文：
甲乙寅卯，木也；丙丁巳午，火也；戊己四季，土也；庚辛申酉，金也；壬癸亥子，水也。
水生木，木生火，火生土，土生金，金生水。
子生母曰义，母生子曰保，子母相得曰专，母胜子曰制，子胜母曰困。
以胜击杀，胜而无报；以专从事，而有功；以义行理，名立而不堕；以保畜养，万物蕃昌；以困举事，破灭死亡。

本脚本给出一种能覆盖 25 个有序对的自然形式化，不宣称唯一原典读法。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "huainanzi_wuxing_relations_20261207.json")

P = ["木", "火", "土", "金", "水"]
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
BEHAVIOR = {"保": "万物蕃昌", "义": "名立而不堕", "专": "有功", "制": "胜而无报", "困": "破灭死亡"}


def relation(x, y):
    if x == y:
        return "专"
    if SHENG[x] == y:
        return "保"
    if SHENG[y] == x:
        return "义"
    if KE[x] == y:
        return "制"
    if KE[y] == x:
        return "困"
    return "?"


def main():
    matrix = {x: {y: relation(x, y) for y in P} for x in P}
    swap = {"保": "义", "义": "保", "制": "困", "困": "制", "专": "专", "?": "?"}
    matrix_child = {x: {y: swap[matrix[y][x]] for y in P} for x in P}
    flat = [matrix[x][y] for x in P for y in P]
    counts = {k: flat.count(k) for k in ["专", "保", "义", "制", "困", "?"]}
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r7",
                 "source": "《淮南子·天文训》",
                 "quote": "子生母曰义，母生子曰保，子母相得曰专，母胜子曰制，子胜母曰困。",
                 "scope": "五名与五行生克的有向关系类型；两种参照系形式化，不是唯一原典读法。",
                 "warning": "原文未逐对列出 25 格；母/子参照系未明。矩阵A/B互为转置+保义/制困互换；需 Claude 原典核对。"},
        "sheng_cycle": SHENG, "ke_cycle": KE,
        "relation_definition_mother": {
            "专": "x=y（同气/相得）",
            "保": "x生y（x为母，y为子）",
            "义": "y生x（反向生）",
            "制": "x克y（x为母，y为子）",
            "困": "y克x（反向克）"
        },
        "relation_definition_child": {
            "专": "x=y",
            "保": "y生x（y为母，x为子）",
            "义": "x生y",
            "制": "y克x",
            "困": "x克y"
        },
        "matrix_mother_perspective": matrix,
        "matrix_child_perspective": matrix_child,
        "counts": counts,
        "behavior": BEHAVIOR,
        "coverage": "25/25 有序对均落在一类；无 '?'" if counts.get("?", 0) == 0 else "存在未分类",
        "findings": [
            "义/保/专/制/困可形式化为五行有序对的五类关系：同、正向生、反向生、正向克、反向克。",
            "这不是后世‘生克’两分；它同时编码方向（保/义、制/困）与同气（专）。",
            "五类各有行为后果：保→蕃昌，义→名立，专→有功，制→胜而无报，困→破灭死亡。",
            "原文没有明确母/子参照系：矩阵A（母视角）与矩阵B（子视角）互为转置并互换保/义、制/困；两表都覆盖25对。",
            "若按‘母生子曰保’的字面，A更自然；但原文未逐格列出，不能当唯一原文算法。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("counts", counts)
    for x in P:
        print(x, matrix[x])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
