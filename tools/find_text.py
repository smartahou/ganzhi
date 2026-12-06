import io, json, glob, os
needles = ["天刑", "天符", "5.63", "太一天符"]
for f in glob.glob("research/wuyun*.json"):
    s = io.open(f, encoding="utf-8").read()
    hits = [n for n in needles if n in s]
    if hits:
        print(f, hits)
