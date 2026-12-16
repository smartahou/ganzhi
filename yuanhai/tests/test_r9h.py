# -*- coding: utf-8 -*-
import itertools
import unittest
from yuanhai.engine import relative_strength as r, paipan, tuiyan


def c(a,b,why="测试假设"):
    return {"强方":a,"弱方":b,"依据":why}


class TestRelativeStrength(unittest.TestCase):
    def test_transitive_with_provenance(self):
        x=r.order(["木","火","土","金"],[c("木","火","A"),c("火","土","B")],context="同一阶段假设")
        d={tuple(p["对象"]):p for p in x["两两比较"]}
        self.assertTrue(x["一致"])
        self.assertEqual(d["木","土"]["关系"],"前者强于后者（条件）")
        self.assertEqual([p["依据"] for p in d["木","土"]["证据链"]],["A","B"])
        self.assertEqual(d["木","金"]["关系"],"不可比较")

    def test_control_cycle_not_strength(self):
        pairs=[("木","土"),("土","水"),("水","火"),("火","金"),("金","木")]
        x=r.order(list("木火土金水"),[c(a,b,"假设每一克向均为强弱次序") for a,b in pairs],context="错误假说")
        self.assertFalse(x["一致"])
        self.assertEqual(len(x["循环证据"]),5)
        self.assertTrue(all(p["关系"]=="假设冲突" for p in x["两两比较"]))

    def test_exhaustive_three_items(self):
        items=list("ABC")
        edges=list(itertools.permutations(items,2))
        ranks=list(itertools.product(range(3),repeat=3))
        for mask in itertools.product((False,True),repeat=len(edges)):
            selected=[p for p,use in zip(edges,mask) if use]
            models=[dict(zip(items,vals)) for vals in ranks if all(vals[items.index(a)]>vals[items.index(b)] for a,b in selected)]
            out=r.order(items,[c(a,b) for a,b in selected],context="有限抽象验证")
            self.assertEqual(out["一致"],bool(models))
            for p in out["两两比较"]:
                a,b=p["对象"]
                expected=("假设冲突" if not models else
                    "前者强于后者（条件）" if all(m[a]>m[b] for m in models) else
                    "后者强于前者（条件）" if all(m[b]>m[a] for m in models) else "不可比较")
                self.assertEqual(p["关系"],expected)

    def test_conditions_not_direction_change(self):
        x=r.control_conditions("金","木",facts=["木坚"],effective=True)
        self.assertEqual(x["规则"][0]["条件状态"],"条件匹配（假设）")
        self.assertEqual(x["规则"][0]["原文作用描述"],"金缺")
        self.assertEqual(x["结构克向"],["金","木"])
        self.assertEqual(x["实际相对强弱"],"欠定")
        y=r.control_conditions("金","木",facts=["木柔"],effective=True)
        self.assertEqual(y["规则"][-1]["缺失前提"],["金重"])
        self.assertEqual(y["规则"][-1]["条件状态"],"欠定")
        z=r.control_conditions("金","木",facts=["木柔","金重"],effective=True)
        self.assertEqual(z["规则"][-1]["条件状态"],"条件匹配（假设）")
        self.assertEqual(z["规则"][-1]["原文作用描述"],"木受伤")
        self.assertEqual(r.control_conditions("金","木",facts=["木坚"],effective=False)["规则"][0]["条件状态"],"前提不满足")

    def test_validation(self):
        with self.assertRaises(ValueError):
            r.order(["木"],[c("木","金")],context="测试")
        with self.assertRaises(ValueError):
            r.order(["木"],context="")
        with self.assertRaises(ValueError):
            r.control_conditions("金","木",facts=["木坚"],denied=["木坚"])
        with self.assertRaises(ValueError):
            r.control_conditions("木","金")

    def test_chart_and_integration(self):
        gzs=["甲午","丙寅","庚子","丙子"]
        x=r.inspect(paipan.build_chart_from_pillars(gzs))
        self.assertEqual(len(x["五行相对次序"]["两两比较"]),10)
        self.assertTrue(all(p["关系"]=="不可比较" for p in x["五行相对次序"]["两两比较"]))
        s=next(s for s in tuiyan.build_chain(gzs)["chain"] if s["step"]=="旺衰·强弱分层")
        self.assertEqual(s["finding"]["相对力量"]["五行相对次序"],x["五行相对次序"])
