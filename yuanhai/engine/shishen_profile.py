# -*- coding: utf-8 -*-
"""P2 静态分析层：十神分布、官星可见性、官杀混杂、伤官见官、七杀制伏要素、成败结构提示。

依据（P2 批）：
- YH-P-013 论伤官（伤官见官 / 伤尽）
- YH-P-018 正官论、YH-P-021 官星太过、YH-P-022 官杀混杂  → 官杀诊断
- YH-P-019 论偏官、YH-P-020 论七杀  → 七杀制伏要素
- YH-P-015/016/017/023/024  → 财/印/食/倒食 结构提示

纪律：本层只做“结构共存/可见性”判定（原文由名目可判者），
      不落“身旺身弱/富贵贫贱/生死”定量结论；阈值一律标注推导。
"""
from . import relations as rel

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
WUHE = {frozenset(p) for p in ["甲己", "乙庚", "丙辛", "丁壬", "戊癸"]}

WUXING = rel.WUXING
SHENG = rel.SHENG
KE = rel.KE


QI_LEVELS = ("本气", "中气", "余气")


def build_profile(chart):
    """统计十神分布（透干 + 藏干），并按藏干气位分层（本/中/余）。

    纪律（R6）：`total` 仍是「透干＋全部藏干」之**存在数**，但它**不等于力量**。
    气位分层 `stem / ben / zhong / yu` 只是**作用资格标签**，不赋权重：
    原文「无财星」等表述在不同上下文可指『无透干』或『无本气』或『连余气亦无』，
    故本层把四层计数如实暴露，供各规则按上下文择取，禁止把存在数直接当力量。
    """
    counts = {}
    positions = {}

    def _bump(name, pos, where, stem, qi=None):
        c = counts.setdefault(name, {"stem": 0, "hidden": 0, "total": 0,
                                     "ben": 0, "zhong": 0, "yu": 0})
        if where == "stem":
            c["stem"] += 1
        else:
            c["hidden"] += 1
            if qi == "本气":
                c["ben"] += 1
            elif qi == "中气":
                c["zhong"] += 1
            else:
                c["yu"] += 1
        c["total"] += 1
        positions.setdefault(name, []).append(
            {"position": pos, "where": where, "stem": stem, "qi": qi})

    stems = []
    for p in chart["pillars"]:
        if not p.get("stem_is_day_master"):
            _bump(p["stem_ten_god"], p["position"], "stem", p["stem"])
        stems.append({"position": p["position"], "stem": p["stem"],
                      "ten_god": p["stem_ten_god"],
                      "is_day_master": bool(p.get("stem_is_day_master"))})
        for h in p["hidden"]:
            _bump(h["ten_god"], p["position"], "hidden", h["stem"], h.get("qi"))

    return {
        "counts": counts,
        "positions": positions,
        "stems": stems,
        "category": _category_counts(counts),
    }


def _category_counts(counts):
    from .shishen import CATEGORY
    out = {}
    for name, c in counts.items():
        cat = CATEGORY.get(name, "?")
        out[cat] = out.get(cat, 0) + c["total"]
    return out


def _has(profile, *names):
    return any(profile["counts"].get(n, {}).get("total", 0) > 0 for n in names)


def _n(profile, name):
    return profile["counts"].get(name, {}).get("total", 0)


def star_presence(profile, *names):
    """某类十神（可多名，如财=正财+偏财）之气位分布。

    返回 {透干, 本气, 中气, 余气, 合计}; 均为**存在计数**（非力量、不加权）。
    """
    agg = {"透干": 0, "本气": 0, "中气": 0, "余气": 0, "合计": 0}
    for n in names:
        c = profile["counts"].get(n, {})
        agg["透干"] += c.get("stem", 0)
        agg["本气"] += c.get("ben", 0)
        agg["中气"] += c.get("zhong", 0)
        agg["余气"] += c.get("yu", 0)
        agg["合计"] += c.get("total", 0)
    return agg


def visibility_level(presence):
    """据气位分布给出可见性等级（定性标签，不含权重）：
    none：全无；tou：有透干；ben：无透干但有本气藏支；zhong_yu：仅中/余气藏。"""
    if presence["合计"] == 0:
        return "none"
    if presence["透干"] > 0:
        return "tou"
    if presence["本气"] > 0:
        return "ben"
    return "zhong_yu"


# ---------------------------------------------------------------- YH-A-011 官星可见性
def officer_visibility(profile):
    nz, nq = _n(profile, "正官"), _n(profile, "偏官")
    return {
        "正官": nz,
        "七杀": nq,
        "正官可见": nz > 0,
        "七杀可见": nq > 0,
        "官星可见": (nz + nq) > 0,
        "正官位置": profile["positions"].get("正官", []),
        "七杀位置": profile["positions"].get("偏官", []),
    }


