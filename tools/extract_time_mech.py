# -*- coding: utf-8 -*-
# 时间机制案例子集：占问时间/预测时间条件/事项/结果时间/中间状态；不压成吉凶二分类。
import json,re
d=json.load(open("research/oracle_cases/增删卜易_重切_v3_20260616.json",encoding="utf-8"))
allc=d["cases"]; full=[r for r in allc if r.get("记载结果")]
MECH={"月破":["月破","月破"],"旬空":["旬空","空亡","旬内空"],"進神":["進神","进神"],"退神":["退神"],
 "伏神":["伏神","伏藏","伏於","伏于"],"暗動":["暗動","暗动"],"應期":["應期","应期","應在","应在","應於","應于","至期","到期","及期"],
 "出空":["出空","出旬","填實","填实"],"回頭克":["回頭克","回头克"],"沖":["沖","冲"],"合":["六合","合住","合絆","合绊"]}
TIMING=re.compile(r"(今[日]|明[日]|[子丑寅卯辰巳午未申酉戌亥]月|[子丑寅卯辰巳午未申酉戌亥]日|[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]日|出空|填實|填实|旬|本日|至期|果於|果于|應在|应在|卯年|子年|亥年|辰年|酉年|[子丑寅卯辰巳午未申酉戌亥]年)")
def tags(t):
    return [k for k,vs in MECH.items() if any(v in t for v in vs)]
def times(t):
    return list(dict.fromkeys(TIMING.findall(t)))
def rec(r):
    o=r["客观输入"]; blob=(r.get("作者断语") or "")+(r.get("记载结果") or "")+(r.get("原文段") or "")
    return {"id":r["new_id"],"占问时间":{"月建":o["月建"],"日辰":o["日辰"]},"事项":o["所问"],
      "本卦":o["本卦"],"变卦":o.get("变卦"),"旬空":r.get("旬空"),
      "时间机制":tags(blob),"时间短语":times((r.get("作者断语") or "")+(r.get("记载结果") or "")),
      "断语摘要":(r.get("作者断语") or "")[:60],"结果摘要":(r.get("记载结果") or "")[:60]}
sub=[rec(r) for r in full if tags((r.get("作者断语") or "")+(r.get("记载结果") or "")+(r.get("原文段") or ""))]
print("32全链中涉时间机制:",len(sub),"/",len(full))
# 覆盖统计 across all 134
from collections import Counter
cnt=Counter()
for r in allc:
    blob=(r.get("作者断语") or "")+(r.get("记载结果") or "")+(r.get("原文段") or "")
    for k in tags(blob): cnt[k]+=1
print("全134机制提及计数:",dict(cnt))
json.dump({"note":"时间机制子集：仅记录时间条件与事项，不压成吉凶二分类；占问时间=月建/日辰；预测时间条件与结果时间见时间短语/断语/结果摘要",
 "n_fullchain":len(full),"n_subset":len(sub),"subset":sub},
 open("research/oracle_cases/时间机制案例子集_20260616.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("\n== 子集逐条 ==")
for s in sub:
    print("%s %s/%s「%s」机制=%s 时间=%s"%(s["id"],s["占问时间"]["月建"],s["占问时间"]["日辰"],s["事项"],s["时间机制"],s["时间短语"]))
print("\nsaved research/oracle_cases/时间机制案例子集_20260616.json")
