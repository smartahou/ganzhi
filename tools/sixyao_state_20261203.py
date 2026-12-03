# -*- coding: utf-8 -*-
"""
六爻时间门控与作用恢复的有限状态模型 · 2026-12-03

对象：月破、旬空、合绊、暗动、进退神。
分开：关系存在 / 可及 / 有效 / 失效原因 / 恢复条件 / 恢复后效果。
规则版本：古法（诸书）与野鹤修订法，先冻结再比较。
只做规则状态分析；不判现实吉凶，不拟合案例。
输出: research/sixyao_state_20261203.json
"""

import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "sixyao_state_20261203.json")

# 规则版本：布尔项只编码原典明确差异；未知项不补
RULES = {
    "gu": {
        "name": "古法/诸书",
        "month_break_blocks_action": True,   # 动、变皆不能为害/伤动
        "month_break_recovery_specified": False,  # 诸书未给恢复条款，不等于永久不能恢复
        "empty_blocks_action": True,         # 空则暂不生效
        "empty_recovers_on_chong": True,     # 冲空则实（黄金策/野鹤引）
        "combined_blocks": True,
        "dark_move_requires_wang": True,
        "advance_retreat_survives_kong_po": False,  # 古以动日月化空破谓之不进/不退
    },
    "yehe": {
        "name": "野鹤修订法",
        "month_break_blocks_action": False,  # 动则能伤，变则能伤动
        "month_break_recovery_specified": True,   # 出月/实破/合日
        "empty_blocks_action": False,        # 动不为空；旺者不作空论
        "empty_recovers_on_chong": True,
        "combined_blocks": True,
        "dark_move_requires_wang": True,
        "advance_retreat_survives_kong_po": True,   # 动而化空破，进退仍论
    },
}

FLAGS = ["month_break", "empty", "combined", "day_break",
         "dark_move", "advance", "retreat"]


def _legacy_evaluate(flags, motion="动", target="他爻", wang=True, support=False,
                     rule="yehe", relation="克"):
    """旧本地副本；实际调用已切换到 sixyao_gate.evaluate。"""
    r = RULES[rule]
    causes = []
    recoveries = []
    exists = relation != "无"
    reachable = not (motion == "变" and target == "他爻")
    if not exists:
        causes.append("无关系")
    if not reachable:
        causes.append("越位")
        recoveries.append("仅本位")

    # 合绊：两家都阻断，冲开合恢复
    if "combined" in flags:
        causes.append("合绊")
        recoveries.append("冲开合")

    if "day_break" in flags:
        causes.append("日破")
        recoveries.append("出日/未知")

    # 月破门控：古法全断；野鹤动/变可伤，静仍破
    blocked_month = "month_break" in flags and (
        r["month_break_blocks_action"] or motion not in ("动", "变"))
    if blocked_month:
        causes.append("月破")
        if r["month_break_recovery_specified"]:
            recoveries.extend(["出月", "实破日", "合日"])
            if support:
                recoveries.append("日辰/动爻生助")
        else:
            recoveries.append("未知（诸书未给恢复）")

    # 旬空门控：古法全断；野鹤动不为空（含动而化空），旺静不作空
    blocked_empty = "empty" in flags and (
        r["empty_blocks_action"] or (motion == "静" and not wang))
    if blocked_empty:
        causes.append("旬空")
        recoveries.extend(["出空", "冲空", "填实"])

    # 暗动：旺相静爻逢日冲为暗动；休囚为日破
    if "dark_move" in flags and not wang:
        causes.append("日破")
        recoveries.append("出日/未知")

    def uniq(xs):
        out = []
        for x in xs:
            if x not in out:
                out.append(x)
        return out

    causes = uniq(causes)
    recoveries = uniq(recoveries)
    valid = exists and reachable and not causes

    if not valid:
        current = "无效"
    elif "dark_move" in flags:
        current = "临时激活"
    elif "advance" in flags:
        current = "进/增强"
    elif "retreat" in flags:
        current = "退/减弱"
    else:
        current = "原效"

    # 恢复后效果：只有全部致失效原因都可解除，才谈“恢复”
    if valid:
        post = "不适用（当前有效）"
    elif not exists:
        post = "无关系"
    elif not reachable:
        post = "仅本位可作用"
    elif blocked_month and not r["month_break_recovery_specified"]:
        if "advance" in flags or "retreat" in flags:
            post = "不进不退（古法）"
        else:
            post = "未知（月破未给恢复）"
    elif (blocked_month or blocked_empty) and \
            not r["advance_retreat_survives_kong_po"] and \
            ("advance" in flags or "retreat" in flags):
        post = "不进不退（古法）"
    elif "日破" in causes:
        post = "回到原静爻状态"
    elif "advance" in flags:
        post = "进/增强"
    elif "retreat" in flags:
        post = "退/减弱"
    else:
        post = "原效"

    return {
        "relation_exists": exists,
        "reachable": reachable,
        "valid": valid,
        "causes": causes,
        "recoveries": recoveries,
        "current_effect": current,
        "post_recovery_effect": post,
    }


