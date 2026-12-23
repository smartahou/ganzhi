"""制伏路径、时序、边界和报告契约。"""
import json
import unittest

from yuanhai.engine import experimental_r45 as control, presentation

NARROW, OPEN = control.READINGS
EARLY = "癸酉 庚申 庚戌 丙子".split()
LATE = "癸酉 庚申 庚戌 丙戌".split()


class TestControl(unittest.TestCase):
    def test_same_day_different_timing(self):
        early = control.assess(EARLY)["分层"][0]
        late = control.assess(LATE, "壬戌", "甲子")
        self.assertTrue(early[OPEN]["时杀三处皆制候选"])
        self.assertFalse(early[NARROW]["时杀三处皆制候选"])
        self.assertEqual([len(s[OPEN]["制源"]) for s in late["分层"]], [2, 3, 4])
        self.assertEqual(late["原局G17"], {"H11": "旺", "H13": "旺"})
        a, b = late["变化"][OPEN]
        self.assertTrue(a["按源再制候选"] and a["按柱再制候选"] and a["运干明制"])
        self.assertTrue(a["原制受印后仍至少二源"])
        self.assertFalse(b["按源再制候选"] or late["变化"][NARROW][0]["按源再制候选"])
        self.assertFalse(control.assess(LATE, year="壬戌")["变化"][OPEN][0]["按源再制候选"])

    def test_arrival_does_not_hide_extra_killer(self):
        change = control.assess(LATE, "壬寅")["变化"][OPEN][0]
        self.assertIn("杀制同来", change["路径"])
        self.assertFalse(change["按源再制候选"])

    def test_previous_combination_is_not_absence_of_control(self):
        v = control.assess("戊午 戊午 戊午 甲寅".split(), "己未", "壬寅")
        self.assertTrue(v["分层"][1]["合杀"])
        self.assertIn("前阶段无食伤接入再添杀", v["变化"][OPEN][1]["路径"])

    def test_distinct_sources_not_columns(self):
        change = control.assess("丙子 己亥 戊辰 庚申".split(), "庚午")["变化"][OPEN][0]
        self.assertTrue(change["按源再制候选"])
        self.assertFalse(change["按柱再制候选"])

    def test_indirect_evidence(self):
        v = control.assess("甲午 丙寅 庚子 丙子".split(), "壬申")
        self.assertEqual(v["变化"][OPEN][0]["旧源新接入"], ["日本气癸", "时本气癸"])
        for k in control.READINGS:
            self.assertEqual(v["分层"][0][k]["分配"], "无食伤接入")
        self.assertEqual(v["分层"][1][NARROW]["分配"], "一源一杀不遍")
        self.assertEqual(v["分层"][1][OPEN]["遍制后净余区间"], [1, 1])
        self.assertCountEqual(v["分层"][1][OPEN]["本层新制"], ["大运透干壬", "大运中气壬"])

    def test_limited_pressure(self):
        v = control.assess("癸酉 己未 庚戌 丙子".split(), "壬戌")
        self.assertEqual(v["分层"][0][OPEN]["余源区间"], [1, 2])
        self.assertFalse(v["变化"][OPEN][0]["原制受印后仍至少二源"])

    def test_new_print_must_not_be_hidden_by_new_control(self):
        v = control.assess(LATE, "戊午")
        self.assertEqual(v["分层"][0][OPEN]["余源区间"], [2, 2])
        self.assertEqual(v["分层"][1][OPEN]["旧源在本层余源区间"], [1, 2])
        self.assertFalse(v["变化"][OPEN][0]["原制受印后仍至少二源"])
        v = control.assess(LATE, "戊子")
        self.assertEqual(v["分层"][1][OPEN]["余源区间"], [2, 3])
        self.assertFalse(v["变化"][OPEN][0]["原制受印后仍至少二源"])

    def test_do_not_convert_local_control_to_global_verdict(self):
        v = control.assess("甲申 丙寅 乙卯 辛巳".split())["分层"][0]
        self.assertEqual(v[OPEN]["明干一对一"], ["月透干丙", "时透干辛"])
        self.assertTrue(v[OPEN]["同对亦合"])
        self.assertEqual((len(v[NARROW]["制源"]), len(v[OPEN]["制源"])), (1, 3))
        self.assertFalse(v[OPEN]["多明制会局过制候选"])

    def test_trine_requires_three_branches(self):
        p = "丙戌 丙申 甲午 丙寅".split()
        v = control.assess(p)["分层"][0]
        self.assertEqual(v["食伤三合齐支"], ["寅午戌"])
        self.assertTrue(v[OPEN]["多明制会局过制候选"])
        p[2] = "甲子"
        self.assertFalse(control.assess(p)["分层"][0][OPEN]["多明制会局过制候选"])

    def test_dont_accumulate_luck(self):
        p = "丁亥 辛亥 丙申 庚寅".split()
        rows = control.succession(p, True)
        event, = [r for r in rows if r["接入"] == OPEN and r["前运"] == "己未"]
        self.assertTrue(event["原局未见官与合杀"] and event["后运添杀"])
        self.assertEqual(event["后运"], "庚申")
        self.assertFalse(event["后运仍有制源"] or event["后运另有合杀"])
        self.assertNotIn(event, control.succession(p, False))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            control.assess(EARLY, "甲丑")
        with self.assertRaises(ValueError):
            control.succession(EARLY, None)

    def test_wealth_and_kill_do_not_exclude_rescue(self):
        for p, d, y, paired, restored in [
                ("戊午 戊午 戊午 甲寅", "壬戌", "己亥", True, False),
                ("甲申 壬申 丙申 辛卯", "庚辰", "戊申", False, True),
                ("癸丑 辛酉 乙卯 癸未", "戊辰", "壬戌", False, False)]:
            _, phase, annual = control.assess(p.split(), d, y)["分层"]
            self.assertTrue(annual["本层添杀"] and annual["本层见财"])
            self.assertEqual(bool(annual["合杀"]), paired)
            for k in control.READINGS:
                self.assertFalse(phase[k]["制源"])
                self.assertEqual(bool(annual[k]["制源"]), restored)

    def test_presentation(self):
        r = presentation.build(LATE, gender="F", dayun_gz="壬戌")
        self.assertEqual(json.loads(json.dumps(r["control_analysis"])), control.assess(LATE, "壬戌"))
        item, = [v for v in r["findings"] if v["rule_id"] == "R45"]
        self.assertIn("原局2制1杀", item["statement"])
        self.assertEqual((item["status"], item["verdict"]), ("indeterminate", None))
