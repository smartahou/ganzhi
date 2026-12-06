# -*- coding: utf-8 -*-
"""六壬·失物复得 完整判断规则（可执行）· 2026-12-17 (r7)

定位：**单一明确事项**的可执行判断，不追求覆盖所有事项的取用框架。
输入只含**盘面**（日干支/三传/玄武/勾陈/空亡/年上神等），不含作者断语/应验/析曰，
故可在“不知道断语”的情况下运行（B5 盲测用）。

原典依据（《六壬大全》卷一/卷二，占盗门）：
  775 “凡占盗贼，须责元武之三传。先以元武为本传，次看元武之阴为第二传，谓之盗神；
       而盗神有所生为藏物潜居之处也。又须看盗神之阴，为第三传。此三处神将相生，
       上得吉将，其贼难获；若三传神将相克有凶，当主败露……人年上神与日，克制元武者亦获。”
  777 “占走失人物，元武附德，更临日辰，逃归获。元武临门户，更直昴星者，必主失脱……
       若直刑害，罪人自犯。”
  779 “元武旺主贵人遗失财物事，相系官失财事……”
  783 玄武十二宫：子过海、丑立云(升堂)、寅入林(难寻)、卯窥户(家有盗贼)、辰失路(自制)、
       巳反顾、午截路、未不戒(败于酒食)、申折足、酉拔剑、戌遭囚、亥伏藏(隐于深邃之乡)。
  553 “凡捕天贼，勾陈所乘神制玄武所乘神主获。勾陈临日干亦主获，反此不获。”

输出：得 / 部分·迟 / 不得 / 未知(拒判)，并保留全部触发规则与候选（多判断并存）。

用法：
  python tools/liuren_shiwu_rule_20261217.py            # 跑内置自测
  python tools/liuren_shiwu_rule_20261217.py cases.json # 对一批盘面出判（B5）
"""
import json
import sys
import os

ZHI = list("子丑寅卯辰巳午未申酉戌亥")
GAN = list("甲乙丙丁戊己庚辛壬癸")
ZHI_WX = {"寅": "木", "卯": "木", "巳": "火", "午": "火", "申": "金", "酉": "金",
          "亥": "水", "子": "水", "辰": "土", "戌": "土", "丑": "土", "未": "土"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}  # 我克
DE_JIANG = {"贵人", "天乙", "青龙", "六合", "太常", "太阴", "天后"}  # “附德/吉将”的宽松口径(标注)

# 玄武十二宫轨迹（原典 783）
XUANWU_GONG = {
    "子": ("过海", "中"), "丑": ("立云/升堂", "中"), "寅": ("入林", "难获"),
    "卯": ("窥户", "中"), "辰": ("失路/自制", "中"), "巳": ("反顾", "中"),
    "午": ("截路/失剑", "部分"), "未": ("不戒/败于酒食", "部分"), "申": ("折足", "部分"),
    "酉": ("拔剑", "难获"), "戌": ("遭囚", "部分"), "亥": ("伏藏", "难获"),
}


def wx(zhi):
    return ZHI_WX.get(zhi)


def ke(a, b):
    """a 克 b ?"""
    return KE.get(wx(a)) == wx(b)


def sheng(a, b):
    """a 生 b ?"""
    rev = {v: k for k, v in KE.items()}  # 生: 被克者生克它者? 用标准: 木生火=KE[火]? 
    # 标准相生: 木→火→土→金→水→木。生我的关系用 KE 逆: x 生 y iff KE[y]==KE系…
    # 直接表:
    SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
    return SHENG.get(wx(a)) == wx(b)


