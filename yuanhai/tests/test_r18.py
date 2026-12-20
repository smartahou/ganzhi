# -*- coding: utf-8 -*-
"""R18: 伤官见官轴五行分族假说 audit checks."""
import unittest


class TestR18(unittest.TestCase):
    def test_all_five_match(self):
        from yuanhai.tools import r18_audit as m
        d = m.run()
        self.assertEqual(d["评分"], {"吻合": 5})

    def test_family_coverage(self):
        from yuanhai.tools import r18_audit as m
        d = m.run()
        fams = {r["分族"] for r in d["端点"]}
        # L319 火土, A460/岳飞/P015 木火, P032 水木；金水/土金 暂无端点，注明为空白
        self.assertEqual(fams, {"火土", "木火", "水木"})
        self.assertEqual(len(d["全库伤官格分族"]), 5)

    def test_l319_family_and_side(self):
        from yuanhai.tools import r18_audit as m
        d = m.run()
        row = next(r for r in d["端点"] if r["id"] == "R18-01")
        self.assertEqual(row["分族"], "火土")
        self.assertEqual(row["预测"], "吉")

    def test_p015_m2_overrides(self):
        from yuanhai.tools import r18_audit as m
        d = m.run()
        row = next(r for r in d["端点"] if r["id"] == "R18-05")
        self.assertEqual(row["分族"], "木火")
        self.assertEqual(row["M2合杀"], [["辛", [("时", "丙")]]])


if __name__ == "__main__":
    unittest.main()
