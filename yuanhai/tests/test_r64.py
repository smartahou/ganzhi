"""R64 取格和强弱用书中依据核对。教学例不拿来计算命中率。"""
import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from yuanhai.engine import calendar as cal, heju, relations as rel
from yuanhai.engine.liang_basics import liang_basics
from yuanhai.tools import practice, r64_check


def read(s):
    return liang_basics(s.split())


class Patterns(unittest.TestCase):
    def test_exact_not_root_count(self):
        r = read("癸巳 庚申 壬子 戊申")["取格"]
        self.assertEqual(r["普通格排除"], ["年癸劫财"])
        self.assertEqual(r["首序所在组"], ["偏印"])
        self.assertEqual(r["透藏分组"], {"印": "偏印", "官杀": "七杀"})
        self.assertEqual([x["序"] for x in r["同字透藏"]], list("ABCCDD"))

    def test_same_element_is_not_same_stem(self):
        for s, visible, hidden in [("壬辰 甲辰 辛巳 壬辰", "月甲", "月辰乙"),
                                    ("乙酉 丙戌 辛酉 丙申", "时丙", "月戌丁")]:
            r = read(s)["取格"]
            self.assertFalse(r["同字透藏"])
            self.assertIn((visible, hidden), [(e["透"], e["藏"]) for e in r["同类异干"]])
            self.assertIn("待审", r["取格依据"])
        self.assertTrue(r["合会与四库"][0]["同日主"])
        self.assertIsNone(r["合会与四库"][0]["普通格候选"])
        r = read("己亥 甲戌 壬辰 庚戌")["取格"]
        self.assertEqual([(e["藏"], e["序"]) for e in r["同字透藏"]], [("年亥甲", "C")])
        self.assertEqual(r["透藏分组"], {"食伤": "食神"})

    def test_do_not_stop_at_first_root(self):
        r = read("己丑 乙亥 丙子 戊子")["取格"]
        self.assertEqual(r["首序所在组"], ["伤官"])
        self.assertIn("主次待辨", r["取格依据"])
        q, = r["合会与四库"]
        self.assertTrue(q["含月支"])
        self.assertEqual(q["普通格候选"], "七杀")
        self.assertEqual(q["可用柱位"], ["年丑", "月亥", "日子", "时子"])
        self.assertEqual(q["同五行透出"], [])

    def test_four_stores_and_paired_stems(self):
        r = read("己丑 戊辰 甲戌 辛未")["取格"]
        self.assertEqual(r["合会与四库"][0]["普通格候选"], "偏财")
        self.assertEqual(r["透藏分组"]["财"], "偏财")
        self.assertEqual({x["十神"] for x in r["同字透藏"] if x["类"] == "财"}, {"偏财", "正财"})
        self.assertFalse(read("己丑 戊辰 甲戌 庚午")["取格"]["合会与四库"])

    def test_three_views_of_one_chart(self):
        r = read("甲申 丙寅 己巳 庚午")["取格"]
        self.assertEqual(r["首序所在组"], ["正印"])
        self.assertEqual({(x["透"], x["十神"], x["序"]) for x in r["同字透藏"]},
                         {("年甲", "正官", "B"), ("月丙", "正印", "A"),
                          ("月丙", "正印", "C"), ("时庚", "伤官", "D")})

    def test_cross_book(self):
        for s, top in [("辛卯 丙申 戊申 壬子", ["偏财"]), ("壬辰 壬子 丙午 己亥", ["七杀"]),
                       ("癸未 甲子 丙寅 丁酉", ["正官"]), ("庚寅 丙戌 庚辰 庚辰", ["七杀"])]:
            self.assertEqual(read(s)["取格"]["首序所在组"], top)
        self.assertCountEqual(read("辛卯 己亥 癸酉 乙卯")["取格"]["首序所在组"], ["偏印", "食神"])

    def test_malformed(self):
        for p in ["甲申丙寅己巳庚午", ["甲申"]*3, ["甲丑"]*4]:
            with self.assertRaises(ValueError):
                liang_basics(p)


