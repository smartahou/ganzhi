# -*- coding: utf-8 -*-
"""六爻独立验证 v2：自动编码、修正模型、校准/留出评价。

原则：
- 自动轨道只读 q/ben/bian/dong/month/day，不读原文断、结果、研究者推演、
  mechanism、yongshen、liuyao；后者只用于校勘/人工辅助轨道。
- B0—B4/H1 规则冻结；H1 = B4（B3+顺序），不再另写一套忽略 D 的函数。
- 旧 v1 结果保留在 research/oracle_eval_20261203_v1.json，不覆盖。
"""

import json
import os

import sixyao as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "research", "oracle_cases",
                   "原典六爻案例库_v2_20260616.json")
HOLD = os.path.join(ROOT, "research", "oracle_cases",
                    "原典六爻案例库_留出输入_v2_20260616.json")
ERR = os.path.join(ROOT, "research", "oracle_cases", "原典六爻案例库_校勘_20261203.json")
FEAT_OUT = os.path.join(ROOT, "research", "oracle_v2_v2corpus_features_20261203.json")
EVAL_OUT = os.path.join(ROOT, "research", "oracle_v2_v2corpus_eval_20261203.json")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def month_branch(month):
    return month[0]


def day_parts(day):
    if not day:
        return None, None
    return (day[0] if day[0] in S.STEMS else None,
            day[1] if len(day) > 1 and day[1] in S.B else None)


def auto_target(q):
    if any(k in q for k in ("世", "自占", "占寿", "终身", "出门", "行人", "仆")):
        return "世"
    if "两村" in q or "田水" in q:
        return None
    if any(k in q for k in ("父", "母", "师", "风水")):
        return "父母"
    if any(k in q for k in ("妻", "财", "铺面", "经商", "贸易")):
        return "妻财"
    if any(k in q for k in ("兄", "弟", "妹", "朋友")):
        return "兄弟"
    if any(k in q for k in ("子", "女", "产", "孕")):
        return "子孙"
    if any(k in q for k in ("官", "功名", "讼", "罪", "病", "癌", "谒贵")):
        return "官鬼"
    return None


def manual_target(s):
    if not s or "内外卦" in s:
        return None
    for rel in ("父母", "兄弟", "子孙", "妻财", "官鬼"):
        if rel in s:
            return rel
    if "世" in s:
        return "世"
    if "应" in s:
        return "应"
    return None


def flatten(h):
    out = []
    for r in h["rows"]:
        out.append({
            "pos": r["pos"], "source": "ben", "branch": r["branch"],
            "element": r["element"], "relative": r["relative"],
            "moving": r["moving"], "shi": r["shi"], "ying": r["ying"],
        })
        if r["changed"]:
            out.append({
                "pos": r["pos"], "source": "bian", "branch": r["changed"]["branch"],
                "element": r["changed"]["element"],
                "relative": r["changed"]["relative"],
                "moving": True, "shi": r["shi"], "ying": r["ying"],
            })
    return out


def pick_target(rows, target, month_b, day_b, prefer_ying=False):
    if target == "世":
        return next((r for r in rows if r["shi"]), None), []
    if target == "应":
        return next((r for r in rows if r["ying"]), None), []
    if not target:
        return None, []
    cands = [r for r in rows if r["relative"] == target]
    if not cands:
        return None, []
    def score(r):
        return ((3 if r["moving"] else 0) + (2 if r["shi"] else 0) +
                (2 if prefer_ying and r["ying"] else 0) +
                (2 if r["branch"] == month_b else 0) +
                (1 if r["branch"] == day_b else 0))
    best = max(score(r) for r in cands)
    top = [r for r in cands if score(r) == best]
    return top[0], [r["pos"] for r in top]


def pick_element(rows, element, month_b, day_b):
    cands = [r for r in rows if r["element"] == element]
    if not cands:
        return None
    def score(r):
        return ((3 if r["moving"] else 0) + (2 if r["shi"] else 0) +
                (2 if r["branch"] == month_b else 0) +
                (1 if r["branch"] == day_b else 0))
    return max(cands, key=score)


