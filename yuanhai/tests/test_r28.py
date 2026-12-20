# -*- coding: utf-8 -*-
"""R28: 喜忌篇规则层与端点映射 audit checks."""
import json
import unittest


class TestR28(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import xiji_rules
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        for rid, meta in xiji_rules.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_queue(self):
        from yuanhai.tools import r28_audit as m
        m.run()
        q = json.loads((m.base.ROOT / "docs/xiji_endpoint_queue.json").read_text(encoding="utf8"))
        d = json.loads((m.base.ROOT / "docs/xiji_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], len(q["端点"]))
        self.assertEqual(len(d["逐条"]), len(q["端点"]))
        self.assertEqual(d["未映射"] if "未映射" in d else [], [])
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)
        self.assertEqual(sum(d["覆盖状态统计"].values()), len(q["端点"]))

    def test_rule_female_one_official(self):
        from yuanhai.engine import paipan, xiji_rules
        c = paipan.build_chart_from_pillars(["乙卯", "乙酉", "甲辰", "丙寅"])
        self.assertEqual(xiji_rules.rule_female_one_official(c, "M")["status"], "not_applicable")
        r = xiji_rules.rule_female_one_official(c, "F")
        self.assertEqual(r["status"], "triggered")
        self.assertEqual(r["verdict"], "吉候选")

    def test_rule_jianlu_hui_sha(self):
        from yuanhai.engine import paipan, xiji_rules
        # 庚日申月建禄；寅午戌全字火局（官杀）
        c = paipan.build_chart_from_pillars(["戊寅", "庚申", "庚午", "丙戌"])
        r = xiji_rules.rule_jianlu_hui_sha(c)
        self.assertEqual(r["status"], "triggered")
        self.assertEqual(r["verdict"], "凶候选")
        c2 = paipan.build_chart_from_pillars(["戊寅", "庚申", "庚午", "丙子"])
        self.assertEqual(xiji_rules.rule_jianlu_hui_sha(c2)["status"], "indeterminate")  # 半合寅午待辨
        c3 = paipan.build_chart_from_pillars(["戊辰", "庚申", "庚子", "丙子"])
        self.assertEqual(xiji_rules.rule_jianlu_hui_sha(c3)["status"], "not_triggered")

    def test_rule_official_clash_xing(self):
        from yuanhai.engine import paipan, xiji_rules
        # 甲日，年干辛为正官（坐未），时支丑冲未
        c = paipan.build_chart_from_pillars(["辛未", "庚寅", "甲申", "乙丑"])
        r = xiji_rules.rule_official_clash_xing(c)
        self.assertEqual(r["status"], "triggered")
        self.assertEqual(r["verdict"], "凶候选")

    def test_rule_hour_sha_and_control(self):
        from yuanhai.engine import paipan, xiji_rules
        c = paipan.build_chart_from_pillars(["乙酉", "辛巳", "乙卯", "辛巳"])
        self.assertEqual(xiji_rules.rule_hour_sha_month_control(c)["status"], "triggered")
        c2 = paipan.build_chart_from_pillars(["甲子", "庚午", "甲寅", "丙寅"])
        r = xiji_rules.rule_sha_control(c2)
        self.assertEqual(r["status"], "triggered")
        self.assertEqual(r["verdict"], "吉候选")

    def test_rule_rootless_and_wealth(self):
        from yuanhai.engine import paipan, xiji_rules
        c = paipan.build_chart_from_pillars(["庚申", "己丑", "丙辰", "戊戌"])
        self.assertEqual(xiji_rules.rule_rootless_wealth_luck(c)["status"], "indeterminate")
        self.assertEqual(xiji_rules.rule_rootless_wealth_luck(c, dayun="庚申")["status"], "triggered")
        self.assertEqual(xiji_rules.rule_rootless_wealth_luck(c, dayun="庚子")["status"], "not_triggered")

    def test_rule_hour_wealth_fear_brothers(self):
        from yuanhai.engine import paipan, xiji_rules
        c = paipan.build_chart_from_pillars(["丁亥", "戊申", "壬申", "丙午"])
        r = xiji_rules.rule_hour_wealth_fear_brothers(c)
        self.assertEqual(r["status"], "triggered")
        self.assertEqual(r["verdict"], "凶候选")


if __name__ == "__main__":
    unittest.main()
