"""R49 封存、释义和开发材料的边界。"""
import json
import unittest

from yuanhai.tools import r49_audit as audit


class TestCrossBookAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.run()
        cls.panel = cls.report["原局试读"]

    def test_replay(self):
        self.assertEqual(self.report, json.loads(audit.OUT.read_bytes()))
        self.assertEqual(self.panel["同盘另列"], [])
        self.assertEqual(self.panel["干支不合"], [])
        scores = self.panel["全组"]
        self.assertEqual(scores["分母"], {"财坏印": 8, "抑印有益": 8})
        self.assertEqual(scores["同向冲突弃权"][audit.KEY], [10, 4, 2])
        self.assertEqual(scores["同向冲突弃权"]["AI整盘"], [12, 2, 2])
        for triple in scores["同向冲突弃权"].values():
            self.assertEqual(sum(triple), 16)
        self.assertEqual(self.panel["两路并看"]["程序冲与AI冲"], 1)

    def test_original_and_interpretation(self):
        more = self.panel["揭晓后检查"]
        self.assertEqual(more["只取明说"]["例数"], 13)
        self.assertEqual(more["移除专论书香或仕路"]["例数"], 12)
        self.assertEqual(more["按书内较多方向回填同向数"], 12)
        self.assertEqual(more["书与方向组合等权同向比例"]["恒定坏印"], 0.5)
        for source in self.panel["分书"].values():
            self.assertEqual(len(source["分母"]), 2)

    def test_join_rejects_misordered_answers_and_separates_overlap(self):
        f = audit.freeze.run()
        refs = audit.r44_audit._read("kb/supplemental/cross_book_r49.json")
        for wrong in (refs[::-1], refs[1:], [dict(refs[0], pillars=refs[1]["pillars"])] + refs[1:]):
            with self.assertRaises(ValueError):
                audit._challenge(f, wrong, set())
        row = audit._challenge(f, refs, {tuple(refs[0]["pillars"])})
        self.assertEqual(row["同盘另列"], ["H01"])
        self.assertEqual(row["全组"]["例数"], 15)
        refs[0]["label"] = "财坏印"
        other = audit._challenge(f, refs, set())
        self.assertNotEqual(other["全组"], self.panel["全组"])
        self.assertEqual(other["逐例"][0]["各读"], self.panel["逐例"][0]["各读"])

    def test_legacy_result_dependency_is_not_evidence(self):
        legacy = self.report["旧结论复查"]
        self.assertEqual(len(set(legacy["仅切换旧函数的结果字段"].values())), 2)
        self.assertEqual(legacy["同题计分"]["分母"], {"财坏印": 3})
        self.assertEqual(self.report["已见"]["运年已见"]["同向冲突弃权"][audit.KEY], [2, 1, 0])

    def test_same_month_not_sufficient(self):
        variants = {x["年柱"]: x for x in self.report["同月日时"]["可排年柱"]}
        self.assertEqual(len(variants), 12)
        self.assertEqual(len({r["对照偏正"] for r in variants.values()}), 1)
        for y in ("甲子", "甲申"):
            self.assertFalse(variants[y]["三支齐火"])
        self.assertNotEqual(variants["甲子"]["试判"], variants["甲申"]["试判"])
        scan = self.report["旧盘扫描"]
        self.assertEqual(sum(scan["原局"].values()), 118)
        self.assertEqual(sum(scan["前后"].values()), 118 * 24)

    def test_disagreement_is_not_an_extra_holdout(self):
        post = self.report["同盘异解"]
        self.assertEqual(len(set(post["文本"].values())), 2)
        self.assertNotIn(post["四柱"], [s.split() for s in audit.freeze.INPUTS])
        self.assertEqual(len(post["周例各阶段"]), 7)
        base = post["周例各阶段"][0]
        self.assertTrue(base["三条件齐备"])
        self.assertEqual((base["R49"], base["次藏也算根援"]), ("财坏印", "欠定"))
        self.assertEqual(post["十六盘同具三条件"], ["H05"])
        self.assertEqual(post["次藏复算"]["同向冲突弃权"]["次藏也算根援"], [9, 4, 3])
