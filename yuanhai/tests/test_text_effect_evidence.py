# -*- coding: utf-8 -*-
import itertools
import json
import unittest
from yuanhai.engine import text_effect_evidence as ev, effect_constraints as old
from yuanhai.tools import r12b_text_effect_audit as audit

def e(i):
    return (i,9,"测试")
def graph(n=4):
    return {"潜在关系":[{"源":i,"目标":9,"关系":"测试"} for i in range(n)]}
def claim(id,edges,q="至少一边有效"):
    return {"ID":id,"边":edges,"依据":"合成测试","量词":q}
def route(*pairs):
    return [tuple(("边",*e(i),"有效" if v else "失效") for i,v in c) for c in pairs]

class TestTextEvidence(unittest.TestCase):
    def test_collective_not_distributed(self):
        g=graph()
        a=ev.analyze(g,[claim("a",[e(0),e(1)])])
        self.assertEqual(a["必然边"],[])
        self.assertEqual(len(a["仍不确定边"]),2)

    def test_disjunction_can_support_route_without_individual_edge(self):
        g=graph(); cs=[claim("a",[e(0),e(1)],"至少一边失效")]
        self.assertEqual(ev.classify_route(g,cs,route(((0,False),(1,False)))),"所检路线由文本条件支持")
        self.assertEqual(ev.classify_route(g,cs,route(((0,False),))),"尚缺条件")

    def test_unit_and_group_entailment(self):
        g=graph(); cs=[claim("a",[e(0),e(1)]),claim("b",[e(0)],"全部边失效")]
        r=ev.analyze(g,cs)
        self.assertEqual({tuple(x["边"]):x["状态"] for x in r["必然边"]},{e(0):"失效",e(1):"有效"})
        self.assertEqual(ev.classify_route(g,cs,route(((1,True),))),"所检路线由文本条件支持")

    def test_minimal_conflict_core(self):
        g=graph()
        cs=[claim("a",[e(0),e(1)]),claim("b",[e(0)],"全部边失效"),
            claim("c",[e(1)],"全部边失效"),claim("irrelevant",[e(2)])]
        self.assertEqual(set(ev.analyze(g,cs)["冲突主张"]),{"a","b","c"})

    def test_nonedge_premise_not_proved_by_effect(self):
        g=graph(); cs=[claim("a",[e(0)])]
        self.assertEqual(ev.classify_route(g,cs,route(((0,True),))+[(("总体","任财能力","能任财"),)]),"尚缺条件")

    def test_route_opposite_to_evidence(self):
        self.assertEqual(ev.classify_route(graph(),[claim("a",[e(0)])],route(((0,False),))),"所检路线与文本条件互斥")

    def test_invalid_edges_or_provenance(self):
        for c in [claim("a",[e(90)]),claim("a",[]),{**claim("a",[e(0)]),"依据":""}]:
            with self.assertRaises(ValueError):
                ev.analyze(graph(),[c])

    def test_exact_solver_against_exhaustive(self):
        vs=[e(i) for i in range(3)]
        pool=[((v,b),) for v in vs for b in (True,False)]
        pool += [((vs[0],a),(vs[1],b)) for a,b in itertools.product((True,False),repeat=2)]
        pool += [((vs[1],a),(vs[2],b)) for a,b in itertools.product((True,False),repeat=2)]
        for n in range(5):
            for cs in itertools.combinations(pool,n):
                expected=any(all(any(dict(zip(vs,bits))[v]==b for v,b in c) for c in cs)
                             for bits in itertools.product((True,False),repeat=3))
                self.assertEqual(ev.satisfiable(cs),expected)

    def test_existing_projection_solver_agrees(self):
        vs=[e(0),e(1),e(2)]
        cs=[((vs[0],True),(vs[1],True)),((vs[0],False),),((vs[1],False),(vs[2],True))]
        r=old.solve(graph(),vs,[{"任一":c,"依据":"合成","解释":"测试"} for c in cs])
        self.assertGreater(r["相容组合"],0)
        for row in r["逐边结论"]:
            v=tuple(row["边"])
            self.assertEqual(ev.satisfiable(cs,{v:True}),row["状态"]!="约束下失效")
            self.assertEqual(ev.satisfiable(cs,{v:False}),row["状态"]!="约束下有效")

    def test_more_than_sixteen_collective_variables(self):
        g=graph(25)
        cs=[claim("a",[e(i) for i in range(25)])]
        self.assertEqual(len(ev.analyze(g,cs)["仍不确定边"]),25)

    def test_alternatives_without_single_entailed_route(self):
        g=graph(); cs=[claim("a",[e(0),e(1)])]
        rs=[route(((0,True),)),route(((1,True),))]
        self.assertTrue(all(ev.classify_route(g,cs,r)=="尚缺条件" for r in rs))
        self.assertEqual(ev.classify_alternatives(g,cs,rs),"至少一路由文本条件支持（未定位唯一路线）")

    def test_alternatives_need_shared_guard(self):
        g=graph(); cs=[claim("a",[e(0),e(1)])]
        rs=[route(((0,True),),((2,False),)),route(((1,True),),((2,False),))]
        self.assertEqual(ev.classify_alternatives(g,cs,rs),"尚缺条件")
        cs.append(claim("b",[e(2)],"全部边失效"))
        self.assertEqual(ev.classify_alternatives(g,cs,rs),"至少一路由文本条件支持（未定位唯一路线）")

    def test_alternatives_all_excluded(self):
        g=graph(); cs=[claim("a",[e(0),e(1)],"全部边失效")]
        self.assertEqual(ev.classify_alternatives(g,cs,[route(((0,True),)),route(((1,True),))]),"所检路线均与文本条件互斥")

    def test_alternatives_match_truth_table(self):
        g=graph(); a=claim("a",[e(0),e(1)])
        pool=[route(((0,True),)),route(((1,True),)),route(((2,False),)),
              route(((0,False),(2,True))),route(((0,True),),((1,False),))]
        for k in range(1,len(pool)+1):
            for rs in itertools.combinations(pool,k):
                models=[bits for bits in itertools.product((False,True),repeat=3) if bits[0] or bits[1]]
                def holds(r,bits):
                    return all(any(bits[x[1]]==(x[-1]=="有效") for x in c) for c in r)
                expected=all(any(holds(r,bits) for r in rs) for bits in models)
                self.assertEqual("由文本条件支持" in ev.classify_alternatives(g,[a],rs),expected)

    def test_source_reconstruction(self):
        r=audit.run()
        print("R12B_TEXT",json.dumps({k:v for k,v in r.items() if k!="逐盘"},ensure_ascii=False))
        self.assertGreater(r["必然边"],0)
        self.assertGreater(r["仍不确定边"],0)
        self.assertEqual(sum(r["路线分类"].values()),r["路线"])
        self.assertTrue(all(x["效力"]["状态"]=="文本条件相容" for x in r["逐盘"]))

    def test_missing_hour_all_twelve(self):
        r=audit.incomplete_blade()
        self.assertEqual(r["假设时柱数"],12)
        self.assertEqual(r["两条限定边均可复现"],12)

    def test_concealed_combination_scopes(self):
        for p,pos,stem,target in [
            ("庚申 己卯 甲寅 甲子","月","乙","庚"),
            ("庚申 戊寅 甲寅 丁卯","时","乙","庚"),
            ("丁巳 戊申 壬子 戊申","日","癸","戊")]:
            g=audit.graph(p.split())
            edges=audit.select(g,"合杀",lambda s,t:s["position"]==pos and s["stem"]==stem and s["where"]=="hidden" and t["stem"]==target)
            self.assertTrue(edges)
        # 辰藏乙 or 岁运庚 are not the same source scope.
        g=audit.graph("庚申 庚辰 甲寅 甲子".split(),"庚申")
        self.assertFalse(audit.select(g,"合杀",lambda s,t:s["position"]=="月" and s["where"]=="hidden"))
        g=audit.graph("庚申 己卯 甲寅 甲子".split(),"庚申")
        self.assertFalse(audit.select(g,"合杀",lambda s,t:s["where"]=="hidden" and t["position"]=="大运"))

if __name__=="__main__":
    unittest.main()
