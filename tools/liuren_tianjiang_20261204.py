# -*- coding: utf-8 -*-
"""
六壬 8640/720 对照与天将/昼夜层 · 2026-12-04

目标：
  1. 证明 8640 = 720 相对盘 × 12 (将,时) 复制；四课/三传只依赖 d=将-时；
  2. 加入十二天将 + 昼夜后，8640 是否仍可约简？答案：约简为 720×2（昼夜）；
  3. 与 Claude 的 8640 类型分布对照，列出实现差异；
  4. 用《六壬断案》祈雪案（己卯日、寅将酉时、夜贵申）验证天将盘。

不判吉凶；天将表按通行《六壬大全》卷一，未逐字核刻。
输出：research/liuren_8640_tianjiang_20261204.json
"""

import json
import os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "liuren_8640_tianjiang_20261204.json")

B = list("子丑寅卯辰巳午未申酉戌亥")
BI = {b: i for i, b in enumerate(B)}
STEMS = list("甲乙丙丁戊己庚辛壬癸")

# 天将顺序（六壬大全卷一，与奇门宝鉴同名同序）
JIANG = ["贵人", "螣蛇", "朱雀", "六合", "勾陈", "青龙",
         "天空", "白虎", "太常", "玄武", "太阴", "天后"]

# 贵人表：阳贵/阴贵；昼用阳，夜用阴（以祈雪案校验）
GUI = {
    "甲": {"阳": "丑", "阴": "未"},
    "戊": {"阳": "丑", "阴": "未"},
    "庚": {"阳": "丑", "阴": "未"},
    "乙": {"阳": "子", "阴": "申"},
    "己": {"阳": "子", "阴": "申"},
    "丙": {"阳": "亥", "阴": "酉"},
    "丁": {"阳": "亥", "阴": "酉"},
    "壬": {"阳": "卯", "阴": "巳"},
    "癸": {"阳": "卯", "阴": "巳"},
    "辛": {"阳": "午", "阴": "寅"},
}

DAY_BRANCHES = {3, 4, 5, 6, 7, 8}  # 卯..申 昼；酉..寅 夜


def is_day(t):
    return t in DAY_BRANCHES


def gui_branch(stem, day):
    return GUI[stem]["阳" if day else "阴"]


def jiang_map(gui, d):
    """返回 天盘支 -> 天将。贵人落宫 P=gui-d；P∈亥子丑寅卯辰顺，否则逆。"""
    p = (BI[gui] - d) % 12
    forward = p in (11, 0, 1, 2, 3, 4)
    out = {}
    for k, name in enumerate(JIANG):
        branch = B[(BI[gui] + k) % 12] if forward else B[(BI[gui] - k) % 12]
        out[branch] = name
    return out, {"gui": gui, "gui_land": B[p], "forward": forward}


def load_json(name):
    return json.load(open(os.path.join(ROOT, "research", name), encoding="utf-8"))


LN = load_json("liuren_nine_20261203.json")
ROWS = LN["rows"]

# 720 相对盘：day, d
BASE = {}
for r in ROWS:
    BASE[(r["day"], r["d"])] = r

# 8640: 60 day × 12 时 × 12 将；d=将-时
GRID = []
for day in sorted({r["day"] for r in ROWS}):
    stem = day[0]
    for t in range(12):
        for j in range(12):
            d = (j - t) % 12
            base = BASE[(day, d)]
            day_flag = is_day(t)
            gui = gui_branch(stem, day_flag)
            jmap, jmeta = jiang_map(gui, d)
            sanc = base["sanc"]
            sanc_jiang = tuple(jmap[b] for b in sanc) if sanc else None
            GRID.append({
                "day": day, "hour": B[t], "jiang": B[j], "d": d,
                "day_flag": day_flag, "gui": gui,
                "sanc": sanc, "sanc_jiang": sanc_jiang,
                "kong": base["kong"],
                "jiang_plate": tuple(jmap[b] for b in B),
                **jmeta,
            })

assert len(GRID) == 8640

# 8640 = 720 × 12 for 三传
BY_DAY_D = defaultdict(list)
for g in GRID:
    BY_DAY_D[(g["day"], g["d"])].append(g)


def sanc_key(x):
    return tuple(x["sanc"]) if x["sanc"] else None


