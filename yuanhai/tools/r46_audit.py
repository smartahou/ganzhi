"""R46 局名、增量与制杀。python -B -m yuanhai.tools.r46_audit [输出文件]"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

from yuanhai.engine import dayun, experimental_r45 as prior, experimental_r46 as model
from yuanhai.tools import r44_audit, r45_match, r46_count, r46_kin, r46_scope, r46_wood_dates, r46_zhu
from yuanhai.tools.r9_external_strength import calendar_consistent
from yuanhai.tools import r46_position

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("无冲全局", "三支齐", "两支含中神", "两支有中神或同气透", "任两支")


def _tests(item):
    two = len(item["缺支"]) <= 1
    return {"无冲全局": item["无冲全局"], "三支齐": item["三支齐"],
            "两支有中神或同气透": item["两支有中神或同气透"],
        "两支含中神": two and item["中神在局"], "任两支": two}


def _sources():
    lines = (ROOT.parent / "research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    ids = {p["text"]: p["id"] for c in r44_audit._read("data/corpus.json")["chapters"]
           for p in c["paragraphs"]}
    refs = {150: "大运看支", 160: "行丙丁巳午运", 399: "丑巳合起金局", 401: "巳酉丑合局",
            452: "巳酉丑金局", 543: "制伏得位", 547: "制伏有二三", 557: "谓之大运",
            610: "见火局", 615: "须行木运", 624: "时上亦是死官", 665: "寅午戌火局",
            710: "引出亥卯未木局", 758: "亥卯未合起阳刃"}
    anchors, charts = {}, {}
    for line, phrase in refs.items():
        text = lines[line-1]
        if phrase not in text or text not in ids:
            raise ValueError("复核 A%d" % line)
        key = "A%d" % line
        anchors[key] = [ids[text], phrase]
        match = re.search("【(.*?)】", text)
        if match:
            charts[key] = match[1].split("，")
    for file in ("control_evidence_r10s", "effect_challenge_r11u"):
        for case in r44_audit._read("kb/supplemental/" + file + ".json")["cases"]:
            if case["id"] in ("R10S-01", "R10S-02", "R11U-05"):
                charts[case["id"]] = case["pillars"]
    return anchors, charts


def _claims(charts):
    tests = {"A399": ("金", None), "A401": ("金", None), "A452": ("金", None),
             "A610": ("火", None), "A665": ("火", None), "A710": ("木", "乙巳"), "A758": ("木", "辛亥"),
             "R10S-01": ("木", None), "R10S-02": ("金", "丁丑"), "R11U-05": ("火", None)}
    rows = []
    totals = {k: Counter() for k in ("固定A", "评注")}
    for key, (elem, d) in tests.items():
        p = charts[key]
        if not calendar_consistent(p) or (d and not any(world["全部命中"] for world in
                                                        dayun.implied_world(*p[:2], [d]).values())):
            raise ValueError(key)
        source = "固定A" if key.startswith("A") else "评注"
        value = model.assess(p, d)
        item = value["三合"][elem]
        flags = _tests(item)
        totals[source].update(flags)
        rows.append({"标识": key, "四柱": p, "运": d, "原文取局": elem,
                     "局": item, "变化": value["阶段"], "保留": flags})
    return {"逐例": rows, "保留数": totals,
            "限制": "取局只评价点名该五行局的能力。A401 所述丑在四柱中缺失，单列文字疑点。"
                  "A710选运中引局，A758选运中合刃。没有否定样本，保留多不能证明实际成局。"}


def _panel():
    ps = [v["四柱"] for v in r44_audit._read("docs/r24_results.json")["窗口"]]
    if len(set(map(tuple, ps))) != len(ps) or not all(map(calendar_consistent, ps)):
        raise ValueError("复核R24")
    sums = {k: Counter() for k in ("原局", "顺逆十二运")}
    repeated, witnesses, transition = Counter(), {}, Counter()
    for p in ps:
        for d in [None] + [g for f in (True, False) for g in dayun.dayun_sequence(p[1], f, 12)]:
            v = model.assess(p, d)
            c = sums["顺逆十二运" if d else "原局"]
            c["阶段"] += 1
            for k in NAMES:
                c[k] += sum(_tests(item)[k] for item in v["三合"].values())
            links = v["制杀接入"]
            old = prior.assess(p, d)
            if sorted(links["透引"]) != old["分层"][-1]["同类透引"]["制源"]:
                raise ValueError("与 R45 的同类透引基线不一致")
            for k in ("透引", "透引或无冲齐支", "透引或齐支", "透引或二支"):
                c[k] += int(bool(links[k]))
            if not d:
                continue
            phase = v["阶段"][0]
            transition.update(phase["变化"])
            transition["官杀局补齐同时运干食伤"] += int(phase["运干食伤与官杀局同来"])
            tags = [k for k, x in v["再制计数"].items() if x["一杀二三制再制候选"]]
            for k in prior.READINGS:
                if old["变化"][k][0]["按源再制候选"]:
                    tags.append(k)
            repeated["、".join(tags) or "均未入选"] += 1
            if len(tags) and (("明干" in tags) != ("透本按柱" in tags)):
                witnesses.setdefault(tags[0], {"四柱": p, "大运": d, "计数": v["再制计数"]})
    return {"局名数和制杀阶段数": sums, "换入": transition, "再制分区": repeated,
            "计数分歧": witnesses, "限制": "每阶段可有多种局，故局名按阶段乘四种五行计。接入按阶段计。"
                                    "两种新计数与 R45 两读同时保留。混合口径各自检验一杀、原制数和入运增量。"}


def _comparison(water, zhu):
    v = water["最严组最长交集"]
    p, d, y = v["四柱"], v["大运"]["ganzhi"], v["流年"]
    chart = zhu["四柱"]
    old = r45_match._witness()
    same = {}
    for k in ("A", "B加运"):
        dx = None if k == "A" else old["B假设女顺排第二运"]["ganzhi"]
        same[k] = model.assess(old[k]["四柱"], dx)["再制计数"]
    years = []
    for luck, year in (("戊寅", "乙卯"), ("戊寅", "壬戌"), ("丁丑", "壬戌")):
        review = model.assess(chart, luck, year)
        years.append({"运": luck, "年": year, "阶段": review["阶段"], "金局": review["三合"]["金"],
                      "接入": review["制杀接入"]})
    return {"历日木局": [{"运": x, "年": j, "接入": model.assess(p, x, j)["制杀接入"]}
                         for x, j in ((None, None), (d, None), (None, y), (d, y))],
            "朱例交运前后": years, "R45同日例再计数": same}


def run():
    anchors, charts = _sources()
    zhu, water = r46_zhu.run(), r46_wood_dates.run()
    return {"固定A": anchors, "干支计数": r46_count.run(), "局名": _claims(charts),
            "条件例": r46_scope.run(), "木局历日": water, "甲日合杀": r46_kin.run(), "朱例": zhu,
            "交叉对照": _comparison(water, zhu), "盘库": _panel(), "得位对照": r46_position.run(),
            "重验R45": r46_position.matched(),
            "独立新增命例": 0, "边界": "已见评注补前段，合成四柱独立于史实。严格主判与历史冻结样本未改。"}


if __name__ == "__main__":
    content = json.dumps(run(), ensure_ascii=False, indent=1) + "\n"
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_bytes(content.encode("utf8"))
    else:
        print(content)
