import itertools
import unittest
from special_patterns import checks, RULES


def presence(stem=0, ben=0, other=0):
    return {"透干": stem, "本气": ben, "合计": stem + ben + other}


class TestSpecialPatterns(unittest.TestCase):
    def evaluate(self, name, officer, wealth=None, formed=True):
        return checks({"格": name, "成局": formed}, officer, wealth or presence())

    def test_runge_main_earth(self):
        obs, pending, excluded = self.evaluate("润下格", presence(ben=1, other=1))
        self.assertEqual(obs[0]["判"], "支本气")
        self.assertTrue(pending)
        self.assertFalse(excluded)

    def test_congge_main_fire(self):
        obs, pending, excluded = self.evaluate("从革格", presence(ben=1, other=1))
        self.assertEqual(obs[0]["判"], "支本气")
        self.assertTrue(pending)
        self.assertFalse(excluded)

    def test_quzhi_literal_scope(self):
        _, pending, excluded = self.evaluate("曲直格", presence(other=1))
        self.assertTrue(any(x["项"] == "全藏读法冲突" for x in pending))
        self.assertFalse(excluded)
        _, _, excluded = self.evaluate("曲直格", presence(stem=1))
        self.assertEqual(excluded[0]["项"], "庚辛明透")

    def test_yanshang_water_and_wealth(self):
        obs, pending, excluded = self.evaluate("炎上格", presence(), presence(stem=1))
        self.assertEqual(obs[-1]["判"], "满足全藏无水")
        self.assertFalse(excluded)
        obs, pending, excluded = self.evaluate("炎上格", presence(other=1))
        self.assertEqual(obs[-1]["判"], "不满足全藏无水")
        self.assertFalse(excluded)

    def test_exhaustive_presence_levels(self):
        levels = [presence(), presence(stem=1), presence(ben=1), presence(other=1)]
        for name, officer, wealth, formed in itertools.product(RULES, levels, levels, [False, True]):
            obs, pending, excluded = self.evaluate(name, officer, wealth, formed)
            self.assertEqual(bool(excluded), name == "曲直格" and bool(officer["透干"]))
            self.assertEqual(any(x["项"] == "局内受冲" for x in pending), not formed)
            self.assertTrue(any("未输入岁运" in x["判"] for x in obs))
            self.assertTrue(all(x["格"] == name for x in obs + pending + excluded))


if __name__ == "__main__":
    unittest.main()
