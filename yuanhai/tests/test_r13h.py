# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13h_audit as audit

class TestR13h(unittest.TestCase):
    def test_replacement(self):
        a=("a",);b=("b",);x=("x",)
        state={a:("生财","失效"),b:("生财","有效")}
        self.assertEqual(exp.integrity_rules(state,set(),set()),{"D1":"存续","D2":"受损","D3":"存续"})
        state={a:("食神","失效"),b:("伤官","有效")}
        self.assertEqual(exp.integrity_rules(state,set(),set()),{"D1":"存续","D2":"受损","D3":"受损"})
        state={a:("印","有效")}
        self.assertEqual(exp.integrity_rules(state,set(),{(x,a,"克印")}),{"D1":"存续","D2":"受损","D3":"受损"})
        self.assertEqual(exp.integrity_rules({a:("印","欠定")},set(),set()),{m:"欠定" for m in ("D1","D2","D3")})
    def test_audit(self):
        r=audit.run()
        print("R13H_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["样本"],89)
        self.assertEqual([len(x["假设"]) for x in r["方向敏感性"]],[10,10])
        for m in audit.WORLDS:
            self.assertEqual(sum(v for k,v in r["阶段评分"][m].items() if k.startswith("明确:D2:")),3)
