# -*- coding: utf-8 -*-
S35=set("""甲子 乙丑 丁卯 戊辰 辛未 壬申 癸酉 甲戌 丁丑 己卯 庚辰 壬午 甲申 乙酉 丙戌 丁亥 己丑 辛卯 甲午 乙未 丙申 丁酉 乙巳 丙午 丁未 戊申 己酉 庚戌 乙卯 丙辰 丁巳 戊午 己未 辛酉 癸亥""".split())
G='甲乙丙丁戊己庚辛壬癸'; B='子丑寅卯辰巳午未申酉戌亥'
def gz(i): return G[i%10]+B[i%12]
# attributes
attrs={}
attrs['stem']=lambda i:G[i%10]
attrs['branch']=lambda i:B[i%12]
attrs['i%2']=lambda i:i%2
attrs['i%3']=lambda i:i%3
attrs['i%4']=lambda i:i%4
attrs['i%5']=lambda i:i%5
attrs['i%6']=lambda i:i%6
attrs['i%10']=lambda i:i%10
attrs['i%12']=lambda i:i%12
attrs['i%15']=lambda i:i%15
attrs['i%20']=lambda i:i%20
attrs['i%30']=lambda i:i%30
attrs['xun']=lambda i:i//10
attrs['sanhe']=lambda i:i%4
attrs['stem_wx']=lambda i:['木','木','火','火','土','土','金','金','水','水'][i%10]
attrs['branch_wx']=lambda i:['水','土','木','木','土','火','火','土','金','金','土','水'][i%12]
# nayin wuxing table (30 pairs)
NY=['金','火','木','土','金','火','水','土','金','木','水','土','火','木','水','金','火','木','土','金','火','水','土','木','水','金','火','木','土','金']
attrs['nayin']=lambda i:NY[i//2]
for name,f in attrs.items():
    groups={}
    for i in range(60):
        groups.setdefault(f(i),[]).append(i in [j for j in range(60) if gz(j) in S35])
    # homogeneous classes
    hom=all(len(set(v))==1 for v in groups.values())
    print(name,'classes',len(groups),'homogeneous',hom, {k:(len(v),v[0]) for k,v in list(groups.items())[:6]})
# try pairs of simple attributes
import itertools
simple=['stem','branch','i%2','i%3','i%4','i%5','i%6','i%10','i%12','xun','sanhe','nayin','stem_wx','branch_wx']
for a,b in itertools.combinations(simple,2):
    groups={}
    for i in range(60):
        groups.setdefault((attrs[a](i),attrs[b](i)),[]).append(gz(i) in S35)
    if all(len(set(v))==1 for v in groups.values()):
        print('PERFECT PAIR',a,b,'classes',len(groups))
# count by branch
from collections import Counter
print('by branch',Counter(B[i%12] for i in range(60) if gz(i) in S35))
print('by stem',Counter(G[i%10] for i in range(60) if gz(i) in S35))
print('complement',[gz(i) for i in range(60) if gz(i) not in S35])
