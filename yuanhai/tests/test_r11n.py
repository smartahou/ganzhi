# -*- coding: utf-8 -*-
"""R11n: quality predicates and conflicted group candidate retention."""
import unittest,json
from pathlib import Path
from yuanhai.engine import paipan,shishen_profile,phase_effects,quality_conditions as q,tuiyan,effect_counterfactual as cf
from yuanhai.tools import r11e_autonomy_audit as autonomy

def fixture(p):
    c=paipan.build_chart_from_pillars(p.split())
    return c,phase_effects.phase_graph(c,shishen_profile.build_profile(c))

class TestR11n(unittest.TestCase):
    def test_qualitative_block_is_conditional_and_local(self):
        c,g=fixture("癸酉 乙卯 丁酉 庚子")
        ns={n["id"]:n for n in g["载体"]}
        rows=q.inspect(c,g)
        e=next(r["边"] for r in rows if r["规则"]=="Q01" and ns[r["边"][0]]["where"]=="stem" and ns[r["边"][1]]["十神"]=="日主")
        self.assertEqual(q.compare(c,g,e,facts=["源湿木"],strong_read=True)["条件结论"],"欠定")
        self.assertEqual(q.compare(c,g,e,facts=["源湿木","木多"])["条件结论"],"欠定")
        result=q.compare(c,g,e,facts=["源湿木","木多"],strong_read=True)
        self.assertEqual(result["条件结论"],"条件推得失效")
        self.assertEqual(result["新增假设"][0]["边"],e)
        ev=cf.evaluate(g,result["新增假设"])
        self.assertEqual(sum(x["条件状态"]=="失效" for x in ev["日主直接关系"]),1)
        self.assertTrue(any(x["关系"]=="印生身" and x["条件状态"]=="欠定" for x in ev["日主直接关系"]))
        self.assertEqual(q.compare(c,g,e,facts=["木多"],denied=["源湿木"],strong_read=True)["条件结论"],"欠定")
        self.assertEqual(q.compare(c,g,e,facts=["源湿木","木多"],strong_read=True,
            assumptions=[{"边":e,"状态":"有效","理由":"反事实"}])["条件结论"],"假设冲突")

    def test_stem_and_text_scope(self):
        c,g=fixture("丙子 辛卯 丙子 辛卯")
        ns={n["id"]:n for n in g["载体"]}
        rows=q.inspect(c,g)
        self.assertFalse(any(r["规则"]=="Q01" for r in rows if ns[r["边"][1]]["十神"]=="日主"))
        e=next(r["边"] for r in rows if r["规则"]=="Q03")
        self.assertEqual(q.compare(c,g,e,facts=["源湿木","目标无焰火"],strong_read=True)["条件结论"],"欠定")
        self.assertEqual(q.compare(c,g,e,facts=["源湿木","目标无焰火","多官杀","全局无有效根"],strong_read=True)["条件结论"],"条件推得失效")
        c,g=fixture("癸酉 乙卯 丁酉 丙午")
        self.assertFalse(any(r["规则"]=="Q03" for r in q.inspect(c,g)))

    def test_thermal_suggestion_conflict(self):
        c,g=fixture("丙午 甲午 庚午 戊寅")
        r=q.remedy_compare(c,facts=["火炎","无水","支火炎炎"])
        self.assertEqual(r["同五行建议冲突"],["水"])
        self.assertEqual(r["实际用神"],"欠定")
        self.assertEqual(q.remedy_compare(c,facts=["火炎","无水"])["同五行建议冲突"],[])
        c,g=fixture("辛亥 庚子 甲申 乙丑")
        r=q.remedy_compare(c)
        winter=next(x for x in r["原文条件"] if x["规则"]=="R03")
        self.assertEqual(winter["状态"],"欠定")
        self.assertEqual(next(x for x in q.remedy_compare(c,facts=["水冷","金寒"])["原文条件"] if x["规则"]=="R03")["状态"],"满足（假设）")

    def test_c006_candidate_no_longer_dropped(self):
        s={x["step"]:x["finding"] for x in tuiyan.build_chain(["辛丑","丁酉","丁巳","丁未"])["chain"]}
        g=next(x for x in s["取格候选"]["格候选集"] if "巳酉丑" in x["格候选"] and x["源"]=="三合/三会")
        self.assertFalse(g["旧无冲口径"])
        self.assertEqual(g["实际成格"],"欠定")
        self.assertEqual(s["取格候选"]["实际成破"],"欠定")
        self.assertIn("五行性质阻断候选",s["病药·救应"])

    def test_source_anchors_and_population(self):
        raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8").splitlines()
        for line,anchor in ((222,"纵多湿木不能生"),(687,"湿木不生无燄火"),(4651,"木浮水泛，火不能生"),
                            (1938,"水冷金寒"),(1940,"运行水乡亦是美"),(4510,"见水为嫌"),(452,"巳酉丑金局")):
            self.assertIn(anchor,raw[line-1])
        a=autonomy.run(autonomy.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),))
        counts={r[0]:0 for r in q.RULES}
        groups=0
        for row in a["命例"]:
            c,g=fixture(" ".join(row["四柱"]))
            for rid in {r["规则"] for r in q.inspect(c,g)}:
                counts[rid]+=1
            s=next(x["finding"] for x in tuiyan.build_chain(row["四柱"])["chain"] if x["step"]=="取格候选")
            if any(x.get("旧无冲口径") is False for x in s["格候选集"]):
                groups+=1
        print("R11N_QUALITY "+json.dumps({"性质规则结构覆盖":counts,"恢复有冲会局候选盘数":groups,"生产自主覆盖":a["总体"]},ensure_ascii=False))
        self.assertEqual(a["总体"]["样本"],39)
        self.assertGreaterEqual(groups,1)

if __name__=="__main__":
    unittest.main()
