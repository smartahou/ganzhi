"""固定 A 命例回放与反事实。运行 py -3.11 -X utf8 -B -m yuanhai.tools.r43_audit [输出文件]。"""
import json
import re
import sys
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from yuanhai.engine import (canggan, dayun, experimental_r17 as r17, experimental_r43 as r43,
                            food_route, paipan, shishen, shishen_profile)
from yuanhai.tools import r43_calendar
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT = Path(__file__).resolve().parents[1]
# 仅审计使用。A460 的运年关联来自年龄，另五例同段直接点名，A145 另列。
PAIRS = {145: ("辛未", "丙寅"), 460: ("癸亥", "壬辰"), 667: ("癸亥", "庚申"),
         710: ("乙巳", "癸亥"), 712: ("己巳", "庚子"), 756: ("辛卯", "壬辰"),
         758: ("辛亥", "辛酉")}


def _read(path):
    return json.loads((ROOT / path).read_text(encoding="utf8"))


def _sources():
    lines = (ROOT.parent / "research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    candidates = [n for n, line in enumerate(lines, 1) if re.search("【.*(运|限|岁|年)", line)]
    corpus = {p["text"]: p["id"] for c in _read("data/corpus.json")["chapters"] for p in c["paragraphs"]}
    cases = {}
    for n in [319] + list(PAIRS):
        text = lines[n - 1]
        d, y = PAIRS.get(n, ("申酉限", "如意"))
        if n not in candidates or d not in text or y not in text or text not in corpus:
            raise ValueError("底本锚点变化，须重读 A%d" % n)
        cases[n] = (corpus[text], re.search("【(.*?)】", text)[1].split("，"))
    return candidates, cases


def _regrade(cases):
    old = r17.validate_endpoints()
    with patch.object(r17, "_has_kill_root", return_value=False):
        ablated = r17.validate_endpoints()
    rows = old["阶段"]
    # 旧测试的 P032 段号写成了 YH-007-P032，按实际柱与运岁识别。
    selected = [r for r in rows if r["端点"] != "L319" and r["运"] != "辛未运丙寅年"]
    sample = [r for r in rows if r["端点"] == "L319"]
    if len(sample) != 10 or not all(r["通过"] for r in sample):
        raise ValueError("申酉限各手选柱回归不一致，不能合并")
    selected.append(sample[0])
    p = cases[319][1]
    reachable = {k: [gz for gz in w["运序列"] if gz[1] in "申酉"]
                 for k, w in dayun.implied_world(*p[:2], []).items()}
    return {"旧回归": [old["通过"], old["总数"]], "禁用P-J": [ablated["通过"], ablated["总数"]],
            "A319十二运内申酉": reachable, "合并申酉并隔离A145后": len(selected),
            "方向相容": sum(r["实际"] != "中性" and r["通过"] for r in selected),
            "方向冲突或未通过": sum(r["实际"] != "中性" and not r["通过"] for r in selected),
            "中性弃权": [r["运"] for r in selected if r["实际"] == "中性"],
            "口径": "回归按原预期重分，A460 财厚、稍可安逸均未判出。阶段共享原文，非独立样本。"}


def _repeat_scan():
    charts = [tuple(r["四柱"]) for r in _read("docs/r24_results.json")["窗口"]]
    if len(charts) != len(set(charts)) or not all(map(calendar_consistent, charts)):
        raise ValueError("R24 盘库有重复或干支不合")
    hits, repeats = Counter(), Counter()
    directions = Counter()
    for p in charts:
        for gz in dayun.JIAZI:
            v = r17.luck_verdict(p, dayun=gz)
            directions[v["方向"]] += 1
            for side in r43.SIDES:
                for _, label in v[side]:
                    key = label.split(" ", 1)[0]
                    if key in ("P-X", "H-RC1", "H-RC2"):
                        hits[key] += 1
                        repeats[key] += int(r43.natal_repeat(p, key, gz))
    return {"盘": len(charts), "阶段": sum(directions.values()), "方向": dict(directions),
            "规则出现": dict(hits), "仅重见原局支": dict(repeats)}


def _models(row):
    bad = row["对照"]["凶候选"]
    return {"合看有凶": bool(bad["合看"]), "流年新增凶": bool(bad["新增"]),
            "三项筛年": bool(row["筛年依据"])}


def _decade_ranges(p, step, rows, target):
    # 虚岁一对应出生年，整年网格。先生成全部起运假设，再分列含文本年的子集。
    start = dayun.JIAZI.index(p[0]) + (step - 1) * 10
    windows = {s: [dayun.JIAZI[(start + s - 1 + i) % 60] for i in range(10)] for s in range(1, 13)}
    compatible = [s for s, years in windows.items() if target in years]
    if not compatible:
        raise ValueError("文本年落在全部窗口外")
    ranges = {}
    for name in _models(rows[target]):
        counts = {s: sum(_models(rows[y])[name] for y in years) for s, years in windows.items()}
        compatible_counts = [counts[s] for s in compatible]
        ranges[name] = {"全部": [min(counts.values()), max(counts.values())],
                        "含文本年": [min(compatible_counts), max(compatible_counts)]}
    return {"含文本年首运虚岁": compatible, "每十年候选范围": ranges}


def _replay(n, pid, p, d, y):
    worlds = dayun.implied_world(*p[:2], [d])
    (direction, seq), = [(k, w["运序列"]) for k, w in worlds.items() if w["全部命中"]]
    step = seq.index(d) + 1
    # 同样输入完整六十年，不把目标年、原断、案例编号传给筛选器。
    rows = {row["流年"]: row for row in r43.screen_years(p, d, dayun.JIAZI)}
    selected = rows[y]
    evidence = selected["岁干证据"]
    bad = selected["对照"]["凶候选"]
    others = [alt for alt in seq if alt != d and r43.screen_years(p, alt, [y])[0]["筛年依据"]]
    result = {"原文行": n, "段": pid, "四柱": p, "运": d, "年": y, "顺逆": direction, "第几运": step,
              "运年关系": "按59岁入运、65岁逢年推配" if n == 460 else "同段明示",
              "目标年凶规则": bad, "目标年吉规则": selected["对照"]["吉候选"]["合看"],
              "目标年筛年依据": selected["筛年依据"], "目标年岁干证据": evidence,
              "全60候选数": {k: sum(_models(row)[k] for row in rows.values()) for k in _models(selected)},
              "全60吉凶并见": sum(row["吉凶并见"] for row in rows.values()),
              "替换为同向其他十一运仍入选": others,
              **_decade_ranges(p, step, rows, y)}
    if n == 460:
        window = [dayun.JIAZI[(dayun.JIAZI.index(p[0]) + age - 1) % 60] for age in range(59, 69)]
        if window[6] != y or 9 not in result["含文本年首运虚岁"]:
            raise ValueError("A460 虚岁锚点不合")
        result["按59岁入运"] = {k: [gz for gz in window if _models(rows[gz])[k]] for k in _models(selected)}
    return result


def _ablate(replays):
    def hits(fn):
        return [r["原文行"] for r in replays if fn(r["目标年凶规则"], r["目标年岁干证据"])]
    return {
        "仅运有凶": hits(lambda b, e: b["仅运"]), "仅年有凶": hits(lambda b, e: b["仅年"]),
        "合看有凶": hits(lambda b, e: b["合看"]),
        "去掉P-J仍有凶": hits(lambda b, e: set(b["合看"]) - {"P-J"}),
        "方向必须合看": hits(lambda b, e: b["合看"] and not b["仅运"] and not b["仅年"]),
        "新增凶规则": hits(lambda b, e: b["新增"]),
        "岁干补运干": hits(lambda b, e: "透干" in e["运中互补位置"]),
        "岁干补运支本气": hits(lambda b, e: "本气" in e["运中互补位置"]),
        "岁干补任一": hits(lambda b, e: e["运中互补位置"]),
        "互补限七杀": hits(lambda b, e: e["运中互补位置"] and
                         "偏官" in [e["十神"]] + list(e["运中十神"].values())),
        "财生杀克印同源": hits(lambda b, e: "岁财同源生杀克印" in e["机制"]),
        "三项筛年": [r["原文行"] for r in replays if r["目标年筛年依据"]],
    }


def _tie(p, stems):
    """事后竞争解释，仅在岁干补运的两个同五行干中选择。日干也计入原局明干。"""
    roles = {s: shishen.ten_god(p[2][0], s)["name"] for s in stems}
    mates = {s: [gz[0] for gz in p if frozenset((gz[0], s)) in shishen_profile.WUHE]
             for s in stems}
    return {"十神": roles, "原局明合": mates,
            "取偏": [s for s in stems if roles[s] in ("偏财", "偏官")],
            "避明合": [s for s in stems if not mates[s]]}


def _tie_audit(replays):
    observed, counts, witnesses = [], Counter(), {}
    for r in replays:
        if "岁干补运财官杀" not in r["目标年筛年依据"]:
            continue
        p = r["四柱"]
        stems = sorted({z["流年"][0] for z in r43.screen_years(p, r["运"], dayun.JIAZI)
                        if "岁干补运财官杀" in z["筛年依据"]})
        observed.append({"行": r["原文行"], "岁干": r["年"][0], **_tie(p, stems)})
    # 此项不依赖年支。原局有杀根，运干和支本气恰占财与官杀之一，则年干补另一类。
    for row in _read("docs/r24_results.json")["窗口"]:
        p = row["四柱"]
        if not r17._has_kill_root(paipan.build_chart_from_pillars(p)):
            continue
        roles = {s: shishen.ten_god(p[2][0], s)["name"] for s in dayun.GAN}
        wealth = {s for s in roles if roles[s] in r43.WEALTH}
        official = {s for s in roles if roles[s] in r43.OFFICIAL}
        for d in row["窗口柱"]:
            main = next(h["stem"] for h in canggan.hidden_of(d[1]) if h["qi"] == "本气")
            active = {d[0], main}
            if bool(wealth & active) == bool(official & active):
                continue
            stems = sorted(wealth if official & active else official)
            tie = _tie(p, stems)
            free = tie["避明合"]
            bucket = ("相同" if free == tie["取偏"] else "相反" if len(free) == 1 else
                      "避合全弃" if not free else "避合全留")
            counts[bucket] += 1
            if bucket != "相同" and bucket not in witnesses:
                # 跨实现核对分歧见证，不把合成运当成历史原例。
                actual = {z["流年"][0] for z in r43.screen_years(p, d, dayun.JIAZI)
                          if "岁干补运财官杀" in z["筛年依据"]}
                if actual != set(stems):
                    raise ValueError("天干约简和逐年筛选不一致")
                witnesses[bucket] = {"四柱": p, "合成运": d, **tie}
    return {"事后同解": observed, "可互补运数": sum(counts.values()), "分歧": dict(counts),
            "合成见证": witnesses, "限制": "分歧只说明可区分，不能据此定优。A460 壬合丁也见壬克丙，不能一概逢合撤作用。"}


def _supplement():
    items = _read("kb/supplemental/effect_challenge_r11u.json")["cases"]
    case, = [c for c in items if c["id"] == "R11U-14"]
    d, y = case["context"]["dayun"], case["context"]["liunian"]
    row, = r43.screen_years(case["pillars"], d, [y])
    return {"已见评注": case["id"], "运": d, "年": y, "原文锚": case["anchor"],
            "三项入选": bool(row["筛年依据"]), "原局潜在靶点": row["岁干证据"]["原局潜在靶点"],
            "限制": "破印为集合层，额外生杀靶点未获文本确认，不计全局方向。"}


def _food(cases):
    def stage(p, d, y=None):
        result = food_route.for_stage(p, d, y)
        v = r17.luck_verdict(p, d, y)
        return {"运": d, "年": y, "对照": result["对照阶段"],
                "R17方向": v["方向"], "竞争假说": result["竞争假说"],
                "当前": result["当前"], "局部判断": result["局部判断"]}

    p = cases[460][1]
    steps = dayun.dayun_sequence(p[1], True, n=6)
    targets = [stage(p, d) for d in steps] + [stage(p, *PAIRS[460])]
    counts = Counter()
    for row in _read("docs/r24_results.json")["窗口"]:
        natal = row["四柱"]
        for forward in (True, False):
            previous = None
            for gz in dayun.dayun_sequence(natal[1], forward, n=12):
                result = food_route.compare(natal, gz, previous_dayun=previous)
                previous = gz
                counts["阶段"] += 1
                if result:
                    counts["存在明食财路"] += 1
                    counts.update(result["竞争假说"])
                    counts.update(result["局部判断"])
    # A319 原文只有申酉限，分顺逆保留四个可能运柱，不能指定乙酉为史实。
    q = cases[319][1]
    return {"A460连续六运及一年": targets,
            "A319申酉限的可能运柱": [stage(q, d) for f in (True, False)
                             for d in dayun.dayun_sequence(q[1], f, n=12) if d[1] in "申酉"],
            "A712原局枭已透": stage(cases[712][1], *PAIRS[712]),
            "顺逆各十二运结构对照": dict(counts),
            "限制": "原文用途和全局方向分列。已见回放，合成运数只反映假说分歧。"}


def run():
    scanned, cases = _sources()
    excluded = [n for n in PAIRS if not calendar_consistent(cases[n][1])]
    replays = [_replay(n, *cases[n], d, y) for n, (d, y) in PAIRS.items() if n not in excluded]
    return {"范围": "固定A含【且后见运限岁年的行，人工筛明示大运及流年干支。全部已见，独立留出0。",
            "检索行": scanned, "配对后干支不合": excluded, "回归重评": _regrade(cases),
            "原局重见": _repeat_scan(), "消融命中行": _ablate(replays), "逐例": replays,
            "互补两干竞争": _tie_audit(replays), "评注分层": _supplement(),
            "食神生财": _food(cases), "校读": r43_calendar.run(),
            "限制": "首运虚岁1至12按整年，替换运柱为结构对照。其余年无标签，候选数只量选择性。"}


if __name__ == "__main__":
    payload = json.dumps(run(), ensure_ascii=False, indent=1) + "\n"
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_bytes(payload.encode("utf8"))
    else:
        print(payload)
