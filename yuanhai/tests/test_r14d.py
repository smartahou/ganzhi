# -*- coding: utf-8 -*-
import json
from pathlib import Path
import unittest
from yuanhai.tools import r14d_audit

ROOT = Path(__file__).resolve().parents[1]


class TestR14d(unittest.TestCase):
    def test_panel_valid(self):
        panel = json.loads((ROOT / r14d_audit.PANEL).read_text(encoding="utf8"))
        from yuanhai.tools.r9_external_strength import calendar_consistent
        for case in panel["cases"] + panel["capacity_endpoints"] + panel["use_endpoints"]:
            self.assertTrue(calendar_consistent(case["pillars"]), case["id"])
            self.assertTrue(case["anchor"])

    def test_grounded_invariants(self):
        for p in (["乙卯", "癸未", "辛酉", "戊子"], ["己未", "戊辰", "甲寅", "癸酉"],
                  ["甲寅", "癸酉", "乙酉", "乙酉"], ["丙子", "辛卯", "丙子", "辛卯"]):
            for m, x in r14d_audit.predict(p).items():
                g = x["模型"]
                if g["G4"] == "旺":
                    self.assertEqual(g["G6"], "旺")
                    self.assertEqual(g["G8"], "旺")
                if g["G6"] == "旺" or g["G7"] == "旺":
                    self.assertEqual(g["G8"], "旺")
                if g["G9"] == "旺":
                    self.assertEqual(g["G10"], "旺")
                if g["G4"] == "弱":
                    self.assertEqual(g["G11"], "弱")

    def test_grounded_endpoints(self):
        # Fixed A L458 卯酉冲下身与财俱旺: clash-relaxed near root qualifies (G6).
        v = r14d_audit.predict(["乙卯", "癸未", "辛酉", "戊子"])
        for m in v:
            self.assertEqual(v[m]["模型"]["G6"], "旺")
            self.assertEqual(v[m]["模型"]["G4"], "欠定")
        # Casting-edition 财多身旺 example: near root survives direct attack (G7).
        v = r14d_audit.predict(["己未", "戊辰", "甲寅", "癸酉"])
        for m in v:
            self.assertEqual(v[m]["模型"]["G7"], "旺")
            self.assertEqual(v[m]["模型"]["G6"], "欠定")
        # Three killers at 酉 with only a far-year root must not become 旺 under G9;
        # G10 (any-position, no veto) is the expected misfire control on R12E-02.
        v = r14d_audit.predict(["甲寅", "癸酉", "乙酉", "乙酉"])
        for m in v:
            self.assertEqual(v[m]["模型"]["G9"], "欠定")
            self.assertEqual(v[m]["模型"]["G10"], "旺")

    def test_capacity_extension(self):
        # C5: C-YH-021 H11 positive 能任财 is withdrawn; C4 itself is unchanged.
        v = r14d_audit.predict(["丙子", "辛卯", "丙子", "辛卯"])
        self.assertEqual(v["H11"]["C4"], "能任财")
        self.assertEqual(v["H11"]["C5a"], "欠定")
        self.assertEqual(v["H11"]["C5b"], "不能任财")
        self.assertEqual(v["H13"]["C4"], "欠定")
        # C6: 无气财旺 negative hits A456 and casting-edition X-YH-002 only.
        for p in (["庚申", "乙酉", "丙申", "丙申"], ["乙酉", "壬午", "壬午", "癸卯"]):
            for m, x in r14d_audit.predict(p).items():
                self.assertEqual(x["C6"], "不能任财")
        # A452 has 长生 in month and A460 has a principal root: never triggered.
        for p in (["辛丑", "丁酉", "丁巳", "丁未"], ["戊子", "丁巳", "甲辰", "丙寅"]):
            for m, x in r14d_audit.predict(p).items():
                self.assertEqual(x["C6"], "能任财")
                self.assertFalse(x["C6无气财旺条件"])

    def test_audit(self):
        r = r14d_audit.run()
        self.assertEqual(r["去重"], 119)
        self.assertEqual(r["明确旺衰数"], 14)
        for m in ("H11", "H13"):
            sc = r["评分"][m]
            for k in ("G8", "G7", "G6", "G9", "G11"):
                self.assertEqual(sc.get(k + ":冲突", 0), 0, (m, k))
            self.assertEqual(sc["G8:吻合"], 9)
            self.assertEqual(sc["G8:弃权"], 5)
            self.assertEqual(sc["G10:冲突"], 1)
            self.assertEqual(r["新端点评分"][m]["R14D-01:G8:吻合"], 1)
            for k in r["新端点评分"][m]:
                if k.split(":")[1] in ("G6", "G7", "G8", "G9", "G10", "G11"):
                    self.assertNotIn("冲突", k, (m, k))
            self.assertEqual(r["承受评分"][m]["X-YH-002-任财:C6:吻合"], 1)
            self.assertEqual(r["承受评分"][m]["A452:C6:吻合"], 1)
            self.assertEqual(r["承受评分"][m]["A456:C6:吻合"], 1)
        # Frozen G1-G5 statistics must equal the archived R14c result exactly.
        old = json.loads((ROOT / "docs/r14c_results.json").read_text(encoding="utf8"))
        for m in ("H11", "H13"):
            for k, v in r["统计"][m].items():
                if k.startswith(("G1:", "G2:", "G3:", "G4:", "G5:")):
                    self.assertEqual(v, old["统计"][m][k], (m, k))


if __name__ == "__main__":
    unittest.main()
