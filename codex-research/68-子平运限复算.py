"""Lived dates, lawful pillar order comparisons and a scoped Zhenquan evaluator."""

import argparse
import json
import math
import sys
from datetime import date, timedelta
from itertools import product
from pathlib import Path

import sxtwl

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
from bazi_engine_20261207 import CANG, shishen
from ganzhi import BRANCHES, STEMS, day_ganzhi_by_jdn, gregorian_to_jdn, jdn_to_gregorian, julian_to_jdn

GANZHI = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]


def as_pillar(gz):
    return STEMS[gz.tg] + BRANCHES[gz.dz]


def month_pillar(year_stem, month_branch):
    stem = 2 * (STEMS.index(year_stem) % 5) + 2 + (BRANCHES.index(month_branch) - 2) % 12
    return STEMS[stem % 10] + month_branch


def hour_pillar(day_stem, hour_branch):
    stem = 2 * (STEMS.index(day_stem) % 5) + BRANCHES.index(hour_branch)
    return STEMS[stem % 10] + hour_branch


def positions_stem_audit():
    def stem_case(year, month, day, hour, fixed_branch):
        allowed = [b for b in BRANCHES if month_pillar(year, b).startswith(month)]
        return {"stems":year + month + day + hour, "initial_text_month_branch":fixed_branch,
                "expected_month":month_pillar(year, fixed_branch), "possible_month_branches":allowed,
                "hour_branches":[b for b in BRANCHES if hour_pillar(day, b).startswith(hour)],
                "can_keep_month_branch":fixed_branch in allowed}

    cases = [stem_case(*x) for x in [("癸","甲","丙","戊","寅"),("戊","癸","丙","甲","寅"),
              ("甲","癸","丙","戊","寅"),("壬","戊","辛","丙","申"),
              ("丙","壬","辛","戊","申"),("戊","丙","辛","壬","申")]]

    # Fix both the day pillar and the multiset of the other three stem/branch
    # glyphs. Look for actual dates, safely inside the 酉 month.
    positions = [(2011,"辛卯","丁酉","辰"),(1951,"辛卯","丁酉","辰"),
                 (1988,"戊辰","辛酉","卯"),(1928,"戊辰","辛酉","卯")]
    histories = []
    for year, yp, mp, hour in positions:
        inside = {}
        for offset in range(27):
            civil = date(year, 9, 9) + timedelta(days=offset)
            obs = sxtwl.fromSolar(civil.year, civil.month, civil.day)
            dp = day_ganzhi_by_jdn(gregorian_to_jdn(civil.year, civil.month, civil.day))[0]
            if as_pillar(obs.getMonthGZ()) == mp and dp[0] == "甲":
                assert as_pillar(obs.getYearGZ()) == yp and as_pillar(obs.getDayGZ()) == dp
                inside[dp] = {"date":civil.isoformat(), "pillars":[yp, mp, dp, hour_pillar(dp[0], hour)]}
        histories.append(inside)
    matches = []
    for a, b in product(histories[:2], histories[2:]):
        for day in sorted(a.keys() & b.keys()):
            left, right = a[day], b[day]
            assert sorted("".join(left["pillars"])) == sorted("".join(right["pillars"]))
            matches.append([left, right])
    only_month = None
    for day in range(7, 25):
        trial = sxtwl.fromSolar(1989, 2, day)
        dp = as_pillar(trial.getDayGZ())
        if dp[0] == "辛":
            assert as_pillar(trial.getYearGZ()) == "己巳" and as_pillar(trial.getMonthGZ()) == "丙寅"
            only_month = {"date":[1989,2,day], "pillars":["己巳","丙寅",dp,hour_pillar(dp[0],"未")],
                          "without_month_stem":"甲", "with_month_stem":"丙",
                          "tengod_change":[shishen(dp[0],"甲"),shishen(dp[0],"丙")]}
            break
    return {"partial_examples":cases, "count_collision_witnesses":matches, "only_month_stem_exposed":only_month}


