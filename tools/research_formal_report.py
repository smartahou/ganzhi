# -*- coding: utf-8 -*-
"""读取 formal_research_stats.json + blind_eval_layer_20260616.json，生成正式研究报告。

所有数字均从计算结果 JSON 读取；报告只做格式化与分级表述，不硬编码统计量。
运行：python tools/research_formal_report.py
"""
import os
import sys
import json
import io
import math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

STATS = os.path.join(ROOT, "research", "formal_research_stats.json")
BLIND = os.path.join(ROOT, "research", "blind_eval_layer_20260616.json")
OUT = os.path.join(ROOT, "research", "formal_research_20260616.md")

R = json.load(open(STATS, encoding="utf-8"))
B = json.load(open(BLIND, encoding="utf-8")) if os.path.exists(BLIND) else None
OVERLAY_PATH = os.path.join(ROOT, "tools", "eval_overlay.json")
OVERLAY = json.load(open(OVERLAY_PATH, encoding="utf-8")) if os.path.exists(OVERLAY_PATH) else None

COHORTS = ["ALL", "ELIGIBLE", "VERIFIED", "ORIG300", "NEW703"]
CLAB = {c: R["cohorts"][c]["label"] for c in COHORTS}
GROUPS = ["天灾", "人祸", "文明", "综合"]
STEMS = list("甲乙丙丁戊己庚辛壬癸")
BRANCHES = list("子丑寅卯辰巳午未申酉戌亥")
JIAZI = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]
SCEN_LAB = {
    "null_uniform": "无关联·均匀",
    "null_clustered": "无关联·时间聚簇",
    "weak": "弱关联（丙午丁未×1.5）",
    "strong": "强关联（丙午丁未×4.0）",
}

L = []
A = L.append


def f(x, nd=3, dash="—"):
    if x is None:
        return dash
    if isinstance(x, str):
        s = x.strip().lower()
        if s in ("", "nan", "none"):
            return dash
        if s in ("inf", "+inf", "infinity"):
            return "∞"
        if s in ("-inf", "-infinity"):
            return "−∞"
        try:
            x = float(x)
        except ValueError:
            return x
    if isinstance(x, float):
        if math.isnan(x):
            return dash
        if math.isinf(x):
            return "∞" if x > 0 else "−∞"
    return ("%." + str(nd) + "f") % x


def pv(x, nd=4):
    return f(x, nd) if x is not None else "—"


def pct(x, nd=1):
    if x is None:
        return "—"
    if isinstance(x, str):
        try:
            x = float(x)
        except ValueError:
            return "—"
    return f(100 * x, nd) + "%"


def ci(t):
    c = (t or {}).get("block_ci")
    if not c:
        return "—"
    return "[%s, %s]" % (f(c[0]), f(c[1]))


def focal_cell(t, with_p=True):
    if not t:
        return "—"
    s = "%s %s" % (f(t.get("ratio")), ci(t))
    if with_p:
        s += "；p=%s" % pv(t.get("perm_p_60"))
    return s


# =================== 封面与摘要 ===================
A("# 历史干支与重大事件的统计关系：正式研究报告（v0.9.0 · 2026-06-16 审计修复版）")
A("")
A("> 定位：在不改历法、不改主库架构、不改 UI 的前提下，对现行正本与专题库做一次"
  "**可复现**的统计复核。本版集中修复外部源码审计指出的方法问题：")
A("> 旧的“年份块自助全局 p”把事件计数与干支标签绑定重采样，不能作为无关联检验；"
  "本版改用**块内循环移位随机化检验**，并把年份块自助降级为**仅用于率比区间**。")
A("")
A("> 报告中的全部数字由 `tools/research_formal.py` 输出 JSON 后自动生成；"
  "不追求显著性、不预设干支有效或无效；保留未验证信号。")
A("")
A("---")
A("")

meta = R["meta"]
A("## 0. 结论速览（先看这里）")
A("")
A("- **数据与窗口**：总事件记录 **%d** 条；有年干支 **%d** 条；主窗口前 841—2022 年"
  "（天文计年 %d—%d）内有效 **%d** 条。"
  % (meta["n_events_total"], meta["n_events_with_year_gz"],
     meta["window"][0], meta["window"][1], meta["n_events_effective"]))