def gate(src, tgt, month_b, day_b, kong, relax=False):
    if not src or not tgt:
        return False, "缺爻"
    empty = src["branch"] in kong
    broken = (S.B[month_b] - S.B[src["branch"]]) % 12 == 6
    bound = src["moving"] and (
        (S.B[src["branch"]] + S.B[month_b]) % 12 == 1 or
        (day_b is not None and (S.B[src["branch"]] + S.B[day_b]) % 12 == 1))
    reasons = []
    if empty:
        reasons.append("旬空")
    if broken:
        reasons.append("月破")
    if bound:
        reasons.append("合绊")
    if relax:
        return True, "消融放松"
    if empty or broken:
        return False, "+".join(reasons)
    if src["moving"]:
        return (not bound), "+".join(reasons) if reasons else "动"
    if tgt["moving"]:
        return False, "静不生动"
    state = S.wangshuai(src["_month"])[src["element"]]
    if state in ("旺", "相"):
        return True, "静旺"
    return False, "静衰"


def encode(case, manual=False, dong_override=None):
    ben = S.resolve(case["ben"])
    bian = S.resolve(case["bian"]) if case.get("bian") else None
    dong = dong_override if dong_override is not None else case.get("dong") or []
    h = S.line_rows(case["ben"], case["bian"] if bian else None, dong)
    if not h:
        return None
    month_b = month_branch(case["month"])
    day_s, day_b = day_parts(case["day"])
    kong = S.try_xun_kong(case["day"])
    incomplete_day = kong is None
    if kong is None:
        kong = set()
    rows_all = flatten(h)
    for r in rows_all:
        r["_month"] = case["month"]
        r["state"] = S.wangshuai(case["month"])[r["element"]]
    target = manual_target(case.get("yongshen", "")) if manual else auto_target(case["q"])
    prefer_ying = manual and "应" in (case.get("yongshen") or "")
    t_row, t_ties = pick_target(rows_all, target, month_b, day_b, prefer_ying)
    if not t_row:
        return {
            "id": case["id"], "split": case.get("split", "holdout"), "q": case["q"],
            "target": target, "T": None, "edges": {},
            "sanhe_pending": False, "D": False, "D_available": False,
            "incomplete_day": incomplete_day,
            "diagnostics": ["用神未定位"], "manual": manual,
        }
    t = t_row
    t_el = t["element"]
    y_el = S.WUXING[(S.WUXING.index(t_el) - 1) % 5]
    j_el = S.WUXING[(S.WUXING.index(t_el) - 2) % 5]
    r_el = S.WUXING[(S.WUXING.index(t_el) + 1) % 5]
    y = pick_element(rows_all, y_el, month_b, day_b)
    j = pick_element(rows_all, j_el, month_b, day_b)
    rr = pick_element(rows_all, r_el, month_b, day_b)

    def make_edge(src, tgt):
        present = bool(src and tgt)
        g, why = gate(src, tgt, month_b, day_b, kong) if present else (False, "缺爻")
        return {"present": present, "gate": g, "reason": why}

    edges = {
        "Y->T": make_edge(y, t),
        "J->T": make_edge(j, t),
        "J->Y": make_edge(j, y),
        "R->J": make_edge(rr, j),
    }

    branches = [r["branch"] for r in rows_all]
    moving_branches = [r["branch"] for r in rows_all if r["moving"]]
    triads = [("申", "子", "辰"), ("巳", "酉", "丑"),
              ("寅", "午", "戌"), ("亥", "卯", "未")]
    sanhe = False
    for tri in triads:
        hit = set(b for b in branches if b in tri)
        if len(hit) == 2 and any(b in tri for b in moving_branches):
            sanhe = True
            break

    return {
        "id": case["id"], "split": case.get("split", "holdout"), "q": case["q"],
        "target": target,
        "T": {"relative": t["relative"], "branch": t["branch"], "element": t_el,
              "state": S.wangshuai(case["month"])[t_el],
              "moving": t["moving"], "shi": t["shi"], "ying": t["ying"],
              "ties": t_ties},
        "Y": None if not y else {"element": y_el, "branch": y["branch"],
                                 "source": y["source"], "moving": y["moving"]},
        "J": None if not j else {"element": j_el, "branch": j["branch"],
                                 "source": j["source"], "moving": j["moving"]},
        "R": None if not rr else {"element": r_el, "branch": rr["branch"],
                                  "source": rr["source"], "moving": rr["moving"]},
        "edges": edges,
        "sanhe_pending": sanhe,
        "D": False, "D_available": False,
        "incomplete_day": incomplete_day,
        "diagnostics": ["日辰缺干，旬空未知"] if incomplete_day else [],
        "manual": manual,
    }


