"""甲日多杀与乙木得局的可满足性。python -B -m yuanhai.tools.r46_kin"""
import json
import re
from collections import Counter
from datetime import date
from itertools import product
from pathlib import Path

from yuanhai.engine import calendar, canggan, dayun, experimental_r44 as r44
from yuanhai.tools.r44_audit import _births

J = calendar.JIAZI
WOOD = frozenset("亥卯未")
STEMS = {g: g[0] + "".join(h["stem"] for h in canggan.hidden_of(g[1])) for g in J}


def _source():
    root = Path(__file__).resolve().parents[1]
    lines = (root.parent / "research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    corpus = json.loads((root / "data/corpus.json").read_text(encoding="utf8"))
    ids = {p["text"]: p["id"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
    refs = {}
    for i, phrase in ((586, "甲以庚为七杀"), (752, "则杀不能伤身"), (758, "运行辛亥，亥卯未合起阳刃"),
                      (896, "此必以岁运见何字"), (933, "甲见甲为兄，乙为弟妹"),
                      (943, "如见杀多，乙木得局，是杀合会乙木而伤甲"), (954, "乙木局，亥卯未")):
        line = lines[i-1]
        if phrase not in line or line not in ids:
            raise ValueError("需重审底本 A%d" % i)
        refs["A%d" % i] = [ids[line], phrase]
    p, q = [re.search("【(.*?)】", lines[i-1])[1].split("，") for i in (752, 758)]
    reverse = dayun.dayun_sequence(q[1], False, 12)
    if p[-1] != "ＸＸ" or p[2][0] != "甲" or WOOD - {g[1] for g in q} != {"亥"} or reverse[3] != "辛亥":
        raise ValueError("缺时或补局语境有变")
    return refs, tuple(p[:3])


def _charts():
    # 甲日起甲子时。年、月、日、时依次枚举，甲日只占六十日中的六日。
    for y, m, d, h in product(range(60), range(12), J[::10], J[:12]):
        yield J[y], J[(12*y+2+m) % 60], d, h


def _geng(p):
    """分别统计所有庚、含庚位置、透庚、乙及丙丁。一次只纳入一运。"""
    s = "".join(STEMS[g] for g in p)
    return (s.count("庚"), sum("庚" in STEMS[g] for g in p), sum(g[0] == "庚" for g in p),
            s.count("乙"), s.count("丙") + s.count("丁"))


def _date(p, name, step):
    birth, h, ctx = next(_births(list(p)))
    direction = dayun.worlds(p[0])[name]
    gender = "M" if direction["gender"] == "男" else "F"
    d = dayun.dayun_full(ctx, *birth, h, 0, gender, step)["steps"][-1]
    if d["ganzhi"] != dayun.dayun_sequence(p[1], direction["forward"], step)[-1]:
        raise ValueError("运序不合")
    row = {"四柱": list(p), "假设生日": date(*birth).isoformat(), "时": h,
           "性别假设": direction["gender"], "方向": name, "运步": step,
           "运柱": d["ganzhi"], "起岁": d["start_age"]}
    return row, ctx, d


def _scan():
    natal = {k: Counter() for k in ("亥卯未全", "寅卯辰全", "带卯且仅两支", "卯月")}
    mix = count = 0
    phase, examples = Counter(), {}
    for p in _charts():
        count += 1
        branches = {g[1] for g in p}
        missing = WOOD - branches
        full = not missing
        if full:
            s = "".join(STEMS[g] for g in p)
            mix += int(s.count("庚") + s.count("辛") >= 2)
        for k, ok in zip(natal, (full, set("寅卯辰") <= branches,
                                 len(missing) == 1 and "卯" in branches, p[1][1] == "卯")):
            if ok:
                n, cols, visible, _, _ = _geng(p)
                natal[k].update({"原局": 1, "无庚": int(n == 0), "一庚": int(n == 1),
                                 "至少两庚": int(n >= 2), "至少两柱有庚": int(cols >= 2),
                                 "有透庚": int(visible > 0), "至少两透庚": int(visible >= 2)})
        if len(missing) > 1:
            continue  # 每个运柱最多补一个缺支。
        for name, direction in dayun.worlds(p[0]).items():
            for i, d in enumerate(dayun.dayun_sequence(p[1], direction["forward"], 12), 1):
                if missing and d[1] not in missing:
                    continue
                n, cols, visible, yi, fire = _geng(p+(d,))
                phase["亥卯未全阶段"] += 1
                phase["至少两庚"] += int(n >= 2)
                phase["至少两柱有庚"] += int(cols >= 2)
                phase["跨柱且至少一透"] += int(cols >= 2 and visible > 0)
                phase["至少两透庚"] += int(visible >= 2)
                phase["庚多于乙"] += int(n > yi)
                phase["庚多于乙丙丁合计"] += int(n > yi+fire)
                phase["庚数上限"] = max(phase["庚数上限"], n)
                phase["补支且至少两庚"] += int(not full and n >= 2)
                for k, ok in (("补支跨柱见明庚", not full and cols >= 2 and visible),
                              ("原局三合全入运庚多于乙", full and n > yi)):
                    if ok and i == 1 and k not in examples:
                        row, _, _ = _date(p, name, i)
                        row.update({"庚": n, "乙": yi, "丙丁": fire})
                        examples[k] = row
    return {"甲日组合": count, "原局": natal, "亥卯未全且混计庚辛至少两枚": mix,
            "顺逆各十二运阶段": count*24, "原局加一运": phase, "首运见证": examples}


def _unknown(prefix):
    """补齐 A752 十二时，另把南方运操作化为巳午未。只寻找可行性反例。"""
    rows, single, annual = [], [], []
    for h in J[:12]:
        p = prefix+(h,)
        n, cols, visible, _, _ = _geng(p)
        missing = WOOD - {g[1] for g in p}
        rows.append({"时柱": h, "庚": n, "含庚柱": cols, "明庚": visible, "缺支": "".join(sorted(missing))})
        for name, direction in dayun.worlds(p[0]).items():
            for i, d in enumerate(dayun.dayun_sequence(p[1], direction["forward"], 12), 1):
                left = missing - {d[1]}
                if not left:
                    row, _, _ = _date(p, name, i)
                    row.update({"含庚柱": _geng(p+(d,))[1], "运支南方": d[1] in "巳午未"})
                    single.append(row)
                if d[1] not in "巳午未" or len(left) > 1 or visible < 2:
                    continue
                # 原局已有两透，只用岁运补木局。各方向首个可行生日即可见证。
                for birth, hour, ctx in _births(list(p)):
                    sex = "M" if direction["gender"] == "男" else "F"
                    step = dayun.dayun_full(ctx, *birth, hour, 0, sex, i)["steps"][-1]
                    match = next((x for x in r44.intersecting_years(ctx["jd_birth"], step)
                                  if not left - {x["流年"][1]}), None)
                    if match:
                        annual.append({"四柱": list(p), "假设生日": date(*birth).isoformat(), "时": hour,
                                       "性别假设": direction["gender"], "方向": name, "运步": i,
                                       "运柱": d, "流年": match["流年"], "年": match["公历年"],
                                       "相交天数": round(match["交集天数"], 3)})
                        break
    return {"逐时": rows, "一运补局": single, "原局两透庚又逢南方运且流年补齐见证": annual}


def run():
    refs, prefix = _source()
    scan, missing = _scan(), _unknown(prefix)
    # 只有先前各层确实无解，下一层有见证，才能断最小新增柱数。
    least = {}
    for k in ("至少两庚", "至少两柱有庚", "至少两透庚"):
        if scan["原局"]["亥卯未全"][k]:
            least[k] = 0
        elif scan["原局加一运"][k]:
            least[k] = 1
        elif k == "至少两透庚" and missing["原局两透庚又逢南方运且流年补齐见证"]:
            least[k] = 2
    return {"文本": refs, **scan, "A752缺时": missing, "甲日亥卯未全所需最少新增柱数": least,
            "边界": "A943 伤甲在兄弟姊妹语境，不能等同伤日主。A954 在妻妾段，借其界定乙木局只作强读。"
                  "A896 与 A758 允许检验岁运补局的可能，未证明 A943 必须如此。庚、乙、丙丁取全部干及藏干，"
                  "一乙合一庚、每丙丁各制一庚且均能接入只作极限对照。计数无从断定实际消杀。"
                  "A752 时柱不详，南方仅按运支，见证取850至1619年干支年可排生日、推算格里历北京时间时支中点。"}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
