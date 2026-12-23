# -*- coding: utf-8 -*-
"""规则执行层：每条规则输出可追溯的 trace（触发/未触发/欠定/冲突/挂起）。

规则清单（P0 批）：
- R-AD-01 月令司权  —— YH-A-004（挂起，输出“为何未执行”）
- R-YR-01 阳刃定位  —— YH-A-008
- R-TS-01 太岁吉凶  —— YH-A-006（需流年）
- R-ZT-01 征太岁/晦 —— YH-A-007（需流年；如需大运互动则用当年大运步）
- R-DY-01 大运结构  —— YH-A-009（接木标记；岁运关系两说并列）
"""
from . import calendar as cal
from . import dayun
from . import relations as rel
from . import shishen_profile
from . import shensha_day
from . import body_nature
from . import liuqin
from . import nvming
from . import geju_life_death
from . import congrong
from . import heju
from . import huagi, rescue_paths
from . import tege, qi_tendency, changsheng

ZHI = cal.ZHI
GAN = cal.GAN
LIU_CHONG = {frozenset(p) for p in ["子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥"]}
LIU_HE = {frozenset(p) for p in ["子丑", "寅亥", "卯戌", "辰酉", "巳申", "午未"]}
WU_HE = {frozenset(p) for p in ["甲己", "乙庚", "丙辛", "丁壬", "戊癸"]}


def _trace(rule_id, name, algo_ids, passage_ids, status, inputs, checks, conclusion, citations,
           conflicts=None, notes=""):
    return {
        "rule_id": rule_id,
        "name": name,
        "algorithm_ids": algo_ids,
        "passage_ids": passage_ids,
        "status": status,
        "inputs": inputs,
        "checks": checks,
        "conclusion": conclusion,
        "citations": citations,
        "conflicts": conflicts or [],
        "notes": notes,
    }


def _is_chong(b1, b2):
    return frozenset([b1, b2]) in LIU_CHONG


def _is_liuhe(b1, b2):
    return frozenset([b1, b2]) in LIU_HE


def _is_wuhe(s1, s2):
    return frozenset([s1, s2]) in WU_HE


def _ke(a, b):
    return rel.KE[rel.ELEM_OF_GAN[a]] == rel.ELEM_OF_GAN[b]


def rule_yueling_siquan():
    return _trace(
        "R-AD-01", "月令司权（人元用事日数）",
        ["YH-A-004"], ["YH-P-001"],
        "blocked",
        {"需要": "节气内用事日数表"},
        [{
            "desc": "底本文字校勘",
            "result": "存在疑讹：“立春念三丙火用，餘日甲木旺提纲”；“念三”读法与寅月甲木提纲不合；各节气日数合计与节气长度不齐",
            "evidence": "YH-P-001 ambiguity 栏；sources/MANIFEST.json divergence_known",
        }],
        "月令司权表挂起：不以现在底本强行建表，待取得对校本核对后再算法化。",
        [{"passage_id": "YH-P-001", "quote": "立春念三丙火用，餘日甲木旺提纲。"}],
        notes="这是‘不能确定的不得强行编造’原则的示例：引擎显式报告未执行原因，而非静默取一读。",
    )


def rule_yang_ren(chart):
    yr = chart["yang_ren"]
    checks = []
    for h in yr["hits"]:
        checks.append({"desc": "阳刃定位", "result": "{}柱地支{}为阳刃（{}）".format(
            h["position"], h["branch"], h["by"]), "evidence": "YH-P-026“以禄前一位是也”"})
    if not yr["hits"]:
        checks.append({"desc": "阳刃定位", "result": "未检出阳刃（日主{}）".format(yr["day_stem"]),
                       "evidence": "YH-P-026"})
    if yr["day_ren"]:
        checks.append({"desc": "日刃识别", "result": "日柱属日刃（{}{}）".format(
            chart["pillars"][2]["stem"], chart["pillars"][2]["branch"]),
            "evidence": "YH-P-027（属下一批，仅识别不断语）"})
    else:
        checks.append({"desc": "日刃识别", "result": "日柱非日刃日（丙午/戊午/壬子之外）", "evidence": "YH-P-027"})
    status = "triggered" if yr["hits"] else "not_triggered"
    if yr["exception"]:
        status = "indeterminate"
        checks.append({"desc": "例外条款", "result": yr["exception"]["rule"] + "（两读并列）",
                       "evidence": "YH-P-026 引《喜忌篇》"})
    if yr["hits"]:
        conclusion = "命见阳刃于{}。原文：喜偏官七杀、喜印綬；不可便言凶；杀无刃不显，刃无杀不威（杀之有无须看十神配置）。".format(
            "、".join(h["position"] + "支" for h in yr["hits"]))
    else:
        conclusion = "未见阳刃。"
    return _trace(
        "R-YR-01", "阳刃定位与喜忌提示", ["YH-A-008"], ["YH-P-026"],
        status,
        {"日主": yr["day_stem"]},
        checks, conclusion,
        [{"passage_id": "YH-P-026", "quote": "以禄前一位是也；如甲禄在寅，卯为阳刃。"},
         {"passage_id": "YH-P-026", "quote": "喜偏官七杀，喜印綬；忌反吟伏吟，忌魁罡，忌三合。"},
         {"passage_id": "YH-P-026", "quote": "杀无刃不显，刃无杀不威！"}],
        notes="忌反吟伏吟/魁罡/三合等条件待相关神煞篇算法化后接入；本批不作完整吉凶结论。",
    )


def _annual_context_edges(chart, annual, step):
    """补列两端的干合与大运对日干的制约。不同于原条举明的实际解救。"""
    dm = chart["day_master"]["stem"]
    sources = [(p["position"]+"干", p["stem"]) for i,p in enumerate(chart["pillars"]) if i!=2]
    if step:
        sources.append(("运干",step["ganzhi"][0]))
    result = []
    for pos,stem in sources:
        for end,target in (("日干",dm),("岁干",annual)):
            if _is_wuhe(stem,target):
                result.append(pos+stem+"合"+end+target)
        if pos=="运干" and _ke(stem,dm):
            result.append(pos+stem+"克日干"+dm)
    return result


