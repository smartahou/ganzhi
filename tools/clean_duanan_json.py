import io
import json
import re

p = r"research\liuren_duanan_cases_20261205.json"
d = json.load(io.open(p, encoding="utf-8"))
for c in d["cases"]:
    c["judgment"] = re.sub(r"\s+", " ", c["judgment"]).strip(" ；。：")
    c["analysis"] = re.sub(r"\s+", " ", c["analysis"]).strip(" ；。：")
io.open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("cleaned", len(d["cases"]))
