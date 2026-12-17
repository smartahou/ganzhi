# -*- coding: utf-8 -*-
import unittest
from yuanhai.engine import temporal_layers as t, tuiyan
from yuanhai.tests.test_r9m import ctx

class TestR10w(unittest.TestCase):
    def test_yin_yang_and_conflict(self):
        for dm,expected in (("甲",["正官","偏官"]),("乙",["偏官","正官"])):
            r=t.officer_timing(dm,"酉",{},ctx(8))
            self.assertEqual([x["官杀类别"] for x in r["版本候选"]],expected)
            self.assertTrue(r["官杀司令候选冲突"])
            self.assertEqual(r["实际去留"],"欠定")
            a,b=r["逐干"]
            self.assertEqual(a["四时"],b["四时"])
            self.assertEqual([x["十二长生"]["位"] for x in (a,b)],["帝旺","临官"])
    def test_missing_context_and_nominal_gap(self):
        for c in (None,ctx(8,"立春","惊蛰","雨水")):
            r=t.officer_timing("甲","酉",{},c)
            self.assertEqual([x["候选干"] for x in r["版本候选"]],[None,None])
        r=t.officer_timing("甲","酉",{},ctx(15))
        self.assertEqual([x["候选干"] for x in r["版本候选"]],[None,"辛"])
        self.assertFalse(r["官杀司令候选冲突"])
        self.assertEqual(r["实际官杀强弱"],"欠定")
    def test_no_added_occurrences(self):
        r=t.officer_timing("甲","酉",{"正官":[{"stem":"辛","position":"月","where":"hidden"}]},ctx(8))
        self.assertFalse(r["原局官杀俱见"])
        self.assertEqual([len(x["原局载体"]) for x in r["逐干"]],[0,1])
        self.assertEqual([x["原局同干官杀存在"] for x in r["版本候选"]],[True,False])
    def test_chain(self):
        r=tuiyan.build_chain(["庚申","乙酉","甲子","辛未"],jie_ctx=ctx(8))
        s=next(x["finding"] for x in r["chain"] if x["step"]=="用神·去留")
        self.assertTrue(s["官杀节气深浅"]["原局官杀俱见"])
        self.assertTrue(s["官杀节气深浅"]["官杀司令候选冲突"])
        self.assertEqual(s["官杀节气深浅"]["实际去留"],"欠定")
if __name__=="__main__":
    unittest.main()
