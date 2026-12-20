# -*- coding: utf-8 -*-
"""R15k: divergence list between C1a and C1b on the corpus:
C1b fears wealth in any 月印 chart; C1a only in 正印 month; 偏印+wealth charts
are the discriminating population (C1a=吉-side, C1b=惧). Descriptive list."""
import json
from collections import Counter
from yuanhai.engine import paipan, relations
from yuanhai.tools import r15f_audit as f15, r13b_audit as base, r15h_audit as h

def run():
    known=set(f15.ab.known())
    for path in (f15.ab.PATH,f15.ag.PATH):
        known|={tuple(y["pillars"]) for y in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]}
    known={tuple(p) for p in known if f15.calendar_consistent(p)}
    disk=[];cnt=Counter()
    for p in sorted(known):
        x=f15.predict(p)
        mp={m:x[m]["月支本气印偏正"] for m in ("H11","H13")}
        if mp["H11"]!=mp["H13"] or mp["H11"] not in ("正印","偏印"): continue
        c=paipan.build_chart_from_pillars(list(p))
        dm=relations.ELEM_OF_GAN[c["day_master"]["stem"]]
        w=h.strong_carriers(c, relations.KE[dm])
        cnt[mp["H11"]+":月印盘"]+=1
        if w:
            cnt[mp["H11"]+":财显盘"]+=1
            if mp["H11"]=="偏印":   # C1a 不忌/需财 vs C1b 惧财 — the only divergence
                disk.append({"四柱":list(p),"月印":mp["H11"],"财显":w,
                             "C1a":"不忌财/需财","C1b":"惧财"})
            else:
                cnt["正印财显同侧(俱忌)"]+=1
    return {"分歧盘":disk,"统计":dict(cnt),"判读":"C1a/C1b 分歧仅在 月印偏+财显 的盘（C1a 不忌/需财，C1b 惧财）；月印正+财显两侧同为忌财。",
            "限制":"无标签纯结构清单，供未来端点落位；全部已见开发。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R15K_AUDIT_SAVED "+str(out))
