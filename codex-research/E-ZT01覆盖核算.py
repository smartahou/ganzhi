"""按 Archigos 4.1 冻结口径生成暴露名单与覆盖。此脚本不计算本任结局。"""

import argparse
import calendar
import hashlib
import json
import struct
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path


SOURCE_SHA256 = "3e3b4092a7ac5a7e78cd86df6e6287c69027bf6fe60c9396adf136a39b1943ad"
ORDINARY_EXIT = {"Regular", "Natural Death", "Retired Due to Ill Health"}
WINDOWS = {
    "calibration": (date(1890, 1, 1), date(1949, 12, 31)),
    "holdout": (date(1960, 1, 1), date(2005, 12, 31)),
}
FIELDS = ("obsid", "ccode", "startdate", "enddate", "entry", "exit")


def read_archigos(path):
    """仅解析原版 Stata 118 固定宽度表中的既定公开字段。"""
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SOURCE_SHA256

    def section(name):
        tag = name.encode("ascii")
        return raw.split(b"<" + tag + b">", 1)[1].split(b"</" + tag + b">", 1)[0]

    assert section("release") == b"118" and section("byteorder") == b"LSF"
    count, = struct.unpack("<H", section("K"))
    records, = struct.unpack("<Q", section("N"))
    widths = struct.unpack("<" + "H" * count, section("variable_types"))
    names = section("varnames")
    assert len(names) == count * 129
    columns = [names[i:i + 129].split(b"\0", 1)[0].decode("ascii") for i in range(0, len(names), 129)]
    numeric = {65526: "d", 65527: "f", 65528: "i", 65529: "h", 65530: "b"}
    assert all(1 <= code <= 2045 or code in numeric for code in widths)
    codec = struct.Struct("<" + "".join(numeric.get(code, str(code) + "s") for code in widths))
    payload = section("data")
    assert len(payload) == codec.size * records
    selected = [columns.index(k) for k in FIELDS]
    for values in codec.iter_unpack(payload):
        fields = [values[i] for i in selected]
        row = dict(zip(FIELDS, [a.split(b"\0", 1)[0].decode("ascii") if isinstance(a, bytes) else a for a in fields]))
        row["startdate"] = date.fromisoformat(row["startdate"])
        row["enddate"] = date.fromisoformat(row["enddate"])
        yield row


def annivers(begin, years):
    year = begin.year + years
    day = min(begin.day, calendar.monthrange(year, begin.month)[1])
    return date(year, begin.month, day)


def exposure_cohort(raw_rows):
    by_country = defaultdict(list)
    for row in raw_rows:
        by_country[row["ccode"]].append(row)
    cohort = []
    for code, rows in by_country.items():
        rows.sort(key=lambda r: (r["startdate"], r["obsid"]))
        start_counts = Counter(row["startdate"] for row in rows)
        prior, shock, steps, cadence = None, None, 0, None
        observed_since = None
        previous_regular = []
        for row in rows:
            t = row["startdate"]
            unique_order = start_counts[t] == 1 and (prior is None or start_counts[prior["startdate"]] == 1)
            continuous = (prior is not None and unique_order
                          and 0 <= (t - prior["enddate"]).days <= 30)
            ordinary = continuous and row["entry"] == "Regular" and prior["exit"] in ORDINARY_EXIT
            if not continuous:
                observed_since = max(t, date(1875, 1, 1))
                previous_regular.clear()

            if not unique_order:
                shock, steps = None, 0
            elif row["entry"] == "Irregular":
                shock, steps = row, 0
                previous_decade = annivers(t, -10)
                cadence = (sum(previous_decade <= d < t for d in previous_regular)
                           if observed_since <= previous_decade else None)
            elif ordinary:
                if shock is not None:
                    steps += 1
                    u = shock["startdate"]
                    if t < annivers(u, 15):
                        band = sum(t >= annivers(u, k) for k in (2, 5, 10))
                        cohort.append({
                            "id": row["obsid"], "state": code, "date": t.isoformat(),
                            "anchor": shock["obsid"], "anchor_date": u.isoformat(),
                            "elapsed_days": (t - u).days, "pre_shock_10y_regular": cadence,
                            "elapsed_band": band, "regular_steps": steps,
                            "group": "first" if steps == 1 else "later",
                        })
            else:
                shock, steps = None, 0
            if ordinary:
                previous_regular.append(t)
            prior = row
    return sorted(cohort, key=lambda r: r["id"])


def summarize(rows):
    worlds = {group: [r for r in rows if r["group"] == group] for group in ("first", "later")}
    states = {group: {r["state"] for r in group_rows} for group, group_rows in worlds.items()}
    shocks = {group: {r["anchor"] for r in group_rows} for group, group_rows in worlds.items()}
    shared_cells = sorted(
        {(r["state"], r["elapsed_band"]) for r in worlds["first"]}
        & {(r["state"], r["elapsed_band"]) for r in worlds["later"]}
    )
    return {
        "n": {key: len(r) for key, r in worlds.items()},
        "states": {key: len(s) for key, s in states.items()},
        "shocks": {key: len(s) for key, s in shocks.items()},
        "common_states": len(states["first"] & states["later"]),
        "common_shocks": len(shocks["first"] & shocks["later"]),
        "bands_first_later": [[sum(r["elapsed_band"] == b for r in worlds[g])
                               for g in ("first", "later")] for b in range(4)],
        "common_state_band_cells": len(shared_cells),
        "states_in_common_cells": len({state for state, _ in shared_cells}),
        "later_steps_2_and_3_plus": [sum((r["regular_steps"] >= 3) == older for r in worlds["later"])
                                     for older in (False, True)],
        "known_preshock_cadence": {
            group: sum(r["pre_shock_10y_regular"] is not None for r in values)
            for group, values in worlds.items()
        },
        "rows_in_common_state_band_cells": {
            group: sum((r["state"], r["elapsed_band"]) in shared_cells for r in values)
            for group, values in worlds.items()
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archigos_stata_file", type=Path)
    args = parser.parse_args()
    raw = list(read_archigos(args.archigos_stata_file))
    assert len(raw) == 3409 and len({r["obsid"] for r in raw}) == len(raw)
    cohort = exposure_cohort(raw)
    windows = {key: [r for r in cohort if lo <= date.fromisoformat(r["date"]) <= hi]
               for key, (lo, hi) in WINDOWS.items()}
    print(json.dumps({
        "source_sha256": SOURCE_SHA256,
        "total_source_spells": len(raw),
        "windows": {key: [d.isoformat() for d in span] for key, span in WINDOWS.items()},
        "support": {key: summarize(rows) for key, rows in windows.items()},
        "members": windows,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
