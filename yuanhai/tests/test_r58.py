"""R58 首项封存、支位对照与改问边界。"""
import unittest

from yuanhai.engine import calendar, first_question, inquiry, period_evidence, practice_reading
from yuanhai.tools import r58_audit, r58_freeze, r58_read, r58_replay
from yuanhai.tools.r55_freeze import read


P = ["辛卯","丙申","戊申","壬子"]


class FrozenTests(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(r58_freeze.run(),read("r58_frozen.json"))
        self.assertEqual(r58_audit.run(),read("r58_results.json"))
        self.assertEqual(r58_replay.run(),read("r58_replay.json"))

    def test_holdout(self):
        r = r58_audit.run()
        self.assertEqual(r["曾见四柱"],["Q17"])
        self.assertEqual(r["主表"]["题数"],16)
        votes = r["主表"]["各法首项相同"]
        self.assertEqual((votes["程序"],votes["试读"],votes["一律取象"]),(3,2,7))
        self.assertEqual(r["同题材错配"]["可比较"],16)
        self.assertEqual(r["同题材错配"]["错配平均相同"],2.833)
        self.assertEqual(r["全部"]["各法首项相同"]["程序"],4)

    def test_no_labels_or_duplicate(self):
        p, a = read("r58_questions.json"),read("r58_reader.json")
        for rows in ([dict(p[0],first="B")]+p[1:],p[::-1],
                     [dict(p[0],pillars=p[1]["pillars"])]+p[1:]):
            with self.assertRaises(ValueError):
                r58_freeze.forecast(rows,a)
        with self.assertRaises(ValueError):
            r58_audit.grade(read("r58_frozen.json")["记录"],
                            read("../kb/supplemental/readings_r58.json")[::-1],p)

    def test_no_second_credit(self):
        for row in read("r58_frozen.json")["记录"]:
            self.assertNotEqual(row["首项"]["代号"],row["另解"]["代号"])
            self.assertEqual(row["选择"]["程序"],row["首项"]["代号"])
            for k in ("首项","另解"):
                self.assertTrue(all(row[k].values()))


class PositionTests(unittest.TestCase):
    def test_alternative_source(self):
        d = period_evidence.trace(P,"庚子","壬辰")
        x = d["复核"][0]
        self.assertEqual(x["齐支必需位置"],["岁"])
        self.assertEqual(len(x["每种取法"]),4)
        self.assertIn(["月申","运子","岁辰"],x["每种取法"])
        self.assertIn(["日申","时子","岁辰"],x["每种取法"])
        self.assertTrue(x["原局加岁"])
        self.assertTrue(x["运支可代时支与岁同用"])
        self.assertFalse(x["原局加运"])

    def test_same_element_differs(self):
        for y in ("壬辰","癸丑"):
            d = period_evidence.trace(P,"己亥",y)
            self.assertTrue(d["运支本行属财"])
            self.assertFalse(d["运支重见时支"])
            x, = [x for x in d["复核"] if x["全取"]]
            self.assertIn("时",x["齐支必需位置"])
            self.assertFalse(x["运支可代时支与岁同用"])
        self.assertEqual(x["每种取法"],[["运亥","时子","岁丑"]])

    def test_other_sources_disqualify(self):
        x = period_evidence.trace(P,"壬辰","庚子")["复核"][0]
        self.assertTrue(x["不取时支时运岁缺一不可"])
        self.assertFalse(x["运支可代时支与岁同用"])
        # 戊子日与壬子时重复，运支虽同但可直接取日支。
        x = period_evidence.trace(["辛卯","丙申","戊子","壬子"],"庚子","壬辰")["复核"][0]
        self.assertTrue(x["暂不取时支"]["加岁"])
        self.assertFalse(x["运支可代时支与岁同用"])

    def test_grid(self):
        steps = r58_replay.grid(P)
        self.assertEqual([r["运"] for r in steps if r["暂不取时仍齐"]],["庚子"])
        self.assertTrue(all("辰年申子辰三合" in r["实支齐"] for r in steps))
        self.assertEqual(steps[3]["运支可代时支与岁同用"],["辰年申子辰三合"])

    def test_three_steps(self):
        def get(d):
            r = r58_read.run({"四柱":P,"大运":d})["本运对照"]
            return {(x["岁支"],x["十神类"]):x["根据"] for x in r["须流年才齐的候选"]}
        self.assertEqual(get("己亥"),{("丑","财"):"运岁均必需",("未","官杀"):"运岁均必需",
                                      ("辰","财"):"原局加岁已足"})
        self.assertEqual(get("庚子"),{("辰","财"):"运支可代时支"})
        self.assertEqual(get("辛丑"),{("辰","财"):"原局加岁已足",("辰","官杀"):"须借年运夹支",
                                      ("亥","财"):"运岁均必需"})
        with self.assertRaises(ValueError):
            period_evidence.screen(P,None)

    def test_omitted_luck_or_year(self):
        for q in read("r58_questions.json"):
            for d in ("己亥","庚子","辛丑"):
                out = period_evidence.screen(q["pillars"],d)
                for row in out["须流年才齐的候选"]:
                    for path in row["取法"]:
                        self.assertIn("岁"+row["岁支"],path)
                        self.assertEqual("夹" in "".join(path),row["根据"]=="须借年运夹支")
                        if row["根据"]=="运岁均必需":
                            self.assertIn("运"+d[1],path)

    def test_r57_transfer(self):
        r = r58_replay.run()["旧例对照"]
        x = r["邵财二"]["复核"][0]
        self.assertTrue(x["原局加岁"])
        self.assertFalse(x["运支可代时支与岁同用"])
        self.assertFalse(any(x["全取"] for x in r["梁癸未运"]["复核"]))
        self.assertEqual(r["梁另允许夹拱"],["巳午未三会"])

    def test_crosscheck_previous_engine(self):
        for q in read("r58_questions.json"):
            p = q["pillars"]
            for d,y in [(None,None),("庚子",None),(None,"丙寅")]+[
                    ("庚子",year) for year in calendar.JIAZI[:12]]:
                previous = practice_reading.read(p,d,y)["运岁复查"]["层次"][-1]
                rows = period_evidence.trace(p,d,y)["复核"]
                self.assertEqual(previous["财局实支齐"],[x["结构"] for x in rows if x["全取"]])
                if d is None or y is None:
                    self.assertFalse(any(x["运支可代时支与岁同用"] for x in rows))
        self.assertFalse(period_evidence.trace(["癸卯","己未","丙子","甲午"])["运支本行属财"])
        self.assertEqual(period_evidence.trace(["庚寅","丙戌","壬辰","庚子"])["财五行"],"火")
        self.assertEqual(period_evidence.trace(["乙亥","甲申","甲子","丙寅"])["复核"],[])


class ConversationTests(unittest.TestCase):
    def test_all_paths(self):
        self.assertEqual(set(inquiry.NEXT),set(first_question.PROBES))
        for yes,no in inquiry.NEXT.values():
            self.assertNotEqual(yes[1],no[1])
            for branch in (yes,no):
                self.assertNotEqual(branch[2],branch[3])
        for scene in [None]+list(inquiry.SCENES):
            data = {"四柱":P,"具体来意":scene}
            start = r58_read.run(data)
            replies = [r58_read.run(dict(data,答复=[a,b])) for a in ("是","否")
                       for b in ("是","否")]
            self.assertEqual(len({x["记录"] for x in replies}),4)
            for x in replies:
                self.assertEqual(x["初读"],start["初读"])
                self.assertIsNone(x["下一问"])
            if not scene:
                self.assertEqual(replies[2]["状态"],"撤回首解")

    def test_stop_and_reject(self):
        for a in ("未明","另有情况"):
            self.assertIsNone(inquiry.consult(P,responses=[a])["下一问"])
            with self.assertRaises(ValueError):
                inquiry.consult(P,responses=[a,"是"])
        for bad in ({"姓名":"匿名"},{"答复":"是"},{"答复":["否","是","是"]},{"答复":["有"]},
                    {"四柱":P[:3]},{"四柱":P[:3]+["甲子"]},{"具体来意":"未知"},
                    {"问":"未知"},{"大运":"乙申"},{"流年":"辰"}):
            with self.assertRaises(ValueError):
                r58_read.run({"四柱":P,**bad})

    def test_setting_changes_question_not_initial(self):
        x = r58_read.run({"四柱":P,"具体来意":"升迁"})
        self.assertIn("调动",x["下一问"])
        self.assertEqual(x["初读"]["首项"]["代号"],"B")
        for d,y,word in [(None,None,"不全"),("庚子","壬辰","可代"),
                         ("己亥","癸丑","仍须"),("庚子","甲申","未找到")]:
            r = inquiry.consult(P,luck=d,year=y,scene="财源提前",responses=["是","是"])
            self.assertIn(word,r["时点依据"])
            self.assertIn("首次到账",r["记录"])