def rule_taisui(chart, liunian_gz, dayun_step):
    if liunian_gz is None:
        return _trace("R-TS-01", "太岁吉凶（日犯岁君）", ["YH-A-006"], ["YH-P-006"],
                      "skipped", {}, [{"desc": "输入", "result": "未提供流年，规则未执行"}],
                      "未执行。", [])
    day_stem = chart["day_master"]["stem"]
    year_stem = liunian_gz[0]
    checks = []
    triggered = False
    conclusion_parts = []

    rescue = []
    context_edges = []
    scoped_rescue = rescue_paths.inspect(day_stem, year_stem, chart["pillars"])
    for item in scoped_rescue:
        if item.get("机制") == "合施克干":
            for hit in item["原局透干"]:
                rescue.append("{}柱天干{}合{}".format(hit["柱位"], hit["干"], day_stem))
    if _ke(day_stem, year_stem):
        triggered = True
        checks.append({"desc": "日犯岁君", "result": "日干{}剋岁干{}".format(day_stem, year_stem),
                       "evidence": "YH-P-006“日犯岁君，灾殃必重”"})
        # 救一：原局有克日主五行之干/支本气（原文例：甲乙日见戊己岁，庚辛巳酉丑金局为救）
        dm_elem = rel.ELEM_OF_GAN[day_stem]
        killer = [g for g in GAN if rel.KE[rel.ELEM_OF_GAN[g]] == dm_elem]
        for p in chart["pillars"]:
            if p["stem"] in killer:
                rescue.append("{}柱天干{}（{}克{}）".format(p["position"], p["stem"], p["stem_element"], dm_elem))
            for h in p["hidden"]:
                if h["qi"] == "本气" and h["stem"] in killer:
                    rescue.append("{}支藏{}（本气）".format(p["position"], h["stem"]))
        # 救二：日干与岁干五合（原文“或得己合甲亦解之”）
        if _is_wuhe(day_stem, year_stem):
            rescue.append("日干{}与岁干{}五合".format(day_stem, year_stem))
        context_edges = _annual_context_edges(chart, year_stem, dayun_step)
        if rescue:
            checks.append({"desc": "救助检索", "result": "有救线索（效力待辨）：" + "；".join(rescue),
                           "evidence": "YH-P-006“五行有救，其年反必招财”"})
            conclusion_parts.append("日犯岁君，检出救应线索（{}）；原文有救则可改其取向，实际救应效力待辨。".format("；".join(rescue)))
        else:
            checks.append({"desc": "救助检索", "result": "原局透干、本气及日岁直接相合的已有判据未命中",
                           "evidence": "YH-P-006 只列部分情形，不能据此推定无救。"})
            conclusion_parts.append("日干克岁干。现有直接救应判据未命中，尚不能判定无救或据此断具体事件。")
        if context_edges:
            detail = "、".join(context_edges)
            checks.append({"desc":"日岁两端另有关联", "result":detail+"。合、克可能同在，未裁实际效力。",
                           "evidence":"据干合与五行克向展开。与 YH-P-006 举例分列，不据此扩大救应判据。"})
            conclusion_parts.append("另见"+detail+"，是否改变原作用待辨。")
    else:
        checks.append({"desc": "日犯岁君", "result": "日干{}不剋岁干{}".format(day_stem, year_stem),
                       "evidence": "YH-P-006"})

    if dayun_step is not None and _ke(dayun_step["ganzhi"][0], year_stem):
        triggered = True
        checks.append({"desc": "运剋岁君", "result": "运干{}剋岁干{}".format(dayun_step["ganzhi"][0], year_stem),
                       "evidence": "YH-P-006“犹恐运剋岁君”"})
        conclusion_parts.append("运剋岁君（原文列为凶象）。")

    trace = _trace(
        "R-TS-01", "太岁吉凶（日犯岁君）", ["YH-A-006"], ["YH-P-006", "YH-P-050"],
        "triggered" if triggered else "not_triggered",
        {"日干": day_stem, "岁干": year_stem},
        checks,
        "".join(conclusion_parts) if conclusion_parts else "未触发日犯岁君/运剋岁君。",
        [{"passage_id": "YH-P-006", "quote": "日犯岁君，灾殃必重；五行有救，其年反必招财。"}],
        notes="“剋重者死”的量级判断未量化，本规则只输出救护结构，不落生死结论。",
    )
    trace["rescue_candidates"] = rescue
    trace["context_edges"] = context_edges
    trace["scoped_rescue"] = scoped_rescue
    for item in scoped_rescue:
        detail = ["{}柱{}({})".format(x["柱位"], x["干"], x["载体"])
                  for x in item["原局透干"] + item["原局藏干"]]
        trace["checks"].append({"desc": "定向救应：" + item["方向"],
                                "result": "{}克{}；候选{}；载体{}；效力待辨".format(
                                    item["施克干"], item["受克干"], "、".join(item["原文制敌干"]),
                                    "、".join(detail) or "未见"),
                                "evidence": item["依据"]})
    return trace


def rule_zheng_taisui(chart, liunian_gz, dayun_step):
    if liunian_gz is None:
        return _trace("R-ZT-01", "征太岁 / 晦", ["YH-A-007"], ["YH-P-007"],
                      "skipped", {}, [{"desc": "输入", "result": "未提供流年，规则未执行"}], "未执行。", [])
    day_s = chart["pillars"][2]["stem"]
    day_b = chart["pillars"][2]["branch"]
    year_s = liunian_gz[0]
    year_b = liunian_gz[1]
    checks = []
    zheng = []
    hui = []

    if _is_chong(day_b, year_b):
        zheng.append("日支{}冲岁支{}".format(day_b, year_b))
    if _ke(day_s, year_s):
        zheng.append("日干{}剋岁干{}".format(day_s, year_s))
    if _ke(year_s, day_s):
        zheng.append("岁干{}剋日干{}（太岁犯日）".format(year_s, day_s))
    if dayun_step is not None:
        ds = dayun_step["ganzhi"][0]
        db = dayun_step["ganzhi"][1]
        if _is_chong(db, year_b):
            zheng.append("运支{}冲岁支{}".format(db, year_b))
        if _ke(ds, year_s):
            zheng.append("运干{}剋岁干{}".format(ds, year_s))

    # 刑：YH-P-007 例只列寅巳申三刑，按全组俱见检
    all_branches = [p["branch"] for p in chart["pillars"]] + [year_b]
    if dayun_step is not None:
        all_branches.append(dayun_step["ganzhi"][1])
    if {"寅", "巳", "申"} <= set(all_branches):
        zheng.append("寅巳申三刑俱见")

    # 晦（合/牵制）
    if _is_liuhe(day_b, year_b):
        hui.append("日支{}合岁支{}".format(day_b, year_b))
    if _is_wuhe(day_s, year_s):
        hui.append("日干{}合岁干{}".format(day_s, year_s))
    if dayun_step is not None and _is_wuhe(dayun_step["ganzhi"][0], year_s):
        hui.append("运干{}合岁干{}".format(dayun_step["ganzhi"][0], year_s))

    for z in zheng:
        checks.append({"desc": "征象", "result": z, "evidence": "YH-P-007“冲剋太岁曰征”"})
    for h in hui:
        checks.append({"desc": "晦象", "result": h, "evidence": "YH-P-007“合太岁曰晦”"})
    if not checks:
        checks.append({"desc": "检索结果", "result": "未见征、晦象", "evidence": "YH-P-007"})

    if zheng:
        status = "triggered"
        conclusion = "征象：{}。原文：但看八字有无救助（本节未给全救助判据，须与太岁/制化诸条合参）。".format("；".join(zheng))
    elif hui:
        status = "triggered"
        conclusion = "晦象：{}。原文：主晦气，一年反覆、欲速不达。".format("；".join(hui))
    else:
        status = "not_triggered"
        conclusion = "未见征、晦。"
    return _trace(
        "R-ZT-01", "征太岁 / 晦", ["YH-A-007"], ["YH-P-007"],
        status,
        {"日柱": day_s + day_b, "流年": liunian_gz, "大运": None if dayun_step is None else dayun_step["ganzhi"]},
        checks, conclusion,
        [{"passage_id": "YH-P-007", "quote": "日干支冲剋太岁曰征，运支干伤冲太岁亦曰征，太岁干支冲日干支者亦曰征；但看八字有无救助。"},
         {"passage_id": "YH-P-007", "quote": "日干支合太岁干支曰晦。"}],
        notes="寅巳申三刑以外之刑组（丑戌未、子卯、自刑）此篇未列，未纳入；亥未拱木合局判据缺失，原文命例中的“辛未运合木局”断言不自行成立。",
    )