class Strength(unittest.TestCase):
    def test_simple_positions(self):
        for s, expect in [("乙丑 甲申 庚辰 己卯", (["月申"], [], [])),
                          ("己未 丙寅 甲子 己巳", (["月寅"], [], [])),
                          ("甲子 丁卯 壬午 甲辰", ([], ["年子"], [])),
                          ("己丑 丙寅 庚申 壬午", ([], ["日申"], [])),
                          ("甲子 壬申 丙午 丙申", ([], ["日午"], ["时丙"])),
                          ("甲子 丁卯 丙子 丙申", ([], [], ["月丁", "时丙"]))]:
            g = read(s)["强弱"]
            self.assertEqual(tuple(g["单式"][k] for k in ("得令", "得地", "得党")), expect)
        self.assertFalse(g["藏比劫根"])

    def test_hidden_and_branch_are_separate(self):
        a = read("己未 丙寅 甲子 庚午")["强弱"]
        b = read("己未 丙寅 甲子 己巳")["强弱"]
        self.assertEqual(a["藏比劫根"], ["年未乙", "月寅甲"])
        self.assertEqual(a["单式"], {"得令": ["月寅"], "得地": [], "得党": []})
        for r in (a, b):
            self.assertEqual([x["方向"] for x in r["复式逐位"]], list("损损损助助损损"))
        self.assertEqual(a["复式逐位"][1]["关系"], "我克耗")
        self.assertEqual(a["复式逐位"][5]["关系"], "克我")
        self.assertEqual(b["复式逐位"][5]["关系"], "我克耗")

    def test_month_and_hour_including_earth(self):
        # 以合法单柱做位置探针，不当作出生时刻。
        for g, expected in zip(cal.GAN, ["寅卯"]*2+["巳午"]*2+["巳午辰戌丑未"]*2+["申酉"]*2+["亥子"]*2):
            day = next(x for x in cal.JIAZI if x[0] == g)
            for gz in cal.JIAZI[:12]:
                r = liang_basics([gz, gz, day, gz])["强弱"]["单式"]
                self.assertEqual(bool(r["得令"]), gz[1] in expected)
                self.assertEqual("时"+gz[1] in r["得地"], gz[1] in expected)


class Reading(unittest.TestCase):
    def test_archive(self):
        summary = r64_check.replay()
        self.assertEqual(summary["四柱去重"], 78)
        self.assertEqual(sorted(summary["分布"].values()), [3, 3, 5, 67])
        b = {x["例号"][0]: x["另见"] for x in summary["并见"]}
        self.assertEqual(b["R57/S06"]["同五行透出"], ["时甲"])
        self.assertEqual(b["R58/Q11"]["涉及六冲"], ["寅申"])
        self.assertEqual(b["R59/B4"]["同五行透出"], [])
        self.assertEqual(b["R59/B4"]["涉及六冲"], [])

    def test_hour_constraints(self):
        r = r64_check.coupled_hours()
        self.assertEqual(r["日干与支组"], 48)
        self.assertEqual(set(r["该行透时必带冲"]), {"庚日寅卯辰", "丙日申酉戌", "乙日亥子丑", "庚日亥子丑"})
        self.assertEqual(r["该行透时必带冲"]["丙日申酉戌"], {"庚寅": ["寅申"], "辛卯": ["卯酉"]})
        self.assertEqual(r64_check.hour_options("丙", "亥子丑", "水"), {"壬辰": [], "癸巳": ["巳亥"]})

    def test_hour_enumeration_against_calendar(self):
        # 独立按历法取时。日期只作计算探针，取地支时段中点。
        for i in range(10):
            slots = [cal.pillars_from_datetime(1982, 9, 10+i, h) for h in range(0, 24, 2)]
            day = slots[0]["day_gz"][0]
            for table in (heju.SANHE, heju.SANHUI):
                for group, elem in table.items():
                    hours = r64_check.hour_options(day, group, elem)
                    self.assertEqual(set(hours), {s["hour_gz"] for s in slots
                                                   if rel.ELEM_OF_GAN[s["hour_gz"][0]] == elem})
                    for gz, conflicts in hours.items():
                        self.assertEqual(bool(conflicts), cal.ZHI[(cal.ZHI.index(gz[1])+6) % 12] in group)
            if i == 0:
                self.assertEqual([slots[-1][x+"_gz"] for x in ("year", "month", "day", "hour")],
                                 "壬戌 己酉 丙申 己亥".split())

    def test_search_and_cli(self):
        for topic, page in [("立春", "023"), ("己丑乙亥丙子戊子", "048"), ("夫星入库", "069")]:
            hits = practice.find(["子平基础概要", topic])
            self.assertTrue(any("liang_basics_"+page in t["文件"] for t in hits["主题"]))
        f = io.StringIO()
        with patch.object(practice, "_load", side_effect=AssertionError), redirect_stdout(f):
            practice.main("liang 乙酉 丙戌 辛酉 丙申".split())
        self.assertIn("待审", json.loads(f.getvalue())["取格"]["取格依据"])
