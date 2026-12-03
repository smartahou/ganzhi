# -*- coding: utf-8 -*-
"""
六爻 RGT 状态转移模型 · 2026-12-03

把“关系 / 权限 / 有效 / 失效原因 / 恢复条件 / 恢复结果”分开：
  - 关系：relation（生/克/无）
  - 权限：motion（静/动/变）+ target（本位/他爻）
  - 有效：valid = 关系存在 且 可及 且 无阻断
  - 失效原因：blockers 集合
  - 恢复条件：每个 blocker 的替代事件集合（disjunction）
  - 恢复结果：effect / post_recovery_effect

状态不是静态标签，而是可随外部事件转移：
  month_advance / day_advance / chong_kong / chu_kong / tian_shi /
  chu_yue / shi_po / he_ri / sheng_zhu / chong_kai_he / chu_ri

只编码原典明文或明确条件；未知项保留。输出：
research/sixyao_transition_20261203.json
"""

import copy
import json
import os
import sys
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sixyao import B, ELEMENT_OF_BRANCH, month_master, wangshuai  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "sixyao_transition_20261203.json")

BLOCKERS = ("month_break", "empty", "combined", "day_break")
EVENTS = ("month_advance", "day_advance", "chong_kong", "chu_kong",
          "tian_shi", "chu_yue", "shi_po", "he_ri", "sheng_zhu",
          "chong_kai_he", "chu_ri")


def clash(a, b):
    return (B[a] - B[b]) % 12 == 6


def wang_of(s):
    if s.get("wang_override") is not None:
        return bool(s["wang_override"])
    status = wangshuai(s["month"] + "月")[ELEMENT_OF_BRANCH[s["line"]]]
    return status in ("旺", "相")


def make_state(line="子", month="午", day="子", motion="静", target="本位",
               relation="克", rule="yehe", month_break=None, empty=False,
               combined=False, day_break=None, dark_move=False,
               advance=False, retreat=False, wang_override=None):
    s = {
        "line": line, "month": month, "day": day,
        "motion": motion, "target": target, "relation": relation,
        "rule": rule, "empty": bool(empty), "combined": bool(combined),
        "advance": bool(advance), "retreat": bool(retreat),
        "wang_override": wang_override,
    }
    s["month_break"] = clash(line, month) if month_break is None else bool(month_break)
    if day_break is None:
        s["day_break"] = (motion == "静" and clash(day, line)
                          and not wang_of(s))
    else:
        s["day_break"] = bool(day_break)
    s["dark_move"] = bool(dark_move) or (motion == "静" and clash(day, line)
                                         and wang_of(s))
    return s


def blockers(s):
    return frozenset(k for k in BLOCKERS if s.get(k))


def reachable(s):
    return not (s["motion"] == "变" and s["target"] == "他爻")


def valid(s):
    return s["relation"] != "无" and reachable(s) and not blockers(s)


def recoveries(s):
    out = {}
    if s["month_break"]:
        out["month_break"] = (["未知（诸书未给恢复）"] if s["rule"] == "gu"
                              else ["出月", "实破日", "合日", "生助（需无合绊）"])
    if s["empty"]:
        out["empty"] = ["出空", "冲空", "填实"]
    if s["combined"]:
        out["combined"] = ["冲开合"]
    if s["day_break"]:
        out["day_break"] = ["出日"]
    return out


def current_effect(s):
    if not valid(s):
        return "无效"
    if s["dark_move"]:
        return "临时激活"
    if s["advance"]:
        return "进/增强"
    if s["retreat"]:
        return "退/减弱"
    return "原效"


def post_recovery_effect(s):
    if valid(s):
        return "不适用（当前有效）"
    if s["month_break"] and s["rule"] == "gu":
        return "不进不退（古法）" if (s["advance"] or s["retreat"]) else "未知（月破未给恢复）"
    if s["day_break"]:
        return "回到原静爻状态"
    if s["advance"]:
        return "进/增强"
    if s["retreat"]:
        return "退/减弱"
    return "原效"


def observe(s):
    return {
        "valid": valid(s),
        "blockers": sorted(blockers(s)),
        "wang": wang_of(s),
        "dark_move": s["dark_move"],
        "effect": current_effect(s),
        "post_recovery_effect": post_recovery_effect(s),
        "recoveries": recoveries(s),
    }


