# -*- coding: utf-8 -*-
import itertools
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import luck_direction, tuiyan


class TestLuckDirection(unittest.TestCase):
    def test_stem_chain(self):
        r = luck_direction.inspect("甲", "壬子", "庚申")
        self.assertTrue(r["分层口径"]["干干"]["三位相生"])
        self.assertTrue(any(p["岁"]["位"] == p["运"]["位"] == "透干"
                            for p in r["三位相生路径"]))
        self.assertEqual(r["效力"], "欠定")

    def test_reverse_not_chain(self):
        r = luck_direction.inspect("甲", "壬子", "甲寅")
        self.assertFalse(r["分层口径"]["干干"]["三位相生"])
        self.assertEqual(r["分层口径"]["干干"]["岁对运"]["关系"], "被生")

    def test_kill_direction(self):
        r = luck_direction.inspect("甲", "壬子", "戊辰")
        self.assertTrue(any(a["岁"]["位"] == a["运"]["位"] == "透干" for a in r["岁克运线索"]))
        self.assertFalse(r["分层口径"]["干干"]["三位相生"])

    def test_shared_carrier_not_pooling(self):
        # 甲 generates 丙 but does not generate 戊. 戊 generates 庚.
        # In 丙辰, no single luck carrier supports the stem-to-stem chain.
        r = luck_direction.inspect("庚", "丙辰", "甲寅")
        self.assertFalse(r["分层口径"]["干干"]["三位相生"])
        self.assertFalse(any(p["岁"]["干"] == "甲" and p["运"]["干"] in ("丙","戊")
                             for p in r["三位相生路径"]))
        for p in r["三位相生路径"]:
            self.assertEqual(p["效力"], "欠定")

    def test_missing(self):
        r = luck_direction.inspect("甲", "壬子")
        self.assertFalse(r["三位相生路径"])
        self.assertIsNone(r["分层口径"]["干干"]["三位相生"])
        self.assertEqual(r["分层口径"]["干干"]["运对身"]["关系"], "生")

    def test_all_stem_triples(self):
        elements = dict(zip("甲乙丙丁戊己庚辛壬癸", "木木火火土土金金水水"))
        sheng = dict(zip("木火土金水", "火土金水木"))
        for y, d, dm in itertools.product(elements, repeat=3):
            r = luck_direction.inspect(dm, d+"子", y+"子")
            expected = sheng[elements[y]] == elements[d] and sheng[elements[d]] == elements[dm]
            self.assertEqual(r["分层口径"]["干干"]["三位相生"], expected)

    def test_integration(self):
        r = tuiyan.build_chain(["戊子","辛酉","甲寅","庚午"], dayun_ganzhi="壬子", liunian_ganzhi="庚申")
        s = next(s for s in r["chain"] if s["step"] == "岁运引动")
        self.assertTrue(s["finding"]["兴亡条件"]["岁运身关系"]["分层口径"]["干干"]["三位相生"])
        self.assertTrue(any(b["passage_id"] == "YH-P-071" for b in s["basis"]))


if __name__ == "__main__":
    unittest.main()
