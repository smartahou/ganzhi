"""跨书试判与原典推演隔离，交运年各段使用各自的大运。"""
import unittest

from yuanhai.engine import experimental_r48 as r48, experimental_r49 as r49, tuiyan
from yuanhai.server import present_payload


class TestCrossBookPresentation(unittest.TestCase):
    def test_chain_keeps_strict_and_whole_chart_separate(self):
        p = "甲寅 庚午 戊戌 壬子".split()
        chain = tuiyan.build_chain(p)
        self.assertEqual(chain["whole_analysis"], r48.assess(p))
        self.assertEqual(chain["cross_book_analysis"], r49.assess(p))
        self.assertEqual(chain["cross_book_analysis"]["阶段"][0]["试判"], r49.HARM)
        steps = {s["step"]: s["finding"] for s in chain["chain"]}
        self.assertEqual(steps["取格候选"]["实际成破"], "欠定")
        self.assertEqual(steps["用神·去留"]["局部取用裁决"]["实际用神"], "欠定")

    def test_pillars_only_do_not_imply_a_calendar_intersection(self):
        p = "己卯 丁卯 丙辰 壬辰".split()
        chain = tuiyan.build_chain(p, dayun_ganzhi="癸亥", liunian_ganzhi="庚申")
        view = present_payload({"mode": "pillars", "pillars": p, "dayun_ganzhi": "癸亥",
                                "liunian_ganzhi": "庚申"})["presentation"]
        expected = r49.assess(p, "癸亥", "庚申")
        self.assertEqual(expected["阶段"][0], r49.assess(p)["阶段"][0])
        for output in (chain, view):
            self.assertEqual(output["cross_book_analysis"], expected)
            self.assertEqual(output["whole_analysis"], r48.assess(p, "癸亥", "庚申"))

    def test_each_intersection_recomputed(self):
        view = present_payload({"date": "1525-05-28", "time": "10:00", "gender": "M",
                                "liunian_year": 1562})["presentation"]
        parts = view["annual_segments"]["运段"]
        self.assertEqual([s["大运"] for s in parts], ["戊寅", "丁丑"])
        self.assertTrue(view["cross_book_analysis"]["选运相交"])
        self.assertEqual(view["cross_book_analysis"]["阶段"][-1]["运"], view["dayun_gz"])
        for s in parts:
            inputs = view["pillars"], s["大运"], view["year_gz"]
            self.assertEqual(s["跨书实验"], r49.assess(*inputs))
            self.assertEqual(s["整盘取象"], r48.assess(*inputs))
        self.assertEqual([s["跨书实验"]["阶段"][-1]["试判"] for s in parts],
                         [r49.HARM, r49.UNKNOWN])

    def test_disjoint_choice_does_not_override_real_segments(self):
        view = present_payload({"date": "1525-05-28", "time": "10:00", "gender": "M",
                                "liunian_year": 1561, "dayun_index": 3})["presentation"]
        selected = view["cross_book_analysis"]
        self.assertFalse(selected["选运相交"])
        self.assertIn("仅作假设", selected["选运说明"])
        self.assertEqual(selected["阶段"][-1]["运"], "丁丑")
        part, = view["annual_segments"]["运段"]
        self.assertEqual(part["跨书实验"], r49.assess(view["pillars"], "戊寅", view["year_gz"]))
