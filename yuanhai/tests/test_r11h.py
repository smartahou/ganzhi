# -*- coding: utf-8 -*-
"""R11h: measure abstention costs, not force an outcome from group membership."""
import json
import unittest
from pathlib import Path
from yuanhai.tools import r11h_group_root_experiment as exp

class TestR11h(unittest.TestCase):
    def test_scope_of_group_competition(self):
        m=exp.MODELS
        a=exp.inspect(["己未","丁卯","戊申","癸亥"])
        self.assertEqual([a["预测"][k] for k in m],["旺","弃权","弃权","弃权","旺"])
        b=exp.inspect(["辛丑","丁酉","丁巳","丁未"])
        self.assertEqual([b["预测"][k] for k in m],["旺","弃权","弃权","旺","旺"])
        self.assertEqual(a["实际旺衰"],"欠定")
        self.assertEqual(b["实际旺衰"],"欠定")

    def test_group_without_roots_and_supportive_group(self):
        self.assertEqual(set(exp.predict([]).values()),{"弱"})
        r={"位":"本气","所属全字会局":[{"对日主":"生","旧无冲口径":True}]}
        self.assertEqual(set(exp.predict([r]).values()),{"旺"})
        q={"位":"本气","所属全字会局":[]}
        r={"位":"本气","所属全字会局":[{"对日主":"克","旧无冲口径":True}]}
        self.assertEqual([exp.predict([r,q])[k] for k in exp.MODELS],["旺","弃权","旺","旺","旺"])

    def test_frozen_labels_and_score(self):
        raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
        self.assertIn("故身旺能当其财",raw)
        self.assertIn("亥卯未木局剋身",raw)
        r=exp.run()
        self.assertEqual(len(r["命例"]),20)
        self.assertEqual(r["生产自主覆盖"]["样本"],39)
        for g in ("主比较","语境敏感性","待校眉批"):
            for x in r[g].values():
                self.assertEqual(x["吻合"]+x["相反"]+x["弃权"],x["总数"])
        self.assertEqual(r["主比较"][exp.MODELS[0]]["吻合"],12)
        print("R11H_GROUP "+json.dumps({k:v for k,v in r.items() if k!="命例"},ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
