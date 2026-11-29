# -*- coding: utf-8 -*-
"""专用校验器：inventions88 采用“短语日期”扩展模式（不强行转确定年份），
与主校验 validate_events(单一公历年模型) 并存而不冲突。检查内部一致性：
- kind ∈ 合法集；precision 与 kind 一致；
- exact_year 必须有整型 start_year 且 ganzhi.year == 重算值；
- no_later_than 必须给出 latest_year(整型, astro) 且**不得**把 start_year 当作精确年；
- range 起止为整型且 start<=end；approx_bp 给出 approx_bp；
- 非 exact_year 不得填 ganzhi.day/月日。
"""
import os, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ganzhi import year_ganzhi

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "datasets", "inventions88", "inventions88.events.json")

KINDS = {"exact_year","no_later_than","century","period","approx_bp","range","description"}
PREC_BY_KIND = {
 "exact_year":{"year"},"no_later_than":{"year_bound","century_bound","period_bound","description"},
 "century":{"century"},"period":{"period"},"approx_bp":{"approx"},"range":{"range"},
 "description":{"description","description_century"},
}

def main():
    d=json.load(open(PATH,encoding="utf-8"))
    errs=[]
    for e in d["events"]:
        eid=e["id"]; dd=e.get("date_detail",{})
        k=dd.get("kind"); p=dd.get("precision")
        if k not in KINDS: errs.append("[%s] 非法kind:%r"%(eid,k)); continue
        if p not in PREC_BY_KIND[k]: errs.append("[%s] kind=%s 与 precision=%r 不一致"%(eid,k,p))
        if k=="exact_year":
            y=dd.get("start_year")
            if not isinstance(y,int): errs.append("[%s] exact_year缺start_year"%eid)
            else:
                gy=e.get("ganzhi",{}).get("year")
                exp=year_ganzhi(y)[0]
                if gy!=exp: errs.append("[%s] exact_year干支不符: %r≠%s"%(eid,gy,exp))
        if k=="no_later_than":
            ly=dd.get("latest_year")
            if not isinstance(ly,int): errs.append("[%s] no_later_than缺latest_year(非确定年)应为整型astro"%eid)
            if dd.get("start_year") is not None and dd.get("precision")=="year":
                errs.append("[%s] no_later_than 不应当精确年(start_year)"%eid)
        if k=="range":
            r=dd.get("range")
            if not (isinstance(r,list) and len(r)==2 and all(isinstance(x,int) for x in r)):
                errs.append("[%s] range非法"%eid)
            elif r[0]>r[1]: errs.append("[%s] range start>end"%eid)
        if k=="approx_bp" and not isinstance(dd.get("approx_bp"),int):
            errs.append("[%s] approx_bp缺近似BP"%eid)
        # 非精确日不得有日月/日干支
        g=e.get("gregorian",{}); gz=e.get("ganzhi",{})
        if k!="exact_year":
            if g.get("start",{}).get("month") is not None or g.get("start",{}).get("day") is not None:
                errs.append("[%s] 非exact_year不应有月/日"%eid)
            if gz.get("day") is not None: errs.append("[%s] 非exact_year不应有日干支"%eid)
        # 评分：成就类应为0
        if e.get("evaluation",{}).get("score",0)!=0:
            errs.append("[%s] 成就类评分应为0"%eid)
    print("inventions88 专用校验：共%d条，错误%d"%(len(d["events"]),len(errs)))
    for x in errs[:15]: print("  ",x)
    return len(errs)

if __name__=="__main__":
    sys.exit(0 if main()==0 else 1)
