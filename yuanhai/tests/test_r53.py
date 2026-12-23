"""R53 公开合成测试，不收个人出生资料与经历。"""
import unittest

from yuanhai.engine import annual_contrast as ac, continuity, transmission as m, engine
from yuanhai.server import present_payload
from yuanhai.tools.r53_private import run
from yuanhai.tools import r53_audit


class AnnualContrastTests(unittest.TestCase):
    p = "己卯 丙子 戊午 戊午".split()
    birth = {"date":"2000-01-01","time":"12:00","gender":"M"}
    a,b = ("乙亥","丁酉"),("甲戌","戊戌")

    def test_same_comparison_no_false_change(self):
        r = ac.compare(self.p,self.a,self.a)
        for row in r["整组测试"]:
            for v in row["变化"].values():
                self.assertEqual(v["正负零"],[0,0,32])
        self.assertEqual(r["分项"]["财"]["整组等权方向"],["平"])

    def test_full_relay_common_component_is_not_individual(self):
        # 两个合成局，保持日主和全部中继，变更非日主的显位数。
        a = "甲寅 丙午 戊辰 辛酉".split()
        b = "甲寅 丙午 戊辰 庚辰".split()
        stages = (("壬子","癸丑"),("壬子","甲申"))
        for p in (a,b):
            t = ac.compare(p,*stages)["保留时可区分性"]
            self.assertTrue(t["两段中继全开"])
            self.assertTrue(t["全部选择及目标均等于公共对照"])
            for v in t["分项"].values():
                self.assertEqual(v["偏离公共对照"]["正负零"],[0,0,32])
        counts = r53_audit.scan([a,b])
        self.assertEqual(counts["比较数"],240)
        self.assertLessEqual(counts["两端全开"],counts["等于全开对照"])

    def test_baseline_crosses_luck_and_preserves_choice(self):
        result = ac.compare(self.p,self.a,self.b)
        baseline = result["整组测试"][0]
        self.assertEqual(baseline["撤去"],[])
        base1,base2 = [m.totals(*m.board(self.p,*stage)) for stage in (self.a,self.b)]
        values = m.by_target(m.delta(base2,base1),"家业")
        self.assertEqual(baseline["变化"]["财"]["等权分子"],sum(values))
        self.assertEqual(baseline["变化"]["财"]["最大"],max(values))
        reversed_rows = ac.compare(self.p,self.b,self.a)["整组测试"]
        for a,b in zip(result["整组测试"],reversed_rows):
            self.assertEqual(a["撤去"],b["撤去"])
            for k in a["变化"]:
                self.assertEqual(a["变化"][k]["等权分子"],-b["变化"][k]["等权分子"])
                self.assertEqual(a["变化"][k]["最小"],-b["变化"][k]["最大"])

    def test_shared_edges_agree_with_complete_removal(self):
        r = ac.compare(self.p,self.a,self.b)
        keys = set(r["前段合冲"])|set(r["后段合冲"])
        self.assertEqual(len(r["整组测试"]),2**len(keys))
        self.assertEqual(len(r["前段合冲"]["子午"]),2)
        for pair,ends in r["单边另查"].items():
            self.assertEqual(set(ends),set(pair))
        def totals(stage):
            world = continuity.inspect(self.p,*stage)["假设"]["合绊且冲失"]
            seq = [world["五行"][e] for e in m._order(self.p)]
            return m.totals(tuple(len(x["显"]) for x in seq),
                            tuple(i for i,v in enumerate(seq) if v["显"] and v["根"]))
        dif = m.delta(totals(self.b),totals(self.a))
        self.assertEqual(r["整组测试"][-1]["变化"]["印"],ac._summarize(m.by_target(dif,"科举")))

    def test_partial_coverage_abstains_and_year_split_survives(self):
        r = run({**self.birth,"year":2018})
        self.assertEqual(len(r["运段比较"]),2)
        self.assertTrue(r["均有全年覆盖"])
        r = run({**self.birth,"year":2008})
        self.assertFalse(r["均有全年覆盖"])
        self.assertEqual(set(r["跨段与各法严格一致"].values()),{"未定"})
        with self.assertRaises(ValueError):
            run({**self.birth,"year":1900})
        with self.assertRaises(ValueError):
            ac.compare(self.p,(None,"戊戌"),self.b)

    def test_gender_aliases_both_modes_and_schedule(self):
        for data in (self.birth,{"mode":"pillars","pillars":self.p}):
            p = present_payload({**data,"gender":"F","liunian_year":2018})
            q = present_payload({**data,"gender":None,"sex":"female","liunian_year":2018})
            self.assertEqual(p["presentation"]["gender"],"F")
            self.assertEqual(q["presentation"]["gender"],"F")
            self.assertEqual(p["report"].get("dayun"),q["report"].get("dayun"))
            with self.assertRaises(ValueError):
                present_payload({**data,"gender":"F","sex":"M"})
        for year in (2007,2018):
            res = present_payload({**self.birth,"liunian_year":year})
            cur = res["report"]["dayun"]["current_step"]
            self.assertEqual(res["presentation"]["dayun_gz"],cur["ganzhi"] if cur else None)


class RescueScopeTests(unittest.TestCase):
    def test_related_does_not_imply_proven_remedy(self):
        # 合成五行边测试，不要求对应具体出生时刻。
        rep = engine.analyze_pillars("戊子","甲寅","壬申","乙巳",dayun_ganzhi="丁卯",liunian_ganzhi="丙午")
        t = next(row for row in rep["rules"] if row["rule_id"]=="R-TS-01")
        self.assertIn("运干丁合日干壬",t["context_edges"])
        self.assertFalse(any("运干" in x for x in t["rescue_candidates"]))
        self.assertTrue(t["rescue_candidates"])

    def test_no_direct_match_reports_uncertainty(self):
        rep = engine.analyze_pillars("甲子","乙亥","壬申","辛亥",dayun_ganzhi="丁卯",liunian_ganzhi="丙午")
        t = next(row for row in rep["rules"] if row["rule_id"]=="R-TS-01")
        self.assertEqual(t["rescue_candidates"],[])
        self.assertIn("时干辛合岁干丙",t["context_edges"])
        self.assertIn("尚不能判定无救",t["conclusion"])
        self.assertNotIn("危急候选",t["conclusion"])