A("- **方法修复**：全局无关联检验改为“固定年份与干支、在独立时间块内随机循环移动年度"
  "事件序列”的随机化检验，块长 %s 年，主检验 **%d** 次随机化；年份块自助只用于率比 95%% 区间。"
  % ("/".join(str(b) for b in meta["perm_block_lengths"]), meta["n_perm"]))
A("- **全局检验**：扩展探索队列（n=%d）在三种块长下的随机化 p 为 %s；"
  "A级已核验（n=%d）为 %s；原始300（n=%d）为 %s；新增703（n=%d）为 %s。"
  % (R["cohorts"]["ELIGIBLE"]["effective_n"],
     " / ".join(pv(R["cohorts"]["ELIGIBLE"]["global_randomization"][str(b)]["p_value"])
               for b in meta["perm_block_lengths"]),
     R["cohorts"]["VERIFIED"]["effective_n"],
     " / ".join(pv(R["cohorts"]["VERIFIED"]["global_randomization"][str(b)]["p_value"])
               for b in meta["perm_block_lengths"]),
     R["cohorts"]["ORIG300"]["effective_n"],
     " / ".join(pv(R["cohorts"]["ORIG300"]["global_randomization"][str(b)]["p_value"])
               for b in meta["perm_block_lengths"]),
     R["cohorts"]["NEW703"]["effective_n"],
     " / ".join(pv(R["cohorts"]["NEW703"]["global_randomization"][str(b)]["p_value"])
               for b in meta["perm_block_lengths"])))
A("- **模拟校准**：无关联场景的假阳性率约 %s；强关联场景检验力约 %s；弱关联场景检验力较低。"
  "说明检验在强信号下有效、对稀疏弱信号功效有限，不能把“不显著”当作“无关联”的证明。"
  % ("、".join(pct(R["simulations"]["null_uniform"][str(b)]["rejection_rate"])
              for b in meta["perm_block_lengths"]),
     "、".join(pct(R["simulations"]["strong"][str(b)]["rejection_rate"])
              for b in meta["perm_block_lengths"])))
A("- **丙午/丁未**：综合组合并率比见 §5；多数区间含 1。专题库中的个别探索性信号"
  "（如 NOAA 丙午率比 %s、1583—1911 丙午率比 %s）未通过多重比较校正，"
  "仅作为**待独立验证的探索性信号**保留。"
  % (f(R["thematic"]["libraries"]["noaa_earthquake_1000_1911"]["targets"]["丙午"]["ratio"]),
     f(R["thematic"]["libraries"]["earthquake_1583_1911"]["targets"]["丙午"]["ratio"])))
A("- **分层与检验族**：按历史时期×事件类别分层；不同检验族（队列全局、焦点、分层、"
  "六十甲子逐格、专题）分别做 BH-FDR，不互相套用 q 值。")
A("- **盲评层**：保留原始评分与机器建议评分，另建独立盲评对照层（五档、引用事件自身"
  "证据、不追求正负均衡）；当前状态为**机器盲评草案，待人工复核**，不用于干支推断。")
A("- **总体判读**：扣除时间聚簇、分层并分开检验族之后，**没有**稳健、可复现、可跨队列"
  "验证的干支偏置证据；部分队列/专题的个别结果属探索性信号，需独立样本预注册复现。")
A("")
A("---")
A("")

# =================== 1 数据与口径 ===================
A("## 1. 数据、窗口与有效样本")
A("")
A("### 1.1 总量与窗口")
A("")
A("| 指标 | 数值 |")
A("|---|---|")
A("| 总事件记录 | %d |" % meta["n_events_total"])
A("| 有年干支记录 | %d |" % meta["n_events_with_year_gz"])
A("| 窗口内有效样本 | %d |" % meta["n_events_effective"])
A("| 研究窗口 | 前 841—2022（%d—%d） |" % (meta["window"][0], meta["window"][1]))
A("| 窗口年数 | %d |" % meta["n_years"])
A("")
A("> 口径说明：综合主库使用“**收录事件记录率**”（单位时间内本库收录的事件条数），"
  "不是实际历史事件发生率。记录密度受史料留存、编纂取舍与近现代记录膨胀影响，"
  "不能把“记录多/少”直接解读为“历史发生多/少”。")
A("")
A("### 1.2 队列（cohort）")
A("")
A("| 队列 | 含义 | 总记录 | 窗口内有效 |")
A("|---|---|---|---|")
for c in COHORTS:
    d = R["cohorts"][c]
    A("| %s | `%s` | %d | %d |" % (d["label"], c, d["total_records"], d["effective_n"]))
