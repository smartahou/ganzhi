import sxtwl
info = sxtwl.getJieQiByYear(1050)
for x in info:
    d = sxtwl.JD2DD(x.jd)
    print(x.jqIndex, d.Y, d.M, d.D, round(d.h,2))
