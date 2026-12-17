# -*- coding: utf-8 -*-
import unittest,json
from itertools import product
from yuanhai.engine import route_dependencies as d
from yuanhai.tools import r11s_dependency_audit as audit

class TestR11s(unittest.TestCase):
    def test_alternative_negation_and_shared_fact(self):
        a=("边",1,2,"财生杀","失效")
        b=("边",2,3,"杀攻身","失效")
        c=("边",4,2,"财生杀","失效")
        self.assertEqual(d.minimum([(a,b),(c,b)]),(b,))
        self.assertEqual(d.minimum([(a,),(a,)]),(a,))
        self.assertIsNone(d.minimum([(a,),(a[:-1]+("有效",),)]))
        self.assertEqual(d.minimum([]),())
    def test_partial_edge_assignment(self):
        r={"方案":"test","状态":"待证","已满足条件":[],"冲突条件":[],
           "未决条件":[{"状态":"欠定","边":[[1,2,"财生杀"],[2,3,"杀攻身"]],
                       "逐边状态":["有效","欠定"],"要求":"不得全部有效"}]}
        self.assertEqual(d.minimum(d.normalize(r)),(("边",2,3,"杀攻身","失效"),))
        r["未决条件"][0]["要求"]="全部有效"
        self.assertEqual(d.minimum(d.normalize(r)),(("边",2,3,"杀攻身","有效"),))
    def test_exact_small_oracle(self):
        atoms=[("x",i,v) for i in range(3) for v in (False,True)]
        clauses=[(atoms[0],atoms[3]),(atoms[2],atoms[5]),(atoms[4],atoms[1]),(atoms[0],)]
        brute=[]
        for vals in product((None,False,True),repeat=3):
            chosen={("x",i,v) for i,v in enumerate(vals) if v is not None}
            if all(chosen.intersection(c) for c in clauses):
                brute.append(len(chosen))
        self.assertEqual(len(d.minimum(clauses)),min(brute))
    def test_population(self):
        r=audit.run()
        self.assertEqual(r["盘数"],39)
        self.assertEqual(sum(r["路线最小缺失分布"].values()),r["路线数"])
        self.assertNotIn("0",r["路线最小缺失分布"])
        self.assertEqual(sum(r["单事实路线依赖"].values()),r["路线最小缺失分布"]["1"])
        self.assertEqual(r["按盘最小缺失分布"],{"1":13,"2":24,"3":2})
        self.assertEqual(sum(r["按盘最小缺失分布"].values()),39)
        print("R11S_DEP "+json.dumps({k:v for k,v in r.items() if k!="命例"},ensure_ascii=False))
        print("R11S_CASE "+json.dumps([{"id":v["id"],"最小":v["最小"],"族":v["最短路线族"]} for v in r["命例"]],ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