def rule_dayun(chart, dayun_data, liunian_gz, liunian_year, birth_year):
    if dayun_data is None:
        return _trace("R-DY-01", "大运结构", ["YH-A-009"], ["YH-P-008", "YH-P-081"],
                      "skipped", {}, [{"desc": "输入", "result": "未计算大运"}], "未执行。", [])
    checks = []
    sa = dayun_data["start"]
    checks.append({"desc": "起运", "result": "{}（{}，方向{}）".format(
        sa["start_age_desc"], sa["anchor"], "顺行" if sa["direction"] == 1 else "逆行"),
        "evidence": "YH-P-081“一辰十载、三日为年”；方向=通行排盘法"})
    jie_mu = []
    for st in dayun_data["steps"]:
        if st["jie_mu"]:
            jie_mu.append("{}运（{}岁起）：{}".format(
                st["ganzhi"], st["start_age"], "；".join(st["jie_mu"])))
    if jie_mu:
        checks.append({"desc": "交运接木", "result": "；".join(jie_mu),
                       "evidence": "YH-P-008“交运同接木”“转角接木”"})

    conflicts = []
    if liunian_gz and liunian_year:
        current_step = dayun_data.get("current_step")
        split = dayun_data.get("annual_segments")
        if not split or split.get("公历年") != liunian_year:
            # 既可直接接收 dayun_full，也可复用旧运表。相同干支六十年后仍须重算。
            current_step, split = dayun.annual_context(chart["solar"], dayun_data["steps"], liunian_year)
        ranges = ["{}运约{}天".format(p["大运"], p["交集天数"]) for p in split["运段"]]
        if split["已排运限外天数"]:
            ranges.append("已排运限外约{}天，不补运".format(split["已排运限外天数"]))
        checks.append({"desc": "立春年分段", "result": "、".join(ranges), "evidence": split["约定"]})
        if current_step:
            checks.append({"desc": "当年大运", "result": "{}（{}–{}岁），岁运关系仅适用于该运段".format(
                current_step["ganzhi"], current_step["start_age"], current_step["end_age"]),
                "evidence": split["选运方式"]})
            ds, db = current_step["ganzhi"][0], current_step["ganzhi"][1]
            ys, yb = liunian_gz[0], liunian_gz[1]
            related = []
            if _is_chong(db, yb):
                related.append("运支{}与岁支{}相冲".format(db, yb))
            if _ke(ds, ys):
                related.append("运干{}剋岁干{}".format(ds, ys))
            if _ke(ys, ds):
                related.append("岁干{}剋运干{}".format(ys, ds))
            if related:
                conflicts.append({
                    "issue": "；".join(related),
                    "interpretation_A": "“大运不宜与太岁相剋、相冲者凶”（YH-P-008）",
                    "interpretation_B": "“岁冲剋运者吉；运剋岁者凶，格局不吉者死”（YH-P-008）",
                    "adjudication": "并列保存：原文内部两说取向相左，未裁唯一结论（见 YH-P-008 歧义栏）。",
                })
                checks.append({"desc": "岁运关系", "result": "；".join(related) + "（两说并列）",
                               "evidence": "YH-P-008"})

    status = "conflict" if conflicts else "triggered"
    conclusion = "大运结构已列出（运重支、岁重干；接木为结构警示，不单独生成吉凶）。"
    if conflicts:
        conclusion += "岁运冲剋检出，按原文并存两说并列输出。"
    return _trace(
        "R-DY-01", "大运结构（起运与接木、岁运关系）", ["YH-A-009"], ["YH-P-008", "YH-P-081"],
        status,
        {"月柱": chart["pillars"][1]["ganzhi"]},
        checks, conclusion,
        [{"passage_id": "YH-P-008", "quote": "子平之法，大运看支，岁君看干，交运同接木。"},
         {"passage_id": "YH-P-008", "quote": "丑运交寅，辰交巳，未交申，戌交亥，此乃转角接木。"},
         {"passage_id": "YH-P-081", "quote": "运行则一辰十载。折除乃三日为年。"}],
        conflicts=conflicts,
        notes="接木仅警示；‘格局凶者死，格局善者灾’依赖格局判定，本批尚未实现。",
    )


