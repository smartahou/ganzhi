# -*- coding: utf-8 -*-
"""R11w narrow textual routing; synthetic charts are not historical labels."""
import unittest

from yuanhai.engine.special_priority import textual_choices


class TestMingTextualChoices(unittest.TestCase):
    def test_jinglan_bingzi_redirect(self):
        row, = textual_choices("庚子 庚辰 庚申 丙子".split())
        self.assertEqual(row["条文改取"], "偏官")
        self.assertEqual(row["实际成破"], "欠定")

    def test_jinglan_shen_redirect(self):
        row, = textual_choices("庚子 庚辰 庚辰 甲申".split())
        self.assertEqual(row["条文改取"], "归禄格")

    def test_jinglan_no_automatic_choice(self):
        row, = textual_choices("庚子 庚辰 庚申 壬午".split())
        self.assertIsNone(row["条文改取"])
        self.assertEqual(row["实际成破"], "欠定")

    def test_jinglan_missing_zi(self):
        self.assertEqual(textual_choices("戊申 庚申 庚申 庚辰".split()), [])

    def test_jinglan_wrong_day_or_hour(self):
        self.assertEqual(textual_choices("庚子 庚辰 壬申 庚子".split()), [])
        row, = textual_choices("庚子 庚辰 庚申 壬午".split())
        self.assertNotEqual(row["原格条文资格"], "该条改取")

    def test_gui_helu_four_named_entries(self):
        for chart in ("癸酉 乙卯 癸丑 庚申", "癸酉 乙卯 癸酉 庚申",
                      "乙酉 癸未 癸未 庚申", "壬午 庚戌 癸丑 庚申"):
            with self.subTest(chart=chart):
                row, = textual_choices(chart.split())
                self.assertEqual(row["原格"], "合禄格")
                self.assertEqual(row["原格条文资格"], "入口符合")
                self.assertIn("矛盾", row["全藏无官读法"])
                self.assertEqual(row["实际成破"], "欠定")

    def test_gui_helu_visible_officer_is_not_global_failure(self):
        row, = textual_choices("戊子 丙辰 癸巳 庚申".split())
        self.assertEqual(row["透正官"], ["年干戊"])
        self.assertIn("月干丙", row["减分结构候选"])
        self.assertIn("日支巳", row["减分结构候选"])
        self.assertEqual(row["实际成破"], "欠定")

    def test_gui_helu_does_not_apply_to_wu(self):
        self.assertEqual(textual_choices("己未 壬申 戊子 庚申".split()), [])


if __name__ == "__main__":
    unittest.main()
