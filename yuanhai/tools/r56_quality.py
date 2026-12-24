"""R56 揭晓后完赛口径敏感性检验。重算题面，不覆盖原封存或原计分。"""
from collections import Counter
from datetime import date
from pathlib import Path
import re
import sys

from yuanhai.tools import r56_field_audit as field, r56_seal as pre

OUT = pre.DOCS / "r56_quality.json"
SET = re.compile(r"(\d+)-(\d+)(?:\(\d+\))?")
BREAKER = re.compile(r"\[(\d+)-(\d+)\]")


def set_winner(token, deciding, short):
    """0 表示记载的胜方赢盘，1 表示负方赢盘。只判断盘分形态。"""
    breaker = BREAKER.fullmatch(token)
    match = breaker or SET.fullmatch(token)
    if not match:
        return None
    a, b = map(int, match.groups())
    hi, lo = max(a, b), min(a, b)
    if breaker:
        valid = deciding and hi == max(10, lo+2)
    elif short:
        valid = hi == 4 and lo <= 3 and ("(" not in token or lo == 3)
    else:
        tiebreak = (hi, lo) == (7, 6) or (deciding and (hi, lo) == (13, 12))
        regular = (hi == 6 and lo <= 4) or (hi, lo) == (7, 5)
        long_set = deciding and hi >= 8 and hi-lo == 2
        valid = tiebreak or ("(" not in token and (regular or long_set))
    return int(a < b) if valid else None


def suspect(stamp, best_of, score, event):
    try:
        date(int(stamp[:4]), int(stamp[4:6]), int(stamp[6:]))
    except ValueError:
        return "无效日期"
    if best_of not in ("3", "5"):
        return "无效赛制"
    needed = int(best_of)//2+1
    wins = [0, 0]
    for token in score.split():
        if max(wins) >= needed:
            return "已决胜仍有后续盘"
        side = set_winner(token, min(wins) == needed-1, event == "NextGen Finals")
        if side is None:
            return "盘分不合或未完盘"
        wins[side] += 1
    if wins[0] != needed or wins[1] >= needed:
        return "胜盘数或胜方不合"
    return None


def clean(root):
    # 仅审计原筛选纳入的场次。同键记录的胜方、赛制、比分或赛事名冲突则整键排除。
    first, conflicts = {}, set()
    repeated = Counter()
    if pre.YEARS != range(1991, 2025):
        raise ValueError("仅适用于 R56 原年份")
    for year in pre.YEARS:
        for r in pre.csvrows(root/("atp_matches_%d.csv" % year)):
            if not pre.eligible(r) or int(r["tourney_date"][:4]) not in pre.YEARS:
                continue
            a, b = r["winner_id"], r["loser_id"]
            key = (r["tourney_id"], r["tourney_date"], r["round"], tuple(sorted((a, b))))
            value = (a, b, r["best_of"], " ".join(r["score"].split()), r["tourney_name"])
            if key in first:
                repeated[key] += 1
                if first[key] != value:
                    conflicts.add(key)
            else:
                first[key] = value

    dropped, records = Counter(), []
    short_conflict = 0
    for key, (a, b, best_of, score, event) in first.items():
        stamp = key[1]
        reason = "重复键冲突" if key in conflicts else suspect(stamp, best_of, score, event)
        if reason:
            dropped[reason] += 1
            if event == "NextGen Finals" and best_of == "3":
                short_conflict += 1
        else:
            records.append((int(stamp[:4]), a, b))
    stats = {"原去重场次":len(first), "重复键":len(repeated), "重复多余行":sum(repeated.values()),
             "冲突键":len(conflicts), "无效日期":dropped["无效日期"], "无效赛制":dropped["无效赛制"],
             "剔除":sum(dropped.values()), "剔除首因":dict(dropped),
             "剔除中NextGen标三盘制":short_conflict, "保留":len(records)}
    return records, stats


def compact(detail):
    result = {k:detail[k] for k in ("人数", "原题", "胜率相等", "计分")}
    if result["计分"]:
        result["各法"] = {k:detail["各法"][k] for k in ("留", "年龄")}
        result["留减年龄"] = detail["留减对照"]["年龄"]
    return result


def run(root):
    records, stats = clean(root)
    original = pre.read("r56_field.json")
    manifest, prior = pre.seal(root)
    if (original["封存"] != manifest or manifest != pre.read("r56_sealed.json")
            or stats["原去重场次"] != manifest["筛选"]["收录完赛"]):
        raise ValueError("原题面与 R56 封存不符")
    old = field.score(prior, pre.games(root, ordered=True))
    rows, filters = pre.questions(root, records=((y, *sorted((a, b))) for y, a, b in records))
    scored = field.score(rows, records)
    result = {"来源":original["来源"], "镜像提交":pre.MIRROR,
              "用途":"揭晓后敏感性检查。按原门槛重建，仅比较守原处和年龄，保留原封存。",
              "口径":"原入选键按真实日期和记录的 best_of 核验。允许决胜长盘、13-12、方括号抢十及 NextGen 短盘。"
                   "同键冲突整键排除。异常只指记录不合检查条件，不能断言实际退赛。",
              "场次检查":stats, "重建筛选":filters, "计分":original["计分"]}
    for group in ("有时刻", "仅生日"):
        before = {(r["id"], r["首年"]):r for r in old if r["组"] == group}
        after = {(r["id"], r["首年"]):r for r in scored if r["组"] == group}
        baseline = field.summary(list(before.values()))
        if baseline != original[group]["全部"]:
            raise ValueError("原计分与 R56 不符")
        if any(k not in before or before[k]["方向"] != r["方向"] for k, r in after.items()):
            raise ValueError("剔除后出现新题或判断方向改变")
        result[group] = {"原口径":compact(baseline), "严格口径":compact(field.summary(list(after.values()))),
                         "跌出门槛":len(before)-len(after),
                         "保留题场次变化":sum(r["场次"] != before[k]["场次"] for k, r in after.items()),
                         "保留题实向变化":sum(r["实向"] != before[k]["实向"] for k, r in after.items())}
    return result


if __name__ == "__main__":
    path = Path(sys.argv[2]) if len(sys.argv)>2 else OUT
    if path.resolve() in (pre.OUT.resolve(), field.OUT.resolve()):
        raise ValueError("禁止覆盖原封存和计分")
    result = run(Path(sys.argv[1]))
    pre.write(path, result)
    print(result["场次检查"])
    for group in ("有时刻", "仅生日"):
        d = result[group]["严格口径"]
        print(group, d["人数"], d["计分"], {k:v["人均"] for k, v in d.get("各法", {}).items()})