A("")
A("> `stats_eligible`（扩展探索）为默认探索口径；`stats_verified`（A级）样本小、"
  "检验力低；原始300 与 新增703 用于比较策展批次差异，不可当作独立历史样本。")
A("")
A("### 1.3 分组（按 category，与评分方向独立处理）")
A("")
A("| 组 | 纳入类别 | 记录数 | 有评分 n | 平均分 |")
A("|---|---|---|---|---|")
for g in GROUPS:
    d = R["group_totals"][g]
    A("| %s | %s | %d | %d | %s |" % (
        g, {"天灾": "灾害", "人祸": "战争", "文明": "文化/科技/经济/改革",
            "综合": "全部（含政治/外交/社会）"}[g],
        d["n"], d["n_scored"], f(d["mean_score"], 2)))
A("")
A("> 分组只用于分层与描述；评分方向由事件类别和具体史实共同决定，不能把“组别”当作"
  "“吉凶标签”。")
A("")
A("---")
A("")

# =================== 2 方法修复 ===================
A("## 2. 方法修复：旧检验为何无效，新检验怎么做")
A("")
A("### 2.1 旧 `global_chi2_block()` 的问题")
A("")
A("旧实现把年度事件计数 `C[i]` 与干支标签 `G[i]` **绑定在一起**做块自助重采样。"
  "这样每次重采样都保留了“哪一年发生多少事件”与“该年是什么干支”的原始对应关系，"
  "零假设下无法打断事件—干支关联。人工模拟中，即使把全部 400 条事件集中到一个干支年，"
  "旧方法仍会给出 p≈1。**因此旧 p 值不能作为无关联检验。**")
A("")
A("### 2.2 新的零假设随机化检验")
A("")
A("- 固定年份与干支标签；把研究窗口切成连续、互不重叠的时间块（块长 60/120/180 年）。")
A("- 在每个块内独立抽取一个循环移位量 k，把该块内的年度事件计数整体循环移动 k 年；"
  "重新计算六十甲子卡方统计量。")
A("- 这样保留了块内事件的时间聚簇与记录密度，但随机打断了事件与干支的对应关系。")
A("- p 值 = 随机化统计量不小于观察统计量的比例；主检验 %d 次，固定种子 %d 可复算。"
  % (meta["n_perm"], meta["seed"]))
A("- 年份块自助（块长 %d，%d 次）**仅用于率比 95%% 区间**，不再充当全局 p 值。"
  % (meta["block_ci_length"], meta["nboot"]))
A("")
A("---")
A("")

# =================== 3 全局检验 ===================
A("## 3. 六十甲子全局均匀性：随机化检验结果")
A("")
A("| 队列 | 有效 n | χ² | p（60 年块） | p（120 年块） | p（180 年块） |")
A("|---|---|---|---|---|---|")
for c in COHORTS:
    d = R["cohorts"][c]
    g = d["global_randomization"]
    A("| %s | %d | %s | %s | %s | %s |" % (
        d["label"], d["effective_n"], f(g["60"]["observed_chi2"], 2),
        pv(g["60"]["p_value"]), pv(g["120"]["p_value"]), pv(g["180"]["p_value"])))
A("")
A("> 块长 120/180 是敏感性分析，不重复计入主检验族。三种块长结论方向一致时，"
  "可认为结果对块长不敏感；若差异较大，应如实报告并避免强结论。")
A("")
A("### 3.1 主检验族（块长 60，5 个队列）")
A("")
fam = R["families"].get("cohort_global_primary_60")
if fam:
    A("| 队列 | p | BH q |")
    A("|---|---|---|")
    for t in fam["tests"]:
        A("| %s | %s | %s |" % (t["key"], pv(t["p"]), pv(t["q"])))
    A("")
    A("> 该族 m=%d；BH q<0.05 的检验数：**%d**。块长 120/180 只作敏感性，"
      "不并入本族重复计数。" % (fam["m"], fam["n_q_lt_0.05"]))
    A("")
A("---")
A("")

# =================== 4 模拟校准 ===================
A("## 4. 模拟校准：假阳性率与检验力")
A("")
sim = R["simulations"]
A("模拟设置：每次 %d 条事件，%d 次重复，每次重复 %d 次随机化；显著性水平 α=%s。"
  % (sim["null_uniform"]["60"]["n_events"], sim["null_uniform"]["60"]["reps"],
     sim["null_uniform"]["60"]["n_perm_per_rep"], meta["alpha"]))
