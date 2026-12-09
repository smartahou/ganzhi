"""把《子平真诠》两组刑冲会合语句放回实际四柱。"""

import json
import sys
from datetime import date, timedelta
from pathlib import Path

import sxtwl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from ganzhi import BRANCHES, STEMS, day_ganzhi_by_jdn, gregorian_to_jdn


def pillar(gz):
    return STEMS[gz.tg] + BRANCHES[gz.dz]


def hours(dp, hour_branch):
    branch = BRANCHES.index(hour_branch)
    return STEMS[(2 * STEMS.index(dp[0]) + branch) % 10] + hour_branch


def civil_days():
    date_start, date_stop = date(1901, 1, 1), date(2101, 1, 1)
    for day in (date_start + timedelta(days=i) for i in range((date_stop - date_start).days)):
        if day.month not in (6, 7, 12, 1) or day.day < 9:
            continue
        raw = sxtwl.fromSolar(day.year, day.month, day.day)
        yp, mp, dp = map(pillar, (raw.getYearGZ(), raw.getMonthGZ(), raw.getDayGZ()))
        if mp[1] not in "子午":
            continue
        assert dp == day_ganzhi_by_jdn(gregorian_to_jdn(day.year, day.month, day.day))[0]
        yield day.isoformat(), yp, mp, dp


def annotate(raw, hour):
    day, yp, mp, dp = raw
    return {"参考历日": day, "四柱": [yp, mp, dp, hours(dp, hour)]}


def punishment(positions):
    rabbits = [index for index, branch in enumerate(positions, 1) if branch == "卯"]
    dog = "戌" in positions
    edges = [r for r in rabbits if len(rabbits) - int(dog) == 1]
    return {
        "月支固定子": positions[1], "卯的位置": rabbits, "戌是否存在": dog,
        "名义关系见刑便断": bool(rabbits), "全局遇合先解所有刑": bool(rabbits) and not dog,
        "余位有且仅有一卯才刑": bool(edges), "可保留刑的备选卯位": edges,
    }


def main():
    witnesses = {}
    for raw in civil_days():
        _, yp, mp, dp = raw
        if yp[1] == "卯" and mp[1] == "子" and dp[0] == "甲":
            mark = "原例具戌" if dp[1] == "戌" else "无戌对照"
            witnesses.setdefault(mark, annotate(raw, "卯"))
        if yp == "丙子" and mp == "甲午" and dp == "丙午":
            witnesses.setdefault("徐注同日双时", [annotate(raw, "酉"), annotate(raw, "寅")])
        if yp[1] == "子" and mp[1] == "午" and dp[1] == "丑":
            witnesses.setdefault("会与合争一位", [annotate(raw, "巳"), annotate(raw, "酉")])

    evidence = {}
    for key in ("无戌对照", "原例具戌"):
        row = witnesses[key]
        positions = [p[1] for p in row["四柱"]]
        assert positions[0] == positions[3] == "卯" and positions[1] == "子"
        evidence[key] = {**row, "裁决": punishment(positions)}
    assert not evidence["无戌对照"]["裁决"]["余位有且仅有一卯才刑"]
    assert evidence["原例具戌"]["裁决"]["余位有且仅有一卯才刑"]
    chinese_time = []
    for row in witnesses["徐注同日双时"]:
        assert [p[1] for p in row["四柱"][:3]] == list("子午午")
        tiger = row["四柱"][3][1] == "寅"
        chinese_time.append({**row, "寅午会": tiger, "按徐注余午冲子": tiger,
                             "无条件冲": True, "只按三支成局才可排除一午": False})
    scope = []
    for row in witnesses["会与合争一位"]:
        positions = set(p[1] for p in row["四柱"])
        assert "丑" in positions and not {"巳", "酉", "丑"} <= positions
        scope.append({**row, "按半会即解子丑": ("巳" in positions or "酉" in positions),
                      "按三字全才解子丑": {"巳", "酉", "丑"} <= positions})
    print(json.dumps({"真诠原说": evidence, "徐注同日支位竞争": chinese_time,
                      "子午丑的原局槽位检查": scope}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
