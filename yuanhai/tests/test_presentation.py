# -*- coding: utf-8 -*-
"""R28 配套：原典呈现聚合层与 /api/present 载荷测试。"""
import unittest


class TestPresentation(unittest.TestCase):
    def _build(self, gender="M"):
        from yuanhai.engine import engine, presentation
        rep = engine.analyze(1990, 5, 20, 12, 0, gender=gender, liunian_year=2026)
        pillars = [p["ganzhi"] for p in rep["chart"]["pillars"]]
        cur = rep["dayun"].get("current_step") or rep["dayun"]["steps"][0]
        pres = presentation.build(pillars, gender=gender, dayun_gz=cur["ganzhi"],
                                  year_gz=rep["input"]["liunian"]["ganzhi"], report=rep)
        return rep, pres

    def test_layers_and_findings(self):
        _, pres = self._build("M")
        layer_ids = [x["id"] for x in pres["layers"]]
        self.assertEqual(layer_ids, ["structure", "pattern", "shensha", "strength", "shishen", "geju", "nvming", "liuqin", "kejia", "zalun", "qunxing", "aizeng", "yaoxiang", "xuanji", "qieyao", "luolu", "renjian", "ximing", "xiji", "luck", "family"])
        self.assertGreater(len(pres["findings"]), 10)
        xiji = [f for f in pres["findings"] if f["layer"] == "xiji"]
        self.assertEqual(len(xiji), 7)
        shishen = [f for f in pres["findings"] if f["layer"] == "shishen"]
        self.assertEqual(len(shishen), 21)
        geju = [f for f in pres["findings"] if f["layer"] == "geju"]
        self.assertEqual(len(geju), 14)
        nvming = [f for f in pres["findings"] if f["layer"] == "nvming"]
        self.assertEqual(len(nvming), 24)
        self.assertEqual(pres["coverage"]["book"]["nvming_map"]["总数"], 139)
        liuqin = [f for f in pres["findings"] if f["layer"] == "liuqin"]
        self.assertEqual(len(liuqin), 32)
        self.assertEqual(pres["coverage"]["book"]["liuqin_map"]["总数"], 73)
        kejia = [f for f in pres["findings"] if f["layer"] == "kejia"]
        self.assertEqual(len(kejia), 11)
        self.assertEqual(pres["coverage"]["book"]["kejia_map"]["总数"], 113)
        zalun = [f for f in pres["findings"] if f["layer"] == "zalun"]
        self.assertEqual(len(zalun), 17)
        self.assertEqual(pres["coverage"]["book"]["zalun_map"]["总数"], 85)
        qunxing = [f for f in pres["findings"] if f["layer"] == "qunxing"]
        self.assertEqual(len(qunxing), 41)
        self.assertEqual(pres["coverage"]["book"]["qunxing_map"]["总数"], 85)
        aizeng = [f for f in pres["findings"] if f["layer"] == "aizeng"]
        self.assertEqual(len(aizeng), 32)
        self.assertEqual(pres["coverage"]["book"]["aizeng_map"]["总数"], 102)
        yaoxiang = [f for f in pres["findings"] if f["layer"] == "yaoxiang"]
        self.assertEqual(len(yaoxiang), 30)
        self.assertEqual(pres["coverage"]["book"]["yaoxiang_map"]["总数"], 96)
        xuanji = [f for f in pres["findings"] if f["layer"] == "xuanji"]
        self.assertEqual(len(xuanji), 30)
        self.assertEqual(pres["coverage"]["book"]["xuanji_map"]["总数"], 85)
        qieyao = [f for f in pres["findings"] if f["layer"] == "qieyao"]
        self.assertEqual(len(qieyao), 27)
        self.assertEqual(pres["coverage"]["book"]["qieyao_map"]["总数"], 81)
        luolu = [f for f in pres["findings"] if f["layer"] == "luolu"]
        self.assertEqual(len(luolu), 11)
        self.assertEqual(pres["coverage"]["book"]["luolu_map"]["总数"], 72)
        renjian = [f for f in pres["findings"] if f["layer"] == "renjian"]
        self.assertEqual(len(renjian), 14)
        self.assertEqual(pres["coverage"]["book"]["renjian_map"]["总数"], 58)
        ximing = [f for f in pres["findings"] if f["layer"] == "ximing"]
        self.assertEqual(len(ximing), 26)
        self.assertEqual(pres["coverage"]["book"]["ximing_map"]["总数"], 59)
        for f in pres["findings"]:
            self.assertIn(f["layer"], layer_ids)
            self.assertTrue(f["status"])

    def test_male_hides_nvming(self):
        _, pres = self._build("M")
        self.assertFalse(any(f["id"] == "R-NV-01" for f in pres["findings"]))
        _, presf = self._build("F")
        self.assertTrue(any(f["id"] == "R-NV-01" for f in presf["findings"]))

    def test_coverage_counts(self):
        _, pres = self._build("M")
        cov = pres["coverage"]
        self.assertEqual(cov["book"]["paragraphs"], 2436)
        self.assertEqual(cov["book"]["disposed"], 2436)
        self.assertGreater(cov["book"]["modeled_paragraphs"], 0)
        self.assertEqual(cov["chart"]["findings"], len(pres["findings"]))
        total = sum(b["total"] for b in cov["layers"])
        self.assertEqual(total, len(pres["findings"]))
        self.assertEqual(cov["chart"]["triggered"],
                         sum(1 for f in pres["findings"] if f["status"] == "triggered"))

    def test_optional_qiji_font_assets(self):
        from yuanhai.tools import r13b_audit as base
        root = base.ROOT
        font = root / "assets/fonts/qiji.woff2"
        self.assertTrue(font.exists())
        self.assertGreater(font.stat().st_size, 100000)
        self.assertEqual(font.read_bytes()[:4], b"wOF2")
        css = (root / "assets/style.css").read_text(encoding="utf8")
        self.assertIn('@font-face', css)
        self.assertIn('fonts/qiji.woff2', css)
        self.assertIn('html[data-font="qiji"]', css)
        html = (root / "index.html").read_text(encoding="utf8")
        self.assertIn('id="font-toggle"', html)
        js = (root / "assets/app.js").read_text(encoding="utf8")
        self.assertIn("applyFontScheme", js)
        self.assertIn("yuanhai.font_scheme", js)

    def test_server_present_payload_pillars(self):
        import importlib
        server = importlib.import_module("yuanhai.server")
        out = server.present_payload({"mode": "pillars", "pillars": ["壬申", "壬子", "戊午", "乙卯"],
                                      "gender": "M", "liunian_ganzhi": "丙午", "dayun_ganzhi": "甲寅"})
        self.assertIn("report", out)
        self.assertIn("presentation", out)
        pres = out["presentation"]
        self.assertEqual(pres["pillars"], ["壬申", "壬子", "戊午", "乙卯"])
        shensha = [f for f in pres["findings"] if f["layer"] == "shensha" and f["id"].startswith("SS-R25")]
        self.assertTrue(any("日刃" in f["title"] for f in shensha))


if __name__ == "__main__":
    unittest.main()
