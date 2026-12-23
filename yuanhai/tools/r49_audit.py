"""R49 冻结后复查。模型不接触原文、作者或评注标签。"""
from collections import Counter
import json
from pathlib import Path
import sys

from yuanhai.engine import calendar, dayun, experimental_r48 as prior, experimental_r49 as model
from yuanhai.tools import r44_audit, r49_freeze as freeze
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/r49_results.json"
TARGETS = (model.GOOD, model.HARM)
KEY = "撤印后依赖"


def _score(dataset):
    """按各盘计一次，不能把某个方法的弃权从分母中剔除。"""
    totals, by_label = {}, {v: {} for v in TARGETS}
    for item in dataset:
        target = item["原文方向"]
        if target not in TARGETS:
            raise ValueError("需明确原局方向")
        for key, v in item["各读"].items():
            if v not in TARGETS + (model.UNKNOWN,):
                raise ValueError("未知读法")
            i = 2 if v == model.UNKNOWN else int(v != target)
            for counts in (totals, by_label[target]):
                counts.setdefault(key, [0, 0, 0])[i] += 1
    return {"例数": len(dataset), "分母": Counter(x["原文方向"] for x in dataset),
            "同向冲突弃权": totals, "按方向": by_label}


def _fixed():
    lines = (ROOT.parent / "research/原典库/渊海子平.txt").read_text("utf8").splitlines()
    corpus = r44_audit._read("data/corpus.json")
    ids = {p["text"]: p["id"] for c in corpus["chapters"] for p in c["paragraphs"]}
    anchors = {643: "忌土破印", 661: "官印两全", 663: "无财星相助", 665: "财能冲印",
               667: "庚申破印", 691: "壬癸逢申嫌火破", 693: "返凶为吉", 710: "生杀坏印",
               756: "壬水剋火印", 1022: "生杀坏印", 2515: "身旺印多", 2577: "身弱有印",
               4293: "先印後財", 4335: "印無比肩", 4373: "先財後印", 4375: "印綬比肩"}
    result, charts = {}, {}
    for i, phrase in anchors.items():
        text = lines[i-1]
        if phrase not in text or text not in ids:
            raise ValueError("检查固定本第%d行" % i)
        result["A%d" % i] = [ids[text], phrase]
        if "【" in text:
            charts["A%d" % i] = text.split("【")[1].split("】")[0].split("，")
    return result, charts


def _development(charts):
    pool = {**charts, "徐评": "己未 庚午 戊戌 壬子".split(), "三夏戊土": "辛未 甲午 戊寅 壬子".split(),
            "汪例": "辛酉 丙申 壬申 辛亥".split()}
    labels = {"A665": model.HARM, "徐评": model.GOOD, "汪例": model.GOOD, "A1022": model.HARM}
    times = {"A667": ("癸亥", "庚申"), "A756": ("辛卯", "壬辰"), "A710": ("乙巳", "癸亥")}
    base, later, records = [], [], []
    for name, p in pool.items():
        if not calendar_consistent(p):
            raise ValueError("检查开发例 " + name)
        q = prior.assess(p)
        stages = model.assess(p, *times.get(name, ()))["阶段"]
        if name in labels:
            base.append({"原文方向": labels[name], "各读": stages[0]["竞争读法"]})
        if name in times:
            later.append({"原文方向": model.HARM, "各读": stages[-1]["竞争读法"]})
        records.append({"来源": name, "四柱": p, "原局参照": labels.get(name),
                        "运年参照": model.HARM if name in times else None, "R48所选": q["主象"],
                        "R48状态": q["状态"], "阶段": stages})
    return {"盘": records, "原局已见": _score(base), "运年已见": _score(later),
            "限制": "A661、A663没有显财，原文另有目的。三夏戊土肯定壬水而未指明抑印，不纳入财印计分。"
                  "A667、A710、A756只评指定运年合看，不以原局输出代替。"}


