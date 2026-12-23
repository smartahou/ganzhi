"""按问题比较两条解释，保留缺少区分条件的情形。"""
import unittest
from yuanhai.engine import whole_flow as flow


class TestFlow(unittest.TestCase):
    def test_same_month_and_day_but_only_one_exposed_fire_has_a_root(self):
        a,b = [flow.inspect(t.split()) for t in ("甲申 丙子 庚辰 戊寅", "己酉 丙子 庚辰 甲申")]
        self.assertTrue(a["所需透出"] and b["所需透出"])
        self.assertEqual(a["所需之根"], ["时寅"])
        self.assertEqual(b["所需之根"], [])
        self.assertEqual(a["若调候须有根"], ["木火"])
        self.assertEqual(b["若调候须有根"], b["顺势"])

    def test_unresolved_ties_cannot_be_used_to_select_a_winner(self):
        self.assertEqual(flow.compare({"木火": 2, "火土": 1}, {"木火": 1, "火土": 1}), 0)
        self.assertEqual(flow.compare({"木火": 1, "火土": 1}, {"木火": 2, "火土": 2}), -1)
        self.assertEqual(flow.compare(None, None), 0)
        self.assertEqual(flow.compare({"木火": 3}, {"土金": 0}), 0)

    def test_failed_default_not_reported_as_conclusion(self):
        r = flow.present("癸亥 乙卯 甲寅 乙亥".split(), "辛亥")
        self.assertEqual(r["裁决"], "未确立主次")
        self.assertIn("尚未分出主次", r["摘要"])
        self.assertNotIn("先看制印", r["摘要"])
        self.assertIn(r["主线"]["路线"], r["摘要"])
        self.assertIn(r["异解"]["路线"], r["摘要"])

    def test_hypothetical_change_does_not_rewrite_initial_evidence(self):
        p = "己酉 丙子 庚辰 甲申".split()
        a,b = flow.present(p), flow.present(p, "甲戌")
        self.assertEqual(a["顺逆对照"], b["顺逆对照"])
        self.assertEqual(a["证据"], b["证据"])
