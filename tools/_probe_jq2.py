import sxtwl
info = sxtwl.getJieQiByYear(1050)
print(type(info), len(info))
for x in info[:6]:
    print(dir(x))
    print(x.jqIndex, x.jd, x.time)
    break
print([ (x.jqIndex, round(x.jd,2)) for x in info])
