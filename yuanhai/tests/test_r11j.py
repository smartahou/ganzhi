# -*- coding: utf-8 -*-
"""R11j: direction disagreement, exact phase identity, monotonic hypothesis."""
import json
import unittest
from yuanhai.engine import body_phase_direction as d, tuiyan
from yuanhai.tools import r11j_phase_direction_audit as audit

def c(i,kind,delta):
    return {"贡献":i,"性质":kind,"幅度变化":delta,"依据":"明确的合成比较假设"}

class TestR11j(unittest.TestCase):
    def test_exact_phase_layer_conflict(self):
        r=d.inspect("戊","壬辰")
        self.assertEqual(r["透干方向"],"耗泄制")
        self.assertEqual(r["支本气方向"],"扶")
        self.assertEqual(r["干支本气方向"],"混合")
        self.assertEqual(r["全藏方向"],"混合")
        self.assertEqual(r["实际变化"],"欠定")
        r=d.inspect("甲","癸亥")
        self.assertEqual({r[k] for k in audit.VIEWS},{"扶"})
        self.assertEqual({v["十神"] for v in r["逐载体"]},{"正印","偏印","比肩"})
        with self.assertRaises(ValueError):
            d.inspect("甲","甲丑")

    def test_conditional_comparative_direction(self):
        up=[c("印生身","扶","增加"),c("杀攻身","耗泄制","减少")]
        self.assertEqual(d.conditional_direction(up)["条件方向"],"欠定")
        self.assertEqual(d.conditional_direction(up,other_contributions_fixed=True)["条件方向"],"趋强（条件模型）")
        down=[c("比劫助身","扶","减少"),c("杀攻身","耗泄制","增加")]
        self.assertEqual(d.conditional_direction(down,other_contributions_fixed=True)["条件方向"],"趋弱（条件模型）")
        mix=[c("印生身","扶","增加"),c("杀攻身","耗泄制","增加")]
        self.assertEqual(d.conditional_direction(mix,other_contributions_fixed=True)["条件方向"],"欠定")
        unknown=[c("印生身","扶","增加"),c("杀攻身","耗泄制","欠定")]
        self.assertEqual(d.conditional_direction(unknown,other_contributions_fixed=True)["条件方向"],"欠定")
        self.assertEqual(d.conditional_direction([c("印生身","扶","不变")],other_contributions_fixed=True)["条件方向"],"同向量不变（条件模型）")
        with self.assertRaises(ValueError):
            d.conditional_direction([up[0],up[0]],other_contributions_fixed=True)
        self.assertEqual(d.conditional_direction(up,other_contributions_fixed=True)["实际变化"],"欠定")

    def test_named_phase_comparison(self):
        r=d.compare("甲","壬戌","癸亥")
        self.assertEqual(r["分口径"]["支本气方向"]["方向转向"],"转扶")
        self.assertEqual(r["分口径"]["透干方向"]["方向转向"],"无单向转向证据")
        self.assertEqual(r["前"]["全藏方向"],"混合")
        self.assertEqual(r["后"]["全藏方向"],"扶")
        self.assertEqual(r["实际强弱变化"],"欠定")

    def test_production_layers_not_sequence(self):
        out=tuiyan.build_chain(["辛酉","甲午","戊午","甲寅"],dayun_ganzhi="辛卯",liunian_ganzhi="壬辰")
        s=next(x["finding"] for x in out["chain"] if x["step"]=="岁运引动")
        r=s["岁运对身方向"]
        self.assertEqual(set(r),{"大运","流年"})
        self.assertEqual(r["大运"]["干支"],"辛卯")
        self.assertEqual(r["流年"]["干支"],"壬辰")
        self.assertEqual(r["流年"]["全藏方向"],"混合")
        self.assertEqual(r["流年"]["实际变化"],"欠定")

    def test_text_and_finite_direction_cases(self):
        r=audit.run()
        self.assertEqual([x["候选运柱数"] for x in r["原文五段"]],[15,15,1,1,1])
        self.assertEqual(r["生产自主覆盖"]["样本"],39)
        for row in r["原文五段"]:
            for x in row["分口径"].values():
                self.assertEqual(sum(x.values()),row["候选运柱数"])
        print("R11J_PHASE "+json.dumps({"原文五段":[{k:v for k,v in x.items() if k!="逐柱"} for x in r["原文五段"]],
            "明确运岁三段方向吻合":r["明确运岁三段方向吻合"],"生产自主覆盖":r["生产自主覆盖"]},ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
