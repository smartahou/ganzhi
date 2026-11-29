# -*- coding: utf-8 -*-
"""干支研究档案生成：为 10 天干 / 12 地支 / 60 甲子 建立数据驱动的可继承档案。
- 数据层：每个干支的年数(n_years)、事件数(n_events)、相对年率比(yrr)，以及落入其中的重大事件(arc 或 权≥4)。
- 文化层：天干五行阴阳、地支生肖五行、若干甲子的传统说法（明确标为术数/谶纬文化，非证据）。
- 结论保持开放：未发现稳健关联≠证明不存在；不预设吉凶。统计显著性以 research/systems_research.md 为准，此处不重复检验。
输出 research/ganzhi_archives.json 与 .md。
"""
import json, os
from collections import defaultdict

HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
E=json.load(open(os.path.join(ROOT,"events.sample.json"),encoding="utf-8"))["events"]
IW=json.load(open(os.path.join(HERE,"impact_weights.json"),encoding="utf-8"))
STEMS="甲乙丙丁戊己庚辛壬癸"; BRANCHES="子丑寅卯辰巳午未申酉戌亥"
STEM_WX={"甲":"木阳","乙":"木阴","丙":"火阳","丁":"火阴","戊":"土阳","己":"土阴","庚":"金阳","辛":"金阴","壬":"水阳","癸":"水阴"}
BR_ZX={"子":"鼠·水","丑":"牛·土","寅":"虎·木","卯":"兔·木","辰":"龙·土","巳":"蛇·火","午":"马·火","未":"羊·土","申":"猴·金","酉":"鸡·金","戌":"狗·土","亥":"猪·水"}

# 逐干支"可检验历史认识"：文化声称/支持证据/反例/适用范围/可能机制/置信程度（诚实评估，多为低/未支持）
READ={
 "S:甲":("木·阳·生发之始；甲子为六十甲子历元","甲子作为纪元象征是文化事实(非因果)","历代甲子年治乱并存","文化纪年象征","无自然机制","对'甲主吉/开端'——低且未支持"),
 "S:乙":("木·阴·柔韧","—","乙年事件无系统偏向","—","无","低"),
 "S:丙":("火·阳·显赫；与丁合称'丙丁'，南宋《丙丁龟鉴》附会'红羊劫'(丙午丁未)","谶纬文本真实存在(文化史)","丙午丁未合并年率比<1；1906丙午清廷预备立宪(向善)、1911辛亥正面革命不在丙丁","谶纬/文化记忆","事后选择+记录偏差","对'丙午丁未必灾'——被反例削弱，低"),
 "S:丁":("火·阴；丁未属'红羊'说","同上谶纬文本","丁未年多平淡，正负并存","谶纬","选择偏差","低"),
 "S:戊":("土·阳·厚载中正；戊戌1898变法成改革符号","戊戌变法确为文化符号","戊年非皆变局","个别年份叙事","无","低"),
 "S:己":("土·阴；无专门谶纬","—","己年无偏","—","无","低"),
 "S:庚":("金·阳·肃杀、主更革；'庚子多事'(1840/1900/1960/2020)","若干净子年确有大事(叙事素材)","更多庚子年平淡；stem整体yrr不显著；选择性记忆","个别年份，非stem规律","巧合+确认偏误","对'庚子必乱'——低"),
 "S:辛":("金·阴；辛酉1861政变等个别年","个别辛酉年有大事","stem整体无偏","个别年份","巧合","低"),
 "S:壬":("水·阳；无专门谶纬","—","壬年无偏","—","无","低"),
 "S:癸":("水·阴；无专门谶纬","—","癸年无偏","—","无","低"),
 "B:子":("鼠·水；子月/子时阴极阳生(历法节气意义真实)","节气历法意义(非事件预测)","年事件无偏","历法","无","低"),
 "B:丑":("牛·土","—","无偏","—","无","低"),
 "B:寅":("虎·木","—","无偏","—","无","低"),
 "B:卯":("兔·木","—","无偏","—","无","低"),
 "B:辰":("龙·土(龙为文化象征)","文化象征(非因果)","无偏","文化","无","低"),
 "B:巳":("蛇·火","—","无偏","—","无","低"),
 "B:午":("马·火；午为阳极(近夏至)","节气历法意义","年事件无偏；丙午说见丙","历法","无","低"),
 "B:未":("羊·土；丁未红羊说","谶纬文本","同上反例","谶纬","选择偏差","低"),
 "B:申":("猴·金","—","无偏","—","无","低"),
 "B:酉":("鸡·金","—","无偏","—","无","低"),
 "B:戌":("狗·土；戊戌见戊","—","无偏","—","无","低"),
 "B:亥":("猪·水","—","无偏","—","无","低"),
}

def gz_of_year(Y):
    i=(Y-4)%60; return STEMS[i%10]+BRANCHES[i%12]

# 窗口：以数据覆盖年为界（天文纪年）
years=[e["gregorian"]["start"]["year"] for e in E if e["gregorian"].get("start")]
YMIN,YMAX=min(years),max(years)
allyears=list(range(YMIN,YMAX+1))

