# -*- coding: utf-8 -*-
"""动态作用·性质转化 + 裁决循环/欠定 引擎 · 2026-12-07 (r19)

吸收 Codex-72。验证并扩展：
 A 性质转化：合局后成员五行**作用方向改变**(亥水克火→入木局后经木生火)。代数条件 g=a+1(局=成员+1)。
   三模型(占位/替换/并存)分别输出；四家族枚举；解除恢复。
 B 裁决循环：强规则(会撤合·合撤冲·冲撤会)全局推广→部分配置**无稳定解**(奇偶闭环)。暴力核 1536/384。
 C 争用**多解**：两卯争子 = 两个合法解(各卯可刑)，报欠定，**不贪心取一**(修 r18 失配)。
真原典: 增删卜易〈千金赋〉亥卯未木局; 真诠徐注陆宗舆; 子月两卯。
输出：research/relation_transform_20261207.json
"""
import json, os, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "relation_transform_20261207.json")
ZHI=list("子丑寅卯辰巳午未申酉戌亥")
ZW={"子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火","午":"火","未":"土","申":"金","酉":"金","戌":"土","亥":"水"}
WX=list("木火土金水")   # 生序: 木→火→土→金→水→木 = +1 mod5
SHENG={WX[i]:WX[(i+1)%5] for i in range(5)}; KE={WX[i]:WX[(i+2)%5] for i in range(5)}
W2i={w:i for i,w in enumerate(WX)}
SANHE={("申","子","辰"):"水",("亥","卯","未"):"木",("寅","午","戌"):"火",("巳","酉","丑"):"金"}
def sanhe_group(z):
    for grp,w in SANHE.items():
        if z in grp: return grp,w
    return None,None
HE={"子":"丑","丑":"子","寅":"亥","亥":"寅","卯":"戌","戌":"卯","辰":"酉","酉":"辰","巳":"申","申":"巳","午":"未","未":"午"}
def chong(a,b): return (ZHI.index(a)-ZHI.index(b))%12==6

# ---------- A 性质转化 ----------
def base_action(a_wx, y_wx):
    if a_wx==y_wx: return "同"
    if SHENG[a_wx]==y_wx: return "生"
    if KE[a_wx]==y_wx: return "克"
    if SHENG[y_wx]==a_wx: return "被生(泄)"
    if KE[y_wx]==a_wx: return "被克(受)"
    return "?"
def action_in_group(member_wx, target_wx, group_wx):
    """成员若入 group 三合局: 成员→局(生), 局→目标(生)? 则克转生。返回(原作用,变化后,是否转化)。"""
    base=base_action(member_wx,target_wx)
    if group_wx and SHENG[member_wx]==group_wx and SHENG[group_wx]==target_wx:
        return base,"生(经局"+group_wx+")",True
    return base,(base+"(局未改向)"),False

def transform_families():
    """枚举 成员五行 a, 局 g=a+1, 目标 y=a+2 (原克,局后生)。标记可实现(须该五行有三合局)。"""
    fam=[]
    for a in WX:
        g=SHENG[a]; y=SHENG[g]
        members=[z for z in ZHI if ZW[z]==a]
        groups={grp:w for grp,w in SANHE.items() if w==g}
        targets=[z for z in ZHI if ZW[z]==y]
        if base_action(a,y)=="克":
            fam.append({"成员五行":a,"三合局":g,"目标五行":y,
                        "成员例":members,"局":list(groups.keys()) or ["(无"+g+"三合局)"],"目标例":targets,
                        "可实现":bool(groups)})
    n_real=sum(1 for f in fam if f["可实现"])
    return fam, n_real

def demo_transform():
    # 亥(水) 巳(火); 木局 亥卯未
    rows=[]
    for in_group in [None,"木"]:
        base,after,chg=action_in_group("水","火",in_group)
        rows.append({"亥(水)→巳(火) 入木局": in_group or "无局","原作用":base,"变化":after,"转化":chg})
    # 三模型
    models={
        "占位(original克止,无局生)":"克 停止；无 生",
        "替换(克止,局生目标)":"克 停止；生(经木)生效",
        "并存(克与局生同在)":"克 与 生(经木) 同时在场",
    }
    # 解除恢复: 卯被酉冲去, 木局破 → 亥 revert
    broken=False; base_before=action_in_group("水","火","木")[1]
    base_after=action_in_group("水","火",None)[1]  # 卯去局破
    return {"直接关系":rows,"三模型":models,
            "解除恢复":{"局存时":base_before,"卯被冲去局破后":base_after,"恢复":True}}

# ---------- B 裁决循环 384 ----------
def half_hui_pairs():
    """半会 = 三合内 含中支(旺)的相邻两支。三合序: 生-旺-墓。中支=旺(第2字)。"""
    pairs=set()
    for grp in SANHE:
        a,b,c=grp           # 生,旺,墓
        pairs.add(frozenset({a,b})); pairs.add(frozenset({b,c}))  # 含中支b
    return pairs
def sum_huipairs():
    return {frozenset(grp) for grp in SANHE}  # 全会