def _twins():
    variants = []
    for year in calendar.JIAZI:
        p = [year, "庚午", "戊戌", "壬子"]
        if not calendar_consistent(p):
            continue
        s = model.assess(p)["阶段"][0]
        f = s["证据"]
        # 零时为子时中点，只是找可排历的见证日期，不能指认证人。
        date, hour, _ = next(r44_audit._births(p))
        variants.append({"年柱": year, "试判": s["试判"], "三支齐火": s["季节取象"]["火局齐"],
                         "食伤透且有本气": f["食伤透且有本气"], "其余显杀": f["其余显杀"],
                         "历日见证": [*date, hour], "对照偏正": s["竞争读法"]["月印偏正"]})
    return {"固定月日时": ["庚午", "戊戌", "壬子"], "可排年柱": variants,
            "限制": "年干和年支不能随意交叉。仅第一组书证与徐评两盘提供作者解释，其余是条件对照。"}


def _scan():
    panel = [x["四柱"] for x in r44_audit._read("docs/r24_results.json")["窗口"]]
    results = {"原局": Counter(), "入运": Counter(), "前后": Counter(), "梁氏条件检查": Counter()}
    for p in panel:
        base = model.assess(p)
        source = base["阶段"][0]["试判"]
        results["原局"][source] += 1
        context = base["梁氏条件对照"]
        for risk in context["条件冲突"]:
            results["梁氏条件检查"][risk["假设所取"]] += 1
        if context["冬乙调候"]:
            results["梁氏条件检查"]["冬乙" + context["冬乙调候"]["呈现"]] += 1
        for forward in (True, False):
            for d in dayun.dayun_sequence(p[1], forward, 12):
                r = model.assess(p, d)
                if r["阶段"][0] != base["阶段"][0]:
                    raise ValueError("运改写了原局")
                dest = r["阶段"][-1]["试判"]
                results["入运"][dest] += 1
                results["前后"][source + "→" + dest] += 1
    return results


def _challenge(frozen, refs, old):
    """先用编号和四柱核对，再计分。归属、原断与范围仅供事后分层。"""
    inputs = frozen["输入与输出"]
    if len(refs) != len(inputs):
        raise ValueError("条数与封存不符")
    rows, duplicates, invalid, seen = [], [], [], set()
    for item, ref in zip(inputs, refs):
        cid, p = item["编号"], tuple(item["四柱"])
        if cid != ref["id"] or p != tuple(ref["pillars"]) or p in seen:
            raise ValueError("次序、四柱或重复有误 " + cid)
        seen.add(p)
        if not item["干支自洽"] or not calendar_consistent(p):
            invalid.append(cid)
            continue
        if p in old:
            duplicates.append(cid)
            continue
        rows.append({"编号": cid, "书": ref["source"], "证据": ref["evidence"], "范围": ref["scope"],
                     "原文方向": ref["label"], "各读": item["各读"]})

    sources = {s: _score([r for r in rows if r["书"] == s]) for s in sorted({r["书"] for r in rows})}
    # 把每本书的两向等权，以暴露选样偏向。弃权不计同向，四个小组各自公布分母。
    strata = [(v["分母"][z], v["按方向"][z]) for v in sources.values() for z in TARGETS]
    balanced = {}
    if strata and all(n for n, _ in strata):
        for key in rows[0]["各读"]:
            balanced[key] = round(sum(c[key][0] / n for n, c in strata) / len(strata), 4)
    pairs = Counter()
    for r in rows:
        def verdict(key):
            value = r["各读"][key]
            return "弃" if value == model.UNKNOWN else "同" if value == r["原文方向"] else "冲"
        pairs["程序" + verdict(KEY) + "与AI" + verdict("AI整盘")] += 1
    return {"同盘另列": duplicates, "干支不合": invalid, "逐例": rows, "全组": _score(rows),
            "分书": sources, "两路并看": pairs,
            "揭晓后检查": {
                "只取明说": _score([r for r in rows if r["证据"] == "明说损印或坏印"]),
                "移除专论书香或仕路": _score([r for r in rows if r["范围"] == "原局作用"]),
                "按书内较多方向回填同向数": sum(max(v["分母"].values()) for v in sources.values()),
                "书与方向组合等权同向比例": balanced,
                "限制": "事后描述选例偏向与解释边界。各组极小，按书取多数已看答案，均非新增预测。"}}