# ---------------------------------------------------------------- YH-A-010 伤官见官 / 伤尽
def injure_officer(profile, day_master_element):
    shang = _has(profile, "伤官")
    has_zheng = _n(profile, "正官") > 0
    has_sha = _n(profile, "偏官") > 0
    has_cai = _has(profile, "正财", "偏财")
    zone = {
        "火": "火土伤官", "金": "金水伤官", "木": "木火伤官",
        "土": "土金伤官", "水": "水木伤官",
    }.get(day_master_element, None)
    return {
        "伤官存在": shang,
        "见正官": has_zheng,
        "见七杀": has_sha,
        "伤官见官": shang and has_zheng,
        "伤尽_口径去正官": shang and not has_zheng,
        "伤尽_口径去官杀": shang and not has_zheng and not has_sha,
        "见财": has_cai,
        "伤官五行分区": zone,
        "note": "‘伤尽’两口径并列；五行诗诀为本篇例外覆盖（火土宜尽/金水要见官等）。",
    }


# ---------------------------------------------------------------- YH-A-015 官杀混杂 / 官星太过
def officer_mix(profile, too_many_thr=3):
    nz, nq = _n(profile, "正官"), _n(profile, "偏官")
    total = nz + nq
    if nz > 0 and nq > 0:
        kind = "官杀混杂"
    elif nz > 0:
        kind = "纯官"
    elif nq > 0:
        kind = "纯杀"
    else:
        kind = "无官杀"
    return {
        "正官": nz,
        "七杀": nq,
        "官杀合计": total,
        "分类": kind,
        "混杂": (nz > 0 and nq > 0),
        "太过候选": total >= too_many_thr,
        "阈值": too_many_thr,
        "note": "‘太过’阈值=推导（默认官杀合计≥3处可见）；‘一位两官不妨’即纯官虽多不妨。",
    }


# ---------------------------------------------------------------- YH-A-012 七杀制伏要素
def seven_killings(chart, profile):
    sha_locs = profile["positions"].get("偏官", [])
    if not sha_locs:
        return {"七杀存在": False}

    shi = _has(profile, "食神", "伤官")   # 原文甲以庚杀喜丙丁制之（食伤皆可制）
    yin = _has(profile, "正印", "偏印")
    cai = _has(profile, "正财", "偏财")
    ren = chart.get("yang_ren", {}).get("has_yang_ren", False)

    # 合杀：天干层面，七杀之干被另一干五合
    he_sha = []
    stem_recs = [s for s in profile["stems"] if not s["is_day_master"]]
    for s in stem_recs:
        if s["ten_god"] == "偏官":
            for o in stem_recs:
                if o is s:
                    continue
                if frozenset([s["stem"], o["stem"]]) in WUHE:
                    he_sha.append("{}柱{}合{}柱{}".format(s["position"], s["stem"], o["position"], o["stem"]))

    elements = []
    if shi:
        elements.append("食伤制杀")
    if yin:
        elements.append("印化杀")
    if he_sha:
        elements.append("合杀（贪合忘杀）")
    if ren:
        elements.append("阳刃（刃杀相须）")

    bad = []
    if cai:
        bad.append("财生杀（忌）")

    return {
        "七杀存在": True,
        "七杀位置": sha_locs,
        "制伏要素": elements,
        "制伏数": len(elements),
        "忌神": bad,
        "合杀明细": he_sha,
        "制伏过度提示": None,  # unknown, not False or a count-derived verdict
        "旧要素计数线索": len(elements) >= 3,
        "note": "要素仅结构检索；旧计数线索非实际制伏数或太过判据；实际制伏轻重欠定。",
    }


