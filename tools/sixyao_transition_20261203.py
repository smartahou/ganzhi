# -*- coding: utf-8 -*-
"""
六爻 RGT 状态转移模型 v2（真实时间输入轨道）· 2026-12-03

相对旧版（已保留为 sixyao_transition_20261203_legacy.py / _legacy.json）的修正：
  1. valid() 不再直接要求 blockers 为空；先由客观条件+规则评价得到 active_blockers。
     野鹤动/变的月破、旬空不再阻断；古法仍阻断。
  2. 古法月破恢复事件（出月/实破/合日/生助）不再无条件解除；标为非法/未知。
  3. 日推进使用完整日干支，重新计算旬空；不再只改日支。
  4. 月推进后重新计算旺衰，并同步重算暗动/日破/旬空门控。
  5. chong_kong 只在“日支冲爻”且该爻旬空时合法；旧版的“无冲执行”过渡为非法。
  6. “每事件最多解一阻断”降级为旧抽象实现的属性，不是术数规律；
     真实时间事件可以同时解除/引入多个阻断。

真实时间轨道与抽象事件轨道分开：本文件只实现真实时间轨道；
旧抽象轨道保留为 legacy，不再与本模型混称。
输出：research/sixyao_transition_20261203.json
"""

import json
import os
import sys
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sixyao import (B, BRANCHES, ELEMENT_OF_BRANCH, STEMS, WUXING,
                    try_xun_kong, wangshuai)  # noqa: E402
from sixyao_gate import evaluate as static_evaluate  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "sixyao_transition_20261203.json")

HE = dict(zip("子丑寅卯辰巳午未申酉戌亥",
              "丑子亥戌酉申未午巳辰卯寅"))
GEN = {el: WUXING[(i - 1) % 5] for i, el in enumerate(WUXING)}

BLOCKERS = ("month_break", "empty", "combined", "day_break")


def clash(a, b):
    return (B[a] - B[b]) % 12 == 6


def gz_add(gz, n):
    for i in range(60):
        if STEMS[i % 10] == gz[0] and BRANCHES[i % 12] == gz[1]:
            j = (i + n) % 60
            return STEMS[j % 10] + BRANCHES[j % 12]
    raise ValueError("非法干支: %s" % gz)


def next_month(m):
    return BRANCHES[(BRANCHES.index(m) + 1) % 12]


def make_state(line="子", month="午", day="甲子", motion="静",
               target="本位", relation="克", rule="yehe",
               combined=False, advance=False, retreat=False,
               month_recovered=False, empty_cleared=False):
    return {
        "line": line, "month": month, "day": day,
        "motion": motion, "target": target, "relation": relation,
        "rule": rule, "combined": bool(combined),
        "advance": bool(advance), "retreat": bool(retreat),
        "month_recovered": bool(month_recovered),
        "empty_cleared": bool(empty_cleared),
    }


def month_clash(s):
    return clash(s["line"], s["month"])


def day_clash(s):
    return clash(s["line"], s["day"][1])


def wang_of(s):
    return wangshuai(s["month"] + "月")[ELEMENT_OF_BRANCH[s["line"]]] in ("旺", "相")


def empty_obj(s):
    xk = try_xun_kong(s["day"])
    return bool(xk) and s["line"] in xk


def dark_move(s):
    return s["motion"] == "静" and day_clash(s) and wang_of(s)


def day_break(s):
    return s["motion"] == "静" and day_clash(s) and not wang_of(s)


def active_blockers(s):
    out = set()
    if month_clash(s):
        if s["rule"] == "gu":
            out.add("month_break")
        elif s["motion"] == "静" and not s["month_recovered"]:
            out.add("month_break")
    if empty_obj(s) and not s["empty_cleared"]:
        if s["rule"] == "gu":
            out.add("empty")
        elif s["motion"] == "静" and not wang_of(s):
            out.add("empty")
    # 六合章：静合为合起，动合为合绊；只有动/变才把合绊计为阻断。
    if s["combined"] and s["motion"] != "静":
        out.add("combined")
    if day_break(s):
        out.add("day_break")
    return out


def reachable(s):
    return not (s["motion"] == "变" and s["target"] == "他爻")


def valid(s):
    return s["relation"] != "无" and reachable(s) and not active_blockers(s)


def effect(s):
    if not valid(s):
        return "无效"
    if dark_move(s):
        return "临时激活"
    if s["advance"]:
        return "进/增强"
    if s["retreat"]:
        return "退/减弱"
    return "原效"


