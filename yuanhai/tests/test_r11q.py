# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.engine import paipan,shishen_profile,phase_effects,use_roles as r
from yuanhai.tools import r11q_use_semantics as audit

def graph(p):
    c=paipan.build_chart_from_pillars(p.split())
    return phase_effects.phase_graph(c,shishen_profile.build_profile(c))

class TestR11q(unittest.TestCase):
    def test_selected_food_exact_guard(self):
        g=graph("甲戌 丙寅 甲戌 壬申")
        rows=r.inspect(g)["逐载体"]
        food=next(x for x in rows if x["载体"]["position"]=="月" and x["载体"]["where"]=="stem")
        self.assertEqual(food["所检伤害"],"偏印夺食")
        e=food["逐边"][0]["边"]
        out=r.inspect(g,selected_use=food["载体"]["id"],assumptions=[{"边":e,"状态":"有效","理由":"明确反事实"}])
        selected=next(x for x in out["逐载体"] if x["是否指定为用"])
        self.assertEqual(selected["护用结论"],"须处理所检伤害（条件裁决）")
        self.assertTrue(all(x["护用结论"]=="未选用，不裁护用" for x in out["逐载体"] if not x["是否指定为用"]))
        self.assertEqual(out["实际用神"],"欠定")

    def test_officer_and_empty_guard(self):
        g=graph("戊申 辛酉 甲寅 丁卯")
        o=next(x for x in r.inspect(g)["逐载体"] if x["载体"]["position"]=="月" and x["载体"]["where"]=="stem")
        self.assertEqual(o["所检伤害"],"伤官伤官星")
        self.assertTrue(o["逐边"])
        assumptions=[{"边":e["边"],"状态":"失效","理由":"明确反事实"} for e in o["逐边"]]
        x=next(v for v in r.inspect(g,selected_use=o["载体"]["id"],assumptions=assumptions)["逐载体"] if v["是否指定为用"])
        self.assertEqual(x["护用结论"],"所检伤害未成立（条件范围）")
        self.assertEqual(x["实际可用"],"欠定")
        g=graph("辛丑 丁酉 丁巳 丁未")
        x=next(v for v in r.inspect(g)["逐载体"] if v["局部证据"]=="无所检结构伤害边")
        self.assertEqual(x["护用结论"],"未选用，不裁护用")

    def test_population(self):
        x=audit.run()
        self.assertEqual(len(x["文本"]),11)
        self.assertEqual(sum(r["明确阶段取用"] for r in x["文本"]),1)
        self.assertEqual(x["全局覆盖"]["样本"],39)
        c=x["载体统计"]
        self.assertEqual(c["载体"],c["无所检结构伤害边"]+c["有结构边但效力欠定"])
        print("R11Q_USE "+json.dumps({k:v for k,v in x.items() if k!="文本"},ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
