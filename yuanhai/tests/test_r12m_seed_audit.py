# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.engine import efficacy_hypotheses as hyp, paipan
from yuanhai.tools import r12b_text_effect_audit as old,r12m_seed_audit as audit

class TestEfficacyHypotheses(unittest.TestCase):
    def test_frozen_source_comparison(self):
        r=audit.run()
        print("R12M_SEEDS",json.dumps({k:v for k,v in r.items() if k!="逐盘"},ensure_ascii=False))
        self.assertEqual(r["阶段盘"],14)
        for s in r["模型"].values():
            self.assertEqual(s["正例命中"]+s["正例未命中"],16)
        self.assertEqual(r["模型"]["结构全有效"]["正例命中"],16)
        self.assertEqual(r["模型"]["结构全有效"]["负例冲突"],1)
        self.assertGreater(r["模型"]["结构全有效"]["强读互斥盘"],0)

    def test_hypotheses_are_subsets_and_do_not_mutate(self):
        p="戊子 丁巳 甲辰 丙寅".split()
        g=old.graph(p,"壬戌")
        before=json.dumps(g,ensure_ascii=False,sort_keys=True)
        r=hyp.inspect(paipan.build_chart_from_pillars(p),g)
        self.assertEqual(set(r),set(hyp.MODELS))
        self.assertTrue(all(set(es)<=set(r["结构全有效"]) for es in r.values()))
        self.assertEqual(before,json.dumps(g,ensure_ascii=False,sort_keys=True))

    def test_missing_hour_sensitivity(self):
        r=audit.blade_sensitivity()
        print("R12M_BLADE",json.dumps(r,ensure_ascii=False))
        self.assertEqual(r["原典命例数"],1)
        self.assertEqual(r["时柱敏感性数"],12)
        self.assertEqual(r["模型"]["合杀窄域"]["正例命中"],12)
        self.assertEqual(r["模型"]["合杀窄域"]["强读推得负例"],12)
        self.assertEqual(r["模型"]["结构全有效"]["负例冲突"],12)

    def test_missing_root_is_abstention_not_negative(self):
        p="庚申 己卯 甲寅 甲子".split()
        g=old.graph(p)
        r=hyp.inspect(paipan.build_chart_from_pillars(p),g)
        self.assertTrue(r["合杀窄域"])
        self.assertTrue(all(c["量词"]=="全部边有效" for c in hyp.assumptions(g,r["合杀窄域"])))
        with self.assertRaises(ValueError):
            hyp.assumptions(g,[(999,0,"不存在")])

if __name__=="__main__":
    unittest.main()
