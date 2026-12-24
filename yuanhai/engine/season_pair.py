"""R56 只读生时、历法与目标年份。输出相对方向，不读取任何赛果。
方向 +1 为后一年，-1 为前一年。错移对照固定年月、交运表，只平移日时。
"""
from datetime import date, datetime, timedelta
from functools import lru_cache

from . import calendar as cal, dayun, flow_destination as flow


def _civil(t):
    return t.year, t.month, t.day, t.hour, t.minute


def _instant(beijing):
    args = _civil(beijing)
    ctx = cal.pillars_from_datetime(*args)
    steps = dayun.dayun_full(ctx,*args,"M")["steps"]
    return (ctx["year_gz"],ctx["month_gz"]), ctx["jd_birth"], steps


def _local_clock(d, hour):
    # 当地民用日和时支。子初换日。年月与起运由同一真实时刻在北京时间的节距决定。
    day = cal.day_ganzhi_by_jdn(cal.jdn_from_gregorian(d.year,d.month,d.day)+int(hour==23))
    branch = (hour+1) % 24 // 2
    stem = (2*cal.GAN.index(day[0])+branch) % 10
    return day, cal.GAN[stem]+cal.ZHI[branch]


def _sign(n):
    return (n>0)-(n<0)


def compare(pillars, first, second):
    """比较同一原局下两个 (运柱, 年柱)。严格并列不选，不能分开加总不同路线。"""
    p = tuple(pillars)
    if any(len(segment)!=2 or not all(segment) for segment in (first,second)):
        raise ValueError("两侧均需运柱和年柱")
    for segment in (first,second):
        flow._prepare(p,*segment,"分根")
    paths, _ = flow._locked(p,"分根")
    boards = [flow._board(p,tuple(s),"分根") for s in (first,second)]
    changes = {k:[] for k in flow.GOALS}
    for path in paths:
        a,b = [flow._measure(p,t,path,"分根") for t in boards]
        for k in changes:
            changes[k].append(flow._compare(b[k], a[k]))
    return {k: flow._consensus(v) for k,v in changes.items()}


def _panels(p, d, hour, first, second, include_shifted_reach=False):
    out = compare(p, first, second)
    alt = p[:2] + _local_clock(d+timedelta(days=1),hour)
    control = compare(alt,first,second)
    out["错日"] = control["留"]
    if include_shifted_reach:
        out["错日达"] = control["达"]
    return out


def timed(d, time, offset, years):
    """时刻组。公历年索引，每项与次年比较。offset 是出生时刻当地 UTC 时差，含夏令时。"""
    t = datetime.combine(d,time)
    bj = t+timedelta(hours=8-offset)
    ym, _, steps = _instant(bj)
    p = ym+_local_clock(d,t.hour)
    anchor = dict(zip(("y","m","d","hour","minute"), _civil(bj)))
    out = {}
    for y in years:
        contexts = [dayun.annual_context(anchor,steps,i) for i in (y,y+1)]
        if any(not s or a["已排运限外天数"] for s,a in contexts):
            raise ValueError("排运不足")
        left,right = [(s["ganzhi"], a["流年"]) for s,a in contexts]
        out[y] = {**_panels(p,d,t.hour,left,right),
                  "全程同运": left[0]==right[0] and all(len(a["运段"])==1 for _,a in contexts)}
    return out


@lru_cache(maxsize=128)
def _range(y):
    # 覆盖全球当地 3 月 1 日零点到次年 12 月 1 日零点。均折合北京时。
    return (cal._civil_to_jd(y,2,28,0,0),cal._civil_to_jd(y+1,12,2,0,0))


def _stable(bounds, y):
    lo,hi = _range(y)
    selected = set()
    if bounds[0][0] != bounds[1][0]:
        return None
    for _,jd,steps in bounds:
        # 同一节月内，起运绝对时刻随生时单调，取整误差另留两天。
        candidates = [s["ganzhi"] for s in steps if jd+s["start_age"]*365.2422 <= lo-2
                      and jd+s["end_age"]*365.2422 >= hi+2]
        if len(candidates)!=1:
            return None
        selected.add(candidates[0])
    return next(iter(selected)) if len(selected)==1 else None


SLOTS = ((0,1),)+tuple((h,2) for h in range(2,23,2))+((23,1),)


def undated_hours(d, years, include_shifted_reach=False):
    """仅有生日。时段按小时数加权，非实际出生频率。排除节和大运交界不明的比较。"""
    start = datetime.combine(d,datetime.min.time())
    bounds = [_instant(start+timedelta(hours=h)) for h in (-6,44)]
    ym = bounds[0][0]
    result = {}
    for y in years:
        luck = _stable(bounds,y)
        if not luck:
            result[y] = None
            continue
        a,b = ((luck,cal.liunian_ganzhi(i)) for i in (y,y+1))
        votes = [(w,_panels(ym+_local_clock(d,h),d,h,a,b,include_shifted_reach)) for h,w in SLOTS]
        panel = {k:_sign(sum(w*v[k] for w,v in votes)) for k in votes[0][1]}
        panel["全时同向"] = flow._consensus(v["留"] for _,v in votes)
        result[y] = panel
    return result
