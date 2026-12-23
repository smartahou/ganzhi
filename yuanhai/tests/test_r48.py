"""R48 整盘推演、隔离读盘、参考标签与两种相反路径。"""
import json
import unittest

from yuanhai.engine import experimental_r48 as model, tuiyan, relations
from yuanhai.server import present_payload
from yuanhai.tools import r48_audit as audit, r48_read as reading


class TestWholeChart(unittest.TestCase):
    def test_two_wealth_worlds(self):
        a = model.assess("辛丑 丁酉 丁巳 丁未".split())
        b = model.assess("庚申 乙酉 丙申 丙申".split())
        self.assertEqual(a["主象"], b["主象"])
        self.assertEqual(a["主角"], "财")
        self.assertEqual((a["身"], b["身"]), ("旺", "弱"))
        self.assertEqual((a["状态"], b["状态"]), ("成立", "受阻"))

    def test_ties_and_mask(self):
        v = model.assess("戊子 丁巳 甲辰 丙寅".split())
        self.assertEqual(v["主象"], "欠定")
        self.assertEqual({x["象"] for x in v["并列首选"]}, {"食伤泄秀", "食伤生财"})
        self.assertEqual(v["所依"], "食伤")
        self.assertTrue(v["遮去证据后首选改变"])
        self.assertEqual(v["状态"], "成立")

    def test_two_paths_same_target(self):
        for e in relations.WUXING:
            self.assertEqual(relations.KE[e], relations.SHENG[relations.SHENG[e]])
        v = model.assess("庚子 戊寅 戊子 丁巳".split())
        all_paths = {(x["直接"], x["间接"]) for x in v["同一作用的两种解释"]}
        self.assertIn(("财克印", "财生杀，杀生印"), all_paths)
        self.assertIn(("杀克身", "杀生印，印生身"), all_paths)

    def test_stages_cannot_rewrite_natal(self):
        p = "己卯 丁卯 丙辰 壬辰".split()
        base = model.assess(p)
        series = model.assess(p, "癸亥", "庚申")
        for key in ("原局", "主象", "身", "所依", "并列首选", "同一作用的两种解释"):
            self.assertEqual(base[key], series[key])
        self.assertEqual([s["阶段"] for s in series["阶段"]], ["大运", "流年"])
        self.assertTrue(any(x["直接"] == "财克印" for x in series["阶段"][-1]["相对原局的路径变化"]))
        self.assertEqual(model.assess(p, year="庚申")["阶段"][0]["运"], None)

    def test_switch_question_without_rewriting_prediction(self):
        r = model.assess("己卯 丁卯 丙辰 壬辰".split(), "癸亥", "庚申")
        self.assertEqual([s["相对原局"] for s in r["阶段"]], ["平", "平"])
        alt = [s["若更换原局解释"]["官印相生"] for s in r["阶段"]]
        self.assertEqual([s["方向"] for s in alt], ["平", "损"])
        self.assertEqual(alt[0]["仅藏角色"], ["官"])
        self.assertIn("流年透干庚", alt[1]["阻力"])
        self.assertEqual(r["主象"], "枭印夺食")

    def test_no_leakage_into_strict_chain(self):
        chain = tuiyan.build_chain("庚申 乙酉 丙申 丙申".split())
        self.assertIn("整盘取象·实验假说", chain["narrative"])
        steps = {x["step"]: x["finding"] for x in chain["chain"]}
        self.assertEqual(steps["取格候选"]["实际成破"], "欠定")
        self.assertEqual(steps["用神·去留"]["局部取用裁决"]["实际用神"], "欠定")
        self.assertEqual(steps["用神·去留"]["整盘取象实验"]["状态"], "受阻")
        self.assertEqual(chain["whole_analysis"]["主角"], "财")

    def test_calendar_segments(self):
        args = {"date": "1525-05-28", "time": "10:00", "gender": "M", "liunian_year": 1562}
        view = present_payload(args)["presentation"]
        parts = view["annual_segments"]["运段"]
        self.assertEqual([v["整盘取象"]["阶段"][-1]["运"] for v in parts], ["戊寅", "丁丑"])
        args.update(dayun_index=3, liunian_year=1561)
        hyp = present_payload(args)["presentation"]["whole_analysis"]
        self.assertFalse(hyp["选运相交"])
        self.assertIn("仅作假设", hyp["摘要"])

    def test_reader_input_and_validation(self):
        source, a, b = next(audit._blind())
        self.assertEqual(set(source), {"序", "四柱", "十神", "运年"})
        self.assertEqual(reading.compare(source, a)["外部试读"], a)
        for change in ({"序": 2}, {"身": "吉"}, {"取象": ""}, {"运年": []}, {"反证": None}):
            with self.assertRaises(ValueError):
                reading.compare(source, dict(b, **change))
        for periods in (((None, None),), (("辛巳", "甲丑"),)):
            with self.assertRaises(ValueError):
                reading.packet(source["四柱"], periods)
        with self.assertRaises(ValueError):
            model.assess(source["四柱"][:3])

    def test_analogy_excludes_same_signature(self):
        bank = audit.compile_bank()
        self.assertTrue(all(set(x) == {"形", "重心"} for x in bank))
        for source, a, b in audit._blind():
            o = model.observe(source["四柱"])
            result = audit.analogy(o, bank)
            self.assertGreaterEqual(result["已排同形"], 1)
            self.assertLess(*result["相似度"])
            self.assertEqual(audit.analogy(o, [{"形": audit.signature(o), "重心": ["财"]}])["主角"], "欠定")

    def test_replay(self):
        data = audit.run()
        self.assertEqual(json.loads(audit.OUT.read_bytes()), data)
        x = data["原典对照"]
        self.assertEqual(len(x["逐例"]), 23)
        self.assertEqual(x["前两路AI相同"]["主角共同错"], 6)
        self.assertEqual(x["事后小标题"]["统计"], {"同向": 16, "冲突": 2, "不计": 5})
        self.assertEqual(x["两项召回"]["试读"]["物象"]["召回"]["任一"], 20)
        for name in ("物象", "功能", "目标", "结构"):
            table = x["分项"][name]
            self.assertEqual({k: sum(v.values()) for k, v in table.items()},
                             {"身": 10, "主角": 22, "状态": 19, "运年": 12})
        self.assertEqual(data["旧盘输出非准确率"]["总盘"], 118)
