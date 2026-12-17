# -*- coding: utf-8 -*-
"""R11b: same-carrier competition and independently assumed outcomes."""
import unittest
from yuanhai.engine import effect_paths, killer_remedies, tuiyan

def graph():
    def node(stem,position):
        return {"stem":stem,"position":position,"where":"stem","qi":None}
    return effect_paths.analyze_paths({
        "偏官":[node("庚","年"),node("庚","时")],
        "偏印":[node("壬","月")],
        "食神":[node("丙","时")],
        "比肩":[node("甲","年")],
        "偏财":[node("戊","月")]},day_stem="甲")

def assumption(e,state):
    return {"边":e,"状态":state,"理由":"反事实实验"}

class TestR11b(unittest.TestCase):
    def test_shared_nodes_exact(self):
        r=killer_remedies.inspect(graph())
        self.assertEqual(len(r["逐杀"]),2)
        for i,k in enumerate(r["逐杀"]):
            self.assertEqual(k["杀"]["id"],i)
            self.assertEqual(len(k["印与制杀竞争"]),1)
            q=k["印与制杀竞争"][0]
            self.assertEqual((q["印"],q["食伤"],q["杀"]),(2,3,i))
            self.assertEqual(q["食伤制杀"]["边"],[3,i,"食伤制杀"])
            self.assertEqual(q["印制食伤"]["边"],[2,3,"偏印夺食"])
            self.assertEqual(k["杀印生身"][0]["克印候选"][0]["边"],[5,2,"财克印"])

    def test_support_and_attack_can_coexist(self):
        g=graph()
        a=[assumption([4,6,"比劫助身"],"有效"),
           assumption([0,6,"杀攻身"],"有效"),
           assumption([0,2,"杀生印"],"有效"),
           assumption([2,6,"印生身"],"有效")]
        r=killer_remedies.inspect(g,assumptions=a,strength="身弱")
        k=r["逐杀"][0]
        self.assertEqual(k["比劫扶身"][0]["状态"],"有效")
        self.assertEqual(k["杀印生身"][0]["与攻身对照"],"所检杀印生身与杀攻身并见（假设）")
        self.assertEqual(r["逐杀"][1]["杀攻身"]["状态"],"欠定")
        self.assertEqual(r["实际用神"],"欠定")

    def test_disabled_attack_local_not_global(self):
        a=[assumption([0,6,"杀攻身"],"失效"),
           assumption([0,2,"杀生印"],"有效"),
           assumption([2,6,"印生身"],"有效"),
           assumption([2,3,"偏印夺食"],"有效"),
           assumption([3,0,"食伤制杀"],"有效")]
        r=killer_remedies.inspect(graph(),assumptions=a)
        k=r["逐杀"][0]
        self.assertEqual(k["杀印生身"][0]["与攻身对照"],"所检杀印生身且此杀不攻身（假设）")
        self.assertEqual(k["印与制杀竞争"][0]["食伤制杀"]["状态"],"有效")
        self.assertEqual(k["实际制伏得宜"],"欠定")
        self.assertEqual(r["逐杀"][1]["杀攻身"]["状态"],"欠定")

    def test_chain(self):
        r=tuiyan.build_chain(["庚子","戊寅","戊子","丁巳"])
        s=next(x["finding"] for x in r["chain"] if x["step"]=="病药·救应")
        self.assertTrue(s["制杀与扶身竞争"]["逐杀"])
        self.assertEqual(s["制杀与扶身竞争"]["实际优先级"],"欠定")

if __name__=="__main__":
    unittest.main()
