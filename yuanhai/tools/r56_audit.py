"""R56 原评回放。参照对象限于题面中的事项，整段为单个比较单位。"""
from pathlib import Path
import sys

from yuanhai.tools import r56_freeze as freeze, r55_audit
from yuanhai.tools.r55_freeze import DOCS, read, write

OUT = DOCS / "r56_results.json"


def grade(frozen, keys):
    if [r["id"] for r in frozen]!=[k["id"] for k in keys]:
        raise ValueError("标签错位")
    rows = []
    for r,k in zip(frozen,keys):
        side = k["better"]
        if (side not in ("A","B") or type(k["reconstructed"]) is not bool
                or not all(k[x].strip() for x in ("source","basis","caveat"))):
            raise ValueError("原评信息不完整")
        verdicts = {name:"弃" if v=="弃" else "同" if v==side else "冲"
                    for name,v in r["各法"].items()}
        rows.append({"编号":r["id"],"事项":r["topic"],"早较优":side==r["运序"]["先段"],
                     "曾还原运段":k["reconstructed"],"裁定":verdicts})
    direct = [r for r in rows if not r["曾还原运段"]]
    return {"逐盘":rows, "全部":r55_audit.summary(rows), "逐柱点名":r55_audit.summary(direct),
            "按事项":{topic:r55_audit.summary([r for r in rows if r["事项"]==topic])
                      for topic in sorted(set(r["事项"] for r in rows))}}


def run():
    frozen = read("r56_frozen.json")
    if frozen!=freeze.run():
        raise ValueError("判断不符封存")
    return grade(frozen["记录"],read("../kb/supplemental/periods_r56.json"))


if __name__=="__main__":
    result = run()
    write(Path(sys.argv[1]) if len(sys.argv)>1 else OUT,result)
    for section in ("全部","逐柱点名"):
        print(section, {k:v["同冲弃"] for k,v in result[section].items()})
