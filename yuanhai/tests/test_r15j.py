# -*- coding: utf-8 -*-
"""R15j: C1a vs C1b via 印格偏正×财 endpoints (frozen directional scoring)."""
import json
import unittest
from yuanhai.engine import paipan
from yuanhai.tools import r15j_audit as j, r15f_audit as f

class TestR15j(unittest.TestCase):
    def test_c1a_all_agree_c1b_one_conflict(self):
        d=j.run()
        self.assertEqual(d["评分"]["C1a"],{"吻合":5})
        self.assertEqual(d["评分"]["C1b"],{"吻合":3,"弃权":1,"冲突":1})

    def test_p037_is_the_discriminator(self):
        d=j.run()
        row=[r for r in d["端点"] if r["id"]=="R15J-01"][0]
        self.assertEqual(row["月印偏正"],"偏印")
        self.assertEqual(row["文本结果"],"吉")
        self.assertEqual(row["C1a判定"],"吻合")
        self.assertEqual(row["C1b判定"],"冲突")

    def test_p045_print_month_positive(self):
        x=f.predict(["甲寅","庚午","戊戌","壬子"])
        self.assertEqual(x["H11"]["月支本气印偏正"],"正印")

    def test_coverage_counts(self):
        d=j.run()
        self.assertEqual(d["全库覆盖"].get("偏印:月印盘"),14)
        self.assertEqual(d["全库覆盖"].get("正印:月印盘"),14)

if __name__=="__main__":
    unittest.main()
