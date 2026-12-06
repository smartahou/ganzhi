# -*- coding: utf-8 -*-
"""六壬失物 v2：玄武专传由天地盘生成 + 真实盘审计（2026-12-07，批次 r7）

修正 v1 的核心错误：普通三传 != 玄武三传。
玄武三传：玄武所乘支（本传）→ 玄武之阴（盗神）→ 盗神之阴（第三传）。
天地盘：天盘[di] = 月将 + (di − 时) mod12。

保留 v1 文件；本文件只做真实盘验证，不宣称 B5。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "liuren_shiwu_v2_20261207.json")

ZHI = list("子丑寅卯辰巳午未申酉戌亥")
GAN = list("甲乙丙丁戊己庚辛壬癸")
WX = {"寅": "木", "卯": "木", "巳": "火", "午": "火", "申": "金", "酉": "金",
      "亥": "水", "子": "水", "辰": "土", "戌": "土", "丑": "土", "未": "土"}
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
XUANWU_GONG = {"子": "过海", "丑": "立云/升堂", "寅": "入林", "卯": "窥户", "辰": "失路",
               "巳": "反顾", "午": "截路", "未": "不戒", "申": "折足", "酉": "拔剑",
               "戌": "遭囚", "亥": "伏藏"}


def zi(x):
    return ZHI.index(x)


def tianpan_map(jiang, hour):
    """地盘 di → 天盘 zi；月将加时。"""
    return {d: ZHI[(zi(jiang) + zi(d) - zi(hour)) % 12] for d in ZHI}


def xuanwu_three(jiang, hour, xw):
    tp = tianpan_map(jiang, hour)
    inv = {v: k for k, v in tp.items()}
    dao = tp[xw]          # 玄武之阴（天盘 over 地盘=玄武支）
    dao_yin = tp[dao]     # 盗神之阴
    return {
        "tianpan": tp,
        "xuanwu_branch": xw,
        "xuanwu_di": inv[xw],   # 玄武所临地盘
        "dao_shen": dao,
        "dao_yin": dao_yin,
        "xuanwu_san_chuan": [xw, dao, dao_yin],
        "xuanwu_di_shen": [inv[xw], tp[inv[xw]], tp[tp[inv[xw]]]]
    }


def judge(c):
    jiang, hour, xw = c.get("jiang"), c.get("hour"), c.get("xuanwu_zhi")
    if not (jiang and hour and xw):
        return {"cid": c.get("cid"), "verdict": "reject", "why": "月将/时/玄武支缺失"}
    xt = xuanwu_three(jiang, hour, xw)
    xw_sc = xt["xuanwu_san_chuan"]
    ordinary = [s.get("zhi") for s in c.get("san_chuan", []) if s.get("zhi")]
    enters = [b for b in xw_sc if b in ordinary]
    kong = set(c.get("kong_wang") or [])
    kong_sc = [b for b in xw_sc if b in kong]
    # 捕获：勾陈/日支/年上神克玄武
    caught_rules = []
    gou = c.get("gouchen_zhi")
    if gou and WX.get(gou) and WX.get(xw) and KE.get(WX[gou]) == WX[xw]:
        caught_rules.append("勾陈克玄武")
    if c.get("gouchen_lin_rigan"):
        caught_rules.append("勾陈临日干")
    if c.get("day_zhi") and WX.get(c["day_zhi"]) and WX.get(xw) and KE.get(WX[c["day_zhi"]]) == WX[xw]:
        caught_rules.append("日支克玄武")
    if c.get("nian_shang_shen") and WX.get(c["nian_shang_shen"]) and WX.get(xw) and KE.get(WX[c["nian_shang_shen"]]) == WX[xw]:
        caught_rules.append("年上神克玄武")
    caught = "可获/已获" if caught_rules else "未知"
    # 复得：用物品类神（input 明确给出，不读答案）
    lei = c.get("lei_shen")  # {"type":"branch/jiang", "value":"酉", "pos":"初传", "kong":false, "burned":false}
    rec = "未知"
    loc = None
    if lei:
        if lei.get("burned"):
            rec = "不得（焚毁）"
        elif lei.get("kong"):
            rec = "难得（类神空）"
        elif lei.get("present"):
            rec = "得/可寻"
        else:
            rec = "类神不现/未知"
        if lei.get("location"):
            loc = lei["location"]
    # 盗神所生藏处（原典 775）作为候选，不覆盖类神
    dao_wx = WX.get(xt["dao_shen"])
    loc_dao = None
    if dao_wx:
        sheng_wx = SHENG.get(dao_wx)
        loc_dao = {"dao_shen": xt["dao_shen"], "dao_wx": dao_wx,
                   "sheng_wx": sheng_wx,
                   "direction": {"木": "东", "火": "南", "金": "西", "水": "北", "土": "中/四季"}.get(sheng_wx)}
    return {"cid": c.get("cid"), "verdict": "judged",
            "xuanwu": xt, "ordinary_sanc": ordinary, "enters_ordinary": enters,
            "kong_wang": sorted(kong), "xuanwu_sc_kong": kong_sc,
            "caught": caught, "caught_rules": caught_rules,
            "recovered": rec, "lei_shen": lei,
            "location_lei": loc, "location_dao": loc_dao,
            "why": "玄武三传由天地盘生成；普通三传只作对照；空亡单列；捕获/复得分开。"}


def main():
    # 真实案例（DeepSeek 213 的 DUAN-192/193；盘面来自原书，类神由事项给出）
    cases = [
        {"cid": "DUAN-192", "day_gan": "己", "day_zhi": "丑", "jiang": "寅", "hour": "戌",
         "xuanwu_zhi": "巳", "kong_wang": ["午", "未", "戌", "亥"],
         "san_chuan": [{"zhi": "酉", "jiang": "蛇"}, {"zhi": "丑", "jiang": "龙"}, {"zhi": "巳", "jiang": "玄"}],
         "lei_shen": {"type": "branch", "value": "酉", "pos": "初传", "present": True, "kong": False,
                      "location": "炉灶/灰中（原文：酉加巳，巳为炉灶，蛇亦火）"}},
        {"cid": "DUAN-193", "day_gan": "辛", "day_zhi": "卯", "jiang": "酉", "hour": "辰",
         "xuanwu_zhi": "卯", "kong_wang": ["午", "未", "亥", "子"],
         "san_chuan": [{"zhi": "卯", "jiang": "玄"}, {"zhi": "申", "jiang": "朱"}, {"zhi": "丑", "jiang": "虎"}],
         "lei_shen": {"type": "jiang", "value": "朱雀", "pos": "中传申", "present": True, "kong": False,
                      "burned": True, "location": "火焚（朱雀火，度牒被焚）"}}
    ]
    out = [judge(c) for c in cases]
    json.dump({"meta": {"date": "2026-12-07", "batch": "20261207_r7",
                        "scope": "真实盘验证 玄武三传/天地盘；不是 B5。",
                        "warning": "类神由事项人工给出；捕获规则不完整；空亡/天将规则仍是候选。"},
               "cases": out}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in out:
        print("=" * 20, r["cid"])
        print("xw_sc", r["xuanwu"]["xuanwu_san_chuan"], "ordinary", r["ordinary_sanc"], "enters", r["enters_ordinary"])
        print("caught", r["caught"], "recovered", r["recovered"], "loc_dao", r["location_dao"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
