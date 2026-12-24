"""三组齐全、主项与回应包含、假设与问题分开。"""
import unittest

from yuanhai.tools import r60_audit as audit, r60_windows
from yuanhai.tools.r52_position import calendar_example
from yuanhai.tools.r55_freeze import read


class TestQuestions(unittest.TestCase):
    def setUp(self):
        self.args = (read("r60_panel.json"), read("r60_frozen.json"),
                     read("../kb/supplemental/readings_r60.json"),read("r60_judge.json"))

    def test_reproduce(self):
        res = audit.run()
        self.assertEqual(res,read("r60_results.json"))
        self.assertEqual(res["题数"],6)
        for arm,counts in res["各组"].items():
            self.assertLessEqual(counts["主项"],counts["回应"])
            self.assertEqual(sum(counts["答到后假设"].values()),counts["回应"])
        for table in res["两者与仅处境逐题对照"].values():
            self.assertEqual(sorted(sum(table.values(),[])),sorted(res["逐题"]))

    def test_no_repeat(self):
        pool = {tuple(x["pillars"]) for x in (read("../kb/supplemental/readings_r57.json")["记录"]
                + read("r58_questions.json")+read("../kb/supplemental/readings_r59.json"))}
        for x in self.args[0]["题面"]:
            self.assertEqual(set(x),{"id","pillars","known"})
            calendar_example(x["pillars"])
            p = tuple(x["pillars"])
            self.assertNotIn(p,pool)
            pool.add(p)

    def test_question_order(self):
        for x in self.args[1]:
            self.assertTrue(all(x[k].strip() for k in ("ask","idea","why","drop")))
        self.args[1][0]["case"] = "bad"
        with self.assertRaises(ValueError):
            audit.join(*self.args)

    def test_key_seal(self):
        self.args[2][0]["aim"] = "修改后的目标"
        with self.assertRaises(ValueError):
            audit.join(*self.args)

    def test_no_fill_in(self):
        self.args[3].pop()
        with self.assertRaises(ValueError):
            audit.join(*self.args)

    def test_scoring(self):
        j = self.args[3][0]
        for diff in (dict(主项=True,回应=False),dict(主项=False,回应=False,假设="相反")):
            j.update(diff)
            with self.assertRaises(ValueError):
                audit.join(*self.args)
        j.update(主项=True,回应=True,假设="相反")
        audit.join(*self.args)

    def test_control(self):
        rows = {"a":{"orchid":{"主项":True},"pine":{"主项":False}},
                "b":{"orchid":{"主项":False},"pine":{"主项":True}}}
        r = audit.compare(rows,"主项")
        self.assertEqual(r["仅处境才问到"],["a"])
        self.assertEqual(r["两者才问到"],["b"])

    def test_replies_are_not_missing_negatives(self):
        res = audit.run()
        yes = [q["item"] for q in self.args[3] if q["回应"]]
        self.assertEqual(yes,["P18"])
        self.assertEqual(res["两者与仅处境逐题对照"]["主项"]["两者才问到"],["E6"])


class TestPeriodChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = r60_windows.run()

    def test_years(self):
        self.assertEqual(self.rows,read("r60_windows.json"))
        alternatives = self.rows["例七逐法候选年"]
        self.assertEqual(len(alternatives),3)
        for x in alternatives:
            self.assertEqual(x["运干伤官且年干正官"],[1986])
            self.assertEqual(x["运干伤官且年干官杀"],[1986,1987])
            self.assertEqual(x["运干伤官且年干或支藏正官"],[1986,1989])
            self.assertEqual(x["流年支冲日支"],[1975,1987])

    def test_other_example_same_year(self):
        cases = self.rows["同章相邻各例"]
        self.assertEqual(len(cases),7)
        self.assertEqual(cases[-2]["书载年"],cases[-1]["书载年"])
        self.assertEqual(cases[-2]["分代复算"][0]["年内相交大运"]["1986"],["丙辰","乙卯"])
        self.assertFalse(any(t["运干伤官且年干正官"] for c in cases[:-1] for t in c["分代复算"]))

    def test_keep_discrepancies(self):
        cases = self.rows["其他运年复核"]
        recent = [x for x in cases["E1"] if x["年柱所属年"]==1937]
        self.assertTrue(recent)
        for x in recent:
            for k in ("年内相交大运","起岁取整对照"):
                self.assertEqual(x[k]["1985"],["丁未"])
        self.assertEqual({x["年柱所属年"] for x in cases["E4"]},{1875})
        self.assertEqual(cases["E5"][0]["年内相交大运"]["1985"],["丁卯"])
