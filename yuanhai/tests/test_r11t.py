# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.tools import r11t_wealth_officer_audit as audit

class TestR11t(unittest.TestCase):
    def test_frozen_target_scope(self):
        r=audit.run()
        self.assertEqual(r["单事实路线"],45)
        self.assertEqual(r["命例数"],10)
        self.assertLessEqual(r["去重边数"],45)
        self.assertEqual(r["严格逐边标签数"],0)
        self.assertEqual(r["自主新裁决"],0)
        for x in r["原文角色反例"]:
            self.assertEqual(x["原局同干"],[])
            self.assertEqual(x["原局正官载体"],[])
        self.assertTrue(next(x for x in r["原文角色反例"] if x["id"]=="C-YH-007")["原局七杀载体"])
        self.assertEqual(r["全局覆盖"]["样本"],39)
        print("R11T_WEALTH "+json.dumps({k:v for k,v in r.items() if k not in ("逐边","原文角色反例")},ensure_ascii=False))
        print("R11T_CASES "+json.dumps({id:[{"源":x["源"],"官":x["官"]} for x in r["逐边"] if x["id"]==id] for id in sorted({x["id"] for x in r["逐边"]})},ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
