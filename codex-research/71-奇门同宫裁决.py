"""以《遁甲符应经》的同宫条件复算三遁、吉门合奇与门迫。"""

import json
import sys
from collections import Counter
from datetime import date, timedelta
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from qimen_continuous_20261205 import B, G, god_layout, star_layout, state
from qimen_zhigui_propagation_20261205 import tianpan


DOORS = {"开": {3, 4}, "休": {9}, "生": {1}}


def read_chart(dun, ju, hour):
    p, sky = tianpan(dun, ju, hour)
    gods = god_layout(dun, ju, hour)
    stars = star_layout(dun, ju, hour)
    earth = {v: k for k, v in p["pos"].items()}
    rows = []
    for palace, door in p["doors"].items():
        if door not in DOORS:
            continue
        upper, lower, god = sky[palace], earth[palace], gods[palace]
        escape = ({"生": "天遁", "开": "地遁", "休": "人遁"}[door]
                  if ((door == "生" and (upper, lower) == ("丙", "丁"))
                      or (door == "开" and (upper, lower) == ("乙", "己"))
                      or (door == "休" and (upper, god) == ("丁", "太阴"))) else None)
        rows.append({"宫": palace, "门": door, "天干": upper, "地干": lower, "神": god,
                     "星": stars[palace], "吉门合奇": upper in ("乙", "丙", "丁"),
                     "本书举例所指门迫": palace in DOORS[door], "同宫三遁": escape})
    return rows


def actual_civil_witnesses():
    witnesses = {}
    comparisons = Counter()
    details = {}
    for offset in range(366):
        civil = date(2024, 1, 1) + timedelta(days=offset)
        frame = state(civil.year, civil.month, civil.day, method="chaibu")
        alternate = state(civil.year, civil.month, civil.day, method="chaojie")
        if "ju" not in frame or "ju" not in alternate:
            comparisons["缺任一局的日数"] += 1
            continue
        assert frame["gz"] == alternate["gz"]
        same_ju = (frame["dun"], frame["ju"]) == (alternate["dun"], alternate["ju"])
        comparisons["同局日数" if same_ju else "异局日数"] += 1
        day_stem = G.index(frame["gz"][0])
        for hour_branch, branch in enumerate(B):
            hs = (2 * (day_stem % 5) + hour_branch) % 10
            if (day_stem - hs) % 2 == 0 and ((day_stem // 2) - (hs // 2)) % 5 == 2:
                continue
            hour = G[hs] + branch
            comparisons["排五不遇后的共同日时数"] += 1
            rows = read_chart(frame["dun"], frame["ju"], hour)
            others = read_chart(alternate["dun"], alternate["ju"], hour)
            other_presses = {r["同宫三遁"]: r["宫"] for r in others
                             if r["同宫三遁"] and r["本书举例所指门迫"]}
            for escape in other_presses:
                comparisons["超接" + escape + "且迫"] += 1
            for row in rows:
                if row["吉门合奇"]:
                    suffix = "且迫" if row["本书举例所指门迫"] else "未迫"
                    record = {"日历": civil.isoformat(), "日柱": frame["gz"], "节气": frame["jie"],
                              "遁": frame["dun"], "局": frame["ju"], "时柱": hour, **row}
                    witnesses.setdefault(row["门"] + "合奇" + suffix, record)
                    if row["同宫三遁"]:
                        witnesses.setdefault(row["同宫三遁"] + suffix, record)
                        if row["本书举例所指门迫"]:
                            name = row["同宫三遁"]
                            comparisons["拆补" + name + "且迫"] += 1
                            if name in other_presses:
                                same_palace = other_presses[name] == row["宫"]
                                comparisons[name + "两法同遇迫"] += 1
                                comparisons[name + "两法同宫遇迫"] += same_palace
                            else:
                                other_gate = next(r for r in others if r["门"] == row["门"])
                                details.setdefault(name, {"拆补": record, "超接": {
                                    "遁": alternate["dun"], "局": alternate["ju"], **other_gate}})
    return witnesses, {"统计": dict(comparisons), "仅拆补有冲突的首个见证": details}


def necessary_columns(rows):
    fields = ("宫", "门", "天干", "地干", "神", "星")
    endpoints = ("吉门合奇", "同宫三遁", "本书举例所指门迫")
    reference = tuple(fields[1:])

    def ambiguities(inputs, targets):
        fibers = {}
        for record in rows:
            key = tuple(record[f] for f in inputs)
            out = tuple(record[t] for t in targets)
            fibers.setdefault(key, Counter())[out] += 1
        ambiguous = [values for values in fibers.values() if len(values) > 1]
        error = sum(sum(values.values()) - max(values.values()) for values in fibers.values())
        return {"输入类": len(fibers), "多输出类": len(ambiguous), "任意确定性裁决至少错": error}

    result = {}
    for targets in (endpoints[:1], endpoints[1:2], endpoints[2:], endpoints):
        minimum = []
        for count in range(1, len(fields) + 1):
            minimum = [list(inputs) for inputs in combinations(fields, count)
                       if not ambiguities(inputs, targets)["多输出类"]]
            if minimum:
                break
        result["/".join(targets)] = {"不含宫的五列": ambiguities(reference, targets),
                                    "最少字段数": len(minimum[0]), "等长充分字段": minimum}
    return result


def main():
    counts = Counter()
    cards = []
    for dun, ju, hour_pos in product(("阳", "阴"), range(1, 10), range(60)):
        hour = G[hour_pos % 10] + B[hour_pos % 12]
        for row in read_chart(dun, ju, hour):
            cards.append(row)
            if row["吉门合奇"]:
                counts[row["门"] + "合奇"] += 1
                if row["本书举例所指门迫"]:
                    counts[row["门"] + "合奇且迫"] += 1
            if row["同宫三遁"]:
                counts[row["同宫三遁"]] += 1
                if row["本书举例所指门迫"]:
                    counts[row["同宫三遁"] + "且迫"] += 1
    controls = []
    for dun, ju, hour, gate, palace, pattern in (
        ("阳", 4, "戊午", "休", 6, None), ("阴", 9, "己未", "休", 7, None),
        ("阳", 1, "辛卯", "开", 2, "地遁"), ("阳", 7, "丙子", "休", 6, "人遁"),
    ):
        row = next(r for r in read_chart(dun, ju, hour) if r["门"] == gate)
        match = row["宫"] == palace and row["吉门合奇"] and row["同宫三遁"] == pattern
        controls.append({"遁": dun, "局": ju, "时": hour, "原典门宫": [gate, palace],
                         "原典格": pattern, "复得": match, "重建": row})
    witnesses, sensitivity = actual_civil_witnesses()
    assert all(counts[gate + "合奇且迫"] and gate + "合奇且迫" in witnesses for gate in DOORS)
    print(json.dumps({"形式盘数": 1080, "各门宫读出": dict(counts), "同篇原例": controls,
                      "公历可达见证": witnesses, "2024历法敏感性": sensitivity,
                      "六字段最小充分性": necessary_columns(cards)}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
