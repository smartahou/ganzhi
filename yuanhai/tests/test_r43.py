"""岁运对照、补足与命局重见、具体靶点和呈现接口。"""
import unittest

from yuanhai.engine import experimental_r17 as r17, experimental_r43 as r43, food_route, presentation

BLADE = ["癸未", "乙卯", "甲子", "己巳"]
SEAL = ["辛酉", "甲午", "戊午", "甲寅"]


class TestAnnualComparison(unittest.TestCase):
    def test_year_clashes_while_decade_combines(self):
        result = r43.compare(BLADE, "辛亥", "辛酉")
        change = result["对照"]["凶候选"]
        self.assertEqual(change["新增"], ["H-RC1"])
        self.assertEqual(change["运中规则不再输出"], ["H-RC2"])
        self.assertEqual(result["合看"], r17.luck_verdict(BLADE, "辛亥", "辛酉"))
        self.assertEqual(result["岁干证据"]["机制"], ["运合岁冲月根"])
        self.assertEqual({r["规则"]: r["来源"] for r in result["归因"]},
                         {"H-RC1": "流年", "P-E": "运年各自可触发"})
        repeated = r43.compare(BLADE, "丁未", "辛酉")
        self.assertNotIn("运合岁冲月根", repeated["岁干证据"]["机制"])

    def test_annual_stem_hits_natal_not_luck(self):
        result = r43.compare(SEAL, "辛卯", "壬辰")
        self.assertEqual(result["归因"][0]["来源"], "须岁运合看")
        ev = result["岁干证据"]
        self.assertEqual(ev["运中互补位置"], ["本气"])
        self.assertEqual(ev["运中十神"]["本气"], "正官")
        self.assertIn("岁财同源生杀克印", ev["机制"])
        hits = ev["原局潜在靶点"]
        self.assertIn({"柱": "时", "层": "透干", "干": "甲", "十神": "偏官"}, hits["财生杀"])
        self.assertEqual([(t["柱"], t["干"]) for t in hits["财克印"]], [("月", "丁"), ("日", "丁")])
        # 换运后原局靶点不变，补运解释消失。
        other = r43.compare(SEAL, "辛酉", "壬辰")["岁干证据"]
        self.assertEqual(other["原局潜在靶点"], hits)
        self.assertEqual(other["运中互补位置"], [])

    def test_pillars_complete_or_repeat(self):
        p = ["壬寅", "乙巳", "癸亥", "庚申"]
        old = r43.compare(p, year="丙寅")
        self.assertIn("P-X", old["对照"]["凶候选"]["合看"])
        self.assertNotIn("P-X", old["对照"]["凶候选"]["新增"])
        self.assertIn("P-X", r43.compare(BLADE, "丙寅", "庚申")["对照"]["凶候选"]["新增"])
        new = r43.compare(["丁未", "丁未", "己亥", "丁卯"], "乙巳", "癸亥")
        self.assertNotIn("H-RC2", new["对照"]["凶候选"]["新增"])
        self.assertIn("P-J", new["对照"]["凶候选"]["新增"])

    def test_same_pillar_and_one_phase(self):
        duplicate = r43.compare(BLADE, "辛酉", "辛酉")
        self.assertEqual(duplicate["对照"]["凶候选"]["新增"], [])
        self.assertEqual({r["来源"] for r in duplicate["归因"]}, {"运年各自可触发"})
        self.assertIsNone(r43.compare(BLADE, dayun="辛亥")["岁干证据"])
        only_year = r43.compare(BLADE, year="辛亥")
        self.assertEqual({r["来源"] for r in only_year["归因"]}, {"流年"})
        with self.assertRaises(ValueError):
            r43.compare(BLADE)

    def test_hidden_indirect_seal_must_be_newly_exposed(self):
        p = ["戊子", "丁巳", "甲辰", "丙寅"]
        rows = r43.screen_years(p, "癸亥", ["壬辰", "癸巳"])
        self.assertEqual(rows[0]["筛年依据"], ["藏枭岁透遇明食"])
        self.assertEqual(rows[1]["筛年依据"], [])
        self.assertNotIn("藏枭岁透遇明食", r43.compare(p, "壬戌", "壬辰")["岁干证据"]["机制"])

    def test_no_global_verdict_from_possible_damage(self):
        p = ["丙辰", "甲午", "己未", "丁卯"]
        row, = r43.screen_years(p, "丁酉", ["壬午"])
        self.assertEqual(row["筛年依据"], [])
        self.assertIn("财克印", row["岁干证据"]["原局潜在靶点"])
        for side in r43.SIDES:
            self.assertEqual(row["对照"][side]["合看"], [])

    def test_presentation_preserves_provenance(self):
        result = presentation.build(BLADE, dayun_gz="辛亥", year_gz="辛酉")
        self.assertEqual(result["luck_comparison"]["对照"]["凶候选"]["新增"], ["H-RC1"])
        luck = [f for f in result["findings"] if f["layer"] == "luck"]
        self.assertEqual(len(luck), len({f["id"] for f in luck}))
        clash, = [f for f in luck if f["id"] == "LK-R17:H-RC1"]
        self.assertIn("流年 辛酉", clash["statement"])
        self.assertNotIn("大运 辛亥", clash["statement"])
        self.assertIsNone(presentation.build(BLADE)["luck_comparison"])

    def test_tie_breakers_disagree_and_do_not_filter_engine_output(self):
        from yuanhai.tools.r43_audit import _tie
        pillars = ["丁亥", "辛亥", "丙申", "庚寅"]
        result = _tie(pillars, ["壬", "癸"])
        self.assertEqual(result["取偏"], ["壬"])
        self.assertEqual(result["避明合"], ["癸"])
        for row in r43.screen_years(pillars, "己酉", ["壬辰", "癸巳"]):
            self.assertIn("岁干补运财官杀", row["筛年依据"])


