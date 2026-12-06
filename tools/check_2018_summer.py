import csv
vals = []
with open("data/CHM00054511.csv", encoding="utf-8") as f:
    for x in csv.DictReader(f):
        ds = x["DATE"]
        if ds.startswith("2018-06") or ds.startswith("2018-07") or ds.startswith("2018-08"):
            if x["TMAX"].strip():
                attrs = x["TMAX_ATTRIBUTES"].split(",")
                q = attrs[1].strip() if len(attrs) > 1 else ""
                if not q:
                    vals.append(int(x["TMAX"]) / 10.0)
print(len(vals), vals[:5], vals[-5:])
