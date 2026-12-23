"""关系维持只供研究，各段独立计算，不参与推演裁决与叙述。"""
import unittest
from unittest.mock import patch

from yuanhai.engine import continuity, tuiyan
from yuanhai.server import present_payload


class TestContinuityPresentation(unittest.TestCase):
    birth = {"date": "1525-05-28", "time": "10:00", "gender": "M"}

    def test_chain_keeps_research_out_of_judgments_and_narrative(self):
        p = "己卯 丁卯 丙辰 壬辰".split()
        periods = {"dayun_ganzhi": "癸亥", "liunian_ganzhi": "庚申"}
        chain = tuiyan.build_chain(p, **periods)
        result = chain["whole_strategy"].pop("关系维持")
        self.assertEqual(result, continuity.assess(p, "癸亥", "庚申"))
        self.assertEqual(result["阶段"][0], continuity.assess(p)["阶段"][0])
        with patch.object(continuity, "assess", return_value={"摘要": "仅作隔离测试"}):
            changed = tuiyan.build_chain(p, **periods)
        self.assertEqual(changed["whole_strategy"].pop("关系维持"), {"摘要": "仅作隔离测试"})
        self.assertEqual(chain, changed)

    def test_each_annual_segment_uses_its_own_luck(self):
        view = present_payload({**self.birth, "liunian_year": 1562})["presentation"]
        parts = view["annual_segments"]["运段"]
        self.assertEqual([part["大运"] for part in parts], ["戊寅", "丁丑"])
        for part in parts:
            expected = continuity.assess(view["pillars"], part["大运"], view["year_gz"])
            self.assertEqual(part["全局取舍"]["关系维持"], expected)
        self.assertEqual(view["whole_strategy"]["关系维持"],
                         continuity.assess(view["pillars"], view["dayun_gz"], view["year_gz"]))

    def test_disjoint_selection_is_hypothetical_only_for_selected_luck(self):
        view = present_payload({**self.birth, "liunian_year": 1561, "dayun_index": 3})["presentation"]
        selected = view["whole_strategy"]["关系维持"]
        self.assertEqual(selected["阶段"][-1]["运"], "丁丑")
        self.assertIn("仅作假设", selected["选运说明"])
        self.assertTrue(selected["摘要"].startswith(selected["选运说明"]))
        part, = view["annual_segments"]["运段"]
        self.assertEqual(part["大运"], "戊寅")
        self.assertEqual(part["全局取舍"]["关系维持"],
                         continuity.assess(view["pillars"], "戊寅", view["year_gz"]))
