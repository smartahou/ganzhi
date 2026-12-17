# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.engine import paipan, efficacy_limits as lim
from yuanhai.tools import r12b_text_effect_audit as old,r12n_negative_audit as audit
from pathlib import Path

def fixture(p):
    p=p.split()
    return paipan.build_chart_from_pillars(p),old.graph(p)

class TestEfficacyLimits(unittest.TestCase):
    def test_all_source_locations(self):
        raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
        anchors={4607:"不能鎔金",4609:"岂能剋木",4653:"安制坚刚之木",4655:"难隄泛滥之波",
                 4675:"不能胜木",4651:"火不能生",4649:"金无所赖",4659:"滋流之本"}
        for rule in lim.RULES:
            self.assertIn(anchors[rule[-1]],raw[rule[-1]-1])

    def test_insufficient_control_is_not_inactive(self):
        c,g=fixture("甲子 丙子 戊辰 壬子")
        r=next(x for x in lim.inspect(c,g) if x["规则"]=="N04")
        result=lim.compare(c,g,r["边"],facts=r["前提"],enabled=["N04"])
        self.assertEqual(result["条件充分性"],"不足")
        self.assertEqual(result["条件有效性"],"欠定")
        self.assertEqual(len(result["相容状态"]),2)
        result=lim.compare(c,g,r["边"],facts=r["前提"],enabled=["N04"],effect=True)
        self.assertEqual(result["条件有效性"],"有效")
        self.assertEqual(result["条件充分性"],"不足")
        self.assertFalse(result["条件互斥"])

    def test_complete_block_needs_explicit_reading(self):
        c,g=fixture("庚申 己卯 甲寅 丙寅")
        r=next(x for x in lim.inspect(c,g) if x["规则"]=="N01")
        self.assertEqual(lim.compare(c,g,r["边"],facts=r["前提"])["条件有效性"],"欠定")
        self.assertEqual(lim.compare(c,g,r["边"],enabled=["N01"])["条件有效性"],"欠定")
        result=lim.compare(c,g,r["边"],facts=r["前提"],enabled=["N01"])
        self.assertEqual(result["条件有效性"],"失效")
        self.assertTrue(lim.compare(c,g,r["边"],facts=r["前提"],enabled=["N01"],effect=True)["条件互斥"])

    def test_not_enough_is_not_bad_or_good(self):
        c,g=fixture("甲子 丙子 戊辰 壬子")
        r=next(x for x in lim.inspect(c,g) if x["规则"]=="N04")
        v=lim.compare(c,g,r["边"],adequacy=True)
        self.assertEqual(v["条件有效性"],"有效")
        self.assertEqual(v["实际状态"],"欠定")
        self.assertTrue(lim.compare(c,g,r["边"],adequacy=True,effect=False)["条件互斥"])

    def test_season_not_quality(self):
        c,g=fixture("甲子 丙子 戊辰 壬子")
        r=next(x for x in lim.inspect(c,g) if x["规则"]=="N04")
        self.assertEqual(lim.compare(c,g,r["边"],enabled=["N04"])["条件充分性"],"欠定")
        c2,g2=fixture("甲子 庚午 戊辰 壬子")
        self.assertFalse(any(x["规则"]=="N04" for x in lim.inspect(c2,g2)))

    def test_scope_and_denial(self):
        c,g=fixture("甲子 丙子 戊辰 壬子")
        r=next(x for x in lim.inspect(c,g) if x["规则"]=="N04")
        self.assertEqual(lim.compare(c,g,r["边"],denied=["源湿土"],enabled=["N04"])["条件充分性"],"欠定")
        with self.assertRaises(ValueError):
            lim.compare(c,g,r["边"],facts=["源湿土"],denied=["源湿土"])
        with self.assertRaises(ValueError):
            lim.compare(c,g,r["边"],enabled=["N99"])

    def test_negative_source_audit(self):
        r=audit.run()
        print("R12N_TEXT",json.dumps({k:v for k,v in r.items() if k!="逐例"},ensure_ascii=False))
        self.assertEqual(r["记录"],6)
        self.assertEqual(r["明确阶段集合正例"],3)
        self.assertEqual(r["可确认完整失效标签"],0)
        self.assertEqual(r["模型正例命中"]["结构全有效"],3)
        self.assertTrue(next(x for x in r["逐例"] if x["ID"]=="N-A02")["全藏财载体"])

    def test_negative_projection_sensitivity(self):
        r=audit.sensitivity()
        print("R12N_SENSITIVITY",json.dumps({k:v for k,v in r.items() if k!="逐例"},ensure_ascii=False))
        self.assertEqual(r["强读投影数"],3)
        self.assertEqual(r["模型冲突"]["结构全有效"],3)
        self.assertTrue(all(x["类别"]=="假设全部指定边失效（非严格标签）" for x in r["逐例"]))

    def test_frozen_library_coverage(self):
        r=audit.library()
        print("R12N_LIBRARY",json.dumps(r,ensure_ascii=False))
        self.assertEqual(r["盘数"],89)
        self.assertGreater(r["命中盘"],0)
        self.assertEqual(r["规则实例"],sum(r["分规则实例"].values()))
        self.assertEqual(set(r["分规则实例"]),{r[0] for r in lim.RULES})

    def test_production_integration(self):
        from yuanhai.engine import tuiyan
        p="甲子 丙子 戊辰 壬子".split()
        steps=tuiyan.build_chain(p)["chain"]
        r=next(x["finding"]["五行效力与充分性"] for x in steps if "五行效力与充分性" in x["finding"])
        self.assertEqual(r["已启用"],[])
        self.assertEqual(r["实际状态"],"欠定")

if __name__=="__main__":
    unittest.main()
