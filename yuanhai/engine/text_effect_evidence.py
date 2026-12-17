# -*- coding: utf-8 -*-
"""R12b: consequence checking for explicitly supplied text claims, not prediction."""
from .effect_counterfactual import key

def _reduce(cs,var,val):
    out=[]
    for c in cs:
        if (var,val) in c:
            continue
        r=frozenset(a for a in c if a[0]!=var)
        if not r:
            return None
        out.append(r)
    return out

def satisfiable(clauses,fixed=None):
    todo=[frozenset(c) for c in clauses]
    if any(not c for c in todo):
        return False
    for var,val in (fixed or {}).items():
        todo=_reduce(todo,var,val)
        if todo is None:
            return False
    def search(cs):
        while cs:
            unit=next((next(iter(c)) for c in cs if len(c)==1),None)
            if unit is None:
                break
            cs=_reduce(cs,*unit)
            if cs is None:
                return False
        if not cs:
            return True
        var=min(min(cs,key=len),key=repr)[0]
        for v in (True,False):
            more=_reduce(cs,var,v)
            if more is not None and search(more):
                return True
        return False
    return search(todo)

def compile_claims(graph,claims):
    known={key(e) for e in graph["潜在关系"]}
    clauses=[]; owners=[]; ids=set()
    for c in claims:
        ident=c["ID"]
        if not ident or ident in ids or not c.get("依据"):
            raise ValueError("unique claim ID and provenance required")
        ids.add(ident)
        edges=[tuple(e) for e in c["边"]]
        if not edges or any(e not in known for e in edges):
            raise ValueError("unknown or empty edge set: "+ident)
        mode=c["量词"]
        if mode=="至少一边有效":
            local=[frozenset((e,True) for e in edges)]
        elif mode=="全部边失效":
            local=[frozenset(((e,False),)) for e in edges]
        elif mode=="全部边有效":
            local=[frozenset(((e,True),)) for e in edges]
        elif mode=="至少一边失效":
            local=[frozenset((e,False) for e in edges)]
        else:
            raise ValueError("unsupported claim quantifier: "+str(mode))
        clauses.extend(local); owners.extend([ident]*len(local))
    return clauses,owners

def analyze(graph,claims):
    cs,owners=compile_claims(graph,claims)
    if not satisfiable(cs):
        core=list(dict.fromkeys(owners))
        for ident in core[:]:
            keep=[x for x in core if x!=ident]
            if not satisfiable([c for c,i in zip(cs,owners) if i in keep]):
                core=keep
        return {"状态":"文本条件互斥","冲突主张":core,"必然边":[],"仍不确定边":[]}
    forced=[]; undecided=[]
    for v in sorted({v for c in cs for v,_ in c},key=repr):
        pos=satisfiable(cs,{v:True}); neg=satisfiable(cs,{v:False})
        if pos and neg:
            undecided.append(list(v))
        else:
            forced.append({"边":list(v),"状态":"有效" if pos else "失效"})
    return {"状态":"文本条件相容","冲突主张":[],"必然边":forced,
            "仍不确定边":undecided,
            "限制":"只在所给文本主张下成立，不是由四柱自主推得的事实。"}

def classify_route(graph,claims,route_clauses):
    cs,_=compile_claims(graph,claims)
    if not satisfiable(cs):
        return "文本条件互斥"
    known={key(e) for e in graph["潜在关系"]}
    mapped=[]; values={}
    for clause in route_clauses:
        out=[]
        for a in clause:
            if a[0]=="边":
                if a[-1] not in ("有效","失效") or tuple(a[1:-1]) not in known:
                    raise ValueError("invalid edge")
                out.append((tuple(a[1:-1]),a[-1]=="有效"))
            else:
                if len(clause)!=1:
                    raise ValueError("non-edge disjunction unsupported")
                k=tuple(a[:-1]); val=a[-1]
                if k in values and values[k]!=val:
                    return "所检路线与文本条件互斥"
                values[k]=val
                out.append((("前提",*k,val),True))
        mapped.append(frozenset(out))
    if not satisfiable(cs+mapped):
        return "所检路线与文本条件互斥"
    for clause in mapped:
        if satisfiable(cs+[frozenset(((v,not val),)) for v,val in clause]):
            return "尚缺条件"
    return "所检路线由文本条件支持"

def classify_alternatives(graph,claims,routes):
    """Classify existence of at least one complete *modeled* local route.

    This tests whether the evidence entails a disjunction of complete routes,
    even when no single route is entailed. For the countermodel, each route
    must have at least one false clause. Auxiliary witnesses encode that
    failure without enumerating all choices or conflating the routes.
    """
    cs,_=compile_claims(graph,claims)
    if not satisfiable(cs):
        return "文本条件互斥"
    routes=[r for r in routes if classify_route(graph,claims,r)!="所检路线与文本条件互斥"]
    if not routes:
        return "所检路线均与文本条件互斥"
    if any(classify_route(graph,claims,r)=="所检路线由文本条件支持" for r in routes):
        return "至少一路由文本条件支持"
    failure=list(cs)
    predicates={}
    for i,route in enumerate(routes):
        witnesses=[]
        for j,clause in enumerate(route):
            witness=("路线失败子句",i,j)
            witnesses.append((witness,True))
            for atom in clause:
                if atom[0]=="边":
                    v,val=tuple(atom[1:-1]),atom[-1]=="有效"
                else:
                    k=tuple(atom[:-1])
                    v,val=("前提",*k,atom[-1]),True
                    predicates.setdefault(k,set()).add(v)
                failure.append(frozenset(((witness,False),(v,not val))))
        failure.append(frozenset(witnesses))
    # Equality values of one non-edge premise cannot simultaneously hold.
    # No totality assumption: an unlisted alternative value may exist.
    from itertools import combinations
    for variants in predicates.values():
        for a,b in combinations(variants,2):
            failure.append(frozenset(((a,False),(b,False))))
    return "至少一路由文本条件支持（未定位唯一路线）" if not satisfiable(failure) else "尚缺条件"
