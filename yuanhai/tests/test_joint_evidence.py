# -*- coding: utf-8 -*-
import itertools
import json
import unittest
from yuanhai.engine import paipan, pattern_ledger, joint_use, route_dependencies, tuiyan
from yuanhai.tools import r12a_joint_audit

def ledger(p):
    return pattern_ledger.inspect(paipan.build_chart_from_pillars(p.split()))

def edge(i,state):
    return ("边",i,9,"测试关系",state)

class TestUnifiedEvidence(unittest.TestCase):
    def test_redirect_and_other_reading_coexist(self):
        result=ledger("庚子 庚辰 庚申 丙子")
        row=next(r for r in result["逐格"] if r["格"]=="井栏叉格")
        self.assertTrue(row["局部改取"])
        self.assertEqual(row["局部改取"][0]["目标"],"偏官")
        self.assertTrue(row["并列审查"])
        self.assertEqual(row["实际成破"],"欠定")

    def test_gui_helu_conflict_is_not_exclusion_of_pattern(self):
        row=next(r for r in ledger("癸酉 乙卯 癸丑 庚申")["逐格"] if r["格"]=="合禄格")
        self.assertTrue(row["不可满足的读法"])
        self.assertEqual(row["实际成破"],"欠定")

    def test_formation_proof_does_not_become_taboo(self):
        row=next(r for r in ledger("庚申 戊子 壬辰 庚子")["逐格"] if r["格"]=="润下格")
        self.assertIn("F:申子辰:官杀",row["不可满足的读法"])
        self.assertEqual(row["限制或忌项"],[])

    def test_mouse_and_month_are_not_votes(self):
        result=ledger("辛酉 癸巳 乙巳 丙子")
        self.assertEqual(result["月令证据"]["实际取格"],"欠定")
        self.assertEqual(result["实际唯一格"],"欠定")

    def test_ledger_ids_unique_and_resolvable(self):
        result=ledger("丁亥 癸亥 癸亥 甲寅")
        ids={e["ID"] for e in result["证据"]}
        self.assertEqual(len(ids),len(result["证据"]))
        for row in result["逐格"]:
            self.assertTrue(set(row["证据"])<=ids)
        self.assertEqual(len(result["虚邀竞争"]),1)

    def test_summary_does_not_confuse_proof_and_scope(self):
        items=[{"ID":"1","格":"测试","状态":"所列通过"},
               {"ID":"2","格":"测试","状态":"读法不可满足"},
               {"ID":"3","格":"测试","状态":"入口不符"}]
        row,=pattern_ledger.summarize(items)
        self.assertFalse(row["并列审查"])
        self.assertEqual(row["证据"],["1","2"])