def post_recovery_effect(s):
    if valid(s):
        return "不适用（当前有效）"
    if "month_break" in active_blockers(s) and s["rule"] == "gu":
        return "不进不退（古法）" if (s["advance"] or s["retreat"]) else "未知（月破未给恢复）"
    if "day_break" in active_blockers(s):
        return "回到原静爻状态"
    if s["advance"]:
        return "进/增强"
    if s["retreat"]:
        return "退/减弱"
    return "原效"


def recoveries(s):
    out = {}
    ab = active_blockers(s)
    if "month_break" in ab:
        out["month_break"] = (["未知（诸书未给恢复）"] if s["rule"] == "gu"
                              else ["出月（月推进）", "实破日", "合日", "生助"])
    if "empty" in ab:
        out["empty"] = ["出空（日推进出旬）", "冲空（日支冲）", "填实（日支同支）"]
    if "combined" in ab:
        out["combined"] = ["冲开合"]
    if "day_break" in ab:
        out["day_break"] = ["出日（日推进）"]
    return out


def observe(s):
    return {
        "objective": {
            "line": s["line"], "month": s["month"], "day": s["day"],
            "motion": s["motion"], "target": s["target"],
            "month_clash": month_clash(s), "day_clash": day_clash(s),
            "empty": empty_obj(s), "wang": wang_of(s),
            "dark_move": dark_move(s), "day_break": day_break(s),
            "combined": s["combined"],
        },
        "evaluation": {
            "rule": s["rule"],
            "active_blockers": sorted(active_blockers(s)),
            "valid": valid(s),
            "effect": effect(s),
            "post_recovery_effect": post_recovery_effect(s),
            "recoveries": recoveries(s),
        },
    }


def illegal(s, event, reason):
    return {"legal": False, "event": event, "reason": reason,
            "before": observe(s), "after": None,
            "removed": [], "added": []}


def apply_event(s, event, arg=None):
    before = active_blockers(s)
    t = dict(s)
    if event == "advance_day":
        if arg != gz_add(s["day"], 1):
            return illegal(s, event, "日推进必须是下一日干支")
        t["day"] = arg
        t["empty_cleared"] = False
        # 实破/合日/生助的恢复只对当日有效；换日后重新按月破条件评价。
        t["month_recovered"] = False
    elif event == "advance_month":
        if arg != next_month(s["month"]):
            return illegal(s, event, "月推进必须是下一月建")
        t["month"] = arg
        t["month_recovered"] = False
    elif event == "chong_kong":
        if not empty_obj(s):
            return illegal(s, event, "该爻不旬空")
        if not day_clash(s):
            return illegal(s, event, "当日日支不冲该爻")
        if s["empty_cleared"]:
            return illegal(s, event, "本日已冲空")
        t["empty_cleared"] = True
    elif event == "shi_po":
        if s["rule"] == "gu":
            return illegal(s, event, "古法未给月破恢复条款（未知）")
        if not month_clash(s):
            return illegal(s, event, "该爻非月破")
        if s["day"][1] != s["line"]:
            return illegal(s, event, "当日非实破日（日支不等于爻支）")
        t["month_recovered"] = True
    elif event == "he_ri":
        if s["rule"] == "gu":
            return illegal(s, event, "古法未给月破恢复条款（未知）")
        if not month_clash(s):
            return illegal(s, event, "该爻非月破")
        if s["day"][1] != HE[s["line"]]:
            return illegal(s, event, "当日非合日（日支不与爻支六合）")
        t["month_recovered"] = True
    elif event == "sheng_zhu":
        if s["rule"] == "gu":
            return illegal(s, event, "古法未给月破恢复条款（未知）")
        if not month_clash(s):
            return illegal(s, event, "该爻非月破")
        # 合绊限制的是本爻自身作用输出，不阻止其接受他爻/日辰生助。
        if ELEMENT_OF_BRANCH[s["day"][1]] != GEN[ELEMENT_OF_BRANCH[s["line"]]]:
            return illegal(s, event, "当日五行不生该爻")
        t["month_recovered"] = True
    elif event == "chong_kai_he":
        # 缺少合绊对象支与“日支冲对象”的具体条件；本轮不冒充完整合法事件。
        return illegal(s, event, "缺少合绊对象与冲支条件，标为未知/未完整事件")
    else:
        return illegal(s, event, "未知事件")

    after = active_blockers(t)
    return {
        "legal": True, "event": event, "reason": "",
        "before": observe(s), "after": observe(t), "state": t,
        "removed": sorted(before - after), "added": sorted(after - before),
    }


# ---------------------------------------------------------------------------
# 与静态模型的合法性一致性检查
# ---------------------------------------------------------------------------
def static_valid(rule, motion, target, wang, flags):
    """直接调用实际静态评价函数 sixyao_gate.evaluate。"""
    return static_evaluate(flags, motion=motion, target=target,
                           wang=wang, rule=rule)["valid"]


