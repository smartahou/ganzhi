"""R48 隔离读盘。只用两路 AI 试读生成匿名类比材料。原文标签仅用于评分。"""
import json
from itertools import combinations
from fractions import Fraction
from functools import lru_cache
from collections import Counter
from pathlib import Path
import sys

from yuanhai.engine import experimental_r48 as model, experimental_r45 as prior
from yuanhai.tools import r44_audit, r48_read

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "kb/supplemental/r48_analogies.json"
OUT = ROOT / "docs/r48_results.json"
DIMS = ("主角", "身", "状态", "运年")
UNKNOWN = "欠定"


def _save(path, data):
    path.write_bytes((json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode("utf8"))


def _blind(extended=False):
    files = ("inputs", "xiang", "function") + (("purpose",) if extended else ())
    groups = [r44_audit._read("docs/r48_" + k + ".json") for k in files]
    for rows in groups:
        if [r["序"] for r in rows] != list(range(1, 24)):
            raise ValueError("检查输入和试读顺序")
    for source, *reads in zip(*groups):
        if source != r48_read.packet(source["四柱"], source["运年"], source["序"]):
            raise ValueError("十神输入变化")
        for x in reads:
            r48_read.validate(source, x)
        yield (source, *reads)


def signature(o):
    """只留关系的形状，舍弃四柱、干支名称、序号和原断。相同形状整体排除。"""
    traits = {role + flag for role, flags in o["各象"].items() for flag in flags if flag != "仅藏"}
    for role, positions in o["位置"].items():
        roots = {x[0] for x in positions if "本气" in x}
        if any(x[0] in roots and "透干" in x for x in positions):
            traits.add(role + "同柱透本")
        if "日" in roots:
            traits.add(role + "日坐")
    if o["冲"]:
        traits.add("有冲")
    return sorted(traits)


@lru_cache(maxsize=1)
def _memory():
    path = BANK
    return json.loads(path.read_bytes())


def analogy(o, bank=None):
    """离线 AI 读盘压缩成的象例。最近邻必须有可迁移的主角，分歧保留。"""
    target = set(signature(o))
    best, matches, excluded = Fraction(0), [], 0
    for item in (_memory() if bank is None else bank):
        traits = set(item["形"])
        if traits == target:
            excluded += 1
            continue
        common = target & traits
        if not common:
            continue
        similarity = Fraction(len(common), len(target | traits))
        if similarity < best:
            continue
        if similarity > best:
            matches = []
            best = similarity
        matches.append({"共性": sorted(common), "本局独有": sorted(target - traits),
                        "彼局独有": sorted(traits - target), "试读主角": list(item["重心"])})
    role = model._same(x for m in matches for x in m["试读主角"])
    if not o["位置"].get(role):
        role = "欠定"
    return {"主角": role, "相似度": [best.numerator, best.denominator], "已排同形": excluded,
            "近邻": matches, "限制": "相似度只度量两盘共有的结构特征。类比不能证明相同取用。"}


def compile_bank():
    # 不加载原文或标签。只保留不含干支与顺序的抽象特征和两路主角，不保存成败或岁运。
    rows = [{"形": signature(model.observe(s["四柱"])), "重心": sorted({a["主角"], b["主角"]})}
            for s, a, b in _blind()]
    return sorted(rows, key=lambda x: (x["形"], x["重心"]))


def _gold():
    lines = (ROOT.parent / "research/原典库/渊海子平.txt").read_text("utf8").splitlines()
    panel = {}
    for ref in r44_audit._read("kb/supplemental/global_readings_r48.json"):
        line = lines[ref["行"] - 1]
        p = tuple(line.split("【", 1)[1].split("】", 1)[0].split("，"))
        if p in panel or ref["原句"] not in line or not ref["原句"]:
            raise ValueError("锚点或同盘重复")
        panel[p] = ref
    return panel


def _grade(v, target):
    if v == UNKNOWN:
        return "弃权"
    return "同向" if (v in target if isinstance(target, list) else v == target) else "冲突"


def _check(prediction, ref):
    results = {}
    for k in DIMS:
        if not ref[k] or k not in prediction:
            continue
        if k == "运年":
            for i, (_, _, v) in enumerate(ref[k]):
                if v is not None:
                    results["运年%d" % (i + 1)] = _grade(prediction[k][i], v)
        else:
            results[k] = _grade(prediction[k], ref[k])
    return results


def _only(values):
    return model._same(values)


def _machine(source):
    p = source["四柱"]
    r = model.assess(p)
    guessed = analogy(r["原局"])["主角"]
    verdict = {k: r[k] for k in DIMS[:3]}
    verdict["运年"] = [model.assess(p, d, y)["阶段"][-1]["相对原局"] for d, y in source["运年"]]
    counts = {k: n for k, n in r["原局"]["显处数"].items() if k != "刃"}
    month = _only(k for k, v in r["原局"]["各象"].items() if k != "刃" and "当令" in v)
    most = _only(k for k, n in counts.items() if n == max(counts.values()))
    return {"结构": verdict, "异盘类比": {"主角": guessed},
            "两法同指": {"主角": _only((r["主角"], guessed))}, "月令本气": {"主角": month}, "显处最多": {"主角": most},
            "旧G17": {"身": _only(prior._strength(tuple(p)))},
            "固定财": {"主角": "财"}, "固定旺": {"身": "旺"},
            "固定成立": {"状态": "成立"}, "固定损": {"运年": ["损"] * len(source["运年"])}}


def _pairs(rows):
    """事后诊断，放宽为两个对象。同时穷举固定两项的事后上界。"""
    eligible = [r for r in rows if r["原文标注"]["主角"]]
    def count(selections):
        stats = Counter()
        swapped = []
        for r, picks in zip(eligible, selections):
            roles = set(r["原文标注"]["主角"])
            stats["任一"] += int(bool(roles.intersection(picks)))
            stats["找全"] += int(roles.issubset(picks))
            if picks[0] not in roles and picks[1] in roles:
                swapped.append(r["固定本行"])
        return {"召回": stats, "仅关联命中": swapped}
    fixed = {"和".join(pair): count([pair] * len(eligible))["召回"]
             for pair in combinations(sorted(set(model.FAMILY.values()) | {"刃", "冲刑"}), 2)}
    stats = {}
    for name in ("物象", "功能", "目标"):
        stats[name] = count([(r["推演"][name]["主角"], r["推演"][name]["关联"]) for r in eligible])
    return {"试读": stats, "固定两项事后上界": {k: max(s[k] for s in fixed.values()) for k in ("任一", "找全")},
            "可判": len(eligible), "说明": "只检验提到对象的能力，不为余列对象扣分，不判方向、取用及成败。"}


def _context(rows):
    """事后检验例证选择与小标题的关系。严禁用章节名作四柱预测输入。"""
    titles = {"论征太岁": None, "论伤官": "食伤", "论食神": "食伤", "论正财": "财",
              "论七杀": "杀", "论印綬": "印", "论倒食": None,
              "论阳刃": "刃", "论日刃": "刃", "论小儿": None}
    lines = (ROOT.parent / "research/原典库/渊海子平.txt").read_text("utf8").splitlines()
    markers = {i: t for i, t in enumerate(lines, 1) if t in titles}
    checks, failed = {}, []
    for r in sorted(rows, key=lambda v: v["固定本行"]):
        line = r["固定本行"]
        start = max(i for i in markers if i < line)
        title = markers[start]
        focus = titles[title]
        roles = r["原文标注"]["主角"]
        check = _grade(focus, roles) if focus and roles else "不计"
        checks["A%d" % line] = [start, title, focus, check]
        if r["核对"]["物象"].get("主角") == r["核对"]["功能"].get("主角") == "冲突":
            failed.append([line, check])
    return {"逐例": checks, "统计": Counter(x[-1] for x in checks.values()), "两路共同错时": failed,
            "边界": "仅解释教材在举什么例，不计入模型。倒食包含印和食的冲突，不压成一个角色。"}


def _compare():
    refs = _gold()
    rows, scores, consistent, subsets = [], {}, Counter(), {}
    for s, a, b, third in _blind(extended=True):
        ref = refs.pop(tuple(s["四柱"]))
        if s["运年"] != [v[:2] for v in ref["运年"]]:
            raise ValueError("阶段错位")
        predictions = {name: {k: item[k] for k in DIMS + ("关联",)}
                       for name, item in (("物象", a), ("功能", b), ("目标", third))}
        predictions.update(_machine(s))
        score = {}
        for k, values in predictions.items():
            checks = score[k] = _check(values, ref)
            table = scores.setdefault(k, {})
            for question, result in checks.items():
                dim = "运年" if question.startswith("运年") else question
                table.setdefault(dim, Counter())[result] += 1
            if k not in ("物象", "功能", "目标", "结构"):
                continue
            bucket = subsets.setdefault(k, {"有冲突": [], "部分同向或弃权": [], "所检项全同向": [], "不足两项": []})
            category = ("不足两项" if len(checks) < 2 else "有冲突" if "冲突" in checks.values()
                        else "部分同向或弃权" if "弃权" in checks.values() else "所检项全同向")
            bucket[category].append(ref["行"])
        for k in DIMS[:3]:
            consistent[k] += int(a[k] == b[k])
            if ref[k] and a[k] == b[k] and score["物象"][k] == "冲突":
                consistent[k + "共同错"] += 1
        consistent["运年"] += sum(x == y for x, y in zip(a["运年"], b["运年"]))
        rows.append({"序": s["序"], "固定本行": ref["行"], "四柱": s["四柱"], "原文标注": ref,
                     "推演": predictions, "核对": score})
    if refs:
        raise ValueError("未用完明示例")
    return {"逐例": rows, "分项": scores, "前两路AI相同": consistent, "多项同盘": subsets,
            "两项召回": _pairs(rows), "事后小标题": _context(rows),
            "边界": "原局主角并重时命中其一就算同向，未评价是否找全。每个运年单计，同盘相关。"
                  "多项同盘只汇总有至少两项的盘。所有计分均不代表判词全文复现或真实人生预测。"}


def _panel():
    charts = [x["四柱"] for x in r44_audit._read("docs/r24_results.json")["窗口"]]
    old = set(_gold())
    if len(set(map(tuple, charts))) != len(charts):
        raise ValueError("盘库重复")
    tally = Counter()
    for p in charts:
        result = model.assess(p)
        tally["总盘"] += 1
        tally["与23盘重合"] += int(tuple(p) in old)
        for k in ("身", "主象", "主角", "所依", "状态"):
            tally[k] += int(result[k] != UNKNOWN)
        tally["类比有主角"] += int(analogy(result["原局"])["主角"] != UNKNOWN)
        tally["主象与所依及状态均有判断"] += int(all(result[k] != UNKNOWN for k in ("主象", "所依", "状态")))
        tally["遮去一项即改变首选"] += int(bool(result["遮去证据后首选改变"]))
        tally["同源同终点有两条路径"] += int(bool(result["同一作用的两种解释"]))
        tally["两条路径中间显见"] += int(any(x["中间层"] == "显见" for x in result["同一作用的两种解释"]))
    return tally


def run():
    if compile_bank() != json.loads(BANK.read_bytes()):
        raise ValueError("类比库与试读不一致")
    return {"原典对照": _compare(), "旧盘输出非准确率": _panel(), "独立新增命例": 0,
            "说明": "AI读盘未提供原文与标签，输入含所问运年，可能暴露关注点。原盘均为开发语料。"
                  "结构版本建模者接触过材料。类比检索排除同形。不得将已见盘当独立验证。"}


if __name__ == "__main__":
    if sys.argv[1:] == ["--compile"]:
        _save(BANK, compile_bank())
    else:
        _save(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT, run())
