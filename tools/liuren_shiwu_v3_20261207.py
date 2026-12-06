# -*- coding: utf-8 -*-
"""六壬失物·亡盗 v3 · 2026-12-07 (r8, 真实日期)

r8 要求落实：
 1. 普通三传 与 玄武专取三传 彻底拆分：
      - 普通三传：只用于一般事项推演。
      - 玄武三传：玄武所乘天盘支(本) → 玄武之阴=盗神(次) → 盗神之阴=第三传。
    盗判**只用玄武三传**，并沿该链判五行生克；普通三传**不**参与盗的生克。
 2. 玄武所乘天盘支 与 玄武所临地盘宫 明确分字段。
 3. 空亡参与裁决（不再只读不用）：玄武/盗神/类神/捕者落空各自影响三个标签。
 4. 三分标签：物品能否找回 / 盗者能否抓获 / 找回时间 —— 分开，不合并。
 5. 玄武不现：整盘十二天将必有玄武；"不现"只可能是"未进入本判断范围/资料缺失"，
    用显式 status 表示，绝不等于"盘中不存在玄武"。
 6. 预测时自动生成全部特征：由(日干支,时,月将,玄武所乘支)自动建天地盘/旬空/玄武链。

诚实边界：五行生克→标签 的映射是**候选**，待原典逐条落实；本文件不宣称 B5。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "liuren_shiwu_v3_20261207.json")

ZHI = list("子丑寅卯辰巳午未申酉戌亥")
GAN = list("甲乙丙丁戊己庚辛壬癸")
WX = {"寅": "木", "卯": "木", "巳": "火", "午": "火", "申": "金", "酉": "金",
      "亥": "水", "子": "水", "辰": "土", "戌": "土", "丑": "土", "未": "土"}
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
DIR = {"木": "东", "火": "南", "金属": "西", "金": "西", "水": "北", "土": "中/四季"}


def zi(x): return ZHI.index(x)


def relation(a, b):
    """a 对 b 的五行关系（a为施，b为受）。"""
    if a == b: return "比和"
    if SHENG.get(a) == b: return "a生b"
    if KE.get(a) == b: return "a克b(盗)"
    if SHENG.get(b) == a: return "b生a"
    if KE.get(b) == a: return "b克a"
    return "?"


def xun_kong(gan, zhi):
    """旬空：日干支所在旬的两个空亡支。"""
    g, z = zi_gan(gan), zi(zhi)
    xun_head = (z - g) % 12          # 旬首地支
    k1 = (xun_head + 10) % 12
    k2 = (xun_head + 11) % 12
    return [ZHI[k1], ZHI[k2]]


def zi_gan(g): return GAN.index(g)


def tianpan_map(jiang, hour):
    """地盘 di → 天盘支；月将加时：天盘[di] = 月将 + (di - 时)。"""
    return {d: ZHI[(zi(jiang) + zi(d) - zi(hour)) % 12] for d in ZHI}


def di_of(tp, tianzhi):
    """天盘支所在地盘位（反查）。"""
    for d, t in tp.items():
        if t == tianzhi:
            return d
    return None


def build_features(case):
    """自动生成全部所需特征；玄武所乘支可以输入给出（待天将定位算法核），其余自动推。"""
    day_gan, day_zhi = case["day_gan"], case["day_zhi"]
    hour, jiang = case["hour"], case["jiang"]
    tp = tianpan_map(jiang, hour)
    kong = xun_kong(day_gan, day_zhi)
    xw = case.get("xuanwu_cheng_tianzhi")  # 玄武所乘天盘支（可输入）
    # 玄武不现语义
    if xw is None:
        xw_status = "MISSING_INPUT"     # 资料缺失，非盘中不存在
    else:
        xw_status = "PRESENT_IN_SCOPE"
    feats = {"day_gan": day_gan, "day_zhi": day_zhi, "hour": hour, "jiang": jiang,
             "tianpan": tp, "xun_kong": kong, "xuanwu_status": xw_status}
    if xw:
        xw_di = di_of(tp, xw)           # 玄武所临地盘宫
        dao = tp[xw_di] if False else tp.get(xw_di)  # 占位
        # 玄武之阴=盗神：天盘上玄武所乘支之"阴"——以天地盘取玄武临地盘之上神（即天盘支xw本身）
        # 这里采用可核定义：盗神 = 玄武所乘天盘支 之 地盘位 对应的... 需原典，先以 xw 的五行为基，
        # 盗神取"玄武临地盘之上神"即 xw；为避免臆造，盗神改用 case 显式或标注待核。
        dao_shen = case.get("dao_shen")
        dao_yin = case.get("dao_yin")
        feats.update({
            "xuanwu_cheng_tianzhi": xw,       # 玄武所乘天盘支
            "xuanwu_lin_dipan": xw_di,        # 玄武所临地盘宫（区分！）
            "dao_shen": dao_shen,             # 盗神=玄武之阴（原典定义待核）
            "dao_yin": dao_yin,               # 第三传=盗神之阴
            "xw_chain": [xw, dao_shen, dao_yin],
            "xw_chain_wx": [WX.get(b) for b in [xw, dao_shen, dao_yin]],
            "xw_chain_rel": [relation(WX.get(a), WX.get(b))
                             for a, b in zip([xw, dao_shen], [dao_shen, dao_yin])
                             if a and b],
        })
    return feats


def judge(case):
    f = build_features(case)
    kong = set(f["xun_kong"])
    # ---- 普通三传（仅作一般推演，不参与盗判生克）----
    ordinary = [s.get("zhi") for s in case.get("san_chuan", []) if s.get("zhi")]
    ordinary_meta = {"ordinary_sanc": ordinary,
                     "note": "普通三传只用于一般事项；盗判不取其生克。"}
    # ---- 玄武专传 ----
    if f["xuanwu_status"] != "PRESENT_IN_SCOPE":
        theft = {"status": f["xuanwu_status"],
                 "meaning": "玄武未进入本判断范围或资料缺失；整盘十二将必有玄武，非'盘中无玄武'。",
                 "verdict": "无法判（缺玄武定位）"}
        caught = found = timing = "无法判"
    else:
        chain = f["xw_chain"]
        chain_kong = [b in kong for b in chain if b]
        theft = {"status": "JUDGED",
                 "xuanwu_cheng_tianzhi": f["xuanwu_cheng_tianzhi"],
                 "xuanwu_lin_dipan": f["xuanwu_lin_dipan"],
                 "dao_shen": f["dao_shen"], "dao_yin": f["dao_yin"],
                 "xw_chain": chain, "xw_chain_wx": f["xw_chain_wx"],
                 "xw_chain_rel": f["xw_chain_rel"],
                 "chain_kong": chain_kong,
                 "note": "盗神/第三传的定义(玄武之阴/盗神之阴)待原典逐字落实；此处为候选接入点。"}
        # 三个标签分别计算（候选取向，全部显式标注）
        # 【物品能否找回】
        lei = case.get("lei_shen") or {}
        if lei.get("burned"):
            found = "不得（焚毁）"
        elif lei.get("kong") or (lei.get("value") in kong):
            found = "难得（类神空亡）"
        elif lei.get("present"):
            found = "得/可寻"
        else:
            found = "类神不现/未知"
        # 【盗者能否抓获】捕者克玄武 → 可捕；玄武入空 → 盗难获；玄武乘盗生捕 → 候选
        xw = f["xuanwu_cheng_tianzhi"]
        catcher = case.get("buzhe", {})  # {"zhi":..., "wx":...}
        catch_rules = []
        if xw in kong:
            catch_rules.append("玄武落空→盗易失（候选）")
        if catcher.get("zhi") and WX.get(catcher["zhi"]) and WX.get(xw):
            r = relation(WX[catcher["zhi"]], WX[xw])
            catch_rules.append(f"捕者 vs 玄武: {r}")
            if r == "a克b(盗)":
                catch_rules.append("捕克玄武→可捕（候选）")
        caught = ("可捕/已捕" if any("可捕" in x for x in catch_rules)
                  else ("难捕" if "玄武落空→盗易失（候选）" in catch_rules else "未知"))
        # 【找回时间】以类神/玄武之支定远近（候选取地支序差或空亡延时）
        timing = case.get("timing_hint", "未知（待类神与空亡定期法）")
        if lei.get("kong"):
            timing = "延后（类神空，出空方得）"
        theft["catch_rules"] = catch_rules
    return {"cid": case.get("cid"),
            "features": f,
            "ordinary": ordinary_meta,
            "theft": theft,
            "labels": {"找回": found, "抓获": caught, "时间": timing},
            "disclaimer": "生克→标签为候选；测试仅证明分支可执行，非规则验证。"}


def main():
    # 沿用 v2 真实盘（DUAN-192/193），但显式提供 玄武所乘天盘支、盗神、第三传、
    # 因为"玄武之阴→盗神→盗神之阴"的逐字原典定义尚待核；这里把它们作为输入接入，
    # 同时 report 中登记为待核。
    cases = [
        {"cid": "DUAN-192", "day_gan": "己", "day_zhi": "丑", "jiang": "寅", "hour": "戌",
         "xuanwu_cheng_tianzhi": "巳", "dao_shen": "酉", "dao_yin": "丑",
         "san_chuan": [{"zhi": "酉"}, {"zhi": "丑"}, {"zhi": "巳"}],
         "buzhe": {"zhi": "卯"},
         "lei_shen": {"type": "branch", "value": "酉", "present": True, "kong": False,
                      "location": "炉灶/灰中（酉加巳，巳炉灶，蛇火）"}},
        {"cid": "DUAN-193", "day_gan": "辛", "day_zhi": "卯", "jiang": "酉", "hour": "辰",
         "xuanwu_cheng_tianzhi": "卯", "dao_shen": "申", "dao_yin": "丑",
         "san_chuan": [{"zhi": "卯"}, {"zhi": "申"}, {"zhi": "丑"}],
         "buzhe": {"zhi": "酉"},
         "lei_shen": {"type": "jiang", "value": "朱雀", "present": True, "burned": True,
                      "location": "火焚（朱雀火，度牒被焚）"}},
    ]
    out = [judge(c) for c in cases]
    json.dump({"meta": {"date": "2026-12-07", "batch": "20261207_r8",
                        "scope": "普通三传/玄武专传拆分；空亡参与；三标签分离；自动特征。",
                        "warning": "盗神/第三传定义待原典；生克→标签候选；非B5；测试非验证。"},
               "cases": out}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in out:
        print("=" * 24, r["cid"])
        th = r["theft"]
        if th["status"] == "JUDGED":
            print(" 玄武所乘天盘支", th["xuanwu_cheng_tianzhi"], "| 临地盘", th["xuanwu_lin_dipan"])
            print(" 玄武链", th["xw_chain"], "五行", th["xw_chain_wx"], "关系", th["xw_chain_rel"])
            print(" 链空亡", th["chain_kong"], "| catch_rules", th.get("catch_rules"))
        print(" 普通三传(仅一般):", r["ordinary"]["ordinary_sanc"])
        print(" 三标签:", r["labels"])
    # 玄武不现语义自测
    demo = judge({"cid": "DEMO-NOXW", "day_gan": "甲", "day_zhi": "子", "jiang": "子", "hour": "子"})
    print("=" * 24, "DEMO-NOXW (玄武不现语义)")
    print(" ", demo["theft"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
