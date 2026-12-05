# -*- coding: utf-8 -*-
"""奇门 v2 两项改动的消融实验（2026-12-05）。

v2 相对 v1 有两项独立改动：
  R = 闰长：v1 只闰 5 日；v2 闰整组 15 日三候。
  H = 闰后接气：v2 在闰组之后的下一组强制接“被闰节气的下一节气”上元；
      v1 没有这一步，仍按普通 group_term 逻辑。

本脚本穷举 2×2：
  (R5,H0)=v1, (R15,H0), (R5,H1), (R15,H1)=v2
对《遁甲演义》29 例与 1346 芒种逐日轨迹分别复算，判断哪一项对哪些日期是决定性的。
输出：research/qimen_ablation_20261205.json
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import qimen_core as qc

OUT = os.path.join(ROOT, "research", "qimen_ablation_20261205.json")


def _trigger(js, U):
    S0, p0 = qc.group_term(js, U)
    if S0 is None or S0["name"] not in ("芒种", "大雪"):
        return None
    d0 = S0["jdn"] - U
    if (p0 == 2) or (p0 == 1 and d0 >= 8):
        return S0
    return None


def state_var(y, m, d, run_len, handoff):
    j = qc.jdn(y, m, d)
    js = qc.terms(y)
    U, gzU = qc.shang_futou_before(j)
    q = (j - U) // 5
    S, p = qc.group_term(js, U)
    rec = {"solar": [y, m, d], "jdn": j, "gz": qc.day_gz(y, m, d),
           "U": U, "U_gz": gzU, "q": q, "group_term": S["name"] if S else None, "p": p,
           "run_len": run_len, "handoff": handoff}
    if S is None:
        rec["error"] = "no_term_in_group"
        return rec
    prevS = qc.next_term_prev(js, S["jdn"])
    dS = S["jdn"] - U

    Sprev = _trigger(js, U - 15)
    if Sprev is not None and (run_len == 15 or q == 0):
        yuan = ["上", "中", "下"][q]
        dun, ju = qc.ju_of(Sprev["name"], yuan)
        rec.update({"jie": Sprev["name"], "yuan": "闰", "run_yuan": yuan,
                    "dun": dun, "ju": ju, "mode": f"置闰(闰{run_len}日)", "run": True,
                    "dS": Sprev["jdn"] - (U - 15), "run_window": [U, U + run_len]})
        return rec

    Prun = _trigger(js, U - 30)
    if Prun is not None and handoff:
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
    v1 = json.load(io.open(os.path.join(ROOT, "research", "qimen_chaijie_20261205.json"), encoding="utf-8"))
    variants = [(5, False, "v1:5日无接气"), (15, False, "15日无接气"),
                (5, True, "5日+接气"), (15, True, "v2:15日+接气")]
    results = {}
    for run_len, handoff, label in variants:
        rows = []
        for r in v1["validation"]["rows"]:
            y, m, d, leap = r["input_lunar"]
            sy, sm, sd, gz = qc.lunar_solar(y, m, d, leap)
            st = state_var(sy, sm, sd, run_len, handoff)
            exp = r["expected"]
            rows.append({"input_lunar": r["input_lunar"], "solar": [sy, sm, sd], "gz": gz,
                         "expected": exp, "got": {k: st.get(k) for k in ("jie", "yuan", "run_yuan", "dun", "ju", "mode", "error")},
                         "match": st.get("ju") == exp["ju"] and st.get("yuan") == exp["yuan"]})
        n = len(rows); nm = sum(x["match"] for x in rows)
        trace = []
        for d in range(16, 32):
            st = state_var(1346, 5, d, run_len, handoff)
            trace.append({"date": [1346, 5, d], "gz": qc.day_gz(1346, 5, d),
                          "jie": st.get("jie"), "yuan": st.get("yuan"),
                          "run_yuan": st.get("run_yuan"), "dun": st.get("dun"),
                          "ju": st.get("ju"), "mode": st.get("mode")})
        for d in range(1, 22):
            st = state_var(1346, 6, d, run_len, handoff)
            trace.append({"date": [1346, 6, d], "gz": qc.day_gz(1346, 6, d),
                          "jie": st.get("jie"), "yuan": st.get("yuan"),
                          "run_yuan": st.get("run_yuan"), "dun": st.get("dun"),
                          "ju": st.get("ju"), "mode": st.get("mode")})
        results[label] = {"n": n, "match": nm, "rate": round(nm / n, 4),
                          "mismatches": [x for x in rows if not x["match"]],
                          "trace_1346": trace}
        print(label, nm, "/", n)
        for x in rows:
            if not x["match"]:
                print("  MISS", x["input_lunar"], "exp", x["expected"], "got", x["got"])
        print("  1346 5/21-6/2:",
              [(t["date"], t["jie"], t["yuan"], t["run_yuan"], t["ju"], t["mode"]) for t in trace if t["date"] in ([1346,5,21],[1346,5,26],[1346,5,31],[1346,6,2])])
    payload = {
        "meta": {
            "date": "2026-12-05",
            "purpose": "分离 v2 的两项改动：闰长 R 与闰后接气 H；判断哪一项对 29 例与 1346 是决定性的。",
            "source": "《遁甲演义》卷一超接置闰诀及所附 29 例；1346 丙戌年芒种例。",
            "note": "29 例是原典引例拟合/复现，不是独立历史历算验证；部分节气用原文覆盖。",
        },
        "variants": results,
        "conclusion": "若 (5日+接气) 与 v2 同分，则 29 例不能区分闰长；1346 的决定因素可能是接气而非闰长。需按逐项结果下结论。",
    }
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=str)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
