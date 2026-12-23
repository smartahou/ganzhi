"""R44 的数量界限用独立枚举核对，原例与合成局分开。"""
from itertools import product
import unittest

from yuanhai.engine import experimental_r44 as r44, food_route


def oracle(f, h, x, y, k):
    """逐一枚举每一源由谁阻断，-1 表示未阻断。"""
    choices = [range(-1, x)] * f + [range(-1, x + y)] * h
    return min(a.count(-1) for a in product(*choices)
               if all(a.count(i) <= k for i in range(x + y)))


class TestR44(unittest.TestCase):
    natal = ["戊子", "丁巳", "甲辰", "丙寅"]

    def test_capacity_against_exhaustive_assignment(self):
        for f, h, x, y in product(range(3), repeat=4):
            result = r44.bounds(f, h, x, y)
            left = [oracle(f, h, x, y, k) for k in range(f + h + 2)]
            self.assertEqual(result["单印单源余源下界"], left[1])
            self.assertEqual(result["不限制容量余源下界"], left[-1])
            self.assertEqual(result["全断所需最小统一容量"], left.index(0) if 0 in left else None)
        self.assertIsNone(r44.bounds(1, 1, 0, 3)["全断所需最小统一容量"])
        with self.assertRaises(ValueError):
            r44.bounds(1, -1, 0, 0)

    def test_two_feeds_to_same_secondary_target(self):
        v = r44.inspect(self.natal, "壬戌")
        routes = {row["来源"]: row for row in v["载体路径"] if row["明干"]}
        self.assertEqual(set(routes), {"月透干丁", "时透干丙"})
        for row in routes.values():
            self.assertIn({"目标": "月余气戊", "资格": "同干透出"}, row["生财"])
        self.assertEqual(routes["时透干丙"]["受制于"], ["大运透干壬"])
        self.assertTrue(v["岁运次序"][0]["旧食新透枭"])
        w = v["容量对照"]["明干"]
        self.assertEqual(w["单印单源余源下界"], 1)
        self.assertEqual(w["全断所需最小统一容量"], 2)
        self.assertEqual(w["枭只夺食且不限容量余源下界"], 1)
        self.assertEqual(w["不限制容量余源下界"], 0)
        self.assertEqual(w["一财必救一枭后枭余数"], 0)
        # 见壬辰时前一步壬戌不可叠入。
        z = r44.inspect(self.natal, "癸亥", "壬辰")
        self.assertEqual(z["容量对照"]["明干"]["全断所需最小统一容量"], 1)
        self.assertEqual(z["容量对照"]["明干"]["枭"], 1)

    def test_reverse_order_does_not_require_visible_wealth(self):
        p = ["戊辰", "戊午", "庚辰", "丁丑"]
        self.assertIsNone(food_route.for_stage(p, "壬子"))
        z = r44.inspect(p, "壬子")
        self.assertFalse(z["可见目标用途"])
        event, = z["岁运次序"]
        self.assertTrue(event["原枭逢食"])
        self.assertTrue(event["旧枭新透食"])
        self.assertFalse(event["旧食新透枭"])
        self.assertTrue(all(t["资格"] == "仅次藏" for r in z["载体路径"] for t in r["生财"]))
        # 岁运重见仍为相遇，不能重复算首次。
        again = r44.inspect(p, "壬子", "壬申")["岁运次序"][1]
        self.assertTrue(again["原枭逢食"])
        self.assertFalse(again["旧枭新透食"])

    def test_opposite_orders_do_not_merge(self):
        d, y = r44.inspect(self.natal, "壬戌", "丙寅")["岁运次序"]
        self.assertTrue(d["旧食新透枭"])
        self.assertFalse(y["原枭逢食"])
        self.assertFalse(y["旧枭新透食"])

    def test_duplicate_hidden_kill_cannot_bypass_visible_group(self):
        v = r44.inspect(["甲午", "丙寅", "庚子", "丙子"])["制杀接入"]
        self.assertTrue(v["杀透"])
        self.assertTrue(v["逐边分层"])
        self.assertFalse(v["整组分层"])
        self.assertFalse(v["同类透引"])
        self.assertFalse(v["合杀另路"])

    def test_hidden_named_source_is_not_replaced_by_visible_food(self):
        v = r44.inspect(["壬辰", "辛亥", "己卯", "己巳"])["制杀接入"]
        self.assertIn(["时中气庚", "日本气乙"], v["整组分层"])
        self.assertNotIn(["时中气庚", "日本气乙"], v["仅明制"])
        self.assertIn(["时中气庚", "日本气乙"], v["同类透引"])

    def test_one_source_two_roles(self):
        v = r44.inspect(["庚子", "戊子", "戊寅", "甲寅"])
        self.assertEqual(v["可见目标用途"], ["生财", "制杀"])
        w = v["容量对照"]["明干"]
        self.assertFalse(w["一源一职可兼顾两职"])
        self.assertTrue(w["一源兼职可兼顾两职"])

    def test_api_keeps_experimental_assumptions_separate(self):
        from yuanhai.server import present_payload
        r = present_payload({"mode": "pillars", "pillars": ["戊辰", "戊午", "庚辰", "丁丑"],
                             "dayun_ganzhi": "壬子"})
        self.assertNotIn("food_analysis", r["report"])
        p = r["presentation"]
        self.assertTrue(p["food_analysis"]["岁运次序"][0]["原枭逢食"])
        rule, = [f for f in p["findings"] if f["id"] == "LK-R44:大运"]
        self.assertEqual(rule["passage_id"], "YH-033-P120")
        self.assertIsNone(rule["verdict"])


class TestCoverageMeaning(unittest.TestCase):
    def test_title_and_keywords_do_not_prove_implementation(self):
        from yuanhai.tools import r23_audit
        from unittest.mock import patch
        with patch.object(r23_audit, "ANCHORS", set(), create=True):
            for key, title, text in (("033", "五行元理消息赋", "年时月令有偏印"),
                                     ("043", "五行生剋赋", "木遇水"),
                                     ("004", "论五行生剋制化", "土多金埋"),
                                     ("009", "论七杀", "官杀暗藏"),
                                     ("005", "渊海子平十神", "伤官用财")):
                bucket, _ = r23_audit.classify({"id": "YH-" + key, "title": title},
                                               {"id": "test", "text": text})
                self.assertNotIn("内置", bucket)

    def test_definition_requires_actual_match(self):
        from yuanhai.tools import r23_audit
        from yuanhai.engine import presentation
        p = {"id": "test", "text": "以甲为例见丙：为食神。"}
        ch = {"paragraphs": [p]}
        self.assertTrue(r23_audit._ten_god_verified(ch, p["id"]))
        p["text"] = "以甲为例见丙：为七杀。"
        self.assertFalse(r23_audit._ten_god_verified(ch, p["id"]))
        self.assertFalse(r23_audit._hidden_verified("子宫癸水在其中。"))
        stats = presentation.book_summary()
        self.assertEqual(stats["builtin_paragraphs"], 21)
        self.assertEqual(sum(stats[k] for k in ("modeled_paragraphs", "builtin_paragraphs", "pending_paragraphs")),
                         stats["paragraphs"])