# 实际评价函数与规则表统一切到 sixyao_gate，避免静态/动态两份镜像逻辑。
from sixyao_gate import RULES, evaluate  # noqa: E402


# 单原因状态：同一有效=假，恢复条件应不同
CAUSES = ["month_break", "empty", "combined", "day_break"]
SINGLE = []
for c in CAUSES:
    for rule in ("gu", "yehe"):
        x = evaluate({c}, rule=rule)
        SINGLE.append({"cause": c, "rule": rule,
                       "valid": x["valid"], "recoveries": x["recoveries"],
                       "post": x["post_recovery_effect"]})
assert len({tuple(x["recoveries"]) for x in SINGLE if not x["valid"]}) > 1

# 规则竞争配置：同一状态、两版本输出
COMPARE = []
configs = [
    ("月破+动", {"month_break"}, "动", "他爻", True, False),
    ("月破+变+本位", {"month_break"}, "变", "本位", True, False),
    ("月破+静", {"month_break"}, "静", "他爻", True, False),
    ("月破+静+生助", {"month_break"}, "静", "他爻", True, True),
    ("旬空+动", {"empty"}, "动", "他爻", True, False),
    ("旬空+静+旺", {"empty"}, "静", "他爻", True, False),
    ("旬空+静+休囚", {"empty"}, "静", "他爻", False, False),
    ("合绊+动", {"combined"}, "动", "他爻", True, False),
    ("日破+静", {"day_break"}, "静", "他爻", False, False),
    ("暗动+旺静", {"dark_move"}, "静", "他爻", True, False),
    ("暗动+休囚静", {"dark_move"}, "静", "他爻", False, False),
    ("化进+月破+动", {"advance", "month_break"}, "动", "他爻", True, False),
    ("化退+旬空+动", {"retreat", "empty"}, "动", "他爻", True, False),
]
for label, flags, motion, target, wang, support in configs:
    g = evaluate(flags, motion=motion, target=target, wang=wang,
                 support=support, rule="gu")
    y = evaluate(flags, motion=motion, target=target, wang=wang,
                 support=support, rule="yehe")
    d_valid = g["valid"] != y["valid"]
    d_rec = g["recoveries"] != y["recoveries"]
    d_post = g["post_recovery_effect"] != y["post_recovery_effect"]
    # 主差异：先有效性，再恢复条件，最后恢复结果；其余记次要差异
    if d_valid:
        primary = "S(有效性门控)"
    elif d_rec:
        primary = "C(恢复条件)"
    elif d_post:
        primary = "O(恢复结果)"
    else:
        primary = ""
    secondary = []
    if d_rec and primary != "C(恢复条件)":
        secondary.append("C(恢复条件)")
    if d_post and primary != "O(恢复结果)":
        secondary.append("O(恢复结果)")
    COMPARE.append({
        "config": label, "flags": sorted(flags), "motion": motion,
        "target": target, "wang": wang, "support": support,
        "gu": g, "yehe": y,
        "diff": bool(primary),
        "diff_type": [primary] if primary else [],
        "diff_secondary": secondary,
    })

# 同一有效=假但不同原因：后续恢复不同
SAME_FALSE = []
for c in CAUSES:
    g = evaluate({c}, motion="动", rule="gu")
    y = evaluate({c}, motion="动", rule="yehe")
    SAME_FALSE.append({
        "cause": c, "gu_valid": g["valid"], "yehe_valid": y["valid"],
        "gu_recoveries": g["recoveries"], "yehe_recoveries": y["recoveries"],
        "gu_post": g["post_recovery_effect"],
        "yehe_post": y["post_recovery_effect"],
    })

# 恢复后效果：同一恢复动作，不同原因输出不同
RECOVERY = [
    {"event": "出月", "removes": "month_break", "then": "原效（野鹤）/未知（古法）"},
    {"event": "实破日", "removes": "month_break", "then": "原效（野鹤）"},
    {"event": "合日", "removes": "month_break", "then": "原效（野鹤）"},
    {"event": "出空", "removes": "empty", "then": "原效"},
    {"event": "冲空", "removes": "empty", "then": "原效，且冲空为实"},
    {"event": "填实", "removes": "empty", "then": "原效"},
    {"event": "冲开合", "removes": "combined", "then": "原效"},
    {"event": "出日", "removes": "日破（含休囚暗动）", "then": "回到原静爻状态"},
]

MINIMAL = [
    {"observable": "valid=False", "problem": "月破/旬空/合绊/日破同观，但恢复条件不同；只记 valid 不够；本表是候选状态，不称最小下界"},
    {"cause": "月破", "minimal": ["motion", "target", "support", "rule"],
     "counterexample": "同是月破+动：古法无效且无恢复，野鹤可伤；同是月破+静：两家都断，野鹤可出月/实破/合日恢复"},
    {"cause": "旬空", "minimal": ["motion", "wang", "rule"],
     "counterexample": "同是旬空：古法动亦空；野鹤动不为空、旺静不作空、休囚静空"},
    {"cause": "合绊", "minimal": ["combined", "冲开事件"],
     "counterexample": "合绊与月破同观为无效，但合绊只待冲开，月破古法无恢复"},
    {"cause": "日破", "minimal": ["day_break", "wang"],
     "counterexample": "日破与月破同观，但日破出日回原静爻，月破野鹤待出月/实破/合日"},
    {"observable": "valid=True + current=退/减弱", "needed": "retreat + 时间远近 + 规则版本"},
]

