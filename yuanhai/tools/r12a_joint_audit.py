# -*- coding: utf-8 -*-
"""R12a: audit the unified layer on frozen charts, with no labels as inputs."""
from collections import Counter
from pathlib import Path
import json
from yuanhai.engine import tuiyan
from yuanhai.tools import r11v_pattern_audit as prior
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT=Path(__file__).resolve().parents[1]
BASE=prior.BASE+(("R11v特格",prior.PATH),)
EXTRA="kb/supplemental/indirect_officer_r11x.json"

def run():
    seen=set()
    rows=[]
    duplicates=[]
    for group,path in BASE+(("R11x虚邀对照",EXTRA),):
        for c in json.loads((ROOT/path).read_text(encoding="utf-8"))["cases"]:
            p=c["pillars"]
            if not all(p):
                continue
            if tuple(p) in seen:
                if path==EXTRA:
                    duplicates.append(c["id"])
                continue
            seen.add(tuple(p))
            # Existing charts retain historical inclusion policy; audit the
            # additional fourteen for calendar structure separately.
            if path==EXTRA and not calendar_consistent(p):
                raise ValueError("invalid supplemental chart "+c["id"])
            s={v["step"]:v["finding"] for v in tuiyan.build_chain(p)["chain"]}
            g=s["取格候选"]["统一格局证据"]
            u=s["用神·去留"]["取用路线相容审计"]
            rows.append({"id":c["id"],"组":group,"格候选":len(g["逐格"]),
                         "有并列审查":any(r["并列审查"] for r in g["逐格"]),
                         "有改取":any(r["局部改取"] for r in g["逐格"]),
                         "有不可满足读法":any(r["不可满足的读法"] for r in g["逐格"]),
                         "月令跨读法唯一":g["月令证据"]["跨已列唯一"],
                         "路线数":len(u["路线索引"]),"配对数":u["路线对数"],
                         "三路线互斥":u["高阶冲突"]["最小三路线互斥数"],"互斥数":u["所检条件互斥对数"],"相容数":u["存在相容假设对数"],
                         "实际旺衰":s["旺衰·强弱分层"]["旺衰证据"]["综合旺衰"],
                         "实际取格":g["实际唯一格"],"实际用神":u["实际用神"],
                         "冲突样例":u["冲突样例"][:1]})
    def stats(rs):
        return {"盘数":len(rs),"有证据格":sum(r["格候选"]>0 for r in rs),
                "有并列审查":sum(r["有并列审查"] for r in rs),
                "有改取":sum(r["有改取"] for r in rs),
                "有不可满足读法":sum(r["有不可满足读法"] for r in rs),
                "月令跨读法唯一":sum(bool(r["月令跨读法唯一"]) for r in rs),
                "路线总数":sum(r["路线数"] for r in rs),
                "配对总数":sum(r["配对数"] for r in rs),
                "互斥对数":sum(r["互斥数"] for r in rs),
                "相容对数":sum(r["相容数"] for r in rs),
                "有互斥路线盘":sum(r["互斥数"]>0 for r in rs),
                "最小三路线互斥":sum(r["三路线互斥"] for r in rs),
                "有三路线互斥盘":sum(r["三路线互斥"]>0 for r in rs),
                "自主旺衰":sum(r["实际旺衰"]!="欠定" for r in rs),
                "自主取格":sum(r["实际取格"]!="欠定" for r in rs),
                "自主用神":sum(r["实际用神"]!="欠定" for r in rs)}
    base=[r for r in rows if r["组"]!="R11x虚邀对照"]
    extra=[r for r in rows if r["组"]=="R11x虚邀对照"]
    return {"既有基线":stats(base),"去重新增开发对照":stats(extra),
            "全体":stats(rows),"R11x重复ID":duplicates,"逐盘":rows,
            "限制":"冻结开发样本无标签输入；不以相容或互斥率表示命理效度，新增对照尚未校影印。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
