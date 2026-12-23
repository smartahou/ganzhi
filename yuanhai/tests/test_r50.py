"""整盘解释必须先于行运，并能给出互相冲突的预期。"""
import unittest

from yuanhai.engine import experimental_r50 as m


class TestWholeStrategy(unittest.TestCase):
    def test_moving_between_direct_support_and_releasing_excess(self):
        # 都有财、有印、有官杀或食伤。整体依赖不同，财的方向能相反。
        for chart, wealth, expected in [
            ("壬戌 壬子 甲子 戊辰", "土", 1),
            ("甲申 乙亥 丙戌 庚寅", "金", 1),
            ("丙申 己亥 辛未 己亥", "木", 1),
            ("戊戌 甲子 丁未 庚戌", "金", 1),
            ("丁卯 甲辰 辛亥 癸巳", "木", -1)
        ]:
            r = m.assess(chart.split())
            self.assertEqual(r["主线"]["取向"][wealth], expected, chart)
            self.assertNotEqual(r["主线"]["取向"], r["异解"]["取向"])
            self.assertEqual(len(r["阶段"]), 1)

    def test_locked_initial_and_separate_increment(self):
        p = "戊戌 甲子 丁未 庚戌".split()
        r, d, y = m.assess(p), m.assess(p, "庚午"), m.assess(p, "庚午", "甲寅")
        for key in ("主线", "异解", "分歧运例", "证据"):
            self.assertEqual(r[key], y[key])
        self.assertEqual(y["阶段"][:2], d["阶段"])
        self.assertEqual(y["阶段"][-1]["年"], "甲寅")
        self.assertEqual(y["阶段"][-1]["主线"]["合计"],
                         d["阶段"][-1]["主线"]["合计"] + y["阶段"][-1]["主线"]["本段变化"])
        self.assertTrue(any("子午" in k for k in d["阶段"][-1]["主线"]["分项"]))
        self.assertIsNone(m.assess(p, year="甲寅")["阶段"][-1]["运"])

    def test_pairs_are_from_a_single_forward_or_reverse_sequence(self):
        p = "壬戌 壬子 甲子 戊辰".split()
        r = m.assess(p)
        self.assertTrue(r["分歧运例"])
        for v in r["分歧运例"]:
            a, b = v["主线偏取"], v["异解偏取"]
            order = m.dayun_module.dayun_sequence(p[1], v["方向"] == "顺", 12)
            self.assertTrue(a in order and b in order)
            i, j = [m.assess(p, k)["阶段"][-1] for k in (a,b)]
            self.assertGreater(i["主线"]["合计"], j["主线"]["合计"])
            self.assertLess(i["异解"]["合计"], j["异解"]["合计"])

    def test_new_group_only_once_and_no_natal_clash_counted_again(self):
        p = "壬戌 壬子 甲子 戊辰".split()
        stages = m.assess(p, "甲申", "戊申")["阶段"]
        self.assertTrue(any("申子辰" in k for k in stages[1]["主线"]["分项"]))
        self.assertFalse(any("申子辰" in k or "辰戌" in k for k in stages[2]["主线"]["分项"]))

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            m.assess(["甲子"])
        with self.assertRaises(ValueError):
            m.assess(["甲子"] * 4, "甲丑")

    def test_fresh_route_explains_reversal_but_does_not_change_primary(self):
        p = "丁卯 甲辰 辛亥 癸巳".split()
        r = m.assess(p, "辛丑")
        self.assertEqual(r["主线"]["路线"], "通关化杀")
        last = r["阶段"][-1]
        self.assertEqual(last["若重取"]["路线"], "食伤制杀")
        self.assertEqual(set(last["若重取"]["方向反转"]), {"土", "水"})
        self.assertEqual(last["主线"]["合计"], 2)
        self.assertIn("作用方向会反转", r["摘要"])

    def test_reading_belongs_to_the_same_chart(self):
        from yuanhai.tools import r50_read
        p = "壬戌 壬子 甲子 戊辰".split()
        form = r50_read.guide(p)["格式"]
        for key in ("主线", "异解"):
            form[key]["取象"] = "测试"
        form["反证"] = "测试"
        with self.assertRaises(ValueError):
            r50_read.compare(p, form)
        form["主线"]["取向"]["土"] = 1
        self.assertEqual(len(r50_read.compare(p, form)["顺逆各十二步"]), 24)
        with self.assertRaises(ValueError):
            r50_read.compare(p[::-1], form)
        form["主线"]["取向"]["土"] = True
        with self.assertRaises(ValueError):
            r50_read.compare(p, form)
