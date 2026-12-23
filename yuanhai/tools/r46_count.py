"""固定 A 数字校读。干名、支名、作用与格名分开，计数单位不互借。

python -B -m yuanhai.tools.r46_count
"""
import json
import re
from collections import Counter
from pathlib import Path

if __name__ == "__main__" and not __package__:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from yuanhai.engine import canggan, dayun, shishen

ROOT = Path(__file__).resolve().parents[1]
STEMS = (
    ("A401", "YH-007-P008", "见三乙为食神", "原局干名"),
    ("A612", "YH-009-P017", "见二戊为七杀", "原局干名"),
    ("A710", "YH-009-P068", "年月时透出三丁食己", "明言透出"),
    ("A758", "YH-010-P013", "冲起卯刃二辛", "含明示运年"),
)
BRANCHES = (("A456", "YH-007-P036", "见三申一酉为财"),
            ("A1022", "YH-012-P074", "其二子之水为财"))


def _read(path):
    return json.loads((ROOT / path).read_text(encoding="utf8"))


def _numbers(quote, alphabet):
    return {token: "一二三".index(n) + 1 for n, token in re.findall(
        r"([一二三])([" + alphabet + "])", quote)}


def _chart(text, quote):
    if quote not in text:
        raise ValueError("底本计数锚点变化：" + quote)
    pillars = re.search("【(.*?)】", text)[1].split("，")
    if len(pillars) != 4 or any(g not in dayun.JIAZI for g in pillars):
        raise ValueError("须有四个完整干支")
    return pillars


def counts(pillars, stems):
    """每个位置都是独立柱。只看原局时传四柱，岁运按顺序追加。"""
    visible = {i for i, gz in enumerate(pillars) if i != 2 and gz[0] in stems}
    hidden = [(i, h) for i, gz in enumerate(pillars) for h in canggan.hidden_of(gz[1])
              if h["stem"] in stems]
    main = [i for i, h in hidden if h["qi"] == "本气"]
    names = {pillars[i][0] for i in visible} | {h["stem"] for _, h in hidden}
    return {"只计明干": len(visible), "明干本气逐枚": len(visible) + len(main),
            "明干本气按柱": len(visible.union(main)), "透藏逐枚": len(visible) + len(hidden),
            "透藏按柱": len(visible.union(i for i, _ in hidden)), "同干归一": len(names)}


def _stem_rows(texts):
    rows = []
    for line, pid, quote, kind in STEMS:
        text = texts[pid]
        p = _chart(text, quote)
        if line == "A758":
            luck, year = re.search("运行(..)，.*?；(..)年，辛金", text).groups()
            p.extend((luck, year))
        (stem, number), = _numbers(quote, dayun.GAN).items()
        rows.append({"行": line, "段": pid, "引文": quote, "范围": kind, "柱": p,
                     "干": stem, "项目十神": shishen.ten_god(p[2][0], stem)["name"],
                     "明数": number, "实算": counts(p, stem)})
    return rows


def _branch_rows(texts):
    rows = []
    for line, pid, quote in BRANCHES:
        p = _chart(texts[pid], quote)
        wanted = _numbers(quote, dayun.ZHI)
        seen = Counter(g[1] for g in p)
        rows.append({"行": line, "段": pid, "引文": quote, "四柱": p, "明数": wanted,
                     "支按位置": {z: seen[z] for z in wanted},
                     "同支归一": {z: int(z in seen) for z in wanted}})
    return rows


def _unscored(texts):
    """无明确总数时仅输出模型分歧。补充本限已登记电子评注，不重复计入固定 A。"""
    rows = []

    def add(line, p, quote, gods, note):
        stems = [s for s in dayun.GAN if shishen.ten_god(p[2][0], s)["name"] in gods]
        rows.append({"例": line, "引文": quote, "所查干": "".join(stems), "实算": counts(p, stems),
                     "不计分原因": note})

    for line, pid, quote, gods, note in (
        ("A610", "YH-009-P016", "月令丙寅七杀，时又见丙子", ("偏官",), "点名月时重见，未说全局仅二杀"),
        ("A712", "YH-009-P069", "申中有庚七杀", ("偏官",), "点名藏杀，未给总数"),
        ("A663", "YH-009-P044", "无财星相助", ("正财", "偏财"), "无助不等于无藏财"),
        ("A1024", "YH-012-P075", "四柱财重", ("正财", "偏财"), "重未给阈值"),
    ):
        add(line, _chart(texts[pid], quote), quote, gods, note)
    for path, cid, gods, note in (
        ("kb/supplemental/quality_effect_challenge_r12d.json", "R12D-01",
         ("正财", "偏财"), "两辰藏乙，无财或指无生官之用"),
        ("kb/supplemental/endpoint_challenge_r13m.json", "R13M-02",
         ("偏官",), "重可指作用，未给数量"),
        ("holdout/r9j_candidates.json", "X-YH-001",
         ("正财", "偏财"), "多未给阈值，年干另有校读"),
    ):
        case, = (c for c in _read(path)["cases"] if c["id"] == cid)
        add(cid, case["pillars"], case["anchor"], gods, note)
    return rows


def _panel():
    cases = _read("kb/supplemental/killer_pattern_panel_r13n.json")["cases"]
    rows = []
    for c in cases:
        if c["scope"] == "时上一位贵格":
            p = c["pillars"]
            killer, = [s for s in dayun.GAN if shishen.ten_god(p[2][0], s)["name"] == "偏官"]
            rows.append({"例": c["id"], "四柱": p, "引文锚": c["anchor"], "实算": counts(p, killer)})
    return {"只一杀的模型入选数": {m: sum(r["实算"][m] == 1 for r in rows) for m in rows[0]["实算"]},
            "逐例": rows, "限制": "评注专篇列例不等于每例都明断一杀或已成格，不作正例评分。"}


def run():
    texts = {p["id"]: p["text"] for c in _read("data/corpus.json")["chapters"] for p in c["paragraphs"]}
    stems, branches = _stem_rows(texts), _branch_rows(texts)
    def scores(rows):
        return {m: sum(r["实算"][m] == r["明数"] for r in rows) for m in rows[0]["实算"]}
    return {
        "干名": stems, "原局干名两例吻合": scores([r for r in stems if r["范围"] == "原局干名"]),
        "扩至四例吻合": scores(stems), "支名": branches,
        "支名两例吻合": {m: sum(r[m] == r["明数"] for r in branches) for m in ("支按位置", "同支归一")},
        "未计分": _unscored(texts), "一位专篇未计分": _panel(),
        "泛论未计分": {key: texts[pid] for key, pid in (
            ("A509", "YH-008-P011"), ("A602", "YH-009-P012"), ("A615", "YH-009-P019"),
            ("A1078", "YH-014-P018"), ("A3449", "YH-033-P340"))},
        "限制": "明数仅约束该句所数的干名或支名。A710限定透干，A758跨运年，A456两支数合为一例。"
              "本气次序依项目表。A612排除把透藏逐枚之和或全部所占柱数直接读作二戊。"
              "只计明干与明干本气按柱同解。A615及A712仍承认暗藏，不能从干名数推出作用、格局或一位通则。",
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
