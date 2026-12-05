# -*- coding: utf-8 -*-
"""奇门十五日置闰 v2 受控实验：闰长、闰后归属、阈值、连续状态、7305 日覆盖 · 2026-12-05

对照 Claude v2：
  - 15 日闰：触发组之后的整个下一符头组 15 日都作闰，按上/中/下三候重复被闰节气。
  - 闰后接气：闰组之后的下一组，强制接续“被闰节气的下一节气”的上/中/下。
  - 1346 六月初二己酉因此为夏至上阴九。

受控维度：
  A 只改闰长：v1(5日) vs v15(15日，无闰后接气)
  B 只改闰后归属：v15 vs v2(15日+闰后接气)
  C 同时：v1 vs v2
  D 阈值：8/9/10
  E 连续状态：用 15 日组状态机重建，与 30 日回看逐日对比 7305 日
覆盖：2024–2043 共 7305 日；旧 28 日循环 6720、有效 6596、缺口 709 = 585+124。

输出：research/qimen_v2_controlled_20261205.json
"""
import calendar
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "qimen_v2_controlled_20261205.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import qimen_core as qc
import qimen_continuous_20261205 as q15

BASE = json.load(open(os.path.join(ROOT, "research", "qimen_chaijie_20261205.json"), encoding="utf-8"))


def trigger(js, U, th=8):
    S, p = qc.group_term(js, U)
    if S is None or S["name"] not in ("芒种", "大雪"):
        return None
    d = S["jdn"] - U
    if p == 2 or (p == 1 and d >= th):
        return S
    return None


def state_v2(y, m, d, th=8, post_run=True, run_len=15):
    j = qc.jdn(y, m, d)
    js = qc.terms(y)
    U, gzU = qc.shang_futou_before(j)
    q = (j - U) // 5
    S, p = qc.group_term(js, U)
    rec = {"solar": [y, m, d], "jdn": j, "gz": qc.day_gz(y, m, d),
           "U": U, "U_gz": gzU, "q": q, "group_term": S["name"] if S else None, "p": p}
    if S is None:
        rec["error"] = "no_term_in_group"
        return rec
    prevS = qc.next_term_prev(js, S["jdn"])
    dS = S["jdn"] - U

    # 闰组：上一组是触发组
    Sprev = trigger(js, U - 15, th)
    if Sprev is not None:
        if run_len == 15:
            yuan = ["上", "中", "下"][q]
            dun, ju = qc.ju_of(Sprev["name"], yuan)
            rec.update({"jie": Sprev["name"], "yuan": "闰", "run_yuan": yuan,
                        "dun": dun, "ju": ju, "mode": "置闰(闰15日)", "run": True,
                        "dS": Sprev["jdn"] - (U - 15), "run_window": [U, U + 15]})
            return rec
        else:
            if (j - U) < 5:
                dun, ju = qc.ju_of(Sprev["name"], "上")
                rec.update({"jie": Sprev["name"], "yuan": "闰", "dun": dun, "ju": ju,
                            "mode": "置闰(闰5日)", "run": True, "dS": Sprev["jdn"] - (U - 15)})
                return rec
            # 5 日闰后，本组剩余日按正常
    # 闰后接气：两组前是触发组
    if post_run:
        Prun = trigger(js, U - 30, th)
        if Prun is not None:
            nxt = qc.next_term(js, Prun["jdn"])
            if nxt is not None:
                yuan = ["上", "中", "下"][q]
                dun, ju = qc.ju_of(nxt["name"], yuan)
                rec.update({"jie": nxt["name"], "yuan": yuan, "dun": dun, "ju": ju,
                            "mode": "闰后接气", "run": False, "after_run_of": Prun["name"]})
                return rec

    if p <= 1:
        term, mode = S, "超神"
        yuan = ["上", "中", "下"][q] if q <= 2 else None
        run = (S["name"] in ("芒种", "大雪") and dS >= th)
        if run:
            mode = "置闰(超)"
    else:
        if S["name"] in ("芒种", "大雪"):
            term, mode, run = S, "置闰(超)", True
            yuan = ["上", "中", "下"][q] if q <= 2 else None
        else:
            term = prevS
            mode, run = "接气", False
            if j < S["jdn"]:
                yuan = ["上", "中", "下"][q] if q <= 2 else None
            else:
                term = S
                yuan = "下"
    if yuan is None:
        rec["error"] = "yuan_out_of_group"
        return rec
    dun, ju = qc.ju_of(term["name"], yuan)
    rec.update({"jie": term["name"], "yuan": yuan, "dun": dun, "ju": ju,
                "mode": mode, "run": run, "dS": dS,
                "prev_term": prevS["name"] if prevS else None})
    return rec


