"""Competing textual cutoffs for the 開門 stage of a commercial opening chart."""

import itertools
import json
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
from qimen_continuous_20261205 import B, G, plate, state

PALACE_ELEMENT = {1: "水", 2: "土", 3: "木", 4: "木", 6: "金", 7: "金", 8: "土", 9: "火"}
STEM_ELEMENT = ("木", "木", "火", "火", "土", "土", "金", "金", "水", "水")
FIVE = "木火土金水"
MODES = ("演义明例", "符应经", "法窍双向")


def overcomes(source, target):
    return (FIVE.index(target) - FIVE.index(source)) % 5 == 2


def opening(dun, ju, hour):
    chart = plate(dun, ju, hour)
    landing = next(palace for palace, door in chart["doors"].items() if door == "开")
    host = PALACE_ELEMENT[landing]
    outward = overcomes("金", host)
    inward = overcomes(host, "金")
    assert outward == (landing in (3, 4))
    return {"dun": dun, "ju": ju, "hour": hour, "open_door": landing,
            "door_controls_palace": outward, "palace_controls_door": inward,
            "blocked": dict(zip(MODES, (landing == 3, outward, outward or inward)))}


def historical_calendar_witnesses():
    # Civil computations only. No personal chart, time-of-day forecast or result.
    earliest = {}
    current = date(2024, 1, 1)
    while current.year == 2024 and len(earliest) < 3:
        frame = state(current.year, current.month, current.day, method="chaibu")
        if "ju" in frame:
            ds = G.index(frame["gz"][0])
            for hour_no, hour_branch in enumerate(B):
                hour_stem = (2 * (ds % 5) + hour_no) % 10
                hour = G[hour_stem] + hour_branch
                wrong_time = (ds - hour_stem) % 2 == 0 and overcomes(
                    STEM_ELEMENT[hour_stem], STEM_ELEMENT[ds])
                if wrong_time:
                    continue
                rec = opening(frame["dun"], frame["ju"], hour)
                where = rec["open_door"]
                if where in (3, 4, 9):
                    earliest.setdefault(where, {"date": current.isoformat(), "day": frame["gz"],
                                                "term": frame["jie"], "yuan": frame["yuan"], **rec})
        current += timedelta(days=1)
    assert set(earliest) == {3, 4, 9}
    return earliest


def main():
    legal_hours = [G[i % 10] + B[i % 12] for i in range(60)]
    rows = [opening(dun, ju, hour) for dun, ju, hour in itertools.product(
        ("阳", "阴"), range(1, 10), legal_hours)]
    results = {"n": len(rows), "by_palace": dict(Counter(row["open_door"] for row in rows)),
               "veto_by_mode": {mode: sum(row["blocked"][mode] for row in rows) for mode in MODES},
               "rolling_tone": "日时五不遇只筛掉日历见证；矩阵枚举的是形式盘，不假定各盘均匀出现。",
               "civil_witnesses": historical_calendar_witnesses()}
    with (HERE / "70-奇门开门结果.json").open("w", encoding="utf-8", newline="\n") as file:
        json.dump(results, file, ensure_ascii=False, indent=2)
        file.write("\n")


if __name__ == "__main__":
    main()
