# -*- coding: utf-8 -*-
"""R17: 岁运层统一推演器（实验, experimental）。

把 R15m/R15n/R16h/R16i/R15o 的实验规则合并为一个可调用推演接口，
不改任何冻结生产层。规则格（lattice）：

方向规则（凶候选）：
- P-E  伤官见财忌官：食伤显∧财显∧正官载体=0 ∧ 运干或运支本气为官/杀 → 凶候选。
- P-G' 败财之地：运支本气财 ∧ 运支与原局支合化他五行 → 凶候选。
- H-RC1 月根被冲：月支本气比劫（月根）∧ 月支被原局/增量支冲 → 凶候选。
- H-RC2 月根被合化：月根支入三合/半合（含增量支）且化神≠比劫：
    化官杀 → 凶候选；化比劫 → 凶候选；化财 → 身另旺（G8/G11 皆非弱）则吉候选，否则凶候选。

方向规则（吉候选）：
- P-A  财得地吉：场景S（食伤显∧正官载体>0∧财显）∧ 运支本气财 ∧ 财存（无败财合）→ 吉候选。
  （P028 首句「大凡四柱见官者」限定见官场景；无官盘的财地只提名为中性。）

标签（非方向）：
- P-B' 脱气风险：S ∧ 财得地 ∧ G11 弱（R15n 降级为候选池标签）。
- P-C  干虚露：S ∧ 运干财而运支本气非财 → 「不可」标签。
- P-D  印运不妨：S ∧ 运支本气印 → 伤官见官不以印运论凶（解除标签）。
- P-F' 已否决（R16h）：枭边只作备注，不进方向。

优先级：凶候选优先于吉候选；两者并见记『冲突标记』并保留双方理由。
无任何方向规则触发 → 中性（不充吉凶证据）。

整合端点（只作回归，不属训练）：
- L319（乙亥己丑丁亥庚戌）：十个申/酉大运 → 吉候选（财存），0 冲突。
- A460（戊子丁巳甲辰丙寅）：庚申/辛酉 → P-E 凶；壬戌 → P-G' 凶；戊午/己未/癸亥 → 中性。
- 岳飞（癸未乙卯甲子己巳）+ 辛亥运/辛酉年 → H-RC1 凶（一合一冲取凶）。
"""
from yuanhai.engine import paipan, canggan, shishen, relations, experimental_r14 as r14
from yuanhai.tools import r15m_audit as m15, r13f_audit as f13f
from yuanhai.tools.r16g_audit import he_hua
from yuanhai.tools.r16i_audit import bai_cai

SANHE = [("申子辰", "水"), ("亥卯未", "木"), ("寅午戌", "火"), ("巳酉丑", "金")]
LIUCHONG = {"子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥"}

def _clash(a, b):
    return (a + b) in LIUCHONG or (b + a) in LIUCHONG

def _ten_god(dm, elem):
    rep = {"木": "甲", "火": "丙", "土": "戊", "金": "庚", "水": "壬"}[elem]
    return shishen.ten_god(dm, rep)["name"]

def _hua(branches, target):
    for trio, elem in SANHE:
        if target in trio and all(b in branches for b in trio):
            return "".join(trio), elem, "完整三合"
    for trio, elem in SANHE:
        if target in trio:
            mates = [b for b in trio if b != target and b in branches]
            if mates:
                return target + mates[0], elem, "半合拱局"
    return None

def _strength(pillars):
    c, g, pr, w = f13f.predict(list(pillars))
    out = {}
    for m in ("H11", "H13"):
        match = r14.strength(c, g, w[m])
        gr = r14.grounded_strength(c, g, w[m], match)
        out[m] = {"G8": gr["模型"]["G8"], "G11": gr["模型"]["G11"]}
    return out

def _weak(st):
    pairs = [(st["H11"]["G8"], st["H11"]["G11"]), (st["H13"]["G8"], st["H13"]["G11"])]
    return all(("弱" in g8 or "弱" in g11) for g8, g11 in pairs)

def _strong_elsewhere(st):
    return all(("旺" in g8 or "旺" in g11) for g8, g11 in
               [(st["H11"]["G8"], st["H11"]["G11"]), (st["H13"]["G8"], st["H13"]["G11"])])

KILL_STEM = {"甲": "庚", "乙": "辛", "丙": "壬", "丁": "癸",
             "戊": "甲", "己": "乙", "庚": "丙", "辛": "丁",
             "壬": "戊", "癸": "己"}
XING_TRIOS = ("寅巳申", "丑戌未")

def _has_kill_root(chart):
    """原局七杀根：透干或本气藏（中气不计——L319 丑中气癸反例）。"""
    dm = chart["day_master"]["stem"]
    ks = KILL_STEM[dm]
    for p in chart["pillars"]:
        if p["stem"] == ks:
            return True
        bq = [h for h in canggan.hidden_of(p["branch"]) if h["qi"] == "本气"][0]["stem"]
        if bq == ks:
            return True
    return False

