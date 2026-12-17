# -*- coding: utf-8 -*-
import unittest
from yuanhai.engine import paipan,authority_scope as a,effect_paths,shishen_profile,tuiyan

def chart(p):
    return paipan.build_chart_from_pillars(p.split())
def graph(c):
    return effect_paths.analyze_paths(shishen_profile.build_profile(c)["positions"],c["day_master"]["stem"])

class TestAuthorityScope(unittest.TestCase):
    def test_month_anchor_not_outside_use(self):
        c=chart("庚申 乙酉 丙申 丙申")
        r=a.inspect(c,strength="旺")
        self.assertTrue(all(x["载体"]["position"]=="月" and x["载体"]["where"]=="hidden" for x in r["宝法月令入口"]))
        y,=r["年时透财官路线"]
        self.assertEqual(y["载体"]["stem"],"庚")
        self.assertEqual(y["条件状态"],"已给定（假设）")
        self.assertEqual(y["实际可用"],"欠定")
        self.assertEqual(a.inspect(c,strength="弱")["年时透财官路线"][0]["条件状态"],"所需条件不符（假设）")

    def test_month_controls_specific_hour_killer(self):
        c=chart("甲子 丙寅 甲辰 庚午")
        g=graph(c)
        r=a.inspect(c,g)
        k=next(x for x in r["时杀月制"] if x["时杀"]["where"]=="stem")
        self.assertTrue(k["月制边"])
        f=[{"边":k["月制边"][0]["边"],"状态":"有效","理由":"合成条件"}]
        k=next(x for x in a.inspect(c,g,strength="旺",assumptions=f)["时杀月制"] if x["时杀"]["where"]=="stem")
        self.assertEqual(k["条件裁决"],"月制干强条件匹配（假设）")
        self.assertEqual(k["实际制伏"],"欠定")

    def test_wealth_scope_changes_taboo_not_edge(self):
        c=chart("甲子 己巳 甲辰 戊辰")
        r=a.inspect(c)
        m=next(x for x in r["财星位置忌项"] if x["范围"]=="月上财")
        h=next(x for x in r["财星位置忌项"] if x["范围"]=="时上偏财")
        self.assertEqual(m["条文"],"比肩不忌")
        self.assertEqual(h["条文"],"怕逢兄弟")
        self.assertTrue({x["边"][0] for x in m["分财边"]}&{x["边"][0] for x in h["分财边"]})
        self.assertTrue(all(x["状态"]=="欠定" for x in m["分财边"]+h["分财边"]))

    def test_selected_month_reversal(self):
        c=chart("癸丑 辛酉 甲辰 丁卯")
        g=graph(c)
        x,=a.inspect(c,g)["返象时支条件"]
        self.assertEqual(x["月藏"]["stem"],"辛")
        self.assertEqual(x["条文条件"],"须先证该月藏为用")
        v,=a.inspect(c,g,month_use="有用",selected_month=x["月藏"]["id"])["返象时支条件"]
        self.assertEqual(v["条文条件"],"返象条件匹配（假设）")
        self.assertEqual(v["实际失用"],"欠定")
        with self.assertRaises(ValueError):
            a.inspect(c,g,selected_month=next(n["id"] for n in g["载体"] if n["position"]=="年"))

    def test_gong_filling_qualified_by_use(self):
        c=chart("乙丑 戊寅 甲寅 甲子")
        self.assertTrue(a.inspect(c)["拱格填实与提纲"]["填实结构"])
        self.assertEqual(a.inspect(c,month_use="有用")["拱格填实与提纲"]["条件裁决"],"提纲有用须另论（假设）")
        self.assertEqual(a.inspect(c,month_use="无用")["拱格填实与提纲"]["条件裁决"],"填实忌项仍待实际取格")

    def test_build_lu_and_wu_month_not_global_blade(self):
        c=chart("甲子 丙寅 甲辰 庚午")
        self.assertTrue(a.inspect(c)["建禄另查财官"]["月建禄"])
        c=chart("甲子 庚午 戊午 戊午")
        r=a.inspect(c)
        self.assertTrue(r["戊午月印刃"]["入口"])
        self.assertEqual(r["戊午月印刃"]["月刃读法"],"勿作刃看（限定条文）")
        self.assertEqual(r["戊午月印刃"]["实际取印"],"欠定")
        self.assertTrue(any(n["stem"]=="己" for n in [x["载体"] for x in r["宝法月令入口"]]))

    def test_fallback_literal_absence(self):
        r=a.inspect(chart("甲子 丁卯 甲子 甲子"))["无财官次看印"]
        self.assertTrue(r["全藏无财官"])
        self.assertTrue(r["印载体"])
        self.assertEqual(r["实际取印"],"欠定")

    def test_frozen_library(self):
        import json
        from yuanhai.tools import r12i_authority_audit
        r=r12i_authority_audit.run()
        print("R12I_AUTHORITY",json.dumps({k:v for k,v in r.items() if k!="逐盘"},ensure_ascii=False))
        self.assertEqual(r["盘数"],89)
        self.assertGreater(r["结构命中盘"]["年时透财官"],0)
        self.assertGreater(r["结构命中盘"]["月制时杀边"],0)
        self.assertEqual(r["实际取格数"],0)
        self.assertEqual(r["实际用神数"],0)

    def test_month_damage_tracks_same_attacker(self):
        c=chart("甲子 丙子 甲辰 戊辰")
        g=graph(c)
        rows=a.protect_month(g)["逐月神"]
        row=next(r for r in rows if r["坏月神边"]["源"]["position"]=="时" and r["坏月神边"]["源"]["where"]=="stem")
        attacker=row["坏月神边"]["源"]["id"]
        self.assertTrue(row["制其坏神候选"])
        self.assertTrue(row["益其坏神候选"])
        self.assertTrue(all(x["目标"]["id"]==attacker for x in row["制其坏神候选"]+row["益其坏神候选"]))
        self.assertTrue(all(r["月神"]["position"]=="月" for r in rows))
        self.assertEqual(row["条文取向"],"待证所选月神及伤害")

    def test_conditioned_month_guard_does_not_restore_automatically(self):
        c=chart("甲子 丙子 甲辰 戊辰")
        g=graph(c)
        row=next(r for r in a.protect_month(g)["逐月神"] if r["制益并见"])
        facts=[{"边":v["边"],"状态":"有效","理由":"合成条件"} for v in
               [row["坏月神边"],row["制其坏神候选"][0],row["益其坏神候选"][0]]]
        r=next(x for x in a.protect_month(g,selected_month=row["月神"]["id"],assumptions=facts)["逐月神"]
               if x["坏月神边"]["边"]==row["坏月神边"]["边"])
        self.assertEqual(r["条文取向"],"宜制坏神、不宜益坏神（条件读法）")
        self.assertTrue(r["有效制益并见"])
        self.assertEqual(r["实际恢复"],"欠定")
        self.assertEqual(r["坏月神边"]["状态"],"有效")
        with self.assertRaises(ValueError):
            a.protect_month(g,selected_month=next(n["id"] for n in g["载体"] if n["position"]=="年"))

    def test_chain_integration(self):
        r=next(x["finding"] for x in tuiyan.build_chain("甲子 丙寅 甲辰 庚午".split())["chain"] if x["step"]=="取格候选")
        self.assertTrue(r["柱位取格取用权限"]["时杀月制"])

if __name__=="__main__":
    unittest.main()
