"""复算 R45。python -B -m yuanhai.tools.r45_audit [输出文件]"""
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from yuanhai.engine import dayun, experimental_r44 as r44, experimental_r45 as r45
from yuanhai.tools import r13f_audit, r44_audit, r45_calendar, r45_match, r45_worlds
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT = Path(__file__).resolve().parents[1]
NARROW, OPEN = r45.READINGS


def _evidence():
    lines = (ROOT.parent / "research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    corpus = {p["text"]: p["id"] for ch in r44_audit._read("data/corpus.json")["chapters"]
              for p in ch["paragraphs"]}
    refs = {543: "制伏得位", 547: "反不作福", 553: "元无制伏", 588: "亦不要制之太过",
            594: "喜行七杀运", 602: "年月时三处", 604: "行杀旺运无制伏", 608: "合辛丑之杀",
            610: "又无制伏", 1859: "惟待运来制伏", 1868: "制伏运一入财乡",
            2511: "身强杀浅", 2513: "杀重身轻"}
    anchors, charts = {}, {}
    for number, phrase in refs.items():
        line = lines[number - 1]
        if phrase not in line or line not in corpus:
            raise ValueError("需复核底本 A%d" % number)
        key = "A%d" % number
        anchors[key] = [corpus[line], phrase]
        if number in (608, 610):
            charts[key] = re.search("【(.*?)】", line)[1].split("，")
    rows = {}
    for name in ("control_evidence_r10s", "effect_challenge_r11u", "endpoint_challenge_r13m"):
        for row in r44_audit._read("kb/supplemental/" + name + ".json")["cases"]:
            rows[row["id"]] = row
    if rows["R10S-06"]["pillars"] != rows["R13M-01"]["pillars"]:
        raise ValueError("月上制伏的两条记录需重新去重")
    for k in ("R10S-02", "R10S-04", "R10S-06", "R10S-07", "R11U-05"):
        charts[k] = rows[k]["pillars"]
    review = {}
    for k, p in charts.items():
        r = r45.assess(p)
        s = r["分层"][0]
        review[k] = {"四柱": p, "原局G17": r["原局G17"], "旧模型": r45_worlds._predict(p),
                     "杀": s["杀"], "合杀": s["合杀"],
                     "食伤三合齐支": s["食伤三合齐支"], **{key: s[key] for key in r45.READINGS}}
    # 月上中和与合成三处制盘并看。这里只比旧比例，不能把局部断语当作全局标注。
    ref = r45_match._witness()["A"]["四柱"]
    same = {}
    for model in r45.MODELS:
        grids = []
        for p in (ref, charts["R10S-06"]):
            c, g, _, worlds = r13f_audit.predict(p)
            grids.append(r45_worlds.r13.killer_degree(c, g, worlds[model])["Q3逐参数区间"])
        same[model] = sum(x == y for x, y in zip(*grids))
    return {"固定A": anchors, "逐例": review, "月上中和与同日见证A区间相同数": same,
            "限制": "R10S-06 与 R13M-01 同盘同段。"
            "月上中和只作局部，R11U-05 过制为已见评注。R10S-02 杀重不等于制伏不足。"}


def _replay(timing):
    out = []
    for name, case in timing["cases"].items():
        for direction, w in case["worlds"].items():
            v = r45.assess(case["pillars"], w["pillar"], case["year"])
            out.append({"例": name, "方向": direction, "大运": w["pillar"], "流年": case["year"],
                        "阶段": [{"杀数": len(s["杀"]), "食伤三合齐支": s["食伤三合齐支"],
                                "合杀": s["合杀"], **{k: s[k]["遍制后净余区间"] for k in r45.READINGS}}
                               for s in v["分层"]], "变化": v["变化"]})
    return out


def _years(p, forward, event):
    """先查历日，后查财杀。保留后运里流年同时新增财和杀的所有年段，另标合杀和制源恢复。"""
    world, = [v for v in dayun.worlds(p[0]).values() if v["forward"] == forward]
    sex = "M" if world["gender"] == "男" else "F"
    step = dayun.dayun_sequence(p[1], forward, 12).index(event["后运"]) + 1
    rows = []
    for birth, h, ctx in r44_audit._births(p):
        target = dayun.dayun_full(ctx, *birth, h, 0, sex, step)["steps"][-1]
        if target["ganzhi"] != event["后运"]:
            raise ValueError("重排运序不合")
        years = []
        for part in r44.intersecting_years(ctx["jd_birth"], target):
            y = part["流年"]
            s = r45.assess(p, event["后运"], y)["分层"][-1]
            if not (s["本层添杀"] and s["本层见财"]):
                continue
            years.append({"年": part["公历年"], "流年": y, "天数": round(part["交集天数"], 3),
                          "年财": s["本层见财"], "年杀": s["本层添杀"], "另见合杀": bool(s["合杀"]),
                          "制源恢复": [k for k in r45.READINGS if s[k]["制源"]]})
        rows.append({"假设生日": date(*birth).isoformat(), "时": h, "财杀同年": years})
    return {"四柱": p, "性别假设": world["gender"], "前运": event["前运"], "后运": event["后运"],
            "后运步": step, "运窗": rows}


