"""补试。先 seal 存题面摘要，audit 重算封存后才读取早期比赛胜负。"""
from pathlib import Path
import sys

from yuanhai.tools import r56_seal as pre, r56_field_audit as field

YEARS = range(1968,1991)
OUT = pre.DOCS / "r56_early_sealed.json"
RESULT = pre.DOCS / "r56_early.json"


def seal(root):
    main, previous = pre.seal(root)
    if main!=pre.read("r56_sealed.json"):
        raise ValueError("原试验人选不符")
    exclude = {x["id"] for x in previous} | {
        x["atp_id"] for x in pre.read("../kb/supplemental/timed_r56.json")}
    rows,stats = pre.questions(root, years_in_scope=YEARS, exclude=exclude,
                               include_shifted_reach=True)
    if any(x["组"]!="仅生日" or x["id"] in exclude for x in rows):
        raise AssertionError("两组不得重人")
    sizes = {"人数":len({x["id"] for x in rows}),"题数":len(rows),
             "达早晚弃":[sum(x["方向"]["达"]==n for x in rows) for n in (-1,1,0)]}
    stats.pop("时刻组登记人数")
    return {"前段排除人数":len(exclude),"筛选":stats,"规模":sizes,
            "镜像提交":pre.MIRROR,"题面与判断摘要":pre.digest(rows)},rows


def report(panel):
    stats = field.summary(panel)
    rows = [r for r in panel if r["实向"]]
    if not rows:
        return stats
    targets = field.person_scores(rows,"达")
    stats["达减对照"] = {}
    for method in ("留",*field.CONTROLS,"错日达"):
        baseline = field.person_scores(rows,method)
        stats["达减对照"][method] = field.estimate(v-baseline[k] for k,v in targets.items())
    return stats


def run(root):
    manifest,rows = seal(root)
    if manifest!=pre.read(OUT.name):
        raise ValueError("补试题面或预测有变")
    data = field.score(rows,pre.games(root,ordered=True,years=YEARS))
    return {"来源":"Jeff Sackmann, tennis_atp, CC BY-NC-SA 4.0，衍生汇总同许可。详见 r56_protocol.md。",
            "封存":manifest, "全部":report(data),
            "1968–1979":report([r for r in data if r["首年"]<1980]),
            "1980–1990":report([r for r in data if r["首年"]>=1980])}


if __name__=="__main__":
    mode,root = sys.argv[1], Path(sys.argv[2])
    if mode=="seal":
        result,_ = seal(root)
        print(result)
        path = OUT
    elif mode=="audit":
        result = run(root)
        path = RESULT
        for k in ("全部","1968–1979","1980–1990"):
            print(k,result[k]["人数"],result[k]["计分"],
                  {m:v["人均"] for m,v in result[k].get("各法",{}).items()})
    else:
        raise ValueError("请选择 seal 或 audit")
    pre.write(Path(sys.argv[3]) if len(sys.argv)>3 else path,result)
