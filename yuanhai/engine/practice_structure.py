"""跨书实务中的结构复算。输入不含姓名、事迹、原断，不裁喜忌与事件。"""
from . import calendar, dayun, experimental_r48, shensha, shishen

PLACES = "年月日时"


def _pillars(pillars, luck=None, year=None):
    if not isinstance(pillars, (tuple, list)):
        raise ValueError("请依次给年、月、日、时四柱")
    experimental_r48._check(pillars, luck, year)
    return tuple(pillars)


def _role(p, i):
    return "日主" if i == 2 else shishen.ten_god(p[2][0], p[i][0])["name"]


def _owners(p, branch):
    return [PLACES[i]+g for i, (g, _) in enumerate(p) if shensha.LU[g] == branch]


def echo(pillars, branch):
    """只查与来支相同的原支。保留 R62 逐柱回放格式。"""
    p = _pillars(pillars)
    if not isinstance(branch, str) or len(branch) != 1 or branch not in calendar.ZHI:
        raise ValueError("来支须为一个地支")
    return [{"位置": PLACES[i], "原柱": gz, "禄主": _owners(p, branch), "上坐": _role(p, i)}
            for i, gz in enumerate(p) if gz[1] == branch]


def lu_trace(pillars, luck=None, year=None):
    """从日干依次查原局禄支与上坐天干。每条路径按柱位判重，末步保留回指。"""
    p = _pillars(pillars, luck, year)
    paths = []

    def walk(indices, steps):
        i = indices[-1]
        source = PLACES[i] + p[i][0]
        branch = shensha.LU[p[i][0]]
        hits = [j for j, gz in enumerate(p) if gz[1] == branch]
        if not hits:
            paths.append({"步骤": steps, "止于": source+"禄在"+branch+"，原局未见该支"})
        for j in hits:
            step = {"从": source, "禄": branch, "到": PLACES[j]+p[j], "上坐": _role(p, j)}
            if j in indices:
                paths.append({"步骤": steps+[step], "止于": "回到"+PLACES[j]+"柱"})
            else:
                walk(indices+(j,), steps+[step])

    walk((2,), [])
    stages = {}
    for name, gz in (("大运", luck), ("流年", year)):
        if gz:
            stages[name] = {"干支": gz, "来干十神": shishen.ten_god(p[2][0], gz[0])["name"],
                            "来支对应原局禄主": _owners(p, gz[1]),
                            "原支重见": echo(p, gz[1])}
    return {"四柱": list(p), "日干循禄": paths, "岁运": stages}


def _matcher(term):
    if isinstance(term, str) and len(term) == 1 and term in (calendar.GAN + calendar.ZHI):
        return lambda pillar: term in pillar
    if term in calendar.JIAZI:
        return lambda pillar: term == pillar
    raise ValueError("筛选项须为一干、一支或完整干支")


def age_overlap(birth_year, birth_hour, gender, annual, minor):
    """邵书时柱起小运法。比较一个干支轮次内两种条件各自留下的虚岁。"""
    if birth_year not in calendar.JIAZI or birth_hour not in calendar.JIAZI:
        raise ValueError("年柱与时柱须在六十甲子内")
    if gender not in ("M", "F"):
        raise ValueError("排运性别须为 M 或 F")
    match_year, match_minor = _matcher(annual), _matcher(minor)
    forward = dayun.direction(birth_year[0], gender)[0] == 1
    years = [birth_year] + dayun.dayun_sequence(birth_year, True, 59)
    minors = dayun.dayun_sequence(birth_hour, forward, 60)
    a = [n for n, y in enumerate(years, 1) if match_year(y)]
    b = [n for n, m in enumerate(minors, 1) if match_minor(m)]
    both = sorted(set(a) & set(b))
    return {"年柱": birth_year, "时柱": birth_hour, "小运方向": "顺" if forward else "逆",
            "流年条件": annual, "小运条件": minor, "流年虚岁": a, "小运虚岁": b,
            "同取虚岁": both, "条件等价": a == b, "追加小运排除的虚岁": sorted(set(a) - set(b)),
            "同取明细": [{"虚岁": n, "流年": years[n-1], "小运": minors[n-1]} for n in both]}
