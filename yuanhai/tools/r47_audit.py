"""R47 封存核对、分层判词及假说压力测试。评分材料不进入推演器。"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

from yuanhai.engine import dayun, experimental_r47 as model, experimental_r47b as relation
from yuanhai.tools import r44_audit, r47_algebra, r47_compare, r47_freeze
from yuanhai.tools.r9_external_strength import calendar_consistent


ROOT = Path(__file__).resolve().parents[1]
URL = "https://luckclub.cn/bazi/001/{}/"
# 依次为网页行、短锚、原局明确角色、只在宽读中加入的角色、校读。扩展评注非固定 A。
READINGS = (
    (129, "辛用丙为夫星", "正官", None, "日辛胜时辛。不可据争夫反读成时辛已合去丙。"),
    (131, "戊土正夫", "正官", None, "戊为正夫仍可被争去。时壬胜日癸，壬戊不是五合。"),
    (62, "己合甲官", None, "正官", "点合，未明说取用。明甲与寅中甲并存。"),
    (63, "丙以癸为夫", "正官", None, "日丙合时辛为财。官杀模型不评分这一合。"),
    (36, "丁壬合", None, None, "鸳鸯比翼两两相合。丁壬取日时为明读，未明点取官。"),
    (114, "庚用丁为官", "正官", None, "原局癸伤丁。顺四丁巳运会丙杀克身，未点名哪一丙或改用丙。"),
    (58, "丙合辛煞", None, None, "旧盘。申庚受冲，巳庚去留不明。合辛未言去辛。"),
    (191, "一壬合二丁为制", None, None, "时壬合年、月明丁。未中第三丁未点名，合制不等于净去。"),
    (304, "甲己合化", None, None, "明甲和亥中甲难定位，合化为贵不等于独取甲官。"),
    (136, "己用甲为夫", "正官", None, "甲、乙并论，月甲与亥甲分论，未断合去。"),
    (420, "资戊土之官", None, "正官", "官印并举，未独取戊。年时两透、双申藏戊，位置未定。"),
)
DEVELOP = (
    ("壬子 甲辰 己卯 壬申", URL.format(292), 179, "庚金合卯中乙木", "月时正官与时壬有疑，只取合的对象。"),
    ("丙午 丙申 甲寅 丁卯", URL.format(292), 181, "不敌月令之煞", "原局不足与后运另论。"),
    ("甲寅 己巳 己卯 辛未", "https://taoly.app/library/bazi/yuan-hai-zi-ping/300/", 30,
     "月上己巳合去", "月己合去年甲，不能推为取乙。"),
)


def _anchors():
    lines = (ROOT.parent / "research/原典库/渊海子平.txt").read_text("utf8").splitlines()
    ids = {p["text"]: p["id"] for c in r44_audit._read("data/corpus.json")["chapters"] for p in c["paragraphs"]}
    refs = {608: "合辛丑之杀", 610: "又无制伏", 612: "戊与癸合", 667: "用癸为官",
            1361: "贪合忘杀", 1429: "亦有去杀留官", 1437: "合杀为贵", 1671: "二甲字，谓之争合",
            1764: "明杀合去", 1766: "暗杀合来", 2861: "去杀留官", 2863: "去官留杀", 3983: "留官去杀莫逢杀"}
    anchors, charts = {}, {}
    for i, term in refs.items():
        s = lines[i-1]
        if term not in s or s not in ids:
            raise ValueError(i)
        key = "A%d" % i
        anchors[key] = [ids[s], term]
        if "【" in s:
            charts[key] = re.search("【(.*?)】", s)[1].split("，")
    return anchors, charts


def _earlier(name):
    return r44_audit._read("kb/supplemental/" + name + ".json")["cases"]


def _score(stage, role):
    return {k: ("弃权" if v == "并列" else "吻合" if v == role else "冲突")
            for k, v in stage["优先对象"].items()}


def _summarize(items):
    return {"样本": list(items), "标签": dict(Counter(v[1] for v in items.values())),
            "吻合冲突弃权": {k: [sum(_score(s, role)[k] == result for s, role in items.values())
                               for result in ("吻合", "冲突", "弃权")]
                           for k in ("透本次序", "合留", "合去一处", "合去同类")}}


def _pair(stage, expected):
    return {k: "冲突" if any(x not in pairs for x in expected) else "相容" if len(pairs) > 1 else "唯一"
            for k, pairs in stage["首选合"].items()}


def _birth_check(p):
    if not calendar_consistent(p):
        raise ValueError("干支不一致")
    dates = [list(date) for date, hour, ctx in r44_audit._births(p)]
    return {"850至1619年柱时支中点候选": len(dates), "首个推算公历": dates[0] if dates else None}


def _audit():
    anchors, charts = _anchors()
    stages, new, old, interpretations, records = {}, {}, {}, {}, {}
    raw = json.loads(r47_freeze.OUT.read_bytes())
    if raw != r47_freeze.run() or len(READINGS) != len(raw["封存"]):
        raise ValueError("封存结果或样本数变化")
    panel = {tuple(row["四柱"]) for row in r44_audit._read("docs/r24_results.json")["窗口"]}
    for row, (line, anchor, role, wide, note) in zip(raw["封存"], READINGS):
        i, p = row["序"], row["四柱"]
        key = "S%d" % i
        stages[key] = s = row["预测"]["各阶段"][0]
        if (tuple(p) in panel) != (i == 7):
            raise ValueError("检查同盘重叠")
        if role:
            new[key] = s, role
        if wide:
            interpretations[key] = s, wide
        records[key] = {"四柱": p, "网页": URL.format(row["来源节号"]), "行": line, "锚": anchor,
                        "R24已见": tuple(p) in panel, **_birth_check(p), "校读": note,
                        "混见": s["混见"], "明点角色": role, "宽读另取": wide, "模型": s["优先对象"],
                        "计分": _score(s, role) if role else None}
    for i, (text, url, line, anchor, note) in enumerate(DEVELOP, 1):
        key = "R47-%02d" % i
        p = charts[key] = text.split()
        records[key] = {"四柱": p, "网页": url, "行": line, "锚": anchor, **_birth_check(p),
                        "R24已见": tuple(p) in panel, "校读": note}
    cases = _earlier("control_challenge_r10u") + _earlier("killer_pattern_panel_r13n")
    for row in cases:
        key = row["id"]
        if key not in ("R10U-01", "R13N-H1", "R13N-H2", "R13N-H3", "R13N-H6"):
            continue
        charts[key] = row["pillars"]
        records[key] = {"四柱": charts[key], "网页": row["source"], "锚": row["anchor"]}
    for key, p in charts.items():
        stages[key] = s = model.assess(p)["各阶段"][0]
        if key in ("A667", "R10U-01") or key.startswith("R13N-"):
            role = "偏官" if key.startswith("R13N-") else "正官"
            old[key] = s, role
            records.setdefault(key, {"四柱": p}).update({"明点角色": role, "模型": s["优先对象"],
                                                      "计分": _score(s, role)})
    if charts["R13N-H2"] != records["S7"]["四柱"]:
        raise ValueError("S7 去重")
    points = {"A608": [["时透干丙", "年透干辛"]], "R47-01": [["时本气庚", "日本气乙"]],
              "R47-03": [["月透干己", "年透干甲"]], "R10U-01": [["时中气庚", "日本气乙"]],
              "S7": [["月透干丙", "时透干辛"]], "S8": [["时透干壬", "年透干丁"], ["时透干壬", "月透干丁"]]}
    checks = {k: {"指定关系": v, "读法": _pair(stages[k], v), "原排名": stages[k]["首选合"],
                  "合杀兼食伤克杀": stages[k]["合杀兼食伤克杀"]} for k, v in points.items()}
    resolution = {k: relation.capacity(stages[k]) for k in ("A608", "A612", "R10U-01", "S8")}
    by_role = {"封存新盘": _summarize(new),
               "其中混见": _summarize({k: v for k, v in new.items() if v[0]["混见"]}),
               "加入宽读": _summarize({**new, **interpretations}),
               "已见六例": _summarize(old),
               "已见明断去留": _summarize({"R10U-01": old["R10U-01"]})}
    own = {k: stages[k]["日主自合"] for k in ("S1", "S2", "S3", "S5", "S9", "S11", "R47-03")}
    d = dayun.implied_world(*records["S6"]["四柱"][:2], ["丁巳"])
    trace = model.assess(charts["A667"], "癸亥", "庚申")
    return {"固定A": anchors, "逐例": records, "预设口径": raw["计分"], "角色": by_role,
            "第三方位置": checks, "日主自合另列": own, "揭晓后容量": resolution,
            "S6丁巳顺运步数": d["顺"]["运序列"].index("丁巳") + 1,
            "S6大运": raw["封存"][5]["预测"]["岁运变化"], "A667": trace,
            "限制": "合的目标、取用角色、实际去留分开。R10U点制非点合，只作定位迁移。S7同R13N-H2。"
                  "S8双透两处同分只计相容，不能按两次独立命中。无独立新样本。"}


def _panel():
    ps = [v["四柱"] for v in r44_audit._read("docs/r24_results.json")["窗口"]]
    if len(set(map(tuple, ps))) != len(ps) or not all(map(calendar_consistent, ps)):
        raise ValueError("R24 盘库")
    totals = {k: Counter() for k in ("原局", "顺逆十二运")}
    examples = {}
    for p in ps:
        for d in [None] + [g for f in (True, False) for g in dayun.dayun_sequence(p[1], f, 12)]:
            data = model.assess(p, d)
            s = data["各阶段"][-1]
            group = "顺逆十二运" if d else "原局"
            c = totals[group]
            c["阶段"] += 1
            c["混见"] += int(s["混见"])
            c["兼合克杀"] += int(bool(s["合杀兼食伤克杀"]))
            c["见自合及第三方合"] += int(bool(s["日主自合"] and s["第三方五合"]))
            c["混见且四读分歧"] += int(s["混见"] and len(set(s["优先对象"].values())) > 1)
            c["去一处与去同类不同"] += int(s["优先对象"]["合去一处"] != s["优先对象"]["合去同类"])
            if d:
                change = data["岁运变化"][0]
                c["原局首选被改动"] += int(change["首选合改变"])
                c["假定去后重见"] += int(bool(change["若原局合去同类则重见"]))
            for k, profile in relation.capacity(s).items():
                gap = profile["一对一上限"] < profile["可达目标数"]
                c[k + "有配对"] += int(bool(profile["可达目标数"]))
                c[k + "一对一不足"] += int(gap)
                if gap:
                    examples.setdefault(group + k, {"四柱": p, "运": d, "分配": profile["最低容量分配示例"]})
    return {"统计": totals, "首个差例": examples, "限制": "仅作结构压力测试。顺逆运不等于已发生事件。"}


def run():
    return {"比照": _audit(), "旧模型": r47_compare.run(), "十干": r47_algebra.run(), "盘库": _panel(),
            "封存提交": "645653b0f61727e9eada2d7489abb45a2f7c43cd", "独立新增命例": 0}


if __name__ == "__main__":
    content = json.dumps(run(), ensure_ascii=False, indent=1) + "\n"
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_bytes(content.encode("utf8"))
    else:
        print(content)