def judge(c):
    """输入 c: 盘面字典；输出 dict。"""
    fired = []          # 所有触发规则（多判断并存）
    unknown = []        # 未知原因
    day_g = c.get("day_gan")
    day_z = c.get("day_zhi")
    xw = c.get("xuanwu_zhi")
    dao = c.get("dao_shen_zhi")      # 盗神=玄武之阴
    gou = c.get("gouchen_zhi")
    sc = c.get("san_chuan") or []    # [{"zhi":..,"jiang":..}] 初/中/末
    kong = set(c.get("kong_wang") or [])
    nian = c.get("nian_shang_shen")
    xw_jiang = c.get("xuanwu_jiang")
    xw_is_day = c.get("xuanwu_lin_richen", False)  # 玄武临日辰?

    # ---- 0. 拒判条件 ----
    if xw is None and not dao:
        # 玄武不现且无明确盗神：可能非盗/自失，规则不覆盖 → 未知，不硬判
        return _pack(c, "未知", [
            {"rule": "玄武不现且无盗神", "effect": "拒判",
             "why": "占盗主类神缺失；可能非盗或自失，需改占(失物/财)或补盘。"}],
            unknown + ["主类神玄武缺失"], None)

    # ---- 1. 救应 → 得 ----
    if gou and xw and ke(gou, xw):
        fired.append({"rule": "勾陈所乘神制玄武(勾陈克玄武)", "effect": "得",
                      "src": "553", "detail": f"勾陈{gou}({wx(gou)})克玄武{xw}({wx(xw)})"})
    if c.get("gouchen_lin_rigan"):
        fired.append({"rule": "勾陈临日干", "effect": "得", "src": "553"})
    if day_z and xw and ke(day_z, xw):
        fired.append({"rule": "日支克玄武", "effect": "得", "src": "775"})
    if nian and xw and ke(nian, xw):
        fired.append({"rule": "年上神克玄武", "effect": "得", "src": "775"})
    if xw_is_day and xw_jiang in DE_JIANG:
        fired.append({"rule": "玄武附德(吉将)且临日辰→逃归获", "effect": "得", "src": "777"})

    # ---- 2. 阻碍 → 不得/难获 ----
    # 2a. 三传(本/盗神/盗神之阴)神将相生+吉将 → 贼难获
    sc_zhis = [x.get("zhi") for x in sc if x.get("zhi")]
    if len(sc_zhis) >= 2:
        chained_sheng = all(sheng(sc_zhis[i], sc_zhis[i + 1]) for i in range(len(sc_zhis) - 1))
        good_jiang = sum(1 for x in sc if x.get("jiang") in DE_JIANG)
        if chained_sheng and good_jiang >= 2:
            fired.append({"rule": "三传神将相生+吉将→贼难获", "effect": "不得", "src": "775",
                          "detail": f"三传 {''.join(sc_zhis)} 相生，吉将{good_jiang}"})
    # 2b. 玄武临门户 + 昴星
    if c.get("xuanwu_lin_menhu") and c.get("zhimaoxing"):
        fired.append({"rule": "玄武临门户+直昴星→失脱", "effect": "不得", "src": "777"})
    # 2c/2d. 玄武十二宫
    if xw in XUANWU_GONG:
        name, traj = XUANWU_GONG[xw]
        eff = {"难获": "不得", "部分": "部分", "中": None}[traj]
        fired.append({"rule": f"玄武在{xw}={name}", "effect": eff or "中",
                      "src": "783", "detail": f"轨迹={traj}"})
    # 2e. 玄武旺(失主为贵人失物) — 标记，不直接定得否
    if c.get("xuanwu_wang"):
        fired.append({"rule": "玄武旺→贵人遗失财物", "effect": "中", "src": "779"})

    # ---- 3. 藏物处方位 ----
    location = None
    if dao:
        loc_wx = KE.get(wx(dao))  # 盗神所克=所生? 原典“盗神有所生为藏处”。生我者？取“盗神所生”
        SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
        loc_wx = SHENG.get(wx(dao))
        fang = {"木": "东", "火": "南", "金": "西", "水": "北", "土": "中央/四季"}.get(loc_wx)
        location = {"dao_shen": dao, "dao_wx": wx(dao), "藏物五行": loc_wx, "方位": fang,
                    "src": "775'盗神有所生为藏物潜居之处'"}

    # ---- 4. 聚合（保留冲突与未知）----
    effects = [f["effect"] for f in fired]
    n_de = effects.count("得")
    n_bu = effects.count("不得")
    n_part = effects.count("部分")
    if n_de and not n_bu:
        verdict = "得" if n_part == 0 else "得(有迟滞)"
    elif n_bu and not n_de:
        verdict = "不得" if n_part == 0 else "部分·迟"
    elif n_de and n_bu:
        verdict = "混合·未知"  # 救应与阻碍并存且无原典优先级 → 保留
        unknown.append("救应与阻碍并存，原典未给统一优先级")
    elif n_part:
        verdict = "部分·迟"
    else:
        verdict = "未知"
        unknown.append("无触发规则")

    return _pack(c, verdict, fired, unknown, location)


