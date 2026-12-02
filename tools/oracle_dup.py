# -*- coding: utf-8 -*-
import json
d=json.load(open("research/oracle_cases/原典六爻案例库.json",encoding="utf-8"))
cs={c["id"]:c for c in d["cases"]}
for cid in ["ZX-017","ZX-018","ZX-011","ZX-027","ZX-019","ZX-026"]:
    c=cs[cid]
    print(cid,"| q=",c["q"],"| ben=",c["ben"],"->",c["bian"],"| month=",c["month"],"day=",c["day"],"| dong=",c["dong"])
