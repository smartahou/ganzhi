# -*- coding: utf-8 -*-
"""R12a: joint feasibility of the existing *local* use routes.

All positive edge requirements and non-edge predicates are unit clauses;
multi-literal clauses consist solely of alternative ineffective edges.
Thus unit consistency + not falsifying any negative clause is sufficient
for feasibility of this restricted CNF. No inference of actual efficacy.
"""
from collections import Counter
from itertools import combinations
from . import route_dependencies as dep, use_candidates, alternative_use

def joint(clauses):
    """Exact compatibility for the restricted route schema, fail closed otherwise."""
    values={}
    for c in clauses:
        if not c:
            return {"状态":"所检条件互斥","冲突":[[]]}
        if len(c)==1:
            a=c[0]
            k=a[:-1]
            if k in values and values[k]!=a[-1]:
                return {"状态":"所检条件互斥","冲突":[list(k)+[values[k]],list(a)]}
            values[k]=a[-1]
        elif not all(a[0]=="边" and a[-1]=="失效" for a in c):
            raise ValueError("unsupported disjunctive route schema")
    for c in clauses:
        if all(a[:-1] in values and values[a[:-1]]!=a[-1] for a in c):
            return {"状态":"所检条件互斥","冲突":[list(a[:-1])+[values[a[:-1]]] for a in c],
                    "受阻子句":[list(a) for a in c]}
    return {"状态":"存在相容假设","冲突":[]}

def routes(old,new):
    out=[]
    def add(route,family,carrier,origin):
        # The unified production call uses only unknown edge/predicate states.
        # Reject preassigned routes here rather than silently discarding facts.
        conditions=route.get("条件")
        if conditions is None:
            conditions=sum((route[k] for k in ("已满足条件","冲突条件","未决条件")),[])
        if any(c["状态"]!="欠定" for c in conditions):
            raise ValueError("joint audit requires unassigned route conditions")
        clauses=dep.normalize(route,carrier)
        out.append({"ID":"R%04d"%len(out),"族":family,"载体":carrier,
                    "来源":origin,"路线":route.get("方案",route.get("路线")),
                    "clauses":clauses})
    for row in old["逐载体比较"]:
        for route in row["所检路线"]:
            add(route,row["族"],row["载体"]["id"],"基础六格")
    for route in new["直接任财路线"]:
        add(route,"财",route["载体"]["id"],"直接任财")
    for route in new["印护官路线"]:
        add(route,"官",route["官载体"]["id"],"印护官")
    return out

def triple_conflicts(rs, incompatible_pairs, limit=12):
    """Find all minimal triple conflicts for the current <=2-literal schema.

    A unit clash always has a single or pair witness. A two-literal negative
    clause can be falsified by two positive units from two other routes.
    Index those units instead of enumerating all triples. For a clause of
    length >2, fail closed: the current completeness claim no longer holds.
    """
    units={}
    for i,r in enumerate(rs):
        for c in r["clauses"]:
            if len(c)==1:
                units.setdefault(c[0],set()).add(i)
            elif len(c)>2:
                raise ValueError("triple audit requires clauses of arity <= 2")
    found={}
    for i,r in enumerate(rs):
        for c in r["clauses"]:
            if len(c)!=2:
                continue
            if not all(a[0]=="边" and a[-1]=="失效" for a in c):
                raise ValueError("unsupported triple clause")
            a,b=(a[:-1]+("有效",) for a in c)
            for j in units.get(a,()):
                for k in units.get(b,()):
                    indices=tuple(sorted((i,j,k)))
                    if len(set(indices))!=3 or any(p in incompatible_pairs for p in combinations(indices,2)):
                        continue
                    found.setdefault(indices,{"路线":[rs[x]["ID"] for x in indices],
                                              "禁止路径所属路线":r["ID"],
                                              "受阻子句":[list(x) for x in c],
                                              "要求有效的路线":[rs[j]["ID"],rs[k]["ID"]]})
    return {"最小三路线互斥数":len(found),
            "样例":[found[k] for k in sorted(found)[:limit]],
            "范围":"当前每条负路径最多两边；排除已互斥的路线对，不声明实际格局互斥。"}

def inspect(graph, old=None, new=None, *, example_limit=12):
    if old is None:
        old=use_candidates.compare(graph)
    if new is None:
        new=alternative_use.inspect(graph)
    rs=routes(old,new)
    pairs=Counter()
    groups={}
    examples=[]
    incompatible_pairs=set()
    index={r['ID']:i for i,r in enumerate(rs)}
    # Aggregate all pairs, retain only a bounded number of detailed examples.
    # Exact duplicate conditions are not independent evidence or votes.
    for a,b in combinations(rs,2):
        group=" / ".join(sorted((a["族"],b["族"])))
        record=groups.setdefault(group,{"对数":0,"互斥":0,"相容":0})
        record["对数"]+=1
        result=joint(a["clauses"]+b["clauses"])
        state=result["状态"]
        pairs[state]+=1
        if state=="所检条件互斥":
            record["互斥"]+=1
            incompatible_pairs.add((index[a["ID"]],index[b["ID"]]))
            if len(examples)<example_limit:
                examples.append({"路线A":a["ID"],"路线B":b["ID"],**result})
        else:
            record["相容"]+=1
    family_rows=Counter(r["族"] for r in rs)
    records=[{k:v for k,v in r.items() if k!="clauses"} for r in rs]
    return {"路线索引":records,"分族路线数":dict(family_rows),"路线对数":sum(pairs.values()),
            "所检条件互斥对数":pairs["所检条件互斥"],
            "存在相容假设对数":pairs["存在相容假设"],
            "分族配对":groups,"冲突样例":examples,
            "高阶冲突":triple_conflicts(rs,incompatible_pairs,example_limit),
            "实际用神":"欠定","限制":"相容是存在一组未证的共同假设，不证明两路实际有效或可兼取；互斥只针对两条指定完整局部路线。路线数不作为投票或力量。"}
