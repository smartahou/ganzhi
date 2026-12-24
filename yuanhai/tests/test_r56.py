from datetime import date, time
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from yuanhai.engine import season_pair as pair, topic_chain
from yuanhai.tools import r56_freeze as frozen, r56_audit, r56_damage, r56_topic
from yuanhai.tools import r56_seal, r56_field_audit as field, r56_quality, r56_private, r56_early
from yuanhai.tools.r55_freeze import read


class Periods(TestCase):
    def test_seal(self):
        self.assertEqual(frozen.run(),read("r56_frozen.json"))
        self.assertEqual(r56_audit.run(),read("r56_results.json"))

    def test_swap(self):
        for s,r in zip(read("r56_second1.json")[::-1],read("r56_frozen.json")["记录"]):
            self.assertEqual(s["id"],r["id"])
            self.assertEqual(frozen.SWAP[s["选"]],r["各法"]["试读乙"])
            self.assertEqual(len(r["交叉"]),len(r["A"])*len(r["B"]))

    def test_order(self):
        p = read("r56_charts.json")[0]["pillars"]
        self.assertEqual(frozen.order(p,["己未"],["辛酉","庚申"])["先段"],"B")
        for a,b in (([],["辛酉"]),(["己未"],["己未"]),(["辛酉","己未"],["庚申"])):
            with self.assertRaises(ValueError):
                frozen.order(p,a,b)
        self.assertEqual(frozen.consensus(["A","弃"]),"弃")

    def test_no_labels_before_forecast(self):
        original = frozen.f.read
        def guarded(name):
            self.assertNotIn("periods_r56",name)
            return original(name)
        with patch.object(frozen.f,"read",guarded):
            frozen.run()

    def test_topics(self):
        self.assertEqual(r56_topic.predict(),read("r56_topic_frozen.json"))
        self.assertEqual(r56_topic.run(),read("r56_topic.json"))
        p = read("r56_charts.json")[2]["pillars"]
        self.assertEqual(topic_chain.trace(p,"家业","丙午")["缺环"],["木"])
        self.assertEqual(topic_chain.trace(p,"家业","壬寅")["三环可行"],[1,3,3,0])
        with self.assertRaises(ValueError):
            topic_chain.trace(p,"科举","壬寅")

    def test_opposite(self):
        result = r56_damage.run()
        self.assertEqual(result,read("r56_damage.json"))
        a,b = [r for r in result["逐盘"] if r["编号"] in ("R56-01","F03")]
        self.assertEqual(a["早"]+a["晚"],b["早"]+b["晚"])
        self.assertNotEqual(a["早较优"],b["早较优"])
        for row in (a,b):
            self.assertEqual(row["裁定"]["末环受克"],"同")


