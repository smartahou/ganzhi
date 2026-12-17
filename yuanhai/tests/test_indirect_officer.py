# -*- coding: utf-8 -*-
import json
import unittest
from pathlib import Path
from collections import Counter
from yuanhai.engine import indirect_officer, canggan, shishen

def run(chart, dayun=None, liunian=None):
    return indirect_officer.inspect_pillars(chart.split(),dayun,liunian)

def row(chart, rid, dayun=None, liunian=None):
    return next(r for r in run(chart,dayun,liunian)["路线"] if r["规则"]==rid)

class TestIndirectOfficer(unittest.TestCase):
    def test_all_named_targets_are_correct_officer(self):
        for rid,name,dm,dp,hp,src,n,target,off,*rest in indirect_officer.RULES:
            with self.subTest(rid=rid):
                self.assertEqual(shishen.ten_god(dm,off)["name"],"正官")
                if target:
                    self.assertIn(off,canggan.members_of(target))

    def test_virtual_target_is_not_a_real_carrier(self):
        r=row("丙寅 壬辰 甲子 甲子","YY-J")
        self.assertEqual(r["原局"]["明见目标支"],[])
        self.assertEqual(r["原局"]["实藏目标官"],[])
        self.assertTrue(r["虚目标不入原局"])

    def test_target_present_does_not_delete_entry(self):
        r=row("丙子 丁酉 庚午 丙子","FT-G")
        self.assertEqual(r["原局"]["明见目标支"],["日支午"])
        self.assertEqual(r["原局"]["明透目标官"],["月干丁"])
        self.assertTrue(r["原局"]["目标官及目标支均见"])
        self.assertEqual(r["实际成破"],"欠定")

    def test_zi_remote_explicit_block(self):
        r=row("己丑 甲戌 甲子 甲子","YY-J")
        self.assertEqual(r["原局"]["条文阻碍"],["年支丑"])
        self.assertEqual(r["条文路径状态"],"该读法有明示阻碍")

    def test_favourable_branch_not_mandatory(self):
        for chart,rid in [("丁未 癸卯 癸亥 癸亥","FT-Q"),
                          ("辛丑 辛丑 辛丑 庚寅","YY-X"),
                          ("乙丑 己丑 癸丑 乙卯","YY-Q")]:
            self.assertEqual(row(chart,rid)["原局"]["有利字结构"],[])

    def test_blocker_is_rule_specific(self):
        self.assertEqual(row("壬子 癸丑 壬子 壬寅","FT-R")["原局"]["条文阻碍"],["月支丑"])
        self.assertEqual(row("庚子 己丑 庚子 丙子","FT-G")["原局"]["条文阻碍"],[])

    def test_yinyang_daochong_distinct(self):
        self.assertEqual(row("甲午 辛未 丙午 戊子","DC-B")["原局"]["条文阻碍"],["月支未"])
        self.assertEqual(row("甲辰 己巳 丁未 乙巳","DC-D")["原局"]["条文阻碍"],["年支辰"])

    def test_gui_helu_and_xinghe_have_real_hidden_officer(self):
        self.assertIn("时藏戊",row("癸酉 乙卯 癸丑 庚申","HL-Q")["原局"]["实藏目标官"])
        self.assertIn("时藏戊",row("己未 辛未 癸亥 甲寅","XH-Q")["原局"]["实藏目标官"])

    def test_phase_does_not_retroactively_change_natal(self):
        r=row("丙寅 壬辰 甲子 甲子","YY-J","己丑","庚午")
        self.assertEqual(r["原局"]["条文阻碍"],[])
        self.assertEqual(r["岁运"]["大运"]["新入"]["条文阻碍"],["大运支丑"])
        self.assertEqual(r["岁运"]["流年"]["新入"]["忌项结构"],["流年干庚","流年支午"])
        self.assertEqual(r["岁运"]["岁运并见"]["条文阻碍"],["大运支丑"])
        self.assertEqual(r["实际作用"],"欠定")

    def test_luck_cannot_create_natal_entry(self):
        self.assertEqual(run("甲子 丙寅 甲辰 戊辰","甲子","丙子")["路线"],[])

    def test_cross_phase_conjunction_is_not_same_pillar(self):
        r=row("壬子 壬子 壬子 壬寅","FT-R","己酉","丙午")
        phase=r["岁运"]["岁运并见"]
        self.assertTrue(phase["目标官及目标支均见"])
        self.assertEqual(phase["同柱干支并见"],[])

    def test_competing_routes_are_not_additive(self):
        result=run("丁亥 癸亥 癸亥 甲寅")
        self.assertEqual({r["规则"] for r in result["路线"]},{"FT-Q","XH-Q"})
        a,=result["路线并见"]
        self.assertTrue(a["同目标官"])
        self.assertTrue(a["目标官计数不可叠加"])
        self.assertEqual(a["实际取舍"],"欠定")

    def test_known_source_examples_and_text_conflict(self):
        path=Path(__file__).resolve().parents[1]/"kb"/"supplemental"/"indirect_officer_r11x.json"
        cases=json.loads(path.read_text(encoding="utf8"))["cases"]
        self.assertEqual(len(cases),14)
        for c in cases:
            with self.subTest(c=c["id"]):
                hits=indirect_officer.inspect_pillars(c["pillars"])["路线"]
                if c["route"] is None:
                    self.assertFalse(any(r["格"]=="倒冲格" for r in hits))
                else:
                    self.assertIn(c["route"],{r["规则"] for r in hits})
                self.assertTrue(all(r["实际成破"]=="欠定" for r in hits))

    def test_all_legal_pillar_structures(self):
        stems="甲乙丙丁戊己庚辛壬癸"
        branches="子丑寅卯辰巳午未申酉戌亥"
        cycle=[stems[i%10]+branches[i%12] for i in range(60)]
        hits,blocks=Counter(),Counter()
        n=active=multi=0
        for y in cycle:
            for m in range(12):
                mp=stems[(2*(stems.index(y[0])%5)+2+m)%10]+branches[(m+2)%12]
                for d in cycle:
                    for h in range(12):
                        hp=stems[(2*(stems.index(d[0])%5)+h)%10]+branches[h]
                        result=indirect_officer.inspect_pillars((y,mp,d,hp))
                        rs=result["路线"]
                        n+=1
                        active+=bool(rs)
                        multi+=len(rs)>1
                        for r in rs:
                            hits[r["规则"]]+=1
                            if r["原局"]["条文阻碍"]:
                                blocks[r["规则"]]+=1
                            self.assertEqual(r["实际成破"],"欠定")
                        self.assertEqual(len(result["路线并见"]),len(rs)*(len(rs)-1)//2)
        self.assertEqual((n,active,multi,sum(hits.values())),(518400,73965,795,74760))
        self.assertEqual(hits,{"YY-J":720,"MG-Y":4320,"DC-B":18565,"DC-D":18565,
                              "HL-W":4320,"FT-G":2835,"CY-X":4320,"FT-R":2835,
                              "XH-Q":4320,"HL-Q":4320,"YY-X":1985,"FT-X":2835,
                              "YY-Q":1985,"FT-Q":2835})
        self.assertEqual(blocks,{"YY-X":330,"DC-B":3635,"FT-R":405,"YY-Q":330,
                                "DC-D":3635,"YY-J":315,"FT-Q":405})

if __name__ == "__main__":
    unittest.main()
