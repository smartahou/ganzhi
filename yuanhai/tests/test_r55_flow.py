"""R55 位置分配、操作顺序、对照盲法及已知失败。"""
from itertools import combinations, permutations
import unittest

from yuanhai.engine import calendar, flow_destination as f, whole_flow
from yuanhai.tools import r55_freeze as freeze, r55_audit as audit


class FlowTest(unittest.TestCase):
    def setUp(self):
        self.soil = "戊辰 戊午 戊申 己未".split()
        self.fire = "戊戌 丙辰 己巳 己巳".split()

    def test_contrast_is_locked_before_luck(self):
        for p, path, sign in ((self.soil, "火土金", "增"), (self.fire, "火土", "减")):
            self.assertEqual([r["路径"] for r in f.assess(p)["候选"]], [path])
            for z in ("庚申", "辛酉"):
                result = f.assess(p,z)
                self.assertEqual(result["较原局"]["留"], sign)
                row, = result["候选"]
                self.assertEqual(row["路径"], path)
                self.assertEqual(bool(row["续行示例"]), p==self.fire)

    def test_year_alone_is_not_luck(self):
        case, = f.assess(self.fire, year="丁酉")["候选"]
        self.assertIn("岁酉", case["续行示例"]["示例根位"])
        self.assertNotIn("运酉", case["续行示例"]["示例根位"])

    def test_new_stem_can_expose_a_natal_hidden_element(self):
        case, = f.assess(self.fire, year="庚申")["候选"]
        self.assertTrue(all(s[0] in "年月日时" for s in case["续行示例"]["示例根位"]))

    def test_exclusive_evidence(self):
        board = [set("火土金")]
        self.assertFalse(f._witnesses(board,"火土金",False))
        self.assertEqual(f._witnesses(board,"火土金",True), {1:(0,0,0)})
        self.assertFalse(f._matches(tuple(self.soil), f._board(tuple(self.soil), ("甲寅",), "分根"),
                                    "木", "分根"))

    def test_stopping_and_advancing_partition_every_state(self):
        for p in (self.soil, self.fire, "壬子 丙午 壬子 丙午".split()):
            for mode in f.VARIANTS:
                for g in calendar.JIAZI:
                    for row in f.assess(p,g,mode=mode)["候选"]:
                        for name in ("原局", "加入后"):
                            profile = row[name]
                            self.assertEqual(profile["达"], [a+b for a,b in zip(profile["留"],profile["续"])])
                            self.assertTrue(all(0 <= n <= cap for n,cap in zip(profile["达"],(1,4,6,4))))
                        self.assertEqual(row["原局"]["达"][0],1)
                        self.assertEqual(row["原局"]["续"][0],0)

    def test_direct_enumeration(self):
        # 独立枚举每一组可用原支，复核按位集合去重后计数与全排列一致。
        p = tuple("己丑 丙子 壬辰 戊申".split())
        for gz in ("壬申","癸酉","丙寅"):
            board = f._board(p,(gz,),"分根")
            for path in ("土金水","土金水木"):
                actual = f._states(f._matches(p,board,path,"分根"))
                expected = set()
                for n in range(1,5):
                    for keep in combinations(range(4),n):
                        for order in permutations(keep+(4,),len(path)):
                            if order[0] in (0,2) and all(
                                    g in board[j] for g,j in zip(path,order)):
                                expected.add(sum(1<<x for x in keep))
                                break
                self.assertEqual(actual,expected)

    def test_tied_paths_do_not_break_by_element_order(self):
        p = "壬子 丙午 壬子 丙午".split()
        self.assertEqual({r["路径"] for r in f.assess(p)["候选"]},{"水","火"})
        result = f.compare(p,"丁未","己酉")
        self.assertEqual(result["取"]["留"],"弃")
        self.assertEqual(result["取"],f.compare(p,"己酉","丁未")["取"])

    def test_same_visible_bag_still_has_blind_spot(self):
        charts = ["癸卯 辛酉 丙寅 己丑".split(), "己丑 癸酉 丙寅 辛卯".split()]
        for luck in calendar.JIAZI:
            other = calendar.JIAZI[(calendar.JIAZI.index(luck)+1)%60]
            x,y = (f.compare(p,luck,other) for p in charts)
            self.assertEqual(x,y)

    def test_bad_inputs(self):
        for arg in ("乙子", "", None):
            with self.assertRaises(ValueError):
                f.compare(self.soil,arg,"癸酉")
        with self.assertRaises(ValueError):
            f.assess(self.soil, mode="强制取财")
        self.assertEqual(set(f.compare(self.soil,"庚申","庚申")["取"].values()), {"弃"})

    def test_mutable_results_do_not_change_cache(self):
        x = f.assess(self.soil)
        x["候选"][0]["原局"]["留"].clear()
        self.assertEqual(len(f.assess(self.soil)["候选"][0]["原局"]["留"]),4)

    def test_after_reveal_tie_rule_has_both_success_and_failure(self):
        u = f.diagnose_tie("己丑 丙子 壬辰 戊申".split(),"壬申","癸酉")
        self.assertEqual(u["试取"],"壬申")
        row, = u["逐路"]
        self.assertEqual([len(row[k]) for k in ("甲指派","乙指派")],[12,10])
        miss = f.diagnose_tie("甲申 丙子 癸亥 癸亥".split(),"己卯","庚辰")
        self.assertEqual(miss["试取"],"庚辰")

    def test_endpoint_is_experimental(self):
        board = whole_flow.present(self.fire,"庚申")
        self.assertEqual(board["裁决"],"未确立主次")
        self.assertEqual(board["源流与落点"]["较原局"]["留"],"减")
        self.assertTrue(board["源流与落点"]["分歧"])

    def test_rebuild_programs(self):
        self.assertEqual(freeze.run(),freeze.read("r55_frozen.json"))
        result = audit.run()
        self.assertEqual(result,freeze.read("r55_results.json"))
        self.assertEqual(result["代表运"]["全部"]["守原处"]["同冲弃"], [5,1,4])
        self.assertEqual(result["整段复核"]["全部"]["守原处"]["同冲弃"], [4,0,6])
        self.assertEqual(result["旧题回放"]["各法"]["恒选早"]["两侧平均同向率"], 0.5)

    def test_misaligned_truth_refused(self):
        data = freeze.read("r55_frozen.json")["记录"]
        keys = freeze.read("../kb/supplemental/periods_r55.json")
        with self.assertRaises(ValueError):
            audit.challenge(data,keys[::-1],[])

    def test_reception_has_known_counterexamples(self):
        post = audit.reception()
        self.assertEqual(post["本轮"]["整段"]["同冲弃"],[4,0,6])
        self.assertEqual([r["编号"] for r in post["逐盘"] if r["裁定"]["代表运"]=="冲"],
                         ["U02","U03"])

    def test_earlier_is_not_always_favored(self):
        with self.assertRaises(ValueError):
            freeze._order(self.soil,"辛酉","庚申")
        one_side = audit.summary([{"早较优":True, "裁定":{"某法":"同"}}])
        self.assertIsNone(one_side["某法"]["两侧平均同向率"])
