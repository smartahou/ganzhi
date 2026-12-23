"""R52 不依赖运对判词的三项复算。路径多义、两个单阈值、联合方向可行性。"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product

from yuanhai.engine import changsheng, dayun, transmission as m
from .r52_freeze import DOCS, SUPP, read
from .r9_external_strength import calendar_consistent


def witnesses(active):
    """逐对保留正负两向最短的简单路径，五行次序由 0 木起。"""
    rows = {}
    for start, target in permutations(active, 2):
        choices = {}
        for rule in m.RULES:
            path = m.walk(start, rule, active)
            for i,(pos,sign) in enumerate(path):
                if pos != target:
                    continue
                name = "正" if sign==1 else "负"
                s = "".join(m.relations.WUXING[x] for x,_ in path[:i+1])
                if name not in choices or len(s) < len(choices[name]):
                    choices[name] = s
        rows[m.relations.WUXING[start]+m.relations.WUXING[target]] = choices
    return rows


def scan():
    tables, bins = {}, {}
    for size in range(6):
        for active in combinations(m.FULL,size):
            routes = witnesses(active)
            n = sum(len(d)==2 for d in routes.values())
            tables[active] = (n,len(routes))
            bins.setdefault(size,Counter())[n] += 1
    panel = [tuple(row["四柱"]) for row in read(DOCS/"r24_results.json")["窗口"]]
    if len(set(panel)) != len(panel):
        raise ValueError("扫描面板重盘")
    def count(boards):
        counts = Counter()
        for active in boards:
            n,total = tables[active]
            counts["盘次"] += 1
            counts["可正可负的有向对"] += n
            counts["活跃端点有向对"] += total
            counts["至少一对两解"] += int(n>0)
            counts["五行齐备"] += int(len(active)==5)
        return counts
    return {"各规模下歧义对数及子集数": {str(k):{str(n):v for n,v in c.items()} for k,c in bins.items()},
            "五行全见的最短见证":witnesses(m.FULL),
            "原局":count(m.board(p)[1] for p in panel),
            "顺逆各十二运":count(m.board(p,g)[1] for p in panel for f in (True,False)
                              for g in dayun.dayun_sequence(p[1],f,12))}


def threshold():
    """允许各自任意方向、任意切点、常量。并列分数拆成相邻不同分数不会降低上限。"""
    refs = read(SUPP/"scope_r52.json")
    rows = []
    for r in refs:
        p = r["pillars"]
        if not calendar_consistent(p):
            raise ValueError("四柱不合法")
        i = m.relations.WUXING.index(m.relations.ELEM_OF_GAN[p[2][0]])
        husband, child = ("甲丙戊庚壬"[(i+k)%5] for k in (3,1))
        stages = [[changsheng.stage(stem,p[pos][1])[0] for pos in slots]
                  for stem,slots in ((husband,(1,3)), (child,(3,)))]
        guess = "".join("+" if set(line)&{"长生","临官","帝旺"} else "-" for line in stages)
        rows.append({"四柱":p,"出处":r["section"],"两项":r["tags"],"按阳干":husband+child,
                     "夫取月时和子取时":stages,"强判两项":guess,"均同":guess==r["tags"]})
    tags = tuple(r["两项"] for r in rows[:4])
    if set(tags)!={"++","+-","-+","--"}:
        raise ValueError("缺少四格")
    splits = sorted({"+"*k+"-"*(4-k) for k in range(5)} | {"-"*k+"+"*(4-k) for k in range(5)})
    counts = Counter()
    for order in permutations(tags):
        for h,c in product(splits,repeat=2):
            correct = sum(x+y==tag for x,y,tag in zip(h,c,order))
            counts[str(correct)] += 1
    return {"全排列切点核对": counts, "同一总分最多复现":max(map(int,counts)),
            "分项长生法四格全同":sum(r["均同"] for r in rows[:4]),
            "另四盘全同":sum(r["均同"] for r in rows[4:]),"各盘":rows}


def joint(first, second):
    """两列均须严格为正。给出共用纯选择、两选择的凸组合或一个非负相消证书。"""
    if len(first)!=len(m.RULES) or len(second)!=len(m.RULES):
        raise ValueError("需要对齐全部 32 种选择")
    rows = list(zip(m.RULES,first,second))
    yes = [r for r,x,y in rows if min(x,y)>0]
    if yes:
        return {"结论":"纯选择可达","候选":yes}
    # 求 t 在 [0,1] 内使所有 t*x+(1-t)*y <= 0。若存在则任意混合均不可能双正。
    low, high = Fraction(0),Fraction(1)
    for rule,x,y in rows:
        if x>y:
            high = min(high,Fraction(-y,x-y))
        if x<y:
            low = max(low,Fraction(y,y-x))
    if low<=high:
        a,b = low.numerator,low.denominator-low.numerator
        assert all(a*x+b*y<=0 for _,x,y in rows)
        return {"结论":"任意混合仍不可能","非负相消系数":[a,b]}
    for ra,x,y in rows:
        if x<=0:
            continue
        for rb,u,v in rows:
            if v<=0:
                continue
            left,right = Fraction(-u,x-u), Fraction(v,v-y)
            if left<right:
                t = (left+right)/2
                assert t*x+(1-t)*u>0 and t*y+(1-t)*v>0
                return {"结论":"仅混合可达","一种配比":{ra:str(t),rb:str(1-t)}}
    raise AssertionError("未得到证书")