class Match(TestCase):
    def test_civil(self):
        d = date(2000,1,1)
        self.assertEqual(sum(v for _,v in pair.SLOTS),24)
        self.assertEqual(pair._local_clock(d,23),pair._local_clock(date(2000,1,2),0))
        self.assertNotEqual(pair._local_clock(d,22),pair._local_clock(d,23))
        for hour in range(24):
            ctx = pair.cal.pillars_from_datetime(2000,1,1,hour,0)
            self.assertEqual(pair._local_clock(d,hour),(ctx["day_gz"],ctx["hour_gz"]))

    def test_utc_calendar(self):
        d = date(1986,6,3)
        sample = pair.timed(d,time(18,20),2,[2008,2010])
        self.assertEqual(set(sample),{2008,2010})
        self.assertIsNone(pair._stable([(("a","b"),0,[]),(("a","c"),1,[])],2000))

    def test_season_swap(self):
        p = read("r56_charts.json")[0]["pillars"]
        a,b = ("辛酉","壬辰"),("己未","癸巳")
        self.assertEqual(pair.compare(p,a,b),{k:-v for k,v in pair.compare(p,b,a).items()})
        self.assertEqual(pair.compare(p,a,a)["留"],0)
        with self.assertRaises(ValueError):
            pair.compare(p,("甲子",),b)

    def test_error_stops_reveal(self):
        for module in (field,r56_early):
            with patch.object(r56_seal,"games",side_effect=AssertionError), patch.object(
                    r56_seal if module is field else module,"seal",return_value=({},[])):
                with self.assertRaises(ValueError):
                    module.run(Path("."))

    def test_unordered(self):
        record = dict(tourney_id="w",tourney_level="G",round="F",tourney_date="20000311",
                      winner_id="2",loser_id="1",score="6-2 6-1")
        with patch.object(r56_seal,"csvrows",return_value=[record,record]):
            self.assertEqual(list(r56_seal.games(Path("."),years=[2000])),[(2000,"1","2")])
            self.assertEqual(list(r56_seal.games(Path("."),True,[2000])),[(2000,"2","1")])
        for score in ("","W/O","6-2 RET","ABN","DEF"):
            self.assertFalse(r56_seal.eligible(dict(record,score=score)))

    def test_strict_scores(self):
        for score in ("6-2 6-1","6-7(1) 7-6(7) 9-7","6-2 2-6 [10-8]"):
            self.assertIsNone(r56_quality.suspect("20000311","3",score,"test"))
        for score in ("6-2 1-1","6-2 2-6","6-2 6-1 6-2","1-6 1-6"):
            self.assertTrue(r56_quality.suspect("20000311","3",score,"test"))
        self.assertTrue(r56_quality.suspect("20000339","3","6-2 6-2","test"))

    def test_fractions(self):
        self.assertEqual(field.direction([2,3],[4,6]),0)
        self.assertEqual(field.direction([2,3],[3,6]),-1)
        with self.assertRaises(ValueError):
            field.direction([1,0],[2,0])
        with self.assertRaises(ValueError):
            field.score([{"id":"a","首年":1998,"场次":[2,1]}],[(1998,"a","b")])

    def test_equal_people(self):
        panel = [{"id":key,"方向":{k:1 for k in ("留","达","错日达",*field.CONTROLS)},"实向":y}
                 for key,y in (("a",1),("a",1),("b",-1),("c",0))]
        x = r56_early.report(panel)
        self.assertEqual(x["人数"],2)
        self.assertEqual(x["各法"]["留"]["人均"],0)
        self.assertEqual(x["各法"]["留"]["删一人范围"],[-1,1])
        self.assertEqual(x["胜率相等"],1)

    def test_archive_counts(self):
        for name,key in (("r56_early","达"),("r56_field","留")):
            r = read(name+".json")
            for x in ([r["全部"]] if key=="达" else [r[k]["全部"] for k in ("有时刻","仅生日")]):
                for record in x["各法"].values():
                    self.assertEqual(sum(record["同反弃"]),x["计分"])
                    self.assertEqual(sum(record["早优"]),x["早优"])
                    self.assertEqual(sum(record["晚优"]),x["晚优"])


class Local(TestCase):
    def test_denominator(self):
        data = {"date":"2000-01-01","time":"12:00","gender":"F","year":2023}
        plan = r56_private.plan(data)
        self.assertFalse(set(plan)&set(data))
        rows = [{"年":2022,"交付":30,"验收":20,"结清":16,"完整":True},
                {"年":2023,"交付":50,"验收":30,"结清":18,"完整":True}]
        report = r56_private.check(plan,rows)
        self.assertEqual(report["结清件数变化"],2)
        self.assertEqual(report["主指标较高"],"前一年")
        self.assertEqual(report["验收量项"]+report["结清率项"],2)
        with self.assertRaises(ValueError):
            r56_private.plan(dict(data,actual=rows))
        with self.assertRaises(ValueError):
            r56_private.check(plan,rows[::-1])
        rows[1].update(验收=0,结清=0)
        self.assertIn("不可比",r56_private.check(plan,rows)["核对"])
        rows[1]["完整"] = False
        with self.assertRaises(ValueError):
            r56_private.check(plan,rows)