def _pack(c, verdict, fired, unknown, location):
    return {"cid": c.get("cid"), "verdict": verdict,
            "fired_rules": fired, "location": location, "unknown_reasons": unknown,
            "can_refuse": verdict in ("未知", "混合·未知"),
            "note": "得/不得为原典规则输出；未知/混合=规则不足或冲突，拒绝硬判。"}


def selftest():
    # 造 4 个盘面演示各分支（非真实案例，仅验证判据可执行）
    cases = [
        # 得：玄武子(水)，勾陈辰(土) 土克水 → 勾陈制玄武
        {"cid": "T1-勾陈制玄武→得", "day_gan": "戊", "day_zhi": "申",
         "xuanwu_zhi": "子", "dao_shen_zhi": "巳", "gouchen_zhi": "辰",
         "san_chuan": [{"zhi": "子", "jiang": "玄武"}, {"zhi": "巳", "jiang": "天空"},
                       {"zhi": "戌", "jiang": "白虎"}]},
        # 不得：玄武寅(木)入林=难获；勾陈子(水)不克木
        {"cid": "T2-玄武入林→不得", "day_gan": "甲", "day_zhi": "午",
         "xuanwu_zhi": "寅", "dao_shen_zhi": "酉", "gouchen_zhi": "子",
         "san_chuan": [{"zhi": "寅", "jiang": "玄武"}, {"zhi": "午", "jiang": "青龙"},
                       {"zhi": "戌", "jiang": "六合"}]},
        # 未知：玄武不现 → 拒判
        {"cid": "T3-玄武不现→未知", "day_gan": "丙", "day_zhi": "辰",
         "xuanwu_zhi": None, "san_chuan": [{"zhi": "辰", "jiang": "六合"}]},
        # 混合：救应(年上神戌土克玄武亥水→得) 与 阻碍(伏藏+门户昴星→不得) 并存
        {"cid": "T4-救应与阻碍并存→混合", "day_gan": "庚", "day_zhi": "寅",
         "xuanwu_zhi": "亥", "dao_shen_zhi": "卯", "gouchen_zhi": "巳",
         "xuanwu_lin_menhu": True, "zhimaoxing": True,
         "nian_shang_shen": "戌"},
    ]
    out = [judge(c) for c in cases]
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def main():
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        data = json.load(open(sys.argv[1], encoding="utf-8"))
        items = data.get("items", data if isinstance(data, list) else [])
        preds = []
        for it in items:
            # 只取盘面字段，忽略任何 answers/应验 字段
            c = {k: it.get(k) for k in ("cid", "day_gan", "day_zhi", "xuanwu_zhi",
                                        "dao_shen_zhi", "gouchen_zhi", "san_chuan",
                                        "kong_wang", "nian_shang_shen", "xuanwu_jiang",
                                        "xuanwu_lin_richen", "xuanwu_lin_menhu", "zhimaoxing",
                                        "xuanwu_wang", "gouchen_lin_rigan")}
            preds.append(judge(c))
        outp = sys.argv[1].replace(".json", "_predictions.json")
        json.dump({"meta": {"rule": "liuren_shiwu_rule_20261217"}, "predictions": preds},
                  open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("wrote", outp)
        for p in preds:
            print(p["cid"], p["verdict"], p["unknown_reasons"])
    else:
        selftest()

if __name__ == "__main__":
    main()