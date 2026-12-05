import sxtwl
B='子丑寅卯辰巳午未申酉戌亥'; G='甲乙丙丁戊己庚辛壬癸'
def gz(d):
    x=d.getDayGZ(); return G[x.tg]+B[x.dz]
for y in range(1000,1700):
    # check if year is bingxu
    d0=sxtwl.fromSolar(y,6,1)
    # get year gz via lunar year? use fromLunar(y,1,1)
    try:
        l=sxtwl.fromLunar(y,1,1)
    except: continue
    # year gz = day gz of lunar new year? not exactly; use solar year's ganzhi via sxtwl? skip
    # just check lunar 5/1 gz
    try:
        x=sxtwl.fromLunar(y,5,1)
    except: continue
    if gz(x)=='己卯':
        info=sxtwl.getJieQiByYear(y)
        mang=None
        for z in info:
            if z.jqIndex==11:
                dd=sxtwl.JD2DD(z.jd); mang=(dd.Y,dd.M,dd.D,round(dd.h,2))
        print('candidate',y,'5/1 solar',x.getSolarYear(),x.getSolarMonth(),x.getSolarDay(),'mangzhong',mang)
