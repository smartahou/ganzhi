"""R56 回顾性赛果检验。先核对无序题面，再读双方胜负。仅导出汇总。"""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import sys

from yuanhai.tools import r56_seal as pre

OUT = pre.DOCS / "r56_field.json"
CONTROLS = ("恒早","恒晚","年龄","错日")


def direction(wins, totals):
    if (len(wins)!=2 or len(totals)!=2 or any(type(x) is not int for x in wins+totals)
            or any(n<=0 or not 0<=w<=n for w,n in zip(wins,totals))):
        raise ValueError("需要两组有效的胜场和完赛数")
    diff = wins[1]*totals[0] - wins[0]*totals[1]
    return (diff>0) - (diff<0)


def score(rows, records):
    wins, totals = Counter(), Counter()
    for year, winner, loser in records:
        wins[winner,year] += 1
        totals[winner,year] += 1
        totals[loser,year] += 1
    out = []
    for r in rows:
        keys = [(r["id"],r["首年"]+i) for i in range(2)]
        if [totals[k] for k in keys]!=r["场次"]:
            raise ValueError("出场数与封存不符")
        counts = [wins[k] for k in keys]
        out.append({**r, "胜场":counts, "实向":direction(counts,r["场次"])})
    return out


def counts(values):
    return [values.count(i) for i in (1,-1,0)]


def person_scores(rows, method):
    people = defaultdict(list)
    for r in rows:
        people[r["id"]].append(r["实向"]*r["方向"][method])
    return {k:mean(v) for k,v in people.items()}


def estimate(values):
    xs = list(values)
    if not xs:
        return None
    n = len(xs)
    total = sum(xs)
    limits = ([round((total-edge)/(n-1),4) for edge in (max(xs),min(xs))]
              if n>1 else None)
    return {"人均":round(mean(xs),4), "删一人范围":limits}


def summary(panel):
    rows = [r for r in panel if r["实向"]]
    out = {"原题":len(panel),"胜率相等":len(panel)-len(rows),"计分":len(rows),
           "人数":len({r["id"] for r in rows}),"早优":sum(r["实向"]<0 for r in rows),
           "晚优":sum(r["实向"]>0 for r in rows)}
    if not rows:
        return out
    scores, methods = {}, {}
    for k in rows[0]["方向"]:
        scores[k] = person_scores(rows,k)
        all_grades = [r["实向"]*r["方向"][k] for r in rows]
        by_side = [counts([v for r,v in zip(rows,all_grades) if r["实向"]==side])
                   for side in (-1,1)]
        methods[k] = {"同反弃":counts(all_grades), "有判断":len(rows)-all_grades.count(0),
                      "早优":by_side[0],"晚优":by_side[1], **estimate(scores[k].values())}
    out["各法"] = methods
    out["留减对照"] = {k:estimate(v-scores[k][pid] for pid,v in scores["留"].items())
                      for k in CONTROLS}
    return out


def run(root):
    manifest,rows = pre.seal(root)
    if manifest!=pre.read("r56_sealed.json"):
        raise ValueError("题面或程序判断偏离原始封存，不能揭晓")
    scored = score(rows,pre.games(root,ordered=True))
    result = {"来源":"Jeff Sackmann, tennis_atp, CC BY-NC-SA 4.0，衍生汇总同许可。详见 r56_protocol.md。",
              "封存":manifest,
              "计分":"同向 +1，反向 −1，弃权 0。真平剔除。先人内平均，再人间等权。分期按首年。"}
    for group in ("有时刻","仅生日"):
        panel = [r for r in scored if r["组"]==group]
        parts = {"全部":panel,"1991–2007":[r for r in panel if r["首年"]<2008],
                 "2008–2024":[r for r in panel if r["首年"]>=2008]}
        if group=="有时刻":
            parts["全程同运"] = [r for r in panel if r["全程同运"]]
            parts["剔除时刻异说"] = [r for r in panel if r["id"]!="104745"]
        result[group] = {k:summary(v) for k,v in parts.items()}
    return result


if __name__=="__main__":
    result = run(Path(sys.argv[1]))
    pre.write(Path(sys.argv[2]) if len(sys.argv)>2 else OUT,result)
    for group in ("有时刻","仅生日"):
        for section,detail in result[group].items():
            print(group,section,detail["人数"],detail["计分"],
                  {k:(v["同反弃"],v["人均"]) for k,v in detail.get("各法",{}).items()})