def is_major(e):
    w=(IW.get(e["id"]) or {}).get("weight",0) or 0
    return bool(e.get("historical_arc")) or w>=4

# 统计
stem_ev=defaultdict(list); br_ev=defaultdict(list); jz_ev=defaultdict(list)
for e in E:
    gz=(e.get("ganzhi") or {}).get("year")
    if not gz: continue
    yr=e["gregorian"]["start"]["year"]
    rec=(e["id"],e["name"],yr,is_major(e))
    stem_ev[gz[0]].append(rec); br_ev[gz[1]].append(rec); jz_ev[gz].append(rec)

stem_ny=defaultdict(int); br_ny=defaultdict(int); jz_ny=defaultdict(int)
for Y in allyears:
    i=(Y-4)%60; stem_ny[STEMS[i%10]]+=1; br_ny[BRANCHES[i%12]]+=1; jz_ny[STEMS[i%10]+BRANCHES[i%12]]+=1

TOT_E=sum(len(v) for v in stem_ev.values()); TOT_Y=len(allyears)
def yrr(ne,ny):
    rest_e=TOT_E-ne; rest_y=TOT_Y-ny
    if ny==0 or rest_y==0 or ne==0: return None
    return round((ne/ny)/(rest_e/rest_y),3)

def majors(recs):
    return sorted([r for r in recs if r[3]], key=lambda r:r[2])

stems=[]
for s in STEMS:
    recs=stem_ev.get(s,[])
    stems.append({"stem":s,"wuxing":STEM_WX[s],"n_years":stem_ny[s],"n_events":len(recs),
                  "yrr":yrr(len(recs),stem_ny[s]),
                  "majors":[{"id":i,"name":n,"year":y} for i,n,y,_ in majors(recs)]})
branches=[]
for b in BRANCHES:
    recs=br_ev.get(b,[])
    branches.append({"branch":b,"zodiac_wx":BR_ZX[b],"n_years":br_ny[b],"n_events":len(recs),
                     "yrr":yrr(len(recs),br_ny[b]),
                     "majors":[{"id":i,"name":n,"year":y} for i,n,y,_ in majors(recs)]})
jiazi=[]
for i in range(60):
    gz=STEMS[i%10]+BRANCHES[i%12]; recs=jz_ev.get(gz,[])
    jiazi.append({"jiazi":gz,"n_years":jz_ny[gz],"n_events":len(recs),"yrr":yrr(len(recs),jz_ny[gz]),
                  "majors":[{"id":idx,"name":n,"year":y} for idx,n,y,_ in majors(recs)]})

out={"schema":"ganzhi_archives/1",
 "window":{"y_min":YMIN,"y_max":YMAX,"n_years":TOT_Y,"n_events_with_year_gz":TOT_E},
 "note":"数据层为事件索引与相对年率比(yrr，仅描述、不作显著性断言；显著性见 systems_research.md)。文化层为术数/谶纬传统，非因果证据。结论开放：未发现稳健关联≠证明不存在。",
 "stems":stems,"branches":branches,"jiazi":jiazi}