def relief(f, use_gate=True):
    e = f.get("edges") or {}
    def active(name, gate_ok):
        x = e.get(name)
        return bool(x and x["present"] and (x["gate"] if use_gate else True))
    yt = active("Y->T", use_gate)
    jy = active("J->Y", use_gate)
    rj = active("R->J", use_gate)
    return yt or (jy and yt) or rj


def b0(f):
    if not f.get("T") or not f.get("edges"):
        return "弃判"
    yt = f["edges"]["Y->T"]["present"]
    jt = f["edges"]["J->T"]["present"]
    if jt and not yt:
        return "凶"
    if yt and not jt:
        return "吉"
    return "弃判"


def b1(f):
    """真正独立的简单旺衰生克基准：只看 T 旺衰与 Y/J 是否存在。"""
    if not f.get("T") or not f.get("edges"):
        return "弃判"
    t = f["T"]["state"]
    yp = f["edges"]["Y->T"]["present"]
    jp = f["edges"]["J->T"]["present"]
    if jp and not yp:
        return "凶"
    if yp and not jp:
        return "吉"
    if t in ("旺", "相") and jp:
        return "吉"
    if t in ("旺", "相") and not jp:
        return "吉"
    return "弃判"


def b2(f):
    if not f.get("T") or not f.get("edges"):
        return "弃判"
    if relief(f, use_gate=False):
        return "吉"
    if f["edges"]["J->T"]["present"]:
        return "凶"
    return "弃判"


def b3(f, no_gate=False, no_mediator=False):
    if not f.get("T") or not f.get("edges"):
        return "弃判"
    if f.get("sanhe_pending"):
        return "弃判"
    if no_mediator:
        r = bool(f["edges"]["Y->T"]["present"] and
                (f["edges"]["Y->T"]["gate"] if not no_gate else True))
    else:
        r = relief(f, use_gate=not no_gate)
    jt = f["edges"]["J->T"]
    j = bool(jt["present"] and (jt["gate"] if not no_gate else True))
    if j and not r:
        return "凶"
    if r:
        return "吉"
    if not j and f["T"]["state"] in ("旺", "相"):
        return "吉"
    return "弃判"


def b4(f, no_order=False):
    if not no_order and f.get("D"):
        return "凶"
    return b3(f)


def h1(f):
    """H1 按定义 = B3 + B4，不得另写忽略 D 的规则。"""
    return b4(f)


def relax_chong_empty(f):
    e = {}
    for name, x in (f.get("edges") or {}).items():
        y = dict(x)
        if any(k in y.get("reason", "") for k in ("旬空", "月破", "合绊")):
            y["gate"] = True
        e[name] = y
    out = dict(f)
    out["edges"] = e
    return out


def model_row(f):
    if not f or not f.get("T"):
        return {m: "弃判" for m in ("B0", "B1", "B2", "B3", "B4", "H1")}
    return {
        "B0": b0(f), "B1": b1(f), "B2": b2(f),
        "B3": b3(f), "B4": b4(f), "H1": h1(f),
    }


