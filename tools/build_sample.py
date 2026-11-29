# -*- coding: utf-8 -*-
"""
生成 events.sample.json (历史干支实验室样本数据)

数据原则:
- 事件日期一律回溯到已抓取的在线来源(Wikipedia 条目 section0 / 维基百科注引史料)
  或明确的古籍书目;
- 1582 年以前的“公历”日期按儒略历处理并换算为推算格里历(儒略历->格里历);
- 日干支由 JDN 连续日序计算(tools/ganzhi.py 已用《通鉴》28 组干支对照自检);
- 月干支按节气月界计算(见 _fill_month_gz), 仅完整落在单一节气月且不含交节日时填唯一月柱;
- 评价分数为可修改的分析标签, 不代表唯一历史判断。

运行: python tools/build_sample.py
"""

import datetime
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ganzhi import (  # noqa: E402
    julian_to_jdn, gregorian_to_jdn, jdn_to_gregorian,
    day_ganzhi_by_jdn, year_ganzhi,
)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "events.sample.json")
ACCESSED = "2026-11-24"


def wiki(title, checked=True):
    return {
        "work": "维基百科·" + title,
        "url": "https://zh.wikipedia.org/wiki/" + title,
        "role": "secondary",
        "accessed": ACCESSED,
        "verified": checked,
        "note": "已抓取该条目 section0 原文(2026-11-24)" if checked
                else "条目日期串待 tools/verify_sources.py 自动核对",
    }


def book(work, chapter, url=None, verified=False, note="", role="primary"):
    d = {"work": work, "chapter": chapter, "role": role, "verified": verified,
         "note": note or "书目引用，尚未核对点校本原文"}
    if url:
        d["url"] = url
    return d


TONGJIAN_191 = "https://zh.wikisource.org/wiki/%E8%B3%87%E6%B2%BB%E9%80%9A%E9%91%91/%E5%8D%B7191"


def ev(**kw):
    base = {
        "kind": "event",
        "parent_event_id": None,
        "original_date": {},
        "gregorian": {},
        "ganzhi": {"month": None},
        "evaluation": {
            "score": kw.pop("score", 0),
            "rationale": kw.pop("rationale", ""),
            "contested": kw.pop("contested", False),
        },
        "historical_arc": kw.pop("historical_arc", None),
        "sources": [],
        "evidence_grade": "B",
        "notes": "",
        "verification": {"checks": [], "conflicts": []},
        # 日期语义: exact=史料可确证的时点/区间; approx=仅能确定大致时期或代表年份
        "date_kind": kw.pop("date_kind", "exact"),
        # 争议分类: 日期争议/事实争议/价值评价争议, 分开记录
        "dispute_date": kw.pop("dispute_date", False),
        "dispute_fact": kw.pop("dispute_fact", False),
    }
    base.update(kw)
    return base


