"""任氏东方相邻两例。检验丢失位置的表示，并构造历法许可的竞争解释。"""
from itertools import product, permutations
from yuanhai.engine import calendar, season_constraint as season, experimental_r50, transmission as m
from .r44_audit import _births
from .r52_freeze import SUPP, read
from .r9_external_strength import calendar_consistent


def calendar_example(p):
    if not calendar_consistent(p):
        raise ValueError("干支校验失败 "+str(p))
    date,hour,_ = next(_births(p))
    return [*date,hour]


def describe(p):
    return {"四柱": p,"可排历示例":calendar_example(p),"分项":season.inspect(p),
            "显位":list(m.board(p)[0]), "中继":[m.ROLES[i] for i in m.board(p)[1]],
            "R50主线":experimental_r50.diagnose(p)[0]["路线"]}


def collision():
    base = ["辛卯 庚寅 甲辰 丙寅".split(),"庚寅 庚辰 甲寅 丁卯".split()]
    record = [describe(p) for p in base]
    same = []
    for luck in calendar.JIAZI:
        a,b = [m.board(p,luck) for p in base]
        if a == b and m.totals(*a)==m.totals(*b):
            same.append(luck)
    candidates = []
    for branches in sorted(set(permutations("寅卯辰寅"))):
        for y,mo,h in product("庚辛","庚辛","丙丁"):
            p = [g+z for g,z in zip((y,mo,"甲",h),branches)]
            if calendar_consistent(p):
                candidates.append(p)
    if sorted(base)!=sorted(candidates) or len(same)!=60:
        raise ValueError("受限枚举或等价关系失效")
    # 乙日庚年，寅时与寅月同为戊寅，辰时与辰月同为庚辰。相同四柱集合交换两柱。
    swap = []
    for z in "子寅辰午申戌":
        left = ["庚"+z,"戊寅","乙卯","庚辰"]
        right = [left[0],left[3],left[2],left[1]]
        if m.board(left)!=m.board(right):
            raise ValueError("换位不应改变无位置表示")
        swap.append({"寅月":describe(left),"辰月":describe(right),"原评":None})
    return {"出处":"https://luckclub.cn/pdf/bazi/007.pdf#page=36",
            "两盘":record,"任氏所论金的作用":["欲去","取用"],
            "限定枚举":"地支寅卯辰寅全排列，年、月干金，甲日，时干火。只得已知两式。",
            "通过干支初筛":candidates,"同加任一运柱仍同表示的数量":len(same),
            "换柱反例设计":swap, "限制":"六十运只查表示，不声称全在两盘实际运序。"
                "交换月时的六对没有判词。金坐辰两边都有，月令改变同时也改变了时柱。"
                "排历日期只是构造见证，不是人物生日。"}


def indicators(p):
    item, = season.inspect(p)["成方"]
    roots, seat = bool(item["同类藏根"]), bool(item["制者坐生处"])
    return item, {"有根或坐生":roots or seat,"只看根":roots,"只看坐生":seat,
                  "有根或全局任何支本气来生":roots or bool(item["支本气生制者"]),
                  "月支非方中前两支":not item["方中本气当令"]}


def _panel(rows):
    counts = {}
    for row in rows:
        for k,v in row["条件"].items():
            scores = counts.setdefault(k,{"同向":0,"相反":[]})
            if v == (row["取舍"]=="明确取"):
                scores["同向"] += 1
            else:
                scores["相反"].append(row["页及四柱"])
    return {"条":len(rows),"取":sum(r["取舍"]=="明确取" for r in rows),"对照":counts}


def chapter():
    rows = []
    for r in read(SUPP/"season_r52.json"):
        p = r["pillars"]
        item,flags = indicators(p)
        if (r["方"]!=item["齐支"] or r["制神"]!=item["制者"] or
                r["透制"]!=[s[1] for s in item["制者透处"]] or r["月令"]!=p[1][1]):
            raise ValueError("季方或制者标注错位")
        rows.append({"页及四柱":str(r["pdf_page"])+" "+" ".join(p),"透出":bool(r["透制"]),
                     "可排历示例":calendar_example(p),"取舍":r["取舍"],"直接":r["直接论制方"],
                     "条件":flags,"位置":item})
    known = [r for r in rows if r["取舍"]!="未明"]
    shown = [r for r in known if r["透出"]]
    direct = [r for r in shown if r["直接"]!="未明"]
    if any((r["直接"]=="取") != (r["取舍"]=="明确取") for r in direct):
        raise ValueError("直论制方与一般取舍相反，请拆开核查")
    return {"条":len(rows),"不同原局":len({tuple(r["页及四柱"].split()[1:]) for r in rows}),
            "未明":len(rows)-len(known),"有透但未明":[r["页及四柱"] for r in rows if r["透出"] and r not in known],
            "全部有取舍":_panel(known),"制者透出":_panel(shown),"透出且直接论制方":_panel(direct),
            "透出并移除发现四盘":_panel([r for r in shown if r["页及四柱"].split()[0] not in ("36","93","114")]),
            "逐条":rows,"警告":"看过判词后的候选。取舍合并当令取用、辅助、调候和行运，"
                         "不等于原局已能制方。其他书须保持相同入选、作用及未知口径。"}
