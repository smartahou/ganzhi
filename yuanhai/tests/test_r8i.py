import unittest
from yuanhai.engine import paipan, rules, tuiyan


class TestQiTendencyIntegration(unittest.TestCase):
    def test_given_pillars_no_timestamp(self):
        chart = paipan.build_chart_from_pillars(["甲子", "庚午", "甲寅", "丙寅"])
        trace = rules.rule_yueling_tigang(chart)
        self.assertEqual(trace["month_depth"]["状态"], "欠定")
        self.assertEqual(trace["seasonal_tendency"][0]["长生"], "死")
        self.assertEqual(trace["seasonal_tendency"][0]["四季趋势"], "退气假说")

    def test_real_calendar_context(self):
        chart = paipan.build_chart(2024, 6, 21, 12, 0)
        ctx = chart["calendar_ctx"]["jie_ctx"]
        self.assertEqual(ctx["birth_jd"], chart["_pc"]["jd_birth"])
        r = rules.rule_yueling_tigang(chart)["month_depth"]
        self.assertEqual(r["状态"], "已计算")
        self.assertGreaterEqual(r["月内进度"], 0)
        self.assertLess(r["月内进度"], 1)
        self.assertEqual(r["中气位置"], "后" if ctx["zhongqi"]["after"] else "前")

    def test_chain_reports_same_data(self):
        c = tuiyan.build_chain(["甲子", "庚午", "甲寅", "丙寅"])
        s = next(x for x in c["chain"] if x["step"] == "月令提纲")
        self.assertEqual(s["finding"]["月内时间"]["状态"], "欠定")
        self.assertIn("假说", s["certainty"])


if __name__ == "__main__":
    unittest.main()
