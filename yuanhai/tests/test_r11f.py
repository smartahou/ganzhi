# -*- coding: utf-8 -*-
import json
import unittest
from yuanhai.tools import r11f_strength_experiment as exp, r11e_autonomy_audit as audit

class TestR11f(unittest.TestCase):
    def test_selective_abstention(self):
        self.assertEqual(exp.agree("旺","旺"),"旺")
        self.assertEqual(exp.agree("弱","弱","弱"),"弱")
        self.assertEqual(exp.agree("中","弱"),"弃权")
        self.assertEqual(exp.agree("旺","弱"),"弃权")

    def test_frozen_comparison(self):
        r=exp.run()
        self.assertEqual(len(r["命例"]),18)
        self.assertEqual(len({tuple(x["四柱"]) for x in r["命例"]}),18)
        self.assertEqual(r["明确标签合计（含暂校读）"]["本气根基线"]["总数"],11)
        self.assertEqual(r["分组"]["A明确全局"]["本气根基线"]["总数"],7)
        for scores in [r["明确标签合计（含暂校读）"],*r["分组"].values()]:
            for x in scores.values():
                self.assertEqual(x["作答"]+x["弃权或中间态"],x["总数"])
                self.assertEqual(x["吻合"]+x["相反"],x["作答"])
        print("R11F_STRENGTH "+json.dumps(r,ensure_ascii=False))

    def test_expanded_autonomy(self):
        r=audit.run(audit.EXPANDED)
        self.assertEqual(r["总体"]["样本"],38)
        self.assertEqual(r["总体"]["成功运行"],38)
        self.assertEqual(r["分组"]["异本候选"]["样本"],2)
        self.assertEqual(r["分组"]["旧R5留出"]["样本"],5)
        print("R11F_AUTONOMY "+json.dumps({"总体":r["总体"],"分组":r["分组"]},ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
