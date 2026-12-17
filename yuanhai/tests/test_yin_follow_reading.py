# -*- coding: utf-8 -*-
import unittest
from yuanhai.engine import paipan, congrong, tuiyan

class TestYinFollowReading(unittest.TestCase):
    def test_three_you_with_roots(self):
        c=paipan.build_chart_from_pillars("甲寅 癸酉 乙酉 乙酉".split())
        r=congrong.cong_ge(c)
        v=r["阴干从杀评注读法"]
        self.assertTrue(v["入口"])
        self.assertEqual(len(v["三支本气偏官"]),3)
        self.assertEqual(v["结构根"],["年藏甲"])
        self.assertTrue(v["透扶身"])
        self.assertEqual(v["实际成从"],"欠定")
        self.assertNotEqual(r["从格三态"]["从杀"]["状态"],"成立")

    def test_three_harmony_reading(self):
        c=paipan.build_chart_from_pillars("己巳 癸酉 乙丑 甲申".split())
        r=congrong.yin_follow_reading(c)
        self.assertTrue(r["入口"])
        self.assertTrue(r["官杀三合全字"])
        self.assertTrue(r["透扶身"])

    def test_no_universal_yang_exclusion(self):
        c=paipan.build_chart_from_pillars("甲午 丙寅 庚子 丙子".split())
        r=congrong.yin_follow_reading(c)
        self.assertFalse(r["入口"])
        self.assertEqual(r["实际成从"],"欠定")

    def test_chain_exposes_both_readings(self):
        chain=tuiyan.build_chain("甲寅 癸酉 乙酉 乙酉".split())["chain"]
        s=next(x["finding"] for x in chain if x["step"]=="取格候选")
        self.assertTrue(s["阴干从杀评注读法"]["入口"])
        self.assertEqual(s["实际成破"],"欠定")

if __name__=="__main__":
    unittest.main()
