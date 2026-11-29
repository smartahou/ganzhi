# -*- coding: utf-8 -*-
"""历史影响权重评估（1—5级）。

依据每条事件已有的 historical_arc（有史料支持的短/中/长期脉络）做差异化评价，
而非一律默认3。仅对具备 historical_arc 的事件评估；其余事件权重置 null（待评估）。

评估维度（以真实历史影响为依据，不预设吉凶，不为任何干支口径调整）：
  5 = 时代分水岭 / 国家奠基 / 深远制度起点（改变此后数百年走向）
  4 = 重大转折，广泛而长期的连锁影响
  3 = 重要事件，影响清晰但相对有限
  2 = 局部影响 / 过渡性节点
输出 tools/impact_weights.json: {id: {weight, basis}}；并打印分布供核对。
"""
import json
import os
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
d = json.load(open(os.path.join(ROOT, "events.sample.json"), encoding="utf-8"))

# 决定性/时代起点关键词（causal_status）
DECISIVE = ["深远制度起点", "近代史起点", "分水岭", "决定性转折", "制度转型", "建国链",
            "强盛顶点", "兴亡天平的决定性", "决定性", "深远脉络起点", "直接重大转折"]
# 远期影响中的深远结构词
FAR_STRONG = ["两千", "大一统", "帝制", "中央集权", "模板", "范式", "奠定", "此后一千", "此后两千"]
# 重大转折类
MAJOR = ["转折", "由盛转衰", "变革", "分裂", "融合", "衰亡", "兴盛", "篡权", "改制",
         "瓜分", "改革", "试验", "强盛", "危机", "更迭", "反动", "场"]
# 一般重要（有稳定共识的改良/文化/技术/治世）
MODERATE = ["善政", "治世", "恢复", "恤民", "交流", "技术传播", "文化传播", "思想流变",
            "史学", "繁荣", "防灾", "减灾", "救灾", "财政制度", "水利"]
# 局部/过渡
MINOR = ["即位方式", "权力过渡", "即位"]


def assess(arc):
    cs = arc.get("causal_status") or ""
    assessment = arc.get("assessment") or ""
    chains = arc.get("chains") or []
    far = next((c for c in chains if c.get("horizon") == "远期"), {})
    far_txt = (far.get("events") or "") + (far.get("impact") or "")
    full = cs + assessment + far_txt

    if any(k in cs for k in DECISIVE):
        w = 5
        basis = "causal_status:「" + cs + "」→分水岭/深远制度起点"
    elif any(k in full for k in FAR_STRONG):
        w = 5
        basis = "远期影响含深远结构词（" + next((k for k in FAR_STRONG if k in full), "") + "）"
    elif any(k in cs for k in MAJOR):
        w = 4
        basis = "causal_status:「" + cs + "」→重大转折/广泛连锁"
    elif any(k in cs for k in MODERATE):
        w = 3
        basis = "causal_status:「" + cs + "」→重要但影响相对有限"
    elif any(k in cs for k in MINOR):
        w = 2
        basis = "causal_status:「" + cs + "」→局部/过渡性节点"
    else:
        w = 3
        basis = "causal_status:「" + cs + "」→影响中等，凭脉络维持"
    return w, basis


out = {}
dist = collections.Counter()
for e in d["events"]:
    arc = e.get("historical_arc")
    if not arc:
        out[e["id"]] = {"weight": None, "basis": "未经历史影响评估（无 historical_arc），待评估"}
        dist["null"] += 1
        continue
    w, basis = assess(arc)
    out[e["id"]] = {"weight": w, "basis": basis}
    dist[w] += 1

json_path = os.path.join(HERE, "impact_weights.json")
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

print("权重分布:", dict(dist))
print("已评估:", sum(v for k, v in dist.items() if k != "null"), "| 待评估:", dist["null"])
print()
print("=== 有 arc 事件的评估结果（按权重降序） ===")
rows = [(e["id"], e["name"], out[e["id"]]["weight"], out[e["id"]]["basis"])
        for e in d["events"] if e.get("historical_arc")]
rows.sort(key=lambda r: (-(r[2] or 0), r[0]))
for r in rows:
    print(r[2], "|", r[0], "|", r[1][:22], "|", r[3])
