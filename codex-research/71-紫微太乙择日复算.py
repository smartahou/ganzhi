"""复核辅曜照临、举贤来源歧义及月破的事项例外。"""

import json
import sys
from collections import Counter
from datetime import date, timedelta
from itertools import product
from pathlib import Path
from runpy import run_path

import sxtwl


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
from ganzhi import BRANCHES as B, STEMS as G

TIANDE = dict(zip("丑寅辰巳未申戌亥", "庚丁壬辛甲癸丙乙"))
YUEDE = dict(zip(B, "壬庚丙甲壬庚丙甲壬庚丙甲"))
HE5 = dict(zip(G, "己庚辛壬癸甲乙丙丁戊"))


def ziwei():
    previous = run_path(str(HERE / "70-紫微合参复算.py"))
    rows = previous["run"]()["legal_examples"]
    result = []
    for row in rows:
        stars = row["星宫"]
        year_states = []
        for i, limit in enumerate(row["male_small_limit_and_doun"], 1):
            distance = [(B.index(stars[star]) - B.index(limit["小限"])) % 12
                        for star in ("左辅", "右弼")]
            year_states.append({"虚岁": i, "小限宫": limit["小限"], "斗君": limit["斗君"],
                                "辅弼照临三合（含同宫）": [d in (0, 4, 8) for d in distance],
                                "辅弼照临四正": [d in (0, 4, 6, 8) for d in distance]})
        reach = [(B.index(stars[s]) - B.index(row["十四主星"]["紫微"])) % 12 for s in ("左辅", "右弼")]
        result.append({"历日及出生时": row["public_calendar_slot"], "辅弼夹命": row["左右夹命"],
                       "辅弼距紫微模十二": reach, "小限逐岁接触": year_states})
    assert all(a["小限宫"] == b["小限宫"] for a, b in zip(*(r["小限逐岁接触"] for r in result)))
    assert result[0]["小限逐岁接触"] != result[1]["小限逐岁接触"]
    return result


def taiyi():
    old = run_path(str(HERE / "70-太乙民事复算.py"))
    schedule = [old["state"](724 + i) for i in range(72)]
    scenarios = (("式经无支门", 9, False), ("加三合并用九下限", 9, True), ("宝鉴三合", 5, True))
    comparisons = {}
    for label, lower, trine in scenarios:
        values = []
        for row in schedule:
            votes = [old["civic"](row[source], row["wood_trine_year"], lower, trine)
                     for source in ("host_count", "guest_count")]
            values.append({"局": row["q"], "公元年锚": row["year"], "年支": row["branch"],
                           "两算": [row["host_count"], row["guest_count"]], "两读法": votes})
        matrix = Counter("/".join(x["两读法"]) for x in values)
        comparisons[label] = {"配对分布": dict(matrix), "主客相反": [x for x in values
                               if set(x["两读法"]) == {"举", "不举"}]}
    return comparisons


def calendar_scope(month, day):
    month_index = B.index(month)
    if (B.index(day[1]) - month_index) % 12 != 6:
        return None
    mark = TIANDE.get(month)
    mark_combined = HE5.get(mark)
    de = sorted(name for name, token in (("天德", mark), ("天德合", mark_combined),
                ("月德", YUEDE[month]), ("月德合", HE5[YUEDE[month]])) if token == day[0])
    special = month in "卯酉" or (month, day) in {("巳", "癸亥"), ("亥", "丁巳"),
                                                          ("未", "癸丑"), ("丑", "丁未")}
    override = special or (month in "子午未申" and not de)
    if override:
        return {"四德": de, "月破分条": "诸事皆忌", "祭祀": "忌", "祈福": "忌"}
    if de:
        return {"四德": de, "月破分条": "条内事项分流", "祭祀": "此条不忌", "祈福": "忌"}
    return {"四德": de, "月破分条": "一般月破", "祭祀": "另审", "祈福": "忌"}


def zeri():
    tested = set()
    distribution = Counter()
    samples = {}
    for offset in range(366):
        day = date(2024, 1, 1) + timedelta(days=offset)
        raw = sxtwl.fromSolar(day.year, day.month, day.day)
        if raw.hasJieQi() and raw.getJieQi() % 2 == 1:
            continue  # Public witnesses omit civil dates containing a month transition.
        dp = raw.getDayGZ()
        month, gz = B[raw.getMonthGZ().dz], G[dp.tg] + B[dp.dz]
        row = calendar_scope(month, gz)
        if row is None:
            continue
        tested.add((month, gz))
        key = row["月破分条"]
        if row["四德"] and key == "诸事皆忌":
            key += "且有四德"
        distribution[key] += 1
        samples.setdefault(key, {"民用日": day.isoformat(), "节月": month, "日柱": gz, **row})
    formal = Counter()
    overrides = []
    for month, index in product(B, range(60)):
        gz = G[index % 10] + B[index % 12]
        row = calendar_scope(month, gz)
        if row:
            formal[row["月破分条"]] += 1
            if row["四德"] and row["月破分条"] == "诸事皆忌":
                overrides.append([month, gz, row["四德"]])
    assert sum(formal.values()) == 60
    return {"月破合法节月日盘": dict(formal), "2024排除交节日后的计数": dict(distribution),
            "2024不同节月日盘": len(tested), "遇德仍总忌": overrides, "公历见证": samples}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps({"紫微限宫": ziwei(), "太乙举贤": taiyi(), "择日月破": zeri()},
                     indent=2, ensure_ascii=False))