def dynamic_valid_from_flags(rule, motion, wang, flags):
    ab = set()
    if "month_break" in flags and (rule == "gu" or motion == "静"):
        ab.add("month_break")
    if "empty" in flags and (rule == "gu" or (motion == "静" and not wang)):
        ab.add("empty")
    if "combined" in flags and motion != "静":
        ab.add("combined")
    if "day_break" in flags:
        ab.add("day_break")
    return not ab


CONSISTENCY = []
for rule, motion, wang in product(("gu", "yehe"), ("静", "动", "变"), (False, True)):
    for mb, em, cb, db in product((False, True), repeat=4):
        if db and motion != "静":
            continue
        flags = set()
        for k, v in (("month_break", mb), ("empty", em),
                     ("combined", cb), ("day_break", db)):
            if v:
                flags.add(k)
        sv = static_valid(rule, motion, "本位", wang, flags)
        dv = dynamic_valid_from_flags(rule, motion, wang, flags)
        CONSISTENCY.append({"rule": rule, "motion": motion, "wang": wang,
                            "flags": sorted(flags), "static": sv, "dynamic": dv,
                            "ok": sv == dv})


# ---------------------------------------------------------------------------
# 真实时间演示
# ---------------------------------------------------------------------------
DEMO = []

# R1：一个月推进同时解除月破+旬空
s1 = make_state(line="酉", month="卯", day="甲戌", motion="静", rule="yehe")
r1 = apply_event(s1, "advance_month", "辰")
DEMO.append({"id": "month_removes_two", "before": observe(s1),
             "event": "advance_month:辰", "result": r1,
             "lesson": "卯→辰后，酉不再月破；辰月金相，旬空亦不作空；一个合法时间事件解除两阻断。"})

# R2：一个月推进同时引入旬空+日破
s2 = make_state(line="酉", month="辰", day="己卯", motion="静", rule="yehe")
r2 = apply_event(s2, "advance_month", "巳")
DEMO.append({"id": "month_adds_two", "before": observe(s2),
             "event": "advance_month:巳", "result": r2,
             "lesson": "辰→巳后，金失旺；原旬空转实空、原暗动转日破；一个事件引入两阻断。"})

# R3：日推进出旬，旬空自动解除
s3 = make_state(line="酉", month="巳", day="癸未", motion="静", rule="yehe")
r3 = apply_event(s3, "advance_day", "甲申")
DEMO.append({"id": "day_leaves_xun", "before": observe(s3),
             "event": "advance_day:甲申", "result": r3,
             "lesson": "癸未→甲申换旬，酉不再旬空；无需单独的“出空”事件。"})

# R4：chong_kong 无日冲则非法
s4 = make_state(line="酉", month="巳", day="癸未", motion="静", rule="yehe")
r4 = apply_event(s4, "chong_kong")
DEMO.append({"id": "illegal_chong_kong", "before": observe(s4),
             "event": "chong_kong", "result": r4,
             "lesson": "日支未不冲酉，冲空非法；旧版在此类状态仍可执行，是非法序列来源。"})

# R5：chong_kong 合法日；日破已由同日日冲决定，不是冲空新增
s5 = make_state(line="酉", month="巳", day="己卯", motion="静", rule="yehe")
r5 = apply_event(s5, "chong_kong")
DEMO.append({"id": "legal_chong_kong", "before": observe(s5),
             "event": "chong_kong", "result": r5,
             "lesson": "卯日冲酉，冲空合法；同日已因休囚静作日破，冲空只解旬空，不新增日破。"})

# R6：合绊限制自身输出，不阻止受生；冲开合仍缺对象/冲支，标未知
s6 = make_state(line="酉", month="卯", day="戊辰", motion="动",
                rule="yehe", combined=True)
r6a = apply_event(s6, "sheng_zhu")
r6b = apply_event(s6, "chong_kai_he")
DEMO.append({"id": "sheng_with_he", "before": observe(s6),
             "sheng": r6a, "chong_kai_he": r6b,
             "lesson": "合绊限制本爻自身作用输出，不阻止其接受日辰/他爻生助；sheng_zhu 在合绊下合法，合绊仍在。野鹤动爻月破本不阻断，故本例不以月破为 active。冲开合缺对象/冲支条件，标未知。"})

