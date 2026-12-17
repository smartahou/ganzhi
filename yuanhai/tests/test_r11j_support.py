# -*- coding: utf-8 -*-
import json
import unittest
from yuanhai.tools import r11j_support_root_audit as s

class TestR11jSupport(unittest.TestCase):
    def test_weak_cases_distinguish_print_and_peer(self):
        a=s.inspect(["丙子","辛卯","丙子","辛卯"])
        self.assertTrue(a["日主全藏无根"])
        prints=[r for r in a["扶身载体"] if r["载体"]["十神"]=="正印"]
        self.assertEqual(len(prints),2)
        self.assertTrue(all(r["自身为藏干"] and len(r["同类其他藏根"])==1 for r in prints))
        self.assertTrue(all(r["结构克合线索"] for r in prints))
        self.assertEqual(a["预测"]["有印"],"旺") # deliberately false hypothesis
        self.assertEqual(a["预测"]["有透印且同类藏根"],"弃权")
        b=s.inspect(["乙酉","壬午","壬午","癸卯"])
        peer=next(r for r in b["扶身载体"] if r["载体"]["干"]=="癸")
        self.assertEqual(peer["同类其他藏根"],[])
        self.assertEqual(peer["实际生扶"],"欠定")

    def test_rooted_print_with_pressure(self):
        a=s.inspect(["庚子","戊寅","戊子","丁巳"])
        p=next(r for r in a["扶身载体"] if r["载体"]["干"]=="丁")
        self.assertEqual(len(p["同类其他藏根"]),2)
        self.assertEqual(p["同干其他藏根"],[])
        self.assertTrue(any(r["干"]=="癸" and "克" in r["关系"] for r in p["结构克合线索"]))
        self.assertEqual(a["预测"]["有透印且同类藏根"],"旺")
        self.assertEqual(a["实际旺衰"],"欠定")

    def test_shared_roots_not_independent_force(self):
        a=s.inspect(["丁未","丁未","己亥","丁卯"])
        rows=[r for r in a["扶身载体"] if r["载体"]["干"]=="丁" and not r["自身为藏干"]]
        self.assertEqual(len(rows),3)
        self.assertEqual(len({tuple(x["id"] for x in r["同干其他藏根"]) for r in rows}),1)
        self.assertEqual(len(rows[0]["同干其他藏根"]),2)
        self.assertTrue(all(r["实际生扶"]=="欠定" for r in rows))

    def test_positive_only_scores(self):
        a=s.run()
        for g in ("主比较","A语境","待校眉批"):
            for r in a[g].values():
                self.assertEqual(r["作答"]+r["弃权"],r["总数"])
                self.assertEqual(r["吻合"]+len(r["反例"]),r["作答"])
        self.assertEqual(a["主比较"]["有印"]["总数"],12)
        self.assertIn("C-YH-021",a["主比较"]["有印"]["反例"])
        print("R11J_SUPPORT "+json.dumps({k:v for k,v in a.items() if k!="命例"},ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
