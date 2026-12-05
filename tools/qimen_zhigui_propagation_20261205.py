# -*- coding: utf-8 -*-
"""《奇门旨归》25 课：值符/值使层与定局传播复核（独立于 QZG 主表） · 2026-12-05

读取 Claude 版 qimen_zhigui_cases_20261205.json（25 条，含 stated/recalc/chaojie/chaibu/v2），
重新做：
  - 从 yong 文本抽取“值符泊X/值使泊Y/符使同泊X/同聚X/地值符”；
  - 以作者所载局起转盘，比较天盘值符 Sg、地盘值符 H、值使 Pf；
  - 从 yong 文本抽取“A加B”格，检查转盘天地盘干是否命中；
  - 9 条作者局 vs 超接局不同者，比较值符/值使/八门传播。
输出：research/qimen_zhigui_propagation_20261205.json
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QZG = os.path.join(ROOT, "research", "qimen_zhigui_cases_20261205.json")
OUT = os.path.join(ROOT, "research", "qimen_zhigui_propagation_20261205.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

from qimen_continuous_20261205 import plate  # noqa: E402

PAL = {"坎": 1, "坤": 2, "震": 3, "巽": 4, "中": 5, "乾": 6, "兑": 7, "艮": 8, "离": 9}
STEMS = "甲乙丙丁戊己庚辛壬癸"
RE_PAL = "坎坤震巽中乾兑艮离"


def parse_yong(s):
    zf = zs = None
    m = re.search("符使同泊([" + RE_PAL + "])", s)
    if m:
        zf = zs = m.group(1)
    m = re.search("符使同伏([" + RE_PAL + "])", s)
    if m:
        zf = zs = m.group(1)
    m = re.search("同聚([" + RE_PAL + "])", s)
    if m and zf is None:
        zf = zs = m.group(1)
    m = re.search("值符[^；;]*?泊([" + RE_PAL + "])", s)
    if m:
        zf = m.group(1)
    m = re.search("值使[^；;]*?泊([" + RE_PAL + "])", s)
    if m:
        zs = m.group(1)
    m = re.search("值符在([" + RE_PAL + "])", s)
    if m:
        zf = m.group(1)
    m = re.search("地值符[^；;]*?泊([" + RE_PAL + "])", s)
    di = m.group(1) if m else None
    layer = "地" if ("地值符" in s and "天值符" not in s) else "天"
    if "地值符" in s and "天值符" in s:
        # 如 QZG-04：天值符...地值符；取第一个“天值符”
        m2 = re.search("天值符[^；;]*?泊([" + RE_PAL + "])", s)
        if m2:
            zf = m2.group(1)
        layer = "天"
    pairs = re.findall("([" + STEMS + "])加([" + STEMS + "])", s)
    return zf, zs, di, layer, pairs


def tianpan(dun, ju, hgz):
    p = plate(dun, ju, hgz)
    inv = {pal: g for g, pal in p["pos"].items()}
    H = p["H"] if p["H"] != 5 else 2
    Sg = p["Sg"] if p["Sg"] != 5 else 2
    from qimen_continuous_20261205 import RING, RIDX
    out = {}
    for pal in RING:
        home = RING[(RIDX[H] + RIDX[pal] - RIDX[Sg]) % 8]
        out[pal] = inv.get(home)
    return p, out


def main():
    d = json.load(open(QZG, encoding="utf-8"))
    rows = d["cases"]
    out_rows = []
    for r in rows:
        st = r["stated"]; rc = r["recalc"]
        zf, zs, di, layer, pairs = parse_yong(r.get("yongshen", ""))
        # 手工层校正：QZG-14 的“值符同伤门泊兑”是地盘值符；QZG-19“符使同伏坤”
        if r["id"] == "QZG-14":
            zf, layer = "兑", "地"
        if r["id"] == "QZG-19":
            zf = zs = "坤"
        if r["id"] == "QZG-04":
            zs, di = None, "中"
        p, tp = tianpan(st["dun"], st["ju"], rc["hour_gz"])
        dp = {pal: g for g, pal in p["pos"].items()}
        zf_pal = PAL.get(zf) if zf else None
        zs_pal = PAL.get(zs) if zs else None
        di_pal = PAL.get(di) if di else None
        pair_hits = {}
        for a, b in pairs:
            hits = [pal for pal in tp if tp.get(pal) == a and dp.get(pal) == b]
            pair_hits[f"{a}+{b}"] = hits
        out_rows.append({
            "id": r["id"], "stated": st, "hour_gz": rc["hour_gz"],
            "yong": r.get("yongshen", ""), "parsed": {"zf": zf, "zs": zs, "di_zf": di,
                                                  "zf_layer": layer, "pairs": pairs},
            "plate": {"H": p["H"], "Sg": p["Sg"], "Pf": p["Pf"], "zs_door": p["zs_door"],
                      "doors": p["doors"], "tianpan": tp, "dipan": dp},
            "zf_tian_match": (layer == "天" and zf_pal is not None and p["Sg"] == zf_pal),
            "zf_di_match": (layer == "地" and zf_pal is not None and p["H"] == zf_pal),
            "di_zf_match": (di_pal is not None and p["H"] == di_pal),
            "zs_match": (zs_pal is not None and p["Pf"] == zs_pal),
            "pair_hits": pair_hits,
            "ju_match_chaojie": r.get("ju_match_chaojie"),
            "ju_match_chaibu": r.get("ju_match_chaibu"),
            "ju_match_v2": r.get("ju_match_v2"),
        })

    # 传播：作者局 vs 超接局（9 条）
    prop = []
    for r in rows:
        if r.get("ju_match_chaojie"):
            continue
        st = r["stated"]; ch = r["chaojie"]; hgz = r["recalc"]["hour_gz"]
        if "dun" not in ch:
            continue
        ps, _ = tianpan(st["dun"], st["ju"], hgz)
        pc, _ = tianpan(ch["dun"], ch["ju"], hgz)
        door_diff = sum(1 for pal in ps["doors"] if ps["doors"][pal] != pc["doors"].get(pal))
        prop.append({"id": r["id"], "stated": st,
                     "chaojie": {k: ch.get(k) for k in ("dun", "ju", "jie", "mode")},
                     "stated_plate": {"H": ps["H"], "Sg": ps["Sg"], "Pf": ps["Pf"], "zs_door": ps["zs_door"]},
                     "chaojie_plate": {"H": pc["H"], "Sg": pc["Sg"], "Pf": pc["Pf"], "zs_door": pc["zs_door"]},
                     "zf_changed": (ps["H"], ps["Sg"]) != (pc["H"], pc["Sg"]),
                     "zs_changed": (ps["Pf"], ps["zs_door"]) != (pc["Pf"], pc["zs_door"]),
                     "door_diff_n": door_diff})

    summary = {
        "n": len(out_rows),
        "zf_tian_match": sum(1 for x in out_rows if x["zf_tian_match"]),
        "zf_tian_n": sum(1 for x in out_rows if x["parsed"]["zf_layer"] == "天" and x["parsed"]["zf"]),
        "zf_di_match": sum(1 for x in out_rows if x["zf_di_match"]),
        "zf_di_n": sum(1 for x in out_rows if x["parsed"]["zf_layer"] == "地"),
        "di_zf_match": sum(1 for x in out_rows if x["di_zf_match"]),
        "zs_match": sum(1 for x in out_rows if x["zs_match"]),
        "zs_n": sum(1 for x in out_rows if x["parsed"]["zs"]),
        "pair_total": sum(len(x["pair_hits"]) for x in out_rows),
        "pair_present": sum(1 for x in out_rows for v in x["pair_hits"].values() if v),
        "prop_n": len(prop),
        "prop_zf_changed": sum(1 for x in prop if x["zf_changed"]),
        "prop_zs_changed": sum(1 for x in prop if x["zs_changed"]),
        "prop_door_changed": sum(1 for x in prop if x["door_diff_n"] > 0),
        "prop_door_invariant": [x["id"] for x in prop if x["door_diff_n"] == 0],
    }
    out = {"meta": {"date": "2026-12-05",
                    "source": "《奇门旨归》卷三十八 25 课；Claude QZG 主表；转盘复核。",
                    "scope": "值符/值使层、格命中、作者局 vs 超接局传播。",
                    "warning": "本书为飞盘；转盘只复现值符/值使层，不完整复现飞盘天盘干。"},
           "summary": summary, "rows": out_rows, "propagation": prop}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
