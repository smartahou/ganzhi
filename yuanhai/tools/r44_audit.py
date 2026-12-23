"""R44 已见材料复算。命例和原断只在此处使用。py -3.11 -X utf8 -B -m yuanhai.tools.r44_audit [输出文件]"""
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from yuanhai.engine import calendar as cal, dayun, experimental_r43 as r43, experimental_r44 as r44
from yuanhai.tools import r43_audit, r44_calendar
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT = Path(__file__).resolve().parents[1]
READINGS = ("全边", "仅明制", "逐边分层", "整组分层", "同类透引")


def _read(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf8"))


def _fixed():
    lines = (ROOT.parent / "research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    corpus = {p["text"]: p["id"] for c in _read("data/corpus.json")["chapters"] for p in c["paragraphs"]}
    anchors = {395: "恐伤其食神", 401: "被金局来剋乙木", 458: "癸未食神", 460: "生其月中之戊土",
               608: "合辛丑之杀", 610: "又无制伏", 704: "丙火不能生", 708: "得丙丁火制之",
               712: "壬水伤其丙火", 1577: "须要戊字当头", 2851: "食神制杀逢梟",
               3009: "大运岁君逢寿星", 3105: "轻重浅深"}
    refs, charts = {}, {}
    for n, phrase in anchors.items():
        text = lines[n - 1]
        if phrase not in text or text not in corpus:
            raise ValueError("底本有变，需复核 A%d" % n)
        refs["A%d" % n] = corpus[text]
        match = re.search("【(.*?)】", text)
        if match:
            charts[n] = match[1].split("，")
    return refs, charts


def _challenge(charts):
    source = {}
    for name in ("control_evidence_r10s", "control_challenge_r10u"):
        for case in _read("kb/supplemental/" + name + ".json")["cases"]:
            source[case["id"]] = case
    pairs = {"R10S-01": ["年透干己", "月本气壬"], "R10S-04": ["时透干己", "月透干壬"],
             "R10S-06": ["月透干丙", "时透干辛"], "R10S-07": ["年透干庚", "时透干甲"],
             "R10U-01": ["时中气庚", "日本气乙"]}
    neg = r44.inspect(charts[610])["制杀接入"]
    hits = Counter()
    rows = []
    for cid, pair in pairs.items():
        c = source[cid]
        v = r44.inspect(c["pillars"])["制杀接入"]
        match = {k: pair in v[k] for k in READINGS}
        hits.update(match)
        rows.append({"例": cid, "锚": c["anchor"], "指定路径": pair, "保留": match,
                     "明印可克此源": any(e["制杀"] == pair for e in v["组内枭印压力"]),
                     "另有合杀": bool(v["合杀另路"])})
    return {"固定A610": neg, "固定A608合杀": r44.inspect(charts[608])["制杀接入"]["合杀另路"],
            "评注五例": rows, "评注路径保留数": dict(hits),
            "若接入即算已制则与A610冲突": {k: bool(neg[k]) for k in READINGS},
            "限制": "已见评注，未逐本核影印。保留指定路径不证明已制。A610 只否定有边必制的充分读法。"}


def _food(charts):
    p = charts[460]
    stages = [(None, None)] + [(d, None) for d in dayun.dayun_sequence(p[1], True, 6)] + [("癸亥", "壬辰")]
    replay = []
    for d, y in stages:
        v = r44.inspect(p, d, y)
        paths = [r for r in v["载体路径"] if r["明干"]]
        witnesses = {r["来源"]: t["资格"] for r in paths for t in r["生财"] if t["目标"] == "月余气戊"}
        replay.append({"运": d, "年": y, "指向月余气戊": witnesses,
                       "明干": v["容量对照"]["明干"], "透本全断最小容量": v["容量对照"]["明干及本气"]["全断所需最小统一容量"]})
    checks = {}
    for n in (401, 458, 712):
        v = r44.inspect(charts[n])
        checks["A%d" % n] = {"明食受压": {r["来源"]: r["受制于"] for r in v["载体路径"]
                                      if r["明干"] and r["十神"] == "食神"},
                             "容量对照": v["容量对照"]}
    return {"A460阶段": replay, "固定A对照": checks,
            "限制": "年戊引出月戊为候选，时余气戊也会入选，无法唯一定位。原文未明示丁单独失效。"}


def _panel():
    charts = [r["四柱"] for r in _read("docs/r24_results.json")["窗口"]]
    if len({tuple(p) for p in charts}) != len(charts) or not all(map(calendar_consistent, charts)):
        raise ValueError("复查 R24 盘库")
    scans = {"原局": Counter(), "顺逆各十二运": Counter()}
    witness = {}
    for p in charts:
        stages = [None] + [gz for f in (True, False) for gz in dayun.dayun_sequence(p[1], f, 12)]
        for d in stages:
            v = r44.inspect(p, d)
            counts = scans["顺逆各十二运" if d else "原局"]
            counts["总数"] += 1
            k = v["制杀接入"]
            counts.update({"制杀有路径_" + name: bool(k[name]) for name in READINGS})
            counts["整组和同类透引保留路径不同"] += k["整组分层"] != k["同类透引"]
            counts["整组和同类透引有无不同"] += bool(k["整组分层"]) != bool(k["同类透引"])
            counts["逐边有而整组无"] += bool(k["逐边分层"] and not k["整组分层"])
            counts["整组有且所有制神均受明印压力"] += bool(
                k["整组分层"] and len(k["整组分层"]) == len(k["组内枭印压力"]))
            if d:
                timing, = v["岁运次序"]
                for key in ("原枭逢食", "原枭逢食扩展", "旧食新透枭", "旧枭新透食"):
                    counts[key] += timing[key]
                no_wealth = "生财" not in v["可见目标用途"]
                if timing["原枭逢食"] and no_wealth:
                    counts["原枭逢食且无显财或同干透财"] += 1
                    if timing["旧枭新透食"] and not witness:
                        witness = {"四柱": p, "合成运": d, "次序": timing}
            for scope, w in v["容量对照"].items():
                if w["食"] and w["枭"] and "生财" in v["可见目标用途"]:
                    counts[scope + "_食枭财同见"] += 1
                    counts[scope + "_单源留路而不限容量可全断"] += (
                        w["单印单源余源下界"] > 0 and w["不限制容量余源下界"] == 0)
                    counts[scope + "_必救读法清空枭"] += w["一财必救一枭后枭余数"] == 0
                counts[scope + "_两职只在兼用时可保留"] += bool(
                    w["一源兼职可兼顾两职"] and not w["一源一职可兼顾两职"])
    return {**{name: dict(counter) for name, counter in scans.items()}, "逆序见证": witness}


def _births(p):
    # 六例均为非子时，以对应时支的中点复核，年初补扫至下一年立春。
    hour = cal.ZHI.index(p[3][1]) * 2
    for year in range(850, 1620):
        if cal.year_ganzhi_of_astro_year(year) != p[0]:
            continue
        for jdn in range(cal.jdn_from_gregorian(year, 2, 1), cal.jdn_from_gregorian(year + 1, 2, 8)):
            if cal.day_ganzhi_by_jdn(jdn) != p[2]:
                continue
            birth = cal.greg_from_jdn(jdn)
            ctx = cal.pillars_from_datetime(*birth, hour)
            if [ctx[k + "_gz"] for k in ("year", "month", "day", "hour")] == p:
                yield birth, hour, ctx


def _window_audit():
    _, cases = r43_audit._sources()
    observed = []
    for line, (d, target) in r43_audit.PAIRS.items():
        _, p = cases[line]
        if not calendar_consistent(p):
            continue
        world, = [w for w in dayun.implied_world(*p[:2], [d]).values() if w["全部命中"]]
        gender = "M" if world["性别"] == "男" else "F"
        # 筛选整轮干支后才对齐假设历日，再对照文本年。
        picked = {r["流年"] for r in r43.screen_years(p, d, dayun.JIAZI) if r["筛年依据"]}
        windows = []
        for birth, hour, ctx in _births(p):
            step, = [s for s in dayun.dayun_full(ctx, *birth, hour, 0, gender, 12)["steps"]
                     if s["ganzhi"] == d]
            parts = r44.intersecting_years(ctx["jd_birth"], step)
            if abs(sum(r["交集天数"] for r in parts) - 3652.422) > 1e-6:
                raise ValueError("运期分割不完整")
            windows.append({"假设生日": date(*birth).isoformat(), "相交流年数": len(parts),
                            "文本年同干候选": [r["流年"] for r in parts if r["流年"] in picked
                                       and r["流年"][0] == target[0]],
                            "候选天数": {r["流年"]: round(r["交集天数"], 3)
                                       for r in parts if r["流年"] in picked},
                            "含原文年": any(r["流年"] == target for r in parts)})
        observed.append({"行": line, "运": d, "原文年": target, "可行生日数": len(windows),
                         "含原文年数": sum(r["含原文年"] for r in windows), "窗口": windows})
    return observed


def run():
    refs, charts = _fixed()
    timing = r44_calendar.run()
    return {"原文": refs, "食伤生财": _food(charts), "制杀接入": _challenge(charts), "盘库": _panel(),
            "A460时序": timing, "按实际交运切年": _window_audit() if timing["available"] else None,
            "边界": "全部已见。模拟运和生日仅作结构与历法敏感性检验，独立留出0。历日按850至1619年干支年，取时支中点，A460另做寅时敏感性复核。"}


if __name__ == "__main__":
    payload = json.dumps(run(), ensure_ascii=False, indent=1) + "\n"
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_bytes(payload.encode("utf8"))
    else:
        print(payload)