def rule_shishen_structure(chart):
    """R-SS-01 十神结构诊断（P2）：伤官见官、官杀混杂、七杀制伏、成败结构提示。"""
    st = shishen_profile.analyze_static(chart)
    shang = st["shang"]
    mix = st["mix"]
    sha = st["sha"]
    hints = st["hints"]["hints"]

    checks = []
    # 伤官
    if shang["伤官存在"]:
        if shang["伤官见官"]:
            checks.append({"desc": "伤官见官", "result": "伤官与正官并见（原文主凶；五行诗诀有例外）",
                           "evidence": "YH-P-013"})
        else:
            j = "是" if shang["伤尽_口径去官杀"] else ("仅去正官" if shang["伤尽_口径去正官"] else "否")
            checks.append({"desc": "伤尽判定", "result": "伤尽(去官杀口径)={}；见财={}；分区={}".format(
                j, shang["见财"], shang["伤官五行分区"]), "evidence": "YH-P-013"})
    # 官杀
    checks.append({"desc": "官杀诊断", "result": "{}：正官{}、七杀{}（合计{}）；{}".format(
        mix["分类"], mix["正官"], mix["七杀"], mix["官杀合计"],
        "官星太过候选" if mix["太过候选"] else "未及太过阈值"), "evidence": "YH-P-018/021/022"})
    # 七杀制伏
    if sha.get("七杀存在"):
        checks.append({"desc": "七杀制伏", "result": "制伏要素：{}；忌：{}".format(
            "、".join(sha["制伏要素"]) or "无", "、".join(sha["忌神"]) or "无"),
            "evidence": "YH-P-019/020"})
    # 结构提示
    for h in hints:
        checks.append({"desc": "结构提示：" + h["name"], "result": h["detail"],
                       "evidence": "、".join(h["passages"])})

    passage_set = {"YH-P-013", "YH-P-015", "YH-P-016", "YH-P-017", "YH-P-018",
                   "YH-P-019", "YH-P-020", "YH-P-021", "YH-P-022", "YH-P-023", "YH-P-024"}
    triggered = shang["伤官见官"] or mix["混杂"] or mix["太过候选"] or bool(hints) or sha.get("七杀存在")
    conclusion = "十神结构：" + mix["分类"] + "；"
    if shang["伤官见官"]:
        conclusion += "伤官见官；"
    if sha.get("七杀存在"):
        conclusion += "七杀制伏要素{}项；".format(sha["制伏数"])
    if hints:
        conclusion += "提示：" + "、".join(h["name"] for h in hints) + "。"
    else:
        conclusion += "无突出结构张力。"
    return _trace(
        "R-SS-01", "十神结构诊断（伤官/官杀/七杀/成败）",
        ["YH-A-010", "YH-A-011", "YH-A-012", "YH-A-013", "YH-A-015"],
        sorted(passage_set),
        "triggered" if triggered else "not_triggered",
        {"日主": chart["day_master"]["stem"]},
        checks, conclusion,
        [{"passage_id": "YH-P-013", "quote": "伤官见官，为祸百端。"},
         {"passage_id": "YH-P-022", "quote": "官星要纯，不要杂……混杂为杀，以伤其身。"},
         {"passage_id": "YH-P-020", "quote": "有制伏则为偏官，无制伏则为七杀。"}],
        notes="本规则只做结构共存判定，不落身旺衰/富贵贫贱/生死结论；财印/食枭等张力并列保存。",
    )


def rule_day_shensha(chart):
    """R-SZ-01 日柱/时柱神煞（日刃/日贵/日德/魁罡/金神/七日主杀）。"""
    res = shensha_day.locate_day_shensha(chart["pillars"], chart)
    checks = []
    for h in res["hits"]:
        checks.append({"desc": "神煞命中：" + h["name"], "result": "{}（{}）".format(
            h["pillar"], h["note"]), "evidence": h["ref"]})
    if not res["hits"]:
        checks.append({"desc": "神煞检索", "result": "日柱{}未见日刃/日贵/日德/魁罡；时柱未见金神".format(
            res["day_gz"]), "evidence": "YH-P-027~031"})
    for m in res["mutual_aversion"]:
        checks.append({"desc": "互忌", "result": m, "evidence": "YH-P-029/030"})
    if res["jin_shen_note"]:
        checks.append({"desc": "金神火水", "result": res["jin_shen_note"], "evidence": "YH-P-031"})

    status = "triggered" if res["hits"] else "not_triggered"
    names = "、".join(h["name"] for h in res["hits"]) or "无"
    conclusion = "日柱与时柱神煞：{}。".format(names)
    if res["mutual_aversion"]:
        conclusion += "互忌：" + "、".join(res["mutual_aversion"]) + "。"
    return _trace(
        "R-SZ-01", "日柱/时柱神煞（日刃/日贵/日德/魁罡/金神）",
        ["YH-A-014"],
        ["YH-P-027", "YH-P-028", "YH-P-029", "YH-P-030", "YH-P-031", "YH-P-020"],
        status,
        {"日柱": res["day_gz"], "时柱": res["hour_gz"]},
        checks, conclusion,
        [{"passage_id": "YH-P-027", "quote": "日刃有戊午、丙午、壬子也。"},
         {"passage_id": "YH-P-030", "quote": "夫魁罡者有四：壬辰、庚戌、戊戌、庚辰日是也。"},
         {"passage_id": "YH-P-031", "quote": "夫金神者，止有三时：癸酉、己巳、乙丑。"}],
        notes="静态识别；吉凶须合全局，不单独断。日贵昼夜贵对应表缺失，未实现。",
    )


def rule_body_nature(chart):
    """R-BN-01 疾病脏腑映射与性情禀性（YH-A-016 / YH-A-017）。"""
    dz = body_nature.disease_candidates(chart)
    nx = body_nature.nature_candidates(chart)
    checks = []
    for c in dz["candidates"]:
        checks.append({"desc": "疾病候选：" + c["kind"], "result": "{}行→{}（{}）".format(
            c["五行"], c["脏腑"], c["部位"]), "evidence": "YH-P-009"})
    for row in nx["各行性情"]:
        if row["性情"].startswith(("太过", "不及")):
            checks.append({"desc": "性情：" + row["五行"], "result": row["性情"], "evidence": "YH-P-010"})
    checks.append({"desc": "日主性情", "result": "主德={}；{}（r={}）".format(
        list(nx["主德"].values())[0], nx["日主强弱"]["倾向"], nx["日主强弱"]["r"]),
        "evidence": "YH-P-010"})
    concl = "疾病倾向：{}行受克最重→{}；性情主德{}。".format(
        dz["candidates"][0]["五行"], dz["candidates"][0]["脏腑"],
        list(nx["主德"].values())[0])
    return _trace(
        "R-BN-01", "疾病脏腑映射与性情禀性",
        ["YH-A-016", "YH-A-017"], ["YH-P-009", "YH-P-010"],
        "triggered", {"日主": chart["day_master"]["stem"]},
        checks, concl,
        [{"passage_id": "YH-P-009", "quote": "取伤重者而断之；五行干支太旺、不及俱病。"},
         {"passage_id": "YH-P-010", "quote": "木曰曲直……主仁……太过则折……不及少仁。"}],
        notes="脏腑/部位/性情为原文类比映射；病机与旺衰为启发式候选，不作医学诊断。",
    )


def rule_liuqin(chart, gender="M"):
    """R-LQ-01 六亲配属与受克（YH-A-018）。"""
    res = liuqin.liuqin_profile(chart, gender)
    checks = []
    visible = [r for r in res["general"] if r["可见"]]
    checks.append({"desc": "配属口径", "result": res["配属口径"], "evidence": "YH-P-032"})
    checks.append({"desc": "可见六亲星", "result": "、".join(
        "{}({})".format(r["十神"], r["六亲"]) for r in visible) or "无",
        "evidence": "YH-P-032"})
    profile = shishen_profile.build_profile(chart)
    levels = []
    for r in visible:
        star = r["十神"]
        counts = shishen_profile.star_presence(profile, "偏官" if star == "七杀" else star)
        levels.append(star + "=" + "/".join(k for k in ("透干", "本气", "中气", "余气") if counts[k]))
    checks.append({"desc": "六亲星可见层次", "result": "、".join(levels) or "无",
                   "evidence": "YH-A-019（仅位次，不据次数断旺衰）"})
    for k in res["受克候选"]:
        checks.append({"desc": "受克候选", "result": k["rule"], "evidence": k["evidence"]})
    for t in res["对照标记"]:
        checks.append({"desc": "口径对照", "result": t, "evidence": "YH-P-000/032"})
    concl = "六亲配属（{}）：可见星{}。".format(
        res["配属口径"], "、".join(r["十神"] for r in visible) or "无")
    if res["受克候选"]:
        concl += "受克候选：" + "；".join(k["rule"] for k in res["受克候选"]) + "。"
    return _trace(
        "R-LQ-01", "六亲配属与受克（总篇）",
        ["YH-A-018", "YH-A-019"], ["YH-P-032", "YH-P-000", "YH-P-002"],
        "triggered" if (visible or res["受克候选"]) else "not_triggered",
        {"性别": gender},
        checks, concl,
        [{"passage_id": "YH-P-032", "quote": "正印正母；偏财是父……七杀是男；正官是女……"},
         {"passage_id": "YH-P-032", "quote": "印綬见财，剋母及祖母也……"}],
        notes="受克为定性候选；子女配属多套口径并列；应期属岁运；合化‘不正’未实现。",
    )