A("")
A("| 场景 | 块长 | 拒绝率 | 蒙特卡洛 SE | 平均 p |")
A("|---|---|---|---|---|")
for sc in ["null_uniform", "null_clustered", "weak", "strong"]:
    for b in meta["perm_block_lengths"]:
        d = sim[sc][str(b)]
        A("| %s | %d | %s | %s | %s |" % (
            SCEN_LAB[sc], b, pct(d["rejection_rate"]), f(d["monte_carlo_se"], 4),
            f(d["mean_p"], 3)))
A("")
A("> 判读：无关联场景的拒绝率应接近 α；明显高于 α 说明检验偏松，明显低于 α 说明偏保守。"
  "强关联场景的拒绝率即检验力。弱关联场景检验力低，提示本库样本量对稀疏单格/双格弱效应"
  "功效有限；“不显著”不能反推“无关联”。")
A("")
A("---")
A("")

# =================== 5 丙午丁未专项 ===================
A("## 5. 丙午、丁未及其组合的专项检验")
A("")
A("方法：以“年”为抽样单元计算率比；95%% 区间用年份块自助（块长 %d，%d 次，仅描述不确定性）；"
  "p 值用 §2 的块内循环移位随机化检验（块长 60；综合组另给 120/180 敏感性）。"
  % (meta["block_ci_length"], meta["nboot"]))
A("")
for gname in ["综合", "文明", "人祸", "天灾"]:
    A("### 5.%s %s组" % ({"综合": "1", "文明": "2", "人祸": "3", "天灾": "4"}[gname], gname))
    A("")
    A("| 队列 | 丙午 率比 [块CI]；p | 丁未 率比 [块CI]；p | 丙午丁未 率比 [块CI]；p |")
    A("|---|---|---|---|")
    for c in COHORTS:
        fdata = R["cohorts"][c]["focal"].get(gname) or {}
        A("| %s | %s | %s | %s |" % (
            R["cohorts"][c]["label"],
            focal_cell(fdata.get("丙午")),
            focal_cell(fdata.get("丁未")),
            focal_cell(fdata.get("丙午丁未"))))
    A("")
A("> 注意：率比区间与随机化 p 回答的是不同问题。区间描述“若重复抽样，率比可能落在哪里”；"
  "p 值回答“在无关联零假设下，观察到这么极端的率比有多常见”。两者都不能单独证明因果。")
A("")
A("### 5.5 综合组块长敏感性（丙午丁未合并）")
A("")
A("| 队列 | p（60） | p（120） | p（180） |")
A("|---|---|---|---|")
for c in COHORTS:
    t = R["cohorts"][c]["focal"]["综合"]["丙午丁未"]
    A("| %s | %s | %s | %s |" % (
        R["cohorts"][c]["label"], pv(t.get("perm_p_60")),
        pv(t.get("perm_p_120")), pv(t.get("perm_p_180"))))
A("")
A("---")
A("")

# =================== 6 分层检验 ===================
A("## 6. 按历史时期 × 事件类别的分层检验")
A("")
st = R["stratified"]
A("分层规则：%s；仅 n≥%d 的层进入检验。全局检验块长 %d，焦点检验为丙午丁未合并；"
  "全局与焦点分别成族做 BH-FDR。"
  % ("、".join(p[0] for p in [
      ("先秦(前841—前222)",), ("秦汉(前221—220)",), ("魏晋南北朝(221—589)",),
      ("隋唐五代(590—960)",), ("宋辽金元(961—1368)",), ("明清(1369—1911)",),
      ("近现代(1912—2022)",)]), st["min_stratum_n"], st["block_length"]))
A("")
A("| 组 | 时期 | n | 全局 χ² | 全局 p | 全局 q | 丙午丁未 率比 [CI] | 焦点 p | 焦点 q |")
A("|---|---|---|---|---|---|---|---|---|")
for s in st["strata"]:
    A("| %s | %s | %d | %s | %s | %s | %s %s | %s | %s |" % (
        s["group"], s["period"], s["n"], f(s["global_chi2"], 2),
        pv(s["global_p"]), pv(s["global_q"]),
        f(s["focal_ratio"]), "[%s, %s]" % (f(s["focal_ci"][0]), f(s["focal_ci"][1]))
        if s["focal_ci"] else "—",
        pv(s["focal_p"]), pv(s["focal_q"])))
