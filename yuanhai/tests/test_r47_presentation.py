"""R47 选择假说、分配界限和交运年在报告中彼此分开。"""
import json
import unittest

from yuanhai.engine import experimental_r47 as r47, experimental_r47b as r47b, presentation, tuiyan
from yuanhai.server import present_payload


def _finding(view):
    item, = (x for x in view["findings"] if x["rule_id"] == "R47")
    return item


class TestOfficerPresentation(unittest.TestCase):
    def test_s8_keeps_both_readings(self):
        for p, mixed in [("己卯 丁卯 丙辰 壬辰".split(), True), ("辛丑 乙未 乙卯 丙子".split(), False)]:
            chart = presentation.build(p)
            s8, = [s["finding"] for s in tuiyan.build_chain(p)["chain"] if s["step"] == "用神·去留"]
            self.assertEqual(chart["officer_analysis"]["各阶段"][0]["混见"], mixed)
            if mixed:
                self.assertIn("去杀留官", s8["去留候选"][0])
                self.assertIn("去官留杀", s8["去留候选"][0])
            else:
                self.assertEqual(s8["去留候选"], "无官杀混杂")
            f = _finding(chart)
            self.assertEqual((f["status"], f["level"], f["verdict"]), ("indeterminate", "实验假说", None))

    def test_one_actor_competes_for_two_targets(self):
        p = "壬辰 辛亥 己卯 己巳".split()
        view = presentation.build(p)
        stage, = view["officer_analysis"]["各阶段"]
        cap = stage["五合容量"]
        self.assertEqual(set(cap), {"双透", "目标先", "全部候选"})
        self.assertEqual(cap["双透"]["一对一上限"], 0)
        self.assertEqual(cap["目标先"]["同对兼克"], [["时中气庚", "日本气乙"]])
        all_edges = cap["全部候选"]
        self.assertCountEqual(all_edges["一源多目标"]["时中气庚"], ["日本气乙", "年中气乙"])
        self.assertEqual((all_edges["一对一上限"], all_edges["可达目标数"], all_edges["全覆盖最低单源上限"]),
                         (2, 3, 2))
        self.assertEqual(stage["优先对象"]["合去一处"], "并列")
        self.assertEqual(stage["优先对象"]["合去同类"], "正官")
        self.assertIn("合克重叠不重复计数", _finding(view)["statement"])

    def test_split_recomputes_short_window(self):
        response = present_payload({"date": "1525-05-28", "time": "10:00", "gender": "M", "liunian_year": 1562})
        self.assertNotIn("officer_analysis", response["report"])
        view = response["presentation"]
        selected = view["officer_analysis"]
        self.assertEqual(json.loads(json.dumps(selected)), selected)
        self.assertTrue(selected["选运相交"])
        parts = view["annual_segments"]["运段"]
        self.assertEqual([s["大运"] for s in parts], ["戊寅", "丁丑"])
        self.assertEqual(view["dayun_gz"], "戊寅")
        self.assertEqual(parts[1]["交集天数"], 154.891)
        for part in parts:
            expected = r47.assess(view["pillars"], part["大运"], view["year_gz"])
            for stage in expected["各阶段"]:
                stage["五合容量"] = r47b.capacity(stage)
            self.assertEqual(part["官杀去留"], expected)
        self.assertEqual([s["官杀去留"]["各阶段"][-1]["五合容量"]["全部候选"]["一对一上限"]
                          for s in parts], [5, 4])
        self.assertIn("丁丑运", _finding(view)["statement"])

    def test_disjoint_override_stays_out_of_year(self):
        v = present_payload({"date": "1525-05-28", "time": "10:00", "gender": "M",
                             "dayun_index": 3, "liunian_year": 1561})["presentation"]
        self.assertFalse(v["officer_analysis"]["选运相交"])
        self.assertEqual(v["officer_analysis"]["各阶段"][1]["干支"], "丁丑")
        actual, = v["annual_segments"]["运段"]
        self.assertEqual(actual["官杀去留"]["各阶段"][1]["干支"], "戊寅")
        text = _finding(v)["statement"]
        self.assertIn("无交集", text)
        self.assertIn("戊寅运约", text)
        self.assertNotIn("丁丑运约", text)

    def test_before_first_step_and_unchecked_year(self):
        v = present_payload({"date": "1990-05-20", "time": "12:00", "liunian_year": 1991})["presentation"]
        self.assertEqual(v["annual_segments"]["运段"], [])
        self.assertEqual([s["阶段"] for s in v["officer_analysis"]["各阶段"]], ["原局", "流年"])
        self.assertIn("未补大运", _finding(v)["statement"])
        p = presentation.build(v["pillars"], dayun_gz="己未", year_gz="辛未")
        self.assertNotIn("选运相交", p["officer_analysis"])
        self.assertIsNone(p["annual_segments"])
        self.assertNotIn("无交集", _finding(p)["statement"])

    def test_repeated_sources_and_hypothetical_degree(self):
        view = presentation.build("丙戌 丙申 甲午 丙寅".split())
        stage, = view["officer_analysis"]["各阶段"]
        self.assertEqual(stage["五合容量"]["全部候选"]["一对一上限"], 1)
        self.assertIn("年中气辛", stage["五合容量"]["全部候选"]["多源一目标"])
        self.assertIn("过制候选", _finding(view)["statement"])
        self.assertIsNone(_finding(view)["verdict"])