SOURCES = [
    {"id": "ZZBY-YP", "text": "《增删卜易·月破章第二十七》",
     "quote": "诸书皆以用神临月破如悖时也……虽有日辰之生，亦不能生，动而作忌神者不能为害，作变爻者不能伤克动爻。野鹤曰：予得其验，动则能伤于爻，变则能伤于动……目下虽破，出月则不破，今日虽破，实破之日则不破，合之日则不破……惟而不动又无日辰动爻生助者则到底而破矣。",
     "url": "research/原典/增刪卜易_wikisource_raw_20260616.txt"},
    {"id": "ZZBY-XK", "text": "《增删卜易·旬空章第二十六》",
     "quote": "爻遇旬空，逢冲而有用。旬空得遇日辰冲者，谓之冲空，实不为空，反为有用。倘动爻空者，日辰冲之更实。……动不为空，动而化空，亦不为空，吉凶皆应冲空实空之日。……旺者乃旺之爻而遇旬空不作空论……倘若发动更不为空。",
     "url": "research/原典/增刪卜易_wikisource_raw_20260616.txt"},
    {"id": "ZZBY-JT", "text": "《增删卜易·进神退神章第二十九》",
     "quote": "化进化退，吉凶祸福有喜忌之分，所喜者宜于化进，所忌者宜化退神。……古以动日月化空破谓之不退……此卦官子孙动休囚而化空破，进者进而退者竟退。……动变皆属秋金，当相得令，占近事岂可曰退？若占久远之事，待休囚之时而退者得也。",
     "url": "research/原典/增刪卜易_wikisource_raw_20260616.txt"},
    {"id": "ZZBY-AD", "text": "《增删卜易》暗动/日破例",
     "quote": "世临午火，子日冲之，休囚为日破，不为暗动。……静遇日冲必动……世爻旺静逢冲之日必去。",
     "url": "research/原典/增刪卜易_wikisource_raw_20260616.txt"},
    {"id": "ZZBY-HB", "text": "《增删卜易》合绊例",
     "quote": "动而化合或被日月动爻合者，必有事故，阻滞不行。……动逢合住而留。",
     "url": "research/原典/增刪卜易_wikisource_raw_20260616.txt"},
]

# 关键断言：旬空对动/变/静旺/静休、越位、多重阻断
assert evaluate({"empty"}, motion="变", target="本位", rule="yehe")["valid"]
assert not evaluate({"empty"}, motion="变", target="本位", rule="gu")["valid"]
assert not evaluate({}, motion="变", target="他爻", rule="yehe")["valid"]
assert evaluate({"empty"}, motion="静", target="本位", wang=True,
                rule="yehe")["valid"]
assert not evaluate({"empty"}, motion="静", target="本位", wang=False,
                    rule="yehe")["valid"]
_multi = evaluate({"month_break", "empty"}, motion="动", rule="gu")
assert not _multi["valid"] and len(_multi["causes"]) >= 2

payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "月破/旬空/合绊/暗动/进退的有限状态与古法/野鹤规则版本比较",
        "note": "规则状态分析；不判现实吉凶；不拟合案例；未知项保留。",
    },
    "rules": RULES,
    "single_causes": SINGLE,
    "compare": COMPARE,
    "same_false": SAME_FALSE,
    "recovery": RECOVERY,
    "minimal": MINIMAL,
    "sources": SOURCES,
    "consequences": [
        "valid=False 不是充分状态：月破/旬空/合绊/日破的恢复条件不同。",
        "月破+动在古法为无效，在野鹤为可伤；同一状态因规则版本不同而结论不同。",
        "旬空+动在古法为暂空，在野鹤为动不为空；需保留版本标签。",
        "合绊在两家都阻断，但冲开合后恢复原效；与空破恢复不同。",
        "暗动需旺相静爻；休囚日冲为日破，不是暗动。",
        "进退在空破/旺衰/时间远近下不同；古法与野鹤不是同一规则。",
        "恢复后效果不是单一值：月破古法未知、日破回原静爻、空破冲开恢复原效、化进/化退各按进退。",
        "候选状态须含 cause；是否最小须按事件字母表与输出另行证明；只含 valid=False 不能预测后续转换。",
    ],
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

print("single causes", len(SINGLE), "compare", len(COMPARE),
      "diffs", sum(1 for x in COMPARE if x["diff"]))
print("same false causes", [(x["cause"], x["gu_valid"], x["yehe_valid"])
                            for x in SAME_FALSE])
print("wrote", OUT)
