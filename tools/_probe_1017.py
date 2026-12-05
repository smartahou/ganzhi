import sxtwl
def gz(d):
    g=d.getDayGZ(); return '甲乙丙丁戊己庚辛壬癸'[g.tg]+'子丑寅卯辰巳午未申酉戌亥'[g.dz]
for start in [(1017,9,25),(1017,10,6),(1022,11,7),(1007,8,24)]:
    d0=sxtwl.fromSolar(*start)
    print('around',start,'base',gz(d0))
    for off in range(-12,13):
        # use JD arithmetic
        jd=d0.getJieQiJD() if False else None
    # brute by lunar day around
for y,m,d in [(1017,9,10),(1017,9,11),(1017,9,12),(1017,9,13),(1017,9,14),(1017,9,15),(1017,9,16),(1017,9,17),(1017,9,18)]:
    try:
        x=sxtwl.fromLunar(y,m,d,False); print(y,m,d,gz(x),x.getSolarYear(),x.getSolarMonth(),x.getSolarDay())
    except Exception as e: print(e)
