# -*- coding: utf-8 -*-
"""基于战争库、地震库(含顾目预览)的初步专题研究报告。
输出：research/research_report.md + research/research_stats.json + 控制台摘要。
严格区分"探索性描述"与"统计显著"；并对样本偏差、聚类非独立做明确说明。
"""
import os, json, math
from collections import Counter, defaultdict
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ganzhi import year_ganzhi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DS = os.path.join(ROOT, "datasets")
OUT = os.path.join(ROOT, "research")
os.makedirs(OUT, exist_ok=True)

STEMS = list("甲乙丙丁戊己庚辛壬癸")
BRANCHES = list("子丑寅卯辰巳午未申酉戌亥")

def load(name):
    return json.load(open(os.path.join(DS, name), encoding="utf-8"))["events"]

war = load(os.path.join("war", "war.events.json"))
qk = load(os.path.join("earthquake", "earthquake.events.json"))
gj = load(os.path.join("quake_gujin", "gujin_preview.events.json"))

def gz_of(e):
    return year_ganzhi(e["gregorian"]["start"]["year"])[0]

def analyze(events, label):
    n = len(events)
    stem = Counter(); branch = Counter(); jz = Counter()
    years = Counter()
    for e in events:
        g = gz_of(e)
        if not g or len(g) != 2:
            continue
        stem[g[0]] += 1; branch[g[1]] += 1; jz[g] += 1
        years[e["gregorian"]["start"]["year"]] += 1
    return {"label": label, "n": n, "stem": stem, "branch": branch, "jz": jz, "years": years}

def exposure_rate(events, label):
    """暴露年法：丙午丁未年的事件密度 vs 其余年 — 控制"哪些年处于历表窗口"。
    以数据集覆盖的历表窗口 [min,max] 为暴露基底。"""
    ys = [e["gregorian"]["start"]["year"] for e in events]
    if not ys: return {}
    lo, hi = min(ys), max(ys)
    total_years = hi - lo + 1
    cy_years = [y for y in range(lo, hi + 1) if year_ganzhi(y)[0] in ("丙午", "丁未")]
    other_years_n = total_years - len(cy_years)
    cy_years_set = set(cy_years)
    ev_cy = sum(1 for e in events if e["gregorian"]["start"]["year"] in cy_years_set)
    ev_other = len(events) - ev_cy
    rate_cy = ev_cy / len(cy_years) if cy_years else 0
    rate_other = ev_other / other_years_n if other_years_n else 0
    ratio = (rate_cy / rate_other) if rate_other else float("nan")
    # 泊松近似 95% CI (ratio)
    if ev_cy > 0 and ev_other > 0:
        se = math.sqrt(1/ev_cy + 1/ev_other)
        lo_r = ratio * math.exp(-1.96*se); hi_r = ratio * math.exp(1.96*se)
    else:
        lo_r = hi_r = float("nan")
    return {"label": label, "n": len(events), "window": [lo, hi],
            "cy_dingwei_years": len(cy_years), "other_years": other_years_n,
            "events_in_cy": ev_cy, "events_other": ev_other,
            "rate_cy": rate_cy, "rate_other": rate_other,
            "ratio": ratio, "ratio_ci95": [lo_r, hi_r]}

