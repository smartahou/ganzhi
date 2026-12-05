import sxtwl
for y in (1200,1201,1142,1143):
    print('YEAR',y)
    for x in sxtwl.getJieQiByYear(y):
        if x.jqIndex in (3,1,23):
            d=sxtwl.JD2DD(x.jd)
            print(' ',x.jqIndex,d.Y,d.M,d.D,round(d.h,2))
