"""先锁定目标与两次独立试读，揭晓后才允许读参照。"""
import json
import unittest
from yuanhai.tools import r51_audit as audit, r51_compare, r51_freeze as freeze


class TestEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.run()

    def test_replay(self):
        self.assertEqual(self.report, json.loads(audit.OUT.read_bytes()))
        batch = self.report["新例"]
        self.assertEqual(batch["总体"]["盘"] + len(batch["排除"]), len(freeze.INPUTS))
        self.assertEqual(sum(batch["顺序复读"].values()), batch["总体"]["盘"])
        for triple in batch["总体"]["同冲弃"].values():
            self.assertEqual(sum(triple), batch["总体"]["盘"])
        stats = self.report["旧盘结构扫描"]
        self.assertEqual(stats["同序运对"], 118*2*66)
        self.assertEqual(stats["换段可反向"], 7577)
        self.assertEqual(self.report["已见全组"]["已见不并入新例"]["事后能选到同向"], 16)

    def test_answer_mutation_cannot_change_frozen_direction(self):
        original = freeze._read("decisions")
        refs = audit.old._read("kb/supplemental/periods_r51.json")
        with self.assertRaises(ValueError):
            audit._check(original,refs[::-1],set())
        rows,dropped = audit._check(original,refs,{tuple(refs[0]["pillars"])})
        self.assertIn(refs[0]["id"], [r[0] for r in dropped])
        for ref in refs:
            ref["better"],ref["worse"] = ref["worse"],ref["better"]
        flipped,_ = audit._check(original,refs,set())
        lookup = {item["编号"]:item for item in flipped}
        for row in rows:
            for key,v in row["裁定"].items():
                self.assertEqual(lookup[row["编号"]]["裁定"][key], {"同":"冲","冲":"同","弃":"弃"}[v])
        self.assertEqual(freeze.second(freeze.first()),original)

    def test_order_independence_of_program_and_conservative_ai(self):
        for r in freeze._read("decisions"):
            p = r["四柱"]
            a,b = r["两运"]
            x,y = r51_compare.compare(p,a,b),r51_compare.compare(p,b,a)
            self.assertEqual(x["先定关系偏取"], y["先定关系偏取"])
            self.assertEqual(x["先定关系偏取"], r["偏取"]["程序自选"])
            if r["偏取"]["直接甲"] != r["偏取"]["直接乙"]:
                self.assertEqual(r["偏取"]["一致才选"],"欠定")
        with self.assertRaises(ValueError):
            r51_compare.compare(p,a,a)
        with self.assertRaises(ValueError):
            r51_compare.compare(p,p[1],a)

    def test_independent_link_is_not_a_fitted_prediction(self):
        p = "乙亥 戊寅 丙子 甲午".split()
        r = r51_compare.compare(p,"丁丑","丙子")
        self.assertEqual(r["先定关系偏取"], "欠定")
        conditional = r51_compare.compare(p,"丁丑","丙子","火土")
        self.assertEqual(conditional["先定关系偏取"], "丁丑")
        self.assertEqual(conditional["模式"], "指定关系")