json.dump(out,open(os.path.join(ROOT,"research","ganzhi_archives.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)

# ---- markdown ----
def mj(recs,limit=6):
    ms=majors(recs)
    return "；".join("%s(%s)"%(n,("前%d"%(-y+1)) if y<=0 else y) for _,n,y,_ in ms[:limit]) or "—"

L=["# 干支研究档案（十天干 · 十二地支 · 六十甲子）\n",
 "> 由 `tools/build_ganzhi_archives.py` 从主库生成，数据窗口 %d—%d（%d 年，%d 条有年干支事件）。"%(YMIN,YMAX,TOT_Y,TOT_E),
 "> **数据层**只做索引与相对年率比(yrr)描述；**显著性结论以实现有 `research/systems_research.md` 为准**（未发现稳健关联）。",
 "> **文化层**（五行阴阳、生肖、红羊劫等）是术数/谶纬传统，**不是因果证据**。",
 "> 结论保持开放：**未发现稳健关联 ≠ 证明不存在关联**；任何干支不预设吉凶。\n",
 "## 1. 十天干档案\n",
 "| 天干 | 五行阴阳 | 年数 | 事件数 | 年率比yrr | 重大事件(节选) |","|---|---|---:|---:|---:|---|"]
for s in stems:
    L.append("| %s | %s | %d | %d | %s | %s |"%(s["stem"],s["wuxing"],s["n_years"],s["n_events"],s["yrr"],mj(stem_ev.get(s["stem"],[]))))
L+=["","## 2. 十二地支档案\n",
 "| 地支 | 生肖·五行 | 年数 | 事件数 | 年率比yrr | 重大事件(节选) |","|---|---|---:|---:|---:|---|"]
for b in branches:
    L.append("| %s | %s | %d | %d | %s | %s |"%(b["branch"],b["zodiac_wx"],b["n_years"],b["n_events"],b["yrr"],mj(br_ev.get(b["branch"],[]))))
L+=["","## 3. 六十甲子档案（全表）\n",
 "| 甲子 | 年数 | 事件数 | yrr | 重大事件(节选) |","|---|---:|---:|---:|---|"]
for j in jiazi:
    L.append("| %s | %d | %d | %s | %s |"%(j["jiazi"],j["n_years"],j["n_events"],j["yrr"],mj(jz_ev.get(j["jiazi"],[]),limit=4)))

# 文化层与反例
L+=["","## 4. 文化层与反例（重要，防确认偏误）\n",
 "- **丙午/丁未 =「红羊劫」**：源出南宋柴望《丙丁龟鉴》，系事后选择性罗列灾祸的谶纬文本。见 `research/干支研究知识库.md`。",
 "- **丙午丁未反例并存**：1906 丙午清廷宣示**预备立宪**（改革向）；1966 丙午文革开始（负面）；而近代重大正面的**辛亥革命在辛亥年（1911）**、不在红羊之列。同一族年份正负并存，合并年率比 <1（见 systems_research），**不支持「必灾」**。",
 "- **庚子**：1840 庚子（鸦片战争爆发）、1900 庚子（八国联军）确为多事之秋，但 1960 庚子、2020 庚子等亦须逐事分析，不能以干支反推因果。",
 "- **辛酉**：1861 辛酉政变；但辛酉年亦多平淡之年——**索引相邻即因果是典型幻觉**。\n",
 "## 5. 阶段性认识与待验证假说\n",
 "**阶段性认识**：",
 "1. 各天干/地支/甲子的 yrr 多在随机波动范围内，且跨来源不重复（systems_research 已用块内随机化 + BH-FDR 验证，均不显著）。",
 "2. 事件数的多寡受**记录密度**（明清以来史料更密）与**选样**（本库为重大事件精选）强烈影响，不可当因果。",
 "3. 干支首先是历法坐标；红羊等属文化记忆，不是自然律。\n",
 "**待验证假说（保持开放，需预注册复现）**：",
 "- H1：在**控制记录密度与时代**后，某些甲子是否存在极弱但真实的偏置？（本库弱关联检验力仅 7–12%，不能排除。）",
 "- H2：丙午丁未效应若存在，是否只是「灾祸类事件记录更易被附会」的选择效应？",
 "- H3：干支若与事件相关，机制上只能经由「历法—季节—农业—动乱」等中介，可检验中介而非干支本身。\n",
 "## 6. 不确定性\n",
 "1. 弱关联检验力有限（7–12%）：**不显著 ≠ 不存在**。",
 "2. 研究者自由度（块长/分层/焦点甲子/检验族）须事先固定并全报，否则 q 值不可信。",
 "3. 年精度事件无法排除年内月日与干支月混淆；历法口径（正朔/年界）须声明。\n",
 "## 7. 继承指引\n",
 "- 扩展统计前先读 `formal_research_20260616.md` 的方法修复与模拟校准；**不要**再用与干支标签绑定的全局自助 p。",
 "- 若要研究某甲子：预注册焦点 + 块内随机化 + 分族 BH + 报块长敏感性与检验力；缺一即未成立。",
 "- 本档案的 `majors` 仅供**索引查阅**（哪个重大事件落在哪个干支年），**不是**关联证据。",
 "",
 "## 8. 逐干支可检验的历史认识（支持/反例/范围/机制/置信）\n",
 "> 以下为策展认识，非机械赋权；yrr 见上表。多数置信为**低/未支持**——**未发现稳健关联≠证明不存在**。\n",
 "### 十天干"]
for s in stems:
    r=READ.get("S:"+s["stem"],("—","—","—","—","—","低"))
    L+=["**%s（%s）** ｜ yrr=%s，事件%d ｜ 重大：%s"%(s["stem"],s["wuxing"],s["yrr"],s["n_events"],mj(stem_ev.get(s["stem"],[]),3)),
        "- 传统/文化：%s"%r[0],"- 支持证据：%s"%r[1],"- 反例：%s"%r[2],"- 适用范围：%s"%r[3],"- 可能机制：%s"%r[4],"- 置信程度：%s"%r[5],""]
L.append("### 十二地支")
for b in branches:
    r=READ.get("B:"+b["branch"],("—","—","—","—","—","低"))
    L+=["**%s（%s）** ｜ yrr=%s，事件%d ｜ 重大：%s"%(b["branch"],b["zodiac_wx"],b["yrr"],b["n_events"],mj(br_ev.get(b["branch"],[]),3)),
        "- 传统/文化：%s"%r[0],"- 支持证据：%s"%r[1],"- 反例：%s"%r[2],"- 适用范围：%s"%r[3],"- 可能机制：%s"%r[4],"- 置信程度：%s"%r[5],""]
open(os.path.join(ROOT,"research","ganzhi_archives.md"),"w",encoding="utf-8").write("\n".join(L))
print("已生成干支档案：天干/地支/甲子 =",len(stems),len(branches),len(jiazi))
print("窗口",YMIN,YMAX,"事件(有年干支)",TOT_E)
print("示例 丙午:",[ (x['name'],x['year']) for x in jiazi[[z['jiazi'] for z in jiazi].index('丙午')]['majors'][:6]])