A("")
A("> 分层后单层样本更小、检验力更低；表中 p/q 仅用于描述分层结构，不能把“某层显著”"
  "直接当作该时期干支有效的证据。")
A("")
A("---")
A("")

# =================== 7 多重比较族 ===================
A("## 7. 多重比较：明确检验族，分别校正")
A("")
A("本版不把某一族的 BH 结果套用到另一族。各族定义与结果如下：")
A("")
for key, fam in R["families"].items():
    A("### 7.%s `%s`" % (str(list(R["families"]).index(key) + 1), key))
    A("")
    A(fam.get("description", ""))
    A("")
    if "m" in fam:
        A("- 检验数 m = **%d**；BH q<0.05 的检验数 = **%d**。"
          % (fam["m"], fam.get("n_q_lt_0.05", 0)))
    if "tests" in fam:
        A("")
        A("| 检验 | p | BH q |")
        A("|---|---|---|")
        for t in fam["tests"]:
            A("| %s | %s | %s |" % (t.get("key"), pv(t.get("p")), pv(t.get("q"))))
    if "sets" in fam:
        A("")
        A("| 队列×组 | m | q<0.05 数 | 最小 q |")
        A("|---|---|---|---|")
        for k, d in fam["sets"].items():
            A("| %s | %d | %d | %s |" % (k, d["m"], d["n_q_lt_0.05"], pv(d.get("min_q"))))
    A("")
A("---")
A("")

# =================== 8 专题库 ===================
A("## 8. 专题库独立研究（不混入综合主库）")
A("")
A("专题库与综合主库分开统计、分开报告。纪年可信度按 `date_kind` 与 `gregorian.precision`"
  "判定，**不以地点置信度（location_confidence）代替纪年可信度**。")
A("")
th = R["thematic"]
A("> " + th["note"])
A("")
for lib_key, lib in th["libraries"].items():
    A("### 8.%s %s" % (str(list(th["libraries"]).index(lib_key) + 1), lib["name"]))
    A("")
    A("- 记录数：**%d**；窗口：%d—%d（%d 年）。"
      % (lib["n"], lib["window"][0], lib["window"][1], lib["n_years"]))
    g = lib["global_randomization_60"]
    A("- 六十甲子全局随机化（块长 60）：χ²=%s，p=%s。"
      % (f(g["observed_chi2"], 2), pv(g["p_value"])))
    A("")
    A("| 目标 | 事件/暴露年 | 其余事件/年 | 率比 | 95% 块CI | 随机化 p（60） | 族内 q |")
    A("|---|---|---|---|---|---|---|")
    for tname in ["丙午", "丁未", "丙午丁未"]:
        t = lib["targets"][tname]
        A("| %s | %d/%d | %d/%d | %s | %s | %s | %s |" % (
            tname, t["events_in"], t["years_in"], t["events_other"], t["years_other"],
            f(t["ratio"]), ci(t), pv(t["perm_p_60"]), pv(t.get("perm_q_family_thematic"))))
    A("")
    A("块长敏感性（合并目标）：p(120)=%s，p(180)=%s。"
      % (pv(lib["combined_block_sensitivity"].get("120")),
         pv(lib["combined_block_sensitivity"].get("180"))))
    A("")
A("> 专题库结果只作独立描述与探索。即使某个率比偏离 1，也不能把该库的事件数当作"
  "历史真实发生数；目录收录偏差、纪年精度差异与事件聚簇都会影响率比。")
A("")
A("---")
A("")

# =================== 9 盲评层 ===================
A("## 9. 独立盲评对照层（保留原始与机器评分）")
A("")
A("本版不覆盖任何既有评分：`events.sample.json` 的原始评分与 `tools/eval_overlay.json`"
  "的机器建议评分均保留。另建 `research/blind_eval_layer_20260616.json` 作为独立对照层。")
