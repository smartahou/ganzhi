import sxtwl
print(sxtwl.__file__)
print([x for x in dir(sxtwl) if 'Jie' in x or 'Qi' in x or 'from' in x])
d = sxtwl.fromSolar(1050,10,15)
print([x for x in dir(d) if 'Jie' in x or 'Qi' in x])
print('gz', d.getDayGZ().tg, d.getDayGZ().dz)
print('hasJQ', d.hasJieQi())
try:
    print('getJQ', d.getJieQi())
except Exception as e: print('err',e)
try:
    print('JD', d.getJieQiJD())
except Exception as e: print('err2',e)
