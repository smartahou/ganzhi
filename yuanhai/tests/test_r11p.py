# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.engine import paipan,month_family as m
from yuanhai.tools import r11p_month_family_audit as audit

def c(p):
    return paipan.build_chart_from_pillars(p.split())

class TestR11p(unittest.TestCase):
    def test_month_cross_reading(self):
        r=m.inspect(c("辛丑 丁酉 丁巳 丁未"))
        self.assertEqual(r["跨已列读法唯一类别"],"财")
        self.assertEqual(r["月藏类别"],["财"])
        self.assertEqual({g for x in r["逐读法"] for g in x["干"]},{"庚","辛"})
        r=m.inspect(c("己未 丁卯 戊申 癸亥"))
        self.assertEqual(r["月藏类别"],["官"])
        self.assertEqual(r["已列类别并集"],["官","杀"])
        self.assertIsNone(r["跨已列读法唯一类别"])
        self.assertEqual(r["实际司令"],"欠定")
        r=m.inspect(c("甲子 丁卯 己丑 乙亥"))
        self.assertEqual(r["月藏类别"],["杀"])
        self.assertEqual(r["已列类别并集"],["官","杀"])

    def test_fixed_a_name_only(self):
        r=m.inspect(c("壬申 壬子 戊午 乙卯"))
        self.assertEqual(r["跨已列读法唯一类别"],"财")
        x=next(x for x in r["逐读法"] if x["读法"]=="A命名（无分日）")
        self.assertEqual(x["干"],["壬","癸"])
        self.assertNotIn("时点候选",x)
        r=m.inspect(c("戊戌 庚申 癸酉 庚申"))
        self.assertIsNone(r["跨已列读法唯一类别"])
        self.assertTrue(r["未编完整分日表"])

    def test_officer_countercondition(self):
        r=m.officer_purity(c("辛酉 丁酉 甲子 壬申"))
        self.assertEqual(r["时杀条件"],"字面命中：难以正官言之")
        self.assertTrue(any(x["柱"]=="时" and x["干"]=="庚" and x["位"]=="本气" for x in r["年时偏官"]))
        self.assertEqual(r["实际取格"],"欠定")
        r=m.officer_purity(c("辛酉 丁酉 甲子 甲子"))
        self.assertEqual(r["时杀条件"],"未见此项时杀")
        self.assertEqual(r["实际取格"],"欠定")

    def test_frozen_text_comparison(self):
        r=audit.run()
        self.assertEqual(len(r["11盘"]),11)
        self.assertEqual(r["跨已列唯一"],8)
        self.assertEqual(r["显式卯印文本"],1)
        self.assertEqual(r["固定A命名财干"],2)
        rows={x["id"]:x for x in r["11盘"]}
        self.assertFalse(rows["C-YH-006"]["命名干在月藏"])
        self.assertTrue(rows["C-YH-007"]["命名干在月藏"])
        self.assertEqual(rows["C-YH-014"]["月藏唯一"],"财")
        self.assertEqual(rows["C-YH-014"]["文本"]["类别"],"官")
        self.assertEqual(r["生产全局覆盖"]["样本"],39)
        print("R11P_MONTH "+json.dumps(r,ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
