# -*- coding: utf-8 -*-
import unittest
from yuanhai.engine import effect_paths, print_tradeoff, tuiyan

def graph():
    def node(stem,pos):
        return {"stem":stem,"position":pos,"where":"stem","qi":None}
    return effect_paths.analyze_paths({"偏印":[node("壬","年"),node("壬","月")],
        "食神":[node("丙","时")],"偏财":[node("戊","月")],
        "偏官":[node("庚","年")]},day_stem="甲")

def a(edge,state):
    return {"边":edge,"状态":state,"理由":"显式反事实"}

class TestR11c(unittest.TestCase):
    def test_same_print_and_same_food(self):
        rows=print_tradeoff.inspect(graph())["逐偏印竞争"]
        self.assertEqual(len(rows),4)
        for r in rows:
            i=r["偏印"]["id"]
            self.assertEqual(r["财克印"]["边"],[3,i,"财克印"])
            self.assertEqual(r["印生身"]["边"],[i,5,"印生身"])
            self.assertEqual(r["偏印夺食"]["边"],[i,2,"偏印夺食"])
            self.assertEqual(r["食神原作用"]["边"][0],2)
        self.assertEqual(sum(r["同一财闭环"] for r in rows),2)

    def test_rescue_cost_only_for_named_print(self):
        g=graph()
        assumptions=[a([3,0,"财克印"],"有效"),a([0,5,"印生身"],"失效"),
            a([0,2,"偏印夺食"],"失效"),a([2,3,"食神生财"],"有效")]
        out=print_tradeoff.inspect(g,assumptions)
        rows=out["逐偏印竞争"]
        matched=[r for r in rows if r["双端点代价"]!="欠定"]
        self.assertEqual(len(matched),1)
        self.assertEqual(matched[0]["偏印"]["id"],0)
        self.assertEqual(matched[0]["食神端点"],"所检夺食失效且食神作用有效（假设）")
        self.assertTrue(all(r["生身端点"]=="欠定" for r in rows if r["偏印"]["id"]==1))
        self.assertEqual(out["实际偏印喜忌"],"欠定")

    def test_effective_wealth_does_not_infer_downstream(self):
        out=print_tradeoff.inspect(graph(),[a([3,0,"财克印"],"有效")])
        self.assertTrue(all(r["食神端点"]==r["生身端点"]==r["双端点代价"]=="欠定" for r in out["逐偏印竞争"]))

    def test_integration(self):
        r=tuiyan.build_chain(["甲戌","丙寅","甲戌","壬申"])
        f=next(x["finding"] for x in r["chain"] if x["step"]=="病药·救应")
        self.assertTrue(f["偏印双端点竞争"]["逐偏印竞争"])
        self.assertEqual(f["偏印双端点竞争"]["实际救应"],"欠定")

if __name__=="__main__":
    unittest.main()