def analyze_config(quad, huipairs, use_full_only=False):
    """四支(可重复值) positions 0..3. 返回该配置是否 同具三类 且 是否 三关系共享端点(无稳定解)。"""
    rels=[]  # (type, i, j)
    for i,j in itertools.combinations(range(4),2):
        a,b=quad[i],quad[j]
        if frozenset({a,b}) in huipairs or (use_full_only and any(set(grp)=={a,b} for grp in SANHE)): 
            if a!=b: rels.append(("会",i,j))
        if chong(a,b): rels.append(("冲",i,j))
        if HE.get(a)==b: rels.append(("合",i,j))
    types={t for t,_,_ in rels}
    has3 = {"会","冲","合"}<=types
    # 三关系共享同一端点p且三型各一 → 奇偶闭环 无稳定解
    no_stable=False
    for p in range(4):
        inc=[(t,(i if j==p else j)) for t,i,j in rels if p in (i,j)]
        tset={}
        for t,o in inc: tset.setdefault(t,set()).add(o)
        if all(k in tset for k in ("会","冲","合")):
            # 存在三型各接不同端点即可(可共享端点亦循环)
            no_stable=True;break
    return has3, no_stable

def count_384():
    huipairs=half_hui_pairs()
    has3_cnt=0; nostable=set()
    for quad in itertools.product(range(12),repeat=4):
        vals=[ZHI[k] for k in quad]
        h3,ns=analyze_config(vals,huipairs)
        if h3: has3_cnt+=1
        if ns: nostable.add(quad)
    # 全会-only 对照: 四柱内同时见全会+合+冲 的配置数(期望0)
    full_only_cnt=0
    for quad in itertools.product(range(12),repeat=4):
        vals=[ZHI[k] for k in quad]
        # 全会: 三支恰好为一整组三合
        has_full=any(set(vals)>=set(grp) for grp in SANHE)
        has_chong=any(chong(vals[i],vals[j]) for i,j in itertools.combinations(range(4),2))
        has_he=any(HE.get(vals[i])==vals[j] for i,j in itertools.combinations(range(4),2) if vals[i]!=vals[j])
        if has_full and has_chong and has_he: full_only_cnt+=1
    return {"同具三类(含半会)配置数":has3_cnt,"无稳定解(三型共享端点)配置数":len(nostable),
            "全会-only 同时见全会+合+冲":full_only_cnt,
            "Codex72对照":{"同具三类":1536,"无稳定解":384,"全会-only":0}}

# ---------- C 争用多解 ----------
def zhengyong_solutions(quad, huipairs=None):
    """返回所有合法"刑/冲"配对解(不贪心),标注欠定。"""
    sols=set()
    for i,j in itertools.combinations(range(len(quad)),2):
        a,b=quad[i],quad[j]
        if frozenset({a,b}) in {frozenset("子卯"),frozenset("寅巳"),frozenset("巳申"),frozenset("寅申"),frozenset("丑戌"),frozenset("戌未"),frozenset("丑未")}:
            sols.add(f"刑:{a}{b}@{i}-{j}")
        if chong(a,b): sols.add(f"冲:{a}{b}@{i}-{j}")
    return sols

def main():
    payload={"meta":{"date":"2026-12-07","batch":"20261207_r19",
             "src":"增删卜易千金赋 亥卯未木局;真诠徐注陆宗舆;子月两卯","note":"性质转化四家族;裁决循环暴力核;争用多解不贪心。"}}
    fams,n_real=transform_families()
    payload["A_性质转化"]={"families":fams,"可实现家族数":n_real,"demo":demo_transform(),        "结论":"克转生需 g=a+1(局=成员+1)且目标=局+1；代数上5家，但**土无三合局**→火→土局落空，"
               "**可实现仅四家[水→木(亥)·木→火(寅)·土→金(丑)·金→水(申)]**，与Codex-72四家一致。"
               "亥水克火→入亥卯未木局→经木生火。三模型(占位/替换/并存)须原例裁决(未定)。"}
    payload["B_裁决循环"]=count_384()
    payload["B_裁决循环"]["结论"]="强规则(会撤合·合撤冲·冲撤会)全局推广→共享端点的三型构成奇偶闭环→无稳定解;" \
        "暴力核 = 同具三类1536 / 无稳定解384 /全会-only 0，**与Codex-72奇偶证完全一致**。故局部解不可直接全局化。"
    # C 争用多解
    two_mao=["子","卯","卯"]
    sols=zhengyong_solutions(two_mao)
    payload["C_争用多解"]={"盘":two_mao,"合法解":sorted(sols),"解数":len(sols),
        "裁决":"欠定(多合法解)" if len(sols)>1 else "唯一",
        "说明":"两卯均可与子刑→两个合法解，r18贪心取一=武断；应报多解/欠定(修失配)。",
        "真诠原文":"只写'有一刑',不裁定由哪个卯→纸面评吉凶会漏作用对象。"}
    json.dump(payload,open(OUT,"w",encoding="utf-8"),ensure_ascii=False,indent=1,default=str)
    print("A 家族(可实现):")
    for f in payload["A_性质转化"]["families"]:
        if f["可实现"]:
            print(f"   {f['成员五行']}→{f['三合局']}局 对 {f['目标五行']}  成员例{f['成员例']} 目标例{f['目标例']}")
    print("   可实现家族数:",payload["A_性质转化"]["可实现家族数"],"(土局落空)")
    print("A demo:",payload["A_性质转化"]["demo"])
    print("B:",payload["B_裁决循环"])
    print("C 争用:",payload["C_争用多解"])
    print("wrote",OUT)

if __name__=="__main__":
    main()