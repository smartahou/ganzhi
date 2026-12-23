"""两段条件例的可满足性。强读四支均取自所列集合，弱读只放开其中一支。"""
from collections import Counter
from itertools import product

from yuanhai.engine import calendar, canggan, dayun, experimental_r46 as r
from yuanhai.tools import r46_wood_dates as dates

J = calendar.JIAZI


def _space(masters):
    ym = [(g, J[(12 * i + 2 + m) % 60]) for i, g in enumerate(J) for m in range(12)]
    dh = [(g, J[(12 * i + h) % 60]) for i, g in enumerate(J)
          if g[0] in masters for h in range(12)]
    for a, b in product(ym, dh):
        yield a + b


def _water():
    extent = {n: Counter() for n in (4, 3)}
    lucks = {n: Counter() for n in extent}
    sample = {}
    eligible = set()
    for p in _space("壬癸"):
        z = {g[1] for g in p}
        n = sum(g[1] in r.EARTH_BRANCHES for g in p)
        if n not in extent:
            continue
        a, b = extent[n], lucks[n]
        a["四柱"] += 1
        if any(g[0] in "戊己" for g in p):
            continue
        a["官杀不透"] += 1
        details = r.hidden_water(p)
        if not details["官杀俱藏且不透"]:
            continue
        a["官杀俱藏"] += 1
        if not details["原局无明木"]:
            continue
        a["原无明木"] += 1
        if not any(h["stem"] in "甲乙" for x in z for h in canggan.hidden_of(x)):
            a["连藏干也无木"] += 1
        if "未" in z:
            a["有未"] += 1
            if n == 4:
                eligible.add(p)
        need = set("亥卯未") - z
        a["只差一支"] += int(len(need) == 1)
        a["只差一支且无透本木"] += int(len(need) == 1 and details["原局无透本木"])
        for forward in (True, False):
            for index, d in enumerate(dayun.dayun_sequence(p[1], forward, 8), 1):
                b["合成运"] += 1
                wood, water = d[1] in "寅卯", d[1] in "亥子"
                b["木运按支"] += int(wood)
                b["水运按支"] += int(water)
                b["木运按干"] += int(d[0] in "甲乙")
                b["水运按干"] += int(d[0] in "壬癸")
                b["干木支水或干水支木"] += int((wood and d[0] in "壬癸") or (water and d[0] in "甲乙"))
                b["木局齐支"] += int(need == {d[1]})
                if need != {d[1]}:
                    continue
                b["木局齐支且支木"] += int(wood)
                b["木局齐支且支水"] += int(water)
                if not details["原局无透本木"] or d[0] in "甲乙":
                    continue
                b["原无透本木且补齐仍无明木"] += 1
                if not sample and r.assess(p, d)["三合"]["木"]["无冲全局"]:
                    sample = {"四柱": list(p), "方向": "顺" if forward else "逆", "步": index, "大运": d}
    if eligible != set(dates.charts()):
        raise ValueError("两种独立枚举所得原局不同")
    return {"分组": {str(n): {"原局": extent[n], "顺逆各八运": lucks[n]} for n in extent},
            "三支限定的无冲例": sample,
            "口径": "壬癸日，官杀不透且戊己俱藏，原局无明木。支木取寅卯，支水取亥子。"
                  "四支限定时，原有木若连辰未藏乙也一律算有效，则原无制者无法再由一运一年齐亥卯未。"
                  "三支限定只放开一支，合成运序不等于实有命例。"}


def _officer():
    tally, months, hours, hidden = Counter(), set(), set(), []
    for p in _space("甲"):
        # 试读时上为辛官。固定 A 的“死官”不在源文件改字。
        if p[0][0] != "辛" or p[1][1] != "酉" or p[3][0] != "辛":
            continue
        months.add(p[1])
        hours.add(p[3])
        tally["合条件"] += 1
        tally["透伤官"] += int(any(g[0] == "丁" for g in p))
        tally["透庚"] += int(any(g[0] == "庚" for g in p))
        tally["庚申整柱"] += int("庚申" in p)
        positions = [pos for pos, gz in zip(r.POSITIONS, p)
                     if any(h["stem"] == "庚" for h in canggan.hidden_of(gz[1]))]
        tally["藏庚"] += int(bool(positions))
        tally["支有申"] += int(any(g[1] == "申" for g in p))
        if positions:
            hidden.append({"四柱": list(p), "庚位置": positions})
    if len(months) != 1:
        raise ValueError("需分别排月运")
    (month,) = months
    seq = {}
    for key, fw in (("顺", True), ("逆", False)):
        steps = dayun.dayun_sequence(month, fw, 12)
        seq[key] = {"干火": [x for x in steps if x[0] in "丙丁"],
                    "支火": [x for x in steps if x[1] in "巳午"],
                    "支火又藏庚": [x for x in steps if x[1] in "巳午" and
                                 any(h["stem"] == "庚" for h in canggan.hidden_of(x[1]))]}
    return {"试读时辛": tally, "月柱": sorted(months), "时柱": sorted(hours), "有藏杀": hidden,
            "十二运": seq, "限制": "仅在甲日、辛年、酉月、时干辛同时成立时。"
                          "金或庚申也可能另起条件或分指干支，不将有金直接判混杂。"}


def run():
    return {"A615": _water(), "A624": _officer()}
