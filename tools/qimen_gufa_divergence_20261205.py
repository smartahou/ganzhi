# -*- coding: utf-8 -*-
"""奇门古法 vs 李氏拆补：阈值口径与 2000–2030 分叉集 · 2026-12-05

古法（宝鉴）：
  符头=甲子/己卯/甲午/己酉；超不过十，接不过五；符头先到七日→芒种/大雪后置闰。
李氏拆补：
  以节气为准，先用立春下元残局，后上/中/下，补局补足；起超不可过九日，过九日置闰。

本脚本把“超上限/接上限/置闰阈/闰长”参数化，比较：
  - 古法 10/5/7
  - 李氏 9/5/9（或 10）
  - 当前 9/4/8（前一轮简化）
并给 2000–2030 古法 vs 李氏拆补的分叉日集 Q-DJ1，及 Q-DJ2（gap>7 必闰）计数。

输出：research/qimen_gufa_divergence_20261205.json
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "qimen_gufa_divergence_20261205.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import qimen_continuous_20261205 as QC


def state_variant(y, m, d, chao_max=10, jie_max=5, run_thresh=7, run_len=5):
    """古法/李氏变体：超上限 chao_max，接上限 jie_max，置闰阈 run_thresh。"""
    j = QC.jdn(y, m, d)
    js = QC.terms(y)
    U, gzU = QC.shang_futou_before(j)
    q = (j - U) // 5
    S, p = QC.group_term(js, U)
    if S is None:
        return {"error": "no_term"}
    prevS = None
    for r in js:
        if r["jdn"] < S["jdn"]:
            prevS = r
        else:
            break
    dS = S["jdn"] - U

    # 闰回看
    Uprev = U - 15
    Sprev, pprev = QC.group_term(js, Uprev)
    if Sprev is not None and Sprev["name"] in ("芒种", "大雪"):
        dprev = Sprev["jdn"] - Uprev
        runprev = (pprev == 2) or (pprev == 1 and dprev > run_thresh)
        if runprev and (j - U) < run_len and j < S["jdn"]:
            yuan = "闰" if run_len == 5 else ["上", "中", "下"][(j - U) // 5]
            dun, ju = QC.ju_of(Sprev["name"], yuan if run_len == 5 else yuan)
            return {"jie": Sprev["name"], "yuan": "闰" if run_len == 5 else yuan,
                    "dun": dun, "ju": ju, "mode": "置闰(闰)", "dS": dprev}

    # 主判定
    if p <= 1:
        if dS <= chao_max:
            term = S
            run = (S["name"] in ("芒种", "大雪") and dS > run_thresh)
            mode = "置闰(超)" if run else "超神"
            yuan = ["上", "中", "下"][q] if q <= 2 else None
        else:
            # 超过上限：不超，改接（以 S 为下残局/下一组上元）
            term, mode, run = S, "超限改接", False
            yuan = "下" if j < S["jdn"] else None
            if yuan is None:
                return {"error": "over_chao_no_yuan", "dS": dS}
    else:
        if S["name"] in ("芒种", "大雪") and dS > run_thresh:
            term, mode, run = S, "置闰(超)", True
            yuan = ["上", "中", "下"][q] if q <= 2 else None
        elif S["jdn"] - U <= jie_max:
            # 接：S 起下残局
            term, mode, run = S, "接气", False
            yuan = "下"
        else:
            term = prevS
            mode, run = "接气", False
            yuan = ["上", "中", "下"][q] if q <= 2 else None
            if j >= S["jdn"]:
                term = S; yuan = "下"
    if yuan is None:
        return {"error": "no_yuan", "dS": dS}
    dun, ju = QC.ju_of(term["name"], yuan)
    return {"jie": term["name"], "yuan": yuan, "dun": dun, "ju": ju,
            "mode": mode, "dS": dS}


def main():
    base = json.load(open(os.path.join(ROOT, "research", "qimen_chaijie_20261205.json"), encoding="utf-8"))
    rows = base["validation"]["rows"]
    variants = {
        "gufa_10_5_7": dict(chao_max=10, jie_max=5, run_thresh=7),
        "li_9_5_9": dict(chao_max=9, jie_max=5, run_thresh=9),
        "li_10_5_9": dict(chao_max=10, jie_max=5, run_thresh=9),
        "current_9_4_8": dict(chao_max=9, jie_max=4, run_thresh=8),
    }
    val = {}
    for name, v in variants.items():
        n = 0; hit = 0; miss = []
        for r in rows:
            if "expected" not in r:
                continue
            sy, sm, sd = r["solar"]
            e = r["expected"]
            s = state_variant(sy, sm, sd, **v)
            n += 1
            ok = (s.get("ju") == e["ju"] and s.get("yuan") == e["yuan"])
            hit += ok
            if not ok:
                miss.append({"input": r["input_lunar"], "expected": e,
                             "got": {k: s.get(k) for k in ("jie", "yuan", "ju", "mode", "dS")}})
        val[name] = {"n": n, "match": hit, "miss": miss}

    # 2000–2030 古法 vs 李氏拆补
    div = []
    qdj2 = {"n": 0, "run": 0, "not_run": []}
    for y in range(2000, 2031):
        for m in range(1, 13):
            for d in range(1, 29):
                try:
                    g = state_variant(y, m, d, **variants["gufa_10_5_7"])
                    l = QC.state(y, m, d, method="chaibu")
                except Exception:
                    continue
                if "ju" not in g or "ju" not in l:
                    continue
                if g["ju"] != l["ju"] or g["dun"] != l["dun"]:
                    div.append({"date": [y, m, d], "gz": QC.day_gz(y, m, d),
                                "gufa": {k: g.get(k) for k in ("jie", "yuan", "ju", "dun", "mode", "dS")},
                                "libu": {k: l.get(k) for k in ("jie", "yuan", "ju", "dun", "mode")}})
                # Q-DJ2: 只计“超神/置闰超”的芒种/大雪且 dS>7；接气日的 jie 是上一节气，dS 属于下一节气，不能混计
                if (g.get("jie") in ("芒种", "大雪") and g.get("dS", 0) > 7
                        and g.get("mode") in ("超神", "置闰(超)")):
                    qdj2["n"] += 1
                    if g.get("mode") in ("置闰(超)", "置闰(闰)"):
                        qdj2["run"] += 1
                    else:
                        qdj2["not_run"].append({"date": [y, m, d], "jie": g.get("jie"),
                                                "dS": g.get("dS"), "mode": g.get("mode")})
    out = {"meta": {"date": "2026-12-05",
                    "source": "《御定奇门宝鉴》古法；李氏拆补；《遁甲演义》29例。",
                    "scope": "阈值口径 10/5/7、9/5/9、10/5/9、9/4/8；2000–2030 分叉；Q-DJ2。",
                    "warning": "古法/李氏的原文阈值有读法差异；29例为规则复现，不是独立历算。"},
           "variants": variants, "validation": val,
           "divergence_2000_2030": {"n": len(div), "sample": div[:60]},
           "qdj2": qdj2}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print("validation", {k: (v["match"], v["n"]) for k, v in val.items()})
    print("divergence", len(div))
    print("qdj2", {k: v for k, v in qdj2.items() if k != "not_run"}, "not_run", len(qdj2["not_run"]))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
