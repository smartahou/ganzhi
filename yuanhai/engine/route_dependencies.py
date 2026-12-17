# -*- coding: utf-8 -*-
"""R11s: exact minimum missing-fact certificate for a single scoped route.

A certificate is a hypothetical sufficient partial assignment to the tested
conditions, not evidence, an instruction to assume a fact, or a final use.
"""

def normalize(route, carrier=None):
    """Translate current two route formats; fail closed on unknown schemas."""
    cs=route.get("条件")
    if cs is None:
        cs=sum((route[k] for k in ("已满足条件","冲突条件","未决条件")),[])
    clauses=[]
    for c in cs:
        if c["状态"]=="满足":
            continue
        if c["状态"]=="受阻":
            return None
        if c["状态"]!="欠定":
            raise ValueError("unknown condition state")
        if c.get("边"):
            # Legacy route declares its Boolean quantifier; alternative route
            # now exports the same metadata.
            want=c["要求"]
            if want not in ("全部有效","不得全部有效"):
                raise ValueError("unknown edge quantifier")
            pairs=list(zip(c["边"],c["逐边状态"]))
            if len(pairs)!=len(c["边"]) or len(c["边"])!=len(c["逐边状态"]):
                raise ValueError("edge state arity mismatch")
            if want=="全部有效":
                clauses.extend((("边",*e,"有效"),) for e,s in pairs if s=="欠定")
            else:
                clauses.append(tuple(("边",*e,"失效") for e,s in pairs if s=="欠定"))
        else:
            name=c["条件"]
            if name=="身旺假设":
                atom=("总体","身强弱","身旺")
            elif name=="此杀制伏总轻重":
                atom=("载体",carrier,"制伏轻重","得宜")
            elif name=="此财实际得时":
                atom=("载体",carrier,"得时",True)
            elif name=="日主能任财":
                atom=("总体","任财能力","能任财")
            elif name=="此官已指定为所用":
                atom=("总体","指定官",route["官载体"]["id"])
            else:
                raise ValueError("unrecognized predicate: "+name)
            clauses.append((atom,))
    return clauses

def minimum(clauses):
    """Exact shortest certificate for conjunction of disjunctions.
    
    Each atom has variable identity a[:-1] and a required value a[-1].
    Deduplicate and detect contradictory requirements. Deterministic traversal chooses one shortest certificate, not a preferred theory. No cutoff or assumed probabilities.
    """
    if clauses is None:
        return None
    cs={frozenset(c) for c in clauses}
    if frozenset() in cs:
        return None
    cs={c for c in cs if not any(d<c for d in cs)}
    best=None
    def visit(todo,assigned):
        nonlocal best
        while True:
            if not todo:
                candidate=tuple(sorted(assigned,key=repr))
                if best is None or (len(candidate),repr(candidate))<(len(best),repr(best)):
                    best=candidate
                return
            if best is not None and len(assigned)>=len(best):
                return
            values={a[:-1]:a[-1] for a in assigned}
            filtered=[]
            for c in todo:
                if c&assigned:
                    continue
                c=frozenset(a for a in c if a[:-1] not in values or values[a[:-1]]==a[-1])
                if not c:
                    return
                filtered.append(c)
            if not filtered:
                todo=[]
                continue
            unit=next((c for c in filtered if len(c)==1),None)
            if unit is not None:
                assigned=assigned|unit
                todo=filtered
                continue
            c=min(filtered,key=lambda x:(len(x),repr(sorted(x,key=repr))))
            for a in sorted(c,key=repr):
                visit(filtered,assigned|{a})
            return
    # Fix all unit clauses first; no independent Boolean edge count inflation.
    visit(sorted(cs,key=lambda x:(len(x),repr(sorted(x,key=repr)))),frozenset())
    return best

def inspect(old,new):
    records=[]
    def add(route,kind,carrier):
        cs=normalize(route,carrier)
        certificate=minimum(cs)
        atoms={a for c in cs or [] for a in c}
        records.append({"路线":route.get("方案",route.get("路线")),"族":kind,"载体":carrier,
                        "状态":route["状态"],"最少缺失事实数":None if certificate is None else len(certificate),
                        "一个最短假设证书":[list(a) for a in certificate or ()],
                        "所有候选缺失事实":[list(a) for a in sorted(atoms,key=repr)]})
    for r in old["逐载体比较"]:
        for p in r["所检路线"]:
            add(p,r["族"],r["载体"]["id"])
    for p in new["直接任财路线"]:
        add(p,"直接任财",p["载体"]["id"])
    for p in new["印护官路线"]:
        add(p,"印护官",p["官载体"]["id"])
    return records
