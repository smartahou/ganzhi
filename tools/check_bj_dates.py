import csv
last = ""
n = 0
with open("data/CHM00054511.csv", encoding="utf-8") as f:
    for x in csv.DictReader(f):
        if x["TMAX"].strip():
            last = max(last, x["DATE"])
            n += 1
print("last TMAX", last, "n", n)