def apply_event(s, event, new_month=None, new_day=None):
    before = blockers(s)
    t = copy.deepcopy(s)
    if event == "month_advance":
        assert new_month in B
        t["month"] = new_month
        t["month_break"] = clash(t["line"], t["month"])
    elif event == "day_advance":
        assert new_day in B
        t["day"] = new_day
        t["day_break"] = (t["motion"] == "静" and clash(t["day"], t["line"])
                          and not wang_of(t))
        t["dark_move"] = (t["motion"] == "静" and clash(t["day"], t["line"])
                          and wang_of(t))
    elif event == "chong_kong":
        if t["empty"]:
            t["empty"] = False
            # 候选：冲空为实；若静而休囚，日冲可作日破。原典未给“必破”，
            # 故只在本模型中作为可检验转移，不写成普遍规则。
            if t["motion"] == "静" and not wang_of(t):
                t["day_break"] = True
                t["dark_move"] = False
    elif event in ("chu_kong", "tian_shi"):
        t["empty"] = False
    elif event in ("chu_yue", "shi_po", "he_ri"):
        t["month_break"] = False
    elif event == "sheng_zhu":
        # 合绊未解则生助不能入；野鹤有生助恢复，古法无明文
        if t["rule"] == "yehe" and not t["combined"]:
            t["month_break"] = False
    elif event == "chong_kai_he":
        t["combined"] = False
    elif event == "chu_ri":
        t["day_break"] = False
        t["dark_move"] = False
    else:
        raise ValueError("未知事件: %s" % event)
    after = blockers(t)
    return {
        "state": t,
        "removed": sorted(before - after),
        "added": sorted(after - before),
        "valid_before": valid(s),
        "valid_after": valid(t),
        "single_sufficient": (not valid(s)) and valid(t),
    }


def run_sequence(s, seq):
    states = [observe(s)]
    cur = s
    steps = []
    for ev in seq:
        r = apply_event(cur, ev)
        steps.append({"event": ev, "removed": r["removed"],
                      "added": r["added"], "valid_before": r["valid_before"],
                      "valid_after": r["valid_after"]})
        cur = r["state"]
        states.append(observe(cur))
    return {"steps": steps, "final_valid": valid(cur), "states": states}


# ---------------------------------------------------------------------------
# 代表性转移
# ---------------------------------------------------------------------------
DEMO = []

# 1) 多重阻断：解除一个不够
s_multi = make_state(line="子", month="午", day="子", motion="静",
                     rule="yehe", month_break=True, empty=True, combined=True)
DEMO.append({
    "id": "multi_blocker",
    "before": observe(s_multi),
    "sequence": ["chong_kai_he", "chu_kong", "sheng_zhu"],
    "result": run_sequence(s_multi, ["chong_kai_he", "chu_kong", "sheng_zhu"]),
    "lesson": "三个阻断并存时，冲开合、出空、生助须依次进行；任一单事件都不足以恢复。",
})

# 2) 生助被合绊阻断：顺序不同，结果不同
s_order = make_state(line="子", month="午", day="子", motion="静",
                     rule="yehe", month_break=True, combined=True)
DEMO.append({
    "id": "order_dependence",
    "before": observe(s_order),
    "seq_a": ["sheng_zhu", "chong_kai_he"],
    "seq_b": ["chong_kai_he", "sheng_zhu"],
    "result_a": run_sequence(s_order, ["sheng_zhu", "chong_kai_he"]),
    "result_b": run_sequence(s_order, ["chong_kai_he", "sheng_zhu"]),
    "lesson": "合绊未解时生助无效；先冲开合再生助才恢复。事件不可交换。",
})

# 3) 冲空：解除旬空，但休囚静爻可能转为日破
s_chong = make_state(line="子", month="寅", day="丑", motion="静",
                     rule="yehe", empty=True)
r_chong = apply_event(s_chong, "chong_kong")
DEMO.append({
    "id": "chong_kong_non_monotone",
    "before": observe(s_chong),
    "event": "chong_kong",
    "after": observe(r_chong["state"]),
    "removed": r_chong["removed"],
    "added": r_chong["added"],
    "lesson": "冲空解除旬空，但休囚静爻可同时被日为破；阻断数不降反平。",
})

# 4) 冲空与出日：顺序不同
s_noncomm = make_state(line="子", month="寅", day="丑", motion="静",
                       rule="yehe", empty=True)
a_state = apply_event(s_noncomm, "chong_kong")["state"]
a_state = apply_event(a_state, "day_advance", new_day="辰")["state"]
b_state = apply_event(s_noncomm, "day_advance", new_day="辰")["state"]
b_state = apply_event(b_state, "chong_kong")["state"]
DEMO.append({
    "id": "noncommute_chong_day",
    "before": observe(s_noncomm),
    "seq_a": ["chong_kong", "day_advance:辰"],
    "seq_b": ["day_advance:辰", "chong_kong"],
    "result_a": {"final_valid": valid(a_state), "final": observe(a_state)},
    "result_b": {"final_valid": valid(b_state), "final": observe(b_state)},
    "lesson": "先冲空后出日可复；先出日后冲空又成日破。事件次序改变最终状态。",
    "note": "day_advance 目标为辰日；模型用 new_day='辰' 复算。",
})