A("")
if B:
    bm = B["meta"]
    A("- 状态：`%s`" % bm.get("status"))
    A("- 盲评协议：%s" % bm["protocol"].get("blinding"))
    A("- 事件数：%d；顺序打乱种子：%s。" % (bm.get("n_events"), bm.get("blind_order_seed")))
    A("")
    A("### 9.1 统一五档标准")
    A("")
    A("| 分数 | 标准 |")
    A("|---|---|")
    for k in ["+2", "+1", "0", "-1", "-2"]:
        A("| %s | %s |" % (k, bm["rubric"].get(k)))
    A("")
    A("### 9.2 三层评分分布对照")
    A("")
    orig = R["score_distribution"]["ALL"]
    mach = (OVERLAY or {}).get("counts") or {}
    blind_counts = bm.get("counts") or {}
    A("| 层 | +2 | +1 | 0 | −1 | −2 | 留空 |")
    A("|---|---|---|---|---|---|---|")
    A("| 原始评分（events.sample.json） | %s | %s | %s | %s | %s | %s |" % (
        orig.get("2", 0), orig.get("1", 0), orig.get("0", 0),
        orig.get("-1", 0), orig.get("-2", 0), orig.get("None", 0)))
    A("| 机器建议（eval_overlay.json） | %s | %s | %s | %s | %s | %s |" % (
        mach.get("2", 0), mach.get("1", 0), mach.get("0", 0),
        mach.get("-1", 0), mach.get("-2", 0), mach.get("null", 0)))
    A("| 盲评草案（blind layer） | %s | %s | %s | %s | %s | %s |" % (
        blind_counts.get("2", 0), blind_counts.get("1", 0), blind_counts.get("0", 0),
        blind_counts.get("-1", 0), blind_counts.get("-2", 0), blind_counts.get("null", 0)))
    A("")
    A("> 盲评草案是**机器生成的独立对照层**，不是人工最终评分；它引用事件自身的 notes / "
      "historical_arc 证据，五档均可出现，且不追求正负均衡。任何“某层分数更均衡/更正面”"
      "的说法都不能作为干支有效性的证据。")
else:
    A("> 盲评对照层尚未生成；请运行 `python tools/build_blind_eval.py`。")
A("")
A("---")
A("")

# =================== 10 记录密度与局限 ===================
A("## 10. 记录密度、混杂与局限")
A("")
A("### 10.1 世纪记录密度（有年干支事件）")
A("")
cd = R["century_density"]
items = sorted((int(k), v) for k, v in cd.items())
A("| 世纪（年//100） | 记录数 |")
A("|---|---|")
for k, v in items:
    label = ("前%d世纪" % (-k)) if k < 0 else ("%d 世纪" % k)
    A("| %s | %d |" % (label, v))
A("")
A("> 记录密度在明清—近现代显著偏高，是任何全时段干支频率比较的主要混杂来源。"
  "本版的块内随机化保留了块内密度，但仍不能消除跨时代记录机制差异；"
  "因此所有结果应表述为“收录事件记录率”，不是“历史事件发生率”。")
A("")
A("### 10.2 主要局限")
A("")
A("- **样本与功效**：若干分组（天灾 n=%d、人祸 n=%d）样本稀疏，单格期望低；"
  "弱关联模拟显示检验力有限。" % (R["group_totals"]["天灾"]["n"], R["group_totals"]["人祸"]["n"]))
A("- **记录偏差**：史料留存、编纂取舍、近现代记录膨胀都会改变干支分布。")
A("- **纪年精度**：年精度事件只能定位到年，不能排除年内日期与干支月的混淆；"
  "专题库中部分 NOAA 记录历法口径待确认。")
A("- **多重比较**：本版按族分别校正，但仍存在“族的选择”这一研究者自由度；"
  "所有结果应结合预注册与独立样本复现。")
A("- **盲评层**：当前为机器草案，尚未完成人工盲评；不能替代人工历史论证。")
A("")
A("---")
A("")

# =================== 11 结论分级 ===================
A("## 11. 结论分级：描述性事实、探索性信号、未成立结论")
A("")
A("### 11.1 可报告的描述性事实（不涉显著性）")
A("")
A("- 各队列的干支计数并非严格均匀，但这种不均可由纪年窗口、记录密度、事件时间聚簇"
  "与策展批次差异部分解释。")
A("- 评分方向主要由事件类别与具体史实驱动：天灾均分 %s、人祸均分 %s、文明发展均分 %s。"
  % (f(R["group_totals"]["天灾"]["mean_score"], 2),
     f(R["group_totals"]["人祸"]["mean_score"], 2),
     f(R["group_totals"]["文明"]["mean_score"], 2)))
A("- 原始300 与 新增703 的分布差异主要来自内容构成（原始批偏战争/灾害，新增批偏科技/文化），"
  "不是时间轴差异。")
