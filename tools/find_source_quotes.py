import io, glob
for f in glob.glob("research/原典库/*.txt"):
    s = io.open(f, encoding="utf-8").read()
    for needle in ["張公", "张公", "祕本", "秘本", "第七卷", "七卷"]:
        i = s.find(needle)
        if i >= 0:
            print("\n###", f, needle)
            print(s[max(0, i-350):i+450].replace("\n", " "))
            break