def _panel():
    ps = [r["四柱"] for r in r44_audit._read("docs/r24_results.json")["窗口"]]
    if len(set(map(tuple, ps))) != len(ps) or not all(map(calendar_consistent, ps)):
        raise ValueError("R24 重盘或遁法不合")
    stages = {k: Counter() for k in r45.READINGS}
    seqs = {k: Counter() for k in r45.READINGS}
    natal = {k: Counter() for k in r45.READINGS}
    diff = Counter()
    common = []
    for p in ps:
        orig = r45.assess(p)["分层"][0]
        for k in r45.READINGS:
            natal[k][orig[k]["分配"]] += 1
        for forward in (True, False):
            for d in dayun.dayun_sequence(p[1], forward, 12):
                result = r45.assess(p, d)
                now = result["分层"][-1]
                for k in r45.READINGS:
                    delta = result["变化"][k][0]
                    count = stages[k]
                    count.update(delta["路径"])
                    count["按柱再制"] += int(delta["按柱再制候选"])
                    count["按源按柱分歧"] += int(delta["按源再制候选"] != delta["按柱再制候选"])
                    count["再制且运干明制"] += int(delta["按源再制候选"] and delta["运干明制"])
                    count["再制且旧源下界至少二"] += int(delta["按源再制候选"] and delta["原制受印后仍至少二源"])
                    count["旧源退出"] += int(bool(delta["旧源退出"]))
                    count["旧源新接入"] += int(bool(delta["旧源新接入"]))
                diff["分配不同"] += int(now[NARROW]["分配"] != now[OPEN]["分配"])
                x, y = (result["变化"][k][0]["按源再制候选"] for k in r45.READINGS)
                diff["再制候选不同"] += int(x != y)
                diff["共同再制候选"] += int(x and y)
            keep = {}
            for event in r45.succession(p, forward):
                k = event["接入"]
                cnt = seqs[k]
                cnt["原无食伤接入而前运新制后运见财"] += 1
                if not event["原局未见官与合杀"] or event["后运另有合杀"] or event["后运仍有制源"]:
                    continue
                cnt["再限原无官合且后无制合"] += 1
                key = (event["前运"], event["后运"])
                if key in keep:
                    common.append(_years(p, forward, event))
                keep[key] = k
    windows = [w for c in common for w in c["运窗"]]
    y = [a for w in windows for a in w["财杀同年"]]
    return {"原局数": len(ps), "合成运数": len(ps)*24, "相邻运对数": len(ps)*22,
            "原局分配": natal, "单运": stages, "单运读法分歧": diff, "换运": seqs,
            "两读共同换运": common, "后运窗数": len(windows),
            "有财杀同年运窗数": sum(bool(w["财杀同年"]) for w in windows),
            "财杀同年段数": len(y), "其中无合杀且两读无制段数": sum(not a["另见合杀"] and not a["制源恢复"] for a in y),
            "限制": "相邻大运独立换柱，方向均为假设。见财、添杀取干及各藏干，未认定财乡、杀旺、制伏得位或实际后果。"
                  "历日为850至1619年间的干支年，取时支中点。相同干支的不同生日并非独立命例。"}


def run():
    timing = r45_calendar.run()
    return {"文本": _evidence(), "组合枚举": r45_worlds.run(), "配对实验": r45_match.run(),
            "已见评注历日": timing, "评注运岁重算": _replay(timing), "盘库": _panel(),
            "独立新增命例": 0, "边界": "原典和评注分层。合成组合只用于鉴别模型，未检验实际吉凶。模型未拟合。"}


if __name__ == "__main__":
    text = json.dumps(run(), ensure_ascii=False, indent=1) + "\n"
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_bytes(text.encode("utf8"))
    else:
        print(text)