def rule_nvming(chart, gender="M"):
    """R-NV-01 女命取象与格局（YH-A-020）。"""
    res = nvming.nvming_profile(chart, gender)
    checks = []
    checks.append({"desc": "配属口径", "result": res["配属口径"], "evidence": "YH-P-040"})
    checks.append({"desc": "官杀", "result": "正官{}、七杀{}、合计{}".format(
        res["正官"], res["七杀"], res["官杀合计"]), "evidence": "YH-P-043"})
    checks.append({"desc": "财印食伤比", "result": "财{}、印{}、食神{}、伤官{}、比劫{}".format(
        res["财"], res["印"], res["食神"], res["伤官"], res["比劫"]), "evidence": "YH-P-045/046"})
    for c in res["cues"]:
        checks.append({"desc": "女命口径：" + c["rule"], "result": c["rule"], "evidence": c["evidence"]})
    for t in res["对照标记"]:
        checks.append({"desc": "口径对照", "result": t, "evidence": "YH-P-032/039"})
    triggered = bool(res["cues"])
    concl = "女命取象（{}）：官杀合计{}；命中口径{}项。".format(
        res["配属口径"], res["官杀合计"], len(res["cues"]))
    if res["cues"]:
        concl += "候选：" + "；".join(c["rule"] for c in res["cues"]) + "。"
    return _trace(
        "R-NV-01", "女命取象与格局",
        ["YH-A-020"], ["YH-P-040", "YH-P-041", "YH-P-042", "YH-P-043", "YH-P-044", "YH-P-045", "YH-P-046"],
        "triggered" if triggered else "not_triggered",
        {"性别": gender},
        checks, concl,
        [{"passage_id": "YH-P-040", "quote": "取官为夫，为福星；财旺生官，则夫纳福。"},
         {"passage_id": "YH-P-043", "quote": "官杀胜而无制伏，不为娼妓，定作尼姑。"}],
        notes="贵贱格为候选；‘淫贱/孤寒’属类比不落现实身份；旺衰为启发式层。",
    )


def rule_geju_life_death(chart, liunian_gz=None, dayun_gz=None):
    """R-GJ-01 格局生死引用与岁运引发（YH-A-021/032）。"""
    res = geju_life_death.geju_life_death(chart, liunian_gz, dayun_gz)
    checks = []
    for r in res["原局病根"]:
        checks.append({"desc": "原局条件线索：" + r["病根"], "result": "{}；救应线索：{}；待证：{}".format(
            r["判"], r["救"] or "—", "、".join(r["待证条件"])), "evidence": r["evidence"]})
    checks.append({"desc": "岁运触发", "result": res["岁运触发"]["状态"], "evidence": "YH-P-083/YH-A-032"})
    for d in res["岁运触发"].get("引动病根", []):
        origin = d.get("源", "岁运") + d.get("干支", "")
        checks.append({"desc": "岁运引动：" + d["病根"], "result": "{}见{}；{}".format(
            origin, "、".join(d["引动岁运十神"]) or "冲合", d["级别"]), "evidence": d["basis"]})
    scope = res["岁运触发"].get("印绶死绝对照", {})
    if scope.get("阶段") and any(row["印干长生"] for row in scope["阶段"]):
        for row in scope["阶段"]:
            checks.append({"desc": "死绝对象对照：" + row["源"] + row["干支"],
                           "result": "日主{}；印干{}".format(row["日主长生"], "、".join(
                               p["干"] + p["长生"] for p in row["印干长生"])),
                           "evidence": "YH-P-023/066/083（主语待辨）"})
        checks.append({"desc": "财运与死绝并见", "result": "；".join(
            label + "：" + ("、".join(k for k, v in scope[label].items() if v) or "未见")
            for label in ("日主口径", "印干口径")) + "；取印、阶段及救应欠定",
            "evidence": "YH-P-023/083（竞争读法）"})
    ch = res["岁运触发"].get("岁运冲合", {})
    if ch.get("六冲") or ch.get("六合"):
        checks.append({"desc": "岁运冲合", "result": "冲：{}；合：{}".format(
            "、".join(ch.get("六冲", [])) or "—", "、".join(ch.get("六合", [])) or "—"),
            "evidence": "YH-A-025"})
    if not res["原局病根"]:
        checks.append({"desc": "原局病根", "result": "本组结构检索未命中，不代表无病根", "evidence": "YH-P-083"})
    triggered = bool(res["原局病根"]) or bool(res["岁运触发"].get("引动病根"))
    concl = "格局生死引用：原典结构线索{}项，非实际病根。".format(len(res["原局病根"]))
    if res["原局病根"]:
        concl += "；".join(r["病根"] for r in res["原局病根"]) + "。"
    dong = res["岁运触发"].get("引动病根", [])
    if dong:
        concl += "岁运结构匹配{}项（{}），实际引动待证。".format(len(dong), "、".join(d["级别"] for d in dong))
    else:
        concl += "岁运未检出引动。" if liunian_gz or dayun_gz else "未提供岁运。"
    arrivals = [d for d in dong if d.get("财位")]
    if arrivals:
        concl += "、".join(d["源"] + d["干支"] + d["级别"] for d in arrivals) + "。"
    trace = _trace(
        "R-GJ-01", "格局生死引用与岁运引发",
        ["YH-A-021", "YH-A-032"], ["YH-P-023", "YH-P-066", "YH-P-082", "YH-P-083"],
        "triggered" if triggered else "not_triggered",
        {"日主": chart["day_master"]["stem"], "流年": liunian_gz, "大运": dayun_gz},
        checks, concl,
        [{"passage_id": "YH-P-083", "quote": "印綬见财，行财运、又兼死绝，必入黄泉；如柱有比肩，庶几有解。"},
         {"passage_id": "YH-P-066", "quote": "艮（寅）生丙而遇鸡（酉）死"},
         {"passage_id": "YH-P-023", "quote": "最怕四柱中岁运临财乡，以伤其印。"}],
        notes="仅复核古籍的组合条件，岁运引动为推导，不输出个人风险等级或生死疾病预测。",
    )
    trace["wealth_arrivals"] = arrivals
    return trace


