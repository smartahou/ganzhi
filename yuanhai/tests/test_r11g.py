# -*- coding: utf-8 -*-
import json
import unittest
from yuanhai.tools import r11g_root_audit as r, r11e_autonomy_audit as a

class TestR11g(unittest.TestCase):
    def test_root_definitions(self):
        x=r.run()
        self.assertEqual(len(x["命例"]),20)
        self.assertEqual(x["主比较"]["同类本气"]["总数"],12)
        self.assertEqual([v["历法形式相容"] for v in x["异文"]],[True,False])
        c=next(v for v in x["命例"] if v["id"]=="R10S-03")
        self.assertEqual(c["预测"]["无冲同类本气"],"旺")
        self.assertEqual(c["预测"]["同干本气"],"弱")
        self.assertEqual(c["预测"]["同干全藏"],"旺")
        self.assertTrue(all(v["依托效力"]=="欠定" for v in c["根"]))
        self.assertTrue(all(v["实际旺衰"]=="欠定" for v in x["命例"]))
        print("R11G_ROOT "+json.dumps(x,ensure_ascii=False))

    def test_new_context_and_autonomy(self):
        x=r.inspect(["甲午","丁卯","戊子","戊午"])
        self.assertEqual(len(x["根"]),2)
        self.assertTrue(all(v["干"]=="己" and v["冲对象"] for v in x["根"]))
        self.assertEqual(x["预测"]["同类全藏"],"旺")
        self.assertEqual(x["预测"]["同类本气"],"弱")
        out=a.run(a.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),))
        self.assertEqual(out["总体"]["样本"],39)
        self.assertEqual(out["总体"]["成功运行"],39)
        print("R11G_AUTONOMY "+json.dumps(out["总体"],ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
