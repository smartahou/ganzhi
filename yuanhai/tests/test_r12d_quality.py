# -*- coding: utf-8 -*-
import json
import unittest
from yuanhai.tools import r12d_quality_audit as audit, r12b_text_effect_audit as a
from yuanhai.engine import effect_role_semantics, tuiyan

class TestQualityChallenge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=audit.run()
        cls.rows={r["ID"]:r for r in cls.result["逐例"]}

    def test_new_source_inventory(self):
        r=self.result
        print("R12D_QUALITY",json.dumps({k:v for k,v in r.items() if k!="逐例"},ensure_ascii=False))
        self.assertEqual(r["旧库"],74)
        self.assertEqual(r["形式合法"],12)
        self.assertEqual(r["不合ID"],["R12D-X"])
        self.assertGreater(r["新四柱"],0)

    def test_absence_words_are_not_all_hidden_absence(self):
        for ident,key in [("R12D-01","全藏无财读法相反"),("R12D-02","全藏无土读法相反"),
                          ("R12D-11","全藏无木读法相反"),("R12D-12","全藏无土读法相反")]:
            self.assertTrue(self.rows[ident][key],ident)
        self.assertEqual(len(self.rows["R12D-01"]["财载体"]),2)

    def test_exact_two_positive_edges(self):
        for ident in ("R12D-03","R12D-04"):
            r=self.rows[ident]["文本投影"]
            self.assertEqual(len(r["必然边"]),1)
            self.assertEqual(r["必然边"][0]["状态"],"有效")
        r,=self.rows["R12D-04"]["双端语义"]
        self.assertEqual(r["源端语义"],"官源可能耗泄")
        self.assertEqual(r["实际得失"],"欠定")

    def test_transformation_baseline_counterexample(self):
        r=self.rows["R12D-05"]["化气候选"][0]
        self.assertTrue(r["近似真化基线"])
        self.assertEqual(r["实际合化"],"欠定")
        self.assertFalse(self.rows["R12D-06"]["化气候选"][0]["近似真化基线"])

    def test_source_and_target_are_not_two_edges(self):
        g=a.graph("己酉 丙子 丙寅 辛卯".split())
        edge,=a.select(g,"官生印",lambda s,t:s["position"]=="月" and s["stem"]=="癸" and t["position"]=="时" and t["stem"]=="乙")
        facts=[{"边":edge,"状态":"有效","理由":"条件测试"}]
        for i in edge[:2]:
            rows=effect_role_semantics.inspect(g,selected_use=i,assumptions=facts)["逐边双端"]
            r,=[r for r in rows if r["边"]==edge]
            self.assertEqual(r["作用状态"],"有效")
            self.assertEqual(r["指定用在源端"],i==edge[0])
            self.assertEqual(r["指定用在目标端"],i==edge[1])
            self.assertEqual(r["实际得失"],"欠定")
        self.assertEqual(len({tuple(r["边"]) for r in rows}),len(rows))

    def test_integrated(self):
        chain=tuiyan.build_chain("己酉 丙子 丙寅 辛卯".split())["chain"]
        step=next(x["finding"] for x in chain if x["step"]=="用神·去留")
        self.assertTrue(step["生出与生入双端语义"]["逐边双端"])

if __name__=="__main__":
    unittest.main()