class TestJointUse(unittest.TestCase):
    def test_opposite_edge_is_conflict(self):
        a,b=edge(1,"有效"),edge(1,"失效")
        r=joint_use.joint([(a,),(b,)])
        self.assertEqual(r["状态"],"所检条件互斥")
        self.assertEqual(len(r["冲突"]),2)

    def test_negative_path_has_alternative(self):
        a,b=edge(1,"有效"),edge(2,"有效")
        neg=(edge(1,"失效"),edge(2,"失效"))
        self.assertEqual(joint_use.joint([(a,),neg])["状态"],"存在相容假设")
        r=joint_use.joint([(a,),(b,),neg])
        self.assertEqual(r["状态"],"所检条件互斥")
        self.assertEqual(len(r["受阻子句"]),2)

    def test_global_selected_officer_is_same_variable(self):
        r=joint_use.joint([(("总体","指定官",3),),(("总体","指定官",4),)])
        self.assertEqual(r["状态"],"所检条件互斥")

    def test_separate_carriers_are_not_collapsed(self):
        r=joint_use.joint([(("载体",1,"制伏轻重","得宜"),),
                           (("载体",2,"制伏轻重","太过"),)])
        self.assertEqual(r["状态"],"存在相容假设")

    def test_unknown_schema_rejected(self):
        with self.assertRaises(ValueError):
            joint_use.joint([(edge(1,"有效"),edge(2,"有效"))])

    def test_solver_matches_exhaustive_truth_table(self):
        pool=[(edge(i,v),) for i in range(3) for v in ("有效","失效")]
        pool += [tuple(edge(i,"失效") for i in subset)
                 for n in (2,3) for subset in itertools.combinations(range(3),n)]
        for n in range(5):
            for clauses in itertools.combinations(pool,n):
                possible=any(all(any(values[a[1]]==a[-1] for a in c) for c in clauses)
                             for values in itertools.product(("有效","失效"),repeat=3))
                self.assertEqual(joint_use.joint(clauses)["状态"]=="存在相容假设",possible)

    def test_joint_matches_existing_minimum_solver(self):
        clauses=[(edge(1,"有效"),),(edge(1,"失效"),edge(2,"失效"))]
        self.assertIsNotNone(route_dependencies.minimum(clauses))
        self.assertEqual(joint_use.joint(clauses)["状态"],"存在相容假设")

    def test_integration_and_pair_accounting(self):
        s={x["step"]:x["finding"] for x in tuiyan.build_chain("乙亥 辛巳 癸亥 乙卯".split())["chain"]}
        r=s["用神·去留"]["取用路线相容审计"]
        n=len(r["路线索引"])
        self.assertEqual(r["路线对数"],n*(n-1)//2)
        self.assertEqual(r["路线对数"],r["存在相容假设对数"]+r["所检条件互斥对数"])
        self.assertEqual(r["实际用神"],"欠定")
        self.assertIn("统一格局证据",s["取格候选"])

    def test_pairwise_compatible_but_jointly_impossible(self):
        rs=[{"ID":"A","clauses":[(edge(1,"有效"),)]},
            {"ID":"B","clauses":[(edge(2,"有效"),)]},
            {"ID":"C","clauses":[(edge(1,"失效"),edge(2,"失效"))]}]
        for a,b in itertools.combinations(rs,2):
            self.assertEqual(joint_use.joint(a["clauses"]+b["clauses"])["状态"],"存在相容假设")
        result=joint_use.triple_conflicts(rs,set())
        self.assertEqual(result["最小三路线互斥数"],1)
        self.assertEqual(result["样例"][0]["路线"],["A","B","C"])
        self.assertEqual(joint_use.joint(sum((r["clauses"] for r in rs),[]))["状态"],"所检条件互斥")

    def test_no_duplicate_nonminimal_triple(self):
        rs=[{"ID":"A","clauses":[(edge(1,"有效"),)]},
            {"ID":"B","clauses":[(edge(2,"有效"),)]},
            {"ID":"C","clauses":[(edge(1,"失效"),edge(2,"失效"))]}]
        self.assertEqual(joint_use.triple_conflicts(rs,{(0,1)})["最小三路线互斥数"],0)

    def test_triple_index_matches_exhaustive_combinations(self):
        pool=[{"ID":str(i),"clauses":cs} for i,cs in enumerate([
              [(edge(0,"有效"),)],[(edge(1,"有效"),)],[(edge(2,"有效"),)],
              [(edge(0,"失效"),edge(1,"失效"))],[(edge(1,"失效"),edge(2,"失效"))],
              [(edge(0,"失效"),)],[(edge(0,"有效"),),(edge(2,"有效"),)]])]
        incompatible={(i,j) for i,j in itertools.combinations(range(len(pool)),2)
                      if joint_use.joint(pool[i]["clauses"]+pool[j]["clauses"])["状态"]=="所检条件互斥"}
        expected=[ids for ids in itertools.combinations(range(len(pool)),3)
                  if not any(p in incompatible for p in itertools.combinations(ids,2))
                  and joint_use.joint(sum((pool[i]["clauses"] for i in ids),[]))["状态"]=="所检条件互斥"]
        self.assertEqual(joint_use.triple_conflicts(pool,incompatible)["最小三路线互斥数"],len(expected))

    def test_frozen_case_audit(self):
        r=r12a_joint_audit.run()
        print("R12A_JOINT",json.dumps({k:v for k,v in r.items() if k!="逐盘"},ensure_ascii=False))
        self.assertEqual(r["既有基线"]["盘数"],60)
        self.assertEqual(r["去重新增开发对照"]["盘数"]+len(r["R11x重复ID"]),14)
        self.assertGreater(r["全体"]["互斥对数"],0)
        self.assertEqual(r["全体"]["配对总数"],r["全体"]["互斥对数"]+r["全体"]["相容对数"])
        self.assertEqual(r["全体"]["自主取格"],0)

if __name__=="__main__":
    unittest.main()