def zhenquan_scope(day, monthly_branch, natal_stems, natal_branches, luck_stem=None, luck_branch=None):
    """Apply the declared chapter 26 examples to an explicit partial inputs domain."""
    stems, branches = set(natal_stems), set(natal_branches) | {monthly_branch}
    transformed_branches = branches | ({luck_branch} if luck_branch else set())
    if (day, monthly_branch) == ("丁", "辰") and "壬" in stems:
        frame = "官已取，候辰水局完成"
        if luck_stem == "戊":
            checked = "甲" in stems
            effect = "辰藏戊透变为伤，甲制戊存官" if checked else "辰藏戊透变为伤，伤官见官"
            return [frame, "变格", effect, "本条救应" if checked else "本条忌"]
        if {"申", "子", "辰"} <= transformed_branches and not {"申", "子", "辰"} <= branches:
            return [frame, "成格", "补齐申子辰而会官", "其他败格条件另核"]
        return [frame, "原框架", "壬已透，未见本章完成条件", "未断全局"]
    if (day, monthly_branch) == ("乙", "辰") and not stems & {"壬", "癸"}:
        supports = {"申", "子"} & branches
        if len(supports) == 2:
            frame = "支中印局已会，干未透"
            if luck_stem in ("壬", "癸"):
                return [frame, "成格", "印在运中透清", "其他败格条件另核"]
            return [frame, "原框架", "印伏待透", "未断全局"]
        if len(supports) == 1:
            return ["只有申、子之一", "读法分歧", "全会口径不以印局论，宽读须另验", "未断全局"]
    if (day, monthly_branch) == ("壬", "亥") and "己" in stems and not {"亥", "卯", "未"} <= branches:
        frame = "建禄用官"
        if {"亥", "卯", "未"} <= transformed_branches:
            checked = bool(stems & {"庚", "辛"})
            return [frame, "变格", "亥卯未会伤，金能制木" if checked else "亥卯未会伤，官受制",
                    "本条救应" if checked else "本条忌"]
        return [frame, "原框架", "未会木", "未断全局"]
    if (day, monthly_branch) == ("壬", "午") and "己" not in stems and luck_stem == "己":
        checked = "甲" in stems
        return ["午中己官待透", "成格", "己官透而本命甲干介入" if checked else "己官透",
                "原条成而不喜" if checked else "其他败格条件另核"]
    return ["章法外", "拒判", "缺适用规则", "未断全局"]


def reconstruct_sections():
    seeds = [
        ("丁辰运补水局", "丁", "辰", "壬", "申辰", "庚", "子"),
        ("丁辰申而未补子", "丁", "辰", "壬", "申辰", "庚", "戌"),
        ("乙辰运透会印", "乙", "辰", "辛丙", "申子辰", "壬", "寅"),
        ("乙辰半会是否许可", "乙", "辰", "辛丙", "子辰", "壬", "寅"),
        ("丁辰戊伤官", "丁", "辰", "壬", "辰", "戊", "戌"),
        ("丁辰甲救戊伤", "丁", "辰", "壬甲", "辰", "戊", "戌"),
        ("壬亥逢运会伤", "壬", "亥", "己", "亥卯", "辛", "未"),
        ("壬亥命透庚救", "壬", "亥", "己庚", "亥卯", "辛", "未"),
        ("壬午成而不喜", "壬", "午", "甲", "午", "己", "巳"),
    ]
    return [{"id":name, "partial_input":[d, m, stems, branches, s, b],
             "natal":zhenquan_scope(d,m,stems,branches),
             "during":zhenquan_scope(d,m,stems,branches,s,b),
             "removing_luck":zhenquan_scope(d,m,stems,branches)} for name,d,m,stems,branches,s,b in seeds]


