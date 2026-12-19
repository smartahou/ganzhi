# -*- coding: utf-8 -*-
"""R13i: check the combined public experimental endpoint, not text leakage."""
import json, unittest
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base, r13h_audit as h
from yuanhai.tools.r9_external_strength import calendar_consistent

class TestR13i(unittest.TestCase):
    def test_stage_integration(self):
        seen=set()
        scores={m:Counter() for m in h.WORLDS}
        splits={s:{m:Counter() for m in h.WORLDS} for s in ("开发","准留出")}
        for _,path in base.SOURCES:
            for case in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
                p=case["pillars"]
                if not all(p) or tuple(p) in seen or path==base.q.PATH and not calendar_consistent(p):
                    continue
                seen.add(tuple(p))
                g,w,u,cap=h.snapshot(p)
                for m in h.WORLDS:
                    d=exp.goal_integrity(g,w[m],u[m],g,w[m])
                    sel=exp.reselect_purpose(u[m],g,u[m],cap[m])
                    v=exp.integrate_goal(u[m],cap[m],d,sel)
                    rec={v["阶段功能结论"]:1,"目标有断":bool(v["目标试选"]),"全局成破有断":v["全局成破"]!="欠定"}
                    scores[m].update(rec)
                    splits["准留出" if path=="holdout/r5/manifest.json" else "开发"][m].update(rec)
        self.assertEqual(len(seen),89)
        cases=[
            ("戊子 丁巳 甲辰 丙寅","戊午",None),
            ("戊子 丁巳 甲辰 丙寅","壬戌",None),
            ("己卯 丁卯 丙辰 壬辰","癸亥","庚申"),
            ("丁亥 戊申 壬申 丙午","丁巳",None)]
        rows=[]
        for p,dy,yr in cases:
            row=exp.build_experiment(p.split(),dy,yr)["阶段"][-1]["阶段综合功能"]
            rows.append({"四柱":p,"岁运":[dy,yr],"模型":row})
        for m in h.WORLDS:
            self.assertEqual(rows[0]["模型"][m]["阶段功能结论"],"实验可用候选")
            self.assertEqual(rows[1]["模型"][m]["阶段功能结论"],"实验原功能受损")
            self.assertEqual(rows[2]["模型"][m]["阶段功能结论"],"实验原功能受损")
            self.assertEqual(rows[3]["模型"][m]["阶段功能结论"],"实验改取待证")
            self.assertFalse(rows[3]["模型"][m]["相对功能方向"]["喜功能"])
        print("R13I_AUDIT="+json.dumps({"样本":len(seen),"模型":scores,"分组":splits,"逐阶段":rows},ensure_ascii=False,sort_keys=True),flush=True)
