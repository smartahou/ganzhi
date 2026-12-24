"""R63 结构计算与资料回查分别验证，防止用书例结论替代计算。"""
import io
import json
import re
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from yuanhai.engine import calendar as cal
from yuanhai.engine.practice_structure import age_overlap, echo, lu_trace
from yuanhai.tools import practice


class PracticeStructure(unittest.TestCase):
    def test_paths_and_incoming_stems(self):
        p = "甲午 戊辰 戊申 丁巳".split()
        out = lu_trace(p, "庚午", "己酉")
        self.assertEqual([[x["到"], x["上坐"]] for x in out["日干循禄"][0]["步骤"]],
                         [["时丁巳", "正印"], ["年甲午", "偏官"]])
        self.assertEqual(echo(p, "巳")[0]["禄主"], ["月戊", "日戊"])
        self.assertEqual(out["岁运"]["大运"]["来干十神"], "食神")
        self.assertEqual(out["岁运"]["大运"]["原支重见"][0]["上坐"], "偏官")
        self.assertEqual(out["岁运"]["流年"]["原支重见"], [])

    def test_not_all_lu_are_repeats(self):
        for p, luck, origin, role in [
                ("壬寅 辛亥 戊辰 癸丑", "丁巳", "日戊", "正印"),
                ("甲午 癸酉 戊子 丁巳", "戊寅", "年甲", "比肩")]:
            r = lu_trace(p.split(), luck, luck)["岁运"]
            self.assertEqual(set(r), {"流年", "大运"})
            for row in r.values():
                self.assertEqual(row["原支重见"], [])
                self.assertEqual(row["来支对应原局禄主"], [origin])
                self.assertEqual(row["来干十神"], role)

    def test_two_positions_and_cycles(self):
        r = lu_trace("己卯 丙子 庚申 甲申".split())["日干循禄"]
        self.assertEqual([x["步骤"][0]["到"] for x in r], ["日庚申", "时甲申"])
        self.assertEqual(r[0]["止于"], "回到日柱")
        r = lu_trace("己卯 丙子 戊午 丁巳".split())["日干循禄"]
        self.assertEqual([x["上坐"] for x in r[0]["步骤"]], ["正印", "日主"])
        self.assertEqual(r[0]["止于"], "回到日柱")

    def test_age_equivalence_and_narrowing(self):
        a = age_overlap("癸未", "己巳", "M", "辛", "庚")
        self.assertEqual(a["同取虚岁"], [9, 19, 29, 39, 49, 59])
        self.assertTrue(a["条件等价"])
        self.assertEqual(a["追加小运排除的虚岁"], [])
        b = age_overlap("癸未", "己巳", "M", "辛", "寅")
        self.assertEqual(b["同取明细"], [{"虚岁": 39, "流年": "辛酉", "小运": "庚寅"}])
        self.assertFalse(b["条件等价"])
        self.assertEqual(age_overlap("癸未", "己巳", "M", "辛酉", "庚")["追加小运排除的虚岁"], [])
        self.assertEqual(age_overlap("癸未", "己巳", "M", "辛", "卯")["同取虚岁"], [])

    def test_first_age_and_all_cycle_offsets(self):
        for i, gz in enumerate(cal.JIAZI):
            for sign in (-1, 1):
                gender = "M" if (i % 2 == 0) == (sign > 0) else "F"
                first = age_overlap(gz, "甲子", gender, gz, cal.JIAZI[sign])
                self.assertEqual(first["同取虚岁"], [1])
                # 干干同现即等价，干支相遇本轮只能一次。直接按下标核对。
                y = cal.JIAZI[(i+38) % 60]
                m = cal.JIAZI[sign*39]
                self.assertTrue(age_overlap(gz, "甲子", gender, y[0], m[0])["条件等价"])
                self.assertEqual(age_overlap(gz, "甲子", gender, y[0], m[1])["同取虚岁"], [39])

    def test_invalid_inputs(self):
        for args in [("癸未", "甲丑", "M", "辛", "庚"), ("癸未", "己巳", "未知", "辛", "庚"),
                     ("癸未", "己巳", "F", "", "庚"), ("癸未", "己巳", "F", "辛", "甲丑")]:
            with self.assertRaises(ValueError):
                age_overlap(*args)
        for p in ([], ["乙卯"]*3, ["甲丑"]*4, "甲午戊辰戊申丁巳"):
            with self.assertRaises(ValueError):
                lu_trace(p)
        with self.assertRaises(ValueError):
            echo(["甲子"]*4, "子丑")


class ReadingIndex(unittest.TestCase):
    def test_record_identity(self):
        rows = list(practice.cases())
        self.assertEqual(len(rows), 82)
        self.assertEqual(len({r["例号"] for r in rows}), len(rows))
        self.assertEqual(sum(len(r["四柱"]) for r in rows), 84)
        for rec in rows:
            self.assertTrue(rec["出处"])
            for p in rec["四柱"]:
                self.assertTrue(lu_trace(p.split())["日干循禄"])
        self.assertEqual(len(practice.overlap()["同盘待核"]), 6)

    def test_find_preserves_sources(self):
        r = practice.find(["乙亥己丑癸巳丁巳"])
        self.assertEqual([x["例号"] for x in r["书例"]], ["R59/S2", "R61/官五"])
        h = practice.find(["驿马", "守边"])["主题"]
        self.assertIn("驿马与守边", [x["主题"] for x in h])
        self.assertEqual(practice.find(["不应匹配的内容"])["书例"], [])

    def test_every_guide_reference(self):
        text = practice.GUIDE.read_text("utf8")
        ids = set(re.findall(r"R\d+/[A-Za-z0-9一-龥]+(?=[^A-Za-z0-9一-龥])", text))
        self.assertGreaterEqual(len(ids), 10)
        self.assertEqual(ids - {x["例号"] for x in practice.cases()}, set())

    def test_command_isolation(self):
        buf = io.StringIO()
        with patch.object(practice, "_load", side_effect=AssertionError), redirect_stdout(buf):
            practice.main("lu 甲午 戊辰 戊申 丁巳 --luck 庚午".split())
        self.assertIn("大运", json.loads(buf.getvalue())["岁运"])
        buf = io.StringIO()
        with redirect_stdout(buf):
            practice.main(["show", "r60/e2"])
        self.assertEqual(json.loads(buf.getvalue())["题面"]["id"], "E2")
