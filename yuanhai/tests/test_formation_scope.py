# -*- coding: utf-8 -*-
import unittest
from collections import Counter
from yuanhai.engine import formation_scope

class TestFormationScope(unittest.TestCase):
    def test_all_nine_formation_proofs(self):
        expected={"寅卯辰":(True,False),"亥卯未":(True,False),
                  "寅午戌":(True,False),"巳午未":(True,False),
                  "辰戌丑未":(False,False),
                  "巳酉丑":(False,True),"申酉戌":(False,True),
                  "申子辰":(False,True),"亥子丑":(False,True)}
        for name,days,groups,control,wealth,source in formation_scope.RULES:
            for g in groups:
                with self.subTest(g=g):
                    p=formation_scope.formation_proof(g,control,wealth)
                    self.assertEqual((p["全藏无官杀可满足"],p["全藏无财可满足"]),expected[g])

    def test_water_formation_requires_earth(self):
        p=formation_scope.formation_proof("申子辰","土","火")
        self.assertIn("辰藏戊",p["必有藏干五行"]["土"])
        p=formation_scope.formation_proof("亥子丑","土","火")
        self.assertIn("丑藏己",p["必有藏干五行"]["土"])

    def test_metal_formation_requires_fire(self):
        self.assertIn("巳藏丙",formation_scope.formation_proof("巳酉丑","火","木")["必有藏干五行"]["火"])
        self.assertIn("戌藏丁",formation_scope.formation_proof("申酉戌","火","木")["必有藏干五行"]["火"])

    def test_earth_formation_requires_wood_and_water(self):
        p=formation_scope.formation_proof("辰戌丑未","木","水")
        self.assertIn("未藏乙",p["必有藏干五行"]["木"])
        self.assertIn("丑藏癸",p["必有藏干五行"]["水"])

    def test_luck_does_not_create_natal_formation(self):
        result=formation_scope.inspect_pillars("甲子 戊辰 壬子 庚子".split(),"戊申")
        self.assertEqual(result["逐局"],[])

    def test_actual_phase_carriers_separate(self):
        r,=formation_scope.inspect_pillars("庚申 戊子 壬辰 庚子".split(),"戊戌","丁巳")["逐局"]
        self.assertEqual(r["格"],"润下格")
        self.assertIn("日藏戊",r["原局"]["官杀五行载体"])
        self.assertIn("大运干戊",r["岁运新入"]["大运"]["官杀五行载体"])
        self.assertNotIn("大运干戊",r["原局"]["官杀五行载体"])
        self.assertEqual(r["实际成破"],"欠定")

    def test_yang_taiwei_metal_pattern(self):
        r,=formation_scope.inspect_pillars("辛酉 戊戌 庚申 辛巳".split())["逐局"]
        self.assertEqual(r["局"],"申酉戌")
        self.assertIn("月藏丁",r["原局"]["官杀五行载体"])
        self.assertIn("时藏丙",r["原局"]["官杀五行载体"])

    def test_all_legal_structures(self):
        stems="甲乙丙丁戊己庚辛壬癸"
        branches="子丑寅卯辰巳午未申酉戌亥"
        cycle=[stems[i%10]+branches[i%12] for i in range(60)]
        counts=Counter()
        active=n=0
        for y in cycle:
            for m in range(12):
                mp=stems[(2*(stems.index(y[0])%5)+2+m)%10]+branches[(m+2)%12]
                for d in cycle:
                    for h in range(12):
                        hp=stems[(2*(stems.index(d[0])%5)+h)%10]+branches[h]
                        rs=formation_scope.inspect_pillars((y,mp,d,hp))["逐局"]
                        n+=1
                        active+=bool(rs)
                        for r in rs:
                            counts[r["局"]]+=1
                            self.assertEqual(r["实际制化"],"欠定")
        self.assertEqual((n,active),(518400,10200))
        self.assertEqual(counts,{"申子辰":1260,"寅午戌":1260,"寅卯辰":1260,
                                 "亥子丑":1260,"亥卯未":1260,"巳酉丑":1260,
                                 "巳午未":1260,"申酉戌":1260,"辰戌丑未":120})

if __name__=="__main__":
    unittest.main()