class TestFoodRoute(unittest.TestCase):
    natal = ["戊子", "丁巳", "甲辰", "丙寅"]

    def test_visible_and_hidden_have_distinct_effects(self):
        for gz in ("戊午", "己未"):
            self.assertIn("财源增强", food_route.for_stage(self.natal, gz)["局部判断"][0])
        self.assertIn("受阻", food_route.for_stage(self.natal, "壬戌")["局部判断"][0])
        change = food_route.for_stage(self.natal, "癸亥")
        self.assertEqual(change["对照阶段"], "壬戌")
        self.assertEqual(change["当前"]["枭藏"], ["大运壬"])
        self.assertFalse(change["当前"]["枭透"])
        self.assertIn("缓解", change["局部判断"][0])
        self.assertFalse(food_route.compare(self.natal, "癸亥")["局部判断"])
        year = food_route.for_stage(self.natal, "癸亥", "壬辰")
        self.assertEqual(year["对照阶段"], "癸亥")
        self.assertEqual(year["当前"]["食神"], ["时丙"])
        self.assertIn("年戊透干", year["当前"]["财"])
        self.assertTrue(year["竞争假说"]["相对基线新透"])

    def test_repeated_exposure_does_not_erase_prior_threat(self):
        r = food_route.for_stage(["乙亥", "己丑", "丁亥", "庚戌"], "乙酉")
        self.assertTrue(r["竞争假说"]["只看透枭"])
        self.assertFalse(r["竞争假说"]["相对基线新透"])
        self.assertEqual(r["基线"]["枭透"], ["年乙"])
        self.assertEqual(len(r["当前"]["枭透"]), 2)
        self.assertFalse(r["局部判断"])
        self.assertIsNone(food_route.for_stage(SEAL, "辛卯", "壬辰"))

    def test_api_does_not_promote_a_hypothesis_to_the_strict_report(self):
        from yuanhai.server import present_payload
        r = present_payload({"mode": "pillars", "pillars": self.natal, "dayun_ganzhi": "癸亥"})
        self.assertNotIn("luck_comparison", r["report"])
        self.assertEqual(r["presentation"]["luck_comparison"]["食神生财"]["对照阶段"], "壬戌")
        finding, = [f for f in r["presentation"]["findings"] if f["id"] == "LK-R43:food"]
        self.assertIsNone(finding["verdict"])
