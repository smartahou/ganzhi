"""复算本命禄马、小限作用窗口、太乙版本差异与清代实际祭期。"""

import json
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from runpy import run_path


HERE = Path(__file__).resolve().parent
B = "子丑寅卯辰巳午未申酉戌亥"
G = "甲乙丙丁戊己庚辛壬癸"


def ziwei():
    start = run_path(str(HERE / "70-紫微合参复算.py"))["SMALL_LIMIT"]
    rows = []
    sequences = []
    for n in range(60):
        stem, branch = n % 10, n % 12
        lu = B.index("寅卯巳午巳午申酉亥子"[stem])
        ma = B.index("寅亥申巳"[branch % 4])
        lu_ma = {0: "同宫", 4: "三合", 6: "对宫", 8: "三合"}.get((lu-ma) % 12, "无上述关系")
        lu_ma_window = {}
        for name, direction in (("顺", 1), ("逆", -1)):
            palace = [(start[B[branch]] + k * direction) % 12 for k in range(12)]
            sequence = tuple((p == lu, p == ma, p == (lu-1) % 12) for p in palace)
            sequences.append(sequence)
            lu_ma_window[name] = {name: [k + 1 for k, bits in enumerate(sequence) if bits[i]]
                                  for i, name in enumerate(("禄", "马", "陀罗"))}
        rows.append({"年": G[stem]+B[branch], "禄": B[lu], "马": B[ma], "陀罗": B[(lu-1) % 12],
                     "禄马相对": lu_ma, "小限同宫虚岁": lu_ma_window})
    counts = Counter(r["禄马相对"] for r in rows)
    assert counts == {"同宫": 6, "三合": 6, "对宫": 6, "无上述关系": 42}
    assert all(r["禄马相对"] == "无上述关系" for r in rows if r["年"][0] in "丙丁戊己壬癸")
    return {"纳入本命禄马与陀罗": rows, "禄马分类": dict(counts),
            "马陀同宫数": sum(r["马"] == r["陀罗"] for r in rows),
            "从虚岁一读出小限同宫三项的序列数": {k: len({s[:k] for s in sequences}) for k in (1, 2, 6, 12)}}


def taiyi():
    annual_state = run_path(str(HERE / "70-太乙民事复算.py"))["state"]
    nine = frozenset(10*d + k for d in (1, 2, 3) for k in (6, 7, 8))
    twelve = nine.union((19, 29, 39))
    readings = {"式经举贤高门": lambda n: n >= 16, "秘书三才数证": nine.__contains__,
                "统宗卷三三才数证": twelve.__contains__, "八门杜塞数证": {5, 15, 25, 35}.__contains__}
    rows = []
    for year in range(724, 796):
        row = annual_state(year)
        for role in ("host_count", "guest_count"):
            row[role+"_读数"] = {label: read(row[role]) for label, read in readings.items()}
        rows.append(row)
    return {"逐局": rows, "分母": 72,
            "按主客与年支门计数": {
                role: {scope: {label: sum(r[role+"_读数"][label] for r in rows if not restrict or r["wood_trine_year"])
                               for label in readings} for scope, restrict in (("全周期", False), ("亥卯未", True))}
                for role in ("host_count", "guest_count")},
            "高门与八门杜塞并存": {role: [r["q"] for r in rows if r[role+"_读数"]["式经举贤高门"]
                                         and r[role+"_读数"]["八门杜塞数证"]]
                                  for role in ("host_count", "guest_count")}}


def zeri():
    calendar = run_path(str(HERE / "70-择日祈谷复算.py"))["calc"]
    observed = {1820: (4, "上辛"), 1822: (15, "次辛")}
    rows = {}
    for year, (day, name) in observed.items():
        r = calendar(year)
        new_year = date.fromisoformat(r["正月朔"]["公历"])
        strictly_after_day4 = next(d for d in r["候选日"] if date.fromisoformat(d["公历"]) >= new_year + timedelta(days=4)
                                  and d["相对立春日"] > 0)
        selected = {k: r[k] for k in ("立春", "纯上辛", "只避初一至初三", "初四起严格晚于立春日")}
        selected["把初四排除且晚于立春日"] = strictly_after_day4
        rows[year] = {"史载祭期": [day, name], "史载祭期换算": (new_year + timedelta(days=day-1)).isoformat(),
                      "候选": selected}
    assert rows[1820]["候选"]["初四起严格晚于立春日"]["农历日"] == 4
    assert rows[1822]["候选"]["初四起严格晚于立春日"]["农历日"] == 15
    return rows


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps({"紫微": ziwei(), "太乙": taiyi(), "择日": zeri()}, ensure_ascii=False, indent=2))
