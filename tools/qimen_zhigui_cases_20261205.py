# -*- coding: utf-8 -*-
"""《奇门旨归》卷三十八占验课：结构化案例与纪日/定局复核（2026-12-05）

只做三件事：
1) 把卷38的25条占验课转成结构化输入（农历日期、时辰、日/时干支、所载局数、主客/用神、断语、应验）；
2) 用 sxtwl 从农历日期独立复算公历、日干支、时干支，核对原载干支（GATE-CHRONO）；
3) 用现有超接/拆补定局程序核对所载局数（定局层，不重排时盘）。
输出：research/qimen_zhigui_cases_20261205.json
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import sxtwl
from qimen_core import state, day_gz, jdn, TERM_NAME  # noqa
from qimen_chaijie_v2_20261205 import state_v2  # noqa

B = list("子丑寅卯辰巳午未申酉戌亥")
G = list("甲乙丙丁戊己庚辛壬癸")

# (id, 年号, 公历年, 农历月, 农历日, 时支, 载日干支, 载时干支, 遁, 局, 主/客或体用, 断语要点, 应验)
CASES = [
    ("QZG-01", "咸丰癸丑", 1853, 9, 3, "申", "乙巳", "甲申", "阴", 4,
     "符使同泊坤；天庚加地庚，庚为贼", "贼势猖狂，城为所踞", "城陷（数定）"),
    ("QZG-02", "乙卯", 1855, 5, 9, "辰", "庚午", "庚辰", "阳", 3,
     "值符（客）泊中加地庚；值使（我）泊坎受克；杜门；天庚加地丙", "飞宫格凶不可当；太白入荧，白入荧兮贼即来；主宫不吉", "城为贼陷，屠戮一空"),
    ("QZG-03", "光绪乙亥", 1875, 12, 17, "巳", "庚辰", "辛巳", "阳", 2,
     "值符（我）泊中坐太阴，天丙暗伏；值使同伤门（敌）泊坎受中五土克", "吉无不利；战胜攻取", "出门有功"),
    ("QZG-04", "丙子", 1876, 1, 14, "申", "丙午", "丙申", "阳", 2,
     "值符（我）泊离，辛加丙天地合，戊加丙青龙回首；值使同伤门（敌）泊中，乙加辛龙逃走", "利客不利主；拔塞攻卡往无不利", "以数十人袭破卡"),
    ("QZG-05", "丙子", 1876, 1, 21, "卯", "癸丑", "乙卯", "阳", 8,
     "值符泊兑；丁奇同辅星临开门（应验神符经第五十六局）", "豹变南山，出师大胜捷，无往不利", "出师大胜"),
    ("QZG-06", "丙子", 1876, 1, 22, "酉", "甲寅", "癸酉", "阳", 5,
     "值符同禽星戊仪泊坎，坐太常", "天禽主宰，戊为十干之首，主帅在天；攻克无不利", "攻克无不利"),
    ("QZG-07", "甲申", 1884, 4, 4, "辰", "戊申", "丙辰", "阳", 8,
     "符使同杜门天辅泊乾，坐丙奇太阴，天丙飞伏；癸仪加地丙克入", "丙丁月不利，腊月丁丑尤甚；武官以杜门为官星，符使同临；乾为首，天辅文星，太阴吉神", "法夷败；补授广西提督、太子少保"),
    ("QZG-08", "甲申", 1884, 4, 4, "卯", "戊申", "乙卯", "阳", 8,
     "值符泊兑，坐六合乙奇；值使同杜门芮星泊中，九地加螣蛇，辛加丁，乙奇飞伏", "战有功；九地主土地；螣蛇虚花耗散，中五寄宫，甫报捷而卒于军；乙奇伏局外", "战有功，伤发卒于军"),
    ("QZG-09", "甲申", 1884, 4, 2, "辰", "丙午", "壬辰", "阳", 8,
     "五不遇（时干克日干）；值符同杜门泊震，壬水生之，太阴照之，天蓬飞临生木；天庚飞临但气泄", "两载未接仗；但须防堵不必交锋；天丙暗伏，终吉", "后充总统，授柳庆镇"),
    ("QZG-10", "甲申", 1884, 10, 3, "申", "甲戌", "壬申", "阴", 3,
     "时干壬为值符（主）泊艮；时支乙为值使（兵）泊巽；巽木克艮土；惊门克星，星克宫；白虎坐地；九天到", "惊疑反复、口舌凶残；凶不在外人而在主帅飞临；应乙酉日，自壬申顺数十四", "马厂兵勇遣散滋事，杀十四人"),
    ("QZG-11", "乙酉", 1885, 1, 30, "酉", "庚午", "乙酉", "阳", 7,
     "值符同中门天英泊乾，庚加乙克入；值使同景门天辅泊坎，门受克；勾陈加螣蛇；乙奇暗伏加辛，龙逃走", "暗伤不能免；应酉日时，龙逃走亦在辛", "盛庆绂革职降教授"),
    ("QZG-12", "乙酉", 1885, 2, 3, "午", "癸酉", "庚午", "阳", 7,
     "符使同泊兑，癸加戊天地合；开门官星同天心辛仪泊坎生宫；六合、乙奇同临", "得奇得门得星得神，全吉；坎为内界应速；应午日时", "二十四日甲午补授安仁县"),
    ("QZG-13", "丙戌", 1886, 9, 16, "午", "丙午", "甲午", "阴", 3,
     "符使同泊离，辛加辛同临己；开门官星泊乾，六合加六合，丁奇加丁奇", "至吉；乾西北，应西北缺且速；丁奇应丁日时", "次日丁未署荆州府"),
    ("QZG-14", "丁亥", 1887, 4, 17, "巳", "甲戌", "己巳", "阳", 7,
     "值符同伤门泊兑，门受宫克，坐螣蛇；值使同惊门泊震，门迫，勾陈飞临；壬加癸生宫，己暗克；太常吉神", "暗中勾绞惊疑；本年平安，终难全吉；壬与丁合化，己为值使", "次年四月丁巳开缺送部引见"),
    ("QZG-15", "丁亥", 1887, 4, 8, "巳", "乙未", "辛巳", "阳", 5,
     "天芮病神泊巽受宫克；天辛暗伏加乙成虎猖狂；年命日干庚同死门飞入离，庚被火克，门受火生", "病减而终不吉", "初八至十一大减，十二日酉时逝"),
    ("QZG-16", "戊子", 1888, 9, 3, "酉", "辛亥", "丁酉", "阴", 7,
     "值符主考、值使帘官、辛日干士子、丁奇文章同聚坎一宫；杜门天辅同临", "全美格；杜门属四，受坎生，应中四人", "中四人（第二、第六、散榜二）"),
    ("QZG-17", "戊子", 1888, 9, 7, "戌", "乙卯", "丙戌", "阴", 9,
     "值符主考泊坤，庚加丙太白入荧伏干格；值使帘官泊中，坐太阴乙奇；丙值符暗伏", "中则定有；中五半阴半阳，只中副榜", "仅中副榜一人"),
    ("QZG-18", "己丑", 1889, 3, 7, "巳", "壬子", "乙巳", "阳", 4,
     "值符泊震，乙奇升殿得禄，天壬生之；值使泊离，乙奇暗伏生宫，震木生离火", "符使相生，木火通明，官星显耀，升迁不次；乙为日奇应太阳", "是日巳时太阳大现；升迁应验"),
    ("QZG-19", "庚寅", 1890, 10, 1, "辰", "丁酉", "甲辰", "阴", 6,
     "甲辰遁壬，符使同伏坤，受死门芮星重重土克", "卒于官之象", "十二月初四戊辰时卒于署"),
    ("QZG-20", "庚寅", 1890, 12, 4, "辰", "己亥", "戊辰", "阳", 8,
     "值符泊艮内界，戊加戊；值使泊震内界，壬加壬；开门官星泊坎内界秉令，太阴加太阴；庚加庚助开门；丙奇暗伏", "福力猛速；官星显", "黄藩台是时病故出缺，次日升署藩篆"),
    ("QZG-21", "壬辰", 1892, 7, 7, "酉", "壬辰", "己酉", "阴", 7,
     "值使泊兑，辛加壬，天辛秉；天芮胎神泊中，癸仪螣蛇同临", "辛亥时必生；癸阴、螣蛇阴神，应是女喜", "亥正生女"),
    ("QZG-22", "壬辰", 1892, 7, 9, "卯", "甲午", "丁卯", "阴", 1,
     "值使泊兑，壬加辛；天庚在坤加乙", "初十乙未辛巳时必过；庚格临乙，值使在辛", "初十巳正到；罗氏通书作阴九局，讹"),
    ("QZG-23", "乙酉", 1885, 8, 8, "辰", "己卯", "戊辰", "阴", 9,
     "值符在离；值使同景门泊中，太阴照；庚格在兑，天地同临比和", "本日庚午时必到", "午时果到"),
    ("QZG-24", "乙酉", 1885, 3, 20, "未", "己未", "辛未", "阳", 8,
     "值使泊乾，生门飞临乾；勾陈加九地", "体圆色白，外白内黄，物有相连", "碗盖盛鸡卵"),
    ("QZG-25", "光绪庚辰", 1880, 9, 14, "寅", "己卯", "丙寅", "阴", 3,
     "值符（主）泊中，戊加丙青龙回首，九地；值使（贼）泊坎，宫受我克，庚坐地，白虎同伤门，丙暗伏加庚成荧入白", "全吉；荧入白兮贼即去，大兵一到即平", "贼首自缢，余党悉降"),
]


def hour_gz(day_gz_str, hour_branch):
    ds = G.index(day_gz_str[0])
    start = (ds % 5) * 2 % 10
    hb = B.index(hour_branch)
    return G[(start + hb) % 10] + hour_branch


LEAP = {"QZG-15"}  # 原文“又四月初八”=闰四月；sxtwl 闰四月八日得乙未，与原文合


def lunar_to_solar(year, month, day, leap=False):
    x = sxtwl.fromLunar(year, month, day, leap)
    return (int(x.getSolarYear()), int(x.getSolarMonth()), int(x.getSolarDay()),
            int(x.getLunarMonth()), int(x.getLunarDay()), bool(x.isLunarLeap()))


def main():
    rows = []
    for (cid, era, gy, lm, ld, hb, dgz, hgz, dun, ju, yong, judgment, result) in CASES:
        leap = cid in LEAP
        sy, sm, sd, clm, cld, leap_flag = lunar_to_solar(gy, lm, ld, leap)
        calc_dgz = day_gz(sy, sm, sd)
        calc_hgz = hour_gz(calc_dgz, hb)
        try:
            st = state(sy, sm, sd, "chaojie")
        except Exception as e:  # noqa
            st = {"error": repr(e)}
        try:
            stc = state(sy, sm, sd, "chaibu")
        except Exception as e:  # noqa
            stc = {"error": repr(e)}
        try:
            st2 = state_v2(sy, sm, sd)
        except Exception as e:  # noqa
            st2 = {"error": repr(e)}
        rows.append({
            "id": cid, "era": era, "gregorian_year": gy,
            "lunar": [gy, lm, ld, leap], "solar": [sy, sm, sd],
            "hour_branch": hb,
            "stated": {"day_gz": dgz, "hour_gz": hgz, "dun": dun, "ju": ju},
            "recalc": {"day_gz": calc_dgz, "hour_gz": calc_hgz},
            "date_match": calc_dgz == dgz,
            "hour_match": calc_hgz == hgz,
            "yongshen": yong, "judgment": judgment, "result": result,
            "chaojie": {k: st.get(k) for k in ("jie", "yuan", "dun", "ju", "mode", "run", "dS", "group_term", "p", "U_gz")},
            "chaibu": {k: stc.get(k) for k in ("jie", "yuan", "dun", "ju", "mode")},
            "v2": {k: st2.get(k) for k in ("jie", "yuan", "run_yuan", "dun", "ju", "mode", "run", "dS", "group_term", "p", "U_gz")},
            "ju_match_chaojie": st.get("dun") == dun and st.get("ju") == ju,
            "ju_match_chaibu": stc.get("dun") == dun and stc.get("ju") == ju,
            "ju_match_v2": st2.get("dun") == dun and st2.get("ju") == ju,
        })
    summary = {
        "n": len(rows),
        "date_match": sum(r["date_match"] for r in rows),
        "hour_match": sum(r["hour_match"] for r in rows),
        "ju_match_chaojie": sum(r["ju_match_chaojie"] for r in rows),
        "ju_match_chaibu": sum(r["ju_match_chaibu"] for r in rows),
        "ju_match_v2": sum(r["ju_match_v2"] for r in rows),
        "mismatch_ids": [r["id"] for r in rows if not r["ju_match_chaojie"]],
        "mismatch_v2_ids": [r["id"] for r in rows if not r["ju_match_v2"]],
        "date_mismatch_ids": [r["id"] for r in rows if not r["date_match"]],
        "hour_mismatch_ids": [r["id"] for r in rows if not r["hour_match"]],
    }
    out = {"meta": {
        "date": "2026-12-05",
        "source": "《奇门旨归》卷三十八占验课（清朱浩文，识典古籍影印/录文）",
        "scope": "25条占验课的输入结构化、纪日复核与定局复核；不重排时盘、不评断语对错。",
        "note": "农历日期→公历用 sxtwl；日/时干支独立复算；局数对照现行超接/拆补程序。"
    }, "summary": summary, "cases": rows}
    path = os.path.join(ROOT, "research", "qimen_zhigui_cases_20261205.json")
    with io.open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    for r in rows:
        if not (r["date_match"] and r["hour_match"] and r["ju_match_chaojie"]):
            print(r["id"], r["solar"], "stated", r["stated"], "recalc", r["recalc"],
                  "chaojie", r["chaojie"], "chaibu", r["chaibu"])


if __name__ == "__main__":
    main()
