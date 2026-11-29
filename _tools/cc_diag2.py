# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, 'tools')
import sxtwl, adapter_sxwnl as A
j = A.hist_to_jdn(237, 2, 12)
for k in range(-35, 40):
    d = j + k
    hy, hm, hd = A.jdn_to_hist(d)
    day = sxtwl.fromSolar(hy, hm, hd)
    print(k, (hy, hm, hd), 'lunar', day.getLunarYear(), day.getLunarMonth(), day.isLunarLeap(), day.getLunarDay())
