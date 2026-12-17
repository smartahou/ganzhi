"""Frozen R9y branch replay; structure only, not calendar or prediction validation."""
from collections import Counter
from itertools import product
import json
import argparse

G, Z = '甲乙丙丁戊己庚辛壬癸', '子丑寅卯辰巳午未申酉戌亥'
# Frozen from canggan.HIDDEN derived_order at R9y; order is a deduction.
H = ('癸','己癸辛','甲丙戊','乙','戊乙癸','丙庚戊','丁己','己丁乙','庚壬戊','辛','戊辛丁','壬甲')
GROUPS = (('寅午戌',1),('巳酉丑',3),('亥卯未',0),('申子辰',4),
          ('寅卯辰',0),('巳午未',1),('申酉戌',3),('亥子丑',4))
E = {s:i//2 for i,s in enumerate(G)}
H_E = [tuple(E[s] for s in h) for h in H]
GROUP_E = [(frozenset(Z.index(b) for b in group), e) for group,e in GROUPS]

def inspect(y,m,d,t):
    ys,yb,ds,db=y%10,y%12,d%10,d%12
    ss=(ys,(2*(ys%5)+2+(m-2)%12)%10,ds,(2*(ds%5)+t)%10)
    bs=(yb,m,db,t)
    vis=Counter(s//2 for i,s in enumerate(ss) if i!=2)
    hidden=Counter(e for b in bs for e in H_E[b])
    ben=Counter(H_E[b][0] for b in bs)
    count=vis+hidden
    present=set(bs)
    formed={e for g,e in GROUP_E if g<=present and not any((b+6)%12 in present for b in g)}
    dm=ds//2
    yin,food,wealth,kill=(dm-1)%5,(dm+1)%5,(dm+2)%5,(dm+3)%5
    p=tuple(G[s]+Z[b] for s,b in zip(ss,bs))
    out={}
    for key,e in (('从财',wealth),('从杀',kill)):
        f=e in formed
        if not count[e] or (key=='从财' and kill in formed) or not(f or count[e]>=3):
            continue
        if hidden[dm]:
            if f:
                out[key]=['根局并见']+(['仅中余根并见'] if not ben[dm] else [])
            continue
        if key=='从杀' and vis[food]+vis[yin]:
            continue
        if vis[yin]+vis[dm] or (not f and hidden[yin]):
            continue
        if f:
            out[key]=['会局候选成立']
        else:
            out[key]=['仅计数候选成立']
            if not ben[e] and not vis[e]: out[key].append('仅中余藏候选成立')
            if not ben[e]: out[key].append('无本气候选成立')
            if not vis[e]: out[key].append('无透干候选成立')
    return p,out

def run():
    stats={k:Counter() for k in ('从财','从杀')}
    examples={k:{} for k in stats}
    overlap=Counter()
    for y,m,d,t in product(range(60),range(12),range(60),range(12)):
        p,out=inspect(y,m,d,t)
        for k,labels in out.items():
            stats[k].update(labels)
            for label in labels: examples[k].setdefault(label,p)
        overlap['仅计数去重']+=any('仅计数候选成立' in labels for labels in out.values())
        overlap['仅中余藏去重']+=any('仅中余藏候选成立' in labels for labels in out.values())
        overlap['根局并见去重']+=any('根局并见' in labels for labels in out.values())
    return {'结构组合':518400,'分类计数':stats,'去重计数':overlap,'示例':examples}

def check_engine(result):
    # Optional check against production; not run by default. Requires repository dependencies.
    from yuanhai.engine import paipan, congrong
    expected={'根局并见':'破格主凶','仅中余根并见':'破格主凶',
              '会局候选成立':'成立','仅计数候选成立':'成立','仅中余藏候选成立':'成立',
              '无本气候选成立':'成立','无透干候选成立':'成立'}
    for k,examples in result['示例'].items():
        for label,p in examples.items():
            state=congrong.cong_ge(paipan.build_chart_from_pillars(list(p)))['从格三态'][k]['状态']
            assert state==expected[label],(k,label,p,state,expected[label])

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check-engine',action='store_true',help='Compare sample states with frozen R9y baseline; later fixes may intentionally differ.')
    args=parser.parse_args()
    result=run()
    assert result['分类计数']['从财']['仅计数候选成立']==1050
    assert result['分类计数']['从杀']['仅计数候选成立']==350
    assert result['分类计数']['从财']['根局并见']==4560
    assert result['分类计数']['从杀']['根局并见']==4560
    if args.check_engine: check_engine(result)
    print(json.dumps(result,ensure_ascii=False,indent=2))
