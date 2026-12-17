# -*- coding: utf-8 -*-
"""R11z: unified scoped pattern evidence; no global winner from a local gate."""
from collections import defaultdict
from . import textual_patterns, special_priority, indirect_officer, formation_scope, month_family

def summarize(evidence):
    grouped=defaultdict(list)
    for e in evidence:
        grouped[e["格"]].append(e)
    rows=[]
    for name, items in sorted(grouped.items()):
        active=[e for e in items if e["状态"]!="入口不符"]
        if not active:
            continue
        support=[e["ID"] for e in active if e["状态"]=="所列通过"]
        adverse=[e["ID"] for e in active if e["状态"] in ("有忌","限定排除","路线阻碍")]
        redirects=[{"证据":e["ID"],"目标":e["改取"]} for e in active if e.get("改取")]
        contradictions=[e["ID"] for e in active if e["状态"]=="读法不可满足"]
        rows.append({"格":name,"证据": [e["ID"] for e in active],
                     "字面通过":support,"限制或忌项":adverse,"局部改取":redirects,
                     "不可满足的读法":contradictions,
                     "并列审查":bool((support and adverse) or (redirects and (support or adverse)) or len({x["目标"] for x in redirects})>1),
                     "实际成破":"欠定"})
    return rows

def inspect(chart):
    literal=textual_patterns.inspect(chart)
    special=special_priority.inspect(chart)
    indirect=indirect_officer.inspect(chart)
    formation=formation_scope.inspect(chart)
    month=month_family.inspect(chart)
    evidence=[]
    def add(i,name,domain,status,source,detail,**extra):
        evidence.append({"ID":i,"格":name,"语义域":domain,"状态":status,
                         "依据":source,"细节":detail,**extra})
    for i,r in enumerate(literal["逐条裁决"]):
        status={"入口不符":"入口不符","入口字面有忌":"有忌",
                "入口解释待辨":"待辨","所列字面条件通过":"所列通过"}[r["字面裁决"]]
        add("A:%02d"%i,r["格"],"限定条文字面",status,r["依据"],r["字面忌项"]+r["另查"])
    for i,r in enumerate(special["逐读法"]):
        status={"入口不符":"入口不符","该读法排除":"限定排除","有忌待辨":"有忌",
                "所检未见忌项":"所列通过"}[r["字面裁决"]]
        add("SP:%02d"%i,r["格"],"限定读法",status,r["依据"],r["命中"],读法=r["读法"],限制=r["限制"])
    for i,r in enumerate(special["明本局部取舍"]):
        if r["条文改取"]:
            add("M:%02d"%i,r["原格"],"明本文本改取","改取",r["依据"],[r["时柱"]],改取=r["条文改取"])
        else:
            add("M:%02d"%i,r["原格"],"明本文本入口","有忌" if r.get("透正官") else "待辨",r["依据"],r.get("减分结构候选",[]))
        if "全藏无官读法" in r:
            add("M:%02d:absence"%i,r["原格"],"结构逻辑","读法不可满足",r["依据"],[r["全藏无官读法"]])
    for r in indirect["路线"]:
        add("V:"+r["规则"],r["格"],"虚邀路线","路线阻碍" if r["原局"]["条文阻碍"] else "结构候选",
            r["依据"],r["原局"]["条文阻碍"],虚目标=r["虚目标支"],目标官=r["目标正官干"])
    for r in formation["逐局"]:
        proof=r["结构证明"]
        add("F:"+r["局"],r["格"],"全字结构","结构候选",r["依据"],[r["局"]])
        for key,label in (("全藏无官杀可满足","官杀"),("全藏无财可满足","财")):
            if not proof[key]:
                add("F:"+r["局"]+":"+label,r["格"],"结构逻辑","读法不可满足",
                    r["依据"],["全藏无"+label+"与本局全字入口互斥"])
    ids=[r["ID"] for r in evidence]
    if len(set(ids))!=len(ids):
        raise ValueError("duplicate evidence IDs")
    return {"证据":evidence,"逐格":summarize(evidence),
            "月令证据":{"已列类别":month["已列类别并集"],"跨已列唯一":month["跨已列读法唯一类别"],
                        "实际司令":"欠定","实际取格":"欠定"},
            "虚邀竞争":indirect["路线并见"],
            "实际唯一格":"欠定",
            "限制":"并列审查不是逻辑矛盾证明；只有结构逻辑域标记不可满足。无多数投票、无统一排除、无实际成破裁决。"}