def _legacy(development):
    from yuanhai.tools import r15j_audit
    change = {v: r15j_audit.predict_models({"outcome": v}, "偏印", False)[0]
              for v in ("欠福（无财）", "富贵")}
    old = r44_audit._read("kb/supplemental/print_polarity_r15j.json")["cases"]
    checks = []
    for x in development["盘"]:
        if not any(c["pillars"] == x["四柱"] for c in old):
            continue
        for key, stage in [("原局参照", 0), ("运年参照", -1)]:
            if x[key]:
                checks.append({"来源": x["来源"], "原文方向": x[key],
                               "各读": x["阶段"][stage]["竞争读法"]})
    return {"仅切换旧函数的结果字段": change, "原五例中同题": checks, "同题计分": _score(checks),
            "限制": "旧函数在偏印无财时读结果，另两盘按编号指定岁运财边。首例财印相助，"
                  "次例只论无财，均不考财实际损印。余三例同为坏印，不能辨别正反。"}


def _reread(frozen, rows):
    """揭晓后另开同盘争议。只改根援的定义，原方法及其成绩留在封存内。"""
    def relaxed(f):
        root = f["不经印的根援"] or bool(f["比劫次藏"])
        return model._read(dict(f, 不经印的根援=root))[0]

    def possible(f):
        # 不假定制过。只检查疏食伤、滋杀、损印三条解释所需的共同入口。
        return f["食伤透且有本气"] and f["财可生杀"] and f["财可克印"]

    p = "戊戌 甲子 丁未 庚戌".split()
    luck = dayun.dayun_sequence(p[1], True, 6)
    if not calendar_consistent(p) or luck != "乙丑 丙寅 丁卯 戊辰 己巳 庚午".split():
        raise ValueError("检查周丞相造及所列六运")
    stages = []
    for d in [None] + list(luck):
        old = prior.assess(p, d)
        now = model.assess(p, d)["阶段"][-1]
        f = now["证据"]
        stages.append({"大运": d, "R48": [old["主象"], old["状态"]], "R49": now["试判"],
                       "次藏也算根援": relaxed(f), "三条件齐备": possible(f), "证据": f})
    targets = {r["编号"]: r["原文方向"] for r in rows}
    shared, changes, scored = [], [], []
    for record in frozen["输入与输出"]:
        cid, f = record["编号"], record["结构"]
        if cid not in targets:
            continue
        if possible(f):
            shared.append(cid)
        original, alt = record["各读"][KEY], relaxed(f)
        if alt != original:
            changes.append([cid, targets[cid], original, alt])
        scored.append({"原文方向": targets[cid], "各读": {KEY: original, "次藏也算根援": alt}})
    return {"性质": "事后反例，不并入原局试读。正文及徐注同向，林注反向，三段均指同一盘。",
            "四柱": p, "所问": "时上庚财抑甲印是否有益",
            "文本": {"论偏官正文": model.GOOD, "论偏官取运徐注": model.GOOD,
                     "论偏官取运网页所标林注": model.HARM},
            "周例各阶段": stages, "三条件": ["食伤透且有本气", "财可生杀", "财可克印"],
            "十六盘同具三条件": shared, "次藏复算": _score(scored),
            "变化列": ["编号", "参照", "封存", "次藏也算根援"], "变化": changes,
            "限制": "林注选择甲并视庚为病，依其取舍映射方向。岁运只算条件变化，没有独立逐运实录。"}


def run():
    frozen = json.loads(freeze.OUTPUT.read_bytes())
    if frozen != freeze.run():
        raise ValueError("程序与揭晓前封存不符")
    refs = r44_audit._read("kb/supplemental/cross_book_r49.json")
    anchors, charts = _fixed()
    development = _development(charts)
    old = {tuple(r["四柱"]) for r in r44_audit._read("docs/r24_results.json")["窗口"]}
    old.update(tuple(r["四柱"]) for r in development["盘"])
    panel = _challenge(frozen, refs, old)
    return {"固定本": anchors, "原局试读": panel, "已见": development,
            "同盘异解": _reread(frozen, panel["逐例"]),
            "旧结论复查": _legacy(development), "同月日时": _twins(), "旧盘扫描": _scan()}


if __name__ == "__main__":
    data = run()
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    out.write_bytes((json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode("utf8"))
    print(data["原局试读"]["全组"]["同向冲突弃权"])