def zhang_juzheng():
    previous_jie = next(t.jd for t in sxtwl.getJieQiByYear(1525) if t.jqIndex == 9 and sxtwl.JD2DD(t.jd).Y == 1525)
    event_anchors = {"乡试中举":1540, "已见会试落第":1541, "首次中进士":1547,
                     "入阁":1567, "主政":1572, "父丧与夺情":1577, "卒于任内":1582}
    cases = []
    for lunar_day in (3,5):
        record = sxtwl.fromLunar(1525,5,lunar_day,False)
        civil_julian = (record.getSolarYear(), record.getSolarMonth(), record.getSolarDay())
        jd = julian_to_jdn(*civil_julian)
        yp, mp, dp = (as_pillar(f()) for f in (record.getYearGZ, record.getMonthGZ, record.getDayGZ))
        assert day_ganzhi_by_jdn(jd)[0] == dp
        assert month_pillar(yp[0],mp[1]) == mp
        ages = [(jd - 0.5 - previous_jie) / 3, (jd + 0.5 - previous_jie) / 3]
        hours = [hour_pillar(dp[0], branch) for branch in BRANCHES]
        officer = next(stem for stem in STEMS if shishen(dp[0],stem) == "正官")
        cycle = GANZHI.index(mp)
        annual = []
        for endpoint, year in event_anchors.items():
            # Range over the whole civil event year; exact days need no invented date.
            year_offset = year - 1525
            # Gregorian birth in June. The full civil year gives max/min age
            # within +/- 0.6 years of the same-date anniversary.
            ages_at_event = [year_offset - .6, year_offset + .6]
            starts = range(math.floor((ages_at_event[0] - ages[1]) / 10), math.floor((ages_at_event[1] - ages[0]) / 10) + 1)
            pass_in = [GANZHI[(cycle - 1 - step) % 60] for step in starts]
            liunian = GANZHI[(year - 4) % 60]
            annual.append({"endpoint":endpoint, "year":year, "liunian":liunian, "possible_dayun":pass_in,
                           "visible_officer_in_liunian":liunian[0] == officer,
                           "possible_visible_officer_in_luck_or_year":liunian[0] == officer or any(p[0] == officer for p in pass_in)})
        cases.append({"lunar_day":lunar_day, "julian":civil_julian, "proleptic_gregorian":jdn_to_gregorian(jd),
                      "year_month_day":[yp,mp,dp], "possible_hours":hours,
                      "mao_pillar_if_morning_assumption":hour_pillar(dp[0],"卯"),
                      "start_age_civil_minmax":ages, "zhengguan":officer,
                      "natal_month_hidden_tengods":{g:shishen(dp[0],g) for g in CANG[mp[1]]},
                      "annual_evidence":annual})
    return {"civil_clock":"既不用任一原断反择生日，也不从名臣结局倒推出生时。",
            "records":cases}


def zeng_guofan():
    lunar = sxtwl.fromLunar(1811,10,11,False)
    solar = date(lunar.getSolarYear(), lunar.getSolarMonth(), lunar.getSolarDay())
    yp, mp, dp = (as_pillar(f()) for f in (lunar.getYearGZ, lunar.getMonthGZ, lunar.getDayGZ))
    hp = hour_pillar(dp[0], "亥")
    assert solar == date(1811,11,26)
    jd = gregorian_to_jdn(solar.year, solar.month, solar.day)
    assert day_ganzhi_by_jdn(jd)[0] == dp and mp == month_pillar(yp[0], "亥")
    start = next(t.jd for t in sxtwl.getJieQiByYear(1811) if t.jqIndex == 21 and sxtwl.JD2DD(t.jd).Y == 1811)
    ages = [(jd + hour / 24 - 0.5 - start) / 3 for hour in (21,23)]
    # A broad spring window uses a consistent age unit and avoids estimating a day from biography.
    years = [(1835, "会试未中"), (1836, "会试再未中"), (1838, "首次中进士")]
    rows = []
    officer = next(stem for stem in STEMS if shishen(dp[0],stem) == "正官")
    for year, result in years:
        date_ages = [(date(year,month,day)-solar).days / 365.2425 for month,day in ((3,1),(6,30))]
        first = math.floor((date_ages[0] - ages[1]) / 10)
        last = math.floor((date_ages[1] - ages[0]) / 10)
        luck = [GANZHI[(GANZHI.index(mp) - 1 - k) % 60] for k in range(first, last + 1)]
        annual = GANZHI[(year - 4) % 60]
        rows.append({"year":year, "event":result, "annual":annual, "luck":luck,
                     "visible_officer_in_luck_or_year":annual[0] == officer or any(p[0] == officer for p in luck),
                     "annual_branch_opposes_natal_day":(BRANCHES.index(annual[1]) - BRANCHES.index(dp[1])) % 12 == 6})
    return {"birth_gregorian":solar.isoformat(), "pillars":[yp,mp,dp,hp], "age_at_first_luck_estimate":ages,
            "zhengguan":officer, "spring_exam_records":rows}


def main():
    cmd = argparse.ArgumentParser()
    cmd.add_argument("output", type=Path)
    args = cmd.parse_args()
    data = {"positions":positions_stem_audit(), "chapter26":reconstruct_sections(),
            "zhang":zhang_juzheng(), "zeng":zeng_guofan()}
    args.output.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