def rule_cong_ge(chart):
    """R-CG-01 从格弃命与专旺（YH-A-029）。"""
    res = congrong.cong_ge(chart)
    checks = [{"desc": "无根判定", "result": "{}（依据：{}；生扶{}）".format(
        "无根" if res["无根判定"]["无根"] else "有根", res["无根判定"]["依据"],
        res["无根判定"]["生扶计数"]), "evidence": "YH-P-077/078"}]
    root = res["无根判定"]
    checks.append({"desc": "藏干根支", "result": "、".join(
        qi + "根支=" + ("".join(root[qi + "根支"]) or "无") for qi in shishen_profile.QI_LEVELS),
        "evidence": "YH-P-002（成员，气位及取根为推导）"})
    for c in res["从格候选"]:
        cond = c.get("会财", c.get("会杀", ""))
        extra = ""
        if "制杀" in c:
            extra = "；" + c["制杀"]
        checks.append({"desc": "从格候选：" + c["格"],
                       "result": "{}；旧结构门槛通过={}{}；实际成从欠定；{}".format(cond, c.get("成立"), extra, c["忌喜"]),
                       "evidence": c["evidence"]})
    for z in res.get("专旺候选", []):
        checks.append({"desc": "专旺候选：" + z["格"], "result": "{}；结构条件={}".format(
            z["局"], z["成立"]), "evidence": z["evidence"]})
    for ge, st in res["从格三态"].items():
        status = {"成立": "旧结构门槛通过", "不成立": "旧检索门槛未通过"}.get(st["状态"], st["状态"])
        checks.append({"desc": "从格：" + ge, "result": "{}（{}）".format(status, st["因"]),
                       "evidence": "YH-P-078/092（推导）"})
        checks.append({"desc": "会局必要读法：" + ge, "result": st["会局必要读法"],
                       "evidence": "YH-A-023（与 YH-A-029 成势读法对照）"})
    for p in res.get("根局并见", []):
        checks.append({"desc": "从格待辨：" + p["格"] + "·" + p["项"], "result": p["判"], "evidence": p["evidence"]})
    for p in res["破格项"]:
        checks.append({"desc": "破格：" + p.get("格", "") + "·" + p["项"], "result": p["判"], "evidence": p["evidence"]})
    for p in res.get("专旺破格项", []):
        checks.append({"desc": "专旺条件不满足：" + p["格"] + "·" + p["项"], "result": p["判"], "evidence": p["evidence"]})
    for field, label in (("专旺观察项", "专旺观察"), ("专旺待辨项", "专旺待辨")):
        for p in res.get(field, []):
            checks.append({"desc": label + "：" + p["格"] + "·" + p["项"],
                           "result": p["判"], "evidence": p["evidence"]})
    established = [c["格"] for c in res["从格候选"] if c["成立"]]
    pending = [ge for ge, st in res["从格三态"].items()
               if st["状态"] in ("条件不足", "破格主凶")]
    status = ("triggered" if established or res["专旺候选"] else
              "indeterminate" if pending else "not_triggered")
    concl = "从格/专旺结构检索：{}；实际成从欠定。".format("无根" if root["无根"] else "有根")
    if established:
        concl += "从格候选：" + "、".join(established) + "。"
    pending_names = [c["格"] for c in res["从格候选"] if not c["成立"]]
    if pending_names:
        concl += "从格候选（待证）：" + "、".join(pending_names) + "。"
    if pending:
        concl += "欠定：" + "、".join(pending) + "。"
    if res.get("专旺候选"):
        concl += "专旺候选：" + "、".join(z["格"] for z in res["专旺候选"]) + "。"
    if res.get("专旺破格项"):
        concl += "专旺原文条件不满足项见下（非最终破格）。"
    if res.get("专旺待辨项"):
        concl += "专旺作用资格仍欠定，见待辨项。"
    return _trace(
        "R-CG-01", "从格弃命与专旺",
        ["YH-A-023", "YH-A-029"], ["YH-P-002", "YH-P-077", "YH-P-078", "YH-P-080", "YH-P-092"],
        status,
        {"日主": chart["day_master"]["stem"]},
        checks, concl,
        [{"passage_id": "YH-P-078", "quote": "弃命从财，须要会财。弃命从杀，须要会杀。"},
         {"passage_id": "YH-P-092", "quote": "假如乙日見辰戌丑未，財神極旺，乙木四柱無依，則捨而從之"}],
        conflicts=[{"issue": msg, "adjudication": "并列待考"}
                   for msg in congrong.pattern_conflicts(chart, res)],
        notes=res["note"] + " YH-A-023 仅对照会局门槛，不叠加第二次判格。",
    )


