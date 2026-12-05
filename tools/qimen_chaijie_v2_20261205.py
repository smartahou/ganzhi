# -*- coding: utf-8 -*-
"""奇门超接置闰 v2：完整十五日三候置闰（2026-12-05）

与 v1 的唯一差别：
- v1 只把“下一符头组的前 5 日”当闰（重复上局）；
- v2 按《遁甲演义》“凡闰奇三候一终，即为接气”与丙戌年例（五月十六甲午至五月小尽/六月初一，
  共十五日；六月初二己酉方作夏至上局），把置闰后的整个下一符头组 15 日都作闰，
  并按 上/中/下 三候依次重复被闰节气（芒种/大雪）的三元。

不修改 v1 的冻结结果；本脚本另写 research/qimen_chaijie_v2_20261205.json。
"""
import io
import json
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import qimen_core as qc

OUT = os.path.join(ROOT, "research", "qimen_chaijie_v2_20261205.json")


def _run_trigger(js, U0):
    """若符头组 U0 是芒种/大雪置闰的触发组，返回该节气记录；否则 None。"""
    S0, p0 = qc.group_term(js, U0)
    if S0 is None or S0["name"] not in ("芒种", "大雪"):
        return None
    d0 = S0["jdn"] - U0
    if (p0 == 2) or (p0 == 1 and d0 >= 8):
        return S0
    return None


def state_v2(y, m, d):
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

    # 本组是否为上一组芒种/大雪置闰后的闰组：整组 15 日，三候依次上/中/下
    Sprev = _run_trigger(js, U - 15)
    if Sprev is not None:
        yuan = ["上", "中", "下"][q]
        dun, ju = qc.ju_of(Sprev["name"], yuan)
        rec.update({"jie": Sprev["name"], "yuan": "闰", "run_yuan": yuan,
                    "dun": dun, "ju": ju, "mode": "置闰(闰15日)", "run": True,
                    "dS": Sprev["jdn"] - (U - 15), "run_window": [U, U + 15]})
        return rec

    # 闰组结束后的下一组：接续被闰节气的下一节气，起上/中/下三候
    Prun = _run_trigger(js, U - 30)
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
        run = (S["name"] in ("芒种", "大雪") and dS >= 8)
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


def main():
    # 29 例原典定局引例（读 v1 冻结 JSON，不改其数据）
    v1 = json.load(io.open(os.path.join(ROOT, "research", "qimen_chaijie_20261205.json"), encoding="utf-8"))
    rows = []
    for r in v1["validation"]["rows"]:
        y, m, d, leap = r["input_lunar"]
        sy, sm, sd, gz = qc.lunar_solar(y, m, d, leap)
        st = state_v2(sy, sm, sd)
        exp = r["expected"]
        rows.append({"input_lunar": r["input_lunar"], "solar": [sy, sm, sd], "gz": gz,
                     "expected": exp, "note": r["note"], "v2": st,
                     "match": st.get("ju") == exp["ju"] and st.get("yuan") == exp["yuan"]})
    n = len(rows); nm = sum(x["match"] for x in rows)
    mism = [x for x in rows if not x["match"]]

    # 1346 芒种置闰：逐日轨迹（五月初一至六月初二后）
    trace = []
    for d in range(22, 32):
        st = state_v2(1346, 5, d)
        trace.append({"solar": [1346, 5, d], "gz": qc.day_gz(1346, 5, d), "jie": st.get("jie"),
                      "yuan": st.get("yuan"), "dun": st.get("dun"), "ju": st.get("ju"),
                      "mode": st.get("mode"), "run_yuan": st.get("run_yuan")})
    for d in range(1, 22):
        st = state_v2(1346, 6, d)
        trace.append({"solar": [1346, 6, d], "gz": qc.day_gz(1346, 6, d), "jie": st.get("jie"),
                      "yuan": st.get("yuan"), "dun": st.get("dun"), "ju": st.get("ju"),
                      "mode": st.get("mode"), "run_yuan": st.get("run_yuan")})

    # 2024-2043 v2 vs 拆补
    diff = Counter(); by_mode = defaultdict(lambda: [0, 0]); samples = []
    for y in range(2024, 2044):
        for m in range(1, 13):
            for d in range(1, 29):
                try:
                    a = state_v2(y, m, d); b = qc.state(y, m, d, "chaibu")
                except Exception:
                    continue
                if "ju" not in a or "ju" not in b:
                    continue
                same = (a["dun"] == b["dun"] and a["ju"] == b["ju"])
                diff[(a["dun"] == b["dun"], (a["ju"] - b["ju"]) % 9)] += 1
                by_mode[a["mode"]][1] += 1
                if not same:
                    by_mode[a["mode"]][0] += 1
                    if len(samples) < 8:
                        samples.append({"date": [y, m, d], "gz": a["gz"],
                                        "v2": {k: a.get(k) for k in ("jie", "yuan", "run_yuan", "dun", "ju", "mode")},
                                        "chaibu": {k: b.get(k) for k in ("jie", "yuan", "dun", "ju", "mode")}})
    cells = sum(diff.values()); different = sum(v for (same, dd), v in diff.items() if not same or dd != 0)
    payload = {
        "meta": {
            "date": "2026-12-05",
            "source": "《遁甲演义》卷一《超神接气置闰诀》及所附超接引例；v2 采用完整十五日三候置闰。",
            "difference_from_v1": "v1 仅闰下一符头组前5日并重复上局；v2 闰整组15日并按上/中/下三候重复被闰节气三元。",
            "key_text": "“凡闰奇三候一终，即为接气”；丙戌年五月十六甲午作芒种闰奇，五月小尽，六月初二己酉方作夏至上局。",
        },
        "validation": {"n": n, "match": nm, "rate": round(nm / n, 4) if n else None,
                       "mismatches": mism, "rows": rows},
        "case_1346_trace": trace,
        "diff_2024_2043_vs_chaibu": {
            "cells": cells, "different": different,
            "rate": round(different / cells, 4) if cells else None,
            "by_delta": [{"same_dun": k[0], "delta_mod9": k[1], "n": v} for k, v in sorted(diff.items())],
            "by_mode": [{"mode": k, "n": v[1], "diff": v[0], "rate": round(v[0] / v[1], 3)} for k, v in sorted(by_mode.items())],
            "samples": samples,
        },
    }
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=str)
    print("v2 validation", nm, "/", n)
    if mism:
        for x in mism:
            print("MISS", x["input_lunar"], x["expected"], x["v2"])
    print("1346 trace:")
    for t in trace:
        print(t["solar"], t["gz"], t["jie"], t["yuan"], t["run_yuan"], t["dun"], t["ju"], t["mode"])
    print("diff 2024-2043", different, "/", cells, round(different / cells, 4))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
