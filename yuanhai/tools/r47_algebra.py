"""R47 官杀的五合与五行克。仅检验干支结构，不从合克直接推去留。

python -B -m yuanhai.tools.r47_algebra
"""
import json
import re
from pathlib import Path

if __name__ == "__main__" and not __package__:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from yuanhai.engine import canggan, dayun, relations, shishen, shishen_profile

GAN = dayun.GAN
J = dayun.JIAZI
HE = {x: y for x in GAN for y in GAN if frozenset((x, y)) in shishen_profile.WUHE}
LABELS = ("皆无", "仅合官", "仅合杀", "两者")


def algebra(dm):
    """先独立由十神表、五合及五行克求解，再核对模十公式。"""
    roles = {x: shishen.ten_god(dm, x)["name"] for x in GAN}
    stem = {role: x for x, role in roles.items()}
    officer, killer = stem["正官"], stem["偏官"]
    food, hurt = stem["食神"], stem["伤官"]
    yang = dm in shishen.YANG
    elem = relations.ELEM_OF_GAN

    def control(target):
        return [x for x in GAN if relations.KE[elem[x]] == elem[target]]

    def shift(n):
        return GAN[(GAN.index(dm) + n) % 10]

    if (killer, officer, food, hurt, HE[dm]) != (
            shift(6), shift(7 if yang else 5), shift(2), shift(3 if yang else 1), shift(5)):
        raise ValueError("十神或五合与模十恒等式不符")
    co, ck = control(officer), control(killer)
    return {"阴阳": "阳" if yang else "阴", "正官": officer, "七杀": killer,
            "食神": food, "伤官": hurt, "食神合": HE[food], "食神合干十神": roles[HE[food]],
            "合官干": HE[officer], "合官干十神": roles[HE[officer]],
            "合杀干": HE[killer], "合杀干十神": roles[HE[killer]],
            "日主合官": dm == HE[officer], "克官干": co, "克杀干": ck,
            "合官亦克官": HE[officer] in co, "合杀亦克杀": HE[killer] in ck,
            "合杀干与食神同字": HE[killer] == food}


def _label(combine_officer, combine_killer):
    return LABELS[int(combine_officer) + 2 * int(combine_killer)]


def _blank():
    return {"组合": 0, "官杀明混": 0, "杀合杀干食神同透": 0, "三者同透且明混": 0,
            "第三干合": dict.fromkeys(LABELS, 0), "若误并日主": dict.fromkeys(LABELS, 0),
            "第三干五行克": dict.fromkeys(("皆无", "仅克官", "仅克杀", "两者"), 0),
            "第三干重见官杀": 0, "第三干可合亦克": 0}


def _enumerate(table):
    """逐柱枚举。年月、日时各 60×12 种；重复干保留各自所在位置。"""
    total, groups, examples = _blank(), {"阳": _blank(), "阴": _blank()}, {}
    for di, day in enumerate(J):
        dm = day[0]
        t = table[dm]
        officer, killer = t["正官"], t["七杀"]
        mo, mk = t["合官干"], t["合杀干"]
        group = groups[t["阴阳"]]
        for yi, year in enumerate(J):
            for mi in range(12):
                month = J[(12 * yi + 2 + mi) % 60]
                for hi in range(12):
                    hour = J[(12 * di + hi) % 60]
                    group["组合"] += 1
                    other = year[0] + month[0] + hour[0]
                    if killer not in other:
                        continue
                    both_roles = mk in other and t["食神"] in other
                    if both_roles:
                        group["杀合杀干食神同透"] += 1
                        examples.setdefault("三者同透" + t["阴阳"], [year, month, day, hour])
                    if officer not in other:
                        continue
                    group["官杀明混"] += 1
                    group["三者同透且明混"] += int(both_roles)
                    # 只取走各一枚，绝不能按字值剔除与日主同字的另一枚比肩。
                    third = other.replace(officer, "", 1).replace(killer, "", 1)
                    key = _label(third == mo, third == mk)
                    wrong = _label(mo in (third, dm), mk in (third, dm))
                    ko, kk = third in t["克官干"], third in t["克杀干"]
                    group["第三干合"][key] += 1
                    group["若误并日主"][wrong] += 1
                    group["第三干五行克"][_label(ko, kk).replace("合", "克")] += 1
                    group["第三干重见官杀"] += int(third in (officer, killer))
                    group["第三干可合亦克"] += int(third in (mo, mk) and (ko or kk))
                    examples.setdefault(t["阴阳"] + key, [year, month, day, hour])
    for k, v in total.items():
        if isinstance(v, dict):
            total[k] = {label: sum(g[k][label] for g in groups.values()) for label in v}
        else:
            total[k] = sum(g[k] for g in groups.values())
    total["第三干可单指合对象"] = sum(total["第三干合"][k] for k in ("仅合官", "仅合杀"))
    return {"全体": total, **groups, "合成见证": examples}


