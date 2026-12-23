"""R53 两个立春年的同口径比较。仅诊断结构，不把财、官的变化认作现实事件。"""
from itertools import combinations, product

from . import continuity, dayun, transmission as m


def _group(pair):
    return "".join(sorted((x[-1] for x in pair), key=(m.relations.GAN+m.relations.ZHI).index))


def _views(p, period, year):
    board = continuity.inspect(p,period,year)
    groups = {}
    for pair in board["干合"] + board["支冲"]:
        groups.setdefault(_group(pair), []).append(pair)
    return continuity._seats(p,period,year), groups


def _score(order, sites, edges, excluded):
    # 只撤一边时，另一边仍可传递。相同字多现时所有有关位置一起参与压力测试。
    removed = {s for key,pairs in edges.items() for pair in pairs for s in pair
               if s[-1] in excluded.get(key,"")}
    roles = continuity._state(sites,removed)["五行"]
    counts = tuple(len(roles[k]["显"]) for k in order)
    active = tuple(i for i,k in enumerate(order) if roles[k]["显"] and roles[k]["根"])
    return m.totals(counts,active)


def _summarize(values):
    return {"等权分子":sum(values),"最小":min(values),"最大":max(values),
            "正负零":[sum(n>0 for n in values),sum(n<0 for n in values),values.count(0)]}


def _label(value):
    return "增" if value>0 else "减" if value<0 else "平"


def _baseline(p, before, after):
    """全中继的公共对照。任一固定传递选择均是显位计数的线性映射。"""
    left, right = (m.board(p,*s) for s in (before,after))
    changes = tuple(b-a for a,b in zip(left[0],right[0]))
    actual = m.delta(m.totals(*right),m.totals(*left))
    common = m.totals(changes,m.FULL)
    residual = m.delta(actual,common)
    both_full = left[1]==right[1]==m.FULL
    empty = actual==common
    if both_full and not empty:
        raise AssertionError("全中继下原位应相消")
    return {"前段中继":[m.ROLES[i] for i in left[1]],"后段中继":[m.ROLES[i] for i in right[1]],
            "显位差":dict(zip(m.ROLES,changes)), "两段中继相同":left[1]==right[1],
            "两段中继全开":both_full, "全部选择及目标均等于公共对照":empty,
            "分项":{role:{"公共对照分子":sum(row[i] for row in common),
                        "偏离公共对照":_summarize(tuple(row[i] for row in residual))}
                  for i,role in enumerate(m.ROLES)},
            "解释":("保留情形下，给定日主五行和两组运年，原局显位全部相消。不能把差值当作个体区分。"
                   if both_full else "偏离仅表示中继限制可能改变结果，不代表能够区分现实经历。")}


def compare(pillars, before, after):
    """before、after 各为 (运柱, 年柱)。更换运柱时不以两步运的不同原点相减。"""
    p = tuple(pillars)
    if any(len(s)!=2 or not all(s) for s in (before,after)):
        raise ValueError("前后各需一个运柱与年柱")
    old, new = (_views(p,*x) for x in (before,after))
    order = m._order(p)
    keys = sorted(set(old[1])|set(new[1]))
    table = {}

    def compute(excluded):
        difference = m.delta(_score(order,*new,excluded),_score(order,*old,excluded))
        return {name:_summarize(m.by_target(difference,target))
                for name,target in (("财","家业"),("官杀","仕途"),("印","科举"))}

    for n in range(len(keys)+1):
        for subset in combinations(keys,n):
            table[subset] = compute({k:k for k in subset})
    singles = {key:{c:compute({key:c}) for c in key} for key in keys}
    verdict = {}
    for role,base in table[()].items():
        vals = [r[role] for r in table.values()]
        signs = {k:_label(v[role]["等权分子"]) for k,v in table.items()}
        reverse = [list(k) for k,s in signs.items()
                   if s!="平" and signs[()]!="平" and s!=signs[()]]
        flip = [k for k in reverse if not any(set(j)<set(k) for j in reverse)]
        lo,hi = min(r["最小"] for r in vals),max(r["最大"] for r in vals)
        verdict[role] = {"保留时":base,"整组撤位最小反向集合":flip,
                        "整组等权方向":sorted(set(signs.values())),
                        "整组与各法全范围":[lo,hi],
                        "整组且各法严格一致":"增" if lo>0 else "减" if hi<0 else "未定"}
    return {"前":list(before),"后":list(after),"前段合冲":old[1],"后段合冲":new[1],"分项":verdict,
            "保留时可区分性":_baseline(p,before,after),
            "整组测试":[{"撤去":list(k),"变化":v} for k,v in table.items()],
            "单边另查":singles,
            "约定":"同一假设、同一条路径选择下，后段全盘减前段全盘。等权分子为 32 种选择之和。"
                 "整组指同类干合或支冲涉及的全部位置退出。单边只测试一组的一端，未并入整组界。"
                 "撤位是敏感性测试，不代表真合化或冲去，数值没有收入或职位单位。"}


def year_pair(pillars, solar, steps, year):
    """逐一比较两年所有实交运段，不给缺段补值，也不平均跨运期的离散判断。"""
    a,b = [dayun.annual_context(solar, steps, y)[1] for y in (year-1,year)]
    rows = []
    for old,new in product(a["运段"],b["运段"]):
        before,after = (old["大运"],a["流年"]),(new["大运"],b["流年"])
        rows.append(compare(pillars,before,after))
    complete = bool(rows) and all(x["已排运限外天数"]==0 for x in (a,b))
    decision = {}
    for key in ("财","官杀","印"):
        choices = {r["分项"][key]["整组且各法严格一致"] for r in rows}
        decision[key] = next(iter(choices)) if complete and len(choices)==1 else "未定"
    return {"前一年":a,"后一年":b,"运段比较":rows,"均有全年覆盖":complete,
            "跨段与各法严格一致":decision}
