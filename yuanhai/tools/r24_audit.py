# -*- coding: utf-8 -*-
"""R24: 限层邻接对收窄重扫（推演器浓度测试）。

问题：r17 原推演是 60 甲子任意扫描（每盘 60 阶段），容易因覆盖率过高而掩盖真凶。
定理（R22）：申酉限只能落在 5 个邻接对之一（丙申→丁酉、戊申→己酉、庚申→辛酉、壬申→癸酉、甲申→乙酉），
世界唯一锁定后，限层实际是至多 2 柱的连续窗口。

本批：以 R22 implied_world 锁定各命例唯一世界后，取该世界下 12 大运柱 + 1 流年（年本身为例外外推；先只看大运窗口），
重扫 r17.luck_verdict，统计「窗口内凶柱率」 vs 「60 柱全凶柱率」，并输出窗口内 P-J/P-E/P-G'/H-RC 触发分布。
若窗口凶率 ≫ 60-柱凶率，说明收窄显著提升特异度；若窗口凶率 ≈ 全盘，说明该盘凶是本质属性。

注：只做 119 盘 × 12 大运柱（含流年需待出生日期，先登记为 blocked，见结果限制）。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, experimental_r17 as r17, dayun
from yuanhai.tools import r13b_audit as base, r15f_audit as f15

CHART_CACHE = {}

def chart_of(p):
    if p not in CHART_CACHE:
        CHART_CACHE[p] = paipan.build_chart_from_pillars(list(p))
    return CHART_CACHE[p]

def run():
    known = set(f15.ab.known())
    for path in (f15.ab.PATH, f15.ag.PATH):
        known |= {tuple(x["pillars"]) for x in json.loads((base.ROOT / path).read_text(encoding="utf8"))["cases"]}
    known = {tuple(p) for p in known if f15.calendar_consistent(p)}
    results = []
    agg_full = Counter(); agg_win = Counter()
    shifts = []
    for p in sorted(known):
        c = chart_of(p)
        wmap = dayun.implied_world(p[0], p[1], [])
        worlds = [k for k, v in wmap.items() if v["全部命中"]] or ["顺", "逆"]
        win = set()
        for wn in worlds:
            seq = dayun.dayun_sequence(p[1], wmap[wn]["forward"], n=12)
            win |= set(seq)
        # 全 60 扫
        full = Counter()
        win_ctr = Counter()
        win_tags = Counter()
        for gz in dayun.JIAZI:
            v = r17.luck_verdict(list(p), dayun=gz)
            full[v["方向"]] += 1
            if gz in win:
                win_ctr[v["方向"]] += 1
                for _, tag in v["凶候选"]:
                    if tag.startswith("P-E") or tag.startswith("P-G'") or tag.startswith("H-RC") or tag.startswith("P-J"):
                        win_tags[tag.split(" ")[0]] += 1
        agg_full += full; agg_win += win_ctr
        full_fn = full.get("凶候选", 0) + full.get("凶候选（冲突标记，吉凶并见）", 0)
        win_fn = win_ctr.get("凶候选", 0) + win_ctr.get("凶候选（冲突标记，吉凶并见）", 0)
        shifts.append({"四柱": list(p), "世界": worlds, "窗口柱": sorted(win),
                       "全60凶柱": full_fn, "全60吉柱": full.get("吉候选", 0),
                       "窗口凶柱": win_fn, "窗口吉柱": win_ctr.get("吉候选", 0),
                       "窗口凶标签": dict(win_tags)})
    results.append({"全60汇总": dict(agg_full), "窗口12汇总": dict(agg_win)})
    return {"窗口": shifts, "汇总": {"全60": dict(agg_full), "窗口12": dict(agg_win)},
            "判读": "若窗口凶柱占窗口总数显著高于全 60 柱凶率，证明世界收窄 + 邻接对窗口能把『普遍凶』的盘从『周期性凶』中区分开，"
                    "是推演器进入限层精确判读的必要条件；否则该盘凶属命局本质，与大运无关。",
            "限制": "仅大运 12 柱，不含流年（需出生日期，登记 blocked）；世界唯一未命中时取两世界并集（最宽口径）。"}

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R24_AUDIT_SAVED " + str(out))