# R7：古法月破恢复事件非法
s7 = make_state(line="酉", month="卯", day="乙卯", motion="静", rule="gu")
r7 = apply_event(s7, "shi_po")
DEMO.append({"id": "gu_recovery_illegal", "before": observe(s7),
             "event": "shi_po", "result": r7,
             "lesson": "古法未给月破恢复条款；实破日事件非法，不因日支相同而自动解除。"})

# R8：野鹤动爻月破不阻断
s8 = make_state(line="酉", month="卯", day="甲戌", motion="动", rule="yehe")
DEMO.append({"id": "yehe_moving_month_break", "before": observe(s8),
             "lesson": "野鹤动爻月破仍可作用：month_clash 为真，但 active_blockers 不含月破；与静态模型一致。"})

# ---------------------------------------------------------------------------
# 性质
# ---------------------------------------------------------------------------
PROPS = []


def prop(pid, statement, ok, detail, kind="real_time"):
    PROPS.append({"id": pid, "statement": statement,
                  "verdict": "supported" if ok else "failed",
                  "kind": kind, "detail": detail})


prop("P-R1", "一个合法月推进可同时解除多个阻断。",
     r1["legal"] and len(r1["removed"]) >= 2,
     {"removed": r1["removed"], "added": r1["added"]})

prop("P-R2", "一个合法月推进可同时引入多个阻断。",
     r2["legal"] and len(r2["added"]) >= 2,
     {"removed": r2["removed"], "added": r2["added"]})

prop("P-R3", "日推进使用完整日干支重算旬空；出旬即解除，不需单独出空事件。",
     r3["legal"] and "empty" in r3["removed"],
     {"removed": r3["removed"], "added": r3["added"]})

prop("P-R4", "冲空必须满足日支冲爻；无冲执行非法。",
     (not r4["legal"]) and r5["legal"],
     {"no_clash": r4["reason"], "clash_legal": r5["legal"],
      "clash_removed": r5["removed"], "clash_added": r5["added"]})

prop("P-R5", "合法冲空不新增日破；日破由同日日冲与旺衰决定。",
     r5["legal"] and "day_break" not in r5["added"],
     {"before": r5["before"]["evaluation"]["active_blockers"],
      "after": r5["after"]["evaluation"]["active_blockers"]})

prop("P-R6", "合绊不拒绝生助；sheng_zhu 在合绊下仍合法，合绊继续限制自身输出。",
     r6a["legal"] and r6a["after"] and
     "combined" in r6a["after"]["evaluation"]["active_blockers"],
     {"sheng_legal": r6a["legal"], "removed": r6a["removed"],
      "after_active": r6a["after"]["evaluation"]["active_blockers"],
      "chong_kai_he": r6b["reason"]})

prop("P-R7", "古法月破恢复事件非法，不无条件解除。",
     not r7["legal"],
     {"event": "shi_po", "reason": r7["reason"]})

prop("P-R8", "野鹤动爻月破不进入 active_blockers，与静态模型一致。",
     "month_break" not in active_blockers(s8),
     {"active": observe(s8)["evaluation"]["active_blockers"]})

prop("P-R9", "真实时间事件可以改变作用资格：月推进后旺衰变化会切换暗动/日破。",
     r2["legal"] and r2["before"]["objective"]["dark_move"] and
     r2["after"]["objective"]["day_break"],
     {"before_dark": r2["before"]["objective"]["dark_move"],
      "after_daybreak": r2["after"]["objective"]["day_break"]})

prop("P-C1", "真实时间轨道的有效性与静态模型一致（限定静态日破只用于静爻）。",
     all(x["ok"] for x in CONSISTENCY),
     {"n_checked": len(CONSISTENCY),
      "mismatches": [x for x in CONSISTENCY if not x["ok"]][:10]})

# P-R10：完整日干支必要；同日支不同旬，旬空可不同
s10a = make_state(line="午", month="辰", day="甲子", motion="静", rule="yehe")
s10b = make_state(line="午", month="辰", day="戊子", motion="静", rule="yehe")
prop("P-R10", "旬空不能由日支单独决定；同一日支在不同旬可给出不同空亡，必须保留完整日干支。",
     s10a["day"][1] == s10b["day"][1] and empty_obj(s10a) != empty_obj(s10b),
     {"day_a": s10a["day"], "empty_a": empty_obj(s10a),
      "day_b": s10b["day"], "empty_b": empty_obj(s10b)})

# P-R11：同一客观状态，古法/野鹤有效阻断不同
s11a = make_state(line="酉", month="卯", day="甲戌", motion="动", rule="gu")
s11b = make_state(line="酉", month="卯", day="甲戌", motion="动", rule="yehe")
prop("P-R11", "同一客观状态可因规则版本不同而有不同有效阻断；valid 不是客观状态的函数。",
     active_blockers(s11a) != active_blockers(s11b),
     {"gu": sorted(active_blockers(s11a)),
      "yehe": sorted(active_blockers(s11b))})

