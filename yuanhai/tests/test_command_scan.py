# -*- coding: utf-8 -*-
import unittest
import json
from yuanhai.engine import command_scan as s, month_command, tuiyan

def ctx(branch,days,length=31):
    bs="寅卯辰巳午未申酉戌亥子丑"
    nxt=bs[(bs.index(branch)+1)%12]
    return {"birth_jd":100+days,"prev_jie":{"name":month_command.JIE[branch],"jd":100},
            "next_jie":{"name":month_command.JIE[nxt],"jd":100+length}}

class TestCommandScan(unittest.TestCase):
    def test_all_twelve_and_old_seven(self):
        a=s.audit()
        print("R12G_SCAN",json.dumps(a,ensure_ascii=False))
        self.assertEqual(a["月数"],12)
        self.assertEqual(a["旧B相合月数"],7)
        self.assertEqual(a["日干月支组合"],120)
        self.assertEqual(a["非藏干月份"],{"子":["壬"],"卯":["甲"],"午":["丙"],"申":["己"],"酉":["庚"],"亥":["戊"]})
        self.assertEqual(a["唯一五行方向"],30)
        self.assertEqual(a["唯一六格"],12)
        self.assertEqual(a["唯一十神"],0)

    def test_wu_has_unfilled_last_day(self):
        self.assertEqual(s.inspect("午","甲",ctx("午",28.9))["时点候选"]["干"],"己")
        self.assertEqual(s.inspect("午","甲",ctx("午",29))["时点状态"],"超出名义范围")
        self.assertEqual(s.inspect("午","甲")["名义总日数"],29)

    def test_shen_extra_ji_never_creates_carrier(self):
        r=s.inspect("申","甲",ctx("申",1))
        self.assertEqual(r["时点候选"]["干"],"己")
        self.assertFalse(r["时点候选"]["属月藏干"])
        self.assertEqual(r["实际司令"],"欠定")
        self.assertEqual(s.inspect("申","甲",ctx("申",7))["时点候选"]["干"],"戊")

    def test_xu_scan_reading_ding_not_ren(self):
        self.assertEqual(s.inspect("戌","甲",ctx("戌",9))["时点候选"]["干"],"丁")

    def test_you_conflict_and_family_distinction(self):
        r=s.inspect("酉","甲",ctx("酉",8))
        self.assertTrue(r["时点候选冲突"])
        self.assertEqual(set(r["六格类别并集"]),{"官","杀"})
        self.assertIsNone(r["已列唯一六格"])
        self.assertEqual(r["已列唯一五行方向"],"克")

    def test_missing_context_and_wrong_jie(self):
        self.assertIsNone(s.inspect("子","甲")["时点候选"])
        self.assertIsNone(s.inspect("子","甲",ctx("丑",1))["时点候选"])

    def test_all_boundaries(self):
        for b,items in s.TABLE.items():
            x=0
            for g,n in items:
                self.assertEqual(s.inspect(b,"甲",ctx(b,x))["时点候选"]["干"],g)
                self.assertEqual(s.inspect(b,"甲",ctx(b,x+n-.01))["时点候选"]["干"],g)
                x+=n
            self.assertIsNone(s.inspect(b,"甲",ctx(b,x))["时点候选"])

    def test_integration(self):
        chain=tuiyan.build_chain("乙亥 辛巳 癸亥 乙卯".split())["chain"]
        steps={r["step"]:r["finding"] for r in chain}
        self.assertEqual(steps["旺衰·强弱分层"]["影印月令分日"]["月支"],"巳")
        self.assertEqual(steps["取格候选"]["影印分日类别"]["实际取格"],"欠定")

if __name__=="__main__":
    unittest.main()
