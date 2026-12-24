"""R57 讲例的可复算中间步骤，不以作者断语作现实标签。"""
from unittest import TestCase
from unittest.mock import patch

from yuanhai.engine import practice_reading as m, tuiyan
from yuanhai.server import present_payload
from yuanhai.tools import r57_read, r57_audit
from yuanhai.tools.r55_freeze import read


class Reading(TestCase):
    tofu = "乙未 己卯 丁丑 庚戌".split()
    lecture = "庚午 庚辰 壬辰 壬寅".split()
    steps = "辛巳 壬午 癸未 甲申 乙酉 丙戌 丁亥".split()

    def test_ren_versus_lu(self):
        rows = m.read("甲申 丙子 壬寅 辛亥".split())
        self.assertEqual(rows["财从何出"]["财透"],["月干丙"])
        self.assertFalse(rows["财从何出"]["月支藏财"])
        self.assertIn("年干甲",rows["生财与牵制"]["食伤"])

    def test_wealth_hidden(self):
        row = m.read("戊午 壬戌 丙申 癸巳".split())["财从何出"]
        self.assertFalse(row["财透"])
        self.assertIn("日支申藏庚",row["各支所藏财"])
        self.assertIn("时支巳藏庚",row["各支所藏财"])

    def test_month_contains_not_necessarily_visible(self):
        r = m.read("辛卯 辛丑 戊辰 戊午".split())["财从何出"]
        self.assertEqual(r["月支藏财"],["月支丑藏癸"])
        self.assertFalse(r["月本气为财"])
        self.assertFalse(r["月藏财同干透"])
        self.assertTrue(m.read("丁丑 己酉 丙午 己丑".split())["财从何出"]["月本气为财"])
        self.assertEqual(m.read("甲午 乙亥 庚辰 己卯".split())["财从何出"]["月藏财同干透"],["年干甲"])

    def test_tofu(self):
        row = m.read(self.tofu,"乙亥","辛未")
        self.assertTrue(row["分段另读"]["前受制后另有来路"])
        self.assertEqual(row["分段另读"]["日藏财与时财仅同类"],["时干庚"])
        self.assertEqual(row["运岁复查"]["日支藏财干"],["辛"])
        annual = row["运岁复查"]["层次"][-1]
        for k in ("引出日藏财","冲日支财库","重见原局冲日支之字"):
            self.assertTrue(annual[k])
        for gz,key in (("己未","引出日藏财"),("辛丑","冲日支财库")):
            self.assertFalse(m.read(self.tofu,"乙亥",gz)["运岁复查"]["层次"][-1][key])

    def test_luck_does_not_rewrite_chart(self):
        natal = m.read(self.tofu)
        timed = m.read(self.tofu,"乙亥","辛未")
        for key in ("分段另读","财从何出","生财与牵制","到手前后","夹拱假设"):
            self.assertEqual(natal[key],timed[key])

    def test_shao_three_layers(self):
        p = "戊戌 壬戌 壬戌 丙午".split()
        natal,luck,year = m.read(p,"甲子","丙寅")["运岁复查"]["层次"]
        self.assertEqual(luck["干的十神"],"食神")
        self.assertEqual(year["干的十神"],"偏财")
        self.assertEqual(year["本层新齐"],["寅午戌三合"])
        self.assertFalse(luck["本层新齐"])
        self.assertFalse(natal["财局实支齐"])
        self.assertFalse(m.read(p,"丙寅","戊寅")["运岁复查"]["层次"][-1]["本层新齐"])

    def test_clash_retained(self):
        r = m.read("甲辰 甲戌 甲寅 壬申".split())["到手前后"]
        self.assertIn("未到",r["收支待核"][0]["先问"])
        route = r["财格中比劫的复核条件"]["食伤"]
        self.assertEqual(route["借夹才齐"],["寅午戌三合"])
        self.assertFalse(route["实支齐"])

    def test_real_and_virtual(self):
        r = m.read(self.lecture,"癸未","丁酉")
        self.assertEqual([x["夹支"] for x in r["夹拱假设"]],["巳","卯"])
        _,luck,year = r["运岁复查"]["层次"]
        self.assertFalse(luck["财局实支齐"])
        self.assertEqual(luck["须借夹支才齐"],["巳午未三会"])
        self.assertEqual(year["天合地合"],["日壬辰"])
        self.assertEqual(year["冲所夹支"],["卯"])
        self.assertFalse(year["冲原支"])

    def test_repeated_output_and_hidden_wealth_are_separate(self):
        p = "戊子 丁巳 甲辰 丙寅".split()
        first = m.read(p,None,"丙午")["运岁复查"]["层次"][-1]
        second = m.read(p,None,"戊申")["运岁复查"]["层次"][-1]
        self.assertEqual(first["同干原透"],["时丙"])
        self.assertFalse(first["引出月藏财"])
        self.assertTrue(second["引出月藏财"])

    def test_sources_and_results(self):
        rows = r57_audit.run()
        self.assertEqual(rows,read("r57_results.json"))
        self.assertEqual(rows["陆氏分段"]["两项同时成立"],[1991])
        self.assertEqual(rows["不同四柱"],18)

    def test_late_hour(self):
        rows = m.career(self.lecture,self.steps)
        self.assertEqual(rows[-3]["天合地合"],["月庚辰"])
        self.assertEqual(rows[-2]["冲原支"],["月庚辰","日壬辰"])
        self.assertEqual(rows[-1]["天合地合"],["时壬寅"])
        later = m.career(self.lecture[:3]+["癸卯"],self.steps)
        self.assertFalse(later[-1]["天合地合"])

    def test_cli(self):
        data = {"四柱":self.lecture,"运序":self.steps,"问":"事业"}
        self.assertIn("乙酉","".join(r57_read.run(data)["面谈提纲"]))
        for extra in ({"经历":"成功"},{"运序":self.steps[::-1]},{"问":"金额"},
                      {"四柱":self.lecture[:3]+["壬卯"]},{"流年":"壬丑"}):
            with self.assertRaises(ValueError):
                r57_read.run({**data,**extra})

    def test_strict_isolation(self):
        first = tuiyan.build_chain(self.tofu)
        self.assertEqual(first.pop("practice_reading"),m.read(self.tofu))
        with patch.object(m,"read",return_value={}):
            alt = tuiyan.build_chain(self.tofu)
        alt.pop("practice_reading")
        self.assertEqual(alt,first)

    def test_segments(self):
        data = {"date":"1525-05-28","time":"10:00","gender":"M","liunian_year":1562}
        view = present_payload(data)["presentation"]
        for r in view["annual_segments"]["运段"]:
            self.assertEqual(r["讲例复核"],m.read(view["pillars"],r["大运"],view["year_gz"]))
        other = present_payload({**data,"liunian_year":1561,"dayun_index":3})["presentation"]
        self.assertIn("仅作假设",other["practice_reading"]["选运说明"])
