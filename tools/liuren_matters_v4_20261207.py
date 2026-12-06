# -*- coding: utf-8 -*-
"""六壬多事项判断 v4 · 2026-12-07 (r9)

在 r8 失物 v3 基础上推广到 失物 / 行人归来 / 求官赴任 三类事项，坚持：
 - 各事项**用神/类神不同**，不合并；
 - 普通三传 vs 专传分离；
 - 救应(去凶)≠得成(需正向吉象)（T3 原则）；
 - 空亡按时域缺口参与（T5 候选），应期候选落出空/类神支；
 - 仍为**候选实现**，非盲测验证。

输入 case 显式给出盘面特征（天地盘/玄武链/类神/空亡/天将），便于 DeepSeek 喂真实案例。
输出：research/liuren_matters_v4_20261207.json
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "liuren_matters_v4_20261207.json")

ZHI = list("子丑寅卯辰巳午未申酉戌亥")
WX = {"寅": "木", "卯": "木", "巳": "火", "午": "火", "申": "金", "酉": "金",
      "亥": "水", "子": "水", "辰": "土", "戌": "土", "丑": "土", "未": "土"}

# 事项档案：用神/类神、吉象、凶象、应期基准
MATTER = {
    "失物": {
        "use_shen": "物品类神（物之支/将）",
        "ji": ["类神现", "类神不空", "类神不被盗"],
        "xiong": ["类神空", "类神焚/溺", "玄武生盗神旺逃"],
        "应期基": "类神之支 / 出空日",
    },
    "行人归来": {
        "use_shen": "行人（天乙/年命/六合/行人类神）",
        "ji": ["行人入传", "与日支相合", "天乙临"],
        "xiong": ["行人空", "行人入墓", "行人远隔"],
        "应期基": "行人类神之支 / 相合之日 / 出空",
    },
    "求官赴任": {
        "use_shen": "官星（官鬼）/贵人/文书（朱雀青龙）",
        "ji": ["官星旺相生身", "贵人临", "文书现"],
        "xiong": ["官星空", "官克身太甚", "朱雀空(文书不至)"],
        "应期基": "官星之支 / 贵人之支 / 文书出空",
    },
}


def relation(a, b):
    SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
    KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
    if a == b: return "比和"
    if SHENG.get(a) == b: return "a生b"
    if KE.get(a) == b: return "a克b"
    if SHENG.get(b) == a: return "b生a"
    if KE.get(b) == a: return "b克a"
    return "?"


def judge(case, matter):
    prof = MATTER[matter]
    kong = set(case.get("kong", []))
    lei = case.get("lei_shen", {})           # 用神/类神特征
    de = case.get("救应", [])                 # 救应列表
    val = lei.get("zhis", [])
    # 必要性（类神现/不空）——中性，不算"成"的正向吉象
    neutral_ok = []
    if lei.get("present"): neutral_ok.append("类神现")
    # 正向吉象：仅事项专属吉（可为"成"提供许可）
    pos_ji = []
    if case.get("guan_wang") and matter == "求官赴任": pos_ji.append("官星旺相")
    if case.get("guiren_lin"): pos_ji.append("贵人临")
    if case.get("wen_shu") and "朱雀" not in kong: pos_ji.append("文书现")
    if case.get("xingren_ru_chuan") and matter == "行人归来": pos_ji.append("行人入传")
    if case.get("he_rizhi") and matter == "行人归来": pos_ji.append("与日支相合")
    # 事项相关：失物/行人中"类神现且不空不焚"本身即正向（物在/人在可回）
    if matter in ("失物", "行人归来") and lei.get("present") and (not val or all(v not in kong for v in val)) and not lei.get("burned"):
        pos_ji.append("类神现不空")
    # 硬凶（不可由救应解）与软凶（可救）
    hard_xiong, soft_xiong = [], []
    if val and all(v in kong for v in val): soft_xiong.append("类神空")
    if lei.get("burned"): hard_xiong.append("类神焚/溺")
    if lei.get("mu"): soft_xiong.append("入墓")
    if case.get("guan_ke_shen") and matter == "求官赴任": hard_xiong.append("官克身太甚")

    # T3：救应只解软凶，不自动成吉；成吉需 pos_ji 非空
    resolved = []
    if soft_xiong and de and not hard_xiong:
        resolved = soft_xiong[:]; soft_xiong = []
    rem_xiong = hard_xiong + soft_xiong

    if hard_xiong:
        verdict = "不成/难得(" + "/".join(hard_xiong) + ")"
    elif pos_ji and not rem_xiong:
        verdict = "成/可得(" + "/".join(pos_ji) + ")"
    elif pos_ji and rem_xiong:
        verdict = "混(有吉有凶未解)"
    elif resolved and not pos_ji:
        verdict = "未知(凶已救,无正向吉象→救应≠成)"   # T3 核心
    elif rem_xiong:
        verdict = "不成/难得"
    else:
        verdict = "未知"
    # 应期候选（T5：空亡→出空；否则类神之支）
    yingqi = None
    if val:
        if all(v in kong for v in val):
            yingqi = f"出空(填实对冲 {[ZHI[(ZHI.index(v)+6)%12] for v in val]})或冲空日"
        else:
            yingqi = f"{'/'.join(val)}日 或 与类神相合之日"
    return {"cid": case.get("cid"), "matter": matter, "use_shen": prof["use_shen"],
            "positive_ji": pos_ji, "neutral_ok": neutral_ok,
            "hard_xiong": hard_xiong, "soft_xiong": soft_xiong, "resolved_by": resolved,
            "verdict": verdict, "应期候选": yingqi,
            "note": "救应去凶≠得成(T3);应期候选据T5;候选实现。"}


def main():
    # 真实案（沿用 v2/v3 盘面）+ 行人/求官示范（特征由事项给出，非自造结果）
    cases = [
        {"cid": "DUAN-192(失物)", "matter": "失物",
         "lei_shen": {"present": True, "zhis": ["酉"], "burned": False},
         "kong": ["午", "未", "戌", "亥"], "救应": []},
        {"cid": "DUAN-193(失物)", "matter": "失物",
         "lei_shen": {"present": True, "zhis": ["卯"], "burned": True},
         "kong": ["午", "未", "亥", "子"], "救应": []},
        {"cid": "DEMO-行人", "matter": "行人归来",
         "lei_shen": {"present": True, "zhis": ["亥"], "mu": False},
         "guiren_lin": True, "kong": ["子", "丑"], "救应": []},
        {"cid": "DEMO-求官", "matter": "求官赴任",
         "lei_shen": {"present": True, "zhis": ["巳"]}, "guan_wang": True,
         "wen_shu": True, "kong": ["寅", "卯"], "救应": []},
        {"cid": "DEMO-求官空", "matter": "求官赴任",
         "lei_shen": {"present": True, "zhis": ["寅"]}, "guan_wang": False,
         "wen_shu": False, "kong": ["寅", "卯"], "救应": ["后有贵人扶"]},
    ]
    out = [judge(c, c["matter"]) for c in cases]
    json.dump({"meta": {"date": "2026-12-07", "batch": "20261207_r9",
                        "scope": "六壬 失物/行人/求官 多事项判断链骨架；候选；非盲测。",
                        "principle": "各事项用神不同;普通/专传分离;救应≠得成(T3);空亡=时域缺口(T5)."},
               "cases": out}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in out:
        print("=" * 22, r["cid"])
        print(" 用神:", r["use_shen"])
        print(" 正向吉:", r["positive_ji"], " 中性:", r["neutral_ok"],
              " 软凶:", r["soft_xiong"], " 硬凶:", r["hard_xiong"], " 救应:", r["resolved_by"])
        print(" 判:", r["verdict"], "| 应期候选:", r["应期候选"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
