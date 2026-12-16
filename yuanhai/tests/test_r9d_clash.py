# -*- coding: utf-8 -*-
import unittest
from yuanhai.engine import heju, paipan, tuiyan


class TestClashScope(unittest.TestCase):
    def profile(self, gzs, extra=None):
        return heju.heju_profile(paipan.build_chart_from_pillars(gzs), extra)

    def test_c006_group_despite_clash(self):
        r = self.profile(["辛丑","丁酉","丁巳","丁未"])
        s = r["冲合权限"]
        g = next(x for x in s["会局竞争"] if x["局"] == "巳酉丑局")
        self.assertEqual(g["成员载体"], [0,1,2])
        self.assertTrue(any(x["两载体"] == [0,3] for x in g["冲对"]))
        self.assertTrue(g["全字齐"])
        self.assertFalse(g["旧无冲口径"])
        self.assertEqual(g["实际破局"], "欠定")

    def test_two_zi_preserve_both_pairs(self):
        s = self.profile(["丙子","辛卯","丙子","辛卯"], ["午"])["冲合权限"]
        self.assertEqual([x["两载体"] for x in s["结构冲对"]], [[0,4],[2,4]])
        e, = s["重复冲例外"]
        self.assertEqual(e["两同支"], [0,2])
        self.assertIn("YH-P-095", e["竞争"])

    def test_two_yin_scope(self):
        s = self.profile(["甲寅","丙寅","甲申","丙子"])["冲合权限"]
        self.assertEqual(len(s["结构冲对"]), 2)
        self.assertEqual(s["重复冲例外"][0]["冲对"], "寅申")

    def test_no_overgeneralization(self):
        s = self.profile(["丁卯","癸卯","丁酉","丙午"])["冲合权限"]
        self.assertEqual(len(s["结构冲对"]), 2)
        self.assertEqual(s["重复冲例外"], [])

    def test_unopposed_not_proof(self):
        s = self.profile(["甲申","丙子","甲辰","丁卯"])["冲合权限"]
        g = next(x for x in s["会局竞争"] if x["局"] == "申子辰局")
        self.assertTrue(g["旧无冲口径"])
        self.assertEqual(g["实际成局"], "欠定")

    def test_chain(self):
        r = tuiyan.build_chain(["辛丑","丁酉","丁巳","丁未"])
        s = next(x for x in r["chain"] if x["step"] == "刑冲会合")
        self.assertTrue(s["finding"]["冲合权限"]["会局竞争"])
