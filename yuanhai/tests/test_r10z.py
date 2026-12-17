# -*- coding: utf-8 -*-
"""R10z: verify narrow textual exceptions; not actual strength inference."""
import unittest
from yuanhai.engine import paipan, temporal_layers, tuiyan

def inspect(p):
    return temporal_layers.stage_counterexamples(paipan.build_chart_from_pillars(p.split()))

class TestR10z(unittest.TestCase):
    def test_bing_hai_hour(self):
        r=inspect("甲子 丙寅 丙子 己亥")
        q=r["原典局部反例"][0]
        self.assertEqual(q["日干时支长生"],"绝")
        self.assertEqual(q["原典点名藏干"][0]["干"],"甲")
        self.assertEqual(q["原典点名藏干"][0]["十神"],"偏印")
        self.assertEqual(r["实际旺衰"],"欠定")

    def test_wu_si_hour(self):
        r=inspect("甲子 丙寅 戊子 丁巳")
        q=r["原典局部反例"][0]
        self.assertEqual(q["日干时支长生"],"临官")
        self.assertEqual(q["原典点名藏干"][0]["十神"],"食神")
        self.assertIn("具体对象",q["其他作用待证"])
        self.assertEqual(r["实际取格"],"欠定")

    def test_only_hour_scope(self):
        r=inspect("甲子 乙亥 丙子 戊子")
        self.assertFalse(r["原典局部反例"])
        r=inspect("甲子 己巳 戊子 壬子")
        self.assertFalse(r["原典局部反例"])

    def test_integration(self):
        r=tuiyan.build_chain(["甲子","丙寅","戊子","丁巳"])
        s=next(x["finding"] for x in r["chain"] if x["step"]=="旺衰·强弱分层")
        self.assertEqual(s["生旺死绝反例"]["原典局部反例"][0]["范围"],"戊日巳时")
        self.assertEqual(s["旺衰证据"]["综合旺衰"],"欠定")

if __name__=="__main__":
    unittest.main()
