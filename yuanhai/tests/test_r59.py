"""R59 原书、推断、真实回话与未问事项要分开。"""
import unittest

from yuanhai.engine import human_context, reading_methods
from yuanhai.tools import r59_audit, r59_read
from yuanhai.tools.r55_freeze import read


class TestPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = r59_audit.run()

    def test_reproducible(self):
        self.assertEqual(self.r,read("r59_results.json"))
        self.assertEqual((self.r["四柱数"],self.r["材料组数"]),(21,19))
        self.assertEqual(len(self.r["方法"]),14)
        self.assertEqual(r59_read.book("B1")["分项核对"],r59_read.book("B2")["分项核对"])

    def test_blind_followup(self):
        a,b = self.r["揭页前两问"]
        self.assertEqual((a["例"],b["例"]),("S1","S2"))
        self.assertEqual({a["直接答复"],b["直接答复"]},{"未回答"})
        self.assertEqual(a["只另知"][0]["事项"],"异地工作")
        self.assertEqual(b["只另知"][0]["何时"],"过去")

    def test_same_element(self):
        self.assertEqual(self.r["同五行与同干有别"],["B3","B4","W1","S3","S4","D6"])
        self.assertEqual(self.r["逐例位置"]["W1"]["同五行"],["月支丑藏辛"])
        self.assertFalse(self.r["逐例位置"]["W1"]["同干"])

    def test_years(self):
        v = self.r["创业逐年"]
        self.assertEqual(v["全部创业年份"],{"符合":[1997,2000,2009],"不合":[1994]})
        self.assertEqual(v["仅再次创业"]["不合"],[])
        self.assertEqual(v["有冲而未叙的年份"],[1995])
        self.assertEqual([x["所问"] for x in v["分事"] if x["年"]==1997],["起办","销售","股东"])
        self.assertEqual([x["年"] for x in v["分事"] if x["岁冲原支"]],[1996,2007,2008])

    def test_author_is_not_inferred_from_book(self):
        for key,who in (("D3","王永成"),("D5","戴理宏")):
            self.assertIn(who,r59_read.book(key)["书例"]["paper"])

    def test_missing_does_not_mean_never(self):
        self.assertTrue({"B1","D6"}<=set(self.r["方法"]["财不见"]["同条件各盘"]))
        self.assertEqual(self.r["逐项核对"]["B1"][0]["对照"],"相反")
        self.assertEqual(self.r["逐项核对"]["B1"][-1]["对照"],"未回答")

    def test_published_chart_discrepancy(self):
        self.assertIn("偏财@月干辛",self.r["逐例位置"]["D1"]["明干"])
        self.assertIn("偏财@年干甲",self.r["逐例位置"]["S4"]["明干"])

    def test_same_question_on_anonymous_chart(self):
        example = r59_read.book("B4")
        data = r59_read.run({"四柱":example["书例"]["pillars"]})
        self.assertEqual(data["位置"]["财局实支齐"],["申酉戌三会"])
        self.assertEqual(data["可回查"],example["可回查"])
        self.assertNotIn("书例",data)
        self.assertNotIn("分项核对",data)
        self.assertNotIn("会财未透",reading_methods.match("壬戌 己酉 丙申 庚寅".split())[1])

    def test_bad_input(self):
        for data in ({"四柱":[]},{"姓名":"无"},{"四柱":["甲子"]*4},{"记录":[],"核对":[]}):
            with self.assertRaises(ValueError):
                r59_read.run(data)
        with self.assertRaises(ValueError):
            r59_read.book("unknown")


class TestContext(unittest.TestCase):
    def setUp(self):
        self.claim = dict(谁="本人",何时="当年",事项="取得报酬",假设="是")
        self.fact = dict(谁="本人",何时="当年",事项="取得报酬",回答="是",所据="来人回话")

    def test_three_dimensions(self):
        for override in (dict(谁="公司"),dict(何时="过去"),dict(事项="签订合同")):
            check = human_context.compare(self.claim,[dict(self.fact,**override)])
            self.assertEqual(check["对照"],"未回答")
            self.assertEqual(len(check["不采用"][0]["排除理由"]),1)

    def test_no_backfill(self):
        for tag in ("解释","设问"):
            result = human_context.compare(self.claim,[dict(self.fact,所据=tag)])
            self.assertEqual(result["对照"],"未回答")
        self.assertEqual(r59_read.book("D2")["分项核对"][0]["可对读"][0]["来源"],"原已知道")
        self.assertEqual(r59_read.book("S4")["分项核对"][0]["可对读"][0]["来源"],"后来信中提及")

    def test_new_reply_changes_what_is_known(self):
        card = r59_read.cards()["D1"]
        self.assertEqual(r59_read.run(card)[1]["对照"],"未回答")
        # 合成答复，不加入书例。
        card["记录"].append(dict(谁="合伙人",何时="合作时",事项="主持经营",回答="否",所据="来人回话"))
        self.assertEqual([o["对照"] for o in r59_read.run(card)],["同向","相反"])

    def test_conflicting_replies(self):
        other = dict(self.fact,回答="否",所据="旁人补述")
        self.assertEqual(human_context.compare(self.claim,[other])["对照"],"相反")
        self.assertEqual(human_context.compare(self.claim,[self.fact,other])["对照"],"说法冲突")

    def test_invalid_reply(self):
        for override in (dict(所据="猜"),dict(何时=" "),dict(回答="似乎")):
            with self.assertRaises(ValueError):
                human_context.compare(self.claim,[dict(self.fact,**override)])