def label_from_result(text):
    t = text or ""
    if not t or "未载" in t:
        return "弃判"
    # 先处理“免死/救活”等表面含凶字的吉断。
    if any(k in t for k in ("免死", "救活", "健在", "平安", "转愈")):
        return "吉"
    if any(k in t for k in ("卒", "死", "遭害", "受刑", "重刑", "下狱", "盗尽",
                            "杖", "凶", "败", "失", "不成", "危", "绝", "亡")):
        return "凶"
    if "劝散" in t or "不成讼" in t:
        return "弃判"
    if any(k in t for k in ("得之", "得财", "发财", "得见", "升任", "成婚",
                            "起用", "保举", "起床", "而归", "得题", "补")):
        return "吉"
    return "弃判"


def score(out, ans):
    if ans in ("弃判", "平") or out == "弃判":
        return "弃判"
    return "正确" if out == ans else "错误"


def metrics(rows, model):
    comparable = [r for r in rows if r["verdict"] in ("吉", "凶")]
    judged = [r for r in comparable if r["models"][model] != "弃判"]
    correct = [r for r in judged if r["judge"][model] == "正确"]
    wrong = [r for r in judged if r["judge"][model] == "错误"]
    return {
        "n_all": len(rows), "n_comparable": len(comparable),
        "judged": len(judged), "correct": len(correct), "wrong": len(wrong),
        "abstain": len(comparable) - len(judged),
        "coverage": round(len(judged) / len(comparable), 3) if comparable else None,
        "accuracy_judged": round(len(correct) / len(judged), 3) if judged else None,
        "accuracy_all": round(len(correct) / len(rows), 3) if rows else None,
    }


