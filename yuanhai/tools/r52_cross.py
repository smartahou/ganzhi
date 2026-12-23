"""异书和同盘冲突。实测前不以书名决定通用规则的输出。"""
from collections import Counter, defaultdict
from itertools import permutations
from yuanhai.engine import calendar, relations as rel
from .r52_position import indicators, calendar_example
from .r52_freeze import SUPP, read
from .r9_external_strength import calendar_consistent


def slot_choices(rows):
    """固定每一柱原来的干和全部原根，统一换它向哪一支寻找供应。不是排新盘。"""
    values = {}
    for perm in permutations(range(4)):
        hits = 0
        for r in rows:
            item,flags = indicators(r["pillars"])
            p, force = r["pillars"], item["制者"]
            offer = any(rel.ELEM_OF_GAN[gz[0]]==force and rel.SHENG[rel.ELEM_OF_ZHI[p[perm[i]][1]]]==force
                        for i,gz in enumerate(p))
            hits += (flags["只看根"] or offer)==(r["取舍"]=="明确取")
        values["".join("年月日时"[i] for i in perm)] = hits
    return {"条":len(rows),"同向":values, "最优配法":[k for k,n in values.items() if n==max(values.values())]}


def cross_book():
    rows, known = [], defaultdict(Counter)
    for r in read(SUPP/"alternatives_r52.json"):
        p = r["pillars"]
        obj,flags = indicators(p)
        if not obj["制者透处"] or not all(r[k] for k in ("url","text","author","basis")):
            raise ValueError("缺少制者或来源")
        guess = "取" if flags["有根或坐生"] else "去"
        verdict = "不评" if r["view"]=="未明" else "同" if r["view"]==guess else "冲"
        if verdict!="不评":
            known[" ".join(p)][r["view"]]+=1
        rows.append({**r,"可排历示例":calendar_example(p),"已定条件的方向":guess,"判":verdict,
                     "制者支持":obj["制者支持"],"分歧":obj["制泄分歧"]})
    return {"原文层次":rows,"可评分判词数":sum(sum(x.values()) for x in known.values()),
            "可评不同盘数":len(known), "同盘不得换答案的最高同向数":sum(max(x.values()) for x in known.values()),
            "相反判词":{k:v for k,v in known.items() if len(v)>1},
            "限制":"有取用并不保证实际生效。材料经人为选取，含旧盘、同盘以及同向集中，不作准确率。"}


def year_grid():
    rows = []
    for gz in calendar.JIAZI:
        p = [gz,"丙寅","乙卯","庚辰"]
        if not calendar_consistent(p):
            continue
        obj,flags = indicators(p)
        year_feed = rel.ELEM_OF_GAN[gz[0]]=="土"
        rows.append({"年柱":gz,"可排历示例":calendar_example(p),"另透土":year_feed,
                     "有金根":flags["只看根"],"坐生":flags["只看坐生"],
                     "徐注见解":{"甲寅":"去","己卯":"取"}.get(gz),
                     "若仅凭外显财": "取" if year_feed else "去",
                     "若仅凭另有金根或坐生": "取" if flags["有根或坐生"] else "去"})
    return {"月日时":["丙寅","乙卯","庚辰"],"年柱替换":rows,
            "限制":"只标所核的两处徐注。变动年干同时改变年支，甲卯和己寅不合法。"
                   "其余格仅为条件预测。两说都不能决定作者会用哪个目的。"}


def run():
    known = [r for r in read(SUPP/"season_r52.json") if r["透制"] and r["取舍"]!="未明"]
    return {"位置对照":slot_choices(known),
            "去发现四盘":slot_choices([r for r in known if r["pdf_page"] not in (36,93,114)]),
            "异书":cross_book(), "同一月日时":year_grid()}
