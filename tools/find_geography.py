import io
p = "research/原典库/素问_卷20_20261205.txt"
s = io.open(p, encoding="utf-8").read()
for needle in ["髙下", "高下", "西北", "東南", "地勢", "地气", "地氣"]:
    print("\n###", needle)
    start = 0
    for _ in range(3):
        i = s.find(needle, start)
        if i < 0:
            break
        print(s[max(0, i-180):i+260].replace("\n", " "))
        start = i + 1
