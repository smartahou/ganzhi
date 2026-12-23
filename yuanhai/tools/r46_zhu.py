"""朱举人同盘前后运年。运行 python -B -m yuanhai.tools.r46_zhu。

时间与事由来自评注，程序不从事由推断食伤的实际制力。史料核对离线登记。
"""
import json
from datetime import date

from yuanhai.engine import calendar as cal, dayun, experimental_r44 as r44, experimental_r45 as r45
from yuanhai.engine import canggan, heju, shishen
from yuanhai.tools import r44_audit, r45_calendar
from yuanhai.tools.r43_calendar import YEAR_DAYS


def _source():
    case = dict(r45_calendar._sources())["R10S-02"]
    if (case["pillars"] != "乙酉 辛巳 乙卯 辛巳".split()
            or (case["luck"], case["year"]) != ("丁丑", "壬戌")):
        raise ValueError("朱举人例变化，须重核前后阶段")
    return case


def _stamp(jd):
    # sxtwl 的民用日期在 1582 年以前为儒略历。这里统一用推算格里历，分钟截尾。
    jdn = int(jd + .5)
    h, m = divmod(int((jd + .5 - jdn) * 1440), 60)
    return f"{date(*cal.greg_from_jdn(jdn)).isoformat()} {h:02}:{m:02}"


def _segment(ctx, step, target):
    windows = r44.intersecting_years(ctx["jd_birth"], step, YEAR_DAYS)
    part = next((w for w in windows if w["流年"] == target), None)
    if not part:
        return None
    y = part["公历年"]
    start, end = part["起点"], part["终点"]
    return {"年": y, "运": step["ganzhi"], "起": _stamp(start), "止": _stamp(end),
            "天数": round(end - start, 3),
            "整年": start == cal._lichun_jd_of_year(y) and end == cal._lichun_jd_of_year(y + 1)}


def _dates(pillars, seq, gender):
    # 每个生日独立复算三次，前后运必须来自同一出生时刻。
    for birth, h, ctx in r44_audit._births(pillars):
        row = {"生日": date(*birth).isoformat(), "转丁丑时刻": {}}
        for clock in ((h - 1, 0), (h, 0), (h, 59)):
            v = ctx if clock == (h, 0) else cal.pillars_from_datetime(*birth, *clock)
            if [v[k + "_gz"] for k in ("year", "month", "day", "hour")] != pillars:
                raise ValueError("巳时样点跨越柱界")
            steps = dayun.dayun_full(v, *birth, *clock, gender, 4)["steps"]
            if [s["ganzhi"] for s in steps] != seq:
                raise ValueError("运序不合")
            jd = v["jd_birth"] + steps[3]["start_age"] * YEAR_DAYS
            row["转丁丑时刻"]["%02d:%02d" % clock] = _stamp(jd)
            if clock == (h, 0):
                row["乙卯科"] = _segment(v, steps[2], "乙卯")
                row["壬戌年"] = _segment(v, steps[3], "壬戌")
        yield row


def _structures(pillars):
    for d, y in ((None, None), ("戊寅", None), ("戊寅", "乙卯"),
                 ("丁丑", None), ("丁丑", "壬戌")):
        stage = r45.assess(pillars, d, y)["分层"][-1]
        columns = dict(zip("年月日时", pillars))
        if d:
            columns["大运"] = d
        if y:
            columns["流年"] = y
        out, details = [], {}
        branches = {gz[1] for gz in columns.values()}
        for position, gz in columns.items():
            stems = [("透干", gz[0])] + [(h["qi"], h["stem"]) for h in canggan.hidden_of(gz[1])]
            items = {}
            for qi, s in stems:
                god = "日主" if (position, qi) == ("日", "透干") else shishen.ten_god(pillars[2][0], s)["name"]
                items[qi] = s + god
                if god in r44.OUTPUT:
                    out.append(position + qi + s)
            details[position] = {"柱": gz, **items}
        yield {"运": d, "年": y, "各柱": details, "杀": stage["杀"],
               "三合齐支": ["".join(g) for g in heju.SANHE if set(g) <= branches],
               "全部食伤": out, "新增食伤": [s for s in out if s.startswith(stage["阶段"])],
               **{k: stage[k]["制源"] for k in r45.READINGS}}


def run():
    source = _source()
    p = source["pillars"]
    named = ["戊寅", source["luck"]]
    (direction, world), = [(k, w) for k, w in dayun.implied_world(*p[:2], named).items()
                           if w["全部命中"]]
    seq = world["运序列"][:4]
    if seq[2:] != named:
        raise ValueError("原文两运并非连续第三、四步")
    rows = list(_dates(p, seq, "M" if world["性别"] == "男" else "F"))
    both = [r for r in rows if r["乙卯科"] and r["壬戌年"]]
    years = {r["乙卯科"]["年"] for r in both}
    return {
        "出处": {"库号": "R10S-02", "页面": source["source"], "定位": source["locator"],
               "前运补录": "行戊寅运，乙卯科中式", "后运": "行丁丑，是巳酉丑会金局，乃杀重，壬戌年不禄",
               "参校": "https://taoly.app/library/bazi/yuan-hai-zi-ping/075/",
               "异文页": "https://www.ichingtrilogy.com/post/yuan-hai-zi-ping-02-xi-ji-pian/",
               "异文": "繁体转录第119至121行从王章明例直接转戊日午月，未列朱例。不能据此判哪一版增删。",
               "层次": "《喜忌篇》释例，电子整理本，转录可能同源。眉批与例断分列，未据影印定字。"},
        "四柱": p, "方向": direction, "运序": seq, "历日": rows,
        "同时相容": len(both), "双整年": sum(r["乙卯科"]["整年"] and r["壬戌年"]["整年"] for r in both),
        "明代乡试有榜年": sorted(years & {1555, 1615}),
        "史料对照": [
            {"来源": "《广东通志·选举志》嘉靖三十四年、万历四十三年乙卯乡试榜",
             "网址": "https://www.shidianguji.com/book/HY4785/chapter/1mbcmmdm4ub6u",
             "核对": "1555、1615年有乙卯乡试记录。未据此认定朱举人的籍贯、姓名或卒年。"},
            {"来源": "周春健《明初科举兴废与经学嬗变》", "网址": "https://www.aisixiang.com/data/135214.html",
             "核对": "1375年在洪武六年停科至十五年复设之间，与常规乡试中式不合。"},
            {"来源": "《元史》卷八十一选举志", "网址": "https://zh.wikisource.org/wiki/元史/卷081",
             "核对": "1315年为延祐二年廷试，乡试在上一年。乙卯科若指科次，不能径定乡试中式也在乙卯年。"}],
        "结构": list(_structures(p)),
        "口径": "850–1619年出生，巳正10:00，北京时推算格里历，立春换年，三日一岁，起运保留三位小数，"
              "每年365.2422日。交集左闭右开，显示至分钟。另取09:00、10:59看换运变动。"
              "未假定考试或事件月日。唐宋候选未据取士制度排除，明代榜年只作条件检验。",
        "限制": "同一旧盘补一个阶段。戊寅之寅中丙可列候选，原文未指明制杀。丁丑运透食神仍言杀重，"
              "杀重不等于制伏不足。藏干气位采用项目推导，三合只检齐支。历日相容不证明史实。"}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
