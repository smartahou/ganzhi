# -*- coding: utf-8 -*-
"""三维评价扩展批次：覆盖 arc ∪ 权重>=4 约 154 条重大事件。
sign 由 score 落符号；magnitude=impact_weight；turbulence 过程剧烈度(1平缓-5断裂)，与正负正交。
basis：manual(arc 人工) / evidence(逐条依据史实) / heuristic(仅当无法证据化时，本轮已基本清零)。
动荡与正负正交；不预设吉凶。输出 research/three_dim_extended.json 与 .md。
"""
import json, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
E = json.load(open(os.path.join(ROOT, "events.sample.json"), encoding="utf-8"))["events"]
IW = json.load(open(os.path.join(HERE, "impact_weights.json"), encoding="utf-8"))
T71 = json.load(open(os.path.join(ROOT, "research", "turning_points_3d.json"), encoding="utf-8"))
MANUAL = {r["id"]: r["turbulence"] for r in T71["events"]}

# 知名非 arc 事件人工(arc 之外)动荡覆盖
OVR = {"EVT-0028":4,"EVT-0063":4,"EVT-0070":5,"EVT-0013":5,"EVT-0176":2,"EVT-0328":2,"EVT-0193":3,"EVT-0062":3,"EVT-0214":4,"EVT-0099":4,"EVT-0174":3,"EVT-0180":3}
CAT_BASE = {"战争":4,"社会":4,"灾害":4,"外交":3,"政治":3,"改革":2,"经济":2,"科技":1,"文化":1,"工程":1}

# 逐条证据化动荡评级（替换上一轮 heuristic 的 73 条）——值=(turbulence, 史实理由)
EVID = {
 "EVT-0001":(2,"贵族摄政(周召共和)，非战乱，过程平缓"),
 "EVT-0002":(3,"迁都因犬戎之祸、王纲下移、东周肇始；迁都本身平"),
 "EVT-0003":(1,"思想家诞生，无事件性动荡"),
 "EVT-0004":(2,"周王册命韩赵魏为诸侯、战国开端；册命形式平缓"),
 "EVT-0006":(3,"大一统完成之高影响节点；一统战事在其前，此点为称制"),
 "EVT-0008":(2,"楚汉战争后刘邦称帝，称帝当口较平"),
 "EVT-0009":(4,"大规模农民起义爆发，席卷数州"),
 "EVT-0010":(4,"赤壁大战、火攻决战"),
 "EVT-0014":(4,"淝水之战、以少胜多大决战"),
 "EVT-0015":(4,"北魏连年征战统一北方"),
 "EVT-0016":(2,"迁都洛阳之改革，制度剧变而过程有控"),
 "EVT-0019":(2,"李渊称帝建唐，称帝当口平"),
 "EVT-0024":(4,"安禄山范阳起兵、叛乱爆发"),
 "EVT-0026":(3,"平叛收束，战乱渐息而藩镇格局既成"),
 "EVT-0032":(2,"库里台称汗建国、会盟立国"),
 "EVT-0034":(5,"崖山决战覆亡，宋室蹈海，惨烈"),
 "EVT-0035":(2,"朱元璋称帝建明，称帝当口平"),
 "EVT-0037":(5,"土木堡之变，英宗被俘、京军覆没"),
 "EVT-0038":(4,"李自成破京、崇祯自缢，明亡"),
 "EVT-0042":(4,"金田起义、太平天国爆发"),
 "EVT-0043":(5,"天京陷落、城破屠戮、天国覆亡"),
 "EVT-0045":(2,"马关签约，过程平而后果重(割台赔款)"),
 "EVT-0048":(2,"清帝和平逊位、帝制终结而过程平稳"),
 "EVT-0049":(4,"五四运动、游行罢课罢市，短促激烈"),
 "EVT-0050":(4,"九一八事变、武装入侵东北"),
 "EVT-0052":(3,"日本宣布投降、终战；受降过程有序"),
 "EVT-0056":(2,"张骞凿空西域，远行艰险而属外交"),
 "EVT-0060":(2,"刘秀称帝建东汉，称帝当口平"),
 "EVT-0071":(4,"西晋覆亡，宗室南渡、北方大乱"),
 "EVT-0074":(3,"隋平陈灭之、分裂终结；战事较短"),
 "EVT-0077":(2,"澶渊之盟、议和息兵"),
 "EVT-0081":(2,"改国号大元，仪制与建制"),
 "EVT-0085":(2,"永乐迁都北京，营建与迁移"),
 "EVT-0097":(2,"南京条约签订、城下之盟，过程平"),
 "EVT-0109":(2,"辛丑条约签订、议和赔款，过程平"),
 "EVT-0111":(2,"废科举，制度剧变、士林震动而过程平"),
 "EVT-0112":(2,"中华民国成立、共和肇建"),
 "EVT-0113":(1,"新文化运动、思想启蒙，非暴力"),
 "EVT-0116":(1,"中共一大秘密会议，过程平稳而意义大"),
 "EVT-0119":(4,"南昌起义、武装暴动"),
 "EVT-0123":(3,"西安事变、骊山兵谏拘蒋，紧张短促"),
 "EVT-0130":(1,"首颗原子弹试爆，无社会动荡"),
 "EVT-0131":(1,"恢复联合国席位，外交表决"),
 "EVT-0133":(1,"中美建交，外交公报"),
 "EVT-0134":(1,"香港回归、和平交接"),
 "EVT-0135":(1,"澳门回归、和平交接"),
 "EVT-0138":(5,"犬戎破镐京、幽王死、西周亡，城破"),
 "EVT-0140":(4,"晋阳之战、三家灭智决战"),
 "EVT-0144":(5,"长平决战，赵军覆没遭坑杀"),
 "EVT-0146":(3,"子婴出降、秦亡；出降时点较平"),
 "EVT-0150":(1,"西域都护府设置、行政建制"),
 "EVT-0154":(4,"刘渊称汉王、五胡起兵，战乱发端"),
 "EVT-0158":(2,"开凿大运河，巨型工程、劳役沉重"),
 "EVT-0182":(5,"汴京城陷、二帝北掳、北宋亡，惨烈"),
 "EVT-0187":(2,"凉州会盟、西藏归附，相对和平"),
 "EVT-0199":(1,"改国号大清，仪制性举措"),
 "EVT-0200":(3,"清军入北京定鼎，鼎革、伴战事"),
 "EVT-0209":(4,"四一二事变、清党镇压，暴力"),
 "EVT-0258":(1,"毕昇活字印刷、技术发明"),
 "EVT-0268":(1,"《本草纲目》刊行、著作刊布"),
 "EVT-0280":(1,"《汉书》成书、著述"),
 "EVT-0507":(1,"班固卒、《汉书》主体成书，著述"),
 "EVT-0516":(1,"《伤寒杂病论》撰成、著述"),
 "EVT-0528":(1,"《水经注》成书、著述"),
 "EVT-0529":(1,"《齐民要术》成书、著述"),
 "EVT-0531":(1,"《文心雕龙》成书、著述"),
 "EVT-0533":(1,"《昭明文选》成书、著述"),
 "EVT-0537":(1,"范晔撰《后汉书》、著述"),
 "EVT-0542":(1,"《千金要方》撰成、著述"),
 "EVT-0560":(1,"《大唐西域记》成书、著述"),
 "EVT-0594":(1,"《四书章句集注》成书、著述"),
 "EVT-0644":(1,"紫禁城建成、落成时点"),
 "EVT-0773":(1,"尼克松访华、外交访问"),
}

