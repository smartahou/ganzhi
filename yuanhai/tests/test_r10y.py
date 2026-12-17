# -*- coding: utf-8 -*-
"""R10y: command names are not hidden-stem membership or actual strength."""
import unittest
from yuanhai.engine import month_command, temporal_layers, paipan, shishen_profile, tuiyan
from yuanhai.tests.test_r9m import ctx

def mao(d):
    return ctx(d,"惊蛰","清明","春分")

class TestR10y(unittest.TestCase):
    def test_mao_nominal_boundaries(self):
        for d,g in [(0,"甲"),(9.5,"甲"),(10,"乙"),(29.5,"乙"),(30,None)]:
            r=month_command.reading("卯","戊",mao(d))
            self.assertIsNone(r["分版本候选"][0]["候选干"])
            b=r["分版本候选"][1]
            self.assertEqual(b["候选干"],g)
            self.assertEqual(b["是否月藏干"],None if g is None else g=="乙")
            self.assertEqual(r["实际司令"],"欠定")
        self.assertEqual(month_command.reading("卯","戊",ctx(1))["月内时间"]["状态"],"欠定")

    def test_membership_audit(self):
        r=month_command.membership_audit()
        self.assertEqual(len(r["逐月读法"]),8)
        self.assertEqual(r["含非藏干的月读法数"],4)
        rows={(x["读法"],x["月支"]):x for x in r["逐月读法"]}
        for key,stem,days in [(("A","酉"),"庚",7),(("B","酉"),"庚",10),
                              (("B","卯"),"甲",10),(("B","亥"),"戊",7)]:
            self.assertEqual(rows[key]["分日有而月藏无"],[stem])
            self.assertEqual(rows[key]["分日非藏名义日数"],days)
        self.assertEqual(r["同一时段多气用事"],"欠定")

    def test_command_does_not_create_hidden_killer(self):
        p=["庚申","己卯","戊子","癸丑"]
        chart=paipan.build_chart_from_pillars(p)
        pos=shishen_profile.build_profile(chart)["positions"]
        self.assertNotIn("偏官",pos)
        for d,expected in [(1,"偏官"),(11,"正官")]:
            r=temporal_layers.officer_timing("戊","卯",pos,mao(d))
            b=r["版本候选"][1]
            self.assertEqual(b["官杀类别"],expected)
            self.assertEqual(b["原局同干官杀存在"],d==11)
            self.assertFalse(r["原局官杀俱见"])
            self.assertEqual(r["实际去留"],"欠定")
            c=tuiyan.build_chain(p,jie_ctx=mao(d))
            s=next(x["finding"] for x in c["chain"] if x["step"]=="排盘·十神")
            self.assertEqual(s["十神计数"]["七杀"],0)
            self.assertEqual(s["十神计数"]["正官"],1)

if __name__=="__main__":
    unittest.main()
