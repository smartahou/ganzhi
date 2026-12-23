"""局的指称、运年增量及官杀作用。"""
import unittest

from yuanhai.engine import experimental_r46 as r

ZHU = "乙酉 辛巳 乙卯 辛巳".split()


class TestFormation(unittest.TestCase):
    def test_clash_is_not_a_veto(self):
        original = r.assess(ZHU)["三合"]["金"]
        self.assertEqual(original["缺支"], ["丑"])
        self.assertFalse(original["三支齐"])
        result = r.assess(ZHU, "丁丑", "壬戌")
        metal = result["三合"]["金"]
        self.assertEqual(metal["齐支来源"], "运足")
        self.assertEqual(metal["最小补支"], [["大运"]])
        self.assertEqual(metal["受冲支"], ["酉"])
        self.assertTrue(metal["三支齐"])
        self.assertFalse(metal["无冲全局"])
        self.assertIn("官杀局补齐", result["阶段"][0]["变化"])
        self.assertTrue(result["阶段"][0]["运干食伤与官杀局同来"])
        self.assertIn("岁干合运干", result["阶段"][1]["变化"])
        self.assertEqual(result["阶段"][1]["变化"].count("官杀局补齐"), 0)

    def test_earlier_success_not_a_label_for_control(self):
        a = r.assess(ZHU, "戊寅", "乙卯")
        self.assertEqual(a["阶段"][0]["食伤位置"], ["中气"])
        self.assertFalse(a["三合"]["金"]["三支齐"])
        self.assertFalse(a["阶段"][0]["运干食伤与官杀局同来"])

    def test_joint_supply_and_branches(self):
        p = "庚午 庚辰 壬午 丁未".split()
        v = r.assess(p, "丁亥", "辛卯")
        self.assertTrue(v["暗藏官杀"]["四支限定且官杀俱藏"])
        self.assertEqual(v["三合"]["木"]["齐支来源"], "运年合足")
        self.assertEqual(v["三合"]["木"]["最小补支"], [["大运", "流年"]])
        self.assertEqual(v["阶段"][0]["食伤位置"], ["中气"])
        self.assertEqual(v["阶段"][1]["食伤位置"], ["本气"])
        self.assertIn("食伤局补齐", v["阶段"][1]["变化"])
        self.assertFalse(r.assess(p, "丁亥")["三合"]["木"]["三支齐"])
        self.assertFalse(r.assess(p, year="辛卯")["三合"]["木"]["三支齐"])

    def test_redundant_supply_is_not_joint(self):
        v = r.assess(ZHU, "丁丑", "乙丑")["三合"]["金"]
        self.assertEqual(v["最小补支"], [["大运"], ["流年"]])
        self.assertEqual(v["齐支来源"], "运年各足")
        self.assertEqual(r.assess(ZHU, year="乙丑")["三合"]["金"]["齐支来源"], "年足")

    def test_original_join_later_exposed(self):
        v = r.assess("丁未 丁未 己亥 丁卯".split(), "乙巳", "癸亥")
        self.assertEqual(v["三合"]["木"]["齐支来源"], "原局已齐")
        self.assertIn("原局官杀局逢杀透", v["阶段"][0]["变化"])
        self.assertNotIn("官杀局补齐", v["阶段"][0]["变化"])
        self.assertIn("亥", v["三合"]["木"]["受冲支"])

    def test_no_double_counting(self):
        item = r.assess("乙巳 乙酉 癸酉 乙卯".split())["三合"]["金"]
        self.assertEqual(item["缺支"], ["丑"])
        self.assertEqual(item["位置"]["酉"], ["月", "日"])
        self.assertTrue(item["两支有中神或同气透"])
        self.assertFalse(item["三支齐"])
        other = r.assess("己未 己巳 丁未 辛丑".split())["三合"]["金"]
        self.assertTrue(other["两支有中神或同气透"])
        self.assertFalse(other["中神在局"])

    def test_bad_input(self):
        for d in ("甲丑", "乙", ""):
            with self.assertRaises(ValueError):
                r.assess(ZHU, d)
        with self.assertRaises(ValueError):
            r.assess(ZHU[:3])

    def test_repeated_control_disagreement(self):
        from yuanhai.engine import presentation
        p = "乙丑 己丑 癸丑 乙卯".split()
        x = presentation.build(p, dayun_gz="甲午")
        counts = x["formation_analysis"]["再制计数"]
        self.assertTrue(counts["明干"]["一杀二三制再制候选"])
        self.assertFalse(counts["透本按柱"]["一杀二三制再制候选"])
        note, = (z for z in x["findings"] if z["id"] == "LK-R46:counts")
        self.assertIn("透本按柱", note["statement"])
        self.assertFalse(r.assess(p, year="甲午")["再制计数"]["明干"]["一杀二三制再制候选"])

    def test_hidden_permission_is_not_a_new_source(self):
        p = "丁未 丁未 癸未 丙辰".split()
        initial, luck, both = [r.assess(p, d, y)["制杀接入"] for d, y in
                              [(None, None), ("癸卯", None), ("癸卯", "丁亥")]]
        self.assertFalse(initial["透引或二支"])
        self.assertEqual(len(luck["透引或二支"]), 4)
        self.assertFalse(luck["透引或齐支"] or both["透引"])
        self.assertEqual(len(both["透引或齐支"]), 5)
        self.assertNotIn("时中气乙", both["透引或齐支"])
        self.assertEqual(both["透引或齐支"], both["透引或无冲齐支"])

    def test_split_shows_the_shorter_window(self):
        from yuanhai.server import present_payload
        v = present_payload({"date": "1525-05-28", "time": "10:00", "gender": "M",
                             "liunian_year": 1562})["presentation"]
        a, b = v["annual_segments"]["运段"]
        self.assertEqual((a["大运"], b["大运"]), ("戊寅", "丁丑"))
        self.assertEqual(v["dayun_gz"], a["大运"])
        self.assertNotIn("金", a["三合变化"]["齐支"])
        self.assertEqual(b["三合变化"]["齐支"]["金"], "运足")
        self.assertEqual(b["交集天数"], 154.891)
        finding, = (item for item in v["findings"] if item["rule_id"] == "R46")
        self.assertIn("丁丑运", finding["statement"])
        self.assertIsNone(finding["verdict"])

    def test_disjoint_override_is_hypothetical(self):
        from yuanhai.server import present_payload
        v = present_payload({"date": "1525-05-28", "time": "10:00", "gender": "M",
                             "dayun_index": 3, "liunian_year": 1561})["presentation"]
        self.assertEqual(v["dayun_gz"], "丁丑")
        self.assertFalse(v["formation_analysis"]["选运相交"])
        note, = (x for x in v["findings"] if x["id"] == "LK-R46:formation")
        self.assertIn("无交集", note["statement"])
        self.assertNotIn("官杀局补齐", note["statement"])
