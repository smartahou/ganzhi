"""R56 比赛题面及封存。先将每场双方排序，只用出场数决定可比较的年份。"""
import csv
from collections import Counter
from datetime import date, datetime, time
import hashlib
import json
from pathlib import Path
import re
import sys

from yuanhai.engine import season_pair
from yuanhai.tools.r55_freeze import DOCS, read, write

MIRROR = "8175b463e2a8f6b482046acbe80e96cc82d44042"
AGES = (22,24,26,28,30)
YEARS = range(1991,2025)
OUT = DOCS / "r56_sealed.json"


def digest(obj):
    data = json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(",",":"))
    return hashlib.sha256(data.encode("utf8")).hexdigest()


def csvrows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)


def eligible(r):
    if r["tourney_level"] not in ("A","M","G","F"):
        return False
    stamp = r["tourney_date"]
    if not re.fullmatch(r"\d{8}",stamp) or not 3<=int(stamp[4:6])<=11:
        return False
    a, b = r["winner_id"],r["loser_id"]
    score = (r["score"] or "").strip()
    return (a.isdigit() and b.isdigit() and a!=b and
            re.fullmatch(r"[0-9()\[\] :.,/\-]+", score) is not None and
            re.search(r"\d+[-:]\d+",score) is not None)


def games(root, ordered=False, years=YEARS):
    seen = set()
    for year in years:
        for r in csvrows(root/("atp_matches_%d.csv" % year)):
            if not eligible(r):
                continue
            a,b = r["winner_id"],r["loser_id"]
            pair = tuple(sorted((a,b)))
            key = (r["tourney_id"],r["tourney_date"],r["round"],pair)
            if key in seen:
                continue
            seen.add(key)
            season = int(r["tourney_date"][:4])
            if season in years:
                yield (season,a,b) if ordered else (season,*pair)


def roster(root):
    by_id = {}
    for r in csvrows(root/"atp_players.csv"):
        try:
            d = datetime.strptime(r["dob"],"%Y%m%d").date()
        except (TypeError, ValueError):
            continue
        if d.strftime("%Y%m%d") != r["dob"]:
            continue
        key = r["player_id"]
        if key in by_id:
            raise ValueError("球员 ID 重复")
        by_id[key] = (d,r["name_first"]+" "+r["name_last"])
    return by_id


def questions(root, records=None, years_in_scope=YEARS, exclude=(), include_shifted_reach=False):
    players = roster(root)
    clocks = read("../kb/supplemental/timed_r56.json")
    selected = {r["atp_id"]:r for r in clocks}
    if len(clocks)!=len(selected):
        raise ValueError("时刻组有重复球员")
    for k,item in selected.items():
        if (item["rating"]!="AA" or players.get(k)!=(date.fromisoformat(item["date"]),item["name"])
                or not item["source"]):
            raise ValueError("出生资料对照错误")
    counts = Counter()
    for y,a,b in (games(root,years=years_in_scope) if records is None else records):
        counts[a,y] += 1
        counts[b,y] += 1
    stats = Counter()
    stats["收录完赛"] = sum(counts.values())//2
    stats["有比赛记录但缺有效生日人数"] = len({k for k,y in counts if k not in players})
    rows = []
    for pid in sorted(players):
        if pid in exclude:
            continue
        d,_ = players[pid]
        years = [d.year+n for n in AGES if d.year+n in years_in_scope and d.year+n+1 in years_in_scope]
        valid = [y for y in years if min(counts[pid,y],counts[pid,y+1])>=20]
        if pid in selected:
            r = selected[pid]
            method = "有时刻"
            panel = season_pair.timed(d,time.fromisoformat(r["time"]),r["offset"],years)
            stats["时刻组未达出场门槛"] += len(years)-len(valid)
        elif valid:
            method = "仅生日"
            panel = season_pair.undated_hours(d,valid,include_shifted_reach)
        else:
            continue
        for y in valid:
            if panel[y] is None:
                stats["仅生日组节令或交运不稳"] += 1
                continue
            age = y-d.year
            votes = dict(panel[y])
            fixed = votes.pop("全程同运", True)
            votes.update({"恒早": -1, "恒晚": 1, "年龄": 1 if age<26 else -1})
            rows.append({"id":pid,"组":method,"首年":y,"首岁":age,"全程同运":fixed,
                         "场次":[counts[pid,y],counts[pid,y+1]], "方向":votes})
    stats["时刻组登记人数"] = len(clocks)
    return rows,dict(stats)


def seal(root):
    rows,stats = questions(root)
    sizes = {}
    for group in ("有时刻","仅生日"):
        panel = [x for x in rows if x["组"]==group]
        sizes[group] = {"人数":len({r["id"] for r in panel}),"题数":len(panel),
                         "守原处早晚弃":[sum(r["方向"]["留"]==n for r in panel) for n in (-1,1,0)]}
    return {"镜像提交":MIRROR,"筛选":stats,"规模":sizes,"题面与判断摘要":digest(rows)},rows


if __name__=="__main__":
    result, _ = seal(Path(sys.argv[1]))
    write(Path(sys.argv[2]) if len(sys.argv)>2 else OUT,result)
    print(result)
