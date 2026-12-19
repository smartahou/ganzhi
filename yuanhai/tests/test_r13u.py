# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.tools import r13u_audit
class TestR13u(unittest.TestCase):
    def test_audit(self):
        r=r13u_audit.run()
        print("R13U_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["去重"],107)
        self.assertEqual(len(r["西方运"]),10)
        # Model disagreement is a research result, not an implementation failure.
        for m in ("H11","H13"):
            for row in r["端点"]+r["西方运"]:
                x=row["模型"][m]
                self.assertGreaterEqual(x["Z2"]["链数"],x["Z1"]["链数"])
                self.assertGreaterEqual(x["Z2"]["链数"],x["Z3"]["链数"])
                self.assertGreaterEqual(x["Z3"]["链数"],x["Z1"]["链数"])
                self.assertEqual(x["Z2"]["新增有效"],x["Z2"]["新增"])
                self.assertEqual(x["Z3"]["新增有效"]+x["Z3"]["新增未决"],x["Z3"]["新增"])
                self.assertEqual(x["Z2"]["新增"],x["Z3"]["新增"])
            for q in ("Z2","Z3"):
                for label in ("正例:吻合","正例:冲突","正例:弃权","强读负例:吻合","强读负例:冲突","强读负例:弃权"):
                    self.assertEqual(r["窄域回归"][m].get(q+":"+label,0),r["窄域回归"][m].get("Z1:"+label,0))
