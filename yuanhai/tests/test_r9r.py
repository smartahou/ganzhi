# -*- coding: utf-8 -*-
import unittest
from yuanhai.tools import r9_permission_audit as r

class TestPermissionAudit(unittest.TestCase):
    def test_frozen_groups_and_policies(self):
        out=r.run()
        self.assertEqual(out["组数"],8)
        self.assertEqual(out["命例数"],6)
        p={x["假设"]:x for x in out["假设对照"]}
        self.assertEqual(p["全部结构边保留"]["矛盾组数"],0)
        self.assertTrue(all(x["矛盾组数"]>0 for k,x in p.items() if k!="全部结构边保留"))

    def test_distant_visible_and_hidden(self):
        out=r.run()
        p={x["假设"]:x for x in out["假设对照"]}
        self.assertTrue(any(x["命例"]=="C-YH-009" for x in p["仅相距不超过二柱"]["矛盾证据"]))
        self.assertTrue(any(x["原文"]=="反生月中七杀" for x in p["至少一方透干"]["矛盾证据"]))
        self.assertTrue(any(x["命例"]=="C-YH-024" for x in p["仅目标透干"]["矛盾证据"]))

    def test_existential_not_all(self):
        g=next(x for x in r.build_groups() if x["原文"]=="反生月中七杀")
        self.assertEqual(len(g["至少一边有效"]),2)
        self.assertEqual({e["源"]["position"] for e in g["至少一边有效"]},{"年","日"})
        self.assertTrue(all(e["源"]["where"]==e["目标"]["where"]=="hidden" for e in g["至少一边有效"]))
