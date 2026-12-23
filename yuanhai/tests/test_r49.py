"""只按阶段和结构读财印，不把原断当输入。"""
import json
import unittest

from yuanhai.engine import experimental_r49 as model
from yuanhai.tools import r49_freeze as freeze


class TestCrossBook(unittest.TestCase):
    def test_same_month_day_hour(self):
        a, b = [model.assess([y, "庚午", "戊戌", "壬子"])["阶段"][0] for y in ("甲寅", "己未")]
        self.assertEqual(a["证据"]["财显"], b["证据"]["财显"])
        self.assertEqual(a["证据"]["月本"], b["证据"]["月本"])
        self.assertEqual(a["季节取象"]["调候"], b["季节取象"]["调候"])
        self.assertTrue(a["季节取象"]["火局齐"])
        self.assertFalse(b["季节取象"]["火局齐"])
        self.assertEqual((a["试判"], b["试判"]), (model.HARM, model.GOOD))
        self.assertEqual(a["若反转单项前提"]["其余显杀"], b["试判"])

    def test_secondary_only_is_not_absence(self):
        v = model.assess("癸亥 癸亥 甲寅 甲子".split())["阶段"][0]
        self.assertEqual(v["证据"]["财仅藏"], ["日余气戊"])
        self.assertEqual(set(v["竞争读法"].values()), {model.UNKNOWN})

    def test_base_unchanged_and_hidden_officer(self):
        p = "己卯 丁卯 丙辰 壬辰".split()
        stages = model.assess(p, "癸亥", "庚申")["阶段"]
        self.assertEqual(stages[0], model.assess(p)["阶段"][0])
        self.assertEqual([s["试判"] for s in stages], [model.UNKNOWN, model.UNKNOWN, model.HARM])
        self.assertIn("流年透干庚", stages[2]["证据"]["财显"])
        self.assertTrue(stages[-1]["相对前段"]["方向改变"])
        self.assertFalse(stages[1]["相对前段"]["方向改变"])
        year = model.assess(p, year="庚申")["阶段"][-1]
        self.assertIsNone(year["运"])
        self.assertNotIn("大运本气壬", year["证据"]["其余显杀"])

    def test_known_failure_is_retained(self):
        v = model.assess("辛酉 甲午 戊午 甲寅".split(), "辛卯", "壬辰")["阶段"][-1]
        self.assertEqual(v["试判"], model.GOOD)
        self.assertEqual(v["竞争读法"]["月印偏正"], model.HARM)
        self.assertTrue(v["证据"]["食伤透且有本气"])

    def test_liang_conditional_compatibility(self):
        for month, year in (("乙亥", "甲子"), ("甲子", "戊辰"), ("乙丑", "戊辰")):
            variants = [model.liang_context([year, month, "乙卯", h]) for h in ("丙子", "戊寅", "丁丑")]
            self.assertEqual([x["冬乙调候"]["呈现"] for x in variants], ["透", "仅藏", "未见"])
        opts = model.liang_context("己未 己巳 丁未 辛丑".split())
        self.assertIsNone(opts["冬乙调候"])
        self.assertIn("食神格", [note["假设所取"] for note in opts["条件冲突"]])

    def test_bad_arguments(self):
        for args in (([],), (["甲子"] * 4, "甲丑"), (["甲丑"] * 4,)):
            with self.assertRaises(ValueError):
                model.assess(*args)

    def test_frozen_predictions(self):
        self.assertEqual(json.loads(freeze.OUTPUT.read_bytes()), freeze.run())