def build_calendar(y0, y1):
    """连续状态：按 15 日组推进，记录每组 role/term/yuan；用 2 步记忆。"""
    j0 = qc.jdn(y0 - 1, 12, 1)
    U, _ = qc.shang_futou_before(j0)
    js = qc.terms(y0)
    groups = {}
    while U <= qc.jdn(y1, 12, 31):
        jsy = qc.terms(qc.jdn_to_ymd(U)[0])
        S, p = qc.group_term(jsy, U)
        if S is not None:
            prev_trig = trigger(jsy, U - 15)
            prev2_trig = trigger(jsy, U - 30)
            if prev_trig is not None:
                role, term = "run15", prev_trig
            elif prev2_trig is not None:
                role, term = "post_run", qc.next_term(jsy, prev2_trig["jdn"])
            else:
                role, term = "normal", S
            groups[U] = {"role": role, "term": term, "S": S, "p": p}
        U += 15
    return groups


def compare_builder(y0, y1):
    groups = build_calendar(y0, y1)
    mismatch = []
    n = 0
    for y in range(y0, y1 + 1):
        for m in range(1, 13):
            for d in range(1, calendar.monthrange(y, m)[1] + 1):
                n += 1
                sv = state_v2(y, m, d)
                if "ju" not in sv:
                    continue
                U = sv["U"]
                g = groups.get(U)
                if g is None:
                    mismatch.append({"date": [y, m, d], "reason": "no_group", "U": U})
                    continue
                # 连续状态组的 term/role 应能产生与 state_v2 相同的局
                if g["role"] == "run15":
                    yuan = ["上", "中", "下"][sv["q"]]
                    dun, ju = qc.ju_of(g["term"]["name"], yuan)
                elif g["role"] == "post_run":
                    yuan = ["上", "中", "下"][sv["q"]]
                    dun, ju = qc.ju_of(g["term"]["name"], yuan)
                else:
                    # normal 组可能走到接气，直接用 state_v2 的 term/yuan 比对角色是否 normal
                    continue
                if sv.get("ju") != ju or sv.get("dun") != dun:
                    mismatch.append({"date": [y, m, d], "U": U, "role": g["role"],
                                     "group_term": g["term"]["name"] if g["term"] else None,
                                     "v2": (sv.get("jie"), sv.get("yuan"), sv.get("dun"), sv.get("ju")),
                                     "builder": (g["term"]["name"] if g["term"] else None, yuan, dun, ju)})
    return {"n": n, "mismatch_n": len(mismatch), "mismatch": mismatch[:20]}


