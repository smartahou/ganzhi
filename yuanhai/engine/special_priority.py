# -*- coding: utf-8 -*-
"""R11v: competing special-pattern readings, including positive exceptions.

All outputs are scoped to the named textual reading. No global pattern
selection, no inferred effective clash, no case lookup.
"""
from . import shensha, heju, bao_selection
from itertools import combinations

SOURCE="常先电子渊海子平（待影印）"
M_SOURCE="识典 SDZJ0626 卷五 L104-184（电子转录，待影印）"

def textual_choices(pillars):
    """R11w: narrowly scoped Ming-text routing, not a global selector."""
    y,m,d,h=pillars
    branches=[p[1] for p in pillars]
    day=d[0]
    rows=[]
    if day=="庚" and set("申子辰") <= set(branches):
        target="偏官" if h=="丙子" else "归禄格" if h[1]=="申" else None
        rows.append({"原格":"井栏叉格","条件":"庚日申子辰全",
                     "时柱":h,"条文改取":target,"原格条文资格":"该条改取" if target else "未触发改取",
                     "依据":M_SOURCE+" L162",
                     "限制":"喜忌篇时遇子申仅称减福，故并存异读；改取不等于目标格实际成立",
                     "实际成破":"欠定"})
    if day=="癸" and h=="庚申":
        visible=[pos+"干"+p[0] for pos,p in zip("年月日时",pillars) if p[0]=="戊"]
        taboo=[pos+"干"+p[0] for pos,p in zip("年月日时",pillars) if p[0] in "戊丙"]+[
            pos+"支巳" for pos,p in zip("年月日时",pillars) if p[1]=="巳"]
        rows.append({"原格":"合禄格","条件":"癸日庚申时",
                     "时柱":h,"条文改取":None,
                     "原格条文资格":"正官透出忌项" if visible else "入口符合",
                     "透正官":visible,"减分结构候选":taboo,
                     "全藏无官读法":"与庚申时必藏戊正官矛盾",
                     "依据":M_SOURCE+" L127-131",
                     "限制":"申藏戊使全藏无官读法不可满足；不据此选定仅透口径或实际破格",
                     "实际成破":"欠定"})
    return rows

def inspect(chart):
    y,m,d,h=chart["pillars"]
    ps=chart["pillars"]
    day=d["stem"]
    branches=[p["branch"] for p in ps]
    other=(y,m,h)
    def occurrences(gods, subset=ps, visible_only=False):
        out=[]
        for p in subset:
            if p["position"]!="日" and p["stem_ten_god"] in gods:
                out.append(p["position"]+"干"+p["stem"])
            if not visible_only:
                out.extend(p["position"]+"藏"+n["stem"] for n in p["hidden"] if n["ten_god"] in gods)
        return out
    officer=("正官",); both=("正官","偏官")
    month_types=sorted({k for k,v in bao_selection.GROUPS.items()
                        if any(n["ten_god"] in v for n in m["hidden"])})
    revealed_month=[n["stem"] for n in m["hidden"] if any(p["stem"]==n["stem"] for p in other)
                    and any(n["ten_god"] in v for v in bao_selection.GROUPS.values())]
    visible_off=occurrences(officer,visible_only=True)
    all_off=occurrences(officer)
    visible_both=occurrences(both,visible_only=True)
    all_both=occurrences(both)
    rows=[]
    def row(name,entry,reading,hit,source,*,limit="",hard=False):
        rows.append({"格":name,"入口":entry,"读法":reading,"命中":hit if entry else [],
                     "字面裁决":"入口不符" if not entry else
                     "该读法排除" if hard and hit else "有忌待辨" if hit else "所检未见忌项",
                     "依据":source,"限制":limit,"实际成破":"欠定"})
    gui=shensha.LU[day]==h["branch"]
    row("归禄格",gui,"正官全藏",all_off, SOURCE+" 喜忌篇L128",hard=True)
    row("归禄格",gui,"官杀仅透",visible_both,SOURCE+" 归禄格L59",hard=True,
        limit="仅透干是试验读法，专篇未明示柱位")
    row("归禄格",gui,"官杀全藏",all_both,SOURCE+" 归禄格L59",hard=True,
        limit="专篇正例亦藏庚杀，此读法非普遍充分排除")
    six=[]
    if heju.detect_liuchong(chart) or heju.detect_xing(chart): six.append("结构刑冲")
    if heju.detect_liuhe(chart) or any(frozenset((a["stem"],b["stem"])) in
        {frozenset(z) for z in ("甲己","乙庚","丙辛","丁壬","戊癸")} for a,b in combinations(ps,2)):
        six.append("结构作合")
    if occurrences(("偏印",)): six.append("见倒食载体")
    if all_off:six.append("见正官载体")
    if d["stem"]==m["stem"]:six.append("日月天元同")
    if y["stem"]==m["stem"]:six.append("岁月天元同")
    row("归禄格",gui,"六忌结构审查",six,SOURCE+" 喜忌篇L128",
        limit="不可一例为贵不是全局不成格；刑冲合及倒食实际效力未定")
    # The narrower explicit 寅多 alternative covers the named 专篇 positive.
    dragon=d["ganzhi"]=="壬辰" and (branches.count("辰")>=2 or all(p["branch"]=="寅" for p in other))
    row("壬骑龙背格",dragon,"专篇辰多或年月时皆寅",visible_off,
        SOURCE+" 壬骑龙背格L59/74/82",limit="另有壬日寅等异读；官星忌项不自动定实际破格")
    row("壬骑龙背格",dragon,"仅正官全藏试读",all_off,SOURCE+" 壬骑龙背格L82/86",
        hard=True,limit="探索性读法：官星来破是否包括原局藏正官待辨；不将戊杀当正官")
    row("壬骑龙背格",dragon,"官杀全藏试读",all_both,SOURCE+" 壬骑龙背格L82/92",
        hard=True,limit="正例透戊杀，故该宽读仅供反例检验")
    mouse=day=="乙" and h["branch"]=="子"
    row("六乙鼠贵格",mouse,"月内正官（含藏）",occurrences(officer,(m,)),
        SOURCE+" 喜忌篇L147",hard=True,limit="月内有官不用此格；含藏范围是明确选择的读法")
    row("六乙鼠贵格",mouse,"原局正官（含藏）",all_off,
        SOURCE+" 喜忌篇L147/六乙鼠贵格L59",hard=True,limit="专篇论官不等于全局必选官")
    row("六乙鼠贵格",mouse,"月通财官的结构代理",
        [k for k in month_types if k in ("财","官")],SOURCE+" 六乙鼠贵格L59",
        limit="月通与月藏非同义；不自动排除")
    helv=day=="戊" and h["ganzhi"]=="庚申"
    taboo=[p["position"]+p["stem"] for p in (y,m) if p["stem"] in "甲丙"]+[
        p["position"]+p["branch"] for p in (y,m) if p["branch"] in "卯寅"]
    row("合禄格",helv,"A年月明文忌项",taboo,"固定A L1403",hard=True,
        limit="仅排该条明示的合禄字面资格；不裁其他格")
    return {"逐读法":rows,"明本局部取舍":textual_choices([p["ganzhi"] for p in ps]),"月藏六格类别":month_types,"月藏同干透出":revealed_month,
            "实际唯一格":"欠定","限制":"各读法并列，未经独立验证不得统一排除；结构排除仅属限定文本读法。"}
