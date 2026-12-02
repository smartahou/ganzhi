# -*- coding: utf-8 -*-
import json
d=json.load(open("research/oracle_cases/原典六爻案例库.json",encoding="utf-8"))
cases={c["id"]:c for c in d["cases"]}
for cid in ["ZX-008","ZX-015","ZX-026","ZX-029","ZX-030"]:
    c=cases[cid]
    print("\n=====",cid,"=====")
    print("ben=",c["ben"]," bian=",c["bian"]," dong=",c["dong"]," shi/ying=",c["shi"],c["ying"])
    print("month=",c["month"]," day=",c["day"]," yongshen=",c["yongshen"])
    for row in c["liuyao"]: print("   ",row)
    print("原文断:",c.get("原文断","")[:160])