A("")
A("### 11.2 探索性信号（未验证，不得当结论）")
A("")
A("- 原始300 的全局随机化 p 在块长 60 下为 %s，名义上偏小；但该结果不跨队列稳定"
  "（新增703 为 %s），且经队列族 BH 校正后 q=%s，不能作为稳健关联的证据。"
  % (pv(R["cohorts"]["ORIG300"]["global_randomization"]["60"]["p_value"]),
     pv(R["cohorts"]["NEW703"]["global_randomization"]["60"]["p_value"]),
     pv(R["families"]["cohort_global_primary_60"]["tests"][3]["q"])
     if len(R["families"]["cohort_global_primary_60"]["tests"]) > 3 else "—"))
A("- 专题库中 NOAA 丙午率比 %s（p=%s）、1583—1911 丙午率比 %s（p=%s）偏离 1，"
  "但样本小、区间宽、未通过族内校正，属**待独立验证的探索性信号**。"
  % (f(R["thematic"]["libraries"]["noaa_earthquake_1000_1911"]["targets"]["丙午"]["ratio"]),
     pv(R["thematic"]["libraries"]["noaa_earthquake_1000_1911"]["targets"]["丙午"]["perm_p_60"]),
     f(R["thematic"]["libraries"]["earthquake_1583_1911"]["targets"]["丙午"]["ratio"]),
     pv(R["thematic"]["libraries"]["earthquake_1583_1911"]["targets"]["丙午"]["perm_p_60"])))
A("- 战争库丙午丁未合并率比 %s（p=%s），未见“丙午丁未更多战事”的证据。"
  % (f(R["thematic"]["libraries"]["war_explicit_841BCE_1911"]["targets"]["丙午丁未"]["ratio"]),
     pv(R["thematic"]["libraries"]["war_explicit_841BCE_1911"]["targets"]["丙午丁未"]["perm_p_60"])))
A("")
A("### 11.3 经校正后成立的结果")
A("")
A("- **无稳健关联**。在扣除时间聚簇、分层、并按检验族分别校正后，"
  "没有任何干支或干支组合显示出可跨队列复现的稳定偏置。")
A("- 因此本库**不支持**“某干支年更易发生灾害/战乱/文明跃迁”的命理式因果陈述；"
  "同样也不支持“干支完全无关”的强断言——弱关联场景检验力有限，需更大独立样本。")
A("")
A("### 11.4 下一步（预注册复现）")
A("")
A("1. 用未参与本轮建模的外部完整目录做预注册复现；")
A("2. 事先指定焦点干支与块长，不从 60 格中事后挑选最高者；")
A("3. 继续报告块长敏感性、分层结果与检验族边界；")
A("4. 完成人工盲评，替换当前机器盲评草案。")
A("")
A("---")
A("")

# =================== 12 复现 ===================
A("## 12. 可复现计算")
A("")
A("```")
A("# 1) 正式统计（主库 + 分层 + 模拟 + 专题库）")
A("python tools/research_formal.py            # -> research/formal_research_stats.json")
A("# 2) 独立盲评对照层")
A("python tools/build_blind_eval.py           # -> research/blind_eval_layer_20260616.json")
A("# 3) 由 JSON 自动生成报告")
A("python tools/research_formal_report.py     # -> research/formal_research_20260616.md")
A("# 或一键")
A("python tools/research_formal_all.py")
A("```")
A("")
A("关键参数（脚本顶部固定）：随机种子 `seed=%d`；主窗口 %d—%d；"
  "随机化块长 %s；主检验 %d 次；率比区间块自助块长 %d、%d 次；"
  "模拟 %d 次重复 × 每次 %d 次随机化；多重比较按检验族分别 BH-FDR。"
  % (meta["seed"], meta["window"][0], meta["window"][1],
     "/".join(str(b) for b in meta["perm_block_lengths"]), meta["n_perm"],
     meta["block_ci_length"], meta["nboot"],
     sim["null_uniform"]["60"]["reps"], sim["null_uniform"]["60"]["n_perm_per_rep"]))
A("")
A("> 历法算法（JDN/干支/节气月界）本轮未改动；主库事件总量未增减；"
  "专题库只读分析，不并入综合主库；UI 未改动。")
A("")

out = "\n".join(L)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(out)
print("报告已写入 %s，共 %d 行" % (OUT, len(L)))
