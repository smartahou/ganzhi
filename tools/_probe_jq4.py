import sxtwl
info = sxtwl.getJieQiByYear(2024)
for x in info[:8]:
    d = sxtwl.JD2DD(x.jd)
    print(x.jqIndex, d.Y, d.M, d.D, round(d.h,2))