def _stage_elems(gz):
    stem_elem = relations.ELEM_OF_GAN[gz[0]]
    bq = [h for h in canggan.hidden_of(gz[1]) if h["qi"] == "本气"][0]["stem"]
    return stem_elem, relations.ELEM_OF_GAN[bq]

def luck_verdict(pillars, dayun=None, year=None):
    chart = paipan.build_chart_from_pillars(list(pillars))
    dm = chart["day_master"]["stem"]
    dm_elem = relations.ELEM_OF_GAN[dm]
    S = m15.natal_state(chart)
    month = chart["pillars"][1]["branch"]
    benqi = [h for h in canggan.hidden_of(month) if h["qi"] == "本气"][0]["stem"]
    is_root = relations.ELEM_OF_GAN[benqi] == dm_elem
    extra = [gz[1] for gz in (dayun, year) if gz]
    branches = [p["branch"] for p in chart["pillars"]] + extra
    st = _strength(pillars)
    weak, strong = _weak(st), _strong_elsewhere(st)
    out = {"四柱": list(pillars), "大运": dayun, "流年": year,
           "场景S": S["场景S"], "吉候选": [], "凶候选": [], "标签": [], "备注": []}
    for gz in (dayun, year):
        if not gz:
            continue
        lc = m15.luck_class(chart, gz)
        cls = lc["类"]
        sets = set(cls)
        # ---- 方向：凶 ----
        if (S["食伤显"] and S["财显"] and S["正官载体"] == 0 and
                ("运见官" in sets or "运见杀" in sets)):
            out["凶候选"].append((gz, "P-E 伤官见财忌官"))
        if "财得地" in sets:
            bad, _ = bai_cai(chart, gz)
            if bad:
                out["凶候选"].append((gz, "P-G' 败财之地（%s 合化他五行）" % ",".join(b + h for b, h in bad)))
        # ---- 方向：吉 ----
        if "财得地" in sets and S["场景S"]:
            bad, _ = bai_cai(chart, gz)
            if not bad:
                out["吉候选"].append((gz, "P-A 财得地且财存"))
        # ---- 标签 ----
        if "财得地" in sets and weak:
            out["标签"].append((gz, "P-B' 脱气风险（G弱）"))
        if S["场景S"] and "干虚露财" in sets and "财得地" not in sets:
            out["标签"].append((gz, "P-C 干虚露不救"))
        if S["场景S"] and "印运" in sets and "财得地" not in sets:
            out["标签"].append((gz, "P-D 印运不妨（解除）"))
    # ---- P-J 财杀并见（须原局杀根；透干或本气）----
    stages = [gz for gz in (dayun, year) if gz]
    if stages and _has_kill_root(chart):
        cai = relations.KE[dm_elem]
        guan = [k for k, v in relations.KE.items() if v == dm_elem][0]
        has_cai = has_guan = False
        evid = []
        for gz in stages:
            se, be = _stage_elems(gz)
            if cai in (se, be):
                has_cai = True
                evid.append(gz + "财")
            if guan in (se, be):
                has_guan = True
                evid.append(gz + "官杀")
        if has_cai and has_guan:
            out["凶候选"].append((dayun or year, "P-J 财杀并见（%s；原局杀根）" % "、".join(evid)))
    # ---- P-X 三刑补足（寅巳申/丑戌未，须增量支参与）----
    natal_b = [p["branch"] for p in chart["pillars"]]
    for trio_s in XING_TRIOS:
        trio = list(trio_s)
        if all(b in branches for b in trio) and any(b in extra for b in trio):
            out["凶候选"].append((dayun or year, "P-X 三刑补足（%s）" % trio_s))
            break
    # ---- 月根规则（岁运层：须增量支参与；原局内部触发归命局层仅备注）----
    if is_root:
        stage_clash = [b for b in extra if _clash(month, b)]
        natal_clash = [b for b in natal_b if b != month and _clash(month, b)]
        hua = None
        for _trio, _elem in SANHE:
            if month in _trio and all(b in branches for b in _trio):
                if any(b in extra for b in _trio):
                    hua = ("".join(_trio), _elem, "三合")
                else:
                    out["备注"].append("命局层已局（%s），岁运层不夺" % "".join(_trio))
                break
        if hua is None:
            for _trio, _elem in SANHE:
                if month in _trio and not all(b in branches for b in _trio):
                    _mates = [b for b in _trio if b != month and b in branches]
                    _emates = [b for b in _mates if b in extra]
                    if _mates and _emates:
                        hua = (month + _emates[0], _elem, "半合拱局")
                        break
        if natal_clash and not stage_clash:
            out["备注"].append("命局层月根已冲（%s），岁运层不夺" % "".join(sorted(set(natal_clash))))
        if stage_clash:
            out["凶候选"].append((dayun or year, "H-RC1 月根被%s冲" % "".join(sorted(set(stage_clash)))))
            if hua:
                out["备注"].append("一合一冲（%s %s）：H-RC1 优先取凶" % (hua[0], hua[2]))
        elif hua:
            label, elem, kind = hua
            god = _ten_god(dm, elem)
            if god in ("正官", "偏官", "比肩", "劫财"):
                out["凶候选"].append((dayun or "-", "H-RC2 月根入%s（%s）化%s" % (label, kind, god)))
            elif god in ("正财", "偏财"):
                if strong:
                    out["吉候选"].append((dayun or "-", "H-RC2 月根入%s（%s）化财且身旺" % (label, kind)))
                else:
                    out["凶候选"].append((dayun or "-", "H-RC2 月根入%s（%s）化财而身不旺" % (label, kind)))
    # ---- 汇总 ----
    if out["凶候选"] and out["吉候选"]:
        out["冲突标记"] = True
        out["方向"] = "凶候选（冲突标记，吉凶并见）"
    elif out["凶候选"]:
        out["方向"] = "凶候选"
    elif out["吉候选"]:
        out["方向"] = "吉候选"
    else:
        out["方向"] = "中性"
    return out

