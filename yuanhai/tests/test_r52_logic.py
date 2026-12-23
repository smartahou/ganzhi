import unittest
from copy import deepcopy
from fractions import Fraction
from unittest.mock import patch

from yuanhai.engine import transmission as m, tuiyan
from yuanhai.server import present_payload
from yuanhai.tools import r52_audit as audit, r52_compare, r52_freeze as f, r52_logic as logic


class TestLogic(unittest.TestCase):
    def test_joint_uses_one_choice_not_separate_extrema(self):
        self.assertEqual(logic.joint([1]*32,[2]*32)["候选"],list(m.RULES))
        x,y = [1,-2]*16,[-1,1]*16
        result = logic.joint(x,y)
        a,b = result["非负相消系数"]
        self.assertGreater(a+b,0)
        self.assertTrue(all(a*u+b*v<=0 for u,v in zip(x,y)))
        with self.assertRaises(ValueError):
            logic.joint([],[])

    def test_fractional_witness(self):
        x,y = [2,-1]*16,[-1,2]*16
        result = logic.joint(x,y)["一种配比"]
        self.assertEqual(sum(Fraction(n) for n in result.values()),1)
        for v in (x,y):
            self.assertGreater(sum(Fraction(n)*v[m.RULES.index(k)] for k,n in result.items()),0)

    def test_reference_changes_feasibility(self):
        args = ("辛未 辛卯 壬辰 己酉".split(),"戊子",["家业+","科举-"])
        self.assertIn("非负相消系数",r52_compare.compare(*args)["共同选择"])
        self.assertEqual(len(r52_compare.compare(*args,previous="己丑")["共同选择"]["候选"]),2)
        with self.assertRaises(ValueError):
            r52_compare.compare(*args, previous="己丑",token="子")

    def test_identical_charts_have_no_comparison(self):
        with self.assertRaises(ValueError):
            f.choices("辛未 辛卯 壬辰 己酉".split(),["戊子"]*2,["戊子"]*2,"科举",m.RULES)

    def test_evidence_alignment(self):
        frozen = f.verify()
        refs = f.read(f.SUPP/"periods_r52.json")
        for key in ("issue","better","better_period","sequence","chapter"):
            bad = deepcopy(refs)
            bad[0][key] = [] if key=="sequence" else ""
            with self.assertRaises(ValueError):
                audit.grade(frozen["题目"],bad,set())

    def test_reproduce_and_check_upper_bound(self):
        r = audit.run()
        self.assertEqual(r, f.read(audit.OUT))
        self.assertEqual(r["两条判词"]["同一总分最多复现"],3)
        self.assertEqual(sum(r["两条判词"]["全排列切点核对"].values()),1536)
        self.assertEqual(len(r["路径歧义"]["五行全见的最短见证"]),20)
        self.assertEqual(r["运段"]["同一选择实际达到"],r["运段"]["单题上界之和"])
        self.assertEqual(r["运段"]["无论怎样非负混合也不可能严格同向"],["P01","P03","P05"])

    def test_slot_counterfactual_has_no_text_label(self):
        r = f.read(audit.OUT)["位置"]
        self.assertEqual(r["同加任一运柱仍同表示的数量"],60)
        for pair in r["换柱反例设计"]:
            self.assertIsNone(pair["原评"])
            a,b = [pair[k] for k in ("寅月","辰月")]
            self.assertEqual(sorted(a["四柱"]),sorted(b["四柱"]))
            x,y = [v["分项"]["成方"][0] for v in (a,b)]
            self.assertEqual(x["同柱假说"],y["同柱假说"])
            self.assertNotEqual(x["月令假说"],y["月令假说"])

    def test_season_untagged_are_not_negative(self):
        s = f.read(audit.OUT)["成方核查"]
        self.assertEqual((s["条"],s["不同原局"],s["未明"]),(38,37,23))
        self.assertEqual(s["全部有取舍"]["条"]+s["未明"],s["条"])
        self.assertEqual(s["全部有取舍"]["对照"]["有根或坐生"]["相反"],["47 戊申 壬戌 庚申 乙酉"])

    def test_shared_action_does_not_erase_opposite_annotations(self):
        cross = f.read(audit.OUT)["异书与位置"]["异书"]
        self.assertEqual(cross["相反判词"],{"甲寅 丙寅 乙卯 庚辰":{"取":1,"去":1}})
        self.assertEqual(cross["同盘不得换答案的最高同向数"],5)
        a,b,c = cross["原文层次"][:3]
        self.assertEqual(a["分歧"],b["分歧"])
        self.assertEqual(a["分歧"]["同一作用"],"火克金")
        self.assertEqual(a["分歧"]["另透生制者"],[])
        self.assertEqual(c["分歧"]["另透生制者"],["年己卯"])
        self.assertNotEqual(a["判"],b["判"])

    def test_grid_keeps_unobserved_cells_empty(self):
        cross = f.read(audit.OUT)["异书与位置"]
        ys = cross["同一月日时"]["年柱替换"]
        self.assertEqual(len(ys),12)
        self.assertTrue(all(row["坐生"] for row in ys))
        self.assertEqual([v["年柱"] for v in ys if v["徐注见解"]],["己卯","甲寅"])
        self.assertEqual(len(cross["位置对照"]["同向"]),24)
        self.assertEqual(cross["位置对照"]["最优配法"],["年月日时"])
        self.assertEqual(len(cross["去发现四盘"]["最优配法"]),4)


class TestResearchIsolation(unittest.TestCase):
    birth = {"date":"1525-05-28","time":"10:00","gender":"M"}

    def test_no_change_to_strict_or_narrative(self):
        p = "庚寅 庚辰 甲寅 丁卯".split()
        chain = tuiyan.build_chain(p,dayun_ganzhi="甲申")
        view = chain["whole_strategy"]
        self.assertEqual(view.pop("分项传递"),m.assess(p,"甲申"))
        self.assertEqual(view.pop("成方与月令")["成方"][0]["制者支持"],"仅坐生")
        with patch.object(m,"assess",return_value={}), patch.object(audit.loc.season,"inspect",return_value={}):
            new = tuiyan.build_chain(p,dayun_ganzhi="甲申")
        for k in ("分项传递","成方与月令"):
            self.assertEqual(new["whole_strategy"].pop(k),{})
        self.assertEqual(chain,new)

    def test_luck_segments_and_disjoint_warning(self):
        view = present_payload({**self.birth,"liunian_year":1562})["presentation"]
        for part in view["annual_segments"]["运段"]:
            self.assertEqual(part["全局取舍"]["分项传递"],m.assess(view["pillars"],part["大运"],view["year_gz"]))
        view = present_payload({**self.birth,"liunian_year":1561,"dayun_index":3})["presentation"]
        self.assertIn("仅作假设",view["whole_strategy"]["分项传递"]["选运说明"])
