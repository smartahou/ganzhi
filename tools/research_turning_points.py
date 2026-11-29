# -*- coding: utf-8 -*-
"""研究分析：为 71 条重大转折(historical_arc)生成三维评价底表。
三维：
  sign       正负影响  (-1 负 / 0 中性或相抵 / +1 正) —— 由现有 evaluation.score 落符号
  magnitude  影响程度  (1-5) —— 直接复用 impact_weights 的长期影响权重
  turbulence 动荡程度  (1 平缓渐进 … 5 剧烈断裂) —— 本轮新增，人工依据史实赋值
动荡与正负正交：平稳可负面、动荡可正面。输出 research/turning_points_3d.json 与 .md 表。
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
E = json.load(open(os.path.join(ROOT, "events.sample.json"), encoding="utf-8"))["events"]
IW = json.load(open(os.path.join(HERE, "impact_weights.json"), encoding="utf-8"))

# 动荡程度人工赋值（依据：过程是否伴随大规模暴力/断裂/突发，而非结果好坏）
TURB = {
 "EVT-0005":2,"EVT-0018":2,"EVT-0020":4,"EVT-0023":5,"EVT-0029":2,"EVT-0030":5,
 "EVT-0041":4,"EVT-0044":4,"EVT-0046":2,"EVT-0047":4,"EVT-0051":5,"EVT-0053":2,
 "EVT-0058":2,"EVT-0062":3,"EVT-0068":4,"EVT-0076":5,"EVT-0103":3,"EVT-0121":4,
 "EVT-0122":1,"EVT-0132":1,"EVT-0136":1,"EVT-0156":4,"EVT-0162":3,"EVT-0175":4,
 "EVT-0190":4,"EVT-0194":3,"EVT-0198":4,"EVT-0204":4,"EVT-0206":1,"EVT-0207":2,
 "EVT-0215":5,"EVT-0218":1,"EVT-0219":1,"EVT-0243":1,"EVT-0244":1,"EVT-0245":1,
 "EVT-0246":1,"EVT-0247":1,"EVT-0248":2,"EVT-0249":1,"EVT-0251":2,"EVT-0253":1,
 "EVT-0254":2,"EVT-0255":2,"EVT-0257":2,"EVT-0260":2,"EVT-0262":1,"EVT-0265":1,
 "EVT-0266":2,"EVT-0267":1,"EVT-0272":2,"EVT-0274":1,"EVT-0278":2,"EVT-0281":1,
 "EVT-0282":1,"EVT-0285":2,"EVT-0286":2,"EVT-0287":2,"EVT-0288":2,"EVT-0289":2,
 "EVT-0290":2,"EVT-0291":3,"EVT-0292":1,"EVT-0293":2,"EVT-0294":4,"EVT-0295":4,
 "EVT-0296":4,"EVT-0297":4,"EVT-0298":3,"EVT-0299":3,"EVT-0300":3,
}
# 动荡赋值理由（简短）
TURB_WHY = {
 "EVT-0020":"玄武门伏杀建成元吉","EVT-0023":"八年战乱两京陷落","EVT-0030":"城破亡国二帝北掳",
 "EVT-0041":"战争失败割地","EVT-0044":"海陆战败丧师","EVT-0047":"武装起义各省独立",
 "EVT-0051":"全面战争爆发","EVT-0068":"高平陵政变夺权","EVT-0076":"遍及半壁的农民战争",
 "EVT-0103":"辛酉宫廷政变","EVT-0121":"战略转移远征","EVT-0156":"边镇兵变连锁","EVT-0162":"灭国之战",
 "EVT-0175":"灭国之役","EVT-0190":"遍及南北的起义","EVT-0198":"决战惨败","EVT-0204":"中枢内讧大屠杀",
 "EVT-0215":"十年动乱","EVT-0291":"夺嫡继位疑云","EVT-0294":"大饥荒","EVT-0295":"旱荒",
 "EVT-0296":"饥荒酿乱","EVT-0297":"旱蝗大饥",
}

def sign_of(sc):
    if sc is None: return 0
    return 1 if sc > 0 else (-1 if sc < 0 else 0)

rows = []
for e in E:
    if not e.get("historical_arc"):
        continue
    eid = e["id"]
    sc = e["evaluation"]["score"]
    w = (IW.get(eid) or {}).get("weight")
    t = TURB.get(eid)
    rows.append({
        "id": eid, "name": e["name"], "period": e["period"], "category": e["category"],
        "score": sc, "sign": sign_of(sc), "magnitude": w, "turbulence": t,
        "turbulence_note": TURB_WHY.get(eid, ""),
        "rationale": e["evaluation"].get("rationale", ""),
        "precision": e["gregorian"]["precision"],
        "gregorian_display": e["gregorian"].get("display"),
    })

# 校验覆盖
missing = [r["id"] for r in rows if r["magnitude"] is None or r["turbulence"] is None]
print("arc 行:", len(rows), " 缺 magnitude/turbulence:", missing)

out = {"schema": "turning_points_3d/1",
       "axes": {"sign": "正负影响 -1/0/+1（由 evaluation.score 落符号）",
                "magnitude": "影响程度 1-5（= impact_weights 长期影响权重）",
                "turbulence": "动荡程度 1 平缓-5 剧烈断裂（与正负正交，过程暴力/断裂程度）"},
       "note": "动荡≠负面，平稳≠正面；magnitude 衡量长期影响大小，不表方向；三轴独立。",
       "events": rows}
json.dump(out, open(os.path.join(ROOT, "research", "turning_points_3d.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# 生成 markdown 表
lines = ["| ID | 事件 | 时期 | 正负(sign) | 影响程度 | 动荡程度 | 现精度 |",
         "|---|---|---|---:|---:|---:|---|"]
sg = {-1:"负 −",0:"中性 0",1:"正 +"}
for r in rows:
    lines.append("| %s | %s | %s | %s | %d | %d | %s |" % (
        r["id"], r["name"][:24], r["period"], sg[r["sign"]], r["magnitude"], r["turbulence"], r["precision"]))
open(os.path.join(ROOT, "research", "turning_points_3d.md"), "w", encoding="utf-8").write("\n".join(lines))

# 统计三轴关系（支撑“动荡≠负面”）
import statistics as st
neg=[r for r in rows if r["sign"]<0]; pos=[r for r in rows if r["sign"]>0]; neu=[r for r in rows if r["sign"]==0]
def avg(rs,k): return round(sum(r[k] for r in rs)/len(rs),2) if rs else None
print("负事件n=%d 平均动荡=%.2f | 正事件n=%d 平均动荡=%.2f | 中性n=%d" % (
    len(neg), avg(neg,'turbulence'), len(pos), avg(pos,'turbulence'), len(neu)))
print("高动荡(t>=4)中 正/中/负:", sum(1 for r in rows if r['turbulence']>=4 and r['sign']>0),
      sum(1 for r in rows if r['turbulence']>=4 and r['sign']==0),
      sum(1 for r in rows if r['turbulence']>=4 and r['sign']<0))
print("平稳(t<=2)中 正/中/负:", sum(1 for r in rows if r['turbulence']<=2 and r['sign']>0),
      sum(1 for r in rows if r['turbulence']<=2 and r['sign']==0),
      sum(1 for r in rows if r['turbulence']<=2 and r['sign']<0))
print("写出 research/turning_points_3d.json / .md")