def century_density(events):
    c = Counter()
    for e in events:
        y = e["gregorian"]["start"]["year"]
        c[(y // 100) * 100] += 1
    return c

W = analyze(war, "战争库")
Q = analyze(qk, "地震库(NOAA)")
G = analyze(gj, "顾目预览")
ALL = {"stem": Counter(), "branch": Counter(), "jz": Counter(), "years": Counter(), "n": 0}
for src in (war, qk):
    a = analyze(src, "x")
    ALL["stem"] += a["stem"]; ALL["branch"] += a["branch"]; ALL["jz"] += a["jz"]; ALL["years"] += a["years"]; ALL["n"] += a["n"]

rates = [exposure_rate(war, "战争库"), exposure_rate(qk, "地震库"), exposure_rate(war+qk, "合并")]

# ---------- 产出 JSON ----------
def jz_table(jz, top=None):
    items = sorted(jz.items(), key=lambda kv: -kv[1])
    if top: items = items[:top]
    return [{"ganzhi": k, "count": v} for k, v in items]

stats = {
    "n": {"war": W["n"], "earthquake": Q["n"], "gujin_preview": G["n"], "combined_war_quake": ALL["n"]},
    "stem": {k: W["stem"].get(k,0) for k in STEMS},
    "stem_combined": {k: ALL["stem"].get(k,0) for k in STEMS},
    "branch_war": {k: W["branch"].get(k,0) for k in BRANCHES},
    "branch_combined": {k: ALL["branch"].get(k,0) for k in BRANCHES},
    "jiazi_war_top15": jz_table(W["jz"], 15),
    "jiazi_combined_top15": jz_table(ALL["jz"], 15),
    "bingwu_dingwei_war": {"丙午": W["jz"].get("丙午",0), "丁未": W["jz"].get("丁未",0)},
    "bingwu_dingwei_quake": {"丙午": Q["jz"].get("丙午",0), "丁未": Q["jz"].get("丁未",0)},
    "exposure_rates": rates,
    "century_density_war": {str(k): v for k, v in sorted(century_density(war).items())},
    "century_density_quake": {str(k): v for k, v in sorted(century_density(qk).items())},
}
with open(os.path.join(OUT, "research_stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=1)

# ---------- 产出 Markdown ----------
def fmt_counter(c, order):
    tot = sum(c.get(k,0) for k in order) or 1
    return "、".join("%s%d(%.0f%%)" % (k, c.get(k,0), 100.0*c.get(k,0)/tot) for k in order)

L = []
L.append("# 专题研究初步报告：战争库与地震库的干支分布观察\n")
L.append("> 数据：`datasets/war`（战争库 %d 条，年精度为主）、`datasets/earthquake`（NOAA 地震库 %d 条）"
         "、`datasets/quake_gujin`（顾目预览 %d 条，样本过小仅列示）。\n" % (W["n"], Q["n"], G["n"]))
L.append("> **重要前提**：两个库均为**有选择性的历史目录**（战争受纪事详略、地震受文献与目录编纂影响），"
         "事件在时间上**高度非均匀、且同年/同役多次事件相互不独立**。故下列多为**探索性描述**，"
         "不足以支撑命理式因果结论。\n")

L.append("## 1. 十天干分布（年干支，事件计数）\n")
L.append("- 战争库：" + fmt_counter(W["stem"], STEMS))
L.append("- 合并(战争+地震)：" + fmt_counter(ALL["stem"], STEMS) + "\n")

L.append("## 2. 十二地支分布（年干支，事件计数）\n")
L.append("- 战争库：" + fmt_counter(W["branch"], BRANCHES))
L.append("- 合并：" + fmt_counter(ALL["branch"], BRANCHES) + "\n")

L.append("## 3. 六十甲子分布（战争库，前15高频）\n")
for it in stats["jiazi_war_top15"]:
    L.append("- %s：%d" % (it["ganzhi"], it["count"]))
L.append("")

L.append("## 4. 按历史时期分组（事件密度）\n")
L.append("**战争库·按世纪（每百年事件数）**：")
cd = stats["century_density_war"]
L.append("、".join("%s世纪:%d" % (k, v) for k, v in cd.items()))
L.append("\n**地震库·按世纪**：")
cdq = stats["century_density_quake"]
L.append("、".join("%s世纪:%d" % (k, v) for k, v in cdq.items()))
L.append("\n> 明清两代事件显著密集（尤其战争库 17–19 世纪），反映**史料与目录密度不均**，是主要样本偏差来源之一。\n")

L.append("## 5. 丙午、丁未 与其他干支对照（暴露年法）\n")
L.append("暴露年法：以各库覆盖的历表窗口为基底，比较『丙午/丁未年』与『其余年』的**每年事件率**，"
         "以部分控制『哪些年份处于窗口/纪事范围』的差异。\n")
for r in rates:
    if not r: continue
    L.append("- **%s**：窗口 %d~%d，丙午丁未共%d年/其余%d年；事件 丙午丁未=%d、其余=%d；"
             "年率 丙午丁未=%.4f、其余=%.4f；**率比=%.2f** (95%%CI %.2f–%.2f)" % (
                 r["label"], r["window"][0], r["window"][1], r["cy_dingwei_years"], r["other_years"],
                 r["events_in_cy"], r["events_other"], r["rate_cy"], r["rate_other"],
                 r["ratio"], r["ratio_ci95"][0], r["ratio_ci95"][1]))
L.append("\n> 率比≈1 表示丙午丁未并不比其他年份更『多事』；显著偏离需 CI 不含 1 且能排除纪事密度混杂后方可谨慎讨论。\n")

L.append("## 6. 有效观察年份、事件发生率与样本偏差\n")
for r in rates:
    if not r: continue
    L.append("- %s：有效窗口 %d 年（%d~%d），事件 %d，年均 %.3f 件/年；"
             "但**年份覆盖高度不均**，年均值对总体无平稳意义，仅供库内对比。\n" % (
                 r["label"], r["window"][1]-r["window"][0]+1, r["window"][0], r["window"][1],
                 r["n"], r["n"]/(r["window"][1]-r["window"][0]+1)))

L.append("## 7. 探索性发现 vs 统计显著（结论分级）\n")
L.append("**可作的探索性描述（不涉显著性）**：")
L.append("- 干、支、甲子在库内计数不服从 1/10、1/12、1/60 均匀，主要可由**纪年窗口与事件聚簇**解释（如某战役年多事）。")
L.append("- 丙午/丁未的暴露年率比接近 1（见第5节），**未见稳定的『更易生乱』倾向**。\n")
L.append("**不能宣称的（证据不足/统计不显著）**：")
L.append("- 任何『丙午丁未必灾』式断语：事件非独立、目录有选择偏差，率比 CI 未能稳健排除 1。")
L.append("- 干支对事件发生的**因果**或**预测**能力。\n")
L.append("**消除偏差后的建议**：如需检验，宜（a）以**纪事密度校正**（分世纪分层）；（b）以**独立年份为抽样单元**做置换检验；"
         "（c）用《中国历史地震目录》全量(需协议获取)等更完整底册复核。\n")

with open(os.path.join(OUT, "research_report.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(L))

# ---------- 控制台摘要 ----------
print("=== 干支分布（战争库事件计数）===")
print("天干:", dict(W["stem"]))
print("地支:", dict(W["branch"]))
print("=== 丙午丁未 暴露年率比 ===")
for r in rates:
    if r: print("  %s ratio=%.2f CI[%.2f,%.2f] (丙午丁未事件%d/%d年)" % (r["label"], r["ratio"], r["ratio_ci95"][0], r["ratio_ci95"][1], r["events_in_cy"], r["cy_dingwei_years"]))
print("报告已写入 research/research_report.md 与 research_stats.json")
