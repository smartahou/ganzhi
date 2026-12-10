"""年限、小年规则、实际历日的可辨识字段，逐条件复算。"""

import json
import sys
from collections import Counter
from datetime import date, timedelta
from itertools import product
from pathlib import Path
from runpy import run_path

import sxtwl


HERE = Path(__file__).resolve().parent
B = "子丑寅卯辰巳午未申酉戌亥"
G = "甲乙丙丁戊己庚辛壬癸"


def ziwei():
    old = run_path(str(HERE / "70-紫微合参复算.py"))
    splits = Counter()
    agree_by_observe = {}
    for m, h in product(range(6), range(12)):
        a, b = old["natal"](m, h), old["natal"](m + 6, (h + 6) % 12)
        assert (a["命"], a["身"]) == (b["命"], b["身"])
        base = old["SMALL_LIMIT"]["子"]
        for target, contacts in (("三合含同宫", {0, 4, 8}), ("三方四正", {0, 4, 6, 8})):
            for output in ("任一", "数量", "各自身份"):
                key = target + output

                def read(plate, age):
                    bits = tuple((plate[star] - base - age) % 12 in contacts for star in ("左辅", "右弼"))
                    return {"任一": any(bits), "数量": sum(bits), "各自身份": bits}[output]

                signatures = [tuple(read(p, r) for r in range(12)) for p in (a, b)]
                active_split = signatures[0] != signatures[1]
                splits[key] += active_split
                if target == "三合含同宫" and output == "数量":
                    assert active_split == bool(m % 2)
                if active_split and signatures[0][0] == signatures[1][0] and key not in agree_by_observe:
                    step = next(t for t in range(12) if signatures[0][t] != signatures[1][t])
                    agree_by_observe[key] = {"月与时": [[m + 1, B[h]], [m + 7, B[(h + 6) % 12]]],
                                             "虚岁一同断": signatures[0][0], "首分歧虚岁": step + 1,
                                             "分歧读出": [x[step] for x in signatures]}
    dates = []
    for month, hour in ((2, "子"), (8, "午")):
        raw = sxtwl.fromLunar(1984, month, 1, False)
        dates.append([date(raw.getSolarYear(), raw.getSolarMonth(), raw.getSolarDay()).isoformat(), hour])
    return {"固定子生年顺行的72命身对中发生后续分歧": dict(splits),
            "当下一致但岁限推进分开的式样": agree_by_observe, "同农历日的距离见证": dates}


def taiyi():
    old = run_path(str(HERE / "70-太乙民事复算.py"))
    years = [old["state"](724 + phase) for phase in range(72)]
    report = {}
    for label, low, trine in (("式经经文9", 9, False), ("式经王说试加三合", 9, True),
                              ("识典转录5加三合", 5, True), ("NCL06613影印15加三合", 15, True)):
        def read(yr, role):
            n = yr[role]
            if n <= low:
                return "不举（低算）"
            if n < 16:
                return "数证未定"
            if trine and not yr["wood_trine_year"]:
                return "无年支许可"
            return "具条件"

        frame = [(read(yr, "host_count"), read(yr, "guest_count")) for yr in years]
        signatures = [tuple(frame[i:] + frame[:i]) for i in range(72)]
        report[label] = {
            "主客配对": dict(Counter("/".join(a) for a in frame)),
            "明确反向的局": [i + 1 for i, terms in enumerate(frame) if set(terms) == {"不举（低算）", "具条件"}],
            "年时钟观测长度对应的最小类数": {length: len({s[:length] for s in signatures})
                                        for length in (1, 2, 6, 12, 72)},
        }
    return report


def yueyan(month_no, day_no):
    branch = day_no % 12
    if (month_no + branch) % 12:
        return None
    gz = G[day_no % 10] + B[branch]
    if month_no in (3, 9):
        return "与月破灾煞同格，总忌"
    if month_no in (0, 6):
        return "与天赦并而复常例" if gz in ("甲子", "甲午") else "厌建会，总忌"
    return None


def zeri():
    signs = [yueyan(m, i) for m in (0, 3, 6, 9) for i in range(60)]
    start, stop = date(2020, 1, 1), date(2026, 1, 1)
    witnesses = {}
    for i in range((stop - start).days):
        civil = start + timedelta(days=i)
        raw = sxtwl.fromSolar(civil.year, civil.month, civil.day)
        if raw.hasJieQi() and raw.getJieQi() % 2 == 1:
            continue
        mg, dg = raw.getMonthGZ(), raw.getDayGZ()
        if mg.dz not in (0, 3, 6, 9):
            continue
        di = next(i for i in range(60) if (i % 10, i % 12) == (dg.tg, dg.dz))
        read = yueyan(mg.dz, di)
        if read:
            witnesses.setdefault(B[mg.dz] + read, {"公历": civil.isoformat(), "节月": B[mg.dz],
                                                  "日柱": G[dg.tg] + B[dg.dz], "月厌条": read})
    distinct = Counter(sign for sign in signs if sign)
    assert distinct["与天赦并而复常例"] == 2 and sum(distinct.values()) == 20
    return {"限定四仲节月的合法厌日": dict(distinct), "民用日首见证": witnesses}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps({"紫微": ziwei(), "太乙": taiyi(), "择日": zeri()}, ensure_ascii=False, indent=2))
