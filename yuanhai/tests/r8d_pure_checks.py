import itertools
import unittest
from zhaqi import inspect_storehouse

CLASH = ["子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥"]
JIA_CHOU = [("己", "正财", "本气"), ("癸", "正印", "中气"), ("辛", "正官", "余气")]


def chart(stems, branches, hidden=JIA_CHOU):
    return [{"position": pos, "stem": s, "branch": b,
             "hidden": [{"stem": g, "ten_god": t, "qi": q} for g, t, q in hidden] if i == 1 else []}
            for i, (pos, s, b) in enumerate(zip("年月日时", stems, branches))]


class TestStorehouse(unittest.TestCase):
    def test_exact_three_stems(self):
        for g, _, _ in JIA_CHOU:
            r = inspect_storehouse(chart(g + "甲甲甲", "子丑寅卯"), CLASH)
            self.assertEqual([h["干"] for h in r["月藏候选"] if h["透出柱位"]], [g])

    def test_other_polarity_is_not_exact_exposure(self):
        r = inspect_storehouse(chart("庚甲甲甲", "子丑寅卯"), CLASH)
        self.assertFalse(any(h["透出柱位"] for h in r["月藏候选"]))

    def test_day_not_carrier_and_multiple_positions(self):
        r = inspect_storehouse(chart("辛辛辛辛", "子丑寅卯"), CLASH)
        self.assertEqual(r["月藏候选"][2]["透出柱位"], ["年", "月", "时"])

    def test_print_only_and_outside_wealth(self):
        h = [("己", "伤官", "本气"), ("丁", "劫财", "中气"), ("乙", "正印", "余气")]
        r = inspect_storehouse(chart("庚乙丙辛", "申未午卯", h), CLASH)
        self.assertEqual(r["范围"], "仅印")
        self.assertEqual([x["干"] for x in r["月藏候选"]], ["乙"])

    def test_natal_and_new_month_clashes(self):
        r = inspect_storehouse(chart("甲甲甲甲", "未丑子子"), CLASH, "未", "午")
        self.assertEqual(len(r["月库原局冲对"]), 1)
        self.assertEqual(len(r["月库新增冲对"]), 1)
        self.assertEqual(len(r["新增冲对"]), 3)
        self.assertTrue(r["月库重复冲线索"])
        self.assertTrue(r["全局重复冲线索"])

    def test_other_clash_is_not_month_clash(self):
        r = inspect_storehouse(chart("甲甲甲甲", "午丑子寅"), CLASH, "申")
        self.assertTrue(r["全局重复冲线索"])
        self.assertFalse(r["月库重复冲线索"])
        self.assertFalse(r["月库原局冲对"])

    def test_non_storehouse(self):
        self.assertIsNone(inspect_storehouse(chart("甲甲甲甲", "子寅卯辰"), CLASH))

    def test_exhaustive_clashes(self):
        # 4 storage months × 12^3 remaining natal branches × 12 luck branches.
        for month, rest, luck in itertools.product("辰戌丑未", itertools.product("子丑寅卯辰巳午未申酉戌亥", repeat=3), "子丑寅卯辰巳午未申酉戌亥"):
            branches = rest[0] + month + rest[1] + rest[2]
            r = inspect_storehouse(chart("甲甲甲甲", branches), CLASH, luck)
            opposite = next(p.replace(month, "") for p in CLASH if month in p)
            self.assertEqual(len(r["月库原局冲对"]), rest.count(opposite))
            self.assertEqual(len(r["月库新增冲对"]), int(luck == opposite))
            self.assertEqual(r["月库重复冲线索"], opposite in rest and luck == opposite)


if __name__ == "__main__":
    unittest.main()
