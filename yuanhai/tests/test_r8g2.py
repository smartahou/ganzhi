import unittest
from yuanhai.engine import huagi, rules


class TestHuaCompetitionIntegration(unittest.TestCase):
    def chart(self, stems):
        return {"pillars": [{"stem": s, "branch": b} for s, b in zip(stems, "子辰寅午")],
                "day_master": {"stem": stems[2]}}

    def test_exclusions(self):
        for stems in ("甲己甲丙", "乙己甲丙"):
            c = huagi.huagi_profile(self.chart(stems))["化气候选"][0]
            self.assertTrue(c["近似真化基线"])
            self.assertFalse(c["真化候选"])
            self.assertTrue(c["竞争条件"]["原文排除线索"])
            tr = rules.rule_huagi(self.chart(stems))
            self.assertTrue(any(x["desc"].startswith("化合竞争") for x in tr["checks"]))

    def test_clear(self):
        c = huagi.huagi_profile(self.chart("丙己甲丙"))["化气候选"][0]
        self.assertTrue(c["真化候选"])
        self.assertFalse(c["竞争条件"]["原文排除线索"])
