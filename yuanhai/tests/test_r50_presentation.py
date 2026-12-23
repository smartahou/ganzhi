"""整盘取舍在严格裁决外展示，交运年的各段按实际大运复算。"""
import unittest

from yuanhai.engine import whole_flow as r50, tuiyan
from yuanhai.server import present_payload


class TestWholeStrategyPresentation(unittest.TestCase):
    def test_chain_narrates_experiment_separately(self):
        p = "戊戌 甲子 丁未 庚戌".split()
        chain = tuiyan.build_chain(p)
        strategy = r50.present(p)
        self.assertEqual(chain["whole_strategy"], strategy)
        prefix = ("【整盘取象·实验假说】" + chain["whole_analysis"]["摘要"] + "。\n"
                  "【全局取舍·实验假说】" + strategy["摘要"])
        self.assertTrue(chain["narrative"].startswith(prefix))
        self.assertEqual(len(strategy["阶段"]), 1)
        strict = {s["step"]: s["finding"] for s in chain["chain"]}
        self.assertEqual(strict["取格候选"]["实际成破"], "欠定")
        self.assertEqual(strict["用神·去留"]["局部取用裁决"]["实际用神"], "欠定")

    def test_pillars_keep_the_supplied_periods(self):
        p = "己卯 丁卯 丙辰 壬辰".split()
        periods = {"dayun_ganzhi": "癸亥", "liunian_ganzhi": "庚申"}
        chain = tuiyan.build_chain(p, **periods)
        view = present_payload({"mode": "pillars", "pillars": p, **periods})["presentation"]
        expected = r50.present(p, "癸亥", "庚申")
        self.assertEqual(chain["whole_strategy"], expected)
        self.assertEqual(view["whole_strategy"], expected)
        self.assertNotIn("选运相交", expected)

    def test_transition_and_disjoint_selection(self):
        birth = {"date": "1525-05-28", "time": "10:00", "gender": "M"}
        for args, expected, intersects in [
            ({"liunian_year": 1562}, ["戊寅", "丁丑"], True),
            ({"liunian_year": 1561, "dayun_index": 3}, ["戊寅"], False),
        ]:
            with self.subTest(args=args):
                view = present_payload({**birth, **args})["presentation"]
                selected = view["whole_strategy"]
                self.assertEqual(selected["选运相交"], intersects)
                self.assertEqual(selected["阶段"][-1]["运"], view["dayun_gz"])
                if not intersects:
                    self.assertIn("仅作假设", selected["选运说明"])
                    self.assertIn("仅作假设", selected["摘要"])
                parts = view["annual_segments"]["运段"]
                self.assertEqual([s["大运"] for s in parts], expected)
                for part in parts:
                    actual = r50.present(view["pillars"], part["大运"], view["year_gz"])
                    self.assertEqual(part["全局取舍"], actual)
                    self.assertNotIn("仅作假设", actual["摘要"])
