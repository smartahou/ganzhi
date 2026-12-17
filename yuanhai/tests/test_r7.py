# -*- coding: utf-8 -*-
"""R7 跨篇反例。合成盘只验证结构，实历盘由排盘器生成。"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools import enum_state_space, verify_coverage
from engine import (canggan, calendar, congrong, engine, geju_life_death, heju, paipan, rules,
                    tege, tuiyan)


def chart(pillars):
    return paipan.build_chart_from_pillars(pillars.split())


def patterns(pillars):
    return {x["格"]: x for x in tege.detect(chart(pillars))}


def step(chain, name):
    return next(s["finding"] for s in chain["chain"] if s["step"] == name)


class TestRootAndSupport(unittest.TestCase):
    def test_four_stores_are_not_four_strong_roots(self):
        # YH-P-092 只给乙日与四支。此为排盘可达的构造，非书中生辰。
        pc = calendar.pillars_from_datetime(1976, 10, 10, 2)
        p = [pc[k + "_gz"] for k in ("year", "month", "day", "hour")]
        self.assertEqual(p, ["丙辰", "戊戌", "乙未", "丁丑"])
        res = congrong.cong_ge(paipan.build_chart_from_pillars(p))
        root = res["无根判定"]
        self.assertFalse(root["无根"])  # 保留全藏干口径
        self.assertEqual(root["本气根支"], [])
        self.assertEqual(root["中气根支"], ["辰"])
        self.assertEqual(root["余气根支"], ["未"])
        self.assertIn("欠定", root["依据"])
        self.assertEqual(res["从格三态"]["从财"]["状态"], "条件不足")
        self.assertFalse(res["破格项"])

    def test_count_alone_never_implies_break(self):
        for p in ("甲子 丙寅 甲辰 丙寅", "甲寅 戊辰 甲申 戊辰"):
            r = rules.rule_cong_ge(chart(p))
            self.assertEqual(r["status"], "not_triggered")
            self.assertNotIn("破格主凶", str(r["checks"]))

    def test_support_is_not_a_root_but_limits_count_only_reading(self):
        for p in ("戊戌 戊戌 甲申 戊戌", "癸巳 戊午 甲戌 己巳", "甲午 戊午 甲戌 己巳"):
            r = congrong.cong_ge(chart(p))
            self.assertTrue(r["无根判定"]["无根"])
            self.assertFalse(any(c["成立"] for c in r["从格候选"]))
            self.assertEqual(r["从格三态"]["从财"]["状态"], "条件不足")
        self.assertIn("弃命从财格", rules.rule_cong_ge(chart("戊午 戊午 甲戌 己巳"))["conclusion"])

    def test_counterfactual_override_does_not_also_break(self):
        cg = congrong.cong_ge(chart("乙亥 己巳 乙酉 己丑"), day_root_counts=0)
        self.assertFalse(cg["破格项"])
        self.assertTrue(cg["无根判定"]["无根"])

    def test_conflict_reaches_report_and_chain(self):
        p = ["己巳", "己巳", "甲子", "己巳"]
        rep = engine.analyze_pillars(*p)
        self.assertTrue(any(c["rule_id"] == "R-CG-01" and "化气" in str(c)
                            for c in rep["conflicts"]))
        competition = step(tuiyan.build_chain(p), "取格候选")["格局竞争"]
        self.assertIsInstance(competition, list)
        self.assertTrue(any("化气近似线索" in item for item in competition))
        plain = engine.analyze_pillars("甲子", "丙寅", "甲辰", "丙寅")
        self.assertFalse(any(c["rule_id"] == "R-CG-01" for c in plain["conflicts"]))


class TestNamedPatterns(unittest.TestCase):
    def test_hour_is_not_any_other_zi(self):
        self.assertNotIn("子遥巳格", patterns("甲子 丙寅 甲子 丙寅"))
        self.assertIn("子遥巳格", patterns("甲子 丙寅 甲子 甲子"))
        self.assertNotIn("六阴朝阳格", patterns("辛丑 辛卯 辛卯 甲子"))

    def test_gong_pairs_are_directional_and_unresolved(self):
        for p in ("甲子 辛丑 甲寅 甲子", "丙寅 庚子 戊申 戊午",
                  "壬子 甲辰 己未 己巳", "戊子 甲寅 戊辰 戊午"):
            c = patterns(p)["拱禄拱贵"]
            self.assertFalse(c["成立"])
            self.assertTrue(c["欠定"])
            self.assertFalse(c["破格"])
        self.assertNotIn("拱禄拱贵", patterns("甲子 丙寅 甲子 丙寅"))

    def test_month_sha_counts_branches_not_stems(self):
        # 月支申藏庚，年干另透庚，不是第二个地支。
        one = patterns("庚子 甲申 甲午 丙子")["月上偏官格"]
        self.assertTrue(one["成立"])
        two = tege.tege_profile(chart("壬辰 甲辰 壬子 庚子"))
        self.assertIn("月上偏官格", two["欠定"])
        self.assertNotIn("月上偏官格", two["破格"])
        self.assertNotIn("月上偏官格", two["成立"])

    def test_insufficient_strength_does_not_mean_broken(self):
        p = "甲子 丙子 甲午 庚午"
        c = patterns(p)["时上一位贵格"]
        self.assertFalse(c["成立"])
        self.assertTrue(c["欠定"])
        self.assertFalse(c["破格"])
        t = rules.rule_tege(chart(p))
        row = next(x for x in t["checks"] if "时上一位贵" in x["desc"])
        self.assertTrue(row["result"].startswith("欠定"))

    def test_broken_triad_not_presented_as_formed(self):
        for first in ("庚寅", "庚午", "庚戌"):
            p = first + " 甲申 庚子 庚辰"
            self.assertTrue(patterns(p)["井栏叉格"]["破格"])
            s5 = step(tuiyan.build_chain(p.split()), "取格候选")
            candidates=[g for g in s5["格候选集"] if g["格候选"].startswith("会局：")]
            self.assertTrue(candidates)
            self.assertTrue(all(g["旧无冲口径"] is False and g["实际成格"]=="欠定"
                                and "有冲竞争待辨" in g["格候选"] for g in candidates))
        self.assertTrue(patterns("庚辰 甲申 庚子 庚辰")["井栏叉格"]["成立"])

    def test_hui_sha_does_not_imply_he_sha(self):
        s7 = step(tuiyan.build_chain("乙丑 辛巳 乙酉 己亥".split()), "病药·救应")
        self.assertNotIn("合杀为贵", str(s7))
        s7 = step(tuiyan.build_chain("辛丑 乙未 乙卯 丙子".split()), "病药·救应")
        self.assertIn("合杀", str(s7))
        self.assertIn("辛", str(s7))

    def test_any_sha_is_considered_even_with_more_guan(self):
        s8 = step(tuiyan.build_chain("辛酉 庚寅 甲子 丙寅".split()), "用神·去留")
        self.assertIn("制杀", s8["主导"])


class TestYin(unittest.TestCase):
    def test_indirect_wealth_not_always_poyin(self):
        # 论印綬的“无财星”例。寅中戊是余气。
        ch = chart("癸亥 癸亥 甲寅 甲子")
        self.assertFalse(any(r["病根"] == "印綬见财" for r in
                             geju_life_death.geju_life_death(ch)["原局病根"]))
        self.assertFalse(any(x["desc"] == "用神印被破"
                             for x in rules.rule_yongshen_guard(ch)["checks"]))

    def test_luck_can_bring_wealth_without_rewriting_natal_chart(self):
        ch = chart("己卯 丁卯 丙辰 壬辰")
        run = geju_life_death.geju_life_death
        base = run(ch, None, "癸亥")
        annual = run(ch, "庚申", "癸亥")
        self.assertEqual(base["原局病根"], annual["原局病根"])
        def poyin(result):
            return [x for x in result["岁运触发"]["引动病根"] if "破印" in x["病根"]]
        self.assertFalse(poyin(base))
        self.assertFalse(poyin(run(ch, "壬子", "癸亥")))
        self.assertFalse(poyin(run(chart("己卯 丁巳 丙辰 壬辰"), "庚申", "癸亥")))
        self.assertIn("庚申", str(poyin(annual)))
        self.assertIn("流年", str(poyin(annual)))
        self.assertIn("偏财", str(poyin(annual)))
        self.assertIn("YH-P-023", str(poyin(annual)))
        self.assertIn("破印", rules.rule_geju_life_death(ch, "庚申", "癸亥")["conclusion"])

    def test_no_rescue_text_or_jiecai_does_not_count_as_bijian(self):
        for hour, rescue in (("戊辰", False), ("乙丑", False), ("甲子", True)):
            ch = chart("戊辰 丙子 甲子 " + hour)
            r = geju_life_death.geju_life_death(ch, "戊午", "己巳")
            d = next(x for x in r["岁运触发"]["引动病根"] if x["病根"] == "印綬见财")
            self.assertEqual(r["救应"]["柱有比肩"], rescue)
            self.assertEqual("有救" in d["级别"], rescue)


class TestTraceAndPresence(unittest.TestCase):
    def test_zhongqi_is_position_only(self):
        for minute, after in [(42, False), (44, True)]:
            rep = engine.analyze(2024, 9, 22, 20, minute)
            position = rep["input"]["jie_ctx"]["zhongqi"]
            self.assertEqual(position["name"], "秋分")
            self.assertEqual(position["after"], after)
            r = next(x for x in rep["rules"] if x["rule_id"] == "R-YL-01")
            self.assertIn("YH-A-026", r["algorithm_ids"])
            self.assertIn("秋分后" if after else "秋分前", str(r["checks"]))
        self.assertIn("中气前后欠定", str(rules.rule_yueling_tigang(chart("甲子 癸酉 甲午 丙寅"))))

    def test_partial_specs_show_real_checks(self):
        ch = chart("癸亥 癸亥 甲寅 甲子")
        lq = rules.rule_liuqin(ch)
        self.assertIn("偏财=余气", str(lq["checks"]))
        self.assertIn("YH-A-019", lq["algorithm_ids"])
        self.assertIn("YH-A-023", rules.rule_cong_ge(ch)["algorithm_ids"])
        self.assertIn("会局必要读法", str(rules.rule_cong_ge(ch)["checks"]))
        self.assertIn("YH-A-030", rules.rule_yongshen_guard(ch)["algorithm_ids"])
        self.assertIn("YH-P-082/088", str(rules.rule_yongshen_guard(ch)["checks"]))

    def test_dayun_cannot_backfill_natal_triad(self):
        p = "癸未 乙卯 甲子 己巳".split()
        base = tuiyan.build_chain(p)
        transit = tuiyan.build_chain(p, dayun_ganzhi="辛亥", liunian_ganzhi="辛酉")
        for name in ("取格候选", "刑冲会合"):
            self.assertEqual(step(base, name), step(transit, name))
        items = step(transit, "岁运引动")["并入岁运后会局"]
        self.assertTrue(any(i["局"] == "亥卯未局" and not i["成局"] for i in items))

    def test_competing_year_readings(self):
        p = ("己卯", "丁卯", "丙辰", "壬辰")
        r = engine.analyze_pillars(*p, liunian_ganzhi="庚申", dayun_ganzhi="癸亥")
        self.assertTrue(any("R-TS-01" in str(c) and "R-GJ-01" in str(c) for c in r["conflicts"]))
        r = engine.analyze_pillars(*p, dayun_ganzhi="癸亥")
        self.assertFalse(any("R-TS-01" in str(c) for c in r["conflicts"]))

    def test_hidden_officer_and_killer_do_not_both_show(self):
        for first, expected in [("甲申", "藏官；藏杀"), ("辛酉", "露官；藏杀")]:
            p = (first + " 甲申 甲午 丁酉").split()
            month = step(tuiyan.build_chain(p), "月令提纲")
            self.assertIn(expected, month["官星纯杂"])
            self.assertNotIn("得令（克我", month["月令关系"])

    def test_day_master_is_not_its_own_visible_peer(self):
        trace = tuiyan.build_chain("辛酉 庚寅 甲午 丁酉".split())
        self.assertIn("元无", step(trace, "月令提纲")["元有/元无"])
        self.assertNotIn("月令透干：比肩", str(step(trace, "取格候选")))
        trace = tuiyan.build_chain("甲寅 丙寅 甲午 丁酉".split())
        self.assertIn("月令透干：比肩", str(step(trace, "取格候选")))


class TestStudyControls(unittest.TestCase):
    def test_root_sensitivity_changes_only_the_depth(self):
        self.assertEqual(enum_state_space.HIDDEN,
                         {b: h["derived_order"] for b, h in canggan.HIDDEN.items()})
        series = enum_state_space.root_sensitivity()
        for key, expected in (("全藏", (9860, 0, 0)), ("本中气", (18785, 288, 48)),
                              ("仅本气", (44096, 1056, 264))):
            row = series[key]
            self.assertEqual((row["无根"], row["受冲会局"], row["受冲官杀局"]), expected)

    def test_source_backlinks_and_repeated_cases(self):
        report = verify_coverage.build()
        self.assertFalse(report["consistency"]["problems"])
        self.assertEqual(len(report["case_to_passage"]), report["summary"]["cases"])
        self.assertEqual(report["case_to_passage"]["C-YH-021"], "YH-P-095")
        self.assertIn("C-YH-015", report["incomplete_cases"])
        self.assertIn(["C-YH-009", "C-YH-020"], report["same_chart_groups"])
        self.assertEqual(report["summary"]["distinct_complete_charts"],
                         report["summary"]["complete_cases"] -
                         sum(len(group) - 1 for group in report["same_chart_groups"]))

    def test_book_cases_preserve_both_the_combination_and_the_clash(self):
        # 只锁定可复核的地支关系，不把某一破局假说写成测试真值。
        with open(os.path.join(verify_coverage.KB, "cases", "cases.json"), encoding="utf-8") as f:
            rows = {c["id"]: c for c in json.load(f)["cases"]}

        def case(n):
            return paipan.build_chart_from_pillars(rows["C-YH-%03d" % n]["pillars"])

        wealth = heju.heju_profile(case(6))
        self.assertTrue(wealth["会财"])
        self.assertIn({"冲": "丑未"}, wealth["六冲"])
        self.assertIn("推导", rules.rule_heju(case(6))["conclusion"])
        fire = heju.heju_profile(case(10))
        self.assertFalse(fire["三合"])
        self.assertIn("寅午（缺戌）", str(fire["半合待考"]))
        natal = heju.heju_profile(case(12))
        self.assertTrue(natal["会官杀"])
        self.assertFalse(natal["六冲"])
        luck = heju.heju_profile(case(12), ["巳"])
        self.assertIn({"冲": "巳亥"}, luck["六冲"])
        self.assertTrue(luck["会官杀"])
        self.assertFalse(heju.detect_liuchong(case(21)))
        self.assertIn({"冲": "子午"}, heju.detect_liuchong(case(21), ["午"]))