def rule_yueling_tigang(chart):
    """R-YL-01 月令与提纲口径（YH-A-024）。"""
    month = chart["pillars"][1]
    dm = chart["day_master"]["stem"]
    dm_elem = rel.ELEM_OF_GAN[dm]
    m_branch = month["branch"]
    m_elem = rel.ELEM_OF_ZHI[m_branch]
    # 月令与日主关系
    rel_name = None
    if rel.ELEM_OF_GAN[dm] == m_elem:
        rel_name = "月支五行同我（比劫；实际得令另辨）"
    elif rel.SHENG[m_elem] == dm_elem:
        rel_name = "月支五行生我（印；实际得令另辨）"
    elif rel.KE[m_elem] == dm_elem:
        rel_name = "月支五行克我（官杀；实际得令另辨）"
    elif rel.KE[dm_elem] == m_elem:
        rel_name = "月支五行为我所克（财；实际得令另辨）"
    elif rel.SHENG[dm_elem] == m_elem:
        rel_name = "月支五行为我所生（食伤；实际得令另辨）"
    checks = [{"desc": "月令为提纲", "result": "月令{}，日主{}，关系：{}".format(m_branch, dm, rel_name),
               "evidence": "YH-P-047“天时月令号提纲”"}]
    # 月令藏干透出（元有/元无）
    visible = {p["stem"] for p in chart["pillars"] if not p["stem_is_day_master"]}
    tou = [h["stem"] for h in month["hidden"] if h["stem"] in visible]
    checks.append({"desc": "元有/元无", "result": "月令藏干透出：{}".format("、".join(tou) or "无（元无）"),
                   "evidence": "YH-P-047“元有元无旺重举”"})
    prof = shishen_profile.build_profile(chart)
    guan = prof["counts"].get("正官", {}).get("total", 0)
    sha = prof["counts"].get("偏官", {}).get("total", 0)
    # 纯杂据存在数，露藏据年、月、时三干。两者分别报告。
    chun = []
    if guan and sha:
        chun.append("官杀并见")
    for star, label in (("正官", "官"), ("偏官", "杀")):
        counts = prof["counts"].get(star, {})
        if counts.get("stem"):
            chun.append("露" + label)
        elif counts.get("hidden"):
            chun.append("藏" + label)
    checks.append({"desc": "官星纯杂", "result": "正官{}、七杀{}：{}".format(
        guan, sha, "；".join(chun) or "无官杀"), "evidence": "YH-P-047"})
    ctx = chart["calendar_ctx"].get("jie_ctx") or {}
    mid = ctx.get("zhongqi") or {}
    depth = qi_tendency.month_depth(ctx)
    # Use the exact JD comparison; a cached display flag may be absent or stale.
    position = (mid["name"] + depth["中气位置"]
                if mid.get("name") and depth.get("中气位置") in ("前", "后") else "中气前后欠定")
    qi = "、".join(h["qi"] + h["stem"] for h in month["hidden"])
    checks.append({"desc": "节气深浅", "result": "{}，{}。司权强弱另考".format(position, qi),
                   "evidence": "YH-P-086（酉月例），气位取 YH-A-002 推导"})
    # 日主与月藏干分别列季节趋势，不以一个日主趋势覆盖所有用神。
    stems = list(dict.fromkeys([dm] + [h["stem"] for h in month["hidden"]]))
    trends = [qi_tendency.seasonal_hypothesis(g, m_branch, changsheng.stage) for g in stems]
    checks.append({"desc": "月内实际时间", "result": (
        "节后{:.4f}日，距下节{:.4f}日；进度{:.2%}（时间比例，非气强度）".format(
            depth["节后日数"], depth["距下节日数"], depth["月内进度"])
        if depth["状态"] == "已计算" else "出生时刻或节界欠定"),
        "evidence": "YH-P-050/051/076（浅深；精确时间为历法事实）"})
    checks.append({"desc": "进退气竞争读法", "result": "；".join(
        "{}：{}、{}".format(x["干"], x["长生"], x["四季趋势"]) for x in trends),
        "evidence": "YH-P-081/076（原文原则；四季映射为假说，非旺衰）"})
    concl = "月令提纲：{}；{}。".format(rel_name, "；".join(chun) or "无官杀")
    trace = _trace(
        "R-YL-01", "月令与提纲（原典口径）",
        ["YH-A-024", "YH-A-026"], ["YH-P-047", "YH-P-086", "YH-P-050", "YH-P-051", "YH-P-076", "YH-P-081"],
        "triggered",
        {"日主": dm, "月令": m_branch},
        checks, concl,
        [{"passage_id": "YH-P-047", "quote": "天时月令号提纲，元有元无旺重举。"},
         {"passage_id": "YH-P-047", "quote": "月令虽逢建禄，切忌会杀为凶。"}],
        notes="月内时间比例不是司权强度；四季趋势是竞争假说，不作取格或强弱裁决。固定用事日数待考。",
    )
    trace["month_depth"] = depth
    trace["seasonal_tendency"] = trends
    return trace



def rule_yongshen_guard(chart):
    """R-YS-01 八字撮要法与用神护持（YH-A-022，结构候选）。"""
    prof = shishen_profile.build_profile(chart)

    def n(x):
        x = {"七杀": "偏官", "倒食": "偏印", "枭神": "偏印"}.get(x, x)
        return prof["counts"].get(x, {}).get("total", 0)

    guan, sha = n("正官"), n("偏官")
    cai = n("正财") + n("偏财")
    yin = n("正印") + n("偏印")
    shi, shang = n("食神"), n("伤官")
    bijie = n("比肩") + n("劫财")
    checks = []
    # 护用候选：用神是否被伤破
    if guan > 0 and (n("伤官") > 0 or sha > 0):
        checks.append({"desc": "用神官被伤", "result": "正官见伤官/七杀（YH-P-082 用之官不可伤）", "evidence": "YH-P-082"})
    if cai > 0 and bijie > 0:
        checks.append({"desc": "用神财被劫", "result": "财见比劫（用之财不可劫）", "evidence": "YH-P-082"})
    if yin > 0 and cai > 0:
        level = shishen_profile.visibility_level(shishen_profile.star_presence(prof, "正财", "偏财"))
        checks.append({"desc": "用印见财", "result": "财仅中余气，破印欠定" if level == "zhong_yu"
                       else "若用印，见财须辨是否破印", "evidence": "YH-P-082/088"})
    if shi and n("偏印"):
        checks.append({"desc": "用食见倒食", "result": "若用食神，偏印夺食须辨",
                       "evidence": "YH-P-088"})
    # 制杀
    if sha > 0:
        zhi = []
        if shi > 0:
            zhi.append("食神制")
        if yin > 0:
            zhi.append("印化")
        checks.append({"desc": "七杀须要制", "result": "制杀要素：{}（制伏太过反为凶，阈值未量化）".format(
            "、".join(zhi) or "无"), "evidence": "YH-P-082"})
    # 刃冲宜合
    if chart.get("yang_ren", {}).get("hits"):
        checks.append({"desc": "阳刃", "result": "阳刃怕冲，宜合迎", "evidence": "YH-P-082"})
    triggered = len(checks) > 0
    concl = "撮要法护用：检出{}项用神护持/互制条件。".format(len(checks))
    return _trace(
        "R-YS-01", "八字撮要法与用神护持",
        ["YH-A-022", "YH-A-030"], ["YH-P-082", "YH-P-081", "YH-P-047", "YH-P-066", "YH-P-088"],
        "triggered" if triggered else "not_triggered",
        {"日主": chart["day_master"]["stem"]},
        checks, concl,
        [{"passage_id": "YH-P-082", "quote": "用之为官，不可伤……七杀须要制，制伏太过反为凶。"}],
        notes="YH-A-030 在此仅取印畏财、食忌倒食。制伏太过阈值未量化。",
    )


