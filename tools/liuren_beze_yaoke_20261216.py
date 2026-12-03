# -*- coding: utf-8 -*-
"""核 戊辰/丙辰/丁酉 在其四课不全格是否含遥克；并测‘别责优先于课内克’假说下九课归属。"""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import liuren_foundations_20261203 as F
import liuren_nine_20261203 as N
jiazi=F.jiazi; lessons=F.lessons
n_of={jiazi(n):n for n in range(60)}
cases=[("戊辰",11),("丙辰",11),("丁酉",2),("戊午",1),("辛酉",11),("辛未",9),("辛丑",3)]
for day,d in cases:
    n=n_of[day]; L=lessons(n,d)
    pool,base=N.course_candidates(L)
    u,det=N.yaoke(n,d,L)
    print(f"{day} d={d}: 课内克起手={base} 遥克mode={det.get('mode')} 遥克初={u} 现规则={N.classify_nine(n,d)['rule']}")
