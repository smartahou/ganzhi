# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.engine import paipan,command_scan
from yuanhai.tools import r12h_command_audit
class TestCommandCarriers(unittest.TestCase):
    def test_nonhidden_command_is_not_invented(self):
        r=command_scan.for_chart(paipan.build_chart_from_pillars("癸丑 辛酉 乙卯 癸未".split()))
        g=next(x for x in r["命名与真实载体"] if x["命名干"]=="庚")
        self.assertEqual(g["月藏同干"],[])
        self.assertEqual(g["其他同干载体"],[])
        self.assertTrue(g["同五行异干载体"])
        self.assertEqual(g["实际获得司权"],"欠定")
    def test_nonhidden_command_present_elsewhere(self):
        r=command_scan.for_chart(paipan.build_chart_from_pillars("庚申 乙酉 丙申 丙申".split()))
        g=next(x for x in r["命名与真实载体"] if x["命名干"]=="庚")
        self.assertEqual(g["月藏同干"],[])
        self.assertTrue(g["其他同干载体"])
    def test_audit(self):
        r=r12h_command_audit.run()
        print("R12H_COMMAND",json.dumps({k:v for k,v in r.items() if k!="逐盘"},ensure_ascii=False))
        self.assertEqual(r["盘数"],89)
        self.assertEqual(r["有真实时点候选"],0)
        self.assertGreater(r["命名无实体盘"],0)
        self.assertGreater(r["月藏外同干实见盘"],0)
        self.assertGreater(r["扩展类别盘"],0)
if __name__=="__main__":
    unittest.main()