SANC_VARIANTS = Counter(len({sanc_key(x) for x in v}) for v in BY_DAY_D.values())
JIANG_VARIANTS = Counter(len({x["sanc_jiang"] for x in v}) for v in BY_DAY_D.values())
PLATE_VARIANTS = Counter(len({x["jiang_plate"] for x in v}) for v in BY_DAY_D.values())

assert all(len({sanc_key(x) for x in v}) == 1 for v in BY_DAY_D.values())
assert all(len({x["jiang_plate"] for x in v}) <= 2 for v in BY_DAY_D.values())

# 全局等价类
SANC_CLASSES = {tuple(g["sanc"]) for g in GRID if g["sanc"]}
SANC_JIANG_CLASSES = {(tuple(g["sanc"]), g["sanc_jiang"]) for g in GRID if g["sanc"]}
SANC_KONG_JIANG_CLASSES = {(tuple(g["sanc"]), tuple(g["kong"]), g["sanc_jiang"])
                           for g in GRID if g["sanc"]}

# 同三传/同空亡、不同天将的最小例
DIFF_JIANG = []
by_sanc_kong = defaultdict(set)
examples = {}
for g in GRID:
    if not g["sanc"]:
        continue
    key = (tuple(g["sanc"]), tuple(g["kong"]))
    by_sanc_kong[key].add(g["sanc_jiang"])
    examples.setdefault((key, g["sanc_jiang"]), g)
for key, vals in by_sanc_kong.items():
    if len(vals) > 1:
        ex = []
        for v in list(vals)[:2]:
            g = examples[(key, v)]
            ex.append({"day": g["day"], "hour": g["hour"], "jiang": g["jiang"],
                       "d": g["d"], "day_flag": g["day_flag"],
                       "gui": g["gui"], "sanc": list(g["sanc"]),
                       "sanc_jiang": list(g["sanc_jiang"])})
        DIFF_JIANG.append({"sanc": "".join(key[0]), "kong": list(key[1]),
                           "n_jiang": len(vals), "examples": ex})
        if len(DIFF_JIANG) >= 5:
            break

# 祈雪案校验：己卯日、寅将酉时、夜贵申
def find(day, hour, jiang):
    return next(g for g in GRID if g["day"] == day and g["hour"] == hour
                and g["jiang"] == jiang)

QX = find("己卯", "酉", "寅")
QX_CHECK = {
    "day": "己卯", "hour": "酉", "jiang": "寅", "d": QX["d"],
    "gui": QX["gui"], "gui_land": QX["gui_land"], "forward": QX["forward"],
    "sanc": list(QX["sanc"]) if QX["sanc"] else None,
    "sanc_jiang": list(QX["sanc_jiang"]) if QX["sanc_jiang"] else None,
    "checks": {
        "gui_is_shen": QX["gui"] == "申",
        "si_is_xuanwu": QX["jiang_plate"][BI["巳"]] == "玄武",
        "xu_is_zhuque": QX["jiang_plate"][BI["戌"]] == "朱雀",
        "mao_is_baihu": QX["jiang_plate"][BI["卯"]] == "白虎",
        "zi_is_gouchen": QX["jiang_plate"][BI["子"]] == "勾陈",
        "sanc_is_sixu_mao": tuple(QX["sanc"]) == ("巳", "戌", "卯"),
    },
}
print("QX_CHECK", QX_CHECK)
assert all(QX_CHECK["checks"].values())

