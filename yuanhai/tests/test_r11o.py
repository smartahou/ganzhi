# -*- coding: utf-8 -*-
"""R11o: literal clause adjudication independently of global efficacy."""
import unittest,json
from pathlib import Path
from yuanhai.engine import paipan,textual_patterns as t,tege,tuiyan
from yuanhai.tools import r11e_autonomy_audit as a

def chart(p):
    return paipan.build_chart_from_pillars(p.split())
def rows(p,name):
    return [r for r in t.inspect(chart(p))["逐条裁决"] if r["格"]==name]

class TestR11o(unittest.TestCase):
    def test_helv_entry_and_exclusion(self):
        self.assertEqual(rows("戊申 庚申 戊申 庚申","合禄格")[0]["字面裁决"],"所列字面条件通过")
        self.assertEqual(rows("甲午 丁卯 戊申 庚申","合禄格")[0]["字面裁决"],"入口字面有忌")
        self.assertEqual(rows("戊申 庚申 戊申 辛酉","合禄格")[0]["字面裁决"],"入口不符")

    def test_well_rail_opposite_readings(self):
        # Structural fixtures only; not observed births.
        r=rows("壬申 庚子 庚辰 甲申","井栏叉格")
        self.assertEqual([x["字面裁决"] for x in r],["入口字面有忌","所列字面条件通过"])
        r=rows("丙辰 庚子 庚辰 甲申","井栏叉格")
        self.assertEqual([x["字面裁决"] for x in r],["所列字面条件通过","入口字面有忌"])
        self.assertTrue(all(x["实际成格"]=="欠定" for x in r))
    
    def test_dragon_legacy_missing_taboo(self):
        c=chart("丁卯 甲辰 壬辰 庚子")
        old=next(x for x in tege.detect(c) if x["格"]=="壬骑龙背格")
        self.assertTrue(old["成立"])
        r=[x for x in t.inspect(c)["逐条裁决"] if x["格"]=="壬骑龙背格"]
        self.assertEqual(r[0]["字面裁决"],"所列字面条件通过")
        self.assertEqual(r[1]["字面忌项"],["年丁"])
        self.assertEqual(r[1]["字面裁决"],"入口字面有忌")

    def test_visible_hidden_distinct_and_mouse(self):
        r=rows("辛丑 乙未 乙卯 丙子","六乙鼠贵格")
        self.assertEqual(r[0]["字面裁决"],"所列字面条件通过")
        self.assertEqual(r[1]["字面裁决"],"入口解释待辨")
        r=rows("戊戌 庚申 癸酉 庚申","印綬格")
        self.assertEqual(r[0]["字面裁决"],"所列字面条件通过")
        self.assertEqual(r[1]["字面裁决"],"入口字面有忌")
    
    def test_closed_month_family(self):
        from yuanhai.engine import bao_selection, shishen_profile
        def m(p):
            c=chart(p)
            return bao_selection.inspect(c["pillars"][1],shishen_profile.build_profile(c)["positions"])["月藏类别裁决"]
        self.assertEqual(m("辛丑 丁酉 丁巳 丁未")["唯一类别"],"财")
        self.assertEqual(m("庚申 乙酉 丙申 丙申")["唯一类别"],"财")
        self.assertEqual(m("丙子 辛卯 丙子 辛卯")["唯一类别"],"印")
        self.assertEqual(m("庚申 乙酉 辛酉 戊子")["状态"],"月藏无六格类别")
        self.assertIsNone(m("戊戌 庚申 癸酉 庚申")["唯一类别"])
        self.assertEqual(m("辛丑 丁酉 丁巳 丁未")["实际取格"],"欠定")

    def test_literal_entry_coverage(self):
        raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8").splitlines()
        for line,quote in ((1403,"庚申时逢戊日"),(1405,"无天财"),(1407,"没官星"),(1409,"叠逢辰位"),
                           (1411,"独遇子时"),(1413,"忌壬癸巳午"),(1417,"岁月怕戊己"),(1419,"畏庚辛申酉丑午"),
                           (1427,"嫌午未位"),(2285,"忌丙丁"),(2460,"逢丁破"),(4339,"見戌無情")):
            self.assertIn(quote,raw[line-1])
        result=a.run(a.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),))
        totals={k:0 for k in ("入口命中","读法竞争","有明确字面通过","有字面忌项","所列读法一致通过")}
        counts={}
        monthly={}
        family={}
        for case in result["命例"]:
            step=next(x["finding"] for x in tuiyan.build_chain(case["四柱"])["chain"] if x["step"]=="取格候选")
            m=step["宝法后查"]["月藏类别裁决"]
            monthly[m["状态"]]=monthly.get(m["状态"],0)+1
            if m["唯一类别"]:
                family[m["唯一类别"]]=family.get(m["唯一类别"],0)+1
            data=step["原典格名入口裁决"]
            self.assertEqual(len(data["逐条裁决"]),19)
            self.assertEqual(len(data["格名入口汇总"]),9)
            self.assertEqual(data["实际唯一格"],"欠定")
            for k in totals:
                totals[k]+=any(r[k] for r in data["格名入口汇总"])
            for r in data["格名入口汇总"]:
                if r["入口命中"]:
                    counts[r["格"]]=counts.get(r["格"],0)+1
        print("R11O_ENTRIES "+json.dumps({"按盘计":totals,"格名命中":counts,"月藏分类":monthly,"唯一类别分布":family,"正式全局覆盖":result["总体"]},ensure_ascii=False))
        self.assertEqual(result["总体"]["样本"],39)
        self.assertGreater(totals["有明确字面通过"],0)

if __name__=="__main__":
    unittest.main()
