# -*- coding: utf-8 -*-
"""R10p: run all unique complete registered natal charts without labels as input."""
import json
import unittest
from pathlib import Path
from yuanhai.engine import tuiyan, paipan, shishen_profile, phase_effects, action_scope

DB=Path(__file__).resolve().parents[1]/"kb/cases/cases.json"

def steps(p, **kwargs):
    return {s["step"]:s["finding"] for s in tuiyan.build_chain(p,**kwargs)["chain"]}

def graph(p,dayun=None,year=None):
    c=paipan.build_chart_from_pillars(p)
    return c,phase_effects.phase_graph(c,shishen_profile.build_profile(c),dayun,year)

def has(g,rel,src=None,dst=None):
    ns={n["id"]:n for n in g["载体"]}
    return any(e["关系"]==rel and (src is None or all(ns[e["源"]].get(k)==v for k,v in src.items()))
               and (dst is None or all(ns[e["目标"]].get(k)==v for k,v in dst.items()))
               for e in g["潜在关系"])

class TestR10p(unittest.TestCase):
    def test_registered_natal_batch(self):
        records=json.loads(DB.read_text(encoding="utf-8"))["cases"]
        seen=set()
        rows=[]
        for case in records:
            p=case["pillars"]
            if not all(p) or tuple(p) in seen:
                continue
            seen.add(tuple(p))
            with self.subTest(case=case["id"]):
                s=steps(p)
                strength=s["旺衰·强弱分层"]["旺衰证据"]["综合旺衰"]
                use=s["用神·去留"]["取用方案比较"]
                g=s["病药·救应"]["作用路径"]
                row={"id":case["id"],"strength":strength,"use":use["实际用神"],
                     "edges":len(g["潜在关系"]),
                     "passed_routes":sum(x["满足路线数"] for x in use["六格路线汇总"].values()),
                     "rescue_pass":sum(x["局部条件"]=="局部护印条件满足（假设）"
                                       for x in use["比劫护印"]["路径"])}
                rows.append(row)
                self.assertEqual(strength,"欠定")
                self.assertEqual(use["实际用神"],"欠定")
                self.assertEqual(row["passed_routes"],0)
                self.assertEqual(row["rescue_pass"],0)
        self.assertEqual(len(rows),19)
        print("R10P_NATAL "+json.dumps(rows,ensure_ascii=False))

    def test_textual_witnesses(self):
        records={c["id"][-3:]:c["pillars"] for c in json.loads(DB.read_text(encoding="utf-8"))["cases"]}
        rows=[]
        def check(cid,label,result,expected=True):
            rows.append({"case":cid,"claim":label,"found":bool(result),"expected":expected})
            self.assertEqual(bool(result),expected,label)
        c,g=graph(records["007"])
        check("007","财生鬼",has(g,"财生杀"))
        c,g=graph(records["008"])
        check("008","戊官生庚印",has(g,"官生印",{"stem":"戊","position":"年"},{"stem":"庚"}))
        c,g=graph(records["009"])
        check("009","丙合辛",has(g,"合杀",{"stem":"丙","position":"时"},{"stem":"辛","position":"年"}))
        c,g=graph(records["010"])
        check("010","有结构制杀边但原文无制伏",has(g,"食伤制杀",{"stem":"癸"},{"stem":"丙"}))
        c,g=graph(records["011"])
        scope=action_scope.inspect(c,g)
        check("011","藏癸合戊特例",any(x["范围"]=="壬日坐子藏癸合戊特例" for x in scope["合的权限候选"]))
        c,g=graph(records["013"])
        check("013","时壬夺月丙食",has(g,"偏印夺食",{"stem":"壬","position":"时"},{"stem":"丙","position":"月"}))
        c,g=graph(records["014"])
        check("014","官制日刃专用边缺失",has(g,"官制刃"),False)
        c,g=graph(records["017"],"辛卯","壬辰")
        check("017","流年壬财克午丁印",has(g,"财克印",{"stem":"壬","position":"流年"},{"stem":"丁","where":"hidden"}))
        check("017","同一流年壬财生甲杀",has(g,"财生杀",{"stem":"壬","position":"流年"},{"stem":"甲"}))
        c,g=graph(records["018"])
        check("018","癸财克丁印",has(g,"财克印",{"stem":"癸"},{"stem":"丁","position":"时"}))
        check("018","癸财生甲杀",has(g,"财生杀",{"stem":"癸"},{"stem":"甲","position":"月"}))
        c,g=graph(records["024"],"壬戌")
        check("024","运壬夺时丙食",has(g,"偏印夺食",{"stem":"壬","position":"大运"},{"stem":"丙","position":"时"}))
        check("024","时丙生戊财",has(g,"食神生财",{"stem":"丙","position":"时"},{"stem":"戊"}))
        print("R10P_WITNESSES "+json.dumps(rows,ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