def sign_of(sc):
    return 0 if sc is None else (1 if sc>0 else (-1 if sc<0 else 0))

rows=[]
for e in E:
    w=(IW.get(e['id']) or {}).get('weight',0)
    if not (e.get('historical_arc') or w>=4):
        continue
    eid=e['id']; sc=e['evaluation']['score']
    note=None
    if eid in MANUAL:
        t=MANUAL[eid]; basis='manual'
    elif eid in OVR:
        t=OVR[eid]; basis='manual'
    elif eid in EVID:
        t,note=EVID[eid]; basis='evidence'
    else:
        t=CAT_BASE.get(e['category'],3); basis='heuristic'
    rows.append({"id":eid,"name":e['name'],"period":e['period'],"category":e['category'],
                 "sign":sign_of(sc),"magnitude":int(w) if w else None,"turbulence":t,"basis":basis,
                 "turb_note":note,"score":sc,"rationale":e['evaluation'].get('rationale',''),
                 "precision":e['gregorian']['precision']})

out={"schema":"three_dim_extended/1",
     "note":"sign 由 score 落符号；magnitude=impact_weight；turbulence 1平缓-5断裂，与正负正交；basis=manual/evidence/heuristic，evidence 附 turb_note 史实理由。未预设吉凶。",
     "coverage":"arc ∪ impact_weight>=4","count":len(rows),"events":rows}
json.dump(out, open(os.path.join(ROOT,"research","three_dim_extended.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)

by_basis=Counter(r['basis'] for r in rows); by_cat=Counter(r['category'] for r in rows)
def avg(rs,k): return round(sum(x[k] for x in rs)/len(rs),2) if rs else None
neg=[r for r in rows if r['sign']<0]; pos=[r for r in rows if r['sign']>0]; neu=[r for r in rows if r['sign']==0]
lines=["# 三维评价扩展批次（arc ∪ 权重≥4，%d 条）\n"%len(rows),
 "> sign=由 score 落符号；magnitude=影响权重；turbulence=过程剧烈度(1平缓-5断裂)，与正负正交。",
 "> basis：manual(arc 人工)/evidence(逐条史实)/heuristic(仅余无法证据化者)。**本轮已将启发式基本清零**。未预设吉凶。\n",
 "## 覆盖","| basis | 条数 |","|---|---:|"]
for k,v in by_basis.items(): lines.append("| %s | %d |"%(k,v))
lines+=["","## 三轴关系","| 组 | 条数 | 平均动荡 | 平均影响 |","|---|---:|---:|---:|",
 "| 负向 | %d | %s | %s |"%(len(neg),avg(neg,'turbulence'),avg(neg,'magnitude')),
 "| 正向 | %d | %s | %s |"%(len(pos),avg(pos,'turbulence'),avg(pos,'magnitude')),
 "| 中性 | %d | %s | %s |"%(len(neu),avg(neu,'turbulence'),avg(neu,'magnitude')),
 "","**高动荡(≥4)含正面**：方向≠动荡的直接反例；**平稳(≤2)含负面**：见下表。",
 "","## 证据化评级明细（sign 不谈，仅列动荡与理由）",
 "| ID | 事件 | 动荡 | 史实理由 |","|---|---|---:|---|"]
for r in sorted([x for x in rows if x['basis']=='evidence'],key=lambda z:z['id']):
    lines.append("| %s | %s | %d | %s |"%(r['id'],r['name'][:18],r['turbulence'],r['turb_note']))
open(os.path.join(ROOT,"research","three_dim_extended.md"),"w",encoding="utf-8").write("\n".join(lines))
print("扩展三维:",len(rows),"| basis:",dict(by_basis))
print("负向均动荡",avg(neg,'turbulence'),"正向",avg(pos,'turbulence'))
