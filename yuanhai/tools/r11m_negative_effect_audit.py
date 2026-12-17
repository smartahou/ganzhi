# -*- coding: utf-8 -*-
"""R11m: missing-hour structural sensitivity; not a reconstructed natal chart."""
import json
from pathlib import Path
from yuanhai.engine import paipan, shishen_profile, phase_effects, action_scope, combination_block, relations
from yuanhai.tools import r11e_autonomy_audit as autonomy
ROOT=Path(__file__).resolve().parents[1]

def run():
    raw=(ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf-8").splitlines()
    for line,anchor in ((752,"则杀不能伤身"),(704,"丙火不能生甲木之土财"),
                        (222,"纵多湿木不能生"),(687,"湿木不生无燄火"),
                        (547,"不可太甚，亦不可不及"),(1764,"明杀合去"),(1766,"暗杀合来")):
        assert anchor in raw[line-1]
    db={c["id"]:c for c in json.loads((ROOT/"kb/cases/cases.json").read_text(encoding="utf-8"))["cases"]}
    partial=db["C-YH-015"]["pillars"]
    assert partial==["庚申","己卯","甲寅",None]
    rows=[]
    # 甲日甲子起时，12 possible hour pillars (not observed dates).
    for i,b in enumerate(relations.ZHI):
        h=relations.GAN[i%10]+b
        c=paipan.build_chart_from_pillars(partial[:3]+[h])
        g=phase_effects.phase_graph(c,shishen_profile.build_profile(c))
        s=action_scope.inspect(c,g)
        ns={n["id"]:n for n in g["载体"]}
        r=next(x for x in combination_block.inspect(c,g,s) if ns[x["合对"][1]]["position"]=="年")
        k=r["攻身边"]
        rows.append({"假设时柱":h,"目标":ns[k[0]]["稳定标识"],
                     "无假设":combination_block.compare(c,g,s,r["合对"])["条件结论"],
                     "仅合成立":combination_block.compare(c,g,s,r["合对"],combination=True)["条件结论"],
                     "额外强读":combination_block.compare(c,g,s,r["合对"],combination=True,reading="P026完全阻断强读")["条件结论"],
                     "其他杀攻身边数":sum(e["关系"]=="杀攻身" and e["源"]!=k[0] for e in g["潜在关系"]),
                     "与年庚共享合对数":sum(k[0] in m["两载体"] for m in s["合的权限候选"])})
    a=autonomy.run(autonomy.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),))
    return {"缺时原例":partial,"假设完成":rows,
            "结构稳定":len(rows)==12 and len({tuple(r["目标"]) for r in rows})==1,
            "实际自主否定":0,"生产自主覆盖":a["总体"],
            "限制":"12种时柱不是12个命例；C015缺时不计完整样本。完全阻断依赖实际合成立与额外读法，不是由结构推出。湿木等原文为条件命题，无独立可验证湿木判据；不强行赋效。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
