"""R54 原典对读、按历法复排的同字对照和公开旧盘的结构试验。"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from yuanhai.engine import calendar, canggan, dayun, functional_scope as f
from yuanhai.engine import relations, transmission as m

DOCS = Path(__file__).resolve().parents[1] / "docs"

# 只取沈文具序的两组三式及中间一组正例；癸己并举取徐注的一种代表。
# 顺序为年、月、时，不把反设的月支或缺字填成生辰。首式有救，其余无此救。
ORDERS = (("丙", "戊癸", ("癸甲戊", "戊癸甲", "甲癸戊")),
          ("丙", "己癸", ("癸辛己", "己癸辛")),
          ("辛", "壬丙", ("壬戊丙", "丙壬戊", "戊丙壬")))


def trial(day, actors, seq):
    stems = dict(zip("年月时", seq), 日=day)
    src, dst = ("年月时"[seq.index(a)] for a in actors)
    return f.reach(stems, src, dst)


def errors(rows, key, label, modes):
    return {name: [row["id"] for row in rows if row[key][name] != row[label]] for name in modes}


def orders():
    rows, groups = [], defaultdict(Counter)
    for day, actors, seqs in ORDERS:
        for i, seq in enumerate(seqs):
            result = trial(day, actors, seq)
            rows.append({"id": seq, "日": day, "施受": actors, "原评直达": i > 0,
                         "直达": result["可直达"], "制施者": result["制施者"], "转生": result["转生"]})
            groups[day, actors, tuple(sorted(seq))][i > 0] += 1
    return {"对读": rows, "各法失配": errors(rows, "直达", "原评直达", f.MODES),
            "不见位置最多符合": sum(max(group.values()) for group in groups.values()),
            "改读另算": {s: trial("丙", a, s)["可直达"]
                         for a, s in (("戊癸", "癸戊甲"), ("己癸", "癸己辛"))}}


def predict(p, pair):
    """只用四柱及所问干对，所有同名位置均计算。"""
    roots = {relations.ELEM_OF_GAN[h["stem"]] for gz in p for h in canggan.hidden_of(gz[1])}
    options = []
    for item in f.inspect(p)["五合"]:
        ends = item["两端"]
        if {e[-1] for e in ends} != set(pair):
            continue
        retained = {s: relations.ELEM_OF_GAN[s[-1]] in roots for s in ends}
        options.append({"位": ends, "可能相合": item["原局位置测试"]["可直达"],
                        "有根保用": retained, "一律保用": True, "一律失用": False,
                        "日合保用": item["日干参与"], "外用": item["逐端假设"]})
    return options


def other_books():
    readings = json.loads((DOCS/"r54_readings.json").read_bytes())["判例"]
    keep_modes = ("一律保用", "一律失用", "有根保用")
    rows, skipped = [], []
    for item in readings:
        options = predict(item["四柱"], item["五合"])
        if not options:
            raise ValueError(item["id"])
        if not item["定位"]:
            skipped.append({"id": item["id"], "未分位": [x["位"] for x in options]})
            continue
        choice, = [x for x in options if "".join(e[0] for e in x["位"]) == item["定位"]]
        keep = {k: choice[k] for k in keep_modes}
        keep["有根保用"] = keep["有根保用"][item["端"]]
        rows.append({"id": item["id"], "位": choice["位"], "原评论合": item["原评论合"],
                     "论合": choice["可能相合"], "原评仍用": item["仍用"], "仍用": keep})
    return {"对读": rows, "不计分": skipped, "论合失配": errors(rows, "论合", "原评论合", f.MODES),
            "仍用失配": errors(rows, "仍用", "原评仍用", keep_modes),
            "仅原评论合时的仍用失配": errors([x for x in rows if x["原评论合"]],
                                          "仍用", "原评仍用", keep_modes)}


def _panel(date):
    b = calendar.pillars_from_datetime(*date)
    return tuple(b[k+"_gz"] for k in ("year", "month", "day", "hour"))


def twins():
    dates = ((1963, 9, 20, 2), (2009, 9, 18, 6))
    p, q = map(_panel, dates)
    if (p[2] != q[2] or p[1][1] != q[1][1] or sorted("".join(p)) != sorted("".join(q))):
        raise AssertionError("需同字、同日柱、同月令")
    panels = []
    for date, chart in zip(dates, (p, q)):
        attack, = [row for row in f.inspect(chart)["原局克向"]
                   if row["施"][-1] == "己" and row["受"][-1] == "癸"]
        panels.append({"合成时刻": list(date), "四柱": list(chart), "己克癸": attack,
                       "统一加入甲辰": f.exposure(chart, "甲辰")})
    return {"对照": panels, "旧表示相同": m.board(p) == m.board(q),
            "旧法全相同的年柱数": sum(m.totals(*m.board(p, y=y)) == m.totals(*m.board(q, y=y))
                             for y in calendar.JIAZI), "每柱比较选择数": len(m.RULES)}


def scan():
    """对齐 R53 的公共项子集。只比较同日干、同运、同年转移，丢掉人名、干支名及位置名。"""
    panels = [tuple(x["四柱"]) for x in json.loads((DOCS/"r24_results.json").read_bytes())["窗口"]]
    if len(set(panels)) != len(panels):
        raise ValueError("重复原局")
    policies = ("不限", "隔即阻", "制或通", "日亦可隔")
    counts = Counter()
    groups = defaultdict(list)
    for p in panels:
        # 只计停克后原局内再无同向直达的受者个数。无岁运位置权重，无起点自计。
        losses = {}
        for y in calendar.JIAZI[:10]:
            losses[y[0]] = tuple(len({r["受"] for r in f.exposure(p, y, mode=mode)["若只停外克"]
                                     if not r["其余同向"]}) for mode in policies)
        for forward in (True, False):
            d = dayun.dayun_sequence(p[1], forward, 1)[0]
            seq = [m.board(p, d, gz) for gz in calendar.JIAZI]
            for i, (a, b) in enumerate(zip(seq, seq[1:]+seq[:1])):
                counts["相邻比较"] += 1
                diff = tuple(j-k for j,k in zip(b[0], a[0]))
                if m.delta(m.totals(*b), m.totals(*a)) != m.totals(diff, m.FULL):
                    continue
                counts["与公共项一致"] += 1
                x, y = calendar.JIAZI[i], calendar.JIAZI[(i+1) % 60]
                groups[p[2][0], d, x, y].append(tuple(v-u for u,v in zip(losses[x[0]], losses[y[0]])))
    valid = [g for g in groups.values() if len(g)>1]
    return {"原局": len(panels), **counts, "同日干运年且多盘的组": len(valid),
            "组内比较记录": sum(map(len, valid)),
            "组内至少两种差值的组": {mode: sum(len({x[i] for x in g})>1 for g in valid)
                              for i,mode in enumerate(policies)},
            "隔即阻与制或通差值相异记录": sum(x[1] != x[2] for g in valid for x in g)}


def remote():
    """见过原评后构造的反驳集。比较极简蕴含，不能作为独立检验。"""
    from yuanhai.engine import huagi, shishen
    lines = (("徐注隔乙", "癸巳 壬戌 乙巳 戊寅", False),
             ("徐注隔丁", "乙酉 甲申 丁巳 庚戌", True),
             ("徐注得气于申", "庚申 戊寅 丙申 乙未", True),
             ("快览巳时", "壬申 辛亥 癸酉 丁巳", False))
    rows = []
    for name, pillars, observed in lines:
        p = pillars.split()
        g = [z[0] for z in p]
        h = huagi.HUA_MAP[frozenset((g[0], g[3]))]
        branch = [relations.ELEM_OF_ZHI[z[1]] for z in p]
        tie, = [x for x in f.inspect(p)["五合"]
                if [s[0] for s in x["两端"]] == ["年", "时"]]
        profile = [shishen.ten_god(g[2], s)["name"] for s in g+[canggan.HIDDEN[p[1][1]]["ben_qi"]]]
        route = tie["原局位置测试"]["可直达"]
        rows.append({"id": name, "四柱": p, "四干及月支本气相对十神": profile,
                     "化神五行": h, "原评论合": observed,
                     "假设": {"隔即阻": route["隔即阻"], "制或通": route["制或通"],
                              "日亦可隔": route["日亦可隔"], "月支本气同化神": branch[1] == h,
                              "任一支本气同化神": h in branch}})
    return {"对读": rows, "各法失配": errors(rows, "假设", "原评论合", rows[0]["假设"])}


def run():
    return {"范围": "原评局部作用与结构区分。合后失克为假设，未作人生预测。",
            "先后": orders(), "相神": {day: f.interrupt(day, "戊", "癸", "丁", "辛") for day in "甲乙"},
            "同字复排": twins(), "异书": other_books(), "遥合反例": remote(), "旧盘扫描": scan(),
            "隔日仍论夺食": {p: f.food_routes(p.split()) for p in
                         ("己亥 丙寅 甲寅 壬申", "庚申 戊寅 壬子 甲辰")}}


if __name__ == "__main__":
    report = run()
    dest = Path(sys.argv[1]) if len(sys.argv) > 1 else DOCS/"r54_results.json"
    dest.write_bytes((json.dumps(report, ensure_ascii=False, indent=1)+"\n").encode("utf-8"))
    for part in ("先后", "异书", "旧盘扫描"):
        print(part, {k: v for k,v in report[part].items() if k not in ("对读", "改读另算")})
