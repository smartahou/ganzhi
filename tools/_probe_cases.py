import sxtwl, sys
sys.path.insert(0, 'tools')
from tang_song_zeri_corpus_20261205 import lunar_to_solar, month_branch, jdn_true, BRANCHES
cases = [(1033,2,9,False,'1033-02-09'),(1143,1,11,False,'1143-01-11'),(1200,12,21,False,'1200-12-21'),
         (1007,7,9,False,'1007-07-09'),(1017,9,14,False,'1017-09-14'),(1022,10,11,False,'1022-10-11')]
for y,m,d,l,name in cases:
    c = lunar_to_solar(y,m,d,l)
    mb,jie = month_branch(*c['solar'])
    print(name, c, 'mb', mb, BRANCHES[mb] if mb is not None else None, 'jie', jie)
    # list solar terms around that date
    info = sxtwl.getJieQiByYear(y)
    for x in info:
        dd = sxtwl.JD2DD(x.jd)
        if abs(jdn_true(int(dd.Y),int(dd.M),int(dd.D)) - c['jdn']) <= 4:
            print('   jq', x.jqIndex, dd.Y, dd.M, dd.D, round(dd.h,2))
    # find claimed gz in month