def rule_heju(chart, extra_zhi=None):
    """R-HJ-01 刑冲会合判据（YH-A-025，依据明本卷一·卷五）。"""
    hj = heju.heju_profile(chart, extra_zhi)
    checks = []
    if hj["三合"]:
        checks.append({"desc": "三合全字结构", "result": "；".join(
            "{}{}·{}；实际成破欠定".format(s["局"], s["五行"], "旧无冲门槛通过" if s["成局"] else "旧无冲门槛未通过:" + s["受破"])
            for s in hj["三合"]), "evidence": "YH-P-085"})
    if hj["三会"]:
        checks.append({"desc": "三会方局", "result": "；".join(
            "{}{}·{}；实际成破欠定".format(s["局"], s["五行"], "旧无冲门槛通过" if s["成局"] else "旧无冲门槛未通过:" + s["受破"])
            for s in hj["三会"]), "evidence": "YH-P-092"})
    if hj["半合待考"]:
        checks.append({"desc": "半合/拱合", "result": "；".join(x["近似"] for x in hj["半合待考"]) + "（待考）",
                       "evidence": "YH-P-085"})
    if hj["六合"]:
        checks.append({"desc": "六合", "result": "；".join(x["合"] for x in hj["六合"]), "evidence": "YH-P-085"})
    if hj["六冲"]:
        checks.append({"desc": "六冲", "result": "；".join(x["冲"] for x in hj["六冲"]), "evidence": "YH-P-085"})
    if hj["三刑"]:
        checks.append({"desc": "三刑", "result": "；".join("{}({})".format(x["刑"], x["名"]) for x in hj["三刑"]),
                       "evidence": "YH-P-085"})
    if hj["六害"]:
        checks.append({"desc": "六害", "result": "；".join(x["害"] for x in hj["六害"]), "evidence": "YH-P-085"})
    if hj["会局关系"]:
        checks.append({"desc": "会局关系", "result": "；".join(
            "{}({})".format(x["局"], x["关系"]) for x in hj["会局关系"]), "evidence": "YH-P-085"})
    triggered = len(checks) > 0
    # 结论须反映「成局/受破」真实状态，不可仅列 desc（旧版把受破局笼统称『结成局』，属状态传递缺陷）
    parts = []
    for s in hj["三合"] + hj["三会"]:
        tail = "旧无冲门槛通过" if s["成局"] else "旧无冲门槛未通过（受破仅旧口径：{}）".format(s["受破"])
        tail += "（无冲门槛属推导）；实际成破欠定"
        parts.append("{}{}·{}".format(s["局"], s["五行"], tail))
    if hj["六合"]:
        parts.append("六合：" + "、".join(x["合"] for x in hj["六合"]))
    if hj["六冲"]:
        parts.append("六冲：" + "、".join(x["冲"] for x in hj["六冲"]))
    if hj["三刑"]:
        parts.append("三刑：" + "、".join(x["刑"] for x in hj["三刑"]))
    if hj["六害"]:
        parts.append("六害：" + "、".join(x["害"] for x in hj["六害"]))
    concl = "刑冲会合：{}。".format("；".join(parts) or "无")
    return _trace(
        "R-HJ-01", "刑冲会合判据（明本卷一·卷五）",
        ["YH-A-025"], ["YH-P-085", "YH-P-091", "YH-P-092"],
        "triggered" if triggered else "not_triggered",
        {"日主": chart["day_master"]["stem"]},
        checks, concl,
        [{"passage_id": "YH-P-085", "quote": "寅午戌结成火局，巳酉丑会成金局，亥卯未会成木局，申子辰会成水局。"},
         {"passage_id": "YH-P-092", "quote": "炎上格……寅午戌全或巳午未全；潤下格……申子辰全或亥子丑全。"}],
        notes="严格读法要求三字全且无冲。C-YH-006 丑未相冲仍论金局，冲是否使全局失效待考。半合、拱合待考。",
    )


def rule_huagi(chart):
    """R-HG-01 化气格（YH-A-028，依据 M 卷三·论造化气）。"""
    res = huagi.huagi_profile(chart)
    checks = []
    for c in res["化气候选"]:
        checks.append({"desc": "化合：" + c["合"], "result": "化{}；月令{}；得令={}；{}".format(
            c["化出五行"], c["月令五行"], c["得令"],
            c["化合状态"]), "evidence": "YH-P-090/052"})
        comp = c["竞争条件"]
        if comp["原文排除线索"] or comp["其他竞争待辨"]:
            checks.append({"desc": "化合竞争：" + c["合"],
                           "result": "；".join(comp["原文排除线索"]) or
                           "其他竞争载体待辨，非已确认真化",
                           "evidence": "YH-P-052（化象示例）"})
    if not res["化气候选"]:
        checks.append({"desc": "化气", "result": "日干与月/时干无五合，不入化气格", "evidence": "YH-P-090"})
    triggered = bool(res["化气候选"])
    concl = "化气格：{}{}。".format(
        "候选 " if triggered else "无",
        "、".join(c["合"] for c in res["化气候选"]) if triggered else "（无五合）")
    return _trace(
        "R-HG-01", "化气格（造化气）",
        ["YH-A-028"], ["YH-P-090", "YH-P-052", "YH-P-059"],
        "triggered" if triggered else "not_triggered",
        {"日主": chart["day_master"]["stem"]},
        checks, concl,
        [{"passage_id": "YH-P-090", "quote": "月令生旺、養庫、臨官之地，方化……太過不及，皆不能化。"}],
        notes="近似真化、竞争待辨、原文排除和近似不足分列；假化独立判据欠定；实际合化未裁，保留原日干读法。",
    )


def rule_tege(chart):
    """R-TG-01 命名格局识别（喜忌篇诸格 + 卷五内十八格，YH-A-031）。"""
    res = tege.tege_profile(chart)
    checks = []
    for c in res["候选"]:
        st = "欠定" if c["状态"] == "欠定" else c["结构检索状态"]
        pen = []
        if c["欠定"]:
            pen.append("欠定：{}".format("；".join(c["欠定"])))
        checks.append({"desc": "特格：" + c["格"],
                       "result": "{}；满足：{}；结构冲突：{}。{}；实际成破欠定".format(
                           st, "、".join(c["满足"]) or "—", "、".join(c["破格"]) or "—",
                           "；".join(pen)),
                       "evidence": c["evidence"]})
    if not res["候选"]:
        checks.append({"desc": "特格检索", "result": "未命中喜忌篇/内十八格之可判特格", "evidence": "YH-P-047/091"})
    concl = "命名格候选{}项：旧门槛通过【{}】；旧门槛冲突【{}】；欠定【{}】。实际成破欠定。".format(
        len(res["候选"]), "、".join(res["成立"]) or "无", "、".join(res["破格"]) or "无",
        "、".join(res["欠定"]) or "无")
    return _trace(
        "R-TG-01", "命名格局识别（喜忌篇·内十八格）",
        ["YH-A-031"], ["YH-P-020", "YH-P-047", "YH-P-078", "YH-P-091"],
        "triggered" if res["成立"] or res["破格"] else "indeterminate" if res["欠定"] else "not_triggered",
        {"日主": chart["day_master"]["stem"]},
        checks, concl,
        [{"passage_id": "YH-P-047", "quote": "日禄居时没官星，号『青云得路』。"},
         {"passage_id": "YH-P-091", "quote": "月上偏官用地支，只要一位"},
         {"passage_id": "YH-P-078", "quote": "时上一位贵，藏在支中是；日主要刚强，名利方有气。"}],
        notes="据原文字面识别；一名可多格读法（并列候选）；欠定处（拱禄拱贵日时、飞天禄马敕文）并列不裁；吉凶归病药/岁运层。",
    )

