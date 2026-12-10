# -*- coding: utf-8 -*-
"""动态反馈作用理论引擎 · 2026-12-07 (r18)

把"五层单向流水线"升级为**动态约束/反馈**模型：
每条作用带【来源域(局内槽位|日月通盘)】【参与者占用】【次序】。
核心可反馈现象：
 (1) 合**占用**参与者→余者释放→新关系成为**唯一**(真诠:戌合去一卯,余卯才与子成刑)。
 (2) 贪合忘冲:被合占用者不能冲(张作霖 甲己合/卯戌合 撤 甲戌庚辰冲)。
 (3) 争合/争刑:一伙伴多申请,只一成立,余者空(子vs两卯)。
 (4) 作用广度由**来源域**定:通盘(日)一源可冲多目标;局内槽位一对一("一子不冲二午"两极)。
 (5) 次序敏感:合先/刑先→不同终局;检测**唯一裁决 vs 多个合法裁决**。
真原典:子平真诠 子月两卯加戌;人鉴 张作霖;徐注vs野鹤"一子不冲二午"。
输出：research/relation_feedback_20261207.json
"""
import json, os, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "relation_feedback_20261207.json")
ZHI=list("子丑寅卯辰巳午未申酉戌亥")
HE={"子":"丑","丑":"子","寅":"亥","亥":"寅","卯":"戌","戌":"卯","辰":"酉","酉":"辰","巳":"申","申":"巳","午":"未","未":"午"}
def chong(a,b): return (ZHI.index(a)-ZHI.index(b))%12==6
XING_PAIRS={frozenset("子卯"),frozenset("寅巳"),frozenset("巳申"),frozenset("寅申"),
            frozenset("丑戌"),frozenset("戌未"),frozenset("丑未")}
def xing(a,b):
    if a==b and a in "辰午酉亥": return False     # 自刑本轮关闭(避免午午自刑干扰冲广度demo)
    return frozenset({a,b}) in XING_PAIRS

def find_pairs(ents,f):
    return [(i,j) for i,j in itertools.combinations(range(len(ents)),2) if f(ents[i]["zhi"],ents[j]["zhi"])]

def resolve(ents, order="he_first", scope_rule="by_scope"):
    """动态占用：busy=被占用(合或已成的局内冲刑),被占用者不再受其他直接作用。
       通盘源(source)不被消耗,可命中多个free目标;局内一对一。"""
    busy=set(); formed=[]
    he=find_pairs(ents,lambda a,b: HE.get(a)==b)
    xx=find_pairs(ents,lambda a,b: xing(a,b))
    cc=find_pairs(ents,lambda a,b: chong(a,b))
    def kind(p):
        if p in he: return "合"
        if p in xx: return "刑"
        return "冲"
    phase1 = he if order=="he_first" else (xx+cc)
    phase2 = (xx+cc) if order=="he_first" else he
    def act(p):
        t=kind(p); i,j=p
        si,sj=ents[i]["scope"],ents[j]["scope"]
        tong_src = "通盘" in (si,sj)
        if t=="合":
            if i in busy or j in busy: return
            formed.append((t,i,j)); busy.add(i); busy.add(j); return
        # 冲/刑: 目标必须free; 局内源须自身free; 通盘源不必消耗自身
        if i in busy and si!="通盘": return
        if j in busy and sj!="通盘": return
        # 目标(非通盘方)若busy则不能受
        if (si!="通盘" and i in busy) or (sj!="通盘" and j in busy): return
        formed.append((t,i,j))
        if not tong_src: busy.add(i); busy.add(j)
        else:
            # 通盘源可继续; 将局内目标标记为已受(防同一目标重复)
            if si!="通盘": busy.add(i)
            if sj!="通盘": busy.add(j)
    for p in phase1: act(p)
    for p in phase2: act(p)
    return formed, busy

def scenario(name, zhis, scopes, expect):
    ents=[{"zhi":z,"scope":s} for z,s in zip(zhis,scopes)]
    r_he,_=resolve(ents,"he_first"); r_xx,_=resolve(ents,"xing_first")
    def names(F): return sorted(f"{t}:{ents[i]['zhi']}{ents[j]['zhi']}" for t,i,j in F)
    order_sensitive = set(names(r_he))!=set(names(r_xx))
    return {"例":name,"盘":list(zip(zhis,scopes)),
            "合先裁决":names(r_he),"刑冲先裁决":names(r_xx),
            "次序敏感":order_sensitive,"期望":expect}

def main():
    demos=[]
    # D1 真诠 子月两卯 加戌 → 合去一卯,余卯成刑 (有戌)
    demos.append(scenario("真诠·子月两卯+戌(有戌)", ["子","卯","卯","戌"], ["通盘","局内","局内","局内"],
                 "戌合去卯之一,余卯与子成刑(唯一)"))
    # D1' 无戌对照
    demos.append(scenario("真诠·子月两卯(无戌)", ["子","卯","卯"], ["通盘","局内","局内"],
                 "两卯争子,刑不唯一/被争"))
    # D2 贪合忘冲 张作霖: 甲己合 & 卯戌合 撤 甲戌庚辰冲 (用支象: 卯戌合, 另构 辰戌冲)
    demos.append(scenario("贪合忘冲(卯戌合 vs 辰戌冲)", ["卯","戌","辰"], ["局内","局内","局内"],
                 "戌合卯被占用→辰戌冲被撤(贪合忘冲)"))
    # D3 争合: 两甲争一己 → 但用支六合: 两子争一丑
    demos.append(scenario("争合(两子一丑)", ["子","子","丑"], ["局内","局内","局内"],
                 "仅一子合丑,余子空(争合)"))
    # D4 一子不冲二午: 局内(一对一) vs 通盘(日冲多)
    demos.append(scenario("一子二午·局内(slot一对一)", ["子","午","午"], ["局内","局内","局内"],
                 "只冲一午;另一午不冲(局内占位)"))
    demos.append(scenario("一子二午·通盘(日冲多目标)", ["子","午","午"], ["通盘","局内","局内"],
                 "子(通盘)可同时冲两午(野鹤式)"))

    # 唯一 vs 多合法裁决: 枚举同盘不同次序终局集合
    multi=[]
    e=[{"zhi":z,"scope":"局内"} for z in ["子","卯","卯","戌"]]
    outs=set()
    for order in ("he_first","xing_first"):
        for src in ("by_scope",):
            F,_=resolve(e,order,src); outs.add(tuple(sorted(f"{t}{e[i]['zhi']}{e[j]['zhi']}" for t,i,j in F)))
    multi={"例":"子卯卯戌 全次序枚举","合法终局数":len(outs),"终局":sorted(outs),
           "裁决类型":"唯一" if len(outs)==1 else "多合法(欠定)"}

    payload={"meta":{"date":"2026-12-07","batch":"20261207_r18",
             "model":"动态反馈作用/占用/争用/来源域/次序;替代线性五层",
             "note":"真诠余卯成刑/贪合忘冲/一子不冲二午 为原典;次序敏感与欠定由引擎枚举。"},
             "demos":demos,"unique_vs_multi":multi}
    json.dump(payload,open(OUT,"w",encoding="utf-8"),ensure_ascii=False,indent=1,default=str)
    for d in demos:
        print("="*30, d["例"])
        print(" 盘:", d["盘"])
        print(" 合先:", d["合先裁决"])
        print(" 刑先:", d["刑冲先裁决"], "| 次序敏感:", d["次序敏感"])
        print(" 期望:", d["期望"])
    print("="*30,"唯一vs多个合法裁决")
    print(multi)
    print("wrote",OUT)

if __name__=="__main__":
    main()