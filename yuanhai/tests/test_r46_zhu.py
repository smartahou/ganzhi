"""朱举人同盘两阶段的历日、文本分层及干支结构。"""
import json
import unittest

from yuanhai.tools import r46_zhu


class TestZhu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = r46_zhu.run()

    def test_both_events_share_one_birth_and_distinct_steps(self):
        r = self.data
        self.assertEqual(json.loads(json.dumps(r)), r)
        self.assertEqual(r["运序"], ["庚辰", "己卯", "戊寅", "丁丑"])
        self.assertEqual(r["同时相容"], 7)
        self.assertEqual(r["双整年"], 5)
        for row in r["历日"]:
            y = int(row["生日"][:4])
            self.assertEqual((row["乙卯科"]["年"], row["壬戌年"]["年"]), (y + 30, y + 37))
            self.assertEqual((row["乙卯科"]["运"], row["壬戌年"]["运"]), ("戊寅", "丁丑"))

    def test_boundaries_are_proleptic_gregorian(self):
        dates = {row["生日"]: row for row in self.data["历日"]}
        a = dates["0865-05-07"]["乙卯科"]
        b = dates["1525-05-28"]["壬戌年"]
        self.assertEqual(a["止"], "0895-10-29 06:26")
        self.assertEqual(b["起"], "1562-09-02 21:32")
        self.assertAlmostEqual(a["天数"], 267.62, places=2)
        self.assertAlmostEqual(b["天数"], 154.891, places=3)
        self.assertEqual(b["止"][:10], "1563-02-04")
        times = dates["1525-05-28"]["转丁丑时刻"]
        self.assertEqual(times["10:00"], b["起"])
        self.assertEqual(times["09:00"][:10], "1562-08-28")
        self.assertEqual(times["10:59"][:10], "1562-09-08")
        self.assertEqual(dates["1345-05-11"]["乙卯科"]["年"], 1375)
        self.assertEqual(self.data["明代乡试有榜年"], [1555, 1615])

    def test_hidden_output_does_not_become_effective_by_outcome(self):
        original, early, exam, late, last = self.data["结构"]
        self.assertEqual([len(s["杀"]) for s in self.data["结构"]], [3, 3, 3, 4, 5])
        self.assertEqual(early["新增食伤"], ["大运中气丙"])
        self.assertEqual(late["新增食伤"], ["大运透干丁"])
        self.assertEqual(last["新增食伤"], ["流年余气丁"])
        self.assertEqual(len(exam["全部食伤"]), 3)
        self.assertEqual(exam["同类透引"], [])
        self.assertEqual(late["整组分层"], ["大运透干丁"])
        self.assertEqual(len(late["同类透引"]), 3)
        self.assertEqual(len(last["同类透引"]), 4)
        self.assertFalse(original["三合齐支"] or exam["三合齐支"])
        self.assertEqual(late["三合齐支"], ["巳酉丑"])
        self.assertNotIn("大运中气丙", last["全部食伤"])
