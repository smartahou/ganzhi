import itertools
import unittest
from print_effect import death_scope

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
# Independent direct death positions from YH-P-066; 9th stage is two
# steps after death in the respective direction. Other names not needed.
DEATH = dict(zip(GAN, "午亥酉寅酉寅子巳卯申"))


def oracle(stem, branch):
    i = ZHI.index(branch)
    d = ZHI.index(DEATH[stem])
    delta = (i - d) * (1 if stem in GAN[::2] else -1) % 12
    return ({0: "死", 2: "绝"}.get(delta, "其他"), delta)


def position(stem, pos="月"):
    return {"stem": stem, "position": pos, "where": "hidden", "qi": "本气"}


def wealth(src="大运", level="干"):
    return {"源": src, "十神": "正财", "位": level}


class TestDeathScope(unittest.TestCase):
    def test_day_and_print_disagree(self):
        r = death_scope("甲", [position("壬")], [("大运", "戊午")], [wealth()], oracle)
        self.assertTrue(r["日主口径"]["同运"])
        self.assertFalse(r["印干口径"]["同运"])

    def test_print_only(self):
        r = death_scope("甲", [position("癸")], [("大运", "戊申")], [wealth()], oracle)
        self.assertTrue(r["日主口径"]["同运"])
        self.assertTrue(r["印干口径"]["同运"])
        r = death_scope("甲", [position("壬")], [("大运", "己卯")], [wealth()], oracle)
        self.assertFalse(r["日主口径"]["同运"])
        self.assertTrue(r["印干口径"]["同运"])

    def test_cross_phase_not_same_luck(self):
        r = death_scope("甲", [position("壬")], [("大运", "戊辰"), ("流年", "丁卯")], [wealth()], oracle)
        self.assertFalse(r["印干口径"]["同运"])
        self.assertTrue(r["印干口径"]["运年并见"])

    def test_year_or_hidden_not_wealth_luck(self):
        for hits in ([wealth("流年")], [wealth(level="中气")], []):
            r = death_scope("甲", [position("壬")], [("大运", "己卯"), ("流年", "己卯")], hits, oracle)
            self.assertFalse(r["财运线索"])
            self.assertFalse(any(r["印干口径"].values()))

    def test_multiple_print_carriers(self):
        r = death_scope("甲", [position("壬"), position("壬", "时"), position("癸", "年")], [("大运", "己卯")], [wealth()], oracle)
        rows = r["阶段"][0]["印干长生"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(len(rows[0]["原局位置"]), 2)
        self.assertEqual(len(rows[1]["原局位置"]), 1)

    def test_no_print_or_phase(self):
        r = death_scope("甲", [], [("大运", "戊午")], [wealth()], oracle)
        self.assertFalse(any(r["印干口径"].values()))
        r = death_scope("甲", [position("壬")], [], [wealth()], oracle)
        self.assertFalse(r["财运线索"])
        self.assertFalse(r["阶段"])

    def test_exhaustive(self):
        # Ten day stems, two possible print stems, all pairs of phase branches.
        for day, polarity, luck, year in itertools.product(GAN, range(2), ZHI, ZHI):
            stem = GAN[((GAN.index(day)//2 - 1) % 5)*2 + polarity]
            r = death_scope(day, [position(stem)], [("大运", "戊"+luck), ("流年", "戊"+year)], [wealth()], oracle)
            for key, subject in (("日主口径", day), ("印干口径", stem)):
                dead = DEATH[subject]
                direction = 1 if subject in GAN[::2] else -1
                pair = {dead, ZHI[(ZHI.index(dead)+2*direction)%12]}
                self.assertEqual(r[key], {"同运": luck in pair, "运年并见": year in pair})


if __name__ == "__main__":
    unittest.main()
