"""R54 试验的约束与反例。"""
import json
import unittest
from itertools import product

from yuanhai.engine import calendar, functional_scope as f
from yuanhai.tools import r54_audit as audit, r54_private


class FunctionalTests(unittest.TestCase):
    def test_no_reach_without_positions_or_directed_attack(self):
        for stems in ({"年": "癸", "时": "戊"}, {"年": "癸", "月": "甲", "日": "丙", "时": "甲"}):
            with self.assertRaises(ValueError):
                f.reach(stems, "时", "年")
        with self.assertRaises(ValueError):
            f.reach(dict(年="癸", 月="戊"), "年", "月")

    def test_mediators_have_different_jobs(self):
        a = audit.trial("丙", "己癸", "癸辛己")
        b = audit.trial("辛", "壬丙", "壬戊丙")
        self.assertEqual(a["转生"], ["月辛"])
        self.assertFalse(a["制施者"])
        self.assertEqual(b["制施者"], ["月戊"])
        self.assertFalse(b["转生"])
        self.assertTrue(a["可直达"]["只制"])
        self.assertFalse(b["可直达"]["只制"])

    def test_day_is_not_automatically_a_wall(self):
        row = audit.trial("丙", "戊癸", "甲癸戊")
        self.assertTrue(row["兼合"])
        self.assertFalse(row["可直达"]["紧邻柱"])
        self.assertTrue(row["可直达"]["制或通"])

    def test_bounds_and_variants(self):
        result = audit.orders()
        self.assertEqual(result["不见位置最多符合"], 5)
        self.assertEqual(len(result["对读"]), 8)
        for mode in ("隔即阻", "制或通", "日亦可隔"):
            self.assertFalse(result["各法失配"][mode])
            for alt in result["改读另算"].values():
                self.assertTrue(alt[mode])

    def test_direct_reversal_without_reversing_the_attack(self):
        a, b = (f.interrupt(day, "戊", "癸", "丁", "辛") for day in "甲乙")
        self.assertEqual(a["假定失效"], b["假定失效"])
        self.assertEqual(a["可能恢复"], b["可能恢复"])
        self.assertEqual([a["末端十神"], b["末端十神"]], ["正官", "偏官"])
        self.assertNotEqual(a["若无别救"], b["若无别救"])
        with self.assertRaises(ValueError):
            f.interrupt("甲", "甲", "癸", "丁", "辛")
        with self.assertRaises(ValueError):
            f.interrupt("甲", "戊", "癸", "乙", "辛")

    def test_positions_not_glyphs(self):
        p = "壬寅 丁未 丙寅 壬辰".split()
        h = f.inspect(p)
        self.assertEqual([r["两端"] for r in h["五合"]], [["年壬", "月丁"], ["月丁", "时壬"]])
        self.assertEqual(h["四柱"], p)

    def test_calendar_twins(self):
        r = audit.twins()
        self.assertTrue(r["旧表示相同"])
        self.assertEqual((r["旧法全相同的年柱数"], r["每柱比较选择数"]), (60, 32))
        a, b = [row["统一加入甲辰"] for row in r["对照"]]
        self.assertFalse(a["若只停外克"])
        self.assertEqual(b["若只停外克"][0]["受者"], "正官")
        self.assertEqual(a["若只停外生"][0]["受者"], b["若只停外生"][0]["受者"])

    def test_remote_failures(self):
        r = audit.remote()
        a, b = r["对读"][:2]
        self.assertEqual(a["四干及月支本气相对十神"], b["四干及月支本气相对十神"])
        self.assertNotEqual(a["原评论合"], b["原评论合"])
        self.assertTrue(all(r["各法失配"].values()))

    def test_root_is_not_a_guarantee(self):
        r = audit.other_books()
        self.assertEqual([x["id"] for x in r["不计分"]], ["r54-04", "r54-10"])
        self.assertEqual(r["论合失配"]["制或通"], ["r54-06"])
        self.assertEqual(r["仅原评论合时的仍用失配"]["有根保用"], ["r54-03", "r54-09"])

    def test_period_has_no_place_in_natal_order(self):
        p = "癸卯 辛酉 丙寅 己丑".split()
        h = f.inspect(p, "甲子", "甲辰")
        self.assertTrue(any(r["日干参与"] for r in h["五合"]))
        for r in h["五合"]:
            if any(e[0] in "运岁" for e in r["两端"]):
                self.assertIsNone(r["原局位置测试"])
        self.assertEqual(f.exposure(p, "甲辰", "甲子")["同一岁干已见"], ["运"])
        self.assertNotIn("日丙", f.exposure(p, "辛酉")["受合候选"])
        for args in [(None, None, "不限"), ("甲辰", None, "其他")]:
            with self.assertRaises(ValueError):
                f.exposure(p, *args)

    def test_all_modes_respect_alternate_actors(self):
        p = "己丑 癸酉 丙寅 戊戌".split()
        for y, mode in product(calendar.JIAZI[:10], f.MODES):
            h = f.exposure(p, y, mode=mode)
            for k in ("若只停外生", "若只停外克"):
                for edge in h[k]:
                    self.assertIn(edge["源"], h["受合候选"])
                    self.assertFalse(set(edge["其余同向"]) & set(h["受合候选"]))
        self.assertEqual(f.exposure(p, "甲辰", mode="不限")["若只停外克"][0]["其余同向"], ["时戊"])

    def test_local_cli_keeps_both_luck_periods(self):
        x = r54_private.run(dict(date="2000-01-01", time="12:00", gender="M", year=2018))
        self.assertEqual([r["运"] for r in x["后一年"]["运段"]], ["乙亥", "甲戌"])
        self.assertTrue(x["均有全年覆盖"])

    def test_bridge_is_insufficient_in_both_directions(self):
        for s in ("己亥 丙寅 甲寅 壬申", "庚申 戊寅 壬子 甲辰"):
            path, = f.food_routes(s.split())["原局印食"]
            r = path["偏印克食神"]
            self.assertTrue(r["转生"][0].startswith("日"))
            self.assertFalse(r["可直达"]["日亦可隔"])
            self.assertTrue(r["可直达"]["制或通"])

    def test_visible_and_hidden_wealth_are_distinct(self):
        h = f.food_routes("己亥 丙寅 甲寅 壬申".split())
        self.assertEqual(len(h["藏财"]), 3)
        self.assertEqual(h["透财"], [{"位置": "年己", "原局": True, "同字藏": [], "同类本气": []}])
        p = "庚申 戊寅 壬子 甲辰".split()
        self.assertEqual(f.food_routes(p)["透财"], [])
        self.assertEqual(f.food_routes(p)["藏财"], ["月丙中气"])
        item, = f.food_routes(p, year="丙午")["透财"]
        self.assertEqual(item["同字藏"], ["月丙"])
        self.assertEqual(item["同类本气"], ["岁丁"])
        self.assertFalse(item["原局"])

    def test_public_result_rebuilds(self):
        expected = json.loads((audit.DOCS/"r54_results.json").read_bytes())
        self.assertEqual(audit.run(), expected)
