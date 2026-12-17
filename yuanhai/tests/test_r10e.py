# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import heju, tuiyan

def inspect(branches, extra=None):
    chart = {"pillars": [{"position": pos, "branch": b}
                          for pos,b in zip(("年","月","日","时"),branches)]}
    return heju.inspect_clash_scope(chart,extra)

class TestR10e(unittest.TestCase):
    def test_all_directed_double_clashes(self):
        for x,y in [q for a,b in heju.LIUCHONG for q in ((a,b),(b,a))]:
            with self.subTest(x=x,y=y):
                r=inspect([x,y,x,next(b for b in "子丑寅卯辰巳午未申酉戌亥" if b not in (x,y))])
                entry=next(e for e in r["重支冲结构"] if e["重支"]==x)
                self.assertEqual(entry["结构冲对数"],2)
                self.assertEqual(entry["实际冲效力"],"欠定")
                self.assertEqual(len(r["月支冲审查"]["结构冲对"]),2)
                self.assertEqual(entry["底本例外适用范围"].startswith("P079"),
                                 (x,y) in (("子","午"),("寅","申")))
                self.assertTrue(r["月支冲审查"]["出生月令不变"])
                self.assertEqual(r["月支冲审查"]["提纲取用受损"],"欠定")

    def test_double_hai_with_yin(self):
        r=inspect("亥巳亥卯",["寅","午"])
        self.assertEqual(len(r["结构冲对"]),2)
        self.assertEqual(len(r["结构六合对"]),2)
        self.assertEqual(len(r["冲合共享载体"]),2)
        self.assertFalse(r["重复冲例外"])
        self.assertTrue(all(x["优先级"]=="欠定" for x in r["冲合共享载体"]))
        self.assertEqual(r["重支冲结构"][0]["阶段"],"原局")

    def test_two_zi_external_wu(self):
        r=inspect("子卯子卯",["午"])
        self.assertEqual(len(r["结构冲对"]),2)
        self.assertEqual(r["重支冲结构"][0]["阶段"],"含外加支")
        self.assertTrue(r["重复冲例外"])
        self.assertIn("二子冲午例",r["重复冲例外"][0]["竞争"])

    def test_three_si_external_hai(self):
        r=inspect("巳巳寅巳",["亥"])
        self.assertEqual(len(r["结构冲对"]),3)
        self.assertEqual(r["重支冲结构"][0]["结构冲对数"],3)
        self.assertFalse(r["重复冲例外"])
        self.assertEqual(r["重支冲结构"][0]["底本例外适用范围"],"无对应字面例外")

    def test_s11_exposes_source_and_overlap(self):
        # Synthetic fixture; not a historical or personal birth record.
        r=tuiyan.build_chain(["丁亥","乙巳","辛亥","辛卯"],dayun_ganzhi="壬寅",liunian_ganzhi="丙午")
        f=next(s["finding"] for s in r["chain"] if s["step"]=="岁运引动")
        self.assertEqual(f["外加支来源"],["大运","流年"])
        self.assertEqual(len(f["并入岁运后冲合权限"]["冲合共享载体"]),2)

if __name__=="__main__":
    unittest.main()
