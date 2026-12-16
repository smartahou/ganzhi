# -*- coding: utf-8 -*-
import unittest
from yuanhai.engine import month_command as m, tuiyan

def ctx(d, prev="白露", nxt="寒露", mid="秋分", length=30.5):
    return {"birth_jd":2450000+d,"prev_jie":{"name":prev,"jd":2450000},
            "next_jie":{"name":nxt,"jd":2450000+length},
            "zhongqi":{"name":mid,"jd":2450015}}

class TestMonthCommand(unittest.TestCase):
    def test_yu_conflict_and_gap(self):
        for d,expected in [(0,["庚","庚"]),(7,["辛","庚"]),(10,["辛","辛"]),(15,[None,"辛"]),(30,[None,None])]:
            r=m.reading("酉","甲",ctx(d))
            self.assertEqual([x["候选干"] for x in r["分版本候选"]],expected)
            self.assertEqual(r["实际司令"],"欠定")
        self.assertEqual(m.reading("酉","甲",ctx(8))["跨读法比较"],"冲突")
        self.assertEqual(m.reading("酉","甲",ctx(15))["跨读法比较"],"证据不足")

    def test_yin_boundaries(self):
        for d,g in [(0,"戊"),(7,"丙"),(14,"甲"),(29,"甲"),(30,None)]:
            r=m.reading("寅","甲",ctx(d,"立春","惊蛰","雨水"))
            self.assertEqual(r["分版本候选"][1]["候选干"],g)
        self.assertEqual(m.reading("寅","甲")["分版本候选"][1]["状态"],"时刻欠定")
        self.assertEqual(m.reading("寅","甲",ctx(10))["月内时间"]["状态"],"欠定")

    def test_branch_member_distinction(self):
        r=m.reading("亥","甲",ctx(1,"立冬","大雪","小雪"))
        b=r["分版本候选"][1]
        self.assertEqual(b["候选干"],"戊")
        self.assertFalse(b["是否月藏干"])
        self.assertEqual(b["候选十神"],"偏财")

    def test_solstice(self):
        for d,pos in [(14,"前"),(15,"交点（原文未定）"),(16,"后")]:
            r=m.reading("子","甲",ctx(d,"大雪","小寒","冬至"))
            self.assertEqual(r["二至条件"]["位置"],pos)
        self.assertIn("不甚忌水",m.reading("子","丙",ctx(16,"大雪","小寒","冬至"))["二至条件"]["原文条件描述"])
        self.assertIsNone(m.reading("午","庚",ctx(14,"芒种","小暑","夏至"))["二至条件"]["原文条件描述"])
        self.assertIn("金略有气",m.reading("午","庚",ctx(16,"芒种","小暑","夏至"))["二至条件"]["原文条件描述"])
        self.assertEqual(m.reading("子","甲",ctx(16,"大雪","小寒","秋分"))["二至条件"]["位置"],"欠定")

    def test_integration(self):
        x=tuiyan.build_chain(["甲申","癸酉","甲寅","丙寅"],jie_ctx=ctx(8))
        s=next(s for s in x["chain"] if s["step"]=="月令提纲")
        self.assertEqual(s["finding"]["分日司权候选"]["跨读法比较"],"冲突")
        self.assertEqual(s["finding"]["分日司权候选"]["实际得令"],"欠定")

    def test_cached_after_flag_not_used(self):
        c=ctx(8)
        c["zhongqi"]["after"]=True
        x=tuiyan.build_chain(["甲申","癸酉","甲寅","丙寅"],jie_ctx=c)
        s=next(s for s in x["chain"] if s["step"]=="月令提纲")
        self.assertIn("秋分前",s["finding"]["节气深浅"])
        self.assertEqual(s["finding"]["月内时间"]["中气位置"],"前")