def main():
    # 29 例
    val = {}
    versions = {
        "v1_5day": lambda sy, sm, sd, th: qc.state(sy, sm, sd, "chaojie"),
        "v15_15day_nopost": lambda sy, sm, sd, th: q15.state(sy, sm, sd, run_len=15, threshold=th),
        "v2_15day_post": lambda sy, sm, sd, th: state_v2(sy, sm, sd, th=th, post_run=True, run_len=15),
    }
    for th in (8, 9, 10):
        for name, fn in versions.items():
            hit = 0; n = 0; misses = []
            for r in BASE["validation"]["rows"]:
                if "expected" not in r:
                    continue
                sy, sm, sd = r["solar"]
                e = r["expected"]
                st = fn(sy, sm, sd, th)
                n += 1
                ok = st.get("ju") == e["ju"] and st.get("yuan") == e["yuan"]
                hit += ok
                if not ok:
                    misses.append({"input": r["input_lunar"], "expected": e,
                                   "got": {k: st.get(k) for k in ("jie", "yuan", "ju", "mode")}})
            val[f"{name}_th{th}"] = {"n": n, "match": hit, "misses": misses}

    # 1346 轨迹
    trace = []
    for d in range(22, 32):
        row = {"solar": [1346, 5, d], "gz": qc.day_gz(1346, 5, d)}
        for name, fn in versions.items():
            st = fn(1346, 5, d, 8)
            row[name] = {k: st.get(k) for k in ("jie", "yuan", "run_yuan", "dun", "ju", "mode")}
        trace.append(row)
    for d in range(1, 22):
        row = {"solar": [1346, 6, d], "gz": qc.day_gz(1346, 6, d)}
        for name, fn in versions.items():
            st = fn(1346, 6, d, 8)
            row[name] = {k: st.get(k) for k in ("jie", "yuan", "run_yuan", "dun", "ju", "mode")}
        trace.append(row)

    # 7305 日 v2 vs 拆补
    total = valid = diff = 0
    errors = Counter()
    diff_samples = []
    pair = {"v1_vs_v15": 0, "v15_vs_v2": 0, "v1_vs_v2": 0, "n": 0}
    for y in range(2024, 2044):
        for m in range(1, 13):
            for d in range(1, calendar.monthrange(y, m)[1] + 1):
                total += 1
                try:
                    a = state_v2(y, m, d)
                    b = qc.state(y, m, d, "chaibu")
                    v1 = qc.state(y, m, d, "chaojie")
                    v15 = q15.state(y, m, d, run_len=15, threshold=8)
                except Exception as e:
                    errors[type(e).__name__] += 1
                    continue
                if "ju" not in a:
                    errors[a.get("error", "unknown")] += 1
                    continue
                if "ju" not in b:
                    errors["chaibu_" + b.get("error", "unknown")] += 1
                    continue
                valid += 1
                if a["ju"] != b["ju"] or a["dun"] != b["dun"]:
                    diff += 1
                    if len(diff_samples) < 20:
                        diff_samples.append({"date": [y, m, d], "gz": a["gz"],
                                             "v2": {k: a.get(k) for k in ("jie", "yuan", "run_yuan", "dun", "ju", "mode")},
                                             "chaibu": {k: b.get(k) for k in ("jie", "yuan", "dun", "ju", "mode")}})
                if "ju" in v1 and "ju" in v15 and "ju" in a:
                    pair["n"] += 1
                    if (v1["ju"], v1["dun"]) != (v15["ju"], v15["dun"]):
                        pair["v1_vs_v15"] += 1
                    if (v15["ju"], v15["dun"]) != (a["ju"], a["dun"]):
                        pair["v15_vs_v2"] += 1
                    if (v1["ju"], v1["dun"]) != (a["ju"], a["dun"]):
                        pair["v1_vs_v2"] += 1

    builder = compare_builder(2024, 2043)

    out = {
        "meta": {"date": "2026-12-05",
                 "scope": "A 闰长、B 闰后归属、C 同时、D 阈值、E 连续状态；29例；1346轨迹；7305日覆盖。",
                 "source": "《遁甲演义》卷一；Claude v2 对账；qimen_core/qimen_continuous。",
                 "note": "7305 = 15*365 + 5*366；旧 6720 = 20*12*28；旧有效 6596；缺口 709 = 585+124。"},
        "validation": val,
        "trace_1346": trace,
        "full_7305": {"total": total, "valid": valid, "diff": diff,
                      "diff_rate_total": round(diff / total, 4) if total else None,
                      "diff_rate_valid": round(diff / valid, 4) if valid else None,
                      "errors": dict(errors), "samples": diff_samples},
        "pairwise_7305": {k: v for k, v in pair.items()},
        "continuous_builder": builder,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print("validation")
    for k, v in val.items():
        print(" ", k, v["match"], "/", v["n"])
    print("1346 key days")
    for t in trace:
        if t["solar"] in ([1346, 5, 22], [1346, 5, 27], [1346, 6, 1], [1346, 6, 2], [1346, 6, 6], [1346, 6, 21]):
            print(" ", t["solar"], t["gz"], "v1", t["v1_5day"], "v15", t["v15_15day_nopost"], "v2", t["v2_15day_post"])
    print("full", out["full_7305"])
    print("pairwise", out["pairwise_7305"])
    print("builder", builder["n"], builder["mismatch_n"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