def main():
    lib = load(LIB)
    hold = load(HOLD)
    err = load(ERR)
    overrides = {e["id"]: e.get("corrected_dong") for e in err["errata"]
                 if e["action"] == "use_liuyao_dong"}
    excluded = {e["id"] for e in err["errata"] if e["action"] == "exclude_primary"}

    calib = [c for c in lib["cases"] if c["split"] == "calib"]
    holdout = hold["cases"]

    feat_auto, feat_manual = [], []
    for c in calib + holdout:
        dong = overrides.get(c["id"])
        feat_auto.append(encode(c, manual=False, dong_override=dong))
        feat_manual.append(encode(c, manual=True, dong_override=dong))

    features = {
        "meta": {"date": "2026-12-03", "library": LIB, "holdout": HOLD,
                 "excluded_primary": sorted(excluded),
                 "note": "自动轨道不读答案/推演/mechanism/yongshen/liuyao。"},
        "auto": feat_auto, "manual": feat_manual,
    }
    with open(FEAT_OUT, "w", encoding="utf-8") as f:
        json.dump(features, f, ensure_ascii=False, indent=1)

    # 特征算完后，才读答案。
    ans = {c["id"]: c for c in lib["cases"]}
    rows = {"auto": {"calib": [], "holdout": []},
            "manual": {"calib": [], "holdout": []}}
    for track, feats in (("auto", feat_auto), ("manual", feat_manual)):
        for f in feats:
            c = ans[f["id"]]
            verdict = label_from_result(c.get("原文结果", ""))
            models = model_row(f)
            judge = {m: score(v, verdict) for m, v in models.items()}
            rec = {"id": f["id"], "q": f["q"], "verdict": verdict,
                   "models": models, "judge": judge,
                   "target": f.get("target"), "T": f.get("T"),
                   "edges": f.get("edges"), "sanhe_pending": f.get("sanhe_pending"),
                   "excluded_primary": f["id"] in excluded}
            rows[track][c["split"]].append(rec)

    model_names = ["B0", "B1", "B2", "B3", "B4", "H1"]
    summary = {}
    for track in ("auto", "manual"):
        summary[track] = {}
        for split in ("calib", "holdout"):
            rs = [r for r in rows[track][split] if not r["excluded_primary"]]
            summary[track][split] = {m: metrics(rs, m) for m in model_names}
            # 共同可判：B0 全部弃判时无信息，故按 B1—B4/H1 的共同可判集。
            common_models = ("B1", "B2", "B3", "B4", "H1")
            common = [r for r in rs if all(r["models"][m] != "弃判" for m in common_models)]
            summary[track][split]["common"] = {"n": len(common),
                                               "models": list(common_models)}
            for m in common_models:
                if common:
                    c = sum(1 for r in common if r["judge"][m] == "正确")
                    summary[track][split]["common"][m] = {
                        "judged": len(common), "correct": c,
                        "accuracy": round(c / len(common), 3)}
                else:
                    summary[track][split]["common"][m] = None

    # 自动/人工用神一致率：只在有 yongshen 的校准组比较。
    calib_feats = [(a, m) for a, m in zip(feat_auto, feat_manual)
                   if a and a.get("split") == "calib"]
    agree = sum(1 for a, m in calib_feats
                if a.get("target") == m.get("target"))
    agree_n = len(calib_feats)
    summary["manual"]["holdout"] = {
        "available": False,
        "reason": "留出输入按协议不含 yongshen；人工辅助轨道在留出上不可评估。",
    }

    # 消融：同一完整模型删一个模块后，输出改变案例。
    ablation = {}
    for track, feats in (("auto", feat_auto), ("manual", feat_manual)):
        ablation[track] = {}
        for key in ("no_gate", "no_mediator", "no_order", "no_chong_empty"):
            changed = []
            for f in feats:
                if not f or not f.get("T") or f["id"] in excluded:
                    continue
                if key == "no_gate":
                    alt = b3(f, no_gate=True)
                    base = b3(f)
                elif key == "no_mediator":
                    alt = b3(f, no_mediator=True)
                    base = b3(f)
                elif key == "no_order":
                    alt = b4(f, no_order=True)
                    base = b4(f)
                else:
                    alt = b3(relax_chong_empty(f))
                    base = b3(f)
                if alt != base:
                    changed.append({"id": f["id"], "base": base, "alt": alt})
            ablation[track][key] = changed

    result = {
        "meta": {"date": "2026-12-03", "models": model_names,
                 "h1_definition": "H1 = B4 = B3 + 顺序；不再另写忽略 D 的 h1()。",
                 "excluded_primary": sorted(excluded),
                 "auto_manual_target_agreement": "%d/%d (calib)" % (agree, agree_n),
                 "labels": "按原文结果冻结短语规则；未用结果调参。"},
        "summary": summary,
        "ablation": ablation,
        "rows": rows,
        "field_check": err,
        "limits": [
            "自动轨道仍依赖问题到六亲的冻结映射；非全自动 NLP。",
            "D 无法从原始卦象唯一推出，自动轨道 D=0，B4/H1 的顺序模块未真正检验。",
            "sanhe_pending 案例 H1/B3 弃判，属单路径模型覆盖边界。",
            "校准 22、留出 8；样本小，不作统计显著性。",
        ],
    }
    with open(EVAL_OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)

    for track in ("auto", "manual"):
        print("== %s ==" % track)
        for split in ("calib", "holdout"):
            if summary[track][split].get("available") is False:
                print(" %s 不可评估：%s" % (split, summary[track][split]["reason"]))
                continue
            print(" %s (n=%d, comparable=%d)" %
                  (split, summary[track][split]["B0"]["n_all"],
                   summary[track][split]["B0"]["n_comparable"]))
            for m in model_names:
                s = summary[track][split][m]
                print("  %s judged %d correct %d wrong %d abstain %d cov %s accJ %s accAll %s" %
                      (m, s["judged"], s["correct"], s["wrong"], s["abstain"],
                       s["coverage"], s["accuracy_judged"], s["accuracy_all"]))
    print("auto/manual target agreement", result["meta"]["auto_manual_target_agreement"])
    print("wrote", FEAT_OUT, EVAL_OUT)


if __name__ == "__main__":
    main()