# 与 Claude 的 8640 类型分布对照
CLAUDE = load_json("liuren_sanchuan_20261203.json")
CLAUDE_COUNTS = {k: v // 12 for k, v in CLAUDE["type_distribution"].items()}
OUR_COUNTS = {
    "重审": sum(1 for r in ROWS if r["rule"] == "下贼上唯一"),
    "元首": sum(1 for r in ROWS if r["rule"] == "上克下唯一"),
    "比用": sum(1 for r in ROWS if r["rule"] == "比用唯一"),
    "涉害": sum(1 for r in ROWS if r["rule"] in ("涉害", "返吟-涉害")),
    "遥克": sum(1 for r in ROWS if r["rule"] == "遥克"),
    "伏吟": sum(1 for r in ROWS if r["rule"] == "伏吟"),
    "返吟": sum(1 for r in ROWS if r["rule"].startswith("返吟")),
    "昴星": sum(1 for r in ROWS if r["rule"] == "昴星"),
    "别责": sum(1 for r in ROWS if r["rule"] == "别责-候选"),
    "八专": sum(1 for r in ROWS if r["rule"] == "八专"),
}
CROSSWALK = []
for k in ["重审", "元首", "比用", "涉害", "遥克", "伏吟", "返吟", "昴星", "别责", "八专"]:
    CROSSWALK.append({"type": k, "claude_per720": CLAUDE_COUNTS.get(k, 0),
                      "ours_per720": OUR_COUNTS.get(k, 0),
                      "diff": OUR_COUNTS.get(k, 0) - CLAUDE_COUNTS.get(k, 0)})

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "8640/720 对照；天将/昼夜层；不判吉凶。",
        "source": "六壬大全卷一（天将/贵人）；《六壬断案》祈雪案校验；Claude 8640 数据作对照。",
    },
    "state_space": {
        "grid_8640": len(GRID),
        "relative_720": len(BY_DAY_D),
        "copies_per_relative": 12,
        "sanc_variants_per_relative": dict(SANC_VARIANTS),
        "jiang_variants_per_relative": dict(JIANG_VARIANTS),
        "plate_variants_per_relative": dict(PLATE_VARIANTS),
        "distinct_sanc": len(SANC_CLASSES),
        "distinct_sanc_jiang": len(SANC_JIANG_CLASSES),
        "distinct_sanc_kong_jiang": len(SANC_KONG_JIANG_CLASSES),
        "note": "四课/三传只依赖 d=将-时，故 8640=720×12；加入昼夜/天将后，每个相对盘最多 2 个天将盘（昼/夜），故约简为 720×2=1440 类。",
    },
    "tianjiang": {
        "order": JIANG,
        "gui_table": GUI,
        "day_branches": sorted(B[t] for t in DAY_BRANCHES),
        "qx_check": QX_CHECK,
        "sanc_kong_diff_jiang_examples": DIFF_JIANG,
        "n_sanc_kong_groups_with_multiple_jiang": len(
            [k for k, v in by_sanc_kong.items() if len(v) > 1]),
    },
    "crosswalk_claude": {
        "claude_note": "Claude 8640/8640 只证明每格返回三个合法地支；涉害取首候选、昴星刚柔同处理、八专占位，故类型分布与三传取值不可当正确性。",
        "claude_per720": CLAUDE_COUNTS,
        "ours_per720": OUR_COUNTS,
        "rows": CROSSWALK,
    },
    "conclusions": [
        "8640 个 (日,时,将) 输入在四课/三传层恰好是 720 个相对盘 d=将-时的 12 次复制；同 d 的 12 个 (将,时) 三传完全相同。",
        "加入天将/昼夜后，每个相对盘最多分裂为 2 个天将盘（昼/夜）；若只问三传+天将三传，等价类 ≤1440，而不是 8640。",
        "天将盘还依赖日干（贵人表）与 d（贵人落宫/顺逆）；旬空只依赖日柱，不额外分裂。",
        "同三传、同空亡仍可因昼夜/天将不同而判断不同；这是比空亡更细的分叉层。",
        "祈雪案校验：己卯日、寅将酉时，夜贵申；天盘巳玄武、戌朱雀、卯白虎、子勾陈，三传巳戌卯，全部吻合。",
        "Claude 的 8640/8640 只说明返回三个合法地支，不说明三传正确；涉害/昴星/八专的实现差异导致类型分布不同（见 crosswalk）。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    print("grid", len(GRID), "relative", len(BY_DAY_D))
    print("sanc variants", dict(SANC_VARIANTS), "jiang variants", dict(JIANG_VARIANTS),
          "plate variants", dict(PLATE_VARIANTS))
    print("classes sanc/jiang/kong+jiang", len(SANC_CLASSES), len(SANC_JIANG_CLASSES),
          len(SANC_KONG_JIANG_CLASSES))
    print("qx", QX_CHECK)
    print("crosswalk", CROSSWALK)
    print("diff jiang examples", len(DIFF_JIANG))
    print("wrote", OUT)
