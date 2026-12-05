import sxtwl
B='子丑寅卯辰巳午未申酉戌亥'; G='甲乙丙丁戊己庚辛壬癸'
def gz(d):
    x=d.getDayGZ(); return G[x.tg]+B[x.dz]
def lun(y,m,d,leap=False):
    x=sxtwl.fromLunar(y,m,d,leap); return (x.getSolarYear(),x.getSolarMonth(),x.getSolarDay(),gz(x))
# candidate bingxu years
for y in (1526,1586,1646):
    print('year',y)
    for m,d in [(5,1),(5,6),(5,11),(5,16),(6,2)]:
        try: print(' ',m,d,lun(y,m,d))
        except Exception as e: print(' err',m,d,e)
    info=sxtwl.getJieQiByYear(y)
    for x in info:
        dd=sxtwl.JD2DD(x.jd)
        if x.jqIndex in (11,12): print('  jq',x.jqIndex,dd.Y,dd.M,dd.D,round(dd.h,2))
# chunyou cases
for y,m,d in [(1246,4,5),(1246,4,10),(1246,4,16),(1247,2,25)]:
    print('cy',y,m,d,lun(y,m,d))
# 1247 liuqiu 28
for y in (1246,1247):
    print('year',y)
    for x in sxtwl.getJieQiByYear(y):
        dd=sxtwl.JD2DD(x.jd)
        if x.jqIndex in (9,15): print('  jq',x.jqIndex,dd.Y,dd.M,dd.D,round(dd.h,2))
