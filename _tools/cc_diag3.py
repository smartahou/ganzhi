# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, 'tools')
import sxtwl  # noqa
import adapter_sxwnl as A  # noqa

j = A.hist_to_jdn(-105, 2, 15)
hi = A.hist_to_jdn(2201, 12, 31)

def is_su(j):
    hy, hm, hd = A.jdn_to_hist(j)
    try:
        day = sxtwl.fromSolar(hy, hm, hd)
        return day.getLunarDay() == 1
    except Exception as e:
        print('ERR at', j, (hy, hm, hd), e)
        return None

n = 0
while True:
    n += 1
    if n % 500 == 0:
        print('...', n, A.jdn_to_hist(j))
    advanced = False
    for step in (29, 30):
        jj = j + step
        if jj > hi + 2:
            print('REACHED HI at', n, A.jdn_to_hist(j)); raise SystemExit
        r = is_su(jj)
        if r is None:
            print('STOP: exception at step', step, 'from', A.jdn_to_hist(j), 'target', A.jdn_to_hist(jj)); raise SystemExit
        if r:
            j = jj; advanced = True; break
    if not advanced:
        print('STOP: no su at j+29/j+30 from', n, A.jdn_to_hist(j))
        for k in range(25, 36):
            print('   j+', k, A.jdn_to_hist(j + k), is_su(j + k))
        raise SystemExit
