# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.tools import r13ag_audit as a
class TestR13ag(unittest.TestCase):
    def test_audit(self):
        r=a.run()
        print("R13AG_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["旧盘"],118)
        self.assertEqual(r["去重"],118+r["新合法去重"])
        self.assertEqual(len(r["端点"]),8)
        self.assertTrue(r["锚向量碰撞"]["相同"])
        for row in r["端点"]:
            v=row["模型"]
            self.assertEqual(len(v["逐病象"]),10)
            for q in v["逐病象"]:
                if q["模型"]["N2"]:self.assertTrue(q["模型"]["N3"])
                if q["模型"]["N3"]:self.assertTrue(q["模型"]["N4"])
                self.assertEqual(q["实际程度"],"欠定")
            for m in a.MODELS:
                self.assertEqual(sum(r["正病象评分"].get(m+":"+z,0) for z in ("命中","未命中")),8)
