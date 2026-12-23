"""A602 强读的可满足性实验。仅枚举干支组合，入围后才运行 G17 和 Q1–Q3。

python -B -m yuanhai.tools.r45_worlds
"""
import json
from collections import Counter
from pathlib import Path

if __name__ == "__main__" and not __package__:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from yuanhai.engine import calendar, canggan, shishen, experimental_r44 as r44
from yuanhai.engine import experimental_r13 as r13, experimental_r14 as r14, experimental_r15 as r15
from yuanhai.tools import r13f_audit

JIAZI = calendar.JIAZI
OUTPUT = {"伤官", "食神"}
WORLDS = ("H11", "H13")
WITNESS = ("癸酉", "壬戌", "庚戌", "丙子")


def _roles(dm):
    role = {s: shishen.ten_god(dm, s)["name"] for s in calendar.GAN}
    return {gz: [role[gz[0]]] + [role[h["stem"]] for h in canggan.hidden_of(gz[1])]
            for gz in JIAZI}


def _scan(counts):
    """五虎遁从寅月起，五鼠遁从子时起。天干与各藏干按所在位置逐枚计。"""
    roles = {dm: _roles(dm) for dm in calendar.GAN}
    # 六十干支的年、日各配十二个月、时；先在时干过滤整批年月组合。
    counts["遁法组合"] = 60 * 12 * 60 * 12
    for di, day in enumerate(JIAZI):
        r = roles[day[0]]
        for h in range(12):
            hour = JIAZI[(12 * di + h) % 60]
            if r[hour][0] != "偏官":
                continue
            counts["时干七杀"] += 60 * 12
            for yi, year in enumerate(JIAZI):
                for m in range(12):
                    month = JIAZI[(12 * yi + 2 + m) % 60]
                    # 日干不列十神；时干已是七杀，若时支再藏杀仍是同柱两枚。
                    others = r[year] + r[month] + r[day][1:]
                    if "偏官" in others:
                        continue
                    counts["杀仅见于时柱"] += 1
                    if "偏官" in r[hour][1:]:
                        continue
                    counts["时干独杀"] += 1
                    if not all(OUTPUT.intersection(r[g]) for g in (year, month, hour)):
                        continue
                    counts["年月时各有食伤"] += 1
                    exposed = r[year][0] in OUTPUT or r[month][0] in OUTPUT
                    counts["三处且同类透引"] += int(exposed)
                    if sum(god in OUTPUT for god in others + r[hour]) != 3:
                        continue
                    counts["三处且恰三食伤"] += 1
                    if exposed:
                        counts["恰三且同类透引"] += 1
                        yield year, month, day, hour


def eligible():
    """每次返回一组（年、月、日、时）。尚未筛选身旺，也未断实际制力。"""
    yield from _scan(Counter())


def _predict(pillars):
    chart, graph, _, worlds = r13f_audit.predict(pillars)
    out = {}
    for model in WORLDS:
        w = worlds[model]
        match = r14.strength(chart, graph, w)
        strength = r15.strength_clash(chart, graph, w, match)["模型"]["G17"]
        degree = r13.killer_degree(chart, graph, w)
        out[model] = {"G17": strength, **degree["模型"], "Q3区间": degree["Q3比例区间"]}
    return out


def _witness(pillars, models):
    # 独立历表存在性见证，不将干支枚举总数当作史例数。
    ctx = calendar.pillars_from_datetime(1153, 10, 20, 0, 30)
    if tuple(ctx[k + "_gz"] for k in ("year", "month", "day", "hour")) != pillars:
        raise ValueError("A602 合成见证复排不符")
    paths = r44.inspect(pillars)["制杀接入"]
    return {"四柱": list(pillars), "推算格里历北京时间": "1153-10-20 00:30",
            "模型": models, **{k: paths[k] for k in ("整组分层", "同类透引", "合杀另路", "组内枭印压力")}}


def run():
    path = Path(__file__).resolve().parents[1] / "data/corpus.json"
    anchors = {"YH-009-P012": "时七杀只一位，要本身旺，如年月时三处有制伏为福",
               "YH-008-P030": "如有一杀，而制伏有二三，复行制伏之运，反不作福"}
    texts = {p["id"]: p["text"] for ch in json.loads(path.read_text(encoding="utf8"))["chapters"]
             for p in ch["paragraphs"] if p["id"] in anchors}
    if not all(s in texts.get(pid, "") for pid, s in anchors.items()):
        raise ValueError("A602 或 A547 锚点变化，需重新校读")
    counts, diff = Counter(), Counter()
    groups = {w: {"G17": Counter(), "旺盘程度": {q: Counter() for q in r13.DEGREE_MODELS}}
              for w in WORLDS}
    witness = None
    for p in _scan(counts):
        models = _predict(p)
        for w, model in models.items():
            groups[w]["G17"][model["G17"]] += 1
            if model["G17"] == "旺":
                for q in r13.DEGREE_MODELS:
                    groups[w]["旺盘程度"][q][model[q]] += 1
        for k in ("G17", *r13.DEGREE_MODELS):
            diff[k] += int(models["H11"][k] != models["H13"][k])
        if p == WITNESS:
            witness = _witness(p, models)
    return {"依据": anchors, "枚举": dict(counts), "分组": groups, "分歧": dict(diff), "见证": witness,
            "限制": "强读为时干独杀、年月时各一食伤，天干与各藏干按位置分别计。"
                  "杀透时整组分层不接入时支食伤，三处同时成立无解。同类透引只提供结构资格。"
                  "三处也可能指任一处，制伏也可能含合杀。G17与比例均为实验，分歧按入围全体统计。"
                  "A547另有复行制伏运前提。组合数不代表历史样本或吉凶验证。"}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