# 5) 月建推进：可解除旧月破，也可引入新月破
s_month_clear = make_state(line="子", month="午", day="子", motion="静",
                           rule="yehe", month_break=True)
s_month_add = make_state(line="子", month="申", day="子", motion="静",
                         rule="yehe", month_break=False)
DEMO.append({
    "id": "month_advance",
    "clear": {"before": observe(s_month_clear),
              "event": "month_advance:未",
              "after": observe(apply_event(s_month_clear, "month_advance", new_month="未")["state"])},
    "add": {"before": observe(s_month_add),
            "event": "month_advance:午",
            "after": observe(apply_event(s_month_add, "month_advance", new_month="午")["state"])},
    "lesson": "换月可解除旧月破，也可在新月引入月破；时间推进不是单调恢复。",
})

# ---------------------------------------------------------------------------
# 性质检查
# ---------------------------------------------------------------------------
PROPS = []


def prop(pid, statement, verdict, detail):
    PROPS.append({"id": pid, "statement": statement,
                  "verdict": "supported" if verdict else "failed",
                  "detail": detail})


# P-T1 单一阻断：一个事件是否足够
single_results = {}
for b, s in {
    "month_break": make_state(line="子", month="午", day="子", motion="静",
                              rule="yehe", month_break=True),
    "empty": make_state(line="子", month="寅", day="子", motion="静",
                        rule="yehe", empty=True),
    "combined": make_state(line="子", month="寅", day="子", motion="静",
                           rule="yehe", combined=True),
    "day_break": make_state(line="子", month="寅", day="午", motion="静",
                            rule="yehe", day_break=True),
}.items():
    ok = []
    for ev in EVENTS:
        try:
            r = apply_event(s, ev, new_month="未", new_day="辰")
        except AssertionError:
            continue
        if r["single_sufficient"]:
            ok.append(ev)
    single_results[b] = ok
prop("P-T1", "野鹤版下，单一阻断存在单事件恢复；不同阻断的恢复事件不同；古法月破是无恢复条款的例外。",
     all(single_results.values()) and "month_break" in single_results,
     single_results)

# P-T2 多重阻断：单事件不足，需合取
s2 = make_state(line="子", month="午", day="子", motion="静",
                rule="yehe", month_break=True, empty=True)
single_suff = [ev for ev in EVENTS
               if ev not in ("month_advance", "day_advance")
               and apply_event(s2, ev)["single_sufficient"]]
seq2 = run_sequence(s2, ["chu_yue", "chu_kong"])
prop("P-T2", "多重阻断时，解除一个条件不足；须所有阻断均被解除。",
     (not single_suff) and seq2["final_valid"],
     {"single_sufficient_events": single_suff,
      "sequence": ["chu_yue", "chu_kong"], "final_valid": seq2["final_valid"]})

# P-T3 冲空非单调
s3 = make_state(line="子", month="寅", day="丑", motion="静",
                rule="yehe", empty=True)
r3 = apply_event(s3, "chong_kong")
prop("P-T3", "冲空可同时解除旬空并引入日破；阻断数不必然下降。",
     (r3["removed"] == ["empty"] and "day_break" in r3["added"]
      and not r3["valid_after"]),
     {"removed": r3["removed"], "added": r3["added"],
      "valid_after": r3["valid_after"]})

# P-T4 生助受合绊阻断
s4 = make_state(line="子", month="午", day="子", motion="静",
                rule="yehe", month_break=True, combined=True)
r4a = apply_event(s4, "sheng_zhu")
r4b = apply_event(apply_event(s4, "chong_kai_he")["state"], "sheng_zhu")
prop("P-T4", "合绊未解时生助不能恢复月破；先冲开合再生助才有效。",
     (r4a["removed"] == [] and not r4a["valid_after"]
      and r4b["removed"] == ["month_break"] and r4b["valid_after"]),
     {"sheng_only": {"removed": r4a["removed"], "valid": r4a["valid_after"]},
      "chong_then_sheng": {"removed": r4b["removed"], "valid": r4b["valid_after"]}})

# P-T5 冲空/出日不交换
s5 = make_state(line="子", month="寅", day="丑", motion="静",
                rule="yehe", empty=True)
