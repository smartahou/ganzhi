# -*- coding: utf-8 -*-
import json,hashlib
for p in ["research/oracle_cases/原典六爻案例库_v2_20260616.json","research/oracle_cases/原典六爻案例库_留出输入_v2_20260616.json","research/oracle_cases/订正日志_v2_20260616.json"]:
    d=json.load(open(p,encoding="utf-8"))
    print("OK",p,"sha256",hashlib.sha256(open(p,'rb').read()).hexdigest()[:16])
d=json.load(open("research/oracle_cases/原典六爻案例库_v2_20260616.json",encoding="utf-8"))
print("cases:",len(d["cases"]),"corrections:",len(d["meta"]["corrections"]))
print("sample audit ZX-008:",json.dumps(d["cases"][7].get("audit"),ensure_ascii=False))