def _anchors(table):
    root = Path(__file__).resolve().parents[1]
    data = json.loads((root / "data/corpus.json").read_text(encoding="utf8"))
    texts = {p["id"]: p["text"] for c in data["chapters"] for p in c["paragraphs"]}
    rows = {}

    def add(line, pid, quote, test, limit):
        if quote not in texts[pid]:
            raise ValueError("须重读底本 " + line)
        rows[line] = {"段": pid, "引文": quote, "结构核对": test, "限制": limit}

    def chart(pid):
        return re.search("【(.*?)】", texts[pid])[1].split("，")

    jia, yi, ren = (table[d] for d in "甲乙壬")
    p608 = chart("YH-009-P015")
    p612 = chart("YH-009-P017")
    p752 = chart("YH-010-P010")
    add("A586", "YH-009-P004", "甲以庚为七杀，喜丙丁制之；乙合之",
        jia["七杀"] == "庚" and set(jia["克杀干"]) == set("丙丁") and jia["合杀干"] == "乙",
        "甲日明示制与合两路，不据此断实际忘杀。")
    add("A608", "YH-009-P015", "喜得丙子合辛丑之杀",
        p608[2][0] == "乙" and p608[0][0] == yi["七杀"] == "辛" and
        p608[3][0] == yi["合杀干"] == "丙" and yi["合杀亦克杀"],
        "乙日丙辛合亦有火克金，原句点合，不判两力可相加。")
    add("A612", "YH-009-P017", "戊与癸合",
        p612[2] == "壬子" and p612[1][0] == p612[3][0] == ren["七杀"] == "戊" and
        any(x["stem"] == ren["合杀干"] == "癸" for x in canggan.hidden_of(p612[2][1])),
        "壬子日可取子中癸，未指明两戊各自去留。")
    add("A752", "YH-010-P010", "却藉卯中乙木以配合",
        p752[2][0] == "甲" and p752[0][0] == jia["七杀"] and p752[1][1] == "卯" and
        any(x["stem"] == jia["合杀干"] == "乙" for x in canggan.hidden_of(p752[1][1])),
        "明确藏干个案，缺时，不并入明干穷举评分。")
    add("A3015", "YH-033-P123", "阳日食神得地，无冲损则暗合官星",
        all(t["食神合"] == t["正官"] for t in table.values() if t["阴阳"] == "阳"),
        "只验五阳日的合干身份，未判得地、冲损或暗合发生。")
    add("A3017", "YH-033-P124", "阴日食神无破亏，虽契合则自亲印綬",
        all(t["食神合干十神"] == "正印" for t in table.values() if t["阴阳"] == "阴"),
        "只验五阴日食神合干为正印。")
    add("A3029", "YH-033-P130", "喜合杀并食神为贵",
        {"同一干兼食神及合杀的日干数": sum(t["合杀干与食神同字"] for t in table.values())},
        "并可指两项并举。若要求杀、合杀干与食神同时明透，明混后无足够位置；原文未要求全透，贵不评分。")
    return rows


def run():
    table = {d: algebra(d) for d in GAN}
    return {"十干": table, "明干穷举": _enumerate(table), "原文": _anchors(table),
            "推导": "甲起0，模10五合加5。七杀为日干加6，合杀干即加1，阳为劫财，阴为伤官。"
                  "正官阳加7阴加5，合官干阳加2为食神，阴加0为日主同字。食神为日干加2，其合干阳为正官阴为正印。",
            "限制": "仅计年、月、时三干中正官七杀各至少一枚。阴日合官另有日主自身，第三干须独立取位。"
                  "食伤五行皆可克官杀，不能仅凭五行克区别去留。单指合对象不保证合成、去之或另一方留用。"
                  "未计藏干、岁运、合化与强弱。遁法组合不代表历史频率。"}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