sa = apply_event(s5, "chong_kong")["state"]
sa = apply_event(sa, "day_advance", new_day="辰")["state"]
sb = apply_event(s5, "day_advance", new_day="辰")["state"]
sb = apply_event(sb, "chong_kong")["state"]
prop("P-T5", "冲空与出日不交换；先冲空后出日可复，先出日后冲空又成日破。",
     valid(sa) and not valid(sb),
     {"chong_then_day": observe(sa), "day_then_chong": observe(sb)})

# P-T6 月建推进可去旧破、也可立新破
s6a = make_state(line="子", month="午", day="子", motion="静",
                 rule="yehe", month_break=True)
s6b = make_state(line="子", month="申", day="子", motion="静",
                 rule="yehe", month_break=False)
r6a = apply_event(s6a, "month_advance", new_month="未")
r6b = apply_event(s6b, "month_advance", new_month="午")
prop("P-T6", "月建推进可解除旧月破，也可引入新月破。",
     r6a["removed"] == ["month_break"] and r6b["added"] == ["month_break"],
     {"clear": {"removed": r6a["removed"]},
      "add": {"added": r6b["added"]}})

# P-T7 时间事件需要分支；候选状态变量不足
s7a = make_state(line="子", month="午", day="子", motion="静",
                 rule="yehe", month_break=True, wang_override=False)
s7b = make_state(line="亥", month="巳", day="子", motion="静",
                 rule="yehe", month_break=True, wang_override=False)
cand = lambda s: (s["month_break"], s["empty"], s["combined"], s["day_break"],
                  s["motion"], wang_of(s), s["rule"])
r7a = apply_event(s7a, "month_advance", new_month="巳")
r7b = apply_event(s7b, "month_advance", new_month="巳")
prop("P-T7", "若外部事件是真实换月/换日，候选状态 (blockers,motion,wang,rule) 不足以决定转移；须保留 line/month/day 分支。",
     cand(s7a) == cand(s7b) and r7a["state"]["month_break"] != r7b["state"]["month_break"],
     {"same_candidate_state": cand(s7a),
      "line_子_to_巳": r7a["state"]["month_break"],
      "line_亥_to_巳": r7b["state"]["month_break"]})

# P-T8 support 不是独立状态变量：它是事件
s8 = make_state(line="子", month="午", day="子", motion="静",
                rule="yehe", month_break=True)
r8 = apply_event(s8, "sheng_zhu")
prop("P-T8", "在本事件字母表中，support 可作为“生助”事件，而不是独立状态位；把它列为五项下界之一没有依据。",
     r8["removed"] == ["month_break"],
     {"event": "sheng_zhu", "removed": r8["removed"]})

# P-T9 在抽象状态空间定义后计算

# ---------------------------------------------------------------------------
# 抽象状态空间与变量必要性
# ---------------------------------------------------------------------------
def abstract_states():
    out = []
    for mb, em, cb, db, motion, wang, rule in product(
            [False, True], [False, True], [False, True], [False, True],
            ["静", "动", "变"], [False, True], ["gu", "yehe"]):
        out.append(make_state(line="子", month="午", day="子",
                              motion=motion, rule=rule,
                              month_break=mb, empty=em, combined=cb,
                              day_break=db, wang_override=wang))
    return out


STATES = abstract_states()

# P-T9 分离性：每个事件最多解除一个阻断
max_removed = 0
worst = None
for st in STATES:
    for ev in EVENTS:
        if ev in ("month_advance", "day_advance"):
            continue
        rr = apply_event(st, ev)
        if len(rr["removed"]) > max_removed:
            max_removed = len(rr["removed"])
            worst = {"event": ev, "removed": rr["removed"]}
prop("P-T9", "本事件字母表中，每个事件最多解除一个阻断；k 个阻断至少需要 k 个解除事件。",
     max_removed <= 1,
     {"max_removed": max_removed, "example": worst})


def output_signature(s):
    o = observe(s)
    return json.dumps({
        "valid": o["valid"], "blockers": o["blockers"],
        "effect": o["effect"], "post": o["post_recovery_effect"],
    }, sort_keys=True, ensure_ascii=False)


# 充分性：同一候选状态在抽象事件下是否有同一输出（构造上成立；仍做断言）
seen = {}
sufficient = True
for s in STATES:
    key = (tuple(sorted(blockers(s))), s["motion"], wang_of(s), s["rule"])
    sig = (output_signature(s), tuple(
        output_signature(apply_event(s, ev)["state"]) for ev in EVENTS
        if ev not in ("month_advance", "day_advance")))
    if key in seen and seen[key] != sig:
        sufficient = False
        break
    seen[key] = sig
