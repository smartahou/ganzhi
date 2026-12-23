import itertools
import json
import unittest
from collections import Counter

from yuanhai.engine import experimental_r47 as model, experimental_r47b as capacity
from yuanhai.tools import r44_audit, r47_audit, r47_freeze


class TestOfficer(unittest.TestCase):
    def test_input(self):
        p = ["辛丑", "乙未", "乙卯", "丙子"]
        for args in ((p[:3],), (p, "甲丑"), (p, None, "无"), (p + p,)):
            with self.assertRaises(ValueError):
                model.assess(*args)
        self.assertEqual([x["阶段"] for x in model.assess(p, year="庚戌")["各阶段"]], ["原局", "流年"])

    def test_s8_counts_and_hidden_scope(self):
        s = model.assess("丁巳 丁未 辛巳 壬辰".split())["各阶段"][0]
        self.assertEqual(s["制杀或合杀的不同来源"].count("时透干壬"), 1)
        bounds = capacity.capacity(s)
        self.assertEqual(bounds["双透"]["逐级覆盖数"], [1, 2])
        self.assertEqual(bounds["全部候选"]["逐级覆盖数"], [1, 2, 3])
        self.assertEqual(bounds["双透"]["同对兼克"], [["时透干壬", "年透干丁"], ["时透干壬", "月透干丁"]])
        self.assertEqual(s["优先对象"]["合去一处"], "偏官")
        self.assertEqual(s["优先对象"]["合去同类"], "正官")

    def test_distinguish_own_and_competitors(self):
        s = model.assess("壬子 丙午 辛酉 辛卯".split())["各阶段"][0]
        self.assertIn(["日透干辛", "月透干丙"], s["日主自合"])
        self.assertEqual(s["首选合"]["双透"], [["时透干辛", "月透干丙"]])
        t = model.assess("壬辰 辛亥 己卯 己巳".split())["各阶段"][0]
        self.assertEqual(t["首选合"]["目标先"], [["时中气庚", "日本气乙"]])
        self.assertEqual(t["首选合"]["来源先"], [["时透干己", "月中气甲"]])
        self.assertEqual(t["优先对象"]["合去一处"], "并列")

    def test_duplicate_edges_and_reassignment(self):
        graph = [["甲", "a"], ["甲", "b"], ["乙", "a"], ["甲", "a"]]
        x = capacity._profile(graph, {("甲", "a")})
        self.assertEqual(x["同对兼克"], [["甲", "a"]])
        self.assertEqual(x["逐级覆盖数"], [2])
        self.assertEqual(x["最低容量分配示例"], [["乙", "a"], ["甲", "b"]])
        self.assertEqual(x["多源一目标"], {"a": ["乙", "甲"]})
        self.assertEqual(x, capacity._profile(graph[::-1], {("甲", "a")}))
        self.assertEqual(capacity._profile([], set())["全覆盖最低单源上限"], 0)

    def test_all_small_graphs_against_enumeration(self):
        edges = list(itertools.product("abc", "xyz"))
        for mask in range(1 << len(edges)):
            pairs = [pair for i, pair in enumerate(edges) if (mask >> i) & 1]
            options = [[None] + [a for a, b in pairs if b == target] for target in "xyz"]
            curve = [0, 0, 0]
            for way in itertools.product(*options):
                loads = Counter(src for src in way if src)
                for k in range(1, 4):
                    if max(loads.values(), default=0) <= k:
                        curve[k-1] = max(curve[k-1], sum(loads.values()))
            x = capacity._profile(pairs, set())
            n = len({t for _, t in pairs})
            self.assertEqual(x["逐级覆盖数"], curve[:curve.index(n)+1] if n else [])
            self.assertEqual(len(set(t for a, t in x["最低容量分配示例"])), n)

    def test_stage_changes_only(self):
        d = model.assess("己卯 丁卯 丙辰 壬辰".split(), "癸亥", "庚申")
        self.assertEqual([s["若原局合去同类则重见"] for s in d["岁运变化"]], [["大运本气壬"], ["流年中气壬"]])
        self.assertIsNone(d["各阶段"][2]["原局制伏"])
        self.assertEqual(d["各阶段"][0]["优先对象"]["合去一处"], "正官")

    def test_lock(self):
        self.assertEqual(json.loads(r47_freeze.OUT.read_bytes()), r47_freeze.run())
        self.assertEqual(r47_audit._score({"优先对象": {"测试": "无候选"}}, "正官"), {"测试": "冲突"})

    def test_audit(self):
        data = r47_audit.run()
        self.assertEqual(data, r44_audit._read("docs/r47_results.json"))
        v = data["比照"]
        self.assertEqual(v["角色"]["封存新盘"]["标签"], {"正官": 5})
        self.assertEqual(v["角色"]["其中混见"]["吻合冲突弃权"]["合留"], [3, 1, 0])
        self.assertEqual(v["第三方位置"]["S8"]["读法"]["目标先"], "相容")
        self.assertEqual(v["第三方位置"]["R47-01"]["读法"]["双透"], "冲突")
        self.assertEqual(v["S6丁巳顺运步数"], 4)
        self.assertEqual(data["盘库"]["统计"]["顺逆十二运"]["双透一对一不足"], 38)