# ---------------------------------------------------------------- YH-A-013 成败结构提示
def pattern_hints(chart, profile):
    hints = []
    cai = _has(profile, "正财", "偏财")
    yin = _has(profile, "正印", "偏印")
    shi = _has(profile, "食神")
    dao = _has(profile, "偏印")            # 倒食=偏印
    bijie = _has(profile, "比肩", "劫财")
    zhengguan = _has(profile, "正官")
    sha = _has(profile, "偏官")
    shang = _has(profile, "伤官")

    if cai and yin:
        cai_pres = star_presence(profile, "正财", "偏财")
        cai_lvl = visibility_level(cai_pres)
        if cai_lvl in ("tou", "ben"):
            hints.append({"kind": "tension", "name": "财印并见", "财可见性": cai_lvl,
                          "财层级": cai_pres,
                          "detail": "财（{}）篇‘财喜印’与印篇‘印畏财（贪财坏印）’两视角并存，未裁吉凶。".format(
                              "透干" if cai_lvl == "tou" else "本气藏"),
                          "passages": ["YH-P-016", "YH-P-023"]})
        else:
            # 仅中/余气藏之财：原文『无财星』口径下未必成立，按两读并列、不强行判财印并见。
            hints.append({"kind": "tension", "name": "财印并见（仅中余气财·存疑）",
                          "财可见性": cai_lvl, "财层级": cai_pres,
                          "detail": "财仅见于中/余气藏（合计{}：中气{}、余气{}），非透干亦非本气；"
                                    "若依原文『无财星』（译作无透干/无本气之财）之口径，则财印并不并见。"
                                    "此处并列两读，不赋能权重、不直接落财印相战。".format(
                                        cai_pres["合计"], cai_pres["中气"], cai_pres["余气"]),
                          "passages": ["YH-P-016", "YH-P-023"]})
    if shi and dao:
        hints.append({"kind": "tension", "name": "食枭（倒食）并见",
                      "detail": "倒食夺食，断食生财之路（用食生财则破格；食为病则可制）。",
                      "passages": ["YH-P-015", "YH-P-024"]})
    if zhengguan and yin:
        hints.append({"kind": "auspicious", "name": "官印两全",
                      "detail": "官星生印、印生身，原文列为贵命结构（须身不弱、无伤官破印）。",
                      "passages": ["YH-P-018", "YH-P-023"]})
    if bijie and cai:
        hints.append({"kind": "tension", "name": "比劫夺财",
                      "detail": "比肩劫财分夺财星，财格忌比劫（偏财尤忌兄弟分夺）。",
                      "passages": ["YH-P-016", "YH-P-025"]})
    if cai and (zhengguan or sha):
        hints.append({"kind": "dual", "name": "财官双面",
                      "detail": "财能生官（贵），亦能盗财（身弱则财官交攻）。",
                      "passages": ["YH-P-016", "YH-P-017"]})
    if shi and sha:
        hints.append({"kind": "auspicious", "name": "食神制杀",
                      "detail": "食神能制七杀（食先杀后为富贵，食神近杀为殃）。",
                      "passages": ["YH-P-015", "YH-P-019"]})
    if shang and zhengguan:
        hints.append({"kind": "tension", "name": "伤官见官",
                      "detail": "为祸百端；然诗诀五行有例外（金水要见官等）。",
                      "passages": ["YH-P-013"]})
    return {"hints": hints, "note": "元素级提示，非格局成败结论。"}


# ---------------------------------------------------------------- 无财/无官/无印 之多口径
def _presence_one(profile, name):
    c = profile["counts"].get(name, {})
    return {"透干": c.get("stem", 0), "本气": c.get("ben", 0),
            "中气": c.get("zhong", 0), "余气": c.get("yu", 0), "合计": c.get("total", 0)}


def _merge_presence(*presences):
    agg = {"透干": 0, "本气": 0, "中气": 0, "余气": 0, "合计": 0}
    for p in presences:
        for k in agg:
            agg[k] += p[k]
    return agg


def wu_star_report(profile):
    """『无财/无官/无印』在不同上下文中的确切含义（多口径并列，不裁唯一）。

    原典「无财星」「无官星」「无印」并非单一口径：
      - 严口径(无透无本)：无透干且无本气藏（余/中气不算）——最接近「主气无此星」；
      - 宽口径(全无)：连中余气亦无（合计=0）；
      - 透口径(无透干)：仅无透干（藏支皆可当有）。
    返回每类三口径之真假与气位明细，供规则按上下文择取；不引入权重。
    """
    stars = {
        "财": ("正财", "偏财"),
        "官杀": ("正官", "偏官"),
        "印": ("正印", "偏印"),
    }
    out = {}
    for cat, names in stars.items():
        pres = _presence_one(profile, names[0])
        if len(names) > 1:
            pres = _merge_presence(pres, _presence_one(profile, names[1]))
        out[cat] = {
            "气位": pres,
            "无(宽,连余气亦无)": pres["合计"] == 0,
            "无(严,无透无本)": (pres["透干"] == 0 and pres["本气"] == 0),
            "无(仅无透干)": pres["透干"] == 0,
        }
    return out


# ---------------------------------------------------------------- 汇总
def analyze_static(chart):
    profile = build_profile(chart)
    dm_elem = chart["day_master"]["element"]
    return {
        "profile": profile,
        "officer": officer_visibility(profile),
        "shang": injure_officer(profile, dm_elem),
        "mix": officer_mix(profile),
        "sha": seven_killings(chart, profile),
        "hints": pattern_hints(chart, profile),
        "wu_star": wu_star_report(profile),
    }
