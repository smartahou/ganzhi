# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.tools import r11v_pattern_audit as a
from yuanhai.engine import paipan,special_priority,tuiyan

class TestR11v(unittest.TestCase):
    def test_positive_exception_and_exclusion(self):
        r=a.run()
        self.assertEqual(r["新增"],7)
        self.assertEqual(r["二值对照"],9)
        self.assertEqual(r["全局覆盖"]["样本"],60)
        self.assertEqual(r["龙背探索"]["仅正官全藏试读"],{"吻合":3,"样本":3})
        self.assertEqual(r["龙背探索"]["官杀全藏试读"],{"吻合":1,"样本":3})
        x={v["id"]:v for v in r["逐例"]}
        self.assertFalse(x["R11V-04"]["旧入口命中"])
        self.assertTrue(x["R11V-04"]["新入口命中"])
        self.assertEqual(x["R11V-02"]["逐读法"]["官杀全藏"],"该读法排除")
        self.assertEqual(x["R11V-02"]["逐读法"]["正官全藏"],"所检未见忌项")
        self.assertEqual(x["R11V-03"]["逐读法"]["官杀全藏试读"],"该读法排除")
        self.assertEqual(x["R11V-07"]["逐读法"]["A年月明文忌项"],"该读法排除")
        self.assertEqual(x["R11U-12"]["逐读法"]["原局正官（含藏）"],"该读法排除")
        self.assertEqual(x["R11U-12"]["逐读法"]["月内正官（含藏）"],"所检未见忌项")
        print("R11V_PATTERNS "+json.dumps(r,ensure_ascii=False))
    def test_month_officer_scope(self):
        # 乙日申月子时，month contains 庚官. No factual birth claim.
        c=paipan.build_chart_from_pillars(["甲子","壬申","乙丑","丙子"])
        r=special_priority.inspect(c)
        v=next(x for x in r["逐读法"] if x["读法"]=="月内正官（含藏）")
        self.assertEqual(v["字面裁决"],"该读法排除")
        self.assertEqual(v["实际成破"],"欠定")
        s=next(x["finding"] for x in tuiyan.build_chain(["甲子","壬申","乙丑","丙子"])["chain"] if x["step"]=="取格候选")
        self.assertIn("特格排除读法",s)
        self.assertEqual(s["特格排除读法"]["实际唯一格"],"欠定")
if __name__=="__main__":
    unittest.main()