def validate_endpoints():
    rows = []
    gz60 = m15.JIAZI
    # L319: 十申酉
    for gz in gz60:
        if gz[1] in ("申", "酉"):
            v = luck_verdict(["乙亥", "己丑", "丁亥", "庚戌"], dayun=gz)
            rows.append({"端点": "L319", "运": gz, "预期": "吉候选",
                         "实际": v["方向"], "通过": v["方向"] == "吉候选" and not v.get("冲突标记")})
    # P068（YH-009-P068）：乙巳运 + 癸亥年，财杀并见且原局杀根 → 凶候选
    v = luck_verdict(["丁未", "丁未", "己亥", "丁卯"], dayun="乙巳", year="癸亥")
    rows.append({"端点": "P068（YH-009-P068）", "运": "乙巳运癸亥年", "预期": "凶候选",
                 "实际": v["方向"], "通过": v["方向"] == "凶候选"})
    # P069（YH-009-P069）：己巳运 + 庚子年，财杀并见且原局杀根 → 凶候选
    v = luck_verdict(["甲戌", "丙寅", "甲戌", "壬申"], dayun="己巳", year="庚子")
    rows.append({"端点": "P069（YH-009-P069）", "运": "己巳运庚子年", "预期": "凶候选",
                 "实际": v["方向"], "通过": v["方向"] == "凶候选"})
    # P032（YH-007-P032）：辛未运 + 丙寅年，寅补足三刑 → 凶候选
    v = luck_verdict(["乙丑", "乙亥", "壬申", "乙巳"], dayun="辛未", year="丙寅")
    rows.append({"端点": "P032（YH-007-P032）", "运": "辛未运丙寅年", "预期": "凶候选",
                 "实际": v["方向"], "通过": v["方向"] == "凶候选"})
    # A460
    exp = {"戊午": "中性", "己未": "中性", "庚申": "凶候选", "辛酉": "凶候选",
           "壬戌": "凶候选", "癸亥": "中性"}
    for gz, want in exp.items():
        v = luck_verdict(["戊子", "丁巳", "甲辰", "丙寅"], dayun=gz)
        rows.append({"端点": "A460", "运": gz, "预期": want, "实际": v["方向"],
                     "通过": v["方向"] == want and not v.get("冲突标记")})
    # 岳飞: 辛亥运+辛酉年
    v = luck_verdict(["癸未", "乙卯", "甲子", "己巳"], dayun="辛亥", year="辛酉")
    rows.append({"端点": "岳飞", "运": "辛亥/辛酉", "预期": "凶候选", "实际": v["方向"],
                 "通过": v["方向"] == "凶候选"})
    passed = sum(1 for r in rows if r["通过"])
    return {"阶段": rows, "通过": passed, "总数": len(rows),
            "限制": "整合回归；L319 手选十运、A460 六阶段、岳飞一阶段、P068/P069/P032 均为已见开发；"
                    "中性≠吉；P-B'/P-C/P-D 为标签不进方向；枭边只备注；"
                    "P-J 杀根只认透干/本气（中气不计，L319 丑中气癸反例）；P-X 须增量支补足。",
            "依据": ["R15m P-A；R16h P-E；R16i P-G'；R15o H-RC1/H-RC2；R15n G11 标签；"
                     "R20 P-J（009-P068/P069 财杀并见）；R20 P-X（007-P032 寅巳申三刑补足）"]}

if __name__ == "__main__":
    import json
    data = validate_endpoints()
    print(json.dumps({k: data[k] for k in ("通过", "总数")}, ensure_ascii=False))
    bad = [r for r in data["阶段"] if not r["通过"]]
    print(json.dumps(bad, ensure_ascii=False, indent=1))
