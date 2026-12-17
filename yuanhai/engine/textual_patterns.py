# -*- coding: utf-8 -*-
"""R11o: autonomous literal pattern-entry adjudication, per textual reading.

A passed textual gate is not actual 成格, actual efficacy, or a unique 用神.
No strength assumptions or case labels enter this module.
"""
from . import relations as rel, shensha

def inspect(chart):
    y,m,d,h=chart["pillars"]
    dm=d["stem"]
    stems=[p["stem"] for p in (y,m,d,h)]
    branches=[p["branch"] for p in (y,m,d,h)]
    others=(y,m,h)
    rows=[]
    def hits(ps,field,chars):
        return [p["position"]+p[field] for p in ps if p[field] in chars]
    def add(name,source,entry,clashes=(),pending=(),entry_uncertain=False):
        status=("入口不符" if not entry else "入口字面有忌" if clashes else
                "入口解释待辨" if entry_uncertain else "所列字面条件通过")
        rows.append({"格":name,"依据":source,"入口匹配":bool(entry),"字面忌项":list(clashes) if entry else [],
                     "字面裁决":status,"另查":list(pending) if entry else [],
                     "实际成格":"欠定","实际破格":"欠定"})
    add("合禄格","A L1403 喜忌篇",dm=="戊" and h["ganzhi"]=="庚申",
        hits((y,m),"stem","甲丙")+hits((y,m),"branch","卯寅"))
    add("合禄格","A L2287 戊见申时",dm=="戊" and h["branch"]=="申",
        hits(others,"stem","甲丙")+hits((y,m,d),"branch","寅卯"),
        ["忌项柱位未明，此处取非日干及原局支的字面检索"],True)
    add("壬骑龙背格","A L1409 喜忌篇",dm=="壬" and branches.count("辰")>=2,
        pending=["叠逢取至少二辰；实际倒冲与官星另查"])
    add("壬骑龙背格","A L2460 逢丁破",dm=="壬" and branches.count("辰")>=2,
        hits(others,"stem","丁"),["丁破取透丁窄读，藏丁未裁"])
    add("壬骑龙背格","A L4339 见戌无情",dm=="壬" and branches.count("辰")>=2,
        hits((y,m,d,h),"branch","戌"),["无情非完全破格"])
    add("六乙鼠贵格","A L1411 喜忌篇",dm=="乙" and h["branch"]=="子",
        pending=["独遇取仅时支一子"],entry_uncertain=branches.count("子")>1)
    add("六乙鼠贵格","A L2458 乙巳鼠贵遇午冲",dm=="乙" and h["branch"]=="子",
        hits((y,m,d),"branch","午"),["篇名乙巳鼠贵异文，是否同格待辨"],True)
    add("井栏叉格","A L1413 喜忌篇",dm=="庚" and set("申子辰")<=set(branches),
        hits((y,m,d,h),"stem","壬癸")+hits((y,m,d,h),"branch","巳午"),
        ["时遇子申福减半，不排除入口"] if h["branch"] in "子申" else [])
    add("井栏叉格","A L2285 庚遇申子辰",dm=="庚" and set("申子辰")<=set(branches),
        hits((y,m,d,h),"stem","丙丁")+hits((y,m,d,h),"branch","巳午"))
    add("刑合格","A L1417 喜忌篇",dm=="癸" and h["branch"]=="寅",
        hits((y,m),"stem","戊己"))
    add("刑合格","A L2281 癸到艮山",dm=="癸" and h["branch"]=="寅",
        hits(others,"stem","庚辛戊"),["庚辛戊柱位未明，取非日干透出窄读"],True)
    add("子遥巳格","A L1419 喜忌篇",d["ganzhi"]=="甲子" and h["branch"]=="子",
        hits((y,m,d,h),"stem","庚辛")+hits((y,m,d,h),"branch","申酉丑午"))
    add("子遥巳格","A L2271 甲子日再逢子时",d["ganzhi"]=="甲子" and h["branch"]=="子",
        hits((y,m,d,h),"stem","庚辛壬癸")+hits((y,m),"branch","丑午亥子"),
        ["本句又畏子，与日时必子并见；仅检索额外年月子，不强定读法"],True)
    add("六阴朝阳格","A L1427 喜忌篇",dm=="辛" and h["ganzhi"]=="戊子",
        hits((y,m,d,h),"branch","午未"))
    add("六阴朝阳格","A L2291 辛日戊子时",dm=="辛" and h["ganzhi"]=="戊子",
        hits((y,m,d),"branch","子")+hits((d,),"branch","午"),
        ["日相冲取日午冲时子窄读"])
    # Two readings of no officer, and absence of heavenly wealth. Neither
    # is silently resolved by the old all-hidden or visible-only flag.
    officer=lambda tg:tg in ("正官","偏官")
    wealth=lambda tg:tg in ("正财","偏财")
    for name,entry,pred,source in (
        ("归禄格",shensha.LU[dm]==h["branch"],officer,"A L1407 没官星"),
        ("印綬格",rel.SHENG[m["branch_element"]]==d["stem_element"],wealth,"A L1405 无天财")):
        vis=[p["position"]+"干"+p["stem"] for p in others if pred(p["stem_ten_god"])]
        hidden=[p["position"]+"藏"+n["stem"] for p in (y,m,d,h) for n in p["hidden"] if pred(n["ten_god"])]
        add(name,source+"（透干读法）",entry,vis,["是否兼藏仍待辨"])
        add(name,source+"（全藏读法）",entry,vis+hidden,["官杀是否同论／天财是否兼藏待辨"])
    by={}
    for r in rows:
        by.setdefault(r["格"],[]).append(r)
    summary=[]
    for name,rs in by.items():
        active=[r for r in rs if r["入口匹配"]]
        states={r["字面裁决"] for r in active}
        summary.append({"格":name,"入口命中":bool(active),"读法数":len(rs),
                        "读法竞争":len(states)>1 or 0<len(active)<len(rs),
                        "有明确字面通过":"所列字面条件通过" in states,
                        "有字面忌项":"入口字面有忌" in states,
                        "所列读法一致通过":bool(active) and len(active)==len(rs) and states=={"所列字面条件通过"},
                        "实际成破":"欠定"})
    return {"逐条裁决":rows,"格名入口汇总":summary,"实际唯一格":"欠定",
            "限制":"入口及列出的忌项是文本可判条件，不等于实际成格；未命中某句不排除其他原典读法。"}