# 每条事件:
#  s / e: (年,月,日) 天文学年份编号; 月/日可为 None
#  cal:   "julian" = 1582年前来源日期按儒略历理解; "gregorian" = 直接为格里历
#  orig:  原始史料日期文本
#  prec:  year / month / day / range
EVENTS = [
    ev(id="EVT-0001", name="共和行政开始", period="西周", category="政治", score=0,
       rationale="周厉王出奔后周召共和，王权过渡，学界多视为中性纪年节点",
       orig="共和元年", prec="year", s=(-840, None, None), cal="gregorian",
       sources=[book("史记", "卷四·周本纪"), book("中国历史纪年表(方诗铭)", "共和元年条")],
       notes="年份为通行纪年；仅年精度，不作日干支统计。"),

    ev(id="EVT-0002", name="平王东迁", period="西周至东周", category="政治", score=0,
       contested=True, rationale="东迁标志王权衰落，负面；但年代本身存在争议",
       orig="周平王元年东迁洛邑", prec="year", s=(-769, None, None), cal="gregorian", dispute_date=True,
       sources=[book("史记", "卷四·周本纪"), book("清华大学藏战国竹简·系年", "第二章")],
       evidence_grade="C",
       notes="传统纪年为前770年；清华简《系年》等研究对相关年代有不同意见，故列C级。"),

    ev(id="EVT-0003", name="孔子诞生", period="春秋", category="文化", score=1,
       contested=True, rationale="儒学奠基，文化影响深远；生年有前552/前551两说",
       orig="鲁襄公二十二年(一说二十一年)孔子生", prec="year", s=(-550, None, None), cal="gregorian", dispute_date=True,
       sources=[book("史记", "卷四十七·孔子世家"), book("春秋公羊传", "襄公二十一年"), book("春秋谷梁传", "襄公二十一年")],
       evidence_grade="C",
       notes="《史记》系于襄公二十二年(前551)，《公羊》《谷梁》系于二十一年(前552)，存两说。"),

    ev(id="EVT-0004", name="三家分晋(周威烈王命韩赵魏为诸侯)", period="战国", category="政治", score=0,
       rationale="《资治通鉴》开篇事件，标志战国开端；本身为礼制秩序崩坏的象征",
       orig="周威烈王二十三年，初命晋大夫魏斯、赵籍、韩虔为诸侯", prec="year", s=(-402, None, None), cal="gregorian",
       sources=[book("资治通鉴", "卷一·周纪一", "https://zh.wikisource.org/wiki/%E8%B3%87%E6%B2%BB%E9%80%9A%E9%91%91/%E5%8D%B7001")],
       notes="战国起始年有前453/前403等不同标准，此处采用《通鉴》纪年。"),

    ev(id="EVT-0005", name="商鞅变法开始", period="战国", category="改革", score=1,
       contested=True, rationale="富国强兵，奠定秦统一基础；开始年份有前356/前359两说",
       historical_arc={
           "immediate": "秦孝公任用商鞅，废井田开阡陌、奖励耕战、行县制连坐。当年即遭旧贵族激烈反弹，“行之十年，秦民大悦”（《史记》）。",
           "assessment": "当年：激烈争议的改革；中期：秦国制度效率显著领先；远期：大一统制度的原型。",
           "chains": [
               {"horizon": "短期", "years": "前338", "events": "孝公卒，商鞅车裂", "impact": "“商君虽死，秦法未败”——变法成果被完整继承，法家路线成为国策。"},
               {"horizon": "中期", "years": "前356-前221", "events": "秦以耕战体制持续扩张，六代积累", "impact": "国力全面碾压山东六国，统一只是时间问题。"},
               {"horizon": "远期", "years": "前221以后", "events": "郡县制、编户齐民沿用两千余年", "impact": "中央集权帝制的基本模板；其严苛面也是秦速亡的争议焦点。"}
           ],
           "causal_status": "深远制度起点；评价两极"
       },
       orig="秦孝公三年(一说六年)商鞅变法", prec="year", s=(-355, None, None), cal="gregorian", dispute_date=True,
       sources=[book("史记", "卷六十八·商君列传")],
       evidence_grade="C",
       notes="《史记》系于孝公三年(前359)，《竹书纪年》等系于前356，学界有争议。"),

    ev(id="EVT-0006", name="秦灭六国完成统一", period="秦", category="政治", score=2,
       rationale="结束长期分裂，建立中央集权帝国；暴政争议另计",
       orig="秦王政二十六年，灭齐，初并天下", prec="year", s=(-220, None, None), cal="gregorian",
       sources=[book("史记", "卷六·秦始皇本纪")],
       notes="仅年精度；同年议帝号、行郡县。"),

    ev(id="EVT-0007", name="陈胜吴广起义", period="秦", category="战争", score=-1,
       rationale="大规模民变开端，动摇秦统治；亦为反抗暴政的象征",
       orig="秦二世元年七月，陈胜、吴广起兵于大泽乡", prec="year", s=(-208, None, None), cal="gregorian",
       sources=[book("史记", "卷四十八·陈涉世家")],
       notes="史料仅记“二世元年七月”，未强行换算为公历月份。"),

    ev(id="EVT-0008", name="汉朝建立(刘邦称帝)", period="西汉", category="政治", score=2,
       rationale="结束秦末战乱，开启汉制，长期影响中国政治制度",
       orig="汉五年，诸侯尊汉王为皇帝", prec="year", s=(-201, None, None), cal="gregorian",
       sources=[book("史记", "卷八·高祖本纪"), book("汉书", "卷一·高帝纪")],
       notes="称帝具体月日有异说，样本只保留年精度。"),

    ev(id="EVT-0009", name="黄巾之乱爆发", period="东汉", category="战争", score=-2,
       rationale="大规模宗教民变，导致州牧掌兵、汉末割据",
       orig="汉灵帝光和七年二月(甲子年)黄巾起事", prec="range", s=(184, 2, 28), e=(184, 3, 28), cal="gregorian", window=True,
       lunar_month=2,
       sources=[wiki("黃巾之亂"), book("后汉书", "卷七十一·皇甫嵩传"), book("后汉书", "卷八·孝灵帝纪"), book("资治通鉴", "卷五十八")],
       notes="考据降级(2026-11-28)：现存《后汉书·孝灵帝纪》《资治通鉴》卷五十八均仅载光和七年二月起事，不足以支持具体起事日。降为史载月精度：农历二月经历法工具(sxtwl)转为推算格里历区间 184-02-28~184-03-28，不直接将农历月份当成公历月份。旧记录单日 184-03-03 系无据细化，废止。本记录为史料月份所指『可能发生日期范围』，非事件实际始终；不再据月朔推定日干支，跨节气月不强定月柱。",
       checks=["年份184=甲子年，与“岁在甲子”记载一致"]),

    ev(id="EVT-0010", name="赤壁之战", period="东汉", category="战争", score=-1,
       contested=True, rationale="奠定三分格局；对统一进程是阻碍还是保全南方，评价分歧",
       orig="建安十三年（208）秋至冬，曹操与孙刘联军战于赤壁", prec="year", s=(208, None, None), cal="julian",
       sources=[wiki("赤壁之戰")],
       notes="纠误：旧记录将农历“七月至十二月”按月平移为公历月份并标为推算格里历区间，属月界未换算。建安十三年七月约当公历208年8月，十二月约当公历208年12月至209年1月；农历月份不可按月平移。在无朔闰表锚定前，本记录降为年精度、不补月份，公历年份系于208年（冬十二月战事或延及公历209年1月，见考异存疑）。"),

    ev(id="EVT-0011", name="曹丕代汉(曹魏建立)", period="三国", category="政治", score=0,
       rationale="汉朝终结、禅让模式确立；属政权更替节点",
       orig="延康元年十月，汉献帝禅位于魏王曹丕", prec="day", s=(220, 12, 11), cal="julian",
       sources=[wiki("曹丕"), book("三国志", "卷二·文帝纪",
                url="https://zh.wikisource.org/wiki/三國志/卷02", verified=True,
                note="“辛未，魏王登坛受禅”原文经维基文库《三國志/卷02》直接核对(2026-11-26 复核)")],
       evidence_grade="A",
       notes="220-12-11 为儒略历；公元3世纪儒略历与推算格里历相差0日，换算后同为 220-12-11。《三国志》注引《献帝传》明载受禅日“辛未”，该日重算日干支亦为辛未，一致。",
       checks=[
           "《三国志·文帝纪》注引《献帝传》“辛未，魏王登坛受禅”与 JDN 算法重算一致(维基文库原文，2026-11-26 复核)",
           "儒略历->推算格里历换算经1582年改历边界测试验证",
       ]),

    ev(id="EVT-0012", name="晋灭吴(西晋统一)", period="西晋", category="战争", score=1,
       rationale="结束三国分裂，短暂统一",
       orig="吴天纪四年三月十五，孙皓降", prec="day", s=(280, 5, 1), cal="julian",
       sources=[wiki("晉滅吳之戰"), book("晋书", "卷三·武帝纪",
                url="https://zh.wikisource.org/wiki/晉書/卷003", verified=True,
                note="“三月壬寅，王濬以舟师至于建邺之石头”原文经维基文库《晉書/卷003》核对(2026-11-24)")],
       evidence_grade="A",
       notes="《晋书·武帝纪》明载受降日干支“壬寅”，与算法重算一致；点校本注记部分旧本作“壬申”，已记入 conflicts。",
       checks=[
           "《晋书·武帝纪》“三月壬寅，王濬以舟师至于建邺之石头”与 JDN 算法重算一致(维基文库原文)",
           "儒略历->推算格里历换算经改历边界测试验证",
       ],
       conflicts=[{"field": "ganzhi.day",
                   "values": ["壬寅(中华书局点校本正文)", "壬申(部分旧本，见点校注)"],
                   "resolution": "采用点校本正文“壬寅”，与本项目算法重算一致；旧本异文保留备查。"}]),

    ev(id="EVT-0013", name="永嘉之乱", period="西晋", category="战争", score=-2,
       rationale="洛阳陷落、怀帝被俘，开启五胡十六国长期战乱",
       orig="晋永嘉五年，刘曜等攻陷洛阳", prec="year", s=(311, None, None), cal="gregorian",
       sources=[wiki("永嘉之乱"), book("晋书", "卷五·孝怀帝纪")],
       notes="仅年精度。"),

    ev(id="EVT-0014", name="淝水之战", period="东晋", category="战争", score=1,
       contested=True, rationale="东晋以少胜多，保全江南；亦使南北分裂延长",
       orig="东晋太元八年十月二十日", prec="day", s=(383, 11, 30), cal="julian",
       sources=[wiki("淝水之戰"), book("资治通鉴", "卷一〇五·晋纪二十七")],
       notes="条目日期按儒略历换算为推算格里历383-12-01，未经史料干支独立验证。"),

    ev(id="EVT-0015", name="北魏统一北方", period="南北朝", category="战争", score=1,
       rationale="结束十六国混战，北方进入相对稳定期",
       orig="太延五年，北魏灭北凉，统一北方", prec="year", s=(439, None, None), cal="gregorian",
       sources=[book("魏书", "卷四·世祖纪")],
       notes="仅年精度。"),

    ev(id="EVT-0016", name="孝文帝迁都洛阳", period="南北朝", category="改革", score=1,
       contested=True, rationale="推动汉化与民族融合；亦加剧北魏内部矛盾",
       orig="太和十八年，迁都洛阳", prec="year", s=(494, None, None), cal="gregorian",
       sources=[book("魏书", "卷七·高祖纪")],
       notes="仅年精度。"),

    ev(id="EVT-0017", name="侯景之乱", period="南北朝", category="战争", score=-2,
       rationale="建康残破、士族衰亡，南朝国力大损",
       orig="梁太清二年八月至承圣元年四月", prec="range", s=(548, 8, None), e=(552, 4, 18), cal="julian",
       sources=[wiki("侯景之乱"), book("梁书", "卷五十六·侯景传")],
       notes="起点仅月精度；终点按儒略历换算为推算格里历552-04-20。"),

    ev(id="EVT-0018", name="隋朝建立(杨坚称帝)", period="隋", category="政治", score=1,
       rationale="结束南北朝分裂的前奏，开皇之治基础",
       historical_arc={
           "immediate": "581年杨坚受禅建隋，随后统一北方、整顿制度（三省六部、均田、府兵）。",
           "assessment": "当年：开国与制度重建；中长期：开皇之治，兴亡教训链共识较强。",
           "chains": [
               {"horizon": "短期", "years": "581-589", "events": "开皇之治：轻徭薄赋、整顿吏治，589年灭陈统一", "impact": "结束近三百年分裂，国力迅速上升。"},
               {"horizon": "中期", "years": "604-611", "events": "炀帝营建大运河、三征高句丽", "impact": "民力耗尽，社会矛盾激化（运河、隋末民变另有独立条目）。"},
               {"horizon": "远期", "years": "618以后", "events": "隋亡唐兴", "impact": "隋制多为唐所承，“水能载舟”成为唐初政治共识。"}
           ],
           "causal_status": "兴亡教训链（共识较强）"
       },
       orig="开皇元年二月甲子，杨坚受禅即位", prec="day", s=(581, 3, 4), cal="julian", gz_day_source="甲子",
       sources=[
           book("册府元龟", "卷八十三·帝王部·赦宥",
                "https://zh.wikisource.org/wiki/%E5%86%8A%E5%BA%9C%E5%85%83%E9%BE%9C/%E5%8D%B70083",
                verified=True, note="维基文库检索命中原文: “隋高祖开皇元年二月甲子即位大赦”"),
           book("隋书", "卷一·高祖纪"),
           wiki("杨坚"),
       ],
       evidence_grade="A",
       notes="条目日期581-03-04按儒略历换算为推算格里历581-03-06；史料明载“二月甲子”，与算法重算的甲子日一致。月柱订正(2026-06-16)：该日紧邻惊蛰交节，历法适配器的历史节气时刻与独立天文复算相差约1日，月柱存两说——sxtwl适配器得庚寅、独立复算得辛卯。不硬编码具体值，标记 month_certainty=ambiguous 并保留 month_candidates[庚寅,辛卯]，待节气时刻口径厘定后再定唯一月柱。",
       checks=[
           "《册府元龟》原文“开皇元年二月甲子即位”与 JDN 算法重算一致",
           "儒略历->推算格里历换算经1582年改历边界测试验证",
       ]),

    ev(id="EVT-0019", name="唐朝建立(李渊称帝)", period="唐", category="政治", score=2,
       rationale="开启唐朝，贞观之治与盛唐文明的基础",
       orig="武德元年五月甲子，李渊即皇帝位于长安", prec="day", s=(618, 6, 18), cal="julian", gz_day_source="甲子",
       sources=[wiki("李渊"), book("旧唐书", "卷一·高祖本纪",
                url="https://zh.wikisource.org/wiki/舊唐書/卷1", verified=True,
                note="“甲子，高祖即皇帝位于太极殿”原文经维基文库《舊唐書/卷1》核对(2026-11-24)")],
       evidence_grade="A",
       notes="条目日期按儒略历换算为推算格里历618-06-21；《旧唐书·高祖本纪》明载即位日“甲子”，与算法重算一致。",
       checks=[
           "《旧唐书·高祖本纪》“甲子，高祖即皇帝位于太极殿”与 JDN 算法重算一致(维基文库原文)",
           "儒略历->推算格里历换算经1582年改历边界测试验证",
       ]),

    ev(id="EVT-0020", name="玄武门之变", period="唐", category="政治", score=0,
       contested=True, rationale="流血政变夺嫡；但开启贞观之治，评价高度分歧(备选+1/-2)",
       historical_arc={
           "immediate": "626年李世民在玄武门伏杀太子李建成、齐王李元吉，数月后李渊禅位，李世民即位。",
           "assessment": "当年：血腥政变；深远制度起点，治世共识较强。",
           "chains": [
               {"horizon": "短期", "years": "626-649", "events": "贞观之治：纳谏、均田、府兵、天可汗秩序", "impact": "唐初政权巩固，盛唐格局奠定。"},
               {"horizon": "中期", "years": "626-680", "events": "贞观遗风延续，麟德至显庆继续扩张", "impact": "疆域与朝政暂时达至顶点。"},
               {"horizon": "远期", "years": "后期不延伸", "events": "停止延伸；后续事件（安史之乱等）已有独立条目", "impact": "脉络止于贞观制度本身。"}
           ],
           "causal_status": "评价两极；治世共识较强"
       },
       orig="唐武德九年六月初四庚申", prec="day", s=(626, 7, 2), cal="julian",
       gz_override={"year": None, "day": "庚申"},
       sources=[
           book("资治通鉴", "卷一九一·唐纪七·武德九年", TONGJIAN_191,
                note="原文: “庚申，世民帅长孙无忌等入，伏兵于玄武门。”经zh.wikipedia条目引述"),
           book("旧唐书", "卷二·太宗本纪上",
                note="“六月四日，太宗率长孙无忌……于玄武门诛之。”经zh.wikipedia条目引述"),
           wiki("玄武门之变"),
       ],
       evidence_grade="B",
       notes="原始日期为儒略历626-07-02，换算为推算格里历626-07-05；史料明载“庚申”，与本项目日序算法重算结果一致。降为B级：所据原文系经维基百科条目引述转引，尚未直接核对《通鉴》《旧唐书》原书页面；待补直接核验后可复评A级。",
       checks=[
           "《通鉴》原文干支“庚申”与 JDN 算法重算一致",
           "该页所列28组农历日期+干支+公历对照全部通过(见 tools/ganzhi.py)",
           "儒略历->推算格里历换算经1582年改历边界测试验证",
       ]),

    ev(id="EVT-0021", name="唐灭东突厥", period="唐", category="战争", score=2,
       contested=True, rationale="解除北方威胁、太宗为天可汗；战争本身亦有负面代价",
       orig="贞观四年，唐灭东突厥", prec="year", s=(630, None, None), cal="gregorian",
       sources=[book("旧唐书", "卷一九四上·突厥传")],
       notes="仅年精度。"),

    ev(id="EVT-0022", name="武周建立(武则天称帝)", period="唐", category="政治", score=0,
       contested=True, rationale="唯一女皇帝，承贞观启开元；酷吏政治与篡唐争议并存",
       orig="载初元年九月九日壬午，革唐命，改国号为周", prec="day", s=(690, 10, 16), cal="julian",
       gz_override={"year": "庚寅", "day": "壬午"},
       sources=[book("旧唐书", "卷六·则天皇后本纪",
                     url="https://zh.wikisource.org/wiki/舊唐書/卷6", verified=True,
                     note="“九月九日壬午，革唐命，改国号为周。”原文经维基文库《舊唐書/卷6》核对(2026-11-24)"),
                wiki("武则天")],
       evidence_grade="A",
       notes="来源注明该日期为儒略历690-10-16，换算为推算格里历690-10-19；史料干支“壬午”与算法重算一致(维基文库原文核对)。",
       checks=["《旧唐书·则天皇后本纪》“九月九日壬午，革唐命”与 JDN 算法重算一致(维基文库原文)",
               "儒略历->推算格里历换算经改历边界测试验证"]),

    ev(id="EVT-0023", name="安史之乱", period="唐", category="战争", score=-2,
       rationale="唐朝由盛转衰的转折点，人口锐减、藩镇割据",
       historical_arc={
           "immediate": "755年安禄山范阳起兵，旬月席卷河北；玄宗出逃、马嵬哗变，长安、洛阳两京相继陷落。",
           "assessment": "当年：突发军事叛乱；八年战乱后平定，但破坏不可逆。",
           "chains": [
               {"horizon": "短期", "years": "755-763", "events": "战争持续八年，官军借回纥兵收复两京", "impact": "官方户口统计自乱前约九百万户降至乱后约二百万户，北方经济遭毁灭性打击。"},
               {"horizon": "中期", "years": "763-820", "events": "藩镇割据成局；780年行两税法", "impact": "中央与藩镇妥协共存，边军内调，吐蕃趁虚而入。"},
               {"horizon": "远期", "years": "763-907", "events": "河朔三镇世袭、宦官专权、牛李党争", "impact": "唐亡于藩镇割据——安史之乱留下的军事遗产延续至唐末。"}
           ],
           "causal_status": "由盛转衰的分水岭（史学共识较强）"
       },
       orig="天宝十四载至宝应二年", prec="range", s=(755, 12, 16), e=(763, 2, 17), cal="julian",
       sources=[wiki("安史之亂"), book("资治通鉴", "卷二一七至二二二·唐纪")],
       notes="事件整体记录；起兵/马嵬/平定另立节点(节点不进入主统计)。起止按儒略历换算为推算格里历755-12-20至763-02-21。"),

    ev(id="EVT-0024", name="安史之乱起兵", period="唐", category="战争", kind="node",
       parent_event_id="EVT-0023", score=-1,
       rationale="安禄山范阳起兵，战乱爆发节点",
       orig="天宝十四载十一月，安禄山反于范阳", prec="day", s=(755, 12, 16), cal="julian",
       sources=[wiki("安史之亂")],
       notes="节点记录，不与整体事件重复计入主统计。"),

    ev(id="EVT-0025", name="马嵬驿之变", period="唐", category="政治", kind="node",
       parent_event_id="EVT-0023", score=-1,
       rationale="禁军哗变，杨国忠、杨贵妃死，玄宗入蜀",
       orig="天宝十五载六月，马嵬驿兵变", prec="day", s=(756, 7, 15), cal="julian",
       sources=[wiki("馬嵬驛兵變")],
       notes="条目给出756年7月15日，按儒略历换算为推算格里历756-07-19。"),

    ev(id="EVT-0026", name="安史之乱平定", period="唐", category="战争", kind="node",
       parent_event_id="EVT-0023", score=0,
       rationale="史朝义自尽，战乱结束节点",
       orig="宝应二年正月，史朝义败死", prec="day", s=(763, 2, 17), cal="julian",
       sources=[wiki("安史之亂")],
       notes="条目区间终点，按儒略历换算为推算格里历763-02-21。"),

    ev(id="EVT-0027", name="唐朝灭亡(朱温称帝建后梁)", period="唐末五代", category="政治", score=-1,
       contested=True, rationale="大唐终结、五代十国开始；亦为旧秩序瓦解节点",
       orig="天祐四年四月，朱温受禅称帝", prec="day", s=(907, 6, 1), cal="julian",
       sources=[wiki("朱温"), book("旧唐书", "卷二十下·哀帝纪",
                url="https://zh.wikisource.org/wiki/舊唐書/卷20下", verified=True,
                note="“甲子，行事。册曰：皇帝若曰……”原文经维基文库《舊唐書/卷20下》核对(2026-11-24)")],
       evidence_grade="A",
       notes="条目日期按儒略历换算为推算格里历907-06-06；《旧唐书·哀帝纪》载禅位行礼于“甲子”，与算法重算一致。",
       checks=[
           "《旧唐书·哀帝纪》禅位行册礼日“甲子”与 JDN 算法重算一致(维基文库原文)",
           "儒略历->推算格里历换算经改历边界测试验证",
       ]),

    ev(id="EVT-0028", name="陈桥兵变(宋朝建立)", period="北宋", category="政治", score=1,
       contested=True, rationale="结束五代武人乱政、开启宋代文治；兵变夺权方式有争议",
       orig="后周显德七年正月初三至初四", prec="range", s=(960, 2, 2, ), e=(960, 2, 3), cal="julian",
       sources=[wiki("陈桥兵变"), book("宋史", "卷一·太祖纪")],
       notes="按儒略历换算为推算格里历960-02-07至960-02-08；兵变两日跨日界线，保留原始两日。"),

    ev(id="EVT-0029", name="王安石变法开始", period="北宋", category="改革", score=1,
       contested=True, rationale="富国强兵的全面改革；执行弊端与党争争议大",
       historical_arc={
           "immediate": "1069年王安石正式主持变法，青苗、募役、市易等新法陆续推行；改革并非单纯“坏事”，其成效与代价在当时就存在争论。",
           "assessment": "当年：改革起点/中性；后续：高争议；远期：成为北宋政治分裂与制度困局的背景链之一。",
           "chains": [
               {"horizon": "短期", "years": "1068-1069", "events": "王安石正式主持变法，新法陆续推行", "impact": "国家试图以财政、行政和军政改革应对积弱积贫，但政策阻力迅速集中。"},
               {"horizon": "中期", "years": "1070-1100", "events": "新旧党争形成，改革与反改革反复", "impact": "政治集团长期分裂，政策随君主更替反复，决策共识被削弱。"},
               {"horizon": "远期", "years": "1126-1127", "events": "靖康之变、北宋灭亡", "impact": "只能作为北宋后期制度失衡、党争和边防困局的复杂背景之一，不能简化为单一因果。"}
           ],
           "causal_status": "复杂背景链；史学评价有争议"
       },
       orig="熙宁二年，王安石参知政事，推行新法", prec="year", s=(1069, None, None), cal="gregorian",
       sources=[book("宋史", "卷三二七·王安石传"), book("续资治通鉴长编", "熙宁二年"), wiki("王安石变法", checked=False)],
       notes="1067年为神宗即位、王安石入对的政治起点；正式主持变法在1069年。条目以正式变法年定位，历史脉络另列起点。"),

    ev(id="EVT-0030", name="靖康之变", period="北宋", category="战争", score=-2,
       rationale="汴京陷落、二帝北掳，北宋灭亡",
       historical_arc={
           "immediate": "1126年金兵围汴，1127年城破；徽、钦二帝与宗室北掳，北宋亡（丙午、丁未之交）。",
           "assessment": "当年：王朝覆灭的灾难。",
           "chains": [
               {"horizon": "短期", "years": "1127-1142", "events": "赵构建南宋；主战主和反复，岳飞遇害", "impact": "南渡政权合法性受损，抗战力量被清洗。"},
               {"horizon": "中期", "years": "1141-1208", "events": "绍兴和议定淮河—大散关线，宋金对峙", "impact": "南北分治格局固化近百年。"},
               {"horizon": "远期", "years": "12-13世纪", "events": "经济文化重心彻底南移，理学成为官学", "impact": "中国社会结构南北分野由此加深。"}
           ],
           "causal_status": "直接重大转折（强）"
       },
       orig="宣和七年至靖康二年，金军南下灭北宋", prec="range", s=(1125, 9, None), e=(1127, 3, None), cal="julian",
       sources=[wiki("靖康之变"), book("宋史", "卷二十三·钦宗纪")],
       notes="史载城破于靖康元年闰十一月二十五日(丙午年)，本样本仅保留来源给出的月精度区间，不虚构日精度。"),

    ev(id="EVT-0031", name="绍兴和议", period="南宋", category="外交", score=-1,
       contested=True, rationale="宋金停战，但称臣纳贡、岳飞之死，评价负面为主",
       orig="绍兴十一年，宋金议和", prec="year", s=(1141, None, None), cal="gregorian",
       sources=[book("宋史", "卷二十九·高宗纪")],
       notes="仅年精度。"),

    ev(id="EVT-0032", name="蒙古建国(成吉思汗称汗)", period="蒙古", category="政治", score=1,
       contested=True, rationale="统一蒙古诸部；后续征服战争破坏巨大",
       orig="1206年，铁木真即大汗位", prec="year", s=(1206, None, None), cal="gregorian",
       sources=[book("元史", "卷一·太祖纪")],
       notes="仅年精度；月份史料有异说，不予补足。"),

    ev(id="EVT-0033", name="金朝灭亡", period="金", category="战争", score=0,
       rationale="蔡州城破、金哀宗死，蒙宋联合灭金",
       orig="天兴三年正月，蔡州城破", prec="year", s=(1234, None, None), cal="gregorian",
       sources=[book("金史", "卷十八·哀宗纪")],
       notes="仅年精度。"),

    ev(id="EVT-0034", name="崖山海战(南宋灭亡)", period="南宋", category="战争", score=-2,
       rationale="南宋覆灭，十万人殉海",
       orig="祥兴二年二月，厓山海战", prec="day", s=(1279, 3, 19), cal="julian",
       sources=[wiki("崖门海战"), book("宋史", "卷四十七·瀛国公纪")],
       notes="条目日期按儒略历换算为推算格里历1279-03-26，未经史料干支独立验证。"),

    ev(id="EVT-0035", name="明朝建立(朱元璋称帝)", period="明", category="政治", score=2,
       rationale="推翻元朝、重建汉地统一王朝",
       orig="吴二年正月四日(洪武元年正月初四)，朱元璋即皇帝位", prec="day", s=(1368, 1, 23), cal="julian",
       sources=[wiki("朱元璋"), book("明太祖实录", "卷二十九"),
                book("明史", "卷二·太祖纪二",
                     url="https://zh.wikisource.org/wiki/明史/卷2", verified=True,
                     note="“洪武元年春正月乙亥，祀天地于南郊，即皇帝位”原文经维基文库《明史/卷2》核对(2026-11-24)")],
       evidence_grade="A",
       notes="条目日期按儒略历换算为推算格里历1368-01-31；《明史·太祖纪》明载即位日“乙亥”，与算法重算一致。",
       checks=[
           "《明史·太祖纪二》“洪武元年春正月乙亥……即皇帝位”与 JDN 算法重算一致(维基文库原文)",
           "儒略历->推算格里历换算经改历边界测试验证",
       ]),

    ev(id="EVT-0036", name="郑和首次下西洋", period="明", category="外交", score=1,
       contested=True, rationale="规模空前的远洋航行；耗资与海禁争论并存",
       orig="永乐三年，郑和率船队首航", prec="year", s=(1405, None, None), cal="gregorian",
       sources=[wiki("郑和下西洋"), book("明史", "卷三〇四·郑和传")],
       notes="仅年精度；具体出航日各源不一，不补足。"),

    ev(id="EVT-0037", name="土木堡之变", period="明", category="战争", score=-2,
       rationale="英宗被俘、京营精锐覆没，明由攻转守",
       orig="正统十四年八月十五日", prec="day", s=(1449, 9, 1), cal="julian",
       sources=[wiki("土木堡之变"), book("明英宗实录", "卷一八〇"),
                book("明史", "卷十·英宗前纪",
                     url="https://zh.wikisource.org/wiki/明史/卷10", verified=True,
                     note="“辛酉，次土木，被围。壬戌，师溃”原文经维基文库《明史/卷10》核对(2026-11-24)")],
       evidence_grade="A",
       notes="条目日期按儒略历换算为推算格里历1449-09-10；《明史》载师溃日“壬戌”，与算法重算一致(被围为前一日辛酉)。",
       checks=[
           "《明史·英宗前纪》“壬戌，师溃”与 JDN 算法重算一致(维基文库原文)",
           "儒略历->推算格里历换算经改历边界测试验证",
       ]),

    ev(id="EVT-0038", name="崇祯自缢(明朝灭亡)", period="明", category="政治", score=-2,
       rationale="李自成破北京，崇祯殉国，明朝覆亡",
       orig="崇祯十七年三月十九日", prec="day", s=(1644, 4, 25), cal="gregorian",
       sources=[wiki("崇禎帝"), book("明史", "卷二十四·庄烈帝纪")],
       notes="1644年已行格里历，日期直接采用。"),

    ev(id="EVT-0039", name="明郑政权建立(郑成功开府台湾)", period="明郑", category="政治", score=0,
       rationale="明郑据台，开启台湾明郑时期",
       orig="永历十五年五月，郑成功改赤崁为承天府", prec="day", s=(1661, 6, 14), cal="gregorian",
       sources=[wiki("鄭成功")],
       notes="条目“在位年代”起点1661-06-14，作为明郑政权建立节点；郑成功登陆台湾本岛日期另说，未采用。"),

    ev(id="EVT-0040", name="尼布楚条约签订", period="清", category="外交", score=1,
       rationale="中国首次以国际法形式签订边界条约，划定东北边界",
       dispute_date=True,
       orig="康熙二十八年七月二十四日", prec="day", s=(1689, 9, 7), cal="gregorian",
       sources=[wiki("尼布楚條約"), book("清圣祖实录", "卷一四〇"),
                book("吉林省地方志编纂委员会·吉林编年史", "1689年（康熙二十八年）条",
                     url="https://dfz.jl.gov.cn/zsjl/201801/t20180125_5216430.html", verified=True,
                     note="“9月7日（七月二十四日）中俄两国举行《尼布楚条约》签字仪式”句经原页直读核对(2026-11-28)", role="secondary")],
       notes="签约日期存在一日冲突：中方记载康熙二十八年七月二十四日=公历(推算)9月7日（吉林省地方志编纂委员会《吉林编年史》直读确认“9月7日签字仪式”）；条约拉丁文本末尾记俄历8月27日，俄历转格里历为9月6日。中俄文本月日体系不同（清时宪历 vs 俄历），冲突无法单靠换算消解。本记录保留通行日期1689-09-07并维持B级；date争议已标记。"),

    ev(id="EVT-0041", name="鸦片战争爆发", period="清", category="战争", score=-2,
       rationale="近代史开端，不平等条约体系开始",
       historical_arc={
           "immediate": "1840年英国以“虎门销烟”为由发动战争，清军屡败。",
           "assessment": "当年：军事失败与新式冲击；影响远超战争本身。",
           "chains": [
               {"horizon": "短期", "years": "1842", "events": "《南京条约》：割香港岛、五口通商、协定关税、赔款2100万银元", "impact": "条约体系、领事裁判权范式确立。"},
               {"horizon": "中期", "years": "1840-1895", "events": "第二次鸦片战争、中法战争、甲午惨败", "impact": "洋务运动只补器物、不改制度，屡战屡败。"},
               {"horizon": "远期", "years": "1840-1911", "events": "戊戌变法、立宪运动、辛亥革命", "impact": "近代化转型的全部议题（技术—制度—政体）由此展开。"}
           ],
           "causal_status": "近代史起点（共识较强）"
       },
       orig="道光二十年，英国发动侵华战争", prec="year", s=(1840, None, None), cal="gregorian",
       sources=[book("清史稿", "卷十九·宣宗本纪")],
       notes="仅年精度；具体开战日期涉及不同事件节点，暂不细化。"),

    ev(id="EVT-0042", name="金田起义", period="清", category="战争", score=0,
       contested=True, rationale="太平天国运动开端；对清朝统治冲击巨大",
       orig="道光三十年十二月初十", prec="day", s=(1851, 1, 11), cal="gregorian",
       sources=[wiki("太平天国"), book("清史稿", "卷四七五·洪秀全传")],
       notes="太平天国史料以“太平天国辛开元年”纪年，公历1851-01-11为通行换算。"),

    ev(id="EVT-0043", name="天京陷落(太平天国败亡)", period="清", category="战争", score=0,
       rationale="湘军破天京，太平天国覆灭；战争总伤亡巨大",
       orig="同治三年六月十六日", prec="day", s=(1864, 7, 19), cal="gregorian",
       sources=[wiki("太平天国"), book("清史稿", "卷四一三·曾国荃传")],
       notes="条目给出1864-07-19(同治三年六月十六日)。"),

    ev(id="EVT-0044", name="甲午战争", period="清", category="战争", score=-2,
       rationale="清朝战败，割地赔款，洋务运动破产",
       historical_arc={
           "immediate": "1894-1895年中日战争，清军海陆皆败；次年签订《马关条约》。",
           "assessment": "当年：惨败与瓜分危机；瓜分危机—变法—革命链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1895", "events": "马关条约：割台、赔款两亿两", "impact": "洋务运动破产，列强瓜分狂潮（条约另有独立条目）。"},
               {"horizon": "中期", "years": "1895-1898", "events": "公车上书、戊戌变法", "impact": "维新思潮兴起，改良运动登场（变法另有独立条目）。"},
               {"horizon": "远期", "years": "1900-1911", "events": "义和团、新政、辛亥革命", "impact": "民族危机深化推动革命（相关事件各有独立条目）。"}
           ],
           "causal_status": "瓜分危机—变法—革命链（共识较强）"
       },
       orig="光绪二十年至二十一年", prec="range", s=(1894, 7, 25), e=(1895, 4, 17), cal="gregorian",
       sources=[wiki("甲午战争"), book("清史稿", "卷二十四·德宗本纪")],
       notes="以丰岛海战为始、马关条约签订为终。"),

    ev(id="EVT-0045", name="马关条约签订", period="清", category="外交", score=-2,
       rationale="割让台湾、赔款两亿两，民族危机加深",
       orig="光绪二十一年三月二十三日", prec="day", s=(1895, 4, 17), cal="gregorian",
       sources=[wiki("马关条约"), book("清史稿", "卷二十四·德宗本纪")],
       notes="签订日1895-04-17。"),

    ev(id="EVT-0046", name="戊戌变法", period="清", category="改革", score=1,
       contested=True, rationale="近代政治改革尝试；百日而败，思想启蒙意义大",
       historical_arc={
           "immediate": "1898年光绪帝颁布明定国是诏，百日维新；九月慈禧发动政变，改革戛然而止。",
           "assessment": "当年：改革尝试与失败；改革—反动—革命链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1898-1899", "events": "戊戌政变，康梁流亡、六君子遇害", "impact": "朝廷改革信誉受损，清廷内部分裂（政变另有独立条目）。"},
               {"horizon": "中期", "years": "1900-1901", "events": "义和团兴起、八国联军入京", "impact": "清廷被迫重启新政（相关事件各有独立条目）。"},
               {"horizon": "远期", "years": "1901-1911", "events": "清末新政、预备立宪、辛亥革命", "impact": "改革失败推动革命成熟（相关事件各有独立条目）。"}
           ],
           "causal_status": "改革—反动—革命链（共识较强）"
       },
       orig="光绪二十四年四月廿三日至八月初六", prec="range", s=(1898, 6, 11), e=(1898, 9, 21), cal="gregorian",
       sources=[wiki("戊戌变法"), book("清史稿", "卷二十四·德宗本纪")],
       notes="以定国是诏(四月廿三/1898-06-11)为始、戊戌政变(八月初六/1898-09-21)为终；据《清史稿·德宗本纪》与纲要核对升级，仍未重开一手原文，保持 B 级。"),

    ev(id="EVT-0047", name="辛亥革命", period="清末民初", category="政治", score=2,
       contested=True, rationale="推翻帝制、建立共和；后续军阀混战等代价亦有讨论",
       historical_arc={
           "immediate": "1911年10月10日武昌起义，各省响应；1912年2月清帝退位。",
           "assessment": "当年：革命成功、帝制终结；转型波折链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1912", "events": "中华民国成立、清帝退位、袁世凯任临时大总统", "impact": "共和制度确立，但权力落入北洋军头（民国成立、清帝退位另有独立条目）。"},
               {"horizon": "中期", "years": "1913-1928", "events": "二次革命、护国战争、军阀混战", "impact": "共和有名无实，政治动荡频仍。"},
               {"horizon": "远期", "years": "后期不延伸", "events": "停止延伸；北伐等后续事件已有独立条目", "impact": "脉络止于帝制终结与共和确立。"}
           ],
           "causal_status": "制度转型链（共识较强）"
       },
       orig="宣统三年八月十九至宣统三年十二月二十五", prec="range", s=(1911, 10, 10), e=(1912, 2, 12), cal="gregorian",
       sources=[wiki("辛亥革命")],
       notes="武昌起义至清帝退位。"),

    ev(id="EVT-0048", name="清帝退位", period="清末民初", category="政治", score=1,
       rationale="帝制终结，中华民国统一",
       orig="宣统三年十二月二十五日，退位诏书颁布", prec="day", s=(1912, 2, 12), cal="gregorian",
       sources=[wiki("辛亥革命"), book("清史稿", "卷二十五·宣统皇帝纪")],
       notes="日干支与年干支按统一公历口径计算：该日公历1912-02-12，年干支为壬子；史料农历日期为宣统三年十二月廿五日（农历仍属辛亥年腊月），传统农历纪年干支辛亥仅在备注留痕，不用于统计。"),

    ev(id="EVT-0049", name="五四运动", period="民国", category="社会", score=1,
       contested=True, rationale="思想启蒙与爱国运动；对其政治后果评价多元",
       orig="1919年5月4日至6月28日", prec="range", s=(1919, 5, 4), e=(1919, 6, 28), cal="gregorian",
       sources=[wiki("五四运动")],
       notes="自北京学生游行至中国拒签凡尔赛条约。"),

    ev(id="EVT-0050", name="九一八事变", period="民国", category="战争", score=-2,
       rationale="日本侵占东北开端，十四年抗战起点",
       orig="1931年9月18日夜，关东军炸毁柳条湖铁路并进攻沈阳北大营（九一八事变）", prec="day", s=(1931, 9, 18), cal="gregorian",
       sources=[wiki("九一八事變")],
       notes="v0.7.1 定义厘清：事变本体为1931年9月18日夜的单日节点；日军侵占东北的军事行动延续至1932年2月（1932-02-05哈尔滨沦陷，东北全境沦陷），属事变的后续军事行动，不并入事变本体区间。原区间“1931-09-18至1932-02-18”系将后续侵占混入本体，且端点1932-02-18出处不明，已弃用。"),

    ev(id="EVT-0051", name="七七事变(卢沟桥事变)", period="民国", category="战争", score=-2,
       rationale="全面抗战爆发",
       historical_arc={
           "immediate": "1937年7月7日卢沟桥事变，中国全面抗战开始。",
           "assessment": "当年：全面抗战爆发；战争进程链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1937-1938", "events": "淞沪、徐州会战；12月南京大屠杀", "impact": "民族危亡逼至极限，抗战意志坚定（南京大屠杀另有独立条目）。"},
               {"horizon": "中期", "years": "1938-1945", "events": "持久战展开，敌后战场发展", "impact": "日军陷入泥潭，战争天平移向中国（百团大战另有独立条目）。"},
               {"horizon": "远期", "years": "1945", "events": "日本投降，抗战胜利", "impact": "民族地位转折（投降另有独立条目）。"}
           ],
           "causal_status": "战争进程链（共识较强）"
       },
       orig="1937年7月7日夜，日军进攻宛平城与卢沟桥（七七事变）", prec="day", s=(1937, 7, 7), cal="gregorian",
       sources=[wiki("七七事变")],
       notes="v0.7.1 定义厘清：事变本体为1937年7月7日夜的单日节点；其后平津作战（7月28-30日北平、天津相继失守）与全面抗战属后续军事行动，不并入事变本体区间。原区间“至7月31日”系平津作战尾声，且各来源上限不一（7-29/7-30/7-31），已弃用。"),

    ev(id="EVT-0052", name="日本宣布无条件投降", period="民国", category="战争", score=2,
       contested=False, rationale="抗日战争胜利、二战结束",
       orig="1945年8月15日，昭和天皇宣读终战诏书", prec="day", s=(1945, 8, 15), cal="gregorian",
       sources=[wiki("日本投降")],
       notes="正式签署投降书为1945-09-02，中国战区受降1945-09-09；此处取宣布投降日。"),

    ev(id="EVT-0053", name="中华人民共和国开国大典", period="当代", category="政治", score=2,
       contested=True, rationale="中华人民共和国成立；历史评价本身属于当代政治议题",
       historical_arc={
           "immediate": "1949年10月1日开国大典，中华人民共和国中央人民政府成立。",
           "assessment": "当年：建国；建国链，后续不做全称延伸。",
           "chains": [
               {"horizon": "短期", "years": "1949-1953", "events": "土地改革、抗美援朝、经济恢复", "impact": "新生政权巩固，社会秩序重建。"},
               {"horizon": "中期", "years": "1953-1957", "events": "三大改造、一五计划", "impact": "社会主义制度基本建立。"},
               {"horizon": "远期", "years": "不延伸", "events": "脉络止于此；1958年后事件（大跃进、文革等）均有独立条目", "impact": "本条不把建国当作1949年后一切事件的“起源”，避免过度归因。"}
           ],
           "causal_status": "建国链；后续后果不在此条延伸"
       },
       orig="1949年10月1日", prec="day", s=(1949, 10, 1), cal="gregorian",
       sources=[{"work": "中华人民共和国大事记（1949年10月—2019年9月）", "chapter": "一九四九年",
                 "url": "https://www.ccdi.gov.cn/yaowen/201909/t20190927_201391.html",
                 "role": "authority", "verified": True,
                 "note": "“10月1日　中华人民共和国中央人民政府成立……10月1日下午2时，中央人民政府委员会举行第一次会议”经中央纪委国家监委网站刊发全文直接核对(2026-11-28)；来源为中共中央党史和文献研究院编写、新华社发布的官方编纂资料（非原始史料，按 authority 分类）"},
                wiki("中华人民共和国")],
       notes="开国大典日期。"),

    # ---- 第一批增补 (2026-11-24): 先秦至唐末 ----

    ev(id="EVT-0054", name="焚书坑儒", period="秦", category="文化", score=-2,
       contested=True, rationale="思想文化浩劫；部分学者认为坑儒规模被后世夸大",
       orig="始皇三十四年焚书，三十五年坑术士", prec="range", s=(-212, None, None), e=(-211, None, None), cal="gregorian",
       sources=[book("史记", "卷六·秦始皇本纪"), wiki("焚书坑儒", checked=False)],
       notes="仅年精度(前213-前212)；坑儒年份史料有争议。"),

    ev(id="EVT-0055", name="七国之乱", period="西汉", category="战争", score=-1,
       rationale="诸侯王叛乱被平定，中央集权加强；战争造成巨大破坏",
       orig="汉景帝前元三年正月，吴楚七国反", prec="year", s=(-153, None, None), cal="gregorian",
       sources=[book("史记", "卷一〇六·吴王濞列传"), wiki("七国之乱", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0056", name="张骞出使西域", period="西汉", category="外交", score=1,
       contested=True, rationale="凿空西域、开辟丝绸之路；初衷为联合大月氏夹击匈奴",
       orig="建元二年(一说三年)，张骞出使西域", prec="year", s=(-138, None, None), cal="gregorian", dispute_date=True,
       date_kind="approx",
       sources=[book("史记", "卷一二三·大宛列传"), wiki("张骞", checked=False)],
       notes="出处年有建元二年(前139)/三年(前138)两说；条目原文作建元二年，此处取前139并保留争议。年份不确定，date_kind=approx，排除出已核验统计。"),

    ev(id="EVT-0057", name="太初历颁行", period="西汉", category="改革", score=1,
       rationale="中国第一部完整传世的历法，确立以正月为岁首，影响此后两千年",
       orig="太初元年，颁行太初历，以正月为岁首", prec="year", s=(-103, None, None), cal="gregorian",
       sources=[book("汉书", "卷二十一·律历志"), wiki("太初历", checked=False)],
       notes="仅年精度；与本项目干支计算所用历法体系的源头相关。去重合并(2026-06-16)：已并入原EVT-0390“汉太初改历”（同一事件），保留本ID及年份。"),

    ev(id="EVT-0058", name="王莽建新", period="西汉", category="政治", score=-1,
       contested=True, rationale="外戚篡汉；托古改制失败导致大乱，评价总体负面",
       historical_arc={
           "immediate": "公元8年末至9年初王莽代汉建新（初始元年十二月受禅，始建国元年正月改国号、改元）；随后推行王田、五均、六筦等托古改制。",
           "assessment": "当年：篡位与改制启动；改制失败链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "9-17", "events": "改制扰民、币制混乱，绿林赤眉并起", "impact": "天下大乱，新政全面失败（绿林起义另有独立条目）。"},
               {"horizon": "中期", "years": "17-23", "events": "昆阳之战，新军主力覆没", "impact": "新朝军事崩溃（昆阳之战另有独立条目）。"},
               {"horizon": "远期", "years": "25", "events": "刘秀建立东汉", "impact": "东汉建立，西汉宗室复统（东汉建立另有独立条目）。"}
           ],
           "causal_status": "改制失败链（共识较强）"
       },
       orig="初始元年十一月，王莽至高庙拜受金匮神嬗（戊辰），御王冠，即真天子位，定有天下之号曰新；以十二月朔癸酉为建国元年正月之朔", prec="day", s=(9, 1, 10), cal="julian",
       lunar_month="十一月", lunar_day="二十五", gz_day_source="戊辰", reign="初始元年/始建国元年",
       sources=[book("汉书", "卷九十九上·王莽传",
                     "https://zh.wikisource.org/wiki/漢書/卷099上", verified=True,
                     note="“戊辰，莽至高廟拜受金匱神嬗。御王冠……以戊辰直定，御王冠，即真天子位，定有天下之號曰新……以十二月朔癸酉為建國元年正月之朔”原文经维基文库直接核对(2026-11-28)"),
                book("汉书", "卷九十九中·王莽传",
                     "https://zh.wikisource.org/wiki/漢書/卷099中", verified=True,
                     note="“之漢氏高廟受命。受命之日，丁卯也”“始建國元年正月朔，莽帥公侯卿士奉皇太后璽韍，上太皇太后，順符命，去漢號焉”原文经维基文库直接核对(2026-11-28)"),
                book("资治通鉴", "卷三十七·汉纪二十九",
                     "https://zh.wikisource.org/wiki/資治通鑑/卷037", verified=True,
                     note="“始建國元年…春，正月，朔，莽帥公侯卿士奉皇太后璽韍上太皇太后，順符命，去漢號焉”直接核对(2026-11-28)"),
                {"work": "二十四史月日考（汪曰桢）", "chapter": "卷十",
                 "url": "https://www.shidianguji.com/zh/book/NGJ89241200000289765846/chapter/1lqqtjc0bnzua",
                 "role": "secondary", "verified": False,
                 "note": "审校转引：系丁卯受命于初始元年十一月二十四日、戊辰即真于二十五日；本库未直接核对该书页面，仅作纪日归属旁证"},
                wiki("王莽", checked=False)],
       evidence_grade="A",
       notes="v0.7.0 修正：本记录 v0.6.0 曾以丁卯日（儒略9-01-09）锚定，审校指出丁卯仅是“受命之日”，并非称帝建新的本体日。《汉书·卷九十九上》直读原文：“以戊辰直定，御王冠，即真天子位，定有天下之号曰新”——戊辰才是正式称帝、定国号之日，今改以戊辰为准：儒略历9-01-10=推算格里历9-01-08（JDN 1724355，日干支重算=戊辰，与原文一致）。汪曰桢《二十四史月日考》系丁卯受命于十一月二十四日、戊辰即真于二十五日（转引，未直读），与丁卯（儒略9-01-09）→戊辰（9-01-10）连续干支序列自洽，故 lunar_day 补“二十五”。癸酉（儒略9-01-15=格里9-01-13）为“十二月朔改称建国元年正月朔”——同一月份的历法重命名，非相隔一月。教训与厘正：此前被弃用的“9年1月10日”说并非错误，而是戊辰即真日的儒略日期（对应丁卯受命后一日）；核对史料必须同时确认干支与具体行为/事件语义，不能只看干支相符。",
       checks=[
           "《汉书·卷九十九上·王莽传》“以戊辰直定，御王冠，即真天子位，定有天下之號曰新”原文经维基文库直接核对(2026-11-28)",
           "《汉书·卷九十九中·王莽传》“受命之日，丁卯也”原文直接核对(2026-11-28)；丁卯=受命、戊辰=即真，两个行为不可混淆",
           "《资治通鉴·卷三十七》始建国元年正月朔“去漢號焉”原文直接核对(2026-11-28)",
           "即真日戊辰→儒略历9-01-10（JDN 1724355）→推算格里历9-01-08；该日JDN重算日干支=戊辰，与原文一致",
           "“以十二月朔癸酉为建国元年正月之朔”：癸酉（儒略9-01-15）与戊辰相差五日，与连续干支序列自洽，且表明两月号为同一月之重命名",
       ]),

    ev(id="EVT-0059", name="绿林起义", period="西汉", category="战争", score=-1,
       rationale="大规模民变，导致新莽覆亡与更始政权建立",
       orig="天凤四年，王匡、王凤起兵绿林山", prec="year", s=(17, None, None), cal="gregorian",
       sources=[book("后汉书", "卷十一·刘玄传"), wiki("绿林军", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0060", name="东汉建立(刘秀称帝)", period="东汉", category="政治", score=1,
       rationale="重建汉室，光武中兴；结束新末战乱",
       orig="建武元年六月己未，刘秀即皇帝位于鄗南千秋亭", prec="day", s=(25, 8, 5), cal="julian",
       lunar_month="六月", gz_day_source="己未",
       sources=[book("后汉书", "卷一上·光武帝纪上",
                     "https://zh.wikisource.org/wiki/後漢書/卷1上", verified=True,
                     note="“六月己未，即皇帝位……於是建元為建武，大赦天下，改鄗為高邑。”原文经维基文库直接核对（抓取日期以来源缓存最早记录为准，2026-11-24）"),
                book("资治通鉴", "卷四十·汉纪三十二",
                     "https://zh.wikisource.org/wiki/資治通鑑/卷040",
                     note="编年记光武即位，待逐字核对"),
                book("二十史朔闰表", "东汉光武帝建武元年", None, verified=False, role="authority",
                     note="专业历表书目依据（陈垣编，中华书局影印本）：用于“建武元年六月己未=儒略25-08-05”之月日锚定；本库未在线直读"),
                book("三千五百年历日天象", "东汉部分", None, verified=False, role="authority",
                     note="专业历表书目依据（张培瑜编）；未在线核读"),
                {"work": "中国哲学书化计划·数据维基「建武」", "chapter": "ctext:14692",
                 "url": "https://ctext.org/datawiki.pl?if=gb&res=14692",
                 "role": "secondary", "verified": True,
                 "note": "“更始三年六月二十二己未（25年8月5日），劉秀稱帝，國號漢，是為東漢”页面经本库直接抓取核对(2026-11-28)。性质说明：ctext 数据维基为可编辑资料，本页明确注明内容据维基百科，故按 secondary 处理，不作专业历表用；英文段AI译文误作July 10，以中文段为准"},
                wiki("刘秀", checked=False)],
       evidence_grade="B",
       notes="v0.7.1 等级重判（审校裁定）：provisional B。《后汉书·光武帝纪上》明载“六月己未，即皇帝位”（primary 直读，干支确证）；“六月己未→儒略25-08-05”目前的直读依据仅为 ctext 数据维基（可编辑资料，页面注明内容据维基百科，已按 secondary 记），不能等同于专业历表，故不足以支撑A。日期 25-08-05（推算格里 25-08-03）暂时保留。恢复A的条件：取得可直读的专业历表证据（陈垣《二十史朔闰表》或张培瑜《三千五百年历日天象》的可定位电子版/影印页）。标准出典口径（勿混用）：推算格里历 25-08-03 为库内标准日期（检索/比较用）；儒略历 25-08-05 为史源口径（换算与干支复算用），两者是同一日的两种历标。内证：儒略历→JDN→日干支重算=己未与原文一致；1世纪儒略标号比推算格里历大2日。",
       checks=[
           "《后汉书·光武帝纪上》“六月己未，即皇帝位”原文经维基文库直接核对(2026-11-24)",
           "ctext数据维基「建武」(res=14692)：“更始三年六月二十二己未（25年8月5日），劉秀稱帝”页面经本库直接抓取核对(2026-11-28)；该页为可编辑维基资料，仅作旁证(secondary)",
           "建武元年六月己未→儒略历25-08-05→推算格里历25-08-03；该日JDN重算日干支=己未，与原文一致",
           "儒略历->推算格里历换算经1582年改历边界测试验证",
       ]),

    ev(id="EVT-0061", name="蔡伦改进造纸术", period="东汉", category="科技", score=2,
       rationale="造纸术改进对人类文明传播影响深远",
       orig="元兴元年，蔡伦奏上造纸之法", prec="year", s=(105, None, None), cal="gregorian",
       sources=[book("后汉书", "卷七十八·蔡伦传"), wiki("蔡伦", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0062", name="党锢之祸", period="东汉", category="政治", score=-1,
       contested=True, rationale="士大夫集团遭打击，士人政治受挫；亦有清议激化矛盾之说",
       historical_arc={
           "immediate": "166年宦官诬告李膺等“共为部党”，桓帝下诏逮捕党人，二百余人受牵连（第一次党锢）；169年再兴大狱，党人禁锢终身。",
           "assessment": "当年：宦官与士大夫的政治清算；东汉政治生态急剧恶化。",
           "chains": [
               {"horizon": "短期", "years": "166-184", "events": "清流禁锢仕途，朝政尽归宦官，卖官鬻爵公开化", "impact": "士大夫对朝廷的认同瓦解，“处士横议”转为普遍离心。"},
               {"horizon": "中期", "years": "184", "events": "黄巾起义，朝廷被迫解除党锢、起用党人子弟", "impact": "为时已晚；州牧坐大，地方军阀化开始。"},
               {"horizon": "远期", "years": "189-220", "events": "董卓之乱、群雄割据、汉亡", "impact": "党锢是汉末士心离散最早的制度性伤口（多因之一，因果强度中等）。"}
           ],
           "causal_status": "加速衰亡的节点；多因链之一"
       },
       orig="延熹九年、建宁二年，两次党锢之祸", prec="year", s=(166, None, None), cal="gregorian", gz_year_override=("丙午", "gregorian_year", "合叙两次党锢，以第一次(延熹九年，公历166=丙午)记年；第一次捕党人在延熹九年十二月(推算格里167-01-08~02-05，该月公历年柱丁未、史载延熹九年属丙午)；第二次建宁二年(169=己酉)。年度精度取起点年份，阶段各自年柱见注。"),
       sources=[book("后汉书", "卷六十七·党锢列传"), wiki("党锢之祸", checked=False)],
       notes="仅年精度；以第一次党锢(166)记年，第二次在其后三年。"),

    ev(id="EVT-0063", name="董卓之乱", period="东汉", category="战争", score=-2,
       rationale="废立天子、焚洛阳，汉末军阀混战开端",
       orig="中平六年，董卓入洛阳，废少帝立献帝", prec="year", s=(189, None, None), cal="gregorian",
       sources=[book("后汉书", "卷七十二·董卓列传"), wiki("董卓", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0064", name="官渡之战", period="东汉", category="战争", score=1,
       contested=True, rationale="曹操以少胜袁绍，奠定北方统一基础；战争本身破坏巨大",
       orig="建安五年，曹操大败袁绍于官渡", prec="year", s=(200, None, None), cal="gregorian",
       sources=[book("三国志", "卷一·武帝纪"), wiki("官渡之战", checked=False)],
       notes="仅年精度；具体开战月日有异说。"),

    ev(id="EVT-0065", name="刘备称帝(蜀汉建立)", period="三国", category="政治", score=0,
       rationale="三国鼎立格局正式形成之一环；政权更替节点",
       orig="章武元年四月，刘备即皇帝位于成都", prec="range", s=(221, 5, 10), e=(221, 6, 7), lunar_month=4, cal="gregorian", window=True,
       sources=[book("三国志", "卷三十二·先主传"), wiki("刘备", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「章武元年四月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 221-05-10～221-06-07；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0066", name="诸葛亮北伐", period="三国", category="战争", score=-1,
       contested=True, rationale="连年北伐未成，消耗蜀汉国力；鞠躬尽瘁形象影响深远",
       orig="建兴六年至十二年，诸葛亮屡出祁山", prec="range", s=(228, None, None), e=(234, None, None), cal="gregorian",
       sources=[book("三国志", "卷三十五·诸葛亮传"), wiki("诸葛亮北伐", checked=False)],
       notes="仅年精度区间。"),

    ev(id="EVT-0067", name="孙权称帝(孙吴建立)", period="三国", category="政治", score=0,
       rationale="三国鼎立最终定型",
       orig="黄龙元年四月，孙权称帝于武昌", prec="range", s=(229, 5, 11), e=(229, 6, 9), lunar_month=4, cal="gregorian", window=True,
       sources=[book("三国志", "卷四十七·吴主传"), wiki("孙权", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「黄龙元年四月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 229-05-11～229-06-09；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0068", name="高平陵之变", period="三国", category="政治", score=0,
       contested=True, rationale="司马氏夺取曹魏实权的转折点",
       historical_arc={
           "immediate": "249年司马懿趁曹爽陪帝谒陵发动政变，诛曹爽一党，曹魏大权落入司马氏。",
           "assessment": "当年：宫廷政变；篡权—禅代—内乱链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "249-254", "events": "司马师、司马昭相继掌权，曹魏形同虚设", "impact": "皇权架空，淮南三叛皆平。"},
               {"horizon": "中期", "years": "265-266", "events": "司马炎代魏，西晋建立", "impact": "魏晋禅代完成（司马炎代魏另有独立条目）。"},
               {"horizon": "远期", "years": "291-316", "events": "八王之乱、永嘉之乱", "impact": "西晋速亡，北方大乱（各有独立条目）。"}
           ],
           "causal_status": "篡权—禅代—内乱链（共识较强）"
       },
       orig="正始十年正月甲午，司马懿发动政变", prec="day", s=(249, 2, 5), cal="julian", gz_day_source="甲午",
       sources=[wiki("高平陵之变", checked=False), book("晋书", "卷一·宣帝纪",
                url="https://zh.wikisource.org/wiki/晉書/卷001", verified=True,
                note="“嘉平元年春正月甲午，天子谒高平陵”原文经维基文库《晉書/卷001》核对(2026-11-24)")],
       evidence_grade="A",
       notes="249-02-05 为儒略历；公元3世纪儒略历与推算格里历相差0日，换算后同为 249-02-05。《晋书·宣帝纪》明载“正月甲午”，该日重算日干支亦为甲午，一致。月柱订正(2026-06-16)：该日紧邻立春交节，历法适配器的历史节气时刻与独立天文复算相差约2日，月柱存两说——sxtwl适配器得乙丑、独立复算得丙寅。不硬编码具体值，标记 month_certainty=ambiguous 并保留 month_candidates[丙寅,乙丑]，待节气时刻口径厘定后再定唯一月柱。",
       checks=[
           "《晋书·宣帝纪》“嘉平元年春正月甲午，天子谒高平陵”与 JDN 算法重算一致(维基文库原文)",
           "儒略历->推算格里历换算经改历边界测试验证",
       ]),

    ev(id="EVT-0069", name="蜀汉灭亡", period="三国", category="战争", score=-1,
       rationale="三国鼎立瓦解的第一步",
       orig="炎兴元年，后主刘禅出降", prec="year", s=(263, None, None), cal="gregorian",
       sources=[book("三国志", "卷三十三·后主传"), wiki("蜀汉", checked=False)],
       notes="仅年精度；邓艾入成都之月日各源表述不一。"),

    ev(id="EVT-0070", name="八王之乱", period="西晋", category="政治", score=-2,
       rationale="宗室内战耗尽国力，直接引发五胡乱华",
       orig="元康元年至光熙元年，八王之乱（291-306）", prec="range", s=(291, None, None), e=(306, None, None), cal="gregorian",
       sources=[book("晋书", "卷五十九·汝南王亮传等"), wiki("八王之乱", checked=False)],
       notes="史籍旧写“永平元年”系讹（惠帝无永平年号），正为元康元年。事件阶段厘清：290年武帝崩、惠帝即位、杨骏专权为前史；291年贾后与楚王玮杀杨骏、汝南王亮、卫瓘，宗室混战正式爆发，故起年取291；至光熙元年（306）惠帝崩止。此为前史与正式爆发的阶段区分，不是日期争议，已撤销 dispute_date。"),

    ev(id="EVT-0071", name="西晋灭亡", period="西晋", category="战争", score=-2,
       rationale="匈奴刘曜陷长安，中原沦陷",
       orig="建兴四年，刘曜陷长安，愍帝出降", prec="year", s=(316, None, None), cal="gregorian",
       sources=[book("晋书", "卷五·孝愍帝纪"), wiki("西晋", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0072", name="东晋建立", period="东晋", category="政治", score=1,
       contested=True, rationale="保全汉文化政权于江南；亦标志南北分裂长期化",
       orig="建武元年，司马睿称晋王于建康", prec="year", s=(317, None, None), cal="gregorian",
       sources=[book("晋书", "卷六·元帝纪"), wiki("东晋", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0073", name="刘裕代晋(南朝宋建立)", period="南北朝", category="政治", score=0,
       rationale="南朝开端，寒门武人政治取代门阀政治",
       orig="元熙二年，刘裕受禅建宋", prec="year", s=(420, None, None), cal="gregorian",
       sources=[book("宋书", "卷一·武帝纪"), wiki("刘裕", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0074", name="隋灭陈统一", period="隋", category="战争", score=1,
       contested=True, rationale="结束近三百年分裂；战争破坏相对有限",
       orig="开皇九年正月甲申，隋军入建康，陈后主被俘，陈亡", prec="day", s=(589, 2, 12), lunar_month=1, lunar_day=20, gz_day_source="甲申", cal="gregorian",
       sources=[book("隋书", "卷二·高祖纪"), book("陈书", "卷六·后主本纪"), wiki("隋滅陳之戰", checked=False)],
       notes="日期精度提升(2026-06-16→再细化到日)：原仅『开皇九年正月』(月精度)。据《陈书》卷六，建康失守、陈后主被俘在开皇九年正月甲申（陈祯明三年正月）。经 sxtwl 逆向换算，开皇九年正月甲申=正月二十日=推算格里历 589-02-12；日干支甲申经 JDN 复算一致。证据等级仍 B（《陈书》原文未在本库直读，待补点校本核读）；月精度窗口撤销，改记实际失守日。",
       checks=["开皇九年正月为建寅月；甲申为该月第20日，逆向换算得 589-02-12，日干支与《陈书》所记甲申一致",
               "旧存『正月月朔区间 589-01-24~589-02-22』系月精度窗口，已据史料纪日更新为实际单日",
               "去重合并(2026-06-16)：已并入原EVT-0315“隋平陈·南北统一”（同一事件），保留本ID及日精度"]),

    ev(id="EVT-0075", name="会昌毁佛", period="唐", category="文化", score=-1,
       contested=True, rationale="佛教文物典籍大量损毁；亦含抑制寺院经济的财政目的",
       orig="会昌五年，武宗诏毁佛寺", prec="year", s=(845, None, None), cal="gregorian",
       sources=[book("旧唐书", "卷十八上·武宗纪"), wiki("唐武宗", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0076", name="黄巢起义", period="唐", category="战争", score=-2,
       contested=True, rationale="唐末最大民变，加速唐朝崩溃；亦重创门阀士族",
       historical_arc={
           "immediate": "875年王仙芝起兵后，黄巢响应，八八〇年入长安自称大齐皇帝。",
           "assessment": "当年：民变爆发；加速唐亡链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "880-884", "events": "黄巢入长安建大齐；唐廷流亡，随即借李克用等藩镇兵反攻", "impact": "唐廷权威彻底破产，彻底依赖藩镇军队。"},
               {"horizon": "中期", "years": "884-907", "events": "朱温等藩镇坐大，灭黄巢后取代唐室", "impact": "藩镇割据固化，907年朱温篡唐（唐亡另有独立条目）。"},
               {"horizon": "远期", "years": "后期不延伸", "events": "停止延伸；五代十国已有独立条目", "impact": "脉络止于黄巢对唐室的致命打击。"}
           ],
           "causal_status": "加速唐亡链（共识较强）"
       },
       orig="乾符二年（875），黄巢响应王仙芝起兵于冤句", prec="year", s=(875, None, None), cal="gregorian",
       sources=[book("旧唐书", "卷二〇〇下·黄巢传"), wiki("黄巢", checked=False)],
       notes="事件阶段厘清：875年（乾符二年）黄巢聚众响应王仙芝起兵；876年（乾符三年）王、黄分兵转战，为起兵之后的独立阶段，不是“起兵年”的另一说。起兵元年取875，撤销日期争议标记。"),

    # ---- 第二批增补: 宋元明 ----

    ev(id="EVT-0077", name="澶渊之盟", period="北宋", category="外交", score=-1,
       contested=True, rationale="岁币换和平，宋辽百余年无大战；屈辱外交争议并存",
       orig="景德元年十二月，宋辽交换誓书订澶渊之盟（宋方十二月七日丙戌；辽方十二月十二日辛卯）", prec="day", s=(1005, 1, 25), lunar_month=12, lunar_day=7, gz_day_source="丙戌", cal="gregorian", gz_year_override=("乙巳", "gregorian_year", "公历1005年(乙巳)；史料纪年宋景德元年/辽统和二十二年为甲辰年，两誓书亦署甲辰；史载古历年柱甲辰、立春(1005-01-25在立春前)亦甲辰——三口径并存，统计默认取公历乙巳，另两口见 ganzhi.year_lunar/year_lichun。"),
       sources=[book("宋史", "卷七·真宗纪"), book("契丹国志", "卷二十·澶渊誓书"), wiki("澶渊之盟", checked=False)],
       notes="日期精度提升(2026-06-16→再细化到日)：原仅『景德元年十二月』(月精度)。据《契丹国志》卷二十收录之双方誓书：宋方誓书署『十二月七日丙戌』，辽方誓书署『十二月十二日辛卯』。经 sxtwl 逆向换算，丙戌(初七)=推算格里 1005-01-25，辛卯(十二)=1005-01-30。两誓书为『不同节点』，本条主日期取宋方誓书(丙戌)为盟成之日，辽方(辛卯)另记于 conflicts，不合并为单日。证据等级仍 B（《契丹国志》原文未在本库直读）。",
       checks=["十二月七日丙戌=1005-01-25；十二月十二日辛卯=1005-01-30，均经 sxtwl 逆向换算并与干支复算一致",
               "旧存『十二月月朔区间 1005-01-19~1005-02-17』系月精度窗口，已据誓书纪日更新为宋方誓书日"],
       conflicts=[{"field": "签订日", "values": ["宋方誓书 丙戌 1005-01-25（主）", "辽方誓书 辛卯 1005-01-30"], "resolution": "两誓书为不同节点，分注；主日期取宋方誓书丙戌，辽方另记不合并"}]),

    ev(id="EVT-0078", name="庆历新政", period="北宋", category="改革", score=1,
       contested=True, rationale="范仲淹改革尝试，一年而罢；为王安石变法先声",
       orig="庆历三年，范仲淹等推行新政", prec="year", s=(1043, None, None), cal="gregorian",
       sources=[book("宋史", "卷三一四·范仲淹传"), wiki("庆历新政", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0079", name="岳飞遇害", period="南宋", category="政治", score=-1,
       contested=True, rationale="自毁长城，制约北伐；赐死于狱中",
       orig="绍兴十一年十二月廿九，岳飞遇害于临安", prec="day", s=(1142, 1, 27), cal="julian",
       sources=[wiki("岳飞", checked=False), book("宋史", "卷三六五·岳飞传"),
                book("宋史", "卷二十九·高宗纪",
                     url="https://zh.wikisource.org/wiki/宋史/卷029", verified=True,
                     note="“癸巳，赐岳飞死于大理寺，斩其子云及张宪于市”原文经维基文库《宋史/卷029》核对(2026-11-24)")],
       evidence_grade="A",
       notes="1142-01-27 为儒略历，公元12世纪儒略历较推算格里历早7日，换算为 1142-02-03；《宋史·高宗纪》明载“癸巳，赐岳飞死”，该日重算日干支亦为癸巳，一致。",
       checks=[
           "《宋史·高宗纪》“癸巳，赐岳飞死于大理寺”与 JDN 算法重算一致(维基文库原文)",
           "儒略历->推算格里历换算经改历边界测试验证",
       ]),

    ev(id="EVT-0080", name="采石之战", period="南宋", category="战争", score=1,
       contested=True, rationale="虞允文大败金军，保全南宋；金主完颜亮死于内变",
       orig="绍兴三十一年十一月，采石之战", prec="range", s=(1161, 11, 26), e=(1161, 12, 25), lunar_month=11, cal="gregorian", window=True,
       sources=[book("宋史", "卷三八三·虞允文传"), wiki("采石之战", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「绍兴三十一年十一月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1161-11-26～1161-12-25；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0081", name="元朝建立(改国号大元)", period="蒙古", category="政治", score=1,
       contested=True, rationale="忽必烈行汉制、定国号；统一进程伴随大规模战争",
       orig="至元八年十一月乙亥，忽必烈改国号大元", prec="day", s=(1271, 12, 18), cal="julian", gz_day_source="乙亥",
       sources=[wiki("元朝", checked=False), book("元史", "卷七·世祖纪")],
       notes="条目日期按儒略历换算(1271-12-18 -> 推算格里历1271-12-25，公元13世纪相差7日)。史料明载“十一月乙亥”，2026-11-28 经历法工具复算：1271-12-25 之推算格里日干支为乙亥，干支独立验证一致。"),

    ev(id="EVT-0082", name="临安降元", period="南宋", category="战争", score=-2,
       rationale="南宋朝廷投降，抗元进入尾声",
       orig="德祐二年正月，临安降元", prec="range", s=(1276, 1, 25), e=(1276, 2, 23), lunar_month=1, cal="gregorian", window=True,
       sources=[book("宋史", "卷四十七·瀛国公纪"), wiki("宋恭帝", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「德祐二年正月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1276-01-25～1276-02-23；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0083", name="靖难之役", period="明", category="战争", score=-2,
       contested=True, rationale="三年内战，建文旧臣遭清洗；朱棣夺位后开创永乐盛世",
       orig="建文元年七月至四年六月，靖难之役", prec="range", s=(1399, None, None), e=(1402, 7, 13), cal="julian",
       sources=[book("明史", "卷五至卷八·成祖纪"), wiki("靖难之役", checked=False)],
       notes="起点仅年精度；终点为南京陷落日(儒略历1402-07-13 -> 推算格里历1402-07-22)。"),

    ev(id="EVT-0084", name="燕军攻陷南京(建文帝失踪)", period="明", category="政治", kind="node",
       parent_event_id="EVT-0083", score=0,
       rationale="靖难之役决定性节点；建文帝下落成谜",
       orig="建文四年六月十三，燕军入南京", prec="day", s=(1402, 7, 13), cal="julian",
       sources=[wiki("靖难之役", checked=False), book("明史", "卷四·恭闵帝纪",
                url="https://zh.wikisource.org/wiki/明史/卷4", verified=True,
                note="“乙丑，燕兵犯金川门……纳燕兵，都城陷”原文经维基文库《明史/卷4》核对(2026-11-24)")],
       evidence_grade="A",
       notes="节点记录，不与整体事件重复计入主统计；日期按儒略历换算为推算格里历1402-07-22；《明史》载都城陷于“乙丑”，与算法重算一致。",
       checks=[
           "《明史·恭闵帝纪》“乙丑……都城陷”与 JDN 算法重算一致(维基文库原文)",
           "儒略历->推算格里历换算经改历边界测试验证",
       ]),

    ev(id="EVT-0085", name="迁都北京", period="明", category="政治", score=1,
       contested=True, rationale="天子守国门，奠定北京六百年首都地位；营建耗资巨大",
       orig="永乐十九年正月，正式迁都北京", prec="range", s=(1421, 2, 11), e=(1421, 3, 12), lunar_month=1, cal="gregorian", window=True,
       sources=[book("明史", "卷七·成祖纪"), wiki("明成祖", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「永乐十九年正月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1421-02-11～1421-03-12；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0086", name="隆庆开关", period="明", category="改革", score=1,
       contested=True, rationale="部分解除海禁，白银流入促成商品经济繁荣",
       orig="隆庆元年，开海禁于月港", prec="year", s=(1567, None, None), cal="gregorian",
       sources=[wiki("隆庆开关", checked=False), book("明史", "卷八十一·食货志")],
       notes="仅年精度。"),

    ev(id="EVT-0087", name="张居正改革", period="明", category="改革", score=1,
       contested=True, rationale="一条鞭法与考成法，短暂中兴；身后遭清算",
       orig="万历元年，张居正柄政推行改革", prec="year", s=(1572, None, None), cal="gregorian",
       sources=[book("明史", "卷二一三·张居正传"), wiki("张居正", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0088", name="万历朝鲜之役", period="明", category="战争", score=1,
       contested=True, rationale="援朝抗日胜利，维护东亚秩序；明军与国库损耗巨大",
       orig="万历二十年至二十六年，援朝抗倭", prec="range", s=(1592, None, None), e=(1598, None, None), cal="gregorian",
       sources=[book("明史", "卷三二〇·朝鲜传"), wiki("万历朝鲜之役", checked=False)],
       notes="仅年精度区间。"),

    ev(id="EVT-0089", name="后金建立", period="明", category="政治", score=0,
       rationale="努尔哈赤称汗建元，清朝前身；东北格局转折",
       orig="万历四十四年，努尔哈赤称汗建后金", prec="year", s=(1616, None, None), cal="gregorian",
       sources=[book("清太祖实录", "卷四"), wiki("后金", checked=False)],
       notes="仅年精度。"),

    # ---- 第三批增补: 清代 ----

    ev(id="EVT-0090", name="郑成功收复台湾", period="明郑", category="战争", score=1,
       contested=True, rationale="驱逐荷兰殖民者，开发台湾；明郑立国亦有争议",
       orig="永历十五年十二月，荷兰殖民者投降", prec="day", s=(1662, 2, 1), cal="gregorian",
       sources=[wiki("鄭成功攻台之役", checked=False), book("清史稿", "卷五百·郑成功传")],
       notes="投降条约签订日1662-02-01为格里历(荷方纪年)，与本条史料永历十五年十二月对应。"),

    ev(id="EVT-0091", name="三藩之乱", period="清", category="战争", score=-2,
       rationale="八年内战，南方残破；平定后中央集权强化",
       orig="康熙十二年至二十年，三藩之乱", prec="range", s=(1673, None, None), e=(1681, None, None), cal="gregorian",
       sources=[book("清史稿", "卷六·圣祖本纪"), wiki("三藩之乱", checked=False)],
       notes="仅年精度区间。"),

    ev(id="EVT-0092", name="清统一台湾", period="清", category="战争", score=1,
       contested=True, rationale="结束明郑割据，台湾入版图；战争规模有限",
       orig="康熙二十二年，澎湖海战，郑克塽降", prec="year", s=(1683, None, None), cal="gregorian",
       sources=[book("清史稿", "卷六·圣祖本纪"), wiki("澎湖海战", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0093", name="平定准噶尔", period="清", category="战争", score=1,
       contested=True, rationale="解决西北边患、奠定新疆版图；战争手段残酷",
       orig="乾隆二十年至二十四年，平准噶尔", prec="range", s=(1755, None, None), e=(1759, None, None), cal="gregorian",
       sources=[book("清史稿", "卷十一·高宗本纪"), wiki("准噶尔汗国", checked=False)],
       notes="仅年精度区间；含平定大小和卓。"),

    ev(id="EVT-0094", name="马戛尔尼使团觐见乾隆", period="清", category="外交", score=0,
       contested=True, rationale="中西外交礼仪冲突的象征；亦有史料认为交往较为顺利",
       orig="乾隆五十八年八月，觐见于热河万树园", prec="day", s=(1793, 9, 14), cal="gregorian",
       sources=[wiki("马戛尔尼使团", checked=False)],
       notes="觐见日1793-09-14为格里历。"),

    ev(id="EVT-0095", name="川楚白莲教起义", period="清", category="战争", score=-2,
       rationale="九年民变，清军费耗巨万，盛世转衰的征兆",
       orig="嘉庆元年至九年，川楚白莲教起义", prec="range", s=(1796, None, None), e=(1804, None, None), cal="gregorian",
       sources=[book("清史稿", "卷十六·仁宗本纪"), wiki("川楚白莲教起义", checked=False)],
       notes="仅年精度区间。"),

    ev(id="EVT-0096", name="虎门销烟", period="清", category="社会", score=1,
       contested=True, rationale="禁烟壮举、民族象征；亦成为英国发动战争的借口",
       orig="道光十九年四月至五月，虎门销烟", prec="range", s=(1839, 6, 3), e=(1839, 6, 25), cal="gregorian",
       sources=[wiki("虎门销烟", checked=False), book("清史稿", "卷十九·宣宗本纪")],
       notes="条目原文为“6月3日开始，共历时23天”，终点6月25日系据实推算，非原文直载。"),

    ev(id="EVT-0097", name="南京条约签订", period="清", category="外交", score=-2,
       rationale="中国近代第一个不平等条约，割香港、开五口、赔款",
       orig="道光二十二年七月二十四日", prec="day", s=(1842, 8, 29), cal="gregorian",
       sources=[wiki("南京条约", checked=False), book("清史稿", "卷十九·宣宗本纪")],
       notes="签订日1842-08-29(格里历)。"),

    ev(id="EVT-0098", name="太平军攻克江宁(南京)", period="清", category="战争", score=-1,
       contested=True, rationale="农民政权占据江南核心城市，与清对峙十余年；战乱人口损失巨大",
       orig="咸丰三年二月，太平军克江宁", prec="day", s=(1853, 3, 19), cal="gregorian",
       sources=[wiki("太平天国", checked=False), book("清史稿", "卷四七五·洪秀全传")],
       notes="3月19日克城(条目该日期经自动核对)；3月29日改称天京并定都。"),

    ev(id="EVT-0099", name="第二次鸦片战争", period="清", category="战争", score=-2,
       rationale="英法联军侵华，圆明园被焚、更多不平等条约",
       orig="咸丰六年至十年，第二次鸦片战争", prec="range", s=(1856, 10, None), e=(1860, 10, None), cal="gregorian",
       sources=[wiki("第二次鸦片战争", checked=False)],
       notes="以亚罗号事件(1856年10月)至北京条约(1860年10月)为区间，仅月精度。"),

    ev(id="EVT-0100", name="中英天津条约签订", period="清", category="外交", score=-1,
       rationale="增开商埠、允许公使驻京；同一批条约尚有中美(6-18)、中法(6-27)、中俄(6-13)者",
       orig="咸丰八年五月，中英天津条约签订", prec="day", s=(1858, 6, 26), cal="gregorian",
       sources=[wiki("天津条约", checked=False)],
       notes="中英条约签订日1858-06-26(格里历)。"),

    ev(id="EVT-0101", name="火烧圆明园", period="清", category="战争", score=-2,
       rationale="英法联军焚掠圆明园，文化浩劫",
       orig="咸丰十年九月，英法联军焚圆明园", prec="day", s=(1860, 10, 18), cal="gregorian",
       sources=[wiki("圆明园", checked=False)],
       notes="纵火始于1860-10-18(格里历)，焚烧持续至次日。"),

    ev(id="EVT-0102", name="中英北京条约签订", period="清", category="外交", score=-1,
       rationale="割九龙、增开天津；中法条约次日签订",
       orig="咸丰十年九月，中英北京条约签订", prec="day", s=(1860, 10, 24), cal="gregorian",
       sources=[wiki("北京条约", checked=False)],
       notes="中英条约签订日1860-10-24(格里历)。"),

    ev(id="EVT-0103", name="辛酉政变", period="清", category="政治", score=-1,
       contested=True, rationale="慈禧夺取政权，开启近半世纪女主统治；评价分歧",
       historical_arc={
           "immediate": "1861年咸丰帝热河驾崩，两宫太后与恭亲王发动政变诛杀顾命八大臣，慈禧掌权。",
           "assessment": "当年：政变夺权；权力结构链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1861-1875", "events": "垂帘听政，同治帝幼年，洋务运动启动", "impact": "太后垂帘体制确立，自强运动在中枢主导下展开（洋务运动另有独立条目）。"},
               {"horizon": "中期", "years": "1875-1908", "events": "慈禧长期掌权，政出多门", "impact": "政治中枢僵化，朝政保守。"},
               {"horizon": "远期", "years": "后期不延伸", "events": "停止延伸；光绪去世、清末政局另有独立条目", "impact": "脉络止于中枢权力结构的确立。"}
           ],
           "causal_status": "权力结构链（共识较强）"
       },
       orig="咸丰十一年九月，慈禧等发动政变", prec="day", s=(1861, 11, 2), cal="gregorian",
       sources=[wiki("辛酉政变", checked=False), book("清史稿", "卷二十一·穆宗本纪")],
       notes="政变发动日1861-11-02(格里历)。"),

    ev(id="EVT-0104", name="洋务运动", period="清", category="改革", score=1,
       contested=True, rationale="近代工业化开端；甲午战败标志其失败",
       orig="同治元年至光绪二十一年，洋务运动", prec="range", s=(1861, None, None), e=(1895, None, None), cal="gregorian",
       sources=[wiki("洋务运动", checked=False)],
       notes="仅年精度区间；起讫年学界表述略有出入。"),

    ev(id="EVT-0105", name="中法战争", period="清", category="战争", score=-1,
       contested=True, rationale="镇南关大捷后仍签约失越南宗主权，“不败而败”",
       orig="光绪九年至十一年，中法战争", prec="range", s=(1883, 12, None), e=(1885, 6, 9), cal="gregorian",
       sources=[wiki("中法战争", checked=False)],
       notes="以山西之战(1883年12月)至中法新约(1885-06-09)为区间；起点仅月精度。"),

    ev(id="EVT-0106", name="戊戌政变", period="清", category="政治", score=-1,
       contested=True, rationale="慈禧重新训政，变法失败、六君子遇害",
       orig="光绪二十四年八月，慈禧发动政变", prec="day", s=(1898, 9, 21), cal="gregorian",
       sources=[wiki("戊戌政变", checked=False)],
       notes="政变发动日1898-09-21(格里历)。"),

    ev(id="EVT-0107", name="义和团运动", period="清", category="社会", score=-2,
       contested=True, rationale="反帝爱国运动；盲目排外与八国联军侵华相连",
       orig="光绪二十五年至二十七年，义和团运动", prec="range", s=(1899, None, None), e=(1901, None, None), cal="gregorian",
       sources=[wiki("义和团运动", checked=False)],
       notes="仅年精度区间。"),

    ev(id="EVT-0108", name="八国联军攻占北京", period="清", category="战争", score=-2,
       rationale="京师陷落、西逃西安，庚子国难顶点",
       orig="光绪二十六年七月，联军入京师", prec="day", s=(1900, 8, 14), cal="gregorian",
       sources=[wiki("八国联军", checked=False)],
       notes="联军攻入北京日1900-08-14(格里历)。"),

    ev(id="EVT-0109", name="辛丑条约签订", period="清", category="外交", score=-2,
       rationale="赔款四亿五千万两，中国完全陷入半殖民地",
       orig="光绪二十七年七月二十五日", prec="day", s=(1901, 9, 7), cal="gregorian",
       sources=[wiki("辛丑条约", checked=False), book("清史稿", "卷二十四·德宗本纪")],
       notes="签订日1901-09-07(格里历)。"),

    # ---- 第四批增补: 清末至当代 ----

    ev(id="EVT-0110", name="同盟会成立", period="清", category="政治", score=1,
       contested=True, rationale="第一个全国性革命政党，辛亥革命的领导核心",
       orig="光绪三十一年七月，同盟会成立于东京", prec="day", s=(1905, 8, 20), cal="gregorian",
       sources=[wiki("中国同盟会", checked=False)],
       notes="成立大会日1905-08-20(格里历)。"),

    ev(id="EVT-0111", name="废除科举", period="清", category="改革", score=1,
       contested=True, rationale="终结千年科举，新式教育确立；传统士人阶层断裂的代价",
       orig="光绪三十一年八月初四，诏停科举", prec="day", s=(1905, 9, 2), cal="gregorian",
       sources=[wiki("科举", checked=False), book("清史稿", "卷二十四·德宗本纪")],
       notes="日期据光绪三十一年八月初四上谕折算为1905-09-02；条目原文仅载年份，日精度待核点上谕原文。"),

    ev(id="EVT-0112", name="中华民国成立", period="民国", category="政治", score=1,
       contested=True, rationale="亚洲第一个共和国；此后数十年动荡亦与之相连",
       orig="1911年农历十一月十三日，孙中山就任临时大总统", prec="day", s=(1912, 1, 1), cal="gregorian",
       sources=[wiki("中华民国", checked=False)],
       notes="就职日为1912-01-01(格里历)。"),

    ev(id="EVT-0113", name="新文化运动", period="民国", category="文化", score=1,
       contested=True, rationale="思想启蒙、白话文与科学精神；全盘反传统亦有争议",
       orig="1915年9月15日，青年杂志创刊", prec="day", s=(1915, 9, 15), cal="gregorian",
       sources=[wiki("新文化运动", checked=False)],
       notes="《青年杂志》创刊日。"),

    ev(id="EVT-0114", name="袁世凯称帝(洪宪帝制)", period="民国", category="政治", score=-2,
       rationale="复辟帝制，护国战争爆发，民国初年宪政受挫",
       orig="1915年12月12日，袁世凯宣布接受帝位", prec="range", s=(1915, 12, 12), e=(1916, 3, 22), cal="gregorian",
       sources=[wiki("洪宪帝制", checked=False)],
       notes="宣布接受帝位至取消帝制。"),

    ev(id="EVT-0115", name="张勋复辟", period="民国", category="政治", score=-1,
       rationale="拥溥仪复辟，十二日而败；暴露共和根基脆弱",
       orig="1917年7月1日，张勋拥溥仪复辟", prec="range", s=(1917, 7, 1), e=(1917, 7, 12), cal="gregorian",
       sources=[wiki("张勋复辟", checked=False)],
       notes="复辟至讨逆军收复北京。"),

    ev(id="EVT-0116", name="中共一大召开", period="民国", category="政治", score=0,
       contested=True, rationale="中国共产党诞生；历史评价属当代政治议题，此处取中性",
       orig="1921年7月23日，中共一大开幕", prec="range", s=(1921, 7, 23), e=(1921, 8, None), cal="gregorian",
       sources=[wiki("中国共产党第一次全国代表大会", checked=False)],
       notes="开幕日7月23日为党史研究确认；闭幕日有7月31日/8月初等说。"),

    ev(id="EVT-0117", name="黄埔军校成立", period="民国", category="政治", score=0,
       contested=True, rationale="培养近代军事政治人才；国共合作产物",
       orig="1924年6月16日，黄埔军校开学", prec="day", s=(1924, 6, 16), cal="gregorian",
       sources=[wiki("黄埔军校", checked=False)],
       notes="开学典礼日。"),

    ev(id="EVT-0118", name="北伐誓师", period="民国", category="战争", score=1,
       contested=True, rationale="形式统一全国；后续国共分裂与内战代价",
       orig="1926年7月9日，国民革命军誓师北伐", prec="day", s=(1926, 7, 9), cal="gregorian",
       sources=[wiki("国民革命军北伐", checked=False)],
       notes="总司令就职暨誓师日。"),

    ev(id="EVT-0119", name="南昌起义", period="民国", category="战争", score=0,
       contested=True, rationale="中共独立领导武装斗争开端；历史评价属当代议题，取中性",
       orig="1927年8月1日，南昌起义", prec="day", s=(1927, 8, 1), cal="gregorian",
       sources=[wiki("南昌起义", checked=False)],
       notes="起义日，后为建军节。"),

    ev(id="EVT-0120", name="东北易帜", period="民国", category="政治", score=1,
       contested=True, rationale="形式统一告成；东北主权回归中央政府",
       orig="1928年12月29日，东北易帜", prec="day", s=(1928, 12, 29), cal="gregorian",
       sources=[wiki("东北易帜", checked=False)],
       notes="易帜通电日。"),

    ev(id="EVT-0121", name="红军长征", period="民国", category="战争", score=1,
       contested=True, rationale="战略转移成功保存力量；出发日期与过程评价多元",
       historical_arc={
           "immediate": "1934年10月中央红军被迫战略转移，1936年10月三大主力会师。",
           "assessment": "当年：战略转移；转折链，评价多元。",
           "chains": [
               {"horizon": "短期", "years": "1935-1936", "events": "遵义会议、四渡赤水、雪山草地", "impact": "红军转危为安（遵义会议另有独立条目）。"},
               {"horizon": "中期", "years": "1937-1945", "events": "抗日民族统一战线，敌后根据地发展", "impact": "中共力量在抗战中壮大。"},
               {"horizon": "远期", "years": "后期不延伸", "events": "停止延伸；解放战争、建国已有独立条目", "impact": "脉络止于长征保存力量本身。"}
           ],
           "causal_status": "转折链（当代政治议题，评价多元）"
       },
       orig="1934年10月至1936年10月，红军长征", prec="range", s=(1934, 10, None), e=(1936, 10, 22), cal="gregorian",
       sources=[wiki("长征", checked=False)],
       notes="起点中央红军出发日有10月10日/16日等说，故起点仅月精度；终点取三大主力会师(1936-10-22)。"),

    ev(id="EVT-0122", name="遵义会议", period="民国", category="政治", score=0,
       contested=True, rationale="中共领导权更替的关键会议；评价属当代议题",
       historical_arc={
           "immediate": "1935年1月遵义会议检讨军事路线，毛泽东进入核心领导层。",
           "assessment": "当年：会议本身；转折链，当代政治议题。",
           "chains": [
               {"horizon": "短期", "years": "1935-1936", "events": "长征转危为安，红军主力会师", "impact": "领导核心与军事路线稳定下来。"},
               {"horizon": "中期", "years": "1937-1945", "events": "敌后抗日根据地扩展", "impact": "中共由被动转为主动，力量壮大。"},
               {"horizon": "远期", "years": "后期不延伸", "events": "停止延伸；解放战争、建国另有独立条目", "impact": "脉络止于领导层与路线定型。"}
           ],
           "causal_status": "转折链（当代政治议题）"
       },
       orig="1935年1月15日至17日，遵义会议", prec="range", s=(1935, 1, 15), e=(1935, 1, 17), cal="gregorian",
       sources=[wiki("遵义会议", checked=False)],
       notes="会议起止日。"),

    ev(id="EVT-0123", name="西安事变", period="民国", category="政治", score=0,
       contested=True, rationale="逼蒋抗日促成统一战线；兵谏方式争议",
       orig="1936年12月12日，西安事变", prec="day", s=(1936, 12, 12), cal="gregorian",
       sources=[wiki("西安事变", checked=False)],
       notes="事变发动日。"),

    ev(id="EVT-0124", name="南京大屠杀", period="民国", category="战争", score=-2,
       rationale="日军攻陷南京后的大规模屠杀，三十万同胞遇难",
       orig="1937年12月13日，日军攻陷南京，大屠杀开始", prec="day", s=(1937, 12, 13), cal="gregorian",
       sources=[wiki("南京大屠杀", checked=False)],
       notes="南京沦陷日；屠杀持续数周，此处仅记起点。"),

    ev(id="EVT-0125", name="台儿庄战役", period="民国", category="战争", score=1,
       contested=True, rationale="抗战正面战场首次大捷，振奋人心",
       orig="1938年3月至4月，台儿庄战役", prec="range", s=(1938, 3, None), e=(1938, 4, None), cal="gregorian",
       sources=[wiki("台儿庄战役", checked=False)],
       notes="起止日期各家表述不一，仅月精度。"),

    ev(id="EVT-0126", name="百团大战", period="民国", category="战争", score=1,
       contested=True, rationale="敌后战场最大规模战役；暴露实力引来报复之争议",
       orig="1940年8月20日夜至1941年1月，八路军对华北日军的破袭战役（百团大战）", prec="range", s=(1940, 8, 20), e=(1941, 1, 24), cal="gregorian",
       sources=[wiki("百团大战", checked=False)],
       notes="v0.7.1 不确定性分别处理：开始日1940-08-20为各来源共识（八路军总部8月20日夜发起全线破袭），按确定处理；结束日学界有1940-12-05、1940-12-15、1941-01-24诸说，区间下限取通行说1941-01-24并视为存疑端——结束日之争议不影响开始日的确定性，不因终点争议否定起点。"),

    ev(id="EVT-0127", name="重庆谈判", period="民国", category="政治", score=0,
       contested=True, rationale="达成双十协定而终未落实；和平努力与内战再起",
       orig="1945年8月29日至10月10日，重庆谈判", prec="range", s=(1945, 8, 29), e=(1945, 10, 10), cal="gregorian",
       sources=[wiki("重庆谈判", checked=False)],
       notes="双十协定签订日为区间终点。"),

    ev(id="EVT-0128", name="抗美援朝(志愿军入朝)", period="当代", category="战争", score=0,
       contested=True, rationale="保家卫国说法与国际争议并存，此处取中性",
       orig="1950年10月19日，志愿军跨过鸭绿江", prec="day", s=(1950, 10, 19), cal="gregorian",
       sources=[wiki("抗美援朝战争", checked=False)],
       notes="志愿军入朝日。"),

    ev(id="EVT-0129", name="第一届全国人大第一次会议", period="当代", category="政治", score=1,
       contested=True, rationale="人民代表大会制度确立，首部宪法通过",
       orig="1954年9月15日至28日，第一届全国人大第一次会议", prec="range", s=(1954, 9, 15), e=(1954, 9, 28), cal="gregorian",
       sources=[wiki("第一届全国人民代表大会", checked=False)],
       notes="会议起止日。"),

    ev(id="EVT-0130", name="第一颗原子弹爆炸", period="当代", category="科技", score=1,
       contested=True, rationale="打破核垄断、提升国防；核军备竞赛之争议",
       orig="1964年10月16日，中国首次核试验", prec="day", s=(1964, 10, 16), cal="gregorian",
       sources=[wiki("596工程", checked=False)],
       notes="罗布泊核试验日。"),

    ev(id="EVT-0131", name="恢复联合国合法席位", period="当代", category="外交", score=1,
       contested=True, rationale="国际地位重大突破；两岸代表权争议延续至今",
       orig="1971年10月25日，联大通过第2758号决议", prec="day", s=(1971, 10, 25), cal="gregorian",
       sources=[wiki("联合国大会第2758号决议", checked=False)],
       notes="决议通过日。"),

    ev(id="EVT-0132", name="十一届三中全会", period="当代", category="政治", score=2,
       contested=True, rationale="改革开放起点，经济发展转折；后续问题评价多元",
       historical_arc={
           "immediate": "1978年12月十一届三中全会，工作重心转向经济建设，改革开放启动。",
           "assessment": "当年：战略转折；改革开放链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1978-1984", "events": "农村改革、经济特区、对外开放起步", "impact": "经济活力释放（深圳特区另有独立条目）。"},
               {"horizon": "中期", "years": "1992", "events": "南方谈话，中共十四大确立社会主义市场经济目标", "impact": "改革方向定型（南方谈话另有独立条目）。"},
               {"horizon": "远期", "years": "2001", "events": "加入世界贸易组织", "impact": "制度与国际接轨（入世另有独立条目）。"}
           ],
           "causal_status": "改革开放链（共识较强）"
       },
       orig="1978年12月18日至22日，十一届三中全会", prec="range", s=(1978, 12, 18), e=(1978, 12, 22), cal="gregorian",
       sources=[wiki("中国共产党第十一届中央委员会第三次全体会议", checked=False)],
       notes="会议起止日。"),

    ev(id="EVT-0133", name="中美建交", period="当代", category="外交", score=1,
       contested=True, rationale="中美关系正常化，改变冷战格局；对台关系争议延续",
       orig="1979年1月1日，中美正式建立外交关系", prec="day", s=(1979, 1, 1), cal="gregorian",
       sources=[wiki("中美关系", checked=False)],
       notes="建交生效日。"),

    ev(id="EVT-0134", name="香港回归", period="当代", category="政治", score=1,
       rationale="结束英国殖民统治，一国两制首例",
       orig="1997年7月1日，中国对香港恢复行使主权", prec="day", s=(1997, 7, 1), cal="gregorian",
       sources=[wiki("香港回归", checked=False)],
       notes="政权交接仪式日。"),

    ev(id="EVT-0135", name="澳门回归", period="当代", category="政治", score=1,
       rationale="结束葡萄牙殖民统治",
       orig="1999年12月20日，中国对澳门恢复行使主权", prec="day", s=(1999, 12, 20), cal="gregorian",
       sources=[wiki("澳门回归", checked=False)],
       notes="政权交接仪式日。"),

    ev(id="EVT-0136", name="加入世界贸易组织", period="当代", category="外交", score=1,
       contested=True, rationale="深度融入全球经济，经济增长加速；依赖与冲击并存",
       historical_arc={
           "immediate": "2001年12月11日中国成为WTO正式成员。",
           "assessment": "当年：制度性开放；融入—调整链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "2001-2008", "events": "出口导向高速增长", "impact": "跃升为“世界工厂”。"},
               {"horizon": "中期", "years": "2008-2012", "events": "全球金融危机冲击", "impact": "外需模式被迫调整。"},
               {"horizon": "远期", "years": "后期不延伸", "events": "停止延伸；增长转型属进行中的当代议题", "impact": "脉络止于融入全球体系本身。"}
           ],
           "causal_status": "融入—调整链（共识较强）"
       },
       orig="2001年12月11日，中国正式加入世界贸易组织", prec="day", s=(2001, 12, 11), cal="gregorian",
       sources=[wiki("中华人民共和国", checked=False)],
       notes="成为WTO正式成员日；来源换用包含入世表述的主条目。"),

    ev(id="EVT-0137", name="北京奥运会开幕", period="当代", category="社会", score=1,
       contested=True, rationale="展示国力与开放形象；成本与后续利用之争议",
       orig="2008年8月8日，第29届夏季奥运会在北京开幕", prec="day", s=(2008, 8, 8), cal="gregorian",
       sources=[wiki("2008年夏季奥林匹克运动会", checked=False)],
       notes="开幕式日。"),

    # ---- 第五批增补 (2026-11-24 后半): 先秦至秦汉 ----

    ev(id="EVT-0138", name="犬戎破镐京(西周灭亡)", period="西周", category="战争", score=-2,
       contested=True, rationale="西周覆亡、平王东迁的直接原因；年代学细节（周幽王纪年）仍有讨论",
       orig="周幽王十一年，犬戎杀幽王于骊山之下", prec="year", s=(-770, None, None), cal="gregorian",
       sources=[book("史记", "卷四·周本纪"), wiki("周幽王", checked=False)],
       notes="仅年精度；王年断代有夏商周断代工程与旧说差异。"),

    ev(id="EVT-0139", name="城濮之战", period="春秋", category="战争", score=1,
       contested=True, rationale="晋文公称霸，遏制楚国北上；战争本身消耗方兴",
       orig="鲁僖公二十八年，晋楚战于城濮", prec="year", s=(-631, None, None), cal="gregorian",
       sources=[book("春秋左氏传", "僖公二十八年"), wiki("城濮之战", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0140", name="晋阳之战(三家灭智)", period="战国", category="战争", score=0,
       contested=True, rationale="智氏亡而三家分晋之势定；战国起始年代问题的核心节点",
       orig="周贞定王十六年，韩赵魏灭智伯", prec="year", s=(-452, None, None), cal="gregorian",
       sources=[book("史记", "卷三十九·晋世家"), wiki("晋阳之战", checked=False)],
       notes="仅年精度；《通鉴》以前403年为战国始，此处保留前453说。"),

    ev(id="EVT-0141", name="桂陵之战(围魏救赵)", period="战国", category="战争", score=1,
       contested=True, rationale="齐军大胜魏军，孙膑军事思想典范；战争年代有前353/前354说",
       orig="周显王十六年（前353），齐田忌、孙膑大败魏军于桂陵", prec="year", s=(-352, None, None), cal="gregorian",
       sources=[book("史记", "卷六十五·孙子吴起列传"), wiki("桂陵之战", checked=False)],
       notes="事件阶段厘清：前354年魏围赵都邯郸、赵求救于齐，为桂陵之战前史；前353年齐军救赵、大败魏军于桂陵，为决战年（《史记·魏世家》系于魏惠王十八年，即前353）。所谓“前354/353两说”多因把战事开端与决战年混记，属阶段区分而非年代争议；决战年取前353，撤销日期争议标记。"),

    ev(id="EVT-0142", name="马陵之战", period="战国", category="战争", score=1,
       contested=True, rationale="魏国一蹶不振，齐国称雄东方",
       orig="周显王年间，齐败魏于马陵（战役年有争议）", prec="year", s=(-340, None, None), cal="gregorian", dispute_date=True,
       date_kind="approx",
       sources=[book("史记", "卷六十五·孙子吴起列传"),
                book("资治通鉴", "卷二·周显王二十八年"),
                book("古本竹书纪年辑校", "魏纪（王国维辑本）"),
                wiki("马陵之战", checked=False)],
       notes="这是真实的史学年代争议，各候选年均有具体出处：前341年（《资治通鉴》系周显王二十八年；《史记·孙子吴起列传》“后十三岁”推算的通说）；前343年（《古本竹书纪年》系统，王国维辑本，《史记》与竹书纪年互异处的考辨多据之）；约前342年（史记与竹书系年折衷说）；前340年（据《史记·魏世家》另一系年折算之说）。无一说能依原文干支或绝对纪日独立确证，故保持 date_kind=approx、保留日期争议并排除出已核验统计；代表年份暂取史记/通鉴通行之前341。"),

    ev(id="EVT-0143", name="济西之战(乐毅伐齐)", period="战国", category="战争", score=-2,
       contested=True, rationale="齐国几至灭亡，战国格局剧变；战争破坏惨烈",
       orig="周赧王三十一年，五国伐齐，齐军大败于济西", prec="year", s=(-283, None, None), cal="gregorian",
       sources=[book("史记", "卷八十二·田单列传"), wiki("五国伐齐", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0144", name="长平之战", period="战国", category="战争", score=-2,
       rationale="秦赵决战，赵军四十余万被坑杀，秦统一大势奠定",
       orig="周赧王五十五年，秦大破赵军于长平", prec="year", s=(-259, None, None), cal="gregorian",
       sources=[book("史记", "卷七十三·白起王翦列传"), wiki("长平之战", checked=False)],
       notes="仅年精度；战役跨前262-前260，此处以决战年记。"),

    ev(id="EVT-0145", name="巨鹿之战", period="秦", category="战争", score=1,
       contested=True, rationale="项羽破釜沉舟大破秦军主力，秦亡关键战役",
       orig="秦二世三年，项羽大破秦军于巨鹿", prec="year", s=(-206, None, None), cal="gregorian",
       sources=[book("史记", "卷七·项羽本纪"), wiki("巨鹿之战", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0146", name="秦朝灭亡(子婴出降)", period="秦", category="政治", score=1,
       contested=True, rationale="暴秦覆亡；年代记法有前207/前206两说",
       orig="汉元年十月，沛公军至霸上，秦王子婴出降于轵道", prec="year", s=(-206, None, None), cal="gregorian",
       sources=[book("史记", "卷六·秦始皇本纪"), wiki("秦朝", checked=False)],
       notes="秦及汉初以十月为岁首，“汉元年十月”是汉元年的第一个月，按公历实当前207年秋冬，而非前206年——旧值前206系把“汉元年”直接等同于公历年份所致，属历法换算错误而非史学年代争议，已改为前207（天文学年-206）。农历十月在公历中的确切起止需朔闰表锚定，故保持年精度、不补月份。"),

    ev(id="EVT-0147", name="白登之围", period="西汉", category="战争", score=-1,
       contested=True, rationale="汉匈和亲格局开端，暴露汉初军力弱势",
       orig="汉高帝七年，匈奴围帝于白登", prec="year", s=(-199, None, None), cal="gregorian",
       sources=[book("史记", "卷一一〇·匈奴列传"), wiki("白登之围", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0148", name="漠北之战", period="西汉", category="战争", score=1,
       contested=True, rationale="卫青霍去病大破匈奴，“漠南无王庭”",
       orig="元狩四年，卫青、霍去病击匈奴于漠北", prec="year", s=(-118, None, None), cal="gregorian",
       sources=[book("史记", "卷一一一·卫将军骠骑列传"), wiki("漠北之战", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0149", name="巫蛊之祸", period="西汉", category="政治", score=-2,
       rationale="太子据被迫起兵败死，武帝晚年政治大狱",
       orig="征和二年，巫蛊事发，太子据兵败自杀", prec="year", s=(-90, None, None), cal="gregorian",
       sources=[book("汉书", "卷六十三·武五子传"), wiki("巫蛊之祸", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0150", name="西域都护府设立", period="西汉", category="政治", score=1,
       contested=True, rationale="西域纳入中央政权管辖的行政标志",
       orig="神爵二年，置西域都护", prec="year", s=(-59, None, None), cal="gregorian",
       sources=[book("汉书", "卷九十六·西域传"), wiki("西域都护府", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0151", name="昆阳之战", period="东汉", category="战争", score=1,
       contested=True, rationale="刘秀以少胜多击溃新莽主力，新莽覆亡前奏",
       orig="更始元年六月，刘秀大破莽军于昆阳", prec="year", s=(23, None, None), cal="gregorian",
       sources=[book("后汉书", "卷一·光武帝纪"), wiki("昆陽之戰", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0152", name="班超出使西域", period="东汉", category="外交", score=1,
       contested=True, rationale="经营西域三十一年，恢复汉朝在西域的权威",
       orig="永平十六年，班超使西域", prec="year", s=(73, None, None), cal="gregorian",
       sources=[book("后汉书", "卷四十七·班超传"), wiki("班超", checked=False)],
       notes="仅年精度。"),

    # ---- 第六批增补: 魏晋至五代 ----

    ev(id="EVT-0153", name="司马炎代魏(西晋建立)", period="西晋", category="政治", score=1,
       contested=True, rationale="结束曹魏、开启西晋短暂统一；受禅年份记法存两说",
       orig="咸熙二年十二月：壬戌，魏帝禅位于晋；甲子，魏帝出舍金墉城；丙寅，司马炎设坛南郊，即皇帝位，改元泰始", prec="day", s=(266, 2, 8), cal="julian",
       lunar_month="十二月", gz_day_source="丙寅", reign="泰始元年",
       sources=[book("晋书", "卷三·武帝纪",
                     "https://zh.wikisource.org/wiki/晉書/卷003", verified=True,
                     note="“泰始元年冬十二月丙寅，設壇于南郊……禮畢，即洛陽宮幸太極前殿……於是大赦，改元”原文经维基文库直接核对；抓取日期以来源缓存最早记录为准(2026-11-24)"),
                book("资治通鉴", "卷七十九·晋纪一",
                     "https://zh.wikisource.org/wiki/資治通鑑/卷079", verified=True,
                     note="“十二月，壬戌，魏帝禪位於晉；甲子，出捨於金墉城……丙寅，王卽皇帝位，大赦，改元”直接核对；壬戌/甲子/丙寅三节点序列经外部审校再次直读确认(2026-11-28)"),
                book("二十史朔闰表", "三国魏部分（咸熙二年十二月）", None, verified=False, role="authority",
                     note="专业历表书目依据（陈垣编，中华书局影印本）；本库未能在线直读，用于“十二月丙寅→266-02-08”之月日锚定的系统出处"),
                book("三千五百年历日天象", "魏晋部分", None, verified=False, role="authority",
                     note="专业历表书目依据（张培瑜编）；未在线核读"),
                {"work": "中国哲学书化计划·数据维基「泰始」", "chapter": "ctext:610169",
                 "url": "https://ctext.org/datawiki.pl?if=gb&res=610169",
                 "role": "secondary", "verified": True,
                 "note": "“from-date：泰始元年十二月丙寅 266/2/8”页面经本库直接抓取核对(2026-11-28)。性质说明：ctext 数据维基为可编辑资料（建武等同源页面注明内容据维基百科），故按 secondary 处理，不作专业历表用"},
                wiki("司马炎", checked=False)],
       evidence_grade="B",
       notes="v0.7.1 等级重判（审校裁定）：provisional B，日期 266-02-08 暂时保留（外部审校复算认可）。语义：本条=丙寅日司马炎即皇帝位（受禅即位大典），与壬戌禅位日（约266-02-04）、甲子迁宫日（约266-02-06）分列，不混同；改元泰始即在该月。史籍节点确证：通鉴卷七十九壬戌/甲子/丙寅连续纪日、晋书“泰始元年冬十二月丙寅，設壇于南郊……大赦，改元”（primary 直读）。扣分项：丙寅→266-02-08 的月日锚定目前仅见 ctext 数据维基页（可编辑资料，注明内容据维基百科，按 secondary 记），不能等同专业历表；陈垣、张培瑜历表尚未直读。恢复A的条件：取得可直读、可定位的专业历表证据。内证：该日JDN重算日干支=丙寅与原文一致（2026-11-28 复算），3世纪儒略历与推算格里历零差。",
       checks=[
           "《晋书·卷三·武帝纪》“泰始元年冬十二月丙寅，設壇于南郊……大赦，改元”原文经维基文库直接核对(2026-11-24)",
           "《资治通鉴·卷七十九》“十二月，壬戌，魏帝禪位於晉；甲子，出捨於金墉城……丙寅，王卽皇帝位”三节点连续纪日经外部审校直读确认(2026-11-28)",
           "ctext数据维基「泰始」(res=610169)“泰始元年十二月丙寅 266/2/8”页面经本库直接抓取核对(2026-11-28)；该页为可编辑维基资料，仅作旁证(secondary)",
           "事件语义=丙寅日司马炎即皇帝位（受禅即位大典），与壬戌禅位日、甲子迁宫日分列，不混同",
           "泰始元年十二月丙寅=儒略266-02-08；JDN重算日干支=丙寅，与原文一致（2026-11-28 本库复算）；3世纪儒略历→推算格里历差0日",
       ]),

    ev(id="EVT-0154", name="刘渊称汉王(五胡起兵)", period="西晋", category="战争", score=-1,
       contested=True, rationale="十六国混战开端；民族迁徙与冲突的爆发点",
       orig="永兴元年，刘渊称汉王于左国城", prec="year", s=(304, None, None), cal="gregorian",
       sources=[book("晋书", "卷一〇一·刘元海载记"), wiki("刘渊", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0155", name="前秦统一北方", period="东晋", category="战争", score=1,
       contested=True, rationale="苻坚短暂统一北方，淝水之战后瓦解",
       orig="太元元年，前秦灭前凉，统一北方", prec="year", s=(376, None, None), cal="gregorian",
       sources=[book("晋书", "卷一一三·苻坚载记"), wiki("前秦", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0156", name="六镇起义", period="南北朝", category="战争", score=-1,
       contested=True, rationale="北魏末年大动乱，直接导致北魏分裂",
       historical_arc={
           "immediate": "523年六镇军民起事，反对洛阳汉化政权对边镇的歧视与克扣。",
           "assessment": "当年：边镇民变；分裂—统一链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "523-528", "events": "尔朱荣河阴之变、河北起义蔓延", "impact": "北魏中枢瘫痪，军镇势力崛起。"},
               {"horizon": "中期", "years": "534", "events": "北魏分裂为东魏、西魏", "impact": "高欢、宇文泰各拥一帝，分裂格局成形。"},
               {"horizon": "远期", "years": "577-589", "events": "北周灭北齐，隋代周灭陈统一", "impact": "分裂最终走向再统一（相关事件各有独立条目）。"}
           ],
           "causal_status": "分裂—再统一链（共识较强）"
       },
       orig="正光四年，六镇军民起事", prec="year", s=(523, None, None), cal="gregorian",
       sources=[book("魏书", "卷九·肃宗纪"), wiki("六镇起义", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0157", name="北周灭北齐", period="南北朝", category="战争", score=1,
       contested=True, rationale="北方再度统一，为隋统一奠基",
       orig="建德六年，周灭齐", prec="year", s=(577, None, None), cal="gregorian",
       sources=[book("周书", "卷六·武帝纪"), wiki("北周", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0158", name="大运河开凿", period="隋", category="改革", score=1,
       contested=True, rationale="贯通南北经济动脉，功在千秋；役民过重亦为隋亡诱因",
       orig="大业元年，发民开通济渠", prec="year", s=(605, None, None), cal="gregorian",
       sources=[book("隋书", "卷二十四·食货志"), wiki("京杭大运河", checked=False)],
       notes="仅年精度；本条记大业元年(605)始开凿通济渠之‘开凿起点’节点。证据复核(2026-06-16)：中科院88项所述‘隋代大运河于公元7世纪初贯通’指全线贯通(约610年前后)，与605年单点开凿属不同节点，二者不合并、不据贯通之说升级A级；故本条维持B级，仅作旁证。"),

    ev(id="EVT-0159", name="隋末民变", period="隋", category="战争", score=-1,
       rationale="大规模民变席卷全国，隋朝崩溃的直接动因",
       orig="大业七年，王薄起兵长白山", prec="year", s=(611, None, None), cal="gregorian",
       sources=[book("隋书", "卷四·炀帝纪下"), wiki("隋末民变", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0160", name="虎牢之战(李世民平王世充窦建德)", period="唐", category="战争", score=1,
       contested=True, rationale="一战定中原，唐朝统一格局奠定",
       orig="武德四年五月，李世民大破窦建德于虎牢", prec="year", s=(621, None, None), cal="gregorian",
       sources=[book("旧唐书", "卷二·太宗本纪上"), wiki("虎牢之战", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0161", name="文成公主入藏", period="唐", category="外交", score=1,
       contested=True, rationale="唐蕃和亲，文化交流深远",
       orig="贞观十五年正月，文成公主入吐蕃", prec="year", s=(640, None, None), cal="gregorian",
       sources=[book("旧唐书", "卷一九六上·吐蕃传"), wiki("文成公主", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0162", name="唐灭薛延陀", period="唐", category="战争", score=1,
       contested=True, rationale="解除漠北边患，铁勒诸部内附",
       historical_arc={
           "immediate": "646年唐军配合回纥诸部击灭薛延陀，漠北铁勒十三部内属；647年置燕然都护府。",
           "assessment": "当年：边防胜利；短期漠北安定，天可汗秩序达顶点。",
           "chains": [
               {"horizon": "短期", "years": "646-680", "events": "铁勒内附，唐以羁縻府州治理漠北", "impact": "“天可汗”秩序达到顶点，北疆成本暂时可控。"},
               {"horizon": "中期", "years": "682-744", "events": "后突厥复国（682），漠北再失控", "impact": "唐转入被动防御，节度使边军体系扩张，为安史之乱留下制度伏笔。"},
               {"horizon": "远期", "years": "744-755", "events": "回纥勃兴取而代之", "impact": "北方草原权力周期表明：单次军事胜利无法终结边患结构。"}
           ],
           "causal_status": "强盛顶点与防御成本转折并存"
       },
       orig="贞观二十年，唐灭薛延陀", prec="year", s=(646, None, None), cal="gregorian",
       sources=[book("旧唐书", "卷一九九下·铁勒传"), wiki("薛延陀", checked=False)],
       notes="仅年精度；丙午年。"),

    ev(id="EVT-0163", name="废王立武(武则天立后)", period="唐", category="政治", score=0,
       contested=True, rationale="改变门阀政治格局；亦为其后女主临朝之始",
       orig="永徽六年十月，废王皇后，立武氏为后", prec="year", s=(655, None, None), cal="gregorian",
       sources=[book("旧唐书", "卷六·则天皇后本纪"), wiki("武则天", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0164", name="白江口之战", period="唐", category="战争", score=1,
       contested=True, rationale="唐军大破倭国水军，奠定此后六百年东亚格局",
       orig="龙朔三年八月，唐军战于白江口", prec="year", s=(663, None, None), cal="gregorian",
       sources=[book("旧唐书", "卷一九九上·东夷传"), wiki("白江口之战", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0165", name="唐灭高句丽", period="唐", category="战争", score=1,
       contested=True, rationale="中原王朝彻底解决东北边患；战争代价巨大",
       orig="总章元年九月，唐军攻灭高句丽", prec="year", s=(668, None, None), cal="gregorian",
       sources=[book("旧唐书", "卷一九九上·东夷传"), wiki("高句丽", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0166", name="神龙政变", period="唐", category="政治", score=0,
       contested=True, rationale="武则天退位、唐朝复辟；宫廷政变方式有争议",
       orig="神龙元年正月，张柬之等发动政变", prec="range", s=(705, 2, 3), e=(705, 3, 3), lunar_month=1, cal="gregorian", window=True,
       sources=[book("旧唐书", "卷九十一·张柬之传"), wiki("神龙政变", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「神龙元年正月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 705-02-03～705-03-03；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0167", name="怛罗斯之战", period="唐", category="战争", score=0,
       contested=True, rationale="唐军败于阿拔斯王朝；对东西技术交流影响巨大",
       orig="天宝十载七月，唐与大食战于怛罗斯", prec="year", s=(751, None, None), cal="gregorian",
       sources=[book("旧唐书", "卷一〇四·高仙芝传"), wiki("怛罗斯之战", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0168", name="两税法推行", period="唐", category="改革", score=1,
       contested=True, rationale="赋税制度重大改革，确立此后千余年税制方向",
       orig="建中元年正月，行两税法", prec="range", s=(780, 2, 15), e=(780, 3, 14), lunar_month=1, cal="gregorian", window=True,
       sources=[book("旧唐书", "卷一一八·杨炎传"), wiki("杨炎", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「建中元年正月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 780-02-15～780-03-14；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0169", name="泾原兵变(朱泚之乱)", period="唐", category="战争", score=-2,
       rationale="兵变直取长安，德宗出奔，中唐政治危机顶点",
       orig="建中四年十月，泾原兵变，朱泚称帝", prec="year", s=(783, None, None), cal="gregorian",
       sources=[book("旧唐书", "卷十二·德宗纪上"), wiki("泾原兵变", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0170", name="永贞革新", period="唐", category="改革", score=0,
       contested=True, rationale="短命改革，宦官专权格局固化；评价分歧",
       orig="贞元二十一年，二王八司马推行革新", prec="year", s=(805, None, None), cal="gregorian",
       sources=[book("旧唐书", "卷一三五·王叔文传"), wiki("永贞革新", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0171", name="甘露之变", period="唐", category="政治", score=-2,
       rationale="宦官集团屠杀朝臣，中晚唐宦官操纵皇权定型",
       orig="太和九年十一月，甘露之变", prec="range", s=(835, 11, 28), e=(835, 12, 27), lunar_month=11, cal="gregorian", window=True,
       sources=[book("旧唐书", "卷一六九·李训传"), wiki("甘露之变", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「太和九年十一月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 835-11-28～835-12-27；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0172", name="黄巢入长安称帝", period="唐", category="战争", score=-1,
       contested=True, rationale="唐都陷落、生灵涂炭；亦彻底摧毁门阀士族",
       orig="广明元年十二月甲申，黄巢入长安；壬辰即帝位，国号大齐，改元金统", prec="day", s=(881, 1, 12), lunar_month=12, lunar_day=5, gz_day_source="甲申", cal="gregorian",
       sources=[book("资治通鉴", "卷254", url="https://zh.wikisource.org/wiki/資治通鑑/卷254", verified=True, note="维基文库原文直读(2026-06-16)：『十二月，庚辰朔…是日黄巢前锋抵关下』『甲申…晡时，黄巢前锋将柴存入长安…巢馆于田令孜第』『壬辰，巢即皇帝位于含元殿…国号大齐，改元金统』"),
                book("旧唐书", "卷二〇〇下·黄巢传"), wiki("黄巢", checked=False)],
       evidence_grade="A",
       notes="日期精度提升(2026-06-16→再细化到日，并升 A)：据《资治通鉴》卷254原文，黄巢入长安＝广明元年十二月甲申（初五）＝推算格里 881-01-12；即帝位＝十二月壬辰（十三）＝881-01-20，改元金统。前史说明更正：881-01-08（庚辰朔/初一）是黄巢前锋抵潼关下之日，**并非潼关最终失守日**；潼关守军溃败在壬午（初三）＝881-01-10（『十二月庚辰朔…辛巳贼急攻潼关…壬午旦贼夹攻潼关，关上兵皆溃』）。旧记录把 881-01-08 当作入城日，现已更正为甲申入城。各日期均经 sxtwl 逆向换算与 JDN 干支复算吻合。",
       checks=["《资治通鉴》卷254原文直读：十二月庚辰朔，辛巳急攻潼关，壬午旦关溃(潼关失守)，甲申(初五)柴存入长安、巢馆田令孜第；壬辰(十三)巢即帝位改元金统",
               "甲申=881-01-12、壬辰=881-01-20、壬午(潼关溃)=881-01-10、庚辰朔=881-01-08，经 JDN 复算干支一致",
               "更正前史：881-01-08(庚辰朔)系前锋抵关下日，非潼关最终失守日；最终失守为壬午=881-01-10"]),

    ev(id="EVT-0173", name="后唐灭后梁", period="唐末五代", category="战争", score=0,
       rationale="五代首次政权更替，中原进入新一轮混战",
       orig="同光元年十月，李存勖灭梁", prec="range", s=(923, 11, 16), e=(923, 12, 15), lunar_month=10, cal="gregorian", window=True,
       sources=[book("旧五代史", "卷二十九·唐庄宗纪"), wiki("后唐", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「同光元年十月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 923-11-16～923-12-15；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0174", name="石敬瑭割燕云十六州", period="唐末五代", category="政治", score=-2,
       rationale="割地质契丹换取皇位，中原失去北方屏障四百年",
       orig="清泰三年，石敬瑭割燕云十六州于契丹", prec="year", s=(936, None, None), cal="gregorian",
       sources=[book("旧五代史", "卷七十五·晋高祖纪"), wiki("燕云十六州", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0175", name="契丹灭后晋", period="唐末五代", category="战争", score=-2,
       rationale="契丹攻占汴梁，中原政权首次为北方民族整体倾覆",
       historical_arc={
           "immediate": "947年初契丹入汴，后晋亡；耶律德光改国号“辽”，因中原反抗旋即北撤。",
           "assessment": "当年：中原政权首次被北方民族整体倾覆。",
           "chains": [
               {"horizon": "短期", "years": "947", "events": "刘知远建后汉；契丹北撤", "impact": "“打草谷”掠夺中原，物质与心理冲击巨大。"},
               {"horizon": "中期", "years": "947-960", "events": "后汉→后周→宋；燕云十六州既失", "impact": "北宋立国即失去北方屏障，战略缺口固化。"},
               {"horizon": "远期", "years": "960-1126", "events": "北宋以文制武、冗费养兵", "impact": "靖康之变的地理与国防根源之一，燕云问题贯穿两宋。"}
           ],
           "causal_status": "结构性转折（地理—国防）"
       },
       orig="开运四年正月，契丹入汴，后晋亡", prec="year", s=(947, None, None), cal="gregorian", gz_year_override=("丁未", "gregorian_year", "记载两节点：《通鉴》开运三年十二月癸酉(张彦泽先入，推算格里947-01-16)、四年正月丁亥朔(百官迎契丹主，947-01-30)，两日公历年均为丁未。原始纪年开运三年属丙午、四年属丁未；亡国与军事占领评语宜指明节点。"),
       sources=[book("旧五代史", "卷八十五·晋少帝纪"), wiki("后晋", checked=False)],
       notes="仅年精度；丁未年。契丹随后改国号辽。"),

    # ---- 第七批增补: 宋辽金元明清 ----

    ev(id="EVT-0176", name="杯酒释兵权", period="北宋", category="政治", score=0,
       contested=True, rationale="终结武人政治、确立文治体制；中央集权与军事积弱一体两面",
       orig="建隆二年七月，太祖收兵权", prec="year", s=(961, None, None), cal="gregorian",
       sources=[book("宋史", "卷二·太祖纪"), wiki("杯酒释兵权", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0177", name="宋灭北汉(局部统一完成)", period="北宋", category="战争", score=1,
       contested=True, rationale="结束五代十国分裂局面；燕云十六州仍未收复",
       orig="太平兴国四年，宋灭北汉", prec="year", s=(979, None, None), cal="gregorian",
       sources=[book("宋史", "卷四·太宗纪"), wiki("北汉", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0178", name="交子(官办纸币)发行", period="北宋", category="科技", score=1,
       contested=True, rationale="世界最早的官方纸币，金融史里程碑",
       orig="天圣元年，置益州交子务", prec="year", s=(1023, None, None), cal="gregorian",
       sources=[book("宋史", "卷一八一·食货志"), wiki("交子", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0179", name="西夏建立", period="北宋", category="政治", score=0,
       contested=True, rationale="党项称帝建国，宋夏对峙格局形成",
       orig="宝元元年十月，元昊称帝，国号大夏", prec="range", s=(1038, 11, 6), e=(1038, 12, 4), lunar_month=10, cal="gregorian", window=True,
       sources=[book("宋史", "卷四八五·夏国传上"), wiki("西夏", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「宝元元年十月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1038-11-06～1038-12-04；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0180", name="金朝建立", period="北宋", category="政治", score=1,
       contested=True, rationale="女真崛起灭辽伐宋，东北民族史转折",
       orig="政和五年正月，完颜阿骨打称帝建金", prec="year", s=(1115, None, None), cal="gregorian",
       sources=[book("金史", "卷二·太祖纪"), wiki("金朝", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0181", name="海上之盟", period="北宋", category="外交", score=-1,
       contested=True, rationale="联金灭辽的短视外交，直接招致靖康之祸",
       orig="宣和二年，宋金订海上之盟", prec="year", s=(1120, None, None), cal="gregorian",
       sources=[book("宋史", "卷二十二·徽宗纪"), wiki("海上之盟", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0182", name="汴京城破", period="北宋", category="战争", kind="node",
       parent_event_id="EVT-0030", score=-2,
       rationale="靖康之变决定性节点：外城陷落、二帝被掳在即",
       orig="靖康元年闰十一月二十五日丙辰，汴京城破", prec="day", s=(1127, 1, 9), cal="julian", gz_day_source="丙辰",
       sources=[wiki("靖康之变", checked=False), book("宋史", "卷二十三·钦宗纪",
                url="https://zh.wikisource.org/wiki/宋史/卷023", verified=True,
                note="“丙辰，妖人郭京用六甲法……金兵登城……京城陷”原文经维基文库《宋史/卷023》核对(2026-11-24)")],
       evidence_grade="A",
       notes="节点记录，不与整体事件重复计入主统计；条目日期按儒略历换算为推算格里历1127-01-16；《宋史·钦宗纪》载城陷日“丙辰”，与算法重算一致。三口径并存：公历年丁未(1127)、史载靖康元年(农历)丙午、立春年(1127-01-16在立春前)亦丙午——默认统计取公历丁未，另两口存于 ganzhi.year_lunar/year_lichun。",
       checks=[
           "《宋史·钦宗纪》“丙辰……京城陷”与 JDN 算法重算一致(维基文库原文)",
           "儒略历->推算格里历换算经改历边界测试验证",
       ]),

    ev(id="EVT-0183", name="郾城大捷", period="南宋", category="战争", score=1,
       contested=True, rationale="岳飞大破金军主力；旋即班师，战果付之东流",
       orig="绍兴十年七月，岳飞败金兀术于郾城", prec="range", s=(1140, 8, 22), e=(1140, 9, 19), lunar_month=7, cal="gregorian", window=True,
       sources=[book("宋史", "卷三六五·岳飞传"), wiki("郾城之戰", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「绍兴十年七月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1140-08-22～1140-09-19；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0184", name="野狐岭之战", period="金", category="战争", score=-1,
       rationale="蒙古军大破金军主力，金朝由盛转衰",
       orig="太祖六年八月，蒙古败金军于野狐岭", prec="range", s=(1211, 9, 16), e=(1211, 10, 15), lunar_month=8, cal="gregorian", window=True,
       sources=[book("元史", "卷一·太祖纪"), wiki("野狐嶺戰役", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「太祖六年八月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1211-09-16～1211-10-15；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0185", name="蒙古攻占金中都", period="金", category="战争", score=-1,
       rationale="金室南迁、中都陷落，华北易手",
       orig="太祖十年五月，蒙古取金中都", prec="range", s=(1215, 6, 6), e=(1215, 7, 5), lunar_month=5, cal="gregorian", window=True,
       sources=[book("元史", "卷一·太祖纪"), wiki("金朝", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「太祖十年五月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1215-06-06～1215-07-05；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0186", name="西夏灭亡", period="蒙古", category="战争", score=-1,
       contested=True, rationale="蒙古灭夏，河西文明遭重创",
       orig="太祖二十二年，蒙古灭西夏", prec="year", s=(1227, None, None), cal="gregorian",
       sources=[book("元史", "卷一·太祖纪"), wiki("西夏", checked=False)],
       notes="仅年精度；成吉思汗亦卒于灭夏军中。"),

    ev(id="EVT-0187", name="凉州会盟", period="蒙古", category="外交", score=1,
       contested=True, rationale="萨迦班智达与阔端会盟，西藏归附蒙古，纳入中国版图之始",
       orig="1247年，萨迦班智达会见阔端于凉州", prec="year", s=(1247, None, None), cal="gregorian",
       sources=[wiki("凉州会盟", checked=False)],
       notes="仅年精度；丁未年。"),

    ev(id="EVT-0188", name="钓鱼城之战(蒙哥之死)", period="南宋", category="战争", score=0,
       contested=True, rationale="蒙哥汗殒命城下，南宋延祚二十年；世界史影响深远",
       orig="开庆元年，蒙哥死于钓鱼城下", prec="year", s=(1259, None, None), cal="gregorian",
       sources=[book("宋史", "卷四十四·理宗纪"), wiki("釣魚城之戰", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0189", name="元军两次征日", period="蒙古", category="战争", score=0,
       contested=True, rationale="文永之役与弘安之役均遭台风覆没；长期影响东亚国际秩序",
       orig="至元十一年、十八年，元军两次征日", prec="range", s=(1274, None, None), e=(1281, None, None), cal="gregorian",
       sources=[book("元史", "卷二百八·日本传"), wiki("元日战争", checked=False)],
       notes="仅年精度区间。"),

    ev(id="EVT-0190", name="红巾军起义", period="元", category="战争", score=-2,
       rationale="元末大起义，元朝统治全面崩溃的开端",
       historical_arc={
           "immediate": "1351年红巾军起于颍州，元末大规模民变全面爆发。",
           "assessment": "当年：元末大乱开端；元亡明兴链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1351-1356", "events": "红巾诸部并起，元廷调动失败", "impact": "地方权力真空，群雄并起。"},
               {"horizon": "中期", "years": "1356-1367", "events": "朱元璋占据集庆（1367灭张士诚）", "impact": "朱元璋集团实力领先（相关事件另有独立条目）。"},
               {"horizon": "远期", "years": "1368", "events": "明朝建立", "impact": "红巾军余部主导建立新王朝（明朝建立另有独立条目）。"}
           ],
           "causal_status": "元亡明兴链（共识较强）"
       },
       orig="至正十一年五月，红巾军起于颍州", prec="range", s=(1351, 6, 3), e=(1351, 7, 1), lunar_month=5, cal="gregorian", window=True,
       sources=[book("元史", "卷四十二·顺帝纪五"), wiki("红巾军", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「至正十一年五月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1351-06-03～1351-07-01；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0191", name="鄱阳湖之战", period="元", category="战争", score=1,
       contested=True, rationale="朱元璋歼灭陈友谅，统一南方的决定性战役",
       orig="至正二十三年，朱元璋败陈友谅于鄱阳湖", prec="year", s=(1363, None, None), cal="gregorian",
       sources=[book("明史", "卷一·太祖纪一"), wiki("鄱阳湖之战", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0192", name="朱元璋灭张士诚", period="元", category="战争", score=1,
       contested=True, rationale="平定江南最强割据势力，为北伐奠基",
       orig="至正二十七年九月，平江破，张士诚亡", prec="range", s=(1367, 10, 2), e=(1367, 10, 31), lunar_month=9, cal="gregorian", window=True,
       sources=[book("明史", "卷一·太祖纪一"), wiki("张士诚", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「至正二十七年九月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1367-10-02～1367-10-31；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0193", name="胡惟庸案", period="明", category="政治", score=-1,
       contested=True, rationale="废丞相、诛三万人，皇权空前集中；罪名本身存疑",
       orig="洪武十三年正月，诛丞相胡惟庸", prec="range", s=(1380, 2, 15), e=(1380, 3, 14), lunar_month=1, cal="gregorian", window=True,
       sources=[book("明史", "卷三〇八·胡惟庸传"), wiki("胡惟庸案", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「洪武十三年正月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1380-02-15～1380-03-14；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0194", name="汉王朱高煦之叛", period="明", category="战争", score=-1,
       rationale="宣德初宗室叛乱，月余即平；反映靖难后皇权格局",
       historical_arc={
           "immediate": "1426年汉王朱高煦效“靖难”起兵，宣宗亲征，月余即平；高煦废为庶人。",
           "assessment": "当年：宗室叛乱速平，皇权巩固。",
           "chains": [
               {"horizon": "短期", "years": "1426-1430年代", "events": "削夺诸藩护卫与兵权", "impact": "宗藩从军事力量变为寄生群体。"},
               {"horizon": "中期", "years": "15世纪", "events": "“分封而不锡土，列爵而不临民”格局定型", "impact": "明代再未发生成功的藩王叛乱（1519宁王之乱亦速败），但宗禄成为财政黑洞。"},
               {"horizon": "远期", "years": "明代中后期", "events": "宗室人口膨胀，宗禄耗尽地方财政", "impact": "用制度解决了造反问题，却制造了慢性财政病。"}
           ],
           "causal_status": "制度性转折（正向为主，附带长期成本）"
       },
       orig="宣德元年八月，汉王高煦反，旋平", prec="year", s=(1426, None, None), cal="gregorian",
       sources=[book("明史", "卷一一八·汉王高煦传"), wiki("朱高煦", checked=False)],
       notes="仅年精度；丙午年。"),

    ev(id="EVT-0195", name="夺门之变", period="明", category="政治", score=0,
       contested=True, rationale="英宗复辟，于谦遇害；宫廷政变方式与功过评价分歧",
       orig="景泰八年正月十七日壬午，夺门之变", prec="day", s=(1457, 2, 11), cal="julian", gz_day_source="壬午",
       sources=[book("明史", "卷十二·英宗后纪",
                url="https://zh.wikisource.org/wiki/明史/卷12", verified=True,
                note="“天顺元年春正月壬午，昧爽，武清侯石亨……徐有贞……”原文经维基文库《明史/卷12》核对(2026-11-24)"),
                wiki("夺门之变", checked=False)],
       evidence_grade="A",
       notes="条目日期按儒略历换算为推算格里历1457-02-20；《明史·英宗后纪》明载政变日“壬午”，与算法重算一致。",
       checks=[
           "《明史·英宗后纪》“天顺元年春正月壬午……夺门”与 JDN 算法重算一致(维基文库原文)",
           "儒略历->推算格里历换算经改历边界测试验证",
       ]),

    ev(id="EVT-0196", name="庚戌之变", period="明", category="战争", score=-1,
       contested=True, rationale="俺答围北京，明廷震动；暴露京师防务废弛",
       orig="嘉靖二十九年八月，俺答犯京师", prec="range", s=(1550, 9, 21), e=(1550, 10, 19), lunar_month=8, cal="gregorian", window=True,
       sources=[book("明史", "卷十八·世宗纪二"), wiki("庚戌之变", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「嘉靖二十九年八月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1550-09-21～1550-10-19；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0197", name="嘉靖关中大地震", period="明", category="灾害", score=-2,
       rationale="人类历史上有记载死亡人数最多的地震之一，约83万人遇难",
       orig="嘉靖三十四年十二月十二日，华县大地震", prec="day", s=(1556, 1, 23), cal="julian",
       sources=[wiki("嘉靖大地震", checked=False), book("明史", "卷三十·五行志三",
                url="https://zh.wikisource.org/wiki/明史/卷30", verified=True,
                note="“三十四年十二月壬寅，山西、陕西、河南同时地震……渭南、华州、朝邑等尤甚”原文经维基文库《明史/卷30》核对(2026-11-24)")],
       evidence_grade="A",
       notes="条目日期按儒略历处理(1556-01-23 -> 推算格里历1556-02-02)；《明史·五行志》明载“十二月壬寅”大地震，与算法重算一致。",
       checks=[
           "《明史·五行志三》“嘉靖三十四年十二月壬寅……同时地震”与 JDN 算法重算一致(维基文库原文)",
           "儒略历->推算格里历换算经改历边界测试验证",
       ]),

    ev(id="EVT-0198", name="萨尔浒之战", period="明", category="战争", score=-2,
       contested=True, rationale="明军精锐覆没，明清兴亡转折",
       historical_arc={
           "immediate": "1619年明四路大军围剿后金，三路覆没，损失精锐约四万五千，辽东攻势破产。",
           "assessment": "当年：决定性的军事惨败。",
           "chains": [
               {"horizon": "短期", "years": "1619-1621", "events": "后金连下沈阳、辽阳", "impact": "辽河以东尽失，明朝退守辽西。"},
               {"horizon": "中期", "years": "1636-1644", "events": "后金改国号大清；李自成入京、吴三桂引清军入关", "impact": "明朝两线作战的军事失衡自萨尔浒始。"},
               {"horizon": "远期", "years": "1644-1683", "events": "清朝统一全国，明郑归降", "impact": "关外政权入主中原的军事路径由这一战打开。"}
           ],
           "causal_status": "兴亡天平的决定性转折"
       },
       orig="万历四十七年二月至三月，萨尔浒之战", prec="range", s=(1619, 3, 16), e=(1619, 5, 13), lunar_month=2, cal="gregorian", window=True,
       sources=[book("明史", "卷二五九·杨镐传"), wiki("萨尔浒之战", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「万历四十七年二月至三月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1619-03-16～1619-05-13；仅月精度，不补足日，不按月平移为公历月。 史载二月至三月，取两整月区间。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0199", name="改国号大清", period="明", category="政治", score=1,
       contested=True, rationale="皇太极称帝改元，清朝立国制度化",
       orig="崇德元年四月，皇太极称帝，改国号大清", prec="range", s=(1636, 5, 5), e=(1636, 6, 2), lunar_month=4, cal="gregorian", window=True,
       sources=[book("清史稿", "卷三·太宗本纪"), wiki("清朝", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「崇德元年四月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1636-05-05～1636-06-02；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0200", name="清军入北京(定鼎中原)", period="清", category="政治", score=0,
       contested=True, rationale="清廷入主北京、中原易主；山海关之战为其直接前奏",
       orig="顺治元年五月，清军入北京", prec="day", s=(1644, 6, 6), cal="gregorian",
       sources=[wiki("山海关之战", checked=False), book("清史稿", "卷四·世祖本纪")],
       notes="条目载清军1644-06-06进入北京(格里历)；山海关之战日期(四月廿二)涉旧历/格里历表述差异，本样本不强行折为单日。"),

    ev(id="EVT-0201", name="雅克萨之战", period="清", category="战争", score=1,
       contested=True, rationale="抗击沙俄东扩，为尼布楚条约奠基",
       orig="康熙二十四年、二十五年，雅克萨之战", prec="range", s=(1685, None, None), e=(1686, None, None), cal="gregorian",
       sources=[book("清史稿", "卷六·圣祖本纪"), wiki("雅克萨之战", checked=False)],
       notes="仅年精度区间。"),

    ev(id="EVT-0202", name="恰克图条约签订", period="清", category="外交", score=0,
       contested=True, rationale="划定中俄中段边界，贸易制度化；亦固化部分领土让步",
       orig="雍正五年，签订恰克图条约", prec="year", s=(1727, None, None), cal="gregorian",
       sources=[book("清史稿", "卷九·世宗本纪"), wiki("恰克图条约", checked=False)],
       notes="仅年精度；丁未年。"),

    ev(id="EVT-0203", name="四库全书成书", period="清", category="文化", score=0,
       contested=True, rationale="古代最大规模丛书工程；修书同时禁毁大量典籍",
       orig="乾隆四十七年，《四库全书》缮写告成", prec="year", s=(1782, None, None), cal="gregorian",
       sources=[book("清史稿", "卷一百四十五·艺文志"), wiki("四库全书", checked=False)],
       notes="仅年精度。"),

    # ---- 第八批增补: 近现代 ----

    ev(id="EVT-0204", name="天京事变", period="清", category="战争", score=-2,
       contested=True, rationale="太平天国领导集团自相残杀，由盛转衰的转折点",
       historical_arc={
           "immediate": "1856年天京事变：韦昌辉、石达开等内讧，杨秀清被杀，太平军精锐尽丧。",
           "assessment": "当年：内讧惨剧；由盛转衰链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1856-1858", "events": "石达开出走，军事指挥体系瓦解", "impact": "太平军军事实力断崖下跌。"},
               {"horizon": "中期", "years": "1860-1864", "events": "安庆、天京相继失守", "impact": "败局已定（天京陷落另有独立条目）。"},
               {"horizon": "远期", "years": "后期不延伸", "events": "停止延伸；太平天国覆灭已有独立条目", "impact": "脉络止于由盛转衰本身。"}
           ],
           "causal_status": "由盛转衰链（共识较强）"
       },
       orig="咸丰六年八月，天京事变", prec="day", s=(1856, 9, 2), cal="gregorian",
       sources=[wiki("太平天国", checked=False), book("清史稿", "卷四七五·洪秀全传")],
       notes="条目载1856-09-02(格里历)。"),

    ev(id="EVT-0205", name="兴中会成立", period="清", category="政治", score=1,
       contested=True, rationale="第一个革命团体，孙中山革命活动的起点",
       orig="光绪二十年十月，兴中会成立于檀香山", prec="day", s=(1894, 11, 24), cal="gregorian",
       sources=[wiki("兴中会", checked=False)],
       notes="成立日1894-11-24(格里历)。"),

    ev(id="EVT-0206", name="清廷宣示预备立宪", period="清", category="改革", score=0,
       contested=True, rationale="清末新政高潮；拖延式宪政未能挽救清朝",
       historical_arc={
           "immediate": "1906年诏定预备立宪，清廷试图以制度改革回应内忧外患；当年仍是改革承诺，不等于清朝已亡。",
           "assessment": "当年：改革性、试探性；执行缓慢，信任成本迅速上升。",
           "chains": [
               {"horizon": "短期", "years": "1907-1909", "events": "政潮、资政院筹备、地方咨议局成立", "impact": "立宪派与革命派都对清廷失望，改革空间被两头挤压。"},
               {"horizon": "中期", "years": "1910-1911", "events": "责任内阁争议、铁路国有化、保路运动", "impact": "清廷失去地方精英支持，革命形势迅速成熟。"},
               {"horizon": "远期", "years": "1911-1912", "events": "武昌起义、清帝退位", "impact": "预备立宪未能转化为合法性，反而成为清末改革失败链的一环。"}
           ],
           "causal_status": "改革失败链；结果并非当年确定"
       },
       orig="光绪三十二年七月十三日，诏预备立宪", prec="day", s=(1906, 9, 1), cal="gregorian",
       sources=[wiki("预备立宪", checked=False), book("清史稿", "卷二十四·德宗本纪")],
       notes="宣示立宪上谕日1906-09-01(格里历)；丙午年。"),

    ev(id="EVT-0207", name="光绪帝与慈禧太后相继去世", period="清", category="政治", score=0,
       contested=True, rationale="两宫驾崩、幼主即位，清朝最后三年的政局急转",
       historical_arc={
           "immediate": "1908年11月光绪帝与慈禧太后相继去世，溥仪即位。",
           "assessment": "当年：政局交接；清末急转链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1908-1911", "events": "摄政王载沣主政，立宪派渐失信任", "impact": "清廷政治中枢更加孤立。"},
               {"horizon": "中期", "years": "1911", "events": "辛亥革命，清帝退位", "impact": "清朝终结（相关事件各有独立条目）。"},
               {"horizon": "远期", "years": "后期不延伸", "events": "停止延伸；民国政局已有独立条目", "impact": "脉络止于清朝终结本身。"}
           ],
           "causal_status": "清末政局急转链（共识较强）"
       },
       orig="光绪三十四年十月，光绪帝(廿一日)、慈禧太后(廿二日)相继崩", prec="range", s=(1908, 11, 14), e=(1908, 11, 15), cal="gregorian",
       sources=[wiki("光绪帝", checked=False)],
       notes="1908-11-14/15为格里历；光绪死因2008年经检测系砒霜中毒。"),

    ev(id="EVT-0208", name="五卅运动", period="民国", category="社会", score=-1,
       contested=True, rationale="反帝爱国运动的高潮，促成大革命兴起；流血冲突本身是悲剧",
       orig="1925年5月30日，五卅惨案", prec="day", s=(1925, 5, 30), cal="gregorian",
       sources=[wiki("五卅运动", checked=False)],
       notes="惨案发生日。"),

    ev(id="EVT-0209", name="四一二事变", period="民国", category="政治", score=-2,
       contested=True, rationale="国共合作破裂，大革命失败；历史评价本身属于当代政治议题",
       orig="1927年4月12日，上海清党", prec="day", s=(1927, 4, 12), cal="gregorian",
       sources=[wiki("四一二事件", checked=False)],
       notes="事件发生日。"),

    ev(id="EVT-0210", name="中华苏维埃共和国成立", period="民国", category="政治", score=0,
       contested=True, rationale="中共建立第一个国家形态政权；评价属当代议题",
       orig="1931年11月7日，中华苏维埃共和国成立", prec="day", s=(1931, 11, 7), cal="gregorian",
       sources=[wiki("中华苏维埃共和国", checked=False)],
       notes="成立日(十月革命纪念日)。"),

    ev(id="EVT-0211", name="一二八事变", period="民国", category="战争", score=-1,
       contested=True, rationale="日军进攻上海，十九路军奋起抵抗",
       orig="1932年1月28日，日军进攻上海闸北", prec="day", s=(1932, 1, 28), cal="gregorian",
       sources=[wiki("一·二八事变", checked=False)],
       notes="事变发生日。"),

    ev(id="EVT-0212", name="花园口决堤", period="民国", category="社会", score=-2,
       contested=True, rationale="以水代兵阻滞日军，代价是数十万平民死亡与黄泛区灾难",
       orig="1938年6月9日，黄河花园口决堤", prec="day", s=(1938, 6, 9), cal="gregorian",
       sources=[wiki("花园口决堤事件", checked=False)],
       notes="决堤日。"),

    ev(id="EVT-0213", name="全面内战爆发", period="民国", category="战争", score=-2,
       contested=True, rationale="国共和谈破裂，第二次国共内战全面爆发",
       orig="1946年6月，国军进攻中原解放区，内战全面爆发", prec="year", s=(1946, None, None), cal="gregorian",
       sources=[wiki("第二次国共内战", checked=False)],
       notes="仅年精度；开战标志性事件(中原突围)为6月26日。"),

    ev(id="EVT-0214", name="大跃进", period="当代", category="政治", score=-2,
       contested=True, rationale="1958年发动；1981年《历史决议》定性为严重失误，评价仍有争议",
       orig="1958年5月，八大二次会议发动大跃进", prec="year", s=(1958, None, None), cal="gregorian",
       sources=[wiki("大跃进", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0215", name="文化大革命开始", period="当代", category="政治", score=-2,
       contested=False, rationale="1966-05-16通知标志发动；1981年《历史决议》定性为“内乱”",
       historical_arc={
           "immediate": "1966年5月16日通知发出，运动自上而下发动；红卫兵运动、破四旧接踵而至。",
           "assessment": "当年：政治运动发动；1981年《历史决议》定性为“给党、国家和各族人民带来严重灾难的内乱”。",
           "chains": [
               {"horizon": "短期", "years": "1966-1969", "events": "全国夺权、武斗、大批干部与知识分子受迫害", "impact": "社会秩序与教育科研体系严重破坏。"},
               {"horizon": "中期", "years": "1969-1976", "events": "运动反复，国民经济濒于崩溃边缘", "impact": "十年动乱以1976年粉碎四人帮告终。"},
               {"horizon": "远期", "years": "1978以后", "events": "十一届三中全会启动改革开放", "impact": "对文革的反思构成改革的直接政治动因。"}
           ],
           "causal_status": "重大负面（官方定性明确）"
       },
       orig="1966年5月16日，五一六通知发出", prec="day", s=(1966, 5, 16), cal="gregorian",
       sources=[wiki("文化大革命", checked=False)],
       notes="发动标志文件日期；丙午年。"),

    ev(id="EVT-0216", name="唐山大地震", period="当代", category="灾害", score=-2,
       rationale="24万余人遇难，20世纪死亡人数最多的地震之一",
       orig="1976年7月28日，唐山7.8级地震", prec="day", s=(1976, 7, 28), cal="gregorian",
       sources=[wiki("唐山大地震", checked=False)],
       notes="主震发生日。"),

    ev(id="EVT-0217", name="粉碎四人帮(文革结束)", period="当代", category="政治", score=1,
       contested=True, rationale="结束十年内乱，改革开放的历史前提",
       orig="1976年10月6日，粉碎四人帮", prec="day", s=(1976, 10, 6), cal="gregorian",
       sources=[wiki("粉碎四人帮", checked=False)],
       notes="行动日。"),

    ev(id="EVT-0218", name="深圳经济特区设立", period="当代", category="改革", score=1,
       contested=True, rationale="改革开放的试验田与象征；发展代价之争议并存",
       historical_arc={
           "immediate": "1980年深圳经济特区设立，蛇口工业区先行先试。",
           "assessment": "当年：特区试验；试验—推广链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1980-1984", "events": "特区招商引资、体制试验", "impact": "对外开放窗口形成。"},
               {"horizon": "中期", "years": "1984-1988", "events": "沿海城市开放、海南建省", "impact": "特区经验向东南沿海推广。"},
               {"horizon": "远期", "years": "1992", "events": "南方谈话肯定特区道路", "impact": "特区模式上升为国家战略（南巡另有独立条目）。"}
           ],
           "causal_status": "试验—推广链（共识较强）"
       },
       orig="1980年8月26日，五届全国人大常委会批准设立深圳经济特区", prec="day", s=(1980, 8, 26), cal="gregorian",
       sources=[wiki("深圳经济特区", checked=False)],
       notes="批准日。"),

    ev(id="EVT-0219", name="邓小平南方谈话", period="当代", category="改革", score=1,
       contested=True, rationale="推动改革开放再出发的理论与实践转折",
       historical_arc={
           "immediate": "1992年初南巡谈话，肯定特区道路、推动市场经济。",
           "assessment": "当年：理论定调；定调链，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1992", "events": "中共十四大明确社会主义市场经济目标", "impact": "改革方向定型。"},
               {"horizon": "中期", "years": "1993-2001", "events": "市场经济体制建设，深化对外开放", "impact": "国民经济持续快速增长。"},
               {"horizon": "远期", "years": "2001", "events": "加入世界贸易组织", "impact": "制度与国际体系接轨（入世另有独立条目）。"}
           ],
           "causal_status": "定调链（共识较强）"
       },
       orig="1992年1月18日至2月21日，邓小平南巡", prec="range", s=(1992, 1, 18), e=(1992, 2, 21), cal="gregorian",
       sources=[wiki("邓小平", checked=False)],
       notes="南巡起止日。"),

    ev(id="EVT-0220", name="神舟五号载人航天", period="当代", category="科技", score=1,
       rationale="首次载人航天成功，航天史里程碑",
       orig="2003年10月15日，神舟五号发射", prec="day", s=(2003, 10, 15), cal="gregorian",
       sources=[wiki("神舟五号", checked=False)],
       notes="发射日。"),

    ev(id="EVT-0221", name="汶川大地震", period="当代", category="灾害", score=-2,
       rationale="约7万人遇难，举国救灾亦展现社会动员能力",
       orig="2008年5月12日，汶川8.0级地震", prec="day", s=(2008, 5, 12), cal="gregorian",
       sources=[wiki("汶川大地震", checked=False)],
       notes="主震发生日。"),

    ev(id="EVT-0222", name="武汉封城(新冠疫情)", period="当代", category="灾害", score=-2,
       contested=True, rationale="现代最大规模封城措施；防控成效与次生代价评价分歧",
       orig="2020年1月23日，武汉封城", prec="day", s=(2020, 1, 23), cal="gregorian",
       sources=[wiki("2019冠狀病毒病疫情", checked=False)],
       notes="封城措施生效时刻(1月23日10时)。"),

    ev(id="EVT-0223", name="丁戊奇荒(光绪大饥荒)", period="清", category="灾害", score=-2,
       contested=True, rationale="1876-1879年华北大旱饥荒，以1877丁丑、1878戊寅为高峰，“丁戊”由此得名；死亡以百万计，是近代中国规模最大的灾荒之一",
       orig="光绪二年至五年（1876—1879），华北大旱饥荒，光绪三四年（丁丑、戊寅）为高峰", prec="range", s=(1876, None, None), e=(1879, None, None), cal="gregorian",
       sources=[{"work": "中国人民大学清史研究所·近代史研究专题", "chapter": "丁戊奇荒研究",
                 "url": "https://iqh.ruc.edu.cn/old/qdshsyj/sh_xsqy/ndrd2/7055fff60d164ea7932ef2e883d48b5c.htm",
                 "role": "authority", "verified": False,
                 "note": "外部审校直读：灾荒持续1876—1879年，1877—1878年为高峰。本库环境访问该页返回证书错误(ERR_CERT_AUTHORITY_INVALID)/被拦截，未能直读，按审校转引记录并保留待复核状态"},
                book("中国近代十大灾荒", "丁戊奇荒章", None, verified=False, role="authority",
                     note="书目依据（李文海等著，上海古籍出版社），未见在线全文，未核读"),
                wiki("丁戊奇荒", checked=False)],
       evidence_grade="B",
       notes="v0.7.1 修正：原纪年误作“同治十三年至十五年”（同治仅十三年，实误），事件期间实为光绪二年至五年（1876—1879，1876年即光绪二年）；早期与高峰的区分按事件定义取“1876—1879为全期、1877—1878为高峰”。依据为中国人民大学清史研究所研究（审校直读，本环境未能直读该页，标 verified=false）。仅年精度区间，日精度待专业灾荒编年表核定。"),

    ev(id="EVT-0224", name="天启大饥荒(旱灾)", period="明", category="灾害", score=-2,
       contested=True, rationale="天启末年至崇祯初年，北方大旱饥荒，盗匪四起，加速明亡",
       orig="天启七年至崇祯二年，畿辽大旱饥荒", prec="range", s=(1627, None, None), e=(1629, None, None), cal="gregorian",
       sources=[wiki("天启", checked=False)],
       notes="仅年精度区间；丁亥、戊子、己丑年间。"),

    ev(id="EVT-0225", name="黄河铜瓦厢决口改道", period="清", category="灾害", score=-2,
       contested=True, rationale="黄河在铜瓦厢决口并长期改道入大清河，华北水系与漕运格局剧变",
       orig="咸丰五年六月，黄河铜瓦厢决口，改道入大清河", prec="range", s=(1855, 7, 14), e=(1855, 8, 12), lunar_month=6, cal="gregorian", window=True,
       sources=[wiki("黄河改道", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「咸丰五年六月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1855-07-14～1855-08-12；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0226", name="黄河郑州决口(特大水灾)", period="清", category="灾害", score=-2,
       contested=True, rationale="黄河决口淹没郑州及下游大片地区，造成重大人员与财产损失",
       orig="光绪十三年七月，黄河在郑州附近决口", prec="year", s=(1887, None, None), cal="gregorian",
       sources=[wiki("黄河改道", checked=False)],
       notes="仅年精度；死亡人数存在不同统计，未采用单一数字。"),

    ev(id="EVT-0227", name="1910年东北鼠疫", period="清", category="灾害", score=-2,
       contested=True, rationale="肺鼠疫大流行，波及东北多地，促成现代公共卫生防疫体系建设",
       orig="宣统二年至三年，东北鼠疫流行", prec="range", s=(1910, None, None), e=(1911, None, None), cal="gregorian",
       sources=[wiki("鼠疫", checked=False)],
       notes="仅年精度区间；丁未、庚戌年间，疫情高峰在1910年至1911年。"),

    ev(id="EVT-0228", name="1920年海原大地震", period="民国", category="灾害", score=-2,
       rationale="中国历史上伤亡极重的大地震之一，波及宁夏、甘肃等地",
       orig="1920年12月16日，海原大地震", prec="day", s=(1920, 12, 16), cal="gregorian",
       sources=[wiki("海原大地震", checked=False)],
       notes="主震发生日；伤亡数字因统计口径不同存在差异。"),

    ev(id="EVT-0229", name="1931年江淮大水灾", period="民国", category="灾害", score=-2,
       contested=True, rationale="长江、淮河、黄河等流域持续洪涝，受灾范围与人员损失极为严重",
       orig="1931年，长江中下游及淮河流域特大洪水", prec="year", s=(1931, None, None), cal="gregorian",
       sources=[wiki("水灾", checked=False)],
       notes="仅年精度；灾情统计存在较大口径差异，未采用未经统一核定的死亡总数。"),

    ev(id="EVT-0230", name="1970年通海大地震", period="当代", category="灾害", score=-2,
       rationale="云南通海发生强震，造成重大人员伤亡与房屋破坏",
       orig="1970年1月5日，通海大地震", prec="day", s=(1970, 1, 5), cal="gregorian",
       sources=[wiki("通海大地震", checked=False)],
       notes="主震发生日。"),

    ev(id="EVT-0231", name="1975年河南特大暴雨与水库溃坝", period="当代", category="灾害", score=-2,
       contested=True, rationale="台风暴雨引发板桥等水库溃坝，造成严重洪灾；死亡统计存在不同口径",
       orig="1975年8月，河南特大暴雨及板桥水库溃坝", prec="month", s=(1975, 8, None), cal="gregorian",
       sources=[wiki("板桥水库溃坝", checked=False)],
       notes="仅月精度；不采用未经统一核定的死亡数字。"),

    ev(id="EVT-0232", name="1998年长江大水", period="当代", category="灾害", score=-2,
       contested=True, rationale="长江流域特大洪水，造成重大经济损失并推动防洪治理反思",
       orig="1998年夏，长江流域特大洪水", prec="year", s=(1998, None, None), cal="gregorian",
       sources=[wiki("1998年中国洪水", checked=False)],
       notes="仅年精度；洪水过程跨越多月。"),

    ev(id="EVT-0233", name="2003年非典疫情", period="当代", category="灾害", score=-2,
       contested=True, rationale="全球性传染病疫情，推动传染病监测与公共卫生体系建设",
       orig="2003年，严重急性呼吸道综合征(SARS)疫情", prec="year", s=(2003, None, None), cal="gregorian",
       sources=[wiki("严重急性呼吸道综合征", checked=False)],
       notes="仅年精度；疫情跨越多个地区和月份。"),

    ev(id="EVT-0234", name="玉树地震", period="当代", category="灾害", score=-2,
       rationale="青海玉树发生强震，造成重大人员伤亡和藏区基础设施损毁",
       orig="2010年4月14日，玉树地震", prec="day", s=(2010, 4, 14), cal="gregorian",
       sources=[wiki("玉树地震", checked=False)],
       notes="主震发生日。"),

    ev(id="EVT-0235", name="岐山崩·三川竭(西周地震)", period="西周", category="灾害", score=-1,
       contested=True, rationale="中国最早的著名地震灾害记载之一，伯阳父以其论周将亡",
       orig="周幽王二年，三川竭，岐山崩", prec="year", s=(-779, None, None), cal="gregorian",
       sources=[book("国语", "卷一·周语上"), wiki("周幽王", checked=False)],
       notes="仅年精度（前780年）；灾情规模史料笼统，评分从宽。"),

    ev(id="EVT-0236", name="黄河首次大改道(河徙)", period="春秋", category="灾害", score=-2,
       contested=True, rationale="史载首次黄河大改道，华北水系格局剧变；年代与路线为通行说法",
       orig="周定王五年，河徙", prec="year", s=(-601, None, None), cal="gregorian",
       sources=[book("汉书", "卷二十九·沟洫志"), wiki("黄河改道", checked=False)],
       notes="仅年精度（前602年）；具体改道路线与年代学界有不同论证。"),

    ev(id="EVT-0237", name="瓠子决口", period="西汉", category="灾害", score=-2,
       contested=True, rationale="黄河决口泛滥十余郡，汉武帝亲临堵口作《瓠子歌》，汉代最著名水患",
       orig="元光三年，河决瓠子，东南注巨野，通于淮、泗", prec="year", s=(-131, None, None), cal="gregorian",
       sources=[book("史记", "卷二十九·河渠书"), wiki("黄河改道", checked=False)],
       notes="仅年精度（前132年）；《史记·河渠书》为治河史第一篇专文。"),

    ev(id="EVT-0238", name="建安大疫", period="东汉", category="灾害", score=-2,
       contested=True, rationale="东汉末年大疫，人口损失惨重；张仲景《伤寒杂病论》自序所记，疫病史标志事件",
       orig="建安二十二年，疠气流行，家家有僵尸之痛", prec="year", s=(217, None, None), cal="gregorian",
       sources=[book("伤寒杂病论", "张仲景自序"), wiki("伤寒杂病论", checked=False)],
       notes="仅年精度；该年大疫范围与病种（疑为伤寒类传染病）仍有研究讨论。"),

    ev(id="EVT-0239", name="商胡决口(黄河第三次大改道)", period="北宋", category="灾害", score=-2,
       contested=True, rationale="庆历年间黄河决口改道北流，宋人治河之争延续数十年",
       orig="庆历八年，河决商胡埽，改道北流", prec="year", s=(1048, None, None), cal="gregorian",
       sources=[book("宋史", "卷九十一·河渠志"), wiki("黄河改道", checked=False)],
       notes="仅年精度。"),

    ev(id="EVT-0240", name="洪洞大地震", period="元", category="灾害", score=-2,
       rationale="元大德七年山西洪洞赵城强震，中国历史上首个有明确记载的8级地震，死亡极众",
       orig="大德七年八月辛卯夜，晋宁路（平阳、太原）地震", prec="day", s=(1303, 9, 25), lunar_month=8, lunar_day=6, gz_day_source="辛卯", cal="gregorian",
       sources=[book("元史", "卷二十一·成宗纪四", url="https://zh.wikisource.org/wiki/元史/卷021", verified=True, note="维基文库原文直读(2026-06-16)：『八月己丑…辛卯，夜地震，平阳、太原尤甚，村堡移徙，地裂成渠，人民压死不可胜计』"),
                book("中国地震信息网《1303年中国山西省洪洞地震》", "山西省地震局转载", url="https://www.xizdzj.gov.cn/a/347.html", verified=True, role="authority", note="专业地震资料原文直读：『1303年9月17日北京时间傍晚8点左右(元朝大德七年八月初六日戌时)…洪洞地震 8级』"),
                wiki("洪洞赵城地震", checked=False)],
       evidence_grade="A",
       notes="日期精度提升(2026-06-16→再细化到日，并升 A)：原为月精度窗口。据《元史·成宗纪四》卷二十一『辛卯，夜地震，平阳、太原尤甚』，地震在 大德七年八月辛卯（己丑之后二日）。经 sxtwl 逆向换算，八月辛卯=八月初六=历史历(儒略)1303-09-17=推算格里历 1303-09-25，JDN=2197238，日干支辛卯，均与史料一致。专业地震资料记『1303年9月17日（大德七年八月初六日戌时）8级』，其 9-17 为儒略口径，对应推算格里 09-25。两独立来源（元史 primary 已核读 + 地震专业资料 authority）且原文直读。",
       checks=["《元史·成宗纪四》卷21原文直读：八月己丑…辛卯夜地震，平阳、太原尤甚",
               "sxtwl 逆向换算：八月辛卯=初六=儒略1303-09-17=推算格里1303-09-25，JDN=2197238，日干支辛卯一致",
               "专业地震资料（山西省地震局转载）直读：1303-09-17(儒略)傍晚戌时，8级"]),

    ev(id="EVT-0241", name="崇祯大旱", period="明", category="灾害", score=-2,
       rationale="明末连续多年北方大旱（小冰期背景），饥荒与民变交织，与明亡直接相关",
       orig="崇祯十年至十四年，北方连年大旱", prec="range", s=(1637, None, None), e=(1641, None, None), cal="gregorian",
       sources=[book("明史", "卷三十·五行志三"), wiki("崇祯", checked=False)],
       notes="仅年精度区间；丁丑至辛巳年间。"),

    ev(id="EVT-0242", name="郯城大地震", period="清", category="灾害", score=-2,
       rationale="康熙七年山东郯城8.5级地震，中国东部有记载的最大地震，波及范围极广",
       orig="康熙七年六月十七日戌时，郯城地震", prec="day", s=(1668, 7, 25), lunar_month=6, lunar_day=17, cal="gregorian",
       sources=[book("清史稿", "卷四十四·灾异志五"),
                book("山东地方志·地震库《1668年郯城8.5级地震考证》", "第一辑", url="https://shandong-chorography.org/database/a/section/8/article/124/", verified=True, role="authority", note="专业考证原文直读(2026-06-16)：『1668年7月25日（清康熙七年六月十七日戌时），山东南部发生8.5级地震』"),
                wiki("郯城大地震", checked=False)],
       evidence_grade="A",
       notes="日期精度提升(2026-06-16→升 A)：史料载『康熙七年六月十七日戌时』。山东地方志地震库专业考证直读确证发震时间为 1668-07-25（六月十七日戌时），震级8.5（重评为8½）；经 sxtwl 逆向换算，农历六月十七日=推算格里 1668-07-25，甲申日，与专业考证年份/月日一致。两条独立来源(清史稿+山东方志专业考证)且专业考证已核读。",
       checks=["山东方志《1668年郯城8.5级地震考证》直读：发震 1668-07-25（康熙七年六月十七日戌时），8.5级",
               "sxtwl 逆向换算农历六月十七日=1668-07-25(甲申)，与专业考证日期一致",
               "日序为史载明确日期，换算经 5 组已知锚点自检"]),

    ev(id="EVT-0243", name="宋神宗即位(王安石入对)", period="北宋", category="政治", score=0,
       contested=True, rationale="新君即位、改革议题进入决策中心；当年本身并非灾祸，而是深远脉络的起点",
       historical_arc={
           "immediate": "1067年正月英宗崩，神宗即位；王安石自江宁被召入对，主张变风俗、立法度。当年并无“乱象”，朝野视之为振作之机。",
           "assessment": "当年：中性/改革起点；中期：高争议；远期：北宋政治结构长期失衡的背景链之一。",
           "chains": [
               {"horizon": "短期", "years": "1069", "events": "王安石参知政事，青苗、募役、市易等新法次第推行", "impact": "财政与行政改革强化，但触动既得利益，朝野迅速分裂。"},
               {"horizon": "中期", "years": "1070-1100", "events": "新旧党争反复，元祐更化、绍圣绍述相继", "impact": "政策随党争翻覆，官僚体系内耗，政治共识瓦解。"},
               {"horizon": "远期", "years": "1126-1127", "events": "靖康之变，北宋灭亡", "impact": "只能作为复杂背景链之一；史学界对变法与亡国之间的因果强度仍有争论。"}
           ],
           "causal_status": "深远脉络起点；因果强度有争议"
       },
       orig="治平四年正月，英宗崩，神宗即位", prec="range", s=(1067, 1, 24), e=(1067, 2, 22), lunar_month=1, cal="gregorian", window=True,
       sources=[book("宋史", "卷十四·神宗纪"), book("宋史", "卷三二七·王安石传"), book("续资治通鉴长编", "治平四年")],
       notes="日期精度提升(2026-06-16)：史料载「治平四年正月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1067-01-24～1067-02-22；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0244", name="汉文帝即位(文景之治开端)", period="西汉", category="政治", score=1,
       contested=True, rationale="吕后去世后政权平稳过渡，开启轻徭薄赋的休养之治",
       historical_arc={
           "immediate": "前180年吕后去世，周勃、陈平等迎立代王刘恒为文帝；即位之初即除苛法、与民休息。",
           "assessment": "当年：平稳过渡；中长期：文景之治的开端，善政链共识较强。",
           "chains": [
               {"horizon": "短期", "years": "前180-前157", "events": "文帝轻徭薄赋、废除肉刑、节俭恤民", "impact": "府库充盈、户口滋殖，社会从秦末战乱中恢复。"},
               {"horizon": "中期", "years": "前157-前154", "events": "景帝承之，平七国之乱", "impact": "中央集权强化，为武帝开拓奠定物质基础。"},
               {"horizon": "远期", "years": "前141以后", "events": "武帝得以集中财力开拓边疆", "impact": "文景之治是汉武盛世的直接前提。"}
           ],
           "causal_status": "善政链（共识较强）"
       },
       orig="前180年，吕后崩，迎立代王刘恒即帝位", prec="year", s=(-179, None, None), cal="gregorian",
       sources=[book("史记", "卷十·孝文本纪"), book("汉书", "卷四·文帝纪")],
       notes="仅年精度；文帝即位于前180年（诸吕平定后）。"),

    ev(id="EVT-0245", name="汉武帝即位", period="西汉", category="政治", score=2,
       contested=True, rationale="中国历史上影响最深远的皇帝之一；功业与代价并存",
       historical_arc={
           "immediate": "前141年景帝崩，16岁的刘彻即位；初期受制于窦太后，亲政后大刀阔斧。",
           "assessment": "当年：新君即位；深远制度起点，功过并存。",
           "chains": [
               {"horizon": "短期", "years": "前133-前119", "events": "马邑之谋、漠北之战，匈奴远遁", "impact": "汉朝确立对北方边疆的主动权（漠北之战另有独立条目）。"},
               {"horizon": "中期", "years": "前134-前87", "events": "推恩令、独尊儒术、盐铁官营、均输平准", "impact": "中央集权与儒家正统确立，两千年帝制格局基本成形。"},
               {"horizon": "远期", "years": "晚年至前87", "events": "巫蛊之祸、轮台罪己", "impact": "晚年反思转向休养，昭宣中兴接续。"}
           ],
           "causal_status": "深远制度起点；功过并存（共识较强）"
       },
       orig="前141年，景帝崩，刘彻即位", prec="year", s=(-140, None, None), cal="gregorian",
       sources=[book("汉书", "卷六·武帝纪")],
       notes="仅年精度；即位于前141年（建元元年）。"),

    ev(id="EVT-0246", name="汉宣帝即位(昭宣中兴)", period="西汉", category="政治", score=1,
       contested=True, rationale="霍光死后亲政，整顿吏治，西汉国力达到鼎盛",
       historical_arc={
           "immediate": "前74年昭帝崩、昌邑王被废后，刘询（宣帝）即位，霍光辅政；霍光死后宣帝亲政。",
           "assessment": "当年：政权动荡后的过渡；中长期：昭宣中兴，善政链共识较强。",
           "chains": [
               {"horizon": "短期", "years": "前74-前68", "events": "霍光辅政至死，宣帝随后收回权力", "impact": "霍氏族灭，皇权中枢重组。"},
               {"horizon": "中期", "years": "前68-前49", "events": "整顿吏治、轻徭薄赋、设西域都护府", "impact": "户口恢复增长，西域纳入版图（都护府另有独立条目）。"},
               {"horizon": "远期", "years": "前49以后", "events": "昭宣中兴延续", "impact": "西汉国力鼎盛，为元成衰败留下对比基线。"}
           ],
           "causal_status": "善政链（共识较强）"
       },
       orig="前74年，昌邑王废，刘询即帝位", prec="year", s=(-73, None, None), cal="gregorian",
       sources=[book("汉书", "卷八·宣帝纪")],
       notes="仅年精度；宣帝即位于前74年。"),

    ev(id="EVT-0247", name="孝宗即位(弘治中兴)", period="明", category="政治", score=1,
       contested=True, rationale="宪宗崩后孝宗即位，除弊政、任贤能，史称弘治中兴",
       historical_arc={
           "immediate": "1487年宪宗崩，18岁的朱祐樘即位；即位即除传奉官、斥佞幸，整肃朝政。",
           "assessment": "当年：新君即位；中长期：弘治中兴，善政链共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1487-1505", "events": "孝宗勤政纳谏，任用王恕、马文升、刘大夏", "impact": "政治清明，经济复苏，史称“中兴”。"},
               {"horizon": "中期", "years": "1505-1521", "events": "孝宗崩，武宗即位，刘瑾专权", "impact": "弘治成果部分被侵蚀，朝政再度败坏。"},
               {"horizon": "远期", "years": "1521-1560", "events": "嘉靖大礼议、严嵩专权", "impact": "明代政治中枢持续恶化，为晚明衰败埋下伏笔。"}
           ],
           "causal_status": "善政—回摆链（共识较强）"
       },
       orig="成化二十三年八月，宪宗崩，孝宗即位", prec="range", s=(1487, 8, 28), e=(1487, 9, 25), lunar_month=8, cal="gregorian", window=True,
       sources=[book("明史", "卷十五·孝宗本纪")],
       notes="日期精度提升(2026-06-16)：史料载「成化二十三年八月」，经 sxtwl 逆向换算得该农历月之推算格里历区间 1487-08-28～1487-09-25；仅月精度，不补足日，不按月平移为公历月。原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"),

    ev(id="EVT-0248", name="乾隆帝去世(嘉庆亲政)", period="清", category="政治", score=0,
       contested=True, rationale="太上皇驾崩，嘉庆亲政并迅速处置和珅；清朝由盛转衰的标志性节点",
       historical_arc={
           "immediate": "1799年正月初三乾隆帝崩，嘉庆帝亲政；随即赐死和珅，抄没家产。",
           "assessment": "当年：政权交接与整肃；由盛转衰的节点，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1799-1800", "events": "和珅案清查，嘉庆帝试图刷新政治", "impact": "短期内整肃吏治，释放改革信号。"},
               {"horizon": "中期", "years": "1799-1820", "events": "白莲教起义耗饷、吏治腐败积重", "impact": "清朝由盛转衰，史称“嘉道中衰”。"},
               {"horizon": "远期", "years": "1820-1840", "events": "内政积弊与鸦片输入", "impact": "构成鸦片战争前的衰落背景（鸦片战争另有独立条目）。"}
           ],
           "causal_status": "由盛转衰的节点（共识较强）"
       },
       orig="嘉庆四年正月初三壬戌辰刻，乾隆帝崩", prec="day", s=(1799, 2, 7), lunar_month=1, lunar_day=3, gz_day_source="壬戌", cal="gregorian",
       sources=[book("清史稿", "卷十五·高宗本纪"),
                book("清实录·仁宗睿皇帝实录", "卷三十七", url="https://zh.wikisource.org/zh-hans/清實錄/仁宗睿皇帝實錄/卷三十七", verified=True, note="维基文库原文直读(2026-06-16)：『嘉庆四年正月…壬戌｡辰刻｡太上皇帝崩』，前一日辛酉载圣躬不豫"),
                wiki("乾隆帝", checked=False)],
       evidence_grade="A",
       notes="日期精度提升(2026-06-16→升 A)：《清实录·仁宗睿皇帝实录》卷三十七原文直读，嘉庆四年正月二日辛酉『太上皇帝圣躬不豫』、三日壬戌『辰刻…太上皇帝崩』。经 sxtwl 逆向换算，正月初三=推算格里 1799-02-07，壬戌日，与实录干支一致。两条独立来源(清实录 primary 已核读 + 清史稿)。",
       checks=["《清实录·仁宗睿皇帝实录》卷37直读：正月二日辛酉不豫、三日壬戌辰刻崩",
               "sxtwl 逆向换算正月初三=1799-02-07(壬戌)，与实录干支一致"]),

    # ---- Batch A (2026-11-26): 文化 / 科技 / 社会线 ----
    ev(id="EVT-0249", name="司马迁《史记》成书", period="西汉", category="文化", score=1,
       rationale="中国第一部纪传体通史，史学与文学双重奠基",
       historical_arc={
           "immediate": "前91年前后司马迁完成《史记》，首创纪传体，记黄帝至汉武帝三千年。",
           "assessment": "当年：史学巨著问世；共识较强。",
           "chains": [
               {"horizon": "短期", "years": "前1世纪", "events": "《汉书》断代为史，体例承袭", "impact": "纪传体成为正史标准体例。"},
               {"horizon": "中期", "years": "1-11世纪", "events": "二十四史体系逐步形成", "impact": "中国成为世界上史书连续性最强的文明。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；史学影响属长时段文化现象", "impact": "脉络止于史书体例的确立。"}
           ],
           "causal_status": "史学奠基链（共识较强）"
       },
       orig="征和年间，《史记》成书", prec="year", s=(-90, None, None), cal="gregorian", date_kind="approx",
       sources=[book("史记", "卷一百三十·太史公自序")],
       notes="近似日期：成书年代有前104年起笔、前91年前后基本完成等说，取约数；不进入严格干支统计。"),

    ev(id="EVT-0250", name="张衡造候风地动仪", period="东汉", category="科技", score=1,
       rationale="世界最早的地震观测仪器之一，体现汉代科技高峰",
       orig="阳嘉元年，张衡造候风地动仪", prec="year", s=(132, None, None), cal="gregorian",
       sources=[book("后汉书", "卷五十九·张衡传")],
       notes="仅年精度；原仪器已失传，形制依《后汉书》记载复原。"),

    ev(id="EVT-0251", name="佛教传入中国（永平求法）", period="东汉", category="文化", score=1,
       contested=True, rationale="外来宗教与中国文化融合的开端，影响深远但具体传入年份存争议",
       historical_arc={
           "immediate": "相传汉明帝遣使求法，迎迦叶摩腾、竺法兰至洛阳，建白马寺译经。",
           "assessment": "当年：宗教传入；具体年份有65/67等说，存争议。",
           "chains": [
               {"horizon": "短期", "years": "1-3世纪", "events": "佛经汉译开始，格义之学兴起", "impact": "佛教进入中国思想世界。"},
               {"horizon": "中期", "years": "4-6世纪", "events": "鸠摩罗什译经、南北朝崇佛", "impact": "佛教中国化加速（译经另有独立条目）。"},
               {"horizon": "远期", "years": "7-9世纪", "events": "禅宗等汉传宗派成熟，三教合一思潮", "impact": "佛教彻底融入中国文化（会昌毁佛另有独立条目）。"}
           ],
           "causal_status": "文化融合链；起始年份存争议"
       },
       orig="相传永平十年，汉明帝求法，白马驮经", prec="year", s=(67, None, None), cal="gregorian",
       date_kind="approx", dispute_date=True,
       sources=[book("后汉书", "卷八十八·西域传")],
       notes="近似日期：传入年份有前2年、65年、67年等说，以传统说法67年记年，非确证时点；不进入严格干支统计。白马寺创建（永平十一年，68年，洛阳）为佛教传入后的建制事件，与本条『永平求法』并非同一事件，不机械合并；为守『不增加事件数量』之约，白马寺不另立记录，其创建年代在此注明。"),

    ev(id="EVT-0252", name="王羲之《兰亭序》", period="东晋", category="文化", score=1,
       rationale="“天下第一行书”，书法艺术巅峰，魏晋风度的标志",
       orig="永和九年三月初三，会稽山阴兰亭雅集", prec="day", s=(353, 4, 23), lunar_month=3, lunar_day=3, cal="gregorian",
       sources=[wiki("兰亭集序", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「永和九年三月初三」(农历3月3日)，经 sxtwl(寿星天文历) 逆向换算(朔日/月长定月界)得推算格里历 353-04-23；日序为史载明确日期，换算经5组已知锚点自检。原为年精度。"),

    ev(id="EVT-0253", name="鸠摩罗什长安译经", period="东晋", category="文化", score=1,
       contested=True, rationale="汉传佛教翻译高峰，《金刚经》《法华经》等中译本奠基",
       historical_arc={
           "immediate": "401年后秦姚兴迎鸠摩罗什至长安，设译场，译经七十余部。",
           "assessment": "当年：大规模译经；共识较强。",
           "chains": [
               {"horizon": "短期", "years": "401-413", "events": "《金刚经》《法华经》《维摩诘经》等译出", "impact": "大乘经典汉语定本确立。"},
               {"horizon": "中期", "years": "5-8世纪", "events": "玄奘、义净续译", "impact": "佛经汉译体系完备（玄奘另有独立条目）。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；佛教宗派形成另有脉络", "impact": "脉络止于译经体系确立。"}
           ],
           "causal_status": "文化传播链（共识较强）"
       },
       orig="弘始三年，鸠摩罗什至长安译经", prec="range", s=(401, None, None), e=(413, None, None), cal="gregorian",
       sources=[wiki("鸠摩罗什", checked=False)],
       notes="仅年精度区间；401年抵长安，413年卒，译经活动贯穿其间。"),

    ev(id="EVT-0254", name="玄奘西行求法", period="唐", category="文化", score=1,
       rationale="中印文化交流巅峰，《大唐西域记》兼具史地价值",
       historical_arc={
           "immediate": "玄奘自长安西行（始年有627/629两说），645年携佛经657部返长安，主持译经。",
           "assessment": "当年：求法壮举；共识较强。",
           "chains": [
               {"horizon": "短期", "years": "645-664", "events": "主持译经七十余部、约1335卷（《大般若经》等）", "impact": "唯识宗等经典汉译完成。"},
               {"horizon": "中期", "years": "645-713", "events": "《大唐西域记》成书", "impact": "印度等地古史地资料，近代考古据此发掘那烂陀。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；后世小说演绎属文学创作", "impact": "脉络止于真实求法与译经。"}
           ],
           "causal_status": "文化交流链（共识较强）"
       },
       orig="贞观元年至十九年（出发年有627/629两说），玄奘自长安西行求法，645年归", prec="range", s=(627, None, None), e=(645, None, None), cal="gregorian", dispute_date=True,
       date_kind="approx",
       sources=[wiki("玄奘", checked=False), book("大唐西域记", "卷十")],
       notes="纠误：备注既承认出发年有627（部分早期传记系年）与629（《大慈恩寺三藏法师传》贞观三年说，学界通行）两说未决，便不应标 date_kind=exact 进入确定年份统计。今标记日期争议、改 date_kind=approx，排除出已核验统计；归国贞观十九年（645）两说一致。"),

    ev(id="EVT-0255", name="科举制创立", period="隋", category="改革", score=1,
       contested=True, rationale="选官制度由门第转向考试，中国社会结构的根本变革之一",
       historical_arc={
           "immediate": "隋炀帝大业年间设进士科，以考试取士，科举制初具规模。",
           "assessment": "当年：选官新制；创立年份有605/606/607诸说，存争议。",
           "chains": [
               {"horizon": "短期", "years": "605-618", "events": "进士科渐成定制", "impact": "打破门阀垄断仕途的开端。"},
               {"horizon": "中期", "years": "618-907", "events": "唐科举完善，常科、制科并行", "impact": "社会阶层流动机制确立，士大夫政治形成。"},
               {"horizon": "远期", "years": "1905", "events": "清末废除科举", "impact": "行之1300年的选官制度终结（废科举另有独立条目）。"}
           ],
           "causal_status": "制度变革链；创立年份存争议"
       },
       orig="隋大业年间，炀帝始建进士科（始年有争议）", prec="year", s=(605, None, None), cal="gregorian", dispute_date=True,
       date_kind="approx",
       sources=[book("通典", "卷十四·选举二（历代制中）",
                     "https://zh.wikisource.org/wiki/通典/卷014", verified=True,
                     note="“煬帝始建進士科”原文经维基文库直接核对（抓取日期以来源缓存记录为准，2026-11-24）"),
                wiki("科举", checked=False)],
       notes="纠误：旧引《隋书·选举志》有误——《隋书》十志无选举志（卷二十六为百官志上），选官制度线索宜查《通典》。今改据《通典·选举二》“炀帝始建进士科”，但《通典》未系具体年；始年仍有开皇七年(587)、大业元年(605)、大业二年(606)诸说，学界无定论，故保持 date_kind=approx、标记日期争议并排除出已核验统计。"),

    ev(id="EVT-0256", name="雕版印刷《金刚经》", period="唐", category="科技", score=1,
       rationale="现存最早有明确纪年的雕版印刷品，印刷术实用化标志",
       orig="咸通九年四月十五日，王玠刻《金刚经》", prec="day", s=(868, 5, 15), lunar_month=4, lunar_day=15, cal="gregorian",
       sources=[wiki("金刚经 (敦煌本)", checked=False)],
       notes="日期精度提升(2026-06-16)：史料载「咸通九年四月十五日」(农历4月15日)，经 sxtwl(寿星天文历) 逆向换算(朔日/月长定月界)得推算格里历 868-05-15；日序为史载明确日期，换算经5组已知锚点自检。原为年精度。"),

    ev(id="EVT-0257", name="火药用于战争", period="唐", category="科技", score=0,
       contested=True, rationale="四大发明之一进入军事领域，改变战争形态",
       historical_arc={
           "immediate": "唐末火药开始用于攻城（飞火），配方源于炼丹术。",
           "assessment": "当年：军事技术新事物；最早年份与形式存争议。",
           "chains": [
               {"horizon": "短期", "years": "10-13世纪", "events": "火箭、火球、震天雷等火器出现", "impact": "冷兵器时代开始松动。"},
               {"horizon": "中期", "years": "13-15世纪", "events": "蒙古西征传播火药", "impact": "火药经阿拉伯传入欧洲。"},
               {"horizon": "远期", "years": "15世纪以后", "events": "欧洲火器革命", "impact": "推动骑士阶层衰落与近代军事变革（长时段背景）。"}
           ],
           "causal_status": "技术传播链；起始细节存争议"
       },
       orig="唐末，火药用于军事", prec="year", s=(904, None, None), cal="gregorian",
       date_kind="approx", dispute_date=True,
       sources=[wiki("火药", checked=False)],
       notes="近似日期：最早军事应用通常系于唐末（904年前后），炼丹配方更早，确切年存争议；不进入严格干支统计。"),

    ev(id="EVT-0258", name="毕昇发明活字印刷", period="北宋", category="科技", score=2,
       rationale="印刷术革命性升级，比欧洲古腾堡早约四百年",
       orig="庆历年间，布衣毕昇发明胶泥活字", prec="year", s=(1045, None, None), cal="gregorian", date_kind="approx",
       sources=[book("梦溪笔谈", "卷十八·技艺"), wiki("毕昇", checked=False)],
       notes="近似日期：庆历(1041-1048)年间，《梦溪笔谈》记载，取中值约1045；不进入严格干支统计。"),

    ev(id="EVT-0259", name="沈括《梦溪笔谈》", period="北宋", category="科技", score=1,
       rationale="中国古代科技百科全书，记载活字印刷、指南针等多项成就",
       orig="元祐年间，沈括成《梦溪笔谈》", prec="year", s=(1088, None, None), cal="gregorian", date_kind="approx",
       sources=[wiki("梦溪笔谈", checked=False)],
       notes="近似日期：成书年代有1088年前后诸说；不进入严格干支统计。"),

    ev(id="EVT-0260", name="指南针用于航海", period="北宋", category="科技", score=2,
       contested=True, rationale="四大发明之一投入实用，大航海时代的技术前提",
       historical_arc={
           "immediate": "北宋末年舟师航海已用指南针辨别方向，见于《萍洲可谈》等记载。",
           "assessment": "当年：导航技术应用；具体最早年份存争议。",
           "chains": [
               {"horizon": "短期", "years": "12-13世纪", "events": "针路（航海指南针用法）成熟", "impact": "远洋航行不再完全依赖星象与地标。"},
               {"horizon": "中期", "years": "13-15世纪", "events": "经阿拉伯传入欧洲", "impact": "欧洲造船与导航技术结合。"},
               {"horizon": "远期", "years": "15-16世纪", "events": "地理大发现", "impact": "远洋探险成为可能（哥伦布1492等，属长时段背景）。"}
           ],
           "causal_status": "技术传播链（共识较强）"
       },
       orig="宣和年间（约1119年成书《萍洲可谈》），舟师已用指南针航海", prec="year", s=(1119, None, None), cal="gregorian", dispute_date=True,
       date_kind="approx",
       sources=[book("萍洲可谈", "卷二"), wiki("指南针", checked=False)],
       notes="指南针航海之最早明确记载见朱彧《萍洲可谈》（约1119年成书），述广州海舶“夜则观星，昼则观日，阴晦观指南针”；此为文献记载年代，非应用起始确年，且更早应用或存在。date_kind=approx，排除出已核验统计。"),

    ev(id="EVT-0261", name="鹅湖之会(朱陆之争)", period="南宋", category="文化", score=0,
       contested=True, rationale="理学内部最重要辩论，朱熹与陆九渊路线分歧",
       orig="淳熙二年，朱熹、陆九渊鹅湖之会", prec="year", s=(1175, None, None), cal="gregorian",
       sources=[wiki("鹅湖之会", checked=False)],
       notes="仅年精度；淳熙二年(1175)六月，江西鹅湖寺。"),

    ev(id="EVT-0262", name="理学成为官学", period="南宋", category="文化", score=1,
       contested=True, rationale="程朱理学取得官方正统地位，塑造此后七百年思想格局",
       historical_arc={
           "immediate": "1241年南宋诏以周敦颐、二程、张载、朱熹从祀孔庙，理学获官方认可。",
           "assessment": "当年：思想正统确立；对其功过评价历来有争议。",
           "chains": [
               {"horizon": "短期", "years": "1241-1313", "events": "元代定理学为官学，科举以朱注取士", "impact": "《四书》成为标准教材。"},
               {"horizon": "中期", "years": "1368-1905", "events": "明清以朱熹注释为科举标准", "impact": "思想统一与僵化并存，八股文形成。"},
               {"horizon": "远期", "years": "1905以后", "events": "废科举、新文化运动", "impact": "理学正统地位瓦解（相关事件另有独立条目）。"}
           ],
           "causal_status": "思想正统链；评价两极"
       },
       orig="淳祐元年，诏祀周程张朱", prec="year", s=(1241, None, None), cal="gregorian",
       sources=[wiki("程朱理学", checked=False)],
       notes="仅年精度；淳祐元年(1241)南宋诏以理学五子从祀孔庙。"),

    ev(id="EVT-0263", name="郭守敬《授时历》颁行", period="元", category="科技", score=2,
       rationale="中国古代精度最高的历法之一，行用三百六十余年",
       orig="至元十八年，《授时历》颁行", prec="year", s=(1281, None, None), cal="gregorian",
       sources=[wiki("授时历", checked=False)],
       notes="仅年精度；至元十八年(1281)正式颁行，回归年长365.2425秒与现行公历一致。"),

    ev(id="EVT-0264", name="《永乐大典》成书", period="明", category="文化", score=1,
       rationale="世界最大的百科全书之一，保存大量后世亡佚古籍",
       orig="永乐六年，《永乐大典》成书", prec="year", s=(1408, None, None), cal="gregorian",
       sources=[wiki("永乐大典", checked=False)],
       notes="仅年精度；永乐元年至六年(1403-1408)修成，正本毁于明末，副本散佚。"),

    ev(id="EVT-0265", name="王阳明龙场悟道", period="明", category="文化", score=1,
       contested=True, rationale="心学奠基，“知行合一”“致良知”影响东亚思想",
       historical_arc={
           "immediate": "1508年王阳明谪居贵州龙场，悟“圣人之道，吾性自足”，心学发端。",
           "assessment": "当年：思想突破；共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1508-1529", "events": "知行合一、致良知说提出，弟子日众", "impact": "心学成为与理学并峙的主流。"},
               {"horizon": "中期", "years": "16世纪", "events": "泰州学派、李贽等衍生", "impact": "思想解放与个性张扬思潮出现。"},
               {"horizon": "远期", "years": "17-19世纪", "events": "传入日本朝鲜，影响明治维新前思想界", "impact": "东亚思想圈共同资源（长时段背景）。"}
           ],
           "causal_status": "思想流变链（共识较强）"
       },
       orig="正德三年，王阳明谪龙场悟道", prec="year", s=(1508, None, None), cal="gregorian",
       sources=[wiki("王阳明", checked=False), book("王阳明全集", "年谱")],
       notes="仅年精度；正德三年(1508)龙场悟道。"),

    ev(id="EVT-0266", name="一条鞭法推行", period="明", category="改革", score=1,
       contested=True, rationale="赋役制度重大改革，税基由人丁转向田亩资产",
       historical_arc={
           "immediate": "1581年张居正主持在全国推行一条鞭法，赋役合并折银征收。",
           "assessment": "当年：财政制度改革；执行效果与影响存争议。",
           "chains": [
               {"horizon": "短期", "years": "1581-1587", "events": "清丈田亩、赋役折银", "impact": "国家财政收入短期显著增加。"},
               {"horizon": "中期", "years": "16-18世纪", "events": "清代摊丁入亩承其绪", "impact": "人头税逐步退出（摊丁入亩另有独立条目）。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；明清财政变迁另有脉络", "impact": "脉络止于税制转型本身。"}
           ],
           "causal_status": "财政制度链；效果存争议"
       },
       orig="万历九年，一条鞭法全国推行", prec="year", s=(1581, None, None), cal="gregorian",
       sources=[wiki("一条鞭法", checked=False), book("明史", "卷二百二十二·张居正传")],
       notes="仅年精度；嘉靖年间局部试行，万历九年(1581)全国推行。"),

    ev(id="EVT-0267", name="利玛窦来华", period="明", category="外交", score=1,
       contested=True, rationale="西学东传开端，中西文明首次深度接触",
       historical_arc={
           "immediate": "1583年利玛窦抵达肇庆，居中国二十余年，与徐光启合译《几何原本》。",
           "assessment": "当年：文化交流开启；其长期后果评价多元。",
           "chains": [
               {"horizon": "短期", "years": "1583-1610", "events": "地图、历法、几何、天主教传入", "impact": "中国士大夫首次系统接触西方学术。"},
               {"horizon": "中期", "years": "1610-1644", "events": "汤若望等续之，崇祯历局改历", "impact": "西方历法进入钦天监。"},
               {"horizon": "远期", "years": "17-19世纪", "events": "礼仪之争、禁教、鸦片战争后再开", "impact": "中西接触一波三折（相关事件另有独立条目）。"}
           ],
           "causal_status": "文明接触链；评价多元"
       },
       orig="万历十一年，利玛窦抵达肇庆", prec="year", s=(1583, None, None), cal="gregorian",
       sources=[wiki("利玛窦", checked=False)],
       notes="仅年精度；1583年入华，1610年卒于北京。"),

    ev(id="EVT-0268", name="《本草纲目》刊行", period="明", category="科技", score=1,
       rationale="中国古代药物学集大成，收录药物1892种",
       orig="万历二十四年，《本草纲目》金陵刊行", prec="year", s=(1596, None, None), cal="gregorian",
       sources=[wiki("本草纲目", checked=False)],
       notes="仅年精度；1578年成书，1596年金陵首刊。"),

    ev(id="EVT-0269", name="《天工开物》刊行", period="明", category="科技", score=1,
       rationale="中国古代工艺技术百科，17世纪世界农业手工业技术巨著",
       orig="崇祯十年，《天工开物》刊行", prec="year", s=(1637, None, None), cal="gregorian",
       sources=[wiki("天工开物", checked=False)],
       notes="仅年精度；崇祯十年(1637)刊于福州。"),

    ev(id="EVT-0270", name="《农政全书》刊行", period="明", category="科技", score=1,
       rationale="徐光启集大成的农学著作，兼采中西，涉及水利荒政",
       orig="崇祯十二年，《农政全书》刊行", prec="year", s=(1639, None, None), cal="gregorian",
       sources=[wiki("农政全书", checked=False)],
       notes="仅年精度；徐光启1633年卒，1639年由陈子龙整理刊行。"),

    ev(id="EVT-0271", name="黄宗羲《明夷待访录》", period="清", category="文化", score=1,
       contested=True, rationale="批判君主专制的早期启蒙思想，近代民主思想先声",
       orig="康熙二年，黄宗羲成《明夷待访录》", prec="year", s=(1663, None, None), cal="gregorian",
       sources=[wiki("明夷待访录", checked=False)],
       notes="仅年精度；成书于1663年（康熙二年）。"),

    ev(id="EVT-0272", name="摊丁入亩推行", period="清", category="改革", score=1,
       contested=True, rationale="延续一条鞭法，取消人头税，赋税彻底并入田亩",
       historical_arc={
           "immediate": "1712年康熙“滋生人丁永不加赋”，1723年雍正推行摊丁入亩全面落地。",
           "assessment": "当年：税制改革；减轻无地农民负担，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1712-1740", "events": "各省陆续摊丁，人口隐匿减少", "impact": "户籍统计人口激增（1741年破亿）。"},
               {"horizon": "中期", "years": "18世纪", "events": "人头税事实废除，人口压力上升", "impact": "人均耕地减少，流民问题渐显。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；人口与社会变迁另有脉络", "impact": "脉络止于税制转型本身。"}
           ],
           "causal_status": "财政制度链（共识较强）"
       },
       orig="雍正元年，摊丁入亩推行", prec="year", s=(1723, None, None), cal="gregorian",
       sources=[wiki("摊丁入亩", checked=False), book("清史稿", "卷一百二十·食货志")],
       notes="仅年精度；1712年康熙诏永不加赋，1723年雍正全面推行，各省完成时间不一。"),

    ev(id="EVT-0273", name="《康熙字典》成书", period="清", category="文化", score=1,
       rationale="收字47035个，清代官方辞书标准，影响东亚汉字圈",
       orig="康熙五十五年，《康熙字典》成书", prec="year", s=(1716, None, None), cal="gregorian",
       sources=[wiki("康熙字典", checked=False)],
       notes="仅年精度；1710年奉敕编纂，1716年成书刊行。"),

    # ---- Batch B (2026-11-26): 先秦至隋唐骨架 ----
    ev(id="EVT-0274", name="都江堰建成", period="战国", category="科技", score=2,
       rationale="李冰父子主持修建，无坝引水，成都平原成为天府之国，沿用两千余年",
       historical_arc={
           "immediate": "前256年前后秦蜀郡太守李冰主持修建都江堰，分洪灌溉、无坝引水。",
           "assessment": "当年：大型水利工程；水利奇迹，共识较强。",
           "chains": [
               {"horizon": "短期", "years": "前256-前221", "events": "成都平原水患消除、农业大兴", "impact": "秦国获得稳固粮仓，支撑统一战争。"},
               {"horizon": "中期", "years": "秦-汉", "events": "蜀地成为天府之国，历朝维护", "impact": "成都平原成为中国西部最稳定农业区。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；水利史另有脉络", "impact": "脉络止于都江堰自身功能。"}
           ],
           "causal_status": "水利工程链（共识较强）"
       },
       orig="秦昭襄王末年，李冰建都江堰", prec="year", s=(-255, None, None), cal="gregorian", date_kind="approx",
       sources=[wiki("都江堰", checked=False), book("史记", "卷二十九·河渠书")],
       notes="近似日期：建成年代有前256年前后诸说；不进入严格干支统计。"),

    ev(id="EVT-0275", name="郑国渠开凿", period="战国", category="科技", score=2,
       rationale="关中大型灌溉工程，疲秦之计反成强秦之基",
       orig="秦始皇元年，郑国渠开凿", prec="year", s=(-245, None, None), cal="gregorian",
       sources=[wiki("郑国渠", checked=False), book("史记", "卷二十九·河渠书")],
       notes="仅年精度；前246年（秦王政元年）动工，前236年建成，取动工年记年。去重合并(2026-06-16)：已并入原EVT-0388“秦开郑国渠”（同一事件），保留本ID。"),

    ev(id="EVT-0276", name="灵渠开凿", period="秦", category="科技", score=1,
       rationale="沟通湘江漓江，联通长江珠江水系，中国最古老运河之一",
       orig="秦始皇三十三年，灵渠开凿", prec="year", s=(-213, None, None), cal="gregorian",
       sources=[wiki("灵渠", checked=False)],
       notes="仅年精度；前214年秦征百越时开凿。"),

    ev(id="EVT-0277", name="秦修驰道", period="秦", category="社会", score=1,
       rationale="统一车轨、修驰道，古代全国交通网开端",
       orig="秦始皇二十七年，治驰道", prec="year", s=(-219, None, None), cal="gregorian",
       sources=[book("史记", "卷六·秦始皇本纪"), wiki("驰道", checked=False)],
       notes="前220年（秦始皇二十七年）令治驰道，年干支辛巳。《史记·秦始皇本纪》二十七年：“治驰道。”车同轨在二十六年（前221年）统一后推行，分属两年。原数据误记为前221年（庚辰），已按史料改正为前220年（辛巳）。"),

    ev(id="EVT-0278", name="百家争鸣", period="春秋战国", category="文化", score=1,
       contested=True, rationale="儒道墨法等诸子百家并起，中国思想史第一次高峰",
       date_kind="approx",
       historical_arc={
           "immediate": "春秋战国时期儒、道、墨、法、名、阴阳等学派并起，相互辩难。",
           "assessment": "当年：思想繁荣；年代笼统，以约数记年，不入严格统计。",
           "chains": [
               {"horizon": "短期", "years": "前221-前134", "events": "秦焚书、汉初黄老，武帝独尊儒术", "impact": "百家并立转为儒术独尊（相关事件另有独立条目）。"},
               {"horizon": "中期", "years": "前134-1100", "events": "经学、玄学、佛学先后兴起并相互吸收", "impact": "诸子思想反复被重新阐释。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；思想史另有脉络", "impact": "脉络止于百家并立本身。"}
           ],
           "causal_status": "思想繁荣链；起始年代笼统"
       },
       orig="约前四世纪至前三世纪，诸子百家并起", prec="year", s=(-300, None, None), cal="gregorian",
       sources=[wiki("百家争鸣", checked=False)],
       notes="近似日期：约数记年（约前四至前三世纪），不代表确切发生时点；不进入严格干支统计。"),

    ev(id="EVT-0279", name="《九章算术》成书", period="西汉", category="科技", score=1,
       contested=True, rationale="中国古代数学体系奠基，领先世界数百年",
       orig="约西汉时期，《九章算术》成书", prec="year", s=(-50, None, None), cal="gregorian", date_kind="approx",
       sources=[wiki("九章算术", checked=False)],
       notes="近似日期：成书年代有前1世纪至1世纪诸说，取约数；东汉经刘徽、祖冲之等注。不进入严格干支统计。"),

    ev(id="EVT-0280", name="《汉书》成书", period="东汉", category="文化", score=1,
       rationale="中国第一部纪传体断代史，与《史记》并称",
       orig="建初年间，《汉书》基本成书（成书年不确定）", prec="year", s=(82, None, None), cal="gregorian", dispute_date=True,
       date_kind="approx",
       sources=[wiki("汉书", checked=False), book("汉书", "卷一百·叙传")],
       notes="纠误：成书年代不确定（约建初七年82年前后之说；又有延至班固卒后、八表与天文志由班昭等续成之说），此前却标 exact 进入确定年份统计。今标记日期争议、改 date_kind=approx，排除出已核验统计。"),

    ev(id="EVT-0281", name="贞观之治", period="唐", category="政治", score=2,
       contested=True, rationale="唐太宗在位，政治清明、经济复苏、文化开放，古代治世典范",
       historical_arc={
           "immediate": "626年李世民即位（玄武门之变后），改元贞观，任用魏征等纳谏，轻徭薄赋。",
           "assessment": "当年：善政开始；共识较强，但亦有史料记载贞观晚年变化。",
           "chains": [
               {"horizon": "短期", "years": "626-649", "events": "均田制、府兵制、三省六部完善，击败东突厥", "impact": "国力强盛，出现“天可汗”秩序（唐灭东突厥另有独立条目）。"},
               {"horizon": "中期", "years": "649-712", "events": "高宗、武后延续并扩张", "impact": "制度惯性支撑初唐持续强盛。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；盛衰转折另有脉络", "impact": "脉络止于贞观制度本身。"}
           ],
           "causal_status": "善政链（共识较强）"
       },
       orig="贞观元年至二十三年，唐太宗在位", prec="range", s=(627, None, None), e=(649, None, None), cal="gregorian",
       sources=[wiki("贞观之治", checked=False), book("旧唐书", "卷三·太宗本纪")],
       notes="仅年精度区间；即位于626年，贞观年号627-649。"),

    ev(id="EVT-0282", name="开元盛世", period="唐", category="政治", score=2,
       contested=True, rationale="唐玄宗前期，经济文化达到唐代顶峰，安史之乱前的高峰",
       historical_arc={
           "immediate": "713年李隆基改元开元，励精图治、任用姚崇宋璟，政治清明。",
           "assessment": "当年：盛世开端；共识较强，但亦有研究指出盛世表象下的隐患。",
           "chains": [
               {"horizon": "短期", "years": "713-741", "events": "经济繁荣、户口增长、文化鼎盛", "impact": "唐朝国力达到顶峰。"},
               {"horizon": "中期", "years": "741-755", "events": "玄宗怠政、府兵制瓦解、节度使坐大", "impact": "隐患累积（安史之乱另有独立条目）。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；盛衰转折另有脉络", "impact": "脉络止于开元天宝之交。"}
           ],
           "causal_status": "盛世—转折链（共识较强）"
       },
       orig="开元元年至二十九年，唐玄宗在位前期", prec="range", s=(713, None, None), e=(741, None, None), cal="gregorian",
       sources=[wiki("开元盛世", checked=False), book("旧唐书", "卷八·玄宗本纪")],
       notes="仅年精度区间；开元年号713-741。"),

    ev(id="EVT-0283", name="《资治通鉴》成书", period="北宋", category="文化", score=1,
       rationale="中国第一部编年体通史巨著，司马光十九年心血",
       orig="元丰七年，《资治通鉴》成书", prec="year", s=(1084, None, None), cal="gregorian",
       sources=[wiki("资治通鉴", checked=False), book("资治通鉴", "卷末·进书表")],
       notes="仅年精度；1065年奉诏编纂，1084年成书进呈，记前403-959年事。"),

    ev(id="EVT-0284", name="禅宗六祖惠能得法", period="唐", category="文化", score=1,
       contested=True, rationale="禅宗中国化关键，惠能《坛经》为唯一汉人佛经",
       orig="上元元年，惠能于曹溪传法", prec="year", s=(674, None, None), cal="gregorian", date_kind="approx",
       sources=[wiki("禅宗", checked=False), book("六祖坛经", "行由品")],
       notes="近似日期：惠能生卒638-713，得法于671年，此记其曹溪传法时期，起始年有诸说；不进入严格干支统计。"),

    ev(id="EVT-0285", name="玄武门之变前夜·李世民即位", period="唐", category="政治", score=0,
       contested=True, rationale="由政变而非常规禅让即位，方式存争议，但开启贞观之治",
       historical_arc={
           "immediate": "626年玄武门之变后李渊退位，李世民即位，改元贞观。",
           "assessment": "当年：政变夺嫡；方式有争议，但即位后善政共识较强。",
           "chains": [
               {"horizon": "短期", "years": "626-649", "events": "开启贞观之治", "impact": "纳谏、均田、府兵，国力强盛（贞观之治另有独立条目）。"},
               {"horizon": "中期", "years": "626-680", "events": "政变即位确立的嫡庶之争先例，影响后世皇位继承", "impact": "后世的皇储之争持续反复（高宗、武周另有脉络）。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；贞观善政另有脉络", "impact": "脉络止于即位方式本身。"}
           ],
           "causal_status": "即位方式链；方式存争议"
       },
       orig="武德九年八月，李渊退位，李世民即位", prec="year", s=(626, None, None), cal="gregorian",
       sources=[wiki("唐太宗", checked=False), book("旧唐书", "卷二·太宗本纪")],
       notes="仅年精度；626年玄武门之变后即位，同年李渊禅位。"),

    # ---- Batch C (2026-11-26): 帝系即位/驾崩骨架 ----
    ev(id="EVT-0286", name="汉高祖驾崩(惠帝即位)", period="西汉", category="政治", score=0,
       contested=True, rationale="开国皇帝去世，惠帝懦弱、吕后临朝，汉初政局暗流",
       historical_arc={
           "immediate": "前195年刘邦崩，刘盈即位，吕后开始干政。",
           "assessment": "当年：政权交接；共识较强。",
           "chains": [
               {"horizon": "短期", "years": "前195-前180", "events": "吕后鸩杀赵王、残戚夫人，诸吕封王", "impact": "刘氏宗室受抑，宫廷惨变（相关事件另有独立条目）。"},
               {"horizon": "中期", "years": "前180", "events": "诸吕之乱平定，文帝即位", "impact": "汉室复稳（汉文帝即位另有独立条目）。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；文景之治另有脉络", "impact": "脉络止于汉初权力过渡。"}
           ],
           "causal_status": "权力过渡链（共识较强）"
       },
       orig="前195年四月，高祖崩，惠帝即位", prec="year", s=(-194, None, None), cal="gregorian",
       sources=[book("汉书", "卷一·高帝纪"), wiki("汉惠帝", checked=False)],
       notes="仅年精度；高祖崩于前195年，刘盈即位。丙午年。"),

    ev(id="EVT-0287", name="隋炀帝即位", period="隋", category="政治", score=-1,
       contested=True, rationale="杀父疑案即位，随即大兴土木、三征高丽，隋朝二世而亡",
       historical_arc={
           "immediate": "604年隋文帝崩，杨广即位，改元大业。",
           "assessment": "当年：即位存杀父疑案；开启暴政链，评价总体负面。",
           "chains": [
               {"horizon": "短期", "years": "605-611", "events": "营建东都、开大运河、三征高丽", "impact": "民力耗尽，民变四起（运河、隋末民变另有独立条目）。"},
               {"horizon": "中期", "years": "611-618", "events": "全国民变，炀帝江都遇弑", "impact": "隋亡（隋朝建立另有脉络）。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；唐承隋制另有脉络", "impact": "脉络止于隋朝二世而亡。"}
           ],
           "causal_status": "暴政—速亡链（共识较强）"
       },
       orig="仁寿四年，文帝崩，杨广即位", prec="year", s=(604, None, None), cal="gregorian", dispute_fact=True,
       sources=[book("隋书", "卷三·炀帝纪"), wiki("隋炀帝", checked=False)],
       notes="仅年精度；604年即位，杀父之说存疑。"),

    ev(id="EVT-0288", name="汉武帝驾崩(昭帝即位)", period="西汉", category="政治", score=0,
       contested=True, rationale="武帝晚年轮台罪己后崩，幼主昭帝即位，霍光辅政",
       historical_arc={
           "immediate": "前87年武帝崩，8岁的刘弗陵即位，霍光受遗诏辅政。",
           "assessment": "当年：幼主即位；共识较强。",
           "chains": [
               {"horizon": "短期", "years": "前87-前74", "events": "霍光秉政，与民休息，轻徭薄赋", "impact": "国力从武帝晚年虚耗中恢复（盐铁会议另有独立条目）。"},
               {"horizon": "中期", "years": "前74-前49", "events": "昭宣中兴延续", "impact": "西汉国力达到鼎盛（汉宣帝即位另有独立条目）。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；西汉中后期另有脉络", "impact": "脉络止于昭宣中兴。"}
           ],
           "causal_status": "恢复治理链（共识较强）"
       },
       orig="后元二年，武帝崩，昭帝即位", prec="year", s=(-86, None, None), cal="gregorian",
       sources=[book("汉书", "卷六·武帝纪"), wiki("汉昭帝", checked=False)],
       notes="仅年精度；武帝崩于前87年二月，昭帝即位时8岁。"),

    ev(id="EVT-0289", name="崇祯帝即位", period="明", category="政治", score=0,
       contested=True, rationale="诛魏忠贤、勤于政事，但刚愎多疑、举措失当，终致甲申之变",
       historical_arc={
           "immediate": "1627年熹宗崩，崇祯即位，旋即清除魏忠贤阉党。",
           "assessment": "当年：新君即位；共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1627-1640", "events": "诛阉党、勤政，但用人疑忌，党争不止", "impact": "中枢内耗，财政与军事困局难解。"},
               {"horizon": "中期", "years": "1637-1644", "events": "天下大旱、流民四起、后金压境", "impact": "内忧外患交困（崇祯大旱、萨尔浒另有独立条目）。"},
               {"horizon": "远期", "years": "1644", "events": "李自成入京，崇祯自缢", "impact": "明亡（崇祯自缢另有独立条目）。"}
           ],
           "causal_status": "危机交困链（共识较强）"
       },
       orig="天启七年，熹宗崩，朱由检即位", prec="year", s=(1627, None, None), cal="gregorian",
       sources=[book("明史", "卷二十四·庄烈帝纪"), wiki("崇祯帝", checked=False)],
       notes="仅年精度；1627年即位，改元崇祯。"),

    ev(id="EVT-0290", name="康熙帝即位", period="清", category="政治", score=1,
       contested=True, rationale="8岁即位，在位61年，开创康乾盛世，实际亲政于1667年",
       historical_arc={
           "immediate": "1661年顺治崩，8岁的玄烨即位，四大臣辅政。",
           "assessment": "当年：幼主即位；长期治世共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1661-1681", "events": "亲政、擒鳌拜、平三藩", "impact": "皇权巩固（康熙亲政、三藩之乱另有独立条目）。"},
               {"horizon": "中期", "years": "1683-1722", "events": "收台湾、尼布楚条约、统一蒙古", "impact": "疆域奠定，国势上升（相关事件各有独立条目）。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；盛世与隐患另有脉络", "impact": "脉络止于康熙朝本身。"}
           ],
           "causal_status": "治世开端链（共识较强）"
       },
       orig="顺治十八年，世祖崩，圣祖即位", prec="year", s=(1661, None, None), cal="gregorian",
       sources=[book("清史稿", "卷六·圣祖本纪"), wiki("康熙帝", checked=False)],
       notes="仅年精度；1661年即位，8岁；1667年亲政。"),

    ev(id="EVT-0291", name="雍正帝即位", period="清", category="政治", score=1,
       contested=True, rationale="即位之谜存争议，但改革财政吏治、设军机处，承前启后",
       historical_arc={
           "immediate": "1722年康熙崩，胤禛即位；即位方式有争议。",
           "assessment": "当年：即位存疑案；改革共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1722-1735", "events": "整顿吏治、设军机处、密折制度、摊丁入亩", "impact": "皇权空前集中，财政改善（摊丁入亩另有独立条目）。"},
               {"horizon": "中期", "years": "1735以后", "events": "乾隆承其制度基础", "impact": "康乾盛世得以延续（乾隆即位另有独立条目）。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；盛世与隐患另有脉络", "impact": "脉络止于雍正改革本身。"}
           ],
           "causal_status": "集权改革链；即位存争议"
       },
       orig="康熙六十一年十一月十三日，圣祖崩，世宗奉遗诏即皇帝位(继统)；十一月二十日行登极大典", prec="day", s=(1722, 12, 20), cal="gregorian", dispute_fact=True,
       sources=[book("清史稿", "卷九·世宗本纪"), wiki("雍正帝", checked=False)],
       notes="区分两时点：①继统/即位——康熙六十一年十一月十三日(1722-12-20)圣祖崩，世宗奉遗诏即皇帝位，本条取此日为即位时点；②正式登极大典——十一月二十日(1722-12-27)御太和殿颁诏，翌年改元雍正。三口径(公历/史载古历/立春)此日均为壬寅(农历十一月、立春前之十二月尚未至)。‘得位合法性’属争议(dispute_fact)，与即位日期无关。"),

    ev(id="EVT-0292", name="乾隆帝即位", period="清", category="政治", score=1,
       contested=True, rationale="在位60年，十全武功与文字狱并存，晚期吏治腐败",
       historical_arc={
           "immediate": "1735年雍正崩，弘历即位，初期宽政。",
           "assessment": "当年：新君即位；功过并存。",
           "chains": [
               {"horizon": "短期", "years": "1735-1759", "events": "宽政、十全武功、平准噶尔", "impact": "疆域达到极盛（平定准噶尔另有独立条目）。"},
               {"horizon": "中期", "years": "1759-1795", "events": "文字狱、闭关、和珅专权", "impact": "盛世表象下矛盾累积。"},
               {"horizon": "远期", "years": "1799以后", "events": "嘉庆亲政，由盛转衰", "impact": "乾隆晚年成为转折前夜（乾隆去世另有独立条目）。"}
           ],
           "causal_status": "盛极而衰链；功过并存"
       },
       orig="雍正十三年九月初三，世宗崩，高宗即位", prec="day", s=(1735, 10, 18), cal="gregorian",
       sources=[book("清史稿", "卷十·高宗本纪"), wiki("乾隆帝", checked=False)],
       notes="据《清史稿·高宗本纪》九月初三(1735-10-18)即位；1796年禅位、1799年崩。"),

    ev(id="EVT-0293", name="光绪帝即位", period="清", category="政治", score=0,
       contested=True, rationale="同治崩后幼主即位，慈禧再度垂帘，清廷失去改革窗口",
       historical_arc={
           "immediate": "1875年初同治崩，4岁的载湉即位，慈禧继续垂帘听政。",
           "assessment": "当年：幼主即位；共识较强。",
           "chains": [
               {"horizon": "短期", "years": "1875-1889", "events": "慈禧垂帘，洋务运动推进", "impact": "皇权虚置，改革由太后主导（洋务运动另有独立条目）。"},
               {"horizon": "中期", "years": "1889-1898", "events": "光绪亲政、戊戌变法、政变", "impact": "改革尝试受挫（戊戌变法另有独立条目）。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；清末政局另有脉络", "impact": "脉络止于幼主即位—垂帘体制。"}
           ],
           "causal_status": "权力真空链（共识较强）"
       },
       orig="同治十三年十二月初五，穆宗崩，德宗即位(继统)；光绪元年正月二十日行登极大典", prec="day", s=(1875, 1, 12), cal="gregorian",
       sources=[book("清史稿", "卷二十三·德宗本纪"), wiki("光绪帝", checked=False)],
       notes="区分两时点：①继统——同治十三年十二月初五(1875-01-12)穆宗崩，4岁载湉入嗣即皇帝位，本条取此日；②正式登极大典——光绪元年正月二十日(1875-02-25)。三口径显著相异：公历年1875(乙亥)、史载古历年农历仍甲戌(1874，春节前)、立春年(1875-01-12在立春前)亦甲戌——是‘三种年口径分离’的典型例证，统计默认取公历乙亥，另两口见 ganzhi.year_lunar/year_lichun。"),

    # ---- Batch D (2026-11-26): 灾害纵深（汉唐） ----
    ev(id="EVT-0294", name="东汉末年大饥荒", period="东汉", category="灾害", score=-2,
       contested=True, rationale="董卓之乱后长安沦为荒土，民相食，社会彻底失序",
       historical_arc={
           "immediate": "194年董卓死后长安大乱，关中百姓大面积饥饿，民相食。",
           "assessment": "当年：特大灾荒；共识较强。",
           "chains": [
               {"horizon": "短期", "years": "194-195", "events": "长安百姓逃亡，关中空虚", "impact": "中央政权失去基层支撑。"},
               {"horizon": "中期", "years": "195-220", "events": "关中流民涌入关东，割据混战", "impact": "割据势力获取兵源与粮草。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；三国之乱另有脉络", "impact": "脉络止于东汉末年社会崩溃。"}
           ],
           "causal_status": "灾荒—政变链（共识较强）"
       },
       orig="兴平元年，关中大饥，民相食", prec="year", s=(194, None, None), cal="gregorian",
       sources=[book("后汉书", "卷九·献帝纪"), wiki("董卓之乱", checked=False)],
       notes="仅年精度；兴平元年(194)关中大饥、民相食（《后汉书·献帝纪》：兴平元年秋七月，三辅大旱，是岁谷一斛五十万，人相食）。"),

    ev(id="EVT-0295", name="官渡前大旱饥荒", period="东汉", category="灾害", score=-2,
       contested=True, rationale="200年关中大旱，饥饿叠加战乱，酿成社会动荡",
       historical_arc={
           "immediate": "200年关中大旱，饥民四散，正值曹操与袁绍决战前夕。",
           "assessment": "当年：旱灾饥荒；共识较强。",
           "chains": [
               {"horizon": "短期", "years": "200-201", "events": "官渡之战、关中流民", "impact": "战事与饥荒叠加。"},
               {"horizon": "中期", "years": "201-220", "events": "三国分裂，农业恢复缓慢", "impact": "北方社会长期失血。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；三国史另有脉络", "impact": "脉络止于官渡前后社会动荡。"}
           ],
           "causal_status": "灾荒—战乱链（共识较强）"
       },
       orig="建安五年，关中大旱", prec="year", s=(200, None, None), cal="gregorian",
       sources=[book("后汉书", "卷九·献帝纪"), wiki("官渡之战", checked=False)],
       notes="仅年精度；200年关中大旱，与官渡之战同年。"),

    ev(id="EVT-0296", name="隋末饥荒", period="隋", category="灾害", score=-2,
       contested=True, rationale="大运河、三征高丽耗尽民力，饥荒与民变相叠加",
       historical_arc={
           "immediate": "616-618年间隋末连年旱灾饥荒，民变四起。",
           "assessment": "当年：特大灾荒；共识较强。",
           "chains": [
               {"horizon": "短期", "years": "616-618", "events": "瓦岗、李密等民变兴起", "impact": "隋朝统治崩溃（隋炀帝即位另有独立条目）。"},
               {"horizon": "中期", "years": "618-626", "events": "唐初休养生息", "impact": "贞观之治前人口恢复缓慢（贞观之治另有独立条目）。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；隋唐之治另有脉络", "impact": "脉络止于隋末社会崩溃。"}
           ],
           "causal_status": "灾荒—王朝更迭链（共识较强）"
       },
       orig="大业末年，关中大饥，民变四起", prec="range", s=(616, None, None), e=(618, None, None), cal="gregorian",
       sources=[wiki("隋末民变", checked=False)],
       notes="仅年精度区间；隋末饥荒与民变起于616年后，贯穿隋亡之年。"),

    ev(id="EVT-0297", name="兴元贞元旱蝗(关中大饥)", period="唐", category="灾害", score=-2,
       contested=True, rationale="唐德宗兴元、贞元之交关中旱蝗相继，饥馑严重，与泾原兵变后的残破局面叠加",
       historical_arc={
           "immediate": "784年（兴元元年）关中旱蝗，785年（贞元元年）饥馑持续，史载大饥。",
           "assessment": "当年：特大灾荒；基本灾情共识较强，具体记述待逐条核对原文。",
           "chains": [
               {"horizon": "短期", "years": "783-785", "events": "泾原兵变后长安残破，旱蝗叠加", "impact": "关中饥馑，人口流徙（泾原兵变另有独立条目）。"},
               {"horizon": "中期", "years": "780-805", "events": "德宗前期行两税法、后期聚敛进奉", "impact": "财政渐复而税负沉重（两税法另有独立条目）。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；唐中晚期另有脉络", "impact": "脉络止于德宗朝灾荒—恢复期。"}
           ],
           "causal_status": "灾荒—恢复链（灾情年代基本共识）"
       },
       orig="兴元元年、贞元元年，关中大旱蝗", prec="range", s=(784, None, None), e=(785, None, None), cal="gregorian",
       sources=[book("旧唐书", "卷十三·德宗本纪上"), book("资治通鉴", "卷二三一至二三三"), wiki("唐德宗", checked=False)],
       notes="年号锚点：兴元元年(784)、贞元元年(785)。本条为修订记录：原条误标“代宗建中”（建中为德宗年号，780-783；代宗崩于779），并混入无关事件，现按德宗朝旱蝗重写；具体灾情原文（旧唐书·德宗纪/通鉴）待逐条核对后可升精度。"),

    ev(id="EVT-0298", name="开元蝗灾", period="唐", category="灾害", score=-1,
       contested=True, rationale="盛世之初的大蝗灾，关东受灾严重，影响农业",
       historical_arc={
           "immediate": "728年开元十六年，关东大蝗，农业受损。",
           "assessment": "当年：中度灾荒；共识较强。",
           "chains": [
               {"horizon": "短期", "years": "728-729", "events": "蝗灾后大旱，关东歉收", "impact": "盛世开局出现粮荒。"},
               {"horizon": "中期", "years": "729-741", "events": "调仓平准，灾荒逐渐平息", "impact": "开元盛世继续。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；开元盛世另有脉络", "impact": "脉络止于开元灾荒本身。"}
           ],
           "causal_status": "灾荒—救灾链（共识较强）"
       },
       orig="开元十六年，关东大蝗", prec="year", s=(728, None, None), cal="gregorian",
       sources=[wiki("开元盛世", checked=False)],
       notes="仅年精度；728年开元十六年关东大蝗，与大旱相叠。"),

    ev(id="EVT-0299", name="贞观关中大饥", period="唐", category="灾害", score=-1,
       contested=True, rationale="贞观初年关中大饥，太宗发仓赈济，彰显恤民",
       historical_arc={
           "immediate": "628年贞观二年，关中大饥，民饿。",
           "assessment": "当年：中度灾荒；共识较强。",
           "chains": [
               {"horizon": "短期", "years": "628-629", "events": "太宗发仓赈济，树仓以藏", "impact": "社会稳定（贞观之治另有独立条目）。"},
               {"horizon": "中期", "years": "629-649", "events": "人口恢复，国力强盛", "impact": "贞观之治持续（贞观之治另有独立条目）。"},
               {"horizon": "远期", "years": "不延伸", "events": "停止延伸；贞观之治另有脉络", "impact": "脉络止于贞观初年灾荒。"}
           ],
           "causal_status": "灾荒—恤民链（共识较强）"
       },
       orig="贞观二年，关中大饥", prec="year", s=(628, None, None), cal="gregorian",
       sources=[wiki("贞观之治", checked=False), book("旧唐书", "卷三·太宗本纪")],
       notes="仅年精度；贞观二年(628)关中大饥。"),

    ev(id="EVT-0300", name="中平蝗灾", period="东汉", category="灾害", score=-1,
       contested=True, rationale="中平二年蝗灾；黄巾起义(184)之后社会动荡因蝗旱进一步加剧",
       historical_arc={
           "immediate": "185年中平二年，各地大蝗，农民困苦。",
           "assessment": "当年：中度灾荒；共识较强。注意因果方向：蝗灾在黄巾起义之后，属加剧因素而非起因。",
           "chains": [
               {"horizon": "短期", "years": "185-187", "events": "蝗旱叠加，黄巾余部复起，州郡疲敝", "impact": "东汉基层控制力持续瓦解。"},
               {"horizon": "中期", "years": "188-189", "events": "州牧制推行、灵帝崩，宦官外戚相争", "impact": "中枢失控（相关事件另有独立条目）。"},
               {"horizon": "远期", "years": "189以后", "events": "董卓入京，天下大乱", "impact": "东汉名存实亡（董卓之乱另有独立条目）。"}
           ],
           "causal_status": "灾荒—加剧链（共识较强）"
       },
       orig="中平二年，蝗灾", prec="year", s=(185, None, None), cal="gregorian",
       sources=[book("后汉书", "卷八·灵帝纪"), wiki("黄巾之乱", checked=False)],
       notes="仅年精度；185年中平二年大蝗。本条已修订：原脉络将其误作184年黄巾起义的“背景”（时序倒置），现按“起义后加剧动荡”重写。"),
]


# ---- v0.7.0 近现代批量核验补记 ----
# 规则（v0.7.0）：直接且明确的权威原始记录（官方档案、国际组织成员登记、
# 政府公报、抗震纪念碑文等）可单独确证日期，不再机械要求两条来源；
# 但每条均已实际抓取原文逐字核对。只改本表，不改各事件主体定义。
NEAR_MODERN_VERIFIED = {
    # 《中华人民共和国大事记（1949年10月—2019年9月）》原文直读（2026-11-28）
    "EVT-0053": {
        "grade": "A",
        "checks": ["《中华人民共和国大事记》一九四九年“10月1日　中华人民共和国中央人民政府成立”原文直读核对(2026-11-28)"],
    },
    # 香港政府档案处历史图录（2026-11-28 直读）
    "EVT-0134": {
        "sources": [{
            "work": "香港政府档案处·历史图录「过渡与回归」", "chapter": "香港回归祖国",
            "url": "https://www.grs.gov.hk/ws/hip/sc/return.html",
            "role": "authority", "verified": True,
            "note": "“中华人民共和国香港特别行政区于1997年7月1日正式成立，特区政府宣誓就职仪式于该日凌晨在香港会议展览中心举行”原文直接核对(2026-11-28)",
        }],
        "grade": "A",
        "checks": ["香港政府档案处“于1997年7月1日正式成立”原文直读，与1997年7月1日零时交接自洽(2026-11-28)"],
        "note": "v0.7.0 核验：香港政府档案处官方图录明载1997年7月1日成立，日期确认。",
    },
    # 世界贸易组织入世档案（2026-11-28 直读）
    "EVT-0136": {
        "sources": [{
            "work": "WTO Accessions: China（世界贸易组织中国入世档案）",
            "url": "https://www.wto.org/English/thewto_e/acc_e/a1_chine_e.htm",
            "role": "authority", "verified": True,
            "note": "“China became the 143rd WTO Member on 11 December 2001”；档案时间线“VIII. Date of Membership 11/12/2001 143rd Member”经官方页面直接核对(2026-11-28)",
        }],
        "grade": "A",
        "checks": [
            "WTO官方入世档案“China became the 143rd WTO Member on 11 December 2001”原文直读(2026-11-28)",
            "区分节点：2001-11-10 多哈部长会议批准入世（WT/L/432），2001-12-11 生效成为第143个成员；本条取成员生效日",
        ],
        "note": "v0.7.0 核验：WTO成员登记记录确证2001年12月11日；另注明11月10日批准日，两节点不混。",
    },
    # 吉林省地震局·纪念唐山大地震专题（2026-11-28 直读）
    "EVT-0216": {
        "sources": [{
            "work": "吉林省地震局·纪念唐山大地震专题", "chapter": "唐山大地震",
            "url": "https://dzj.jl.gov.cn/ztzl/tsdzjnzt/tsddz/",
            "role": "authority", "verified": True,
            "note": "“北京时间1976年7月28日03时42分53.8秒，中国河北省唐山、丰南一带发生了强度里氏7.8级地震”；并附唐山市人民政府抗震纪念碑碑文“一九七六年七月二十八日凌晨三时四十二分发生强烈地震”直接核对(2026-11-28)",
        }],
        "grade": "A",
        "checks": ["吉林省地震局专题页与唐山市人民政府碑文互证：1976-07-28 03:42:53.8，7.8级(2026-11-28)"],
        "note": "v0.7.0 核验：地震部门专题页直读确证发震时刻与日期。",
    },
}

# ---- 2026-11-28 专项考据批次1：建国后20条 ----
# 来源集中：《中华人民共和国大事记（1949年10月—2019年9月）》（中共中央党史和文献研究院编写、
# 新华社发布，中央纪委国家监委网站刊发全文）。本库本轮对该页全文直接抓取，逐条比对日期。
_DASHIJI_URL = "https://www.ccdi.gov.cn/yaowen/201909/t20190927_201391.html"
_DASHIJI_BATCH1 = {
    "EVT-0128": ("A", "一九五〇年10月条：“19日，中国人民志愿军进入朝鲜战场。25日，志愿军与敌军遭遇，打响出国作战的第一次战役”",
                 "入朝节点1950-10-19与条目一致；25日为首次战役日，两节点已区分。"),
    "EVT-0129": ("A", "一九五四年“9月15日－28日　第一届全国人民代表大会第一次会议举行”", "与条目区间1954-09-15至09-28完全一致。"),
    "EVT-0130": ("A", "一九六四年“10月16日　中国第一颗原子弹爆炸成功”", "与条目日期1964-10-16一致。"),
    "EVT-0131": ("A", "一九七一年“10月25日　第二十六届联合国大会以压倒性多数的票数通过2758号决议，恢复中华人民共和国在联合国的一切合法权利”", "与条目日期1971-10-25一致；11-15为首度出席联大，不混。"),
    "EVT-0132": ("A", "一九七八年“12月18日－22日　中共十一届三中全会举行”", "与条目区间1978-12-18至12-22完全一致。"),
    "EVT-0133": ("A", "一九七八年“12月16日　中美公布关于建立外交关系的联合公报，宣布自1979年1月1日起互相承认并建立外交关系”", "建交生效日1979-01-01与条目一致；12-16为公报公布日，不混。"),
    "EVT-0135": ("A", "一九九九年“12月19日午夜－20日凌晨　中葡两国政府澳门政权交接仪式在澳门举行，宣告中国政府对澳门恢复行使主权”", "与条目日期1999-12-20一致。"),
    "EVT-0137": ("A", "二〇〇八年“8月8日－24日、9月6日－17日　第29届夏季奥运会、第13届夏季残奥会先后在北京成功举办”", "开幕日2008-08-08与条目一致。"),
    "EVT-0215": ("A", "一九六六年“5月4日－26日　中共中央政治局扩大会议召开。会议通过《中国共产党中央委员会通知》（简称‘五一六通知’）”", "通知以5月16日命名即发出日，与条目日期1966-05-16一致；大事记将此次会议与八届十一中全会并列为文革全面发动标志。"),
    "EVT-0217": ("A", "一九七六年“10月6日　中共中央政治局执行党和人民的意志，采取断然措施，一举粉碎‘四人帮’。延续10年之久的‘文化大革命’结束”", "与条目日期1976-10-06一致。"),
    "EVT-0218": ("A", "一九七九年条内链条：“1980年5月16日……8月26日，五届全国人大常委会第十五次会议批准国务院提出的《广东省经济特区条例》”", "特区条例批准日1980-08-26与条目一致（7月15日为1979年试办出口特区之始，不混）。"),
    "EVT-0219": ("A", "一九九二年“1月18日－2月21日　邓小平视察武昌、深圳、珠海、上海等地并发表谈话”", "与条目区间1992-01-18至02-21完全一致。"),
    "EVT-0220": ("A", "二〇〇三年“10月15日－16日　神舟五号载人飞船成功升空并安全返回”", "发射日2003-10-15与条目一致（16日为返回日）。"),
    "EVT-0221": ("A", "二〇〇八年“5月12日　四川汶川发生里氏8.0级特大地震”", "与条目日期及震级8.0一致。"),
    "EVT-0214": ("A", "一九五八年“5月5日－23日　中共八大二次会议举行……会后，‘大跃进’运动在全国展开”",
                 "大事记确认事件与年份（1958年5月八大二次会议发动）；年精度事件按 v0.7.1 规则评A（日期精度与可信等级独立）。"),
    "EVT-0232": ("A", "一九九八年“6月中旬－9月上旬　我国南方特别是长江流域及北方的嫩江、松花江流域出现历史上罕见的特大洪灾”",
                 "大事记确认事件与年份（1998年夏，6月中旬至9月上旬）；年精度事件按 v0.7.1 规则评A。"),
    "EVT-0233": ("A", "二〇〇三年“春　我国遭遇一场过去从未出现过的非典型肺炎重大疫情”",
                 "大事记确认事件与年份（2003年春）；年精度事件按 v0.7.1 规则评A（日精度可另考）。"),
}
for _id, (_g, _q, _n) in _DASHIJI_BATCH1.items():
    NEAR_MODERN_VERIFIED[_id] = {
        "sources": [{"work": "中华人民共和国大事记（1949年10月—2019年9月）", "chapter": _q.split("“")[0],
                     "url": _DASHIJI_URL, "role": "authority", "verified": True,
                     "note": _q + "；全文经中央纪委国家监委网站刊发页直接抓取核对(2026-11-28)"}],
        "grade": _g,
        "checks": ["《中华人民共和国大事记》" + _q + "(2026-11-28)"],
        "note": "；v0.7.1 考据批次1：" + _n,
    }


# ---- 2026-11-28 专项考据批次2：晚清条约3条（维基文库条约汉文本一手直读）----
# 条约原本纪日多为「中历干支/年号 + 西历」双历对照，日期可自证，无需外部历表。
_TREATY_BATCH2 = {
    "EVT-0097": ("南京條約", "https://zh.wikisource.org/wiki/南京條約",
        "条约汉文本签押纪日“道光二十二年七月二十四日即英國記年之一千八百四十二年八月二十九日由江寧省會行大英君主汗華囇船上鈐闗防”（双历对照）",
        "条约原文双历对照直接确证1842-08-29；系中英双方钤印之本日，非1843-06-26换约日（页面另注，不混）"),
    "EVT-0045": ("馬關條約", "https://zh.wikisource.org/wiki/馬關條約",
        "条约汉文签署本两端纪日“光緒二十一年三月二十三日”“明治二十八年四月十七日”，页面题注1895年4月17日（双历对照，明治纪年与公历同年换算）",
        "签署日1895-04-17双历自证；5月8日烟台换约为另一节点（条约第十一款），不混"),
    "EVT-0109": ("辛丑條約", "https://zh.wikisource.org/wiki/辛丑條約",
        "条约正文首尾双历纪日“一九〇一年九月七日，光緒二十七年七月二十五日，北京”“一千九百零一年九月初七日 光緒二十七年七月二十五日 在北京定立”",
        "签订日1901-09-07双历自证；系十一国与中国全权大臣画押之日"),
}
for _id, (_t, _u, _q, _n) in _TREATY_BATCH2.items():
    NEAR_MODERN_VERIFIED[_id] = {
        "sources": [{"work": _t + "（汉文签署本）", "chapter": "条约全文", "url": _u,
                     "role": "primary", "verified": True,
                     "note": _q + "；维基文库条约汉文本全文经直接抓取核对(2026-11-28)，原本影印见该页版本信息"}],
        "grade": "A",
        "checks": ["《" + _t + "》汉文签署本" + _q + "(2026-11-28)"],
        "note": "；v0.7.1 考据批次2：" + _n,
    }


# ---- 2026-11-28 专项考据批次3：审校已直读页面（本库本轮未重复抓取，注明审校直读）----
_REVIEWER_BATCH3 = {
    "EVT-0100": ("中英天津條約（汉文签署本）", "https://zh.wikisource.org/zh-hans/中英天津條約", "primary",
        "咸丰八年五月十六日/1858年6月26日双历签署纪日", "签署日1858-06-26；与《北京条约》之1860年增续分列"),
    "EVT-0102": ("中英北京繼增條約（汉文签署本）", "https://zh.wikisource.org/zh-hans/中英北京繼增條約", "primary",
        "咸丰十年九月十一日/1860年10月24日签署纪日（续增天津条约九款）", "签署日1860-10-24；为天津条约之增续，两约节点分列"),
    "EVT-0222": ("中国疾病预防控制中心·新冠防控技术文件页", "https://www.chinacdc.cn/jkyj/crb2/yl/xxgzbdgr/jsfa_xg/202409/t20240906_298290.html", "authority",
        "载武汉市2020年1月23日10时起公共交通暂停运营、机场火车站等离汉通道关闭", "离汉通道关闭时刻2020-01-23 10:00与条目一致"),
    "EVT-0234": ("应急管理部·玉树地震纪念/通报页", "https://www.mem.gov.cn/xw/bndt/202004/t20200414_351676.shtml", "authority",
        "载2010年4月14日7时49分青海省玉树县7.1级地震", "发震时刻2010-04-14 07:49与条目一致"),
}
for _id, (_t, _u, _r, _q, _n) in _REVIEWER_BATCH3.items():
    NEAR_MODERN_VERIFIED[_id] = {
        "sources": [{"work": _t, "chapter": "正文", "url": _u, "role": _r, "verified": True,
                     "note": _q + "；外部审校已实际打开并阅读该页正文(2026-11-28)"}],
        "grade": "A",
        "checks": ["《" + _t + "》" + _q + "（审校直读，2026-11-28）"],
        "note": "；v0.7.1 考据批次3：" + _n,
    }

# ---- 2026-11-28 专项考据批次4：尼布楚条约（维基文库汉文界碑，题注纪日；等级B，日期口径待历表）----
_TREATY_BATCH4 = {
    "EVT-0040": ("尼布楚條約 (漢文界碑)", "https://zh.wikisource.org/wiki/尼布楚條約",
        "条约汉文界碑全文（录自《清圣祖实录》）经直接抓取、吉林方志《吉林编年史》原页直读核对(2026-11-28)：签字仪式记为“9月7日（七月二十四日）”。中俄文本月日体系不同，拉丁文本末记俄历8月27日（=格里历9月6日），一日冲突无法靠换算消解，保留冲突、维持B级"),
}
for _id, (_t, _u, _n) in _TREATY_BATCH4.items():
    NEAR_MODERN_VERIFIED[_id] = {
        "sources": [{"work": _t, "chapter": "全文（清圣祖实录）", "url": _u,
                     "role": "primary", "verified": True, "note": _n}],
        "grade": "B",
        "checks": ["《" + _t + "》汉文界碑全文直接核对(2026-11-28)，正文无纪年；页面题注1689-09-07"],
        "note": "；v0.7.1 考据批次4：" + _n,
    }

for _e in EVENTS:
    _upd = NEAR_MODERN_VERIFIED.get(_e["id"])
    if not _upd:
        continue
    if _upd.get("sources"):
        _e["sources"] = _upd["sources"] + _e["sources"]
    if _upd.get("grade"):
        _e["evidence_grade"] = _upd["grade"]
    if _upd.get("checks"):
        _e.setdefault("checks", [])
        _e["checks"] = _upd["checks"] + _e["checks"]
    if _upd.get("note"):
        _e["notes"] = (_e.get("notes") or "") + _upd["note"]


def convert(cal, y, m, d):
    if m is None:
        return {"year": y, "month": None, "day": None}, None
    if d is None:
        # 仅月精度: 不做儒略/格里换算(差数日, 可能跨月, 留待正式库处理)
        return {"year": y, "month": m, "day": None}, None
    if cal == "julian":
        jdn = julian_to_jdn(y, m, d)
        gy, gm, gd = jdn_to_gregorian(jdn)
        return {"year": gy, "month": gm, "day": gd}, jdn
    jdn = gregorian_to_jdn(y, m, d)
    return {"year": y, "month": m, "day": d}, jdn


def display_year(y):
    if y <= 0:
        return "前%d" % (1 - y)
    return str(y)


def display_date(d):
    if d["month"] is None:
        return display_year(d["year"]) + "年"
    if d["day"] is None:
        return "%s年%d月" % (display_year(d["year"]), d["month"])
    return "%s年%d月%d日" % (display_year(d["year"]), d["month"], d["day"])


# 原始日期所属历法：必须描述"史料原文所用的纪年/历法"，而非换算后的公历。
# - 民国纪年（其月日本身即公历）或原文以阿拉伯数字公历年月日书写 → 公历
# - 皇帝纪年/年号/农历月日（古代事件）→ 中国历史历法（皇帝纪年/农历）
# 个别事件可用 orig_cal 字段覆盖。
def orig_calendar(e):
    if e.get("orig_cal"):
        return e["orig_cal"]
    orig = e.get("orig", "")
    if re.search(r"民国", orig) or re.search(r"(1[89]\d\d|20\d\d)\s*年\s*\d", orig):
        return "公历"
    return "中国历史历法(皇帝纪年/农历)"


def date_semantics(prec, kind, has_day, window=False):
    if window:
        return "month_window"   # 史载月份所指可能发生日期范围（非实际始终）
    if prec == "range":
        return "interval_start"   # 区间事件：起始日为过程开始，非单日时点
    if prec == "day":
        return "single_point" if kind != "node" else "node_point"
    if prec == "month":
        return "month_anchor"
    return "year_anchor"


_MONTH_CN = ["正月", "二月", "三月", "四月", "五月", "六月",
             "七月", "八月", "九月", "十月", "十一月", "十二月"]
_DAY_CN = (["初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十"] +
           ["十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十"] +
           ["廿一", "廿二", "廿三", "廿四", "廿五", "廿六", "廿七", "廿八", "廿九", "三十"])


def _lunar_month_str(v):
    """农历月：int -> 中文月名；已是字符串则原样返回（满足 Schema string|null）。"""
    if v is None:
        return None
    if isinstance(v, int) and 1 <= v <= 12:
        return _MONTH_CN[v - 1]
    return v if isinstance(v, str) else str(v)


def _lunar_day_str(v):
    if v is None:
        return None
    if isinstance(v, int) and 1 <= v <= 30:
        return _DAY_CN[v - 1]
    return v if isinstance(v, str) else str(v)


def _fill_month_gz(gz, start, end, one_month_anchor=False):
    """月柱：经 JDN 适配 sxtwl 节气月（立春年柱配合五虎遁交叉校验）。
    仅当日期范围完整落在一个节气月内（不含交节当天）才认定唯一月柱；
    交节日无时刻 -> 留空并保留候选；证据等级与计算确定性分开标注。
    统一约定 month_certainty 取值：
      computed_exact        计算完成且唯一；
      ambiguous             计算完成但存歧义（交节日±2日窗口/跨节气月），带 month_candidates；
      undetermined          计算完成但无法确定（区间过长等）；
      insufficient_precision 日期不足日精度、未计算——『未计算』不得与『计算后歧义』混淆。"""
    gz["month"] = None
    gz["month_certainty"] = None
    gz["month_scope"] = None
    if not (start.get("year") and start.get("month") and start.get("day")):
        gz["month_certainty"] = "insufficient_precision"
        return
    try:
        import adapter_sxwnl as A
    except Exception:
        return
    try:
        j0 = A.jdn_from_gregorian(start["year"], start["month"], start["day"])
        if one_month_anchor:
            gz["month"] = A.month_gz(start["year"], start["month"], start["day"])
            gz["month_certainty"] = "computed_exact"
            gz["month_scope"] = "single_month_range"
            gz["month_basis"] = "锚点日=区间起始日，经 JDN 取节气月；整区间系农历月转换区间，不断言整区间唯一月柱"
            return
        if end and end.get("month") and end.get("day"):
            j1 = A.jdn_from_gregorian(end["year"], end["month"], end["day"])
        else:
            j1 = j0
        if j1 - j0 > 366:
            gz["month_certainty"] = "undetermined"
            return
        s = (start["year"], start["month"], start["day"])
        m0 = A.month_gz(*s)
        e = (end["year"], end["month"], end["day"]) if (end and end.get("month") and end.get("day")) else None
        m1 = A.month_gz(*e) if e else m0
        jieqi_hit = False
        for j in range(j0, j1 + 1):
            y, m, d = A.greg_from_jdn(j)
            if A.is_jieqi_day(y, m, d)[0]:
                jieqi_hit = True
                break
        # 交节时间口径不确定：单日点若落在某节气月界 ±2 日内，历法适配器的历史节气时刻
        # 与独立天文复算可差 1~2 日（如 581-03-06、249-02-05），无法断言唯一月柱；
        # 该情形标记 ambiguous 并保留候选，不硬编码具体值、不改动已验证正确的 JDN 算法。
        if not e:
            near = {m0}
            for dj in (-2, -1, 1, 2):
                yy, mm, dd = A.greg_from_jdn(j0 + dj)
                near.add(A.month_gz(yy, mm, dd))
            if len(near) > 1:
                gz["month_certainty"] = "ambiguous"
                gz["month_candidates"] = sorted(near)
                gz["month_basis"] = "单日点处于节气月界±2日窗口，历史节气时刻口径存在约1~2日差，无法确定唯一月柱，保留候选"
                return
        if m0 == m1 and not jieqi_hit:
            gz["month"] = m0
            gz["month_certainty"] = "computed_exact"
            gz["month_scope"] = "whole_range" if e else "single_point"
            gz["month_basis"] = "sxtwl solar-term month via JDN; five-tiger-rule cross-check passed"
        else:
            gz["month_certainty"] = "ambiguous"
            gz["month_candidates"] = [m0, m1] if m0 != m1 else [m0]
    except Exception:
        gz["month_certainty"] = "undetermined"


def build():
    out = []
    # 历史影响权重评估表：{id: {weight, basis}}；weight=null 表示待评估。
    _iw_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "impact_weights.json")
    _iw = {}
    if os.path.exists(_iw_path):
        with open(_iw_path, "r", encoding="utf-8") as _f:
            _iw = json.load(_f)
    for e in EVENTS:
        cal = e.get("cal", "gregorian")
        s = e["s"]
        start, jdn = convert(cal, *s)
        precision = e["prec"]

        window = bool(e.get("window"))
        # 月精度窗口若跨公历年 -> 年干支不唯一，不强行确定
        es = e.get("e") if precision == "range" else None
        cross_year = bool(window and es and es[0] != s[0])

        gz = {"year": None, "month": None, "day": None}
        if e.get("gz_year_override"):
            gz["year"], basis, why = e["gz_year_override"]
            gz["year_basis"] = basis
            gz["year_note"] = why
        elif cross_year:
            gz["year"] = None
            gz["year_basis"] = "window_cross_year"
            gz["year_note"] = "史载月份所指可能发生区间跨公历年，年干支不唯一，不强行确定"
        else:
            gz["year"], _ = year_ganzhi(start["year"])
            gz["year_basis"] = "gregorian_year"

        if jdn is not None and precision == "day":
            gz["day"], _ = day_ganzhi_by_jdn(jdn)
            gz["day_basis"] = "jdn"
        elif jdn is not None and s[2] is not None and not window:
            # 注意：month_window 的起点是"可能发生范围"的月朔，不是事件实际起始日，
            # 不据月朔计算日干支（其日干支无史料含义）。
            gz["day"], _ = day_ganzhi_by_jdn(jdn)
            gz["day_basis"] = "jdn"

        end = None
        if precision == "range":
            end, ejdn = convert(cal, *es)

        # 月柱与统计口径等派生字段统一在数据合并后计算（见 build() 尾部 _derive），
        # 此处不提前计算，避免跳过增量事件。

        rec = {
            "id": e["id"],
            "name": e["name"],
            "period": e["period"],
            "category": e["category"],
            "kind": e["kind"],
            "parent_event_id": e["parent_event_id"],
            "original_date": {
                "text": e["orig"],
                "calendar": orig_calendar(e),
                "reign": e.get("reign"),
                "lunar_month": _lunar_month_str(e.get("lunar_month")),
                "lunar_day": _lunar_day_str(e.get("lunar_day")),
                "ganzhi_day_in_source": e.get("gz_override", {}).get("day") or e.get("gz_day_source"),
            },
            "gregorian": {
                "calendar": "proleptic_gregorian",
                "source_calendar": "julian" if cal == "julian" else "gregorian",
                "start": start,
                "end": end,
                "precision": precision,
                "display": display_date(start) + ((" 至 " + display_date(end)) if end else ""),
            },
            "date_semantics": date_semantics(precision, e["kind"], s[2] is not None, window),
            "ganzhi": gz,
            "evaluation": {
                "score": e["evaluation"]["score"],
                "rationale": e["evaluation"]["rationale"],
                "contested": e["evaluation"]["contested"],
            },
            # 历史影响权重（1—5级，来自 tools/impact_weights.json 的历史影响评估；
            # null 表示"待评估"，不再一律默认3）。综合评价=基础评分×影响权重。
            # 前端支持用户覆盖修改并持久化；不预设吉凶，不为任何既定结论调整。
            "impact_weight": (_iw.get(e["id"], {}) or {}).get("weight"),
            # 独立转折节点：kind=node 且挂靠父事件的跨年节点（如靖康之变—汴京城破），
            # 具有独立历史意义，母子去重时不因父事件存在而排除其参与统计。
            "independent_node": bool(e.get("parent_event_id") and e.get("kind") == "node"),
            "date_kind": e.get("date_kind", "exact"),
            "disputes": {
                "date": bool(e.get("dispute_date", False)),
                "fact": bool(e.get("dispute_fact", False)),
                "value": bool(e["evaluation"]["contested"]),
            },
            "historical_arc": e.get("historical_arc"),
            "sources": e["sources"],
            "evidence_grade": e["evidence_grade"],
            "notes": e["notes"],
            "verification": {
                "checks": e.get("checks", []),
                "conflicts": e.get("conflicts", []),
            },
        }
        # 派生统计口径（stats_eligible/stats_verified）与月柱统一在合并后计算，
        # 见 build() 尾部 _derive。
        out.append(rec)

    # === 外部增量合并：tools/main_augment.json（88项旁证补入/升级 + 逐步纳入专题事件）===
    _aug_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "main_augment.json")
    if os.path.exists(_aug_path):
        with open(_aug_path, "r", encoding="utf-8") as _f:
            _aug = json.load(_f)
        _by_id = {r["id"]: r for r in out}

        def _recalc(_r):
            _dd = bool((_r.get("disputes") or {}).get("date"))
            _r["stats_eligible"] = ((_r["kind"] != "node" or _r.get("independent_node")) and _r["date_kind"] != "approx" and _r["evidence_grade"] != "C" and not _dd)
            _r["stats_verified"] = (_r["kind"] != "node" and _r["date_kind"] != "approx" and _r["evidence_grade"] == "A" and any(bool(s.get("verified")) for s in (_r.get("sources") or [])) and not _dd)

        for _pt in _aug.get("patches", []):
            _r = _by_id.get(_pt["id"])
            if not _r:
                continue
            for _s in _pt.get("add_sources", []):
                _k = (_s.get("url") or _s.get("work"))
                if not any(((_x.get("url") or _x.get("work")) == _k) for _x in _r.get("sources", [])):
                    _r.setdefault("sources", []).append(_s)
            _vc = _r.setdefault("verification", {}).setdefault("checks", [])
            for _c in _pt.get("add_checks", []):
                if _c not in _vc:
                    _vc.append(_c)
            for _conf in _pt.get("add_conflicts", []):
                _r["verification"].setdefault("conflicts", []).append(_conf)
            if _pt.get("set_grade"):
                _r["evidence_grade"] = _pt["set_grade"]
            if _pt.get("add_notes"):
                _r["notes"] = (_r.get("notes") or "") + _pt["add_notes"]
        for _nev in _aug.get("new_events", []):
            if _nev["id"] in _by_id:
                continue
            _nev.setdefault("stats_eligible", False)
            _nev.setdefault("stats_verified", False)
            _recalc(_nev)
            out.append(_nev)
            _by_id[_nev["id"]] = _nev

    # === 盲评建议评分叠加层：tools/eval_overlay.json ===
    # 仅对当前 score=null 的未评价事件填充建议评分，绝不覆盖既有评价，亦不触碰个人评分层（浏览器 localStorage）。
    _eval_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eval_overlay.json")
    if os.path.exists(_eval_path):
        with open(_eval_path, "r", encoding="utf-8") as _ef:
            _evd = json.load(_ef)
        _eval_map = _evd.get("evaluations", {}) if isinstance(_evd, dict) else {}
        for _r in out:
            if _r.get("evaluation", {}).get("score") is None and _r["id"] in _eval_map:
                _item = _eval_map[_r["id"]]
                _r["evaluation"]["score"] = _item.get("score")
                if _item.get("reason"):
                    _r["evaluation"]["rationale"] = _item["reason"]
                if _item.get("contested"):
                    _r["evaluation"]["contested"] = True

    # === 派生字段统一计算（数据合并完成后执行，覆盖原始事件与增量事件）===
    # 月柱（_fill_month_gz）与统计口径（stats_eligible/stats_verified）只在此处计算，
    # 确保 main_augment 增量事件不绕过节气月界计算；month_certainty 区分
    # 『未计算』(insufficient_precision) 与『计算后歧义』(ambiguous) 两类状态。
    for _r in out:
        _dd = bool((_r.get("disputes") or {}).get("date"))
        _r["stats_eligible"] = ((_r["kind"] != "node" or _r.get("independent_node")) and _r["date_kind"] != "approx" and _r["evidence_grade"] != "C" and not _dd)
        _r["stats_verified"] = (_r["kind"] != "node" and _r["date_kind"] != "approx" and _r["evidence_grade"] == "A" and any(bool(s.get("verified")) for s in (_r.get("sources") or [])) and not _dd)
        _fill_month_gz(_r["ganzhi"], _r["gregorian"].get("start") or {}, _r["gregorian"].get("end"),
                       one_month_anchor=False)
        # 三种干支年口径并存（不覆盖原始史料）：year=公历年(默认统计口径)，
        # year_lunar=史载古历年(以农历正月初一为界，对应史料纪年)，year_lichun=立春年(术数/命理口径)。
        # 仅当具日/月精度且公元后时可由节气历表复算；年度精度或公元前者留空，故不臆造。
        _s0 = _r["gregorian"].get("start") or {}
        if _s0.get("year") and _s0.get("month") and _s0.get("day") and _s0["year"] > 0:
            try:
                import adapter_sxwnl as _A
                _y, _m, _d = _s0["year"], _s0["month"], _s0["day"]
                _r["ganzhi"]["year_gregorian"] = _r["ganzhi"].get("year")
                _r["ganzhi"]["year_lunar"] = _A.year_gz(_y, _m, _d, liechun=False)
                _r["ganzhi"]["year_lichun"] = _A.year_gz(_y, _m, _d, liechun=True)
            except Exception:
                pass

    # 统一补全历史影响权重（来自 tools/impact_weights.json 的逐条评估；不足则保留 null）
    for _r in out:
        if "impact_weight" not in _r:
            _r["impact_weight"] = (_iw.get(_r["id"], {}) or {}).get("weight")

    precision_count = {}
    grade_count = {}
    contested_count = 0
    stats_n = 0
    stats_verified_n = 0
    approx_n = 0
    verified_any = 0
    evaluated_n = 0
    unevaluated_n = 0
    base_score_sum = 0
    weighted_score_sum = 0
    impact_assessed_n = 0
    impact_unassessed_n = 0
    _idset = set(r["id"] for r in out)
    # 跨年母子事件"净影响"归属（依据 research/attribution_analysis.json v2）。
    # 原则：每族净影响只计一次(总量=父事件权重×方向)，按 起因/过程/高潮/后果 分解为互不重叠份额；
    # 高潮(如汴京城破)承载其实际后果而不被抹去；全局影响不堆在起始年份；父子不重复累计。
    # 值=(族键, 父方向sign, 分解份额)；同族份额之和=该族总影响。
    _FAMILY = {
        "EVT-0023": ("an", -2, 2), "EVT-0024": ("an", -2, 1), "EVT-0025": ("an", -2, 1), "EVT-0026": ("an", -2, 1),
        "EVT-0030": ("jk", -2, 2), "EVT-0182": ("jk", -2, 3),
        "EVT-0083": ("jn", -2, 1), "EVT-0084": ("jn", -2, 2),
    }
    _fam_seen = set()
    # 预置净影响字段（供前端 weightedScore/baseContrib 与后端统计同口径）：
    # family_net=家族份额(父方向sign×分解份额)；net_weighted=该事件净加权贡献；net_base=净基础贡献(家族只由父事件计一次)。
    _FAM_PARENT = {"an": "EVT-0023", "jk": "EVT-0030", "jn": "EVT-0083"}
    for _r in out:
        _sc = _r["evaluation"].get("score")
        _dupx = bool(_r.get("parent_event_id") and _r.get("parent_event_id") in _idset and not _r.get("independent_node"))
        if _r["id"] in _FAMILY:
            _fk, _ps, _sh = _FAMILY[_r["id"]]
            _r["family_net"] = {"family": _fk, "sign": _ps, "share": _sh}
            _r["net_weighted"] = _ps * _sh
            _r["net_base"] = _ps if _r["id"] == _FAM_PARENT[_fk] else None
        elif _dupx:
            _r["family_net"] = None
            _r["net_weighted"] = None
            _r["net_base"] = None
        else:
            _w = _r.get("impact_weight")
            _r["family_net"] = None
            _r["net_base"] = _sc
            _r["net_weighted"] = (_sc * int(_w)) if (_sc is not None and _w is not None) else None
    for r in out:
        p = r["gregorian"]["precision"]
        precision_count[p] = precision_count.get(p, 0) + 1
        grade_count[r["evidence_grade"]] = grade_count.get(r["evidence_grade"], 0) + 1
        if r["evaluation"]["contested"]:
            contested_count += 1
        if r["stats_eligible"]:
            stats_n += 1
        if r["stats_verified"]:
            stats_verified_n += 1
        if r["date_kind"] == "approx":
            approx_n += 1
        if any(s.get("verified") for s in r["sources"]):
            verified_any += 1
        if r["evaluation"].get("score") is None:
            unevaluated_n += 1
        else:
            evaluated_n += 1
            _sc = r["evaluation"].get("score")
            # 母子去重：非独立子事件（有父事件在库且非独立转折节点）不重复累计；
            # 独立转折节点（如跨年子节点）照常计入。加权口径仅用已评估权重（非 null）。
            _dup = bool(r.get("parent_event_id") and r.get("parent_event_id") in _idset
                        and not r.get("independent_node"))
            if _sc is not None and not _dup:
                if r["id"] in _FAMILY:
                    _fk, _psign, _share = _FAMILY[r["id"]]
                    weighted_score_sum += _psign * _share
                    if _fk not in _fam_seen:
                        base_score_sum += _psign
                        _fam_seen.add(_fk)
                else:
                    base_score_sum += _sc
                    _w = r.get("impact_weight")
                    if _w is not None:
                        weighted_score_sum += _sc * int(_w)
        if r.get("impact_weight") is not None:
            impact_assessed_n += 1
        else:
            impact_unassessed_n += 1

    month_certainty_count = Counter(e["ganzhi"]["month_certainty"] for e in out)
    month_exact_n = sum(1 for e in out if e["ganzhi"].get("month"))
    month_amb_n = month_certainty_count.get("ambiguous", 0)
    month_unc_n = month_certainty_count.get("insufficient_precision", 0)
    month_und_n = month_certainty_count.get("undetermined", 0)
    year_gz_n = sum(1 for e in out if e["ganzhi"].get("year"))
    day_gz_n = sum(1 for e in out if e["ganzhi"].get("day"))

    data = {
        "meta": {
            "title": "历史干支实验室·历史事件样本",
            "version": "0.8.0",
            "generated_at": datetime.date.today().isoformat(),
            "generator": "tools/build_sample.py",
            "checker": "tools/ganzhi.py + tools/audit.py",
            "time_range": "前841年 - 2022年",
            "counts": {"total": len(out), "precision": precision_count, "grade": grade_count,
                       "contested": contested_count, "stats_eligible": stats_n,
                       "stats_verified": stats_verified_n,
                       "approx_date": approx_n, "verified_any": verified_any,
                       "evaluated": evaluated_n, "unevaluated": unevaluated_n,
                       "base_score_sum": base_score_sum,
                       "weighted_score_sum": weighted_score_sum,
                       "impact_assessed": impact_assessed_n,
                       "impact_unassessed": impact_unassessed_n,
                       "dimension_samples": {
                           "year_ganzhi": year_gz_n,
                           "month_exact": month_exact_n,
                           "month_ambiguous": month_amb_n,
                           "month_undetermined": month_und_n,
                           "month_insufficient_precision": month_unc_n,
                           "day_ganzhi": day_gz_n,
                           "stats_eligible": stats_n,
                           "stats_verified": stats_verified_n,
                           "evaluated": evaluated_n,
                           "unevaluated": unevaluated_n,
                       }},
            "conventions": {                "calendar": "统一记录推算格里历(proleptic Gregorian)；1582-10-15以前的来源日期按儒略历换算(见各条 notes)",
                "precision": "year/month/day/range，严格按史料可确认精度，不补足日期",
                "date_kind": "exact=史料可确证的时点/区间；approx=仅能确定大致历史时期或代表年份（不进严格统计）",
                "strict_stats": "默认统计模式=扩展探索(stats_eligible)：kind!=node 且 date_kind!=approx 且 evidence_grade!=C 且无日期争议；已核验统计(stats_verified)=其上再加 evidence_grade==A，仅作更严参照。全部三档均可用界面切换，纳入数以 meta.counts 为准。",
                "stats_dimensions": "各统计维度的实际有效样本数以 meta.counts.dimension_samples 为准：年干支=ganzhi.year 非空；月干支唯一值=month_certainty=computed_exact；月干支歧义=ambiguous（保留候选不计入唯一值统计）；不足日精度未计算=insufficient_precision；区间过长未定=undetermined；日干支=ganzhi.day 非空（单日时点或区间起始日，仅日精度计算；起始日干支不代表事件全过程）。评分分布仅以 evaluated 为分母，unevaluated 只进事实频率。任何百分比展示必须同时给出对应维度的有效样本数，不得以全库总数作分母混淆。",
                "original_date_calendar": "original_date.calendar 描述史料原文所用历法：古代事件为“中国历史历法(皇帝纪年/农历)”，近现代公历事件为“公历”；它不等于换算后的推算格里历(见 gregorian.source_calendar)",
                "impact_weight": "历史影响权重（1—5级，来自 tools/impact_weights.json 的历史影响评估；null=待评估，不再一律默认3）。综合评价=基础评分×影响权重；权重依据事件的短期/中期/长期影响及有史料支持的后续因果关系评估，重大正面与负面影响采用同等标准；前端可覆盖并持久化（localStorage），不预设任何干支的吉凶，不为符合任何既定结论而调整权重。母子去重：非独立转折节点的子事件（有父事件在同统计集合中）不单独计入以避免重复累计同一影响；但具有独立历史意义的跨年转折节点（independent_node，如靖康之变—汴京城破）照常参与统计。",
                "date_semantics": "date_semantics 区分单日时点(single_point/node_point)与持续性事件起始时间(interval_start)、史载月份可能范围(month_window)；区间事件的起始日干支只代表开始时刻，不代表全过程；月窗口起点为月朔，不据以推日干支",
                "disputes": "争议按 date(日期)/fact(事实)/value(价值评价) 三类分记",
                "ganzhi_day": "由儒略日序(JDN)连续日序模60计算，与正史明载干支逐条对照(见 validation.md)；起始日干支只代表时点，不代表持续事件全过程",
                "ganzhi_month": "按节气月由 sxtwl（经 JDN，与建立历法工具廖育栋《中国历代朔闰表》对拍一致）计算。月柱派生字段统一在数据合并完成后对全部事件计算，增量事件不绕过。month_certainty 取值：computed_exact=整段落入单一节气月且不含交节日(唯一月柱 %d 条)；ambiguous=计算后存在歧义（交节日±2日窗口或跨节气月，保留 month_candidates 候选，不硬编码，%d 条）；undetermined=区间过长无法确定；insufficient_precision=日期不足日精度而未计算（%d 条，『未计算』与『计算后歧义』严格区分）。计算确定性（month_certainty）与史料证据等级（evidence_grade）分开标注，不互相替代；月干支覆盖是干支计算覆盖率，与日期精度无必然联系。" % (month_exact_n, month_amb_n, month_unc_n),
                "ganzhi_year": "三种干支年口径并存，不覆盖原始史料：ganzhi.year=公历年(公元4年=甲子，默认统计口径)；ganzhi.year_lunar=史载古历年(以农历正月初一为界，对应史料纪年，仅具日/月精度且公元后可复算否则留空)；ganzhi.year_lichun=立春年(术数/命理口径，以立春交节为界)。三者在 1—2 月之交常相异（如 EVT-0077 澶渊 公历乙巳/史载甲辰/立春甲辰；EVT-0293 光绪继统 公历乙亥/史载甲戌/立春甲戌）。不同研究理论须声明所用口径，统计默认公历年。纪年争议排除规则：(1) 多年累计过程不取单一年干支（如 EVT-0487 1044—1057，ganzhi.year 置空并留 year_note）；(2) 日期争议(disputes.date=true)事件不进入任何统计口径；(3) 跨公历年的月窗口不强行确定年干支。",
                "evaluation": "五档评分(-2..2)为可修改的分析标签，非定论；用户个人评分与默认评分分离存储。score=null 表示‘未评价’(未经评级，如自动入库事件)，与 score=0‘实际评价为中性’严格区分。未评价口径：score=null 事件参与‘事实频率’统计（事件计数、干支分布），但不参与‘吉凶评分’分布及其分母（评分总和、正负占比均不含未评价者）；用户评分（个人层）不受影响、一律保留。",
                "bce_year": "公元前年份统一采用天文学纪年编号(1 BCE = 0，前N年 = 1-N)，与干支推算 year_ganzhi 一致；显示层由 display 给出‘前N年’人类可读形式。",
                "historical_arc": "脉络最多三段(短/中/远期)；只收录公认或有明确史料依据的因果；链止于可独立标注的事件条目，不做全称性延伸(禁止把某年当作后续一切事件的起源)；脉络不参与干支统计",
            },
        },
        "events": out,
    }

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("写入 %s: %d 条" % (os.path.abspath(OUT), len(out)))
    print("精度分布:", precision_count)
    month_certainty_count = Counter(e["ganzhi"]["month_certainty"] for e in out)
    print("ganzhi.month_certainty 分布:", dict(month_certainty_count),
          "| 月柱非空:", sum(1 for e in out if e["ganzhi"].get("month")))
    print("等级分布:", grade_count)
    print("争议标记:", contested_count)
    print("扩展探索样本:", stats_n, "| 已核验(A级)样本:", stats_verified_n,
          "| 近似日期:", approx_n, "| 有已核对来源:", verified_any)
    return data


if __name__ == "__main__":
    build()
