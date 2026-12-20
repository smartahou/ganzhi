# -*- coding: utf-8 -*-
"""R15m: 岁运层 伤官见官×财救 实验（L319 端点 + 119 盘触发面）。

Pre-registered readings (all directional, shadow of production; 不改任何冻结层):
- 场景 S：原局食伤显（透干或本气）∧ 正官有载体 ∧ 财显（透干或本气）。
- P-A 财得地吉：S ∧ 大运支本气为财 → 吉候选（YH-005-P028「财行得地则发」、
  《诗诀》「运行财旺贵无疑」、P022「须见其财为妙，是财能生官也」）。
- P-B 脱气凶：P-A ∧ 日主原局无本气自根 → 并行凶候选（L319「入金脱气遂死」、
  「伤官之格、财旺身弱……岁运又见必死」）。
- P-C 干虚露不救：S ∧ 运干为财而运支本气非财 → 「不可」（「如运支内无财
  运，干虚露亦不可也」）。
- P-D 印运不妨：S ∧ 运支本气为印 → 不以伤官见官论凶（「伤官见官，印运不妨」）。
- 端点：kb/supplemental/luck_endpoint_r15m.json = YH-005-P029（乙亥己丑丁亥庚戌：
  申酉限如意/入金脱气遂死）。只评「申/酉=财得地∧无根脱气，两读同真」与
  运类分类；不评现实吉凶。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, relations, shishen_profile, phase_effects
from yuanhai.tools import r13b_audit as base

OFF = ("食神", "伤官")
CAI = ("正财", "偏财")
PRINT = ("正印", "偏印")
GUAN = ("正官",)
KILL = ("七杀", "偏官")

def _pos(n):
    return n.get("position") or (n["稳定标识"][0] if isinstance(n.get("稳定标识"), (tuple, list)) else None)

def _vis(n):
    return n["where"] == "stem" or n.get("qi") == "本气"

def natal_state(chart):
    prof = shishen_profile.build_profile(chart)
    g = phase_effects.phase_graph(chart, prof)
    ns = g["载体"]
    out = {
        "食伤显": sum(1 for n in ns if n["十神"] in OFF and _vis(n)),
        "正官载体": sum(1 for n in ns if n["十神"] in GUAN),
        "财显": sum(1 for n in ns if n["十神"] in CAI and _vis(n)),
        "印显": sum(1 for n in ns if n["十神"] in PRINT and _vis(n)),
        "日主本气自根": sum(1 for n in ns if n["where"] == "hidden" and n.get("qi") == "本气"
                          and n["十神"] in ("比肩", "劫财")),
    }
    out["场景S"] = bool(out["食伤显"] and out["正官载体"] and out["财显"])
    return out

def luck_class(chart, gz, prof=None):
    prof = prof or shishen_profile.build_profile(chart)
    g = phase_effects.phase_graph(chart, prof, dayun=gz)
    luck = [n for n in g["载体"] if _pos(n) == "大运"]
    bend = [n for n in luck if n["where"] == "hidden" and n.get("qi") == "本气"]
    stems = [n for n in luck if n["where"] == "stem"]
    bq = {n["十神"] for n in bend}
    st = {n["十神"] for n in stems}
    cls = []
    if bq & set(CAI):
        cls.append("财得地")
    elif st & set(CAI):
        cls.append("干虚露财")
    if bq & set(GUAN) or st & set(GUAN):
        cls.append("运见官")
    if bq & set(KILL) or st & set(KILL):
        cls.append("运见杀")
    if bq & set(PRINT) or st & set(PRINT):
        cls.append("印运")
    if bq & set(OFF) or st & set(OFF):
        cls.append("食伤运")
    if not cls:
        cls.append("其他")
    return {"运支本气十神": sorted(bq), "运干十神": sorted(st), "类": cls}

def eval_chart(chart, gz_list):
    st = natal_state(chart)
    prof = shishen_profile.build_profile(chart)
    rows = []
    for gz in gz_list:
        lc = luck_class(chart, gz, prof)
        pa = st["场景S"] and "财得地" in lc["类"]
        pb = pa and st["日主本气自根"] == 0
        pc = st["场景S"] and "干虚露财" in lc["类"] and "财得地" not in lc["类"]
        pd = st["场景S"] and "印运" in lc["类"] and "财得地" not in lc["类"]
        rows.append({"运": gz, **lc, "P-A(财得地吉)": pa, "P-B(脱气凶)": pb,
                     "P-C(干虚露不救)": pc, "P-D(印运不妨)": pd})
    return {"原局": st, "阶段": rows}

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
JIAZI = [GAN[i % 10] + ZHI[i % 12] for i in range(60)]

def run():
    panel = json.loads((base.ROOT / "kb/supplemental/luck_endpoint_r15m.json").read_text(encoding="utf8"))
    case = panel["cases"][0]
    c = paipan.build_chart_from_pillars(case["pillars"])
    ev = eval_chart(c, JIAZI)
    shen = next(r for r in ev["阶段"] if r["运"] in ("壬申", "甲申", "庚申", "丙申", "戊申"))
    you = next(r for r in ev["阶段"] if r["运"] in ("乙酉", "丁酉", "己酉", "辛酉", "癸酉"))
    natal = ev["原局"]
    # 方向判定：申/酉 财得地 + 脱气 两读同真
    hit_jx = [r for r in ev["阶段"] if r["P-A(财得地吉)"] and r["P-B(脱气凶)"]]
    bq_set = [r["运"] for r in ev["阶段"] if r["运"][1] in ("申", "酉")]
    verdict = {
        "申酉阶段财得地": all(("财得地" in r["类"]) for r in ev["阶段"] if r["运"][1] in ("申", "酉")),
        "申酉阶段P-A": all(r["P-A(财得地吉)"] for r in ev["阶段"] if r["运"][1] in ("申", "酉")),
        "申酉阶段P-B": all(r["P-B(脱气凶)"] for r in ev["阶段"] if r["运"][1] in ("申", "酉")),
        "两读同真阶段数": len(hit_jx),
        "两读同真申酉": all((r["P-A(财得地吉)"] and r["P-B(脱气凶)"])
                          for r in ev["阶段"] if r["运"][1] in ("申", "酉")),
        "端点吻合": (all(r["P-A(财得地吉)"] for r in ev["阶段"] if r["运"][1] in ("申", "酉"))
                   and all(r["P-B(脱气凶)"] for r in ev["阶段"] if r["运"][1] in ("申", "酉"))
                   and natal["场景S"]),
    }
    # 119 盘触发面
    from yuanhai.tools import r15f_audit as f15
    known = set(f15.ab.known())
    for path in (f15.ab.PATH, f15.ag.PATH):
        known |= {tuple(x["pillars"]) for x in json.loads((base.ROOT / path).read_text(encoding="utf8"))["cases"]}
    known = {tuple(p) for p in known if f15.calendar_consistent(p)}
    s_charts = []; agg = Counter(); pb_n = 0
    for p in sorted(known):
        try:
            cc = paipan.build_chart_from_pillars(list(p))
        except Exception:
            continue
        s = natal_state(cc)
        if not s["场景S"]:
            continue
        s_charts.append(list(p))
        for gz in JIAZI:
            lc = luck_class(cc, gz)
            if "财得地" in lc["类"]:
                agg["财得地"] += 1
                if s["日主本气自根"] == 0:
                    agg["财得地∧无根(P-B)"] += 1
            elif "干虚露财" in lc["类"]:
                agg["干虚露财"] += 1
            if "印运" in lc["类"] and "财得地" not in lc["类"]:
                agg["印运(非财地)"] += 1
            if "运见官" in lc["类"] and "财得地" not in lc["类"]:
                agg["运见官(非财地)"] += 1
    return {
        "端点": "YH-005-P029 乙亥己丑丁亥庚戌 丁日/丑月：伤官见官带财（庚透）；行申酉限如意，入金脱气遂死",
        "L319原局": natal,
        "L319判读": verdict,
        "L319申阶段": [r for r in ev["阶段"] if r["运"] == "甲申"][:1],
        "L319酉阶段": [r for r in ev["阶段"] if r["运"] == "乙酉"][:1],
        "119盘场景S盘数": len(s_charts),
        "119盘场景S盘": s_charts,
        "119盘阶段类计数": dict(agg),
        "依据": ["YH-005-P028 财行得地则发，行败财之地必死；运支内无财运，干虚露亦不可也",
                 "YH-005-P029 L319 申酉如意/入金脱气遂死",
                 "诗诀 伤官遇者本非宜，财有官无是福基…运行财旺贵无疑",
                 "YH-005-P022 伤官须见其财为妙，财能生官",
                 "论伤官 伤官见官，印运不妨"],
        "限制": "方向性层级实验，不判现实吉凶；场景S为原局静态；财得地仅看运支本气财（中余气财不计）；"
                "P-B脱气只以「日主无本气自根」操作化，不是身弱定量；两读同真为并列输出，不做覆盖消解；"
                "全部已见开发；不改冻结生产层与影子层。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R15M_AUDIT_SAVED " + str(out))
