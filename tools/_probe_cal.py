import sxtwl
d = sxtwl.fromSolar(1050,10,15)
print([x for x in dir(d) if 'J' in x or 'Day' in x or 'Solar' in x])
print(d.getSolarYear(), d.getSolarMonth(), d.getSolarDay())
print('lunar', d.getLunarYear(), d.getLunarMonth(), d.getLunarDay(), d.isLunarLeap())
d2 = sxtwl.fromSolar(1582,10,15)
print([x for x in dir(d2) if 'J' in x])
