# -*- coding: utf-8 -*-
"""专题库独立报告（v3，审计修复后）。

不再自行用“块自助 p”作无关联检验；改为读取 `research/formal_research_stats.json`
中由 `research_formal.py` 生成的专题库结果（块内循环移位随机化 p + 率比块自助区间）。
专题库与综合主库分开；纪年可信度按 date_kind/precision 判定，不以地点置信度替代。

运行：python tools/research_deepdive.py
"""
import os
import sys
import json
import io

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

STATS = os.path.join(ROOT, "research", "formal_research_stats.json")
OUT_JSON = os.path.join(ROOT, "research", "deepdive_stats.json")
OUT_MD = os.path.join(ROOT, "research", "research_deepdive.md")

R = json.load(open(STATS, encoding="utf-8"))
TH = R["thematic"]


def f(x, nd=3):
    if x is None:
        return "—"
    if isinstance(x, float) and x != x:
        return "—"
    if x == float("inf"):
        return "∞"
    return ("%." + str(nd) + "f") % x


def pv(x):
    return f(x, 4)


def ci(t):
    c = (t or {}).get("block_ci")
    return "[%s, %s]" % (f(c[0]), f(c[1])) if c else "—"


L = []
A = L.append
A("# 专题库独立研究报告（v3 · 2026-06-16 审计修复版）")
A("")
A("> 本报告只读取 `research/formal_research_stats.json` 的 `thematic` 节点；"
  "专题库与综合主库**分开统计、分开报告**。")
A("> 方法：率比 95% 区间用年份块自助；无关联检验用**块内循环移位随机化**"
  "（块长 60，主检验 9999 次；120/180 为敏感性）。旧的“块自助 p”不再作为检验。")
A("> 纪年可信度按 `date_kind` 与 `gregorian.precision` 判定；"
  "**不把地点置信度当作纪年可信度**。")
A("")
A("---")
A("")

for key, lib in TH["libraries"].items():
    A("## %s" % lib["name"])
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
            f(t["ratio"]), ci(t), pv(t["perm_p_60"]),
            pv(t.get("perm_q_family_thematic"))))
    A("")
    A("- 块长敏感性（合并目标）：p(120)=%s，p(180)=%s。"
      % (pv(lib["combined_block_sensitivity"].get("120")),
         pv(lib["combined_block_sensitivity"].get("180"))))
    A("")

A("## 判读与限制")
A("")
A("- 专题库的率比只描述“该库收录记录在目标干支年的相对密度”，不是历史事件发生率。")
A("- 单个率比偏离 1 不等于关联成立：样本量、目录收录偏差、纪年精度与事件聚簇都会影响结果。")
A("- 战争库与地震库发生机制、记录机制不同，**不合并**为总体“吉凶”结论。")
A("- 所有 p 值按专题族（3 库 × 3 目标）单独 BH 校正，不与主库 60 甲子族混用。")
A("- 未通过校正或方向不稳定的结果，仅作为**待独立验证的探索性信号**保留。")
A("")

with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump({"meta": R["meta"], "thematic": TH}, fh, ensure_ascii=False, indent=1)
with open(OUT_MD, "w", encoding="utf-8") as fh:
    fh.write("\n".join(L))
print("专题报告已写入:", OUT_MD)
print("专题明细 JSON:", OUT_JSON)