# P-R12：实破日的恢复只对当日有效；换日后重新按月破评价
s12 = make_state(line="酉", month="卯", day="乙酉", motion="静", rule="yehe")
r12a = apply_event(s12, "shi_po")
r12b = apply_event(r12a["state"], "advance_day", "丙戌")
prop("P-R12", "实破日/合日/生助的月破恢复是日级效力；换日后须重新评价，不能自动延续。",
     r12a["legal"] and "month_break" in r12a["removed"] and
     "month_break" in r12b["added"],
     {"after_shi_po": r12a["after"]["evaluation"]["active_blockers"],
      "after_next_day": r12b["after"]["evaluation"]["active_blockers"]})

# 旧版失败记录：抽象事件实现造成的伪性质
LEGACY_FAILURES = [
    {"id": "old-P-T3", "claim": "冲空可解除旬空并引入日破",
     "status": "artifact", "reason": "旧抽象 chong_kong 不要求日支冲；真实冲空日若休囚静，日破已由同日日冲成立，不是冲空新增。"},
    {"id": "old-P-T5", "claim": "冲空与出日不交换",
     "status": "artifact", "reason": "旧序列允许无日冲的 chong_kong；在真实轨道中该事件非法，序列不成立。"},
    {"id": "old-P-T9", "claim": "每事件最多解一阻断",
     "status": "implementation_only", "reason": "旧抽象事件表每次只改一个标志；真实月推进/日推进可同时改变多个阻断。"},
]

payload = {
    "meta": {
        "date": "2026-12-03",
        "model": "real_time_v2",
        "scope": "真实时间输入轨道：line/month/day_gz/motion/rule/combined；抽象事件轨道保留为 legacy，不混称。",
        "legacy": "tools/sixyao_transition_20261203_legacy.py；research/sixyao_transition_20261203_legacy.json",
        "events_real": ["advance_day", "advance_month", "chong_kong",
                        "shi_po", "he_ri", "sheng_zhu"],
        "events_incomplete": ["chong_kai_he"],
        "events_removed_from_real": ["chu_kong", "tian_shi", "chu_yue", "chu_ri"],
        "removed_reason": "出空/填实/出月/出日不是独立操作，而是日/月推进后的客观结果；单列会掩盖真实时间输入。",
        "note": "valid 由 active_blockers 决定；古法月破恢复未知，不编码为永久不能，也不允许恢复事件无条件解除。",
    },
    "audit_fixes": [
        "valid() 改为 rule/motion/wang 条件下的 active_blockers，不再直接要求客观 blockers 为空。",
        "古法月破恢复事件 shi_po/he_ri/sheng_zhu 标为非法（未知），不再无条件解除。",
        "day 使用完整日干支；advance_day 重算旬空。",
        "advance_month 重算旺衰，并同步重算暗动/日破/旬空门控。",
        "chong_kong 增加“日支冲爻”合法条件。",
        "合绊改为只限制自身作用输出，不阻止接受生助；sheng_zhu 在合绊下合法。",
        "实破/合日/生助的月破恢复改为日级效力，换日重置；出月仍是月级客观变化。",
        "chong_kai_he 因缺合绊对象与冲支条件，标为未知/未完整事件，不再称完整合法事件。",
        "P-T9 降级为旧实现属性；真实事件允许多阻断增减。",
    ],
    "demo": DEMO,
    "properties": PROPS,
    "legacy_failures": LEGACY_FAILURES,
    "consistency": {
        "n_checked": len(CONSISTENCY),
        "n_ok": sum(1 for x in CONSISTENCY if x["ok"]),
        "mismatches": [x for x in CONSISTENCY if not x["ok"]],
    },
    "limits": [
        "未判现实吉凶；只输出作用有效性与效果类型。",
        "chong_kong/日破的先后仍以原典条件为准；本模型不补未知阈值。",
        "月推进/日推进是符号轨道：月按十二支顺序、日按六十甲子顺序；未接真实历法月界与节气，不能称完整合法历法轨道。",
        "填实由日推进到该支实现；本模型不把“填实”单列为可执行事件。",
        "chong_kai_he 缺少合绊对象与冲支条件，标为未知/未完整事件；未用于任何强结论。",
    ],
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

print("props", len(PROPS), "demo", len(DEMO),
      "consistency", sum(1 for x in CONSISTENCY if x["ok"]), "/", len(CONSISTENCY))
for p in PROPS:
    print(p["id"], p["verdict"])
print("wrote", OUT)