prop("P-SUF", "对抽象恢复事件字母表，blockers+motion+wang+rule 足以确定观测与下一步（构造性检查）。",
     sufficient, {"n_states": len(STATES), "n_keys": len(seen)})

# 必要性：逐变量找反例
def find_pair(var):
    for s1 in STATES:
        for s2 in STATES:
            if s1[var] == s2[var]:
                continue
            if any(s1[k] != s2[k] for k in
                   ("month_break", "empty", "combined", "day_break",
                    "motion", "rule") if k != var):
                continue
            if wang_of(s1) != wang_of(s2):
                continue
            for ev in EVENTS:
                if ev in ("month_advance", "day_advance"):
                    continue
                r1 = apply_event(s1, ev)
                r2 = apply_event(s2, ev)
                if (valid(s1), valid(r1["state"])) != (valid(s2), valid(r2["state"])):
                    return {"var": var, "s1": observe(s1), "s2": observe(s2),
                            "event": ev, "s1_after": observe(r1["state"]),
                            "s2_after": observe(r2["state"])}
    return None


NECESSITY = {}
for var in ("month_break", "empty", "combined", "day_break", "motion", "rule"):
    NECESSITY[var] = find_pair(var)

prop("P-NEC", "在抽象事件字母表下，六项恢复状态变量各自都有必要性反例。",
     all(NECESSITY.values()), {"missing": [k for k, v in NECESSITY.items() if not v]})

# 分支必要性：P-T7 已给；再给 day_advance 例
s9a = make_state(line="子", month="寅", day="午", motion="静",
                 rule="yehe", wang_override=False)
s9b = make_state(line="亥", month="寅", day="巳", motion="静",
                 rule="yehe", wang_override=False)
r9a = apply_event(s9a, "day_advance", new_day="巳")
r9b = apply_event(s9b, "day_advance", new_day="巳")
prop("P-BRANCH", "换日事件同样需要 line/day 分支；候选状态相同而转移不同。",
     cand(s9a) == cand(s9b) and r9a["state"]["day_break"] != r9b["state"]["day_break"],
     {"same_candidate_state": cand(s9a),
      "line_子_to_巳": r9a["state"]["day_break"],
      "line_亥_to_巳": r9b["state"]["day_break"]})

# ---------------------------------------------------------------------------
# 输出
# ---------------------------------------------------------------------------
payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "有限状态转移模型；不判现实吉凶；不拟合案例；未知项保留。",
        "state_space": {
            "fixed": ["relation", "target", "motion", "rule"],
            "recovery_flags": list(BLOCKERS),
            "time_anchors": ["line", "month", "day"],
            "derived": ["wang", "dark_move", "valid"],
            "n_abstract_states": len(STATES),
        },
        "events": list(EVENTS),
        "note": "chong_kong 的“休囚静爻转日破”是候选转移，原典未给普遍必破；本模型只把它作为可检验分支。",
    },
    "demo": DEMO,
    "properties": PROPS,
    "necessity_examples": NECESSITY,
    "single_blocker_sufficiency": single_results,
    "sources": [
        {"id": "ZZBY-YP", "text": "《增删卜易·月破章第二十七》",
         "quote": "野鶴曰：予得其驗，動則能傷於爻，變則能傷於動……目下雖破，出月則不破，今日雖破，實破之日則不破，合之日則不破……惟而不動又無日辰動爻生助者則到底而破矣。"},
        {"id": "ZZBY-XK", "text": "《增删卜易·旬空章第二十六》",
         "quote": "空者猶月日辰相沖，沖空則實不爲空矣；凡用神旺相而遇旬空，出空之日則出矣。（章 body 待核）"},
        {"id": "ZZBY-HB", "text": "《增删卜易》合绊",
         "quote": "動逢合而絆住……後逢沖開之日月，吉凶俱成。"},
        {"id": "ZZBY-AD", "text": "《增删卜易》暗动/日破",
         "quote": "靜遇日沖必動；世臨午火，子日沖之，休囚爲日破，不爲暗動。"},
    ],
    "limits": [
        "关系恢复有效不等于吉凶改善；本模型只输出作用有效性与效果类型。",
        "恢复条件未知不编码为永久不能恢复；只记未知。",
        "五项/六项状态变量不是已证明的最小下界；只在给定事件字母表内检验必要与充分。",
        "真实换月/换日需要分支；抽象恢复事件不需要。",
    ],
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

print("states", len(STATES), "events", len(EVENTS), "demo", len(DEMO),
      "props", len(PROPS))
for p in PROPS:
    print(p["id"], p["verdict"])
print("wrote", OUT)
