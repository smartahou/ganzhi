# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.tools import r11u_source_challenge as audit

class TestR11u(unittest.TestCase):
    def test_expanded_source_challenges(self):
        r=audit.run()
        self.assertEqual(r["新增数"],14)
        self.assertEqual(r["扩充生产覆盖"]["样本"],53)
        self.assertEqual(r["集合正例筛选"]["结构存在"],5)
        self.assertLess(r["集合正例筛选"]["源透干"],5)
        self.assertLess(r["集合正例筛选"]["源目标均透干"],5)
        rows={x["id"]:x for x in r["逐例"]}
        self.assertEqual(rows["R11U-13"]["原文源十神"],["食神"])
        self.assertEqual(rows["R11U-13"]["已建同对象伤官伤官星边数"],0)
        self.assertGreater(rows["R11U-13"]["原文癸丙克向数"],0)
        self.assertIn("所列字面条件通过",rows["R11U-11"]["原有入口读法"])
        self.assertIn("所列字面条件通过",rows["R11U-10"]["原有入口读法"])
        print("R11U_NEW "+json.dumps(r,ensure_ascii=False))
if __name__=="__main__":
    unittest.main()
