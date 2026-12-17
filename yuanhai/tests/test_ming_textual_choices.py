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

    def test_exhaustive_legal_pillar_structure(self):
        from collections import Counter
        stems="甲乙丙丁戊己庚辛壬癸"
        branches="子丑寅卯辰巳午未申酉戌亥"
        cycle=[stems[i%10]+branches[i%12] for i in range(60)]
        counts=Counter()
        for y in cycle:
            for m in range(12):
                mp=stems[(2*(stems.index(y[0])%5)+2+m)%10]+branches[(m+2)%12]
                for d in cycle:
                    if d[0] not in "庚癸":
                        continue
                    for h in range(12):
                        hp=stems[(2*(stems.index(d[0])%5)+h)%10]+branches[h]
                        counts["all"]+=1
                        for row in textual_choices((y,mp,d,hp)):
                            self.assertEqual(row["实际成破"],"欠定")
                            if row["原格"]=="井栏叉格":
                                counts[row["条文改取"] or "未改取"]+=1
                            else:
                                counts["癸合禄"]+=1
                                counts["透戊" if row["透正官"] else "未透戊"]+=1
        self.assertEqual(counts, {"all":103680, "偏官":270, "归禄格":270,
                                  "未改取":540, "癸合禄":4320,
                                  "透戊":828, "未透戊":3492})

    def test_gui_helu_does_not_apply_to_wu(self):
        self.assertEqual(textual_choices("己未 壬申 戊子 庚申".split()), [])


if __name__ == "__main__":
    unittest.main()
