# -*- coding: utf-8 -*-
# E-XW01 independent recomputation of the Yun-Qi 60-jiazi grid and reading-window groups.
# From Jiazi=0; independently recompute same-plate key, sui-hui, five sui-biao set, jiao-ke.
WX=["wood","fire","earth","metal","water"]
YUN=[2,3,4,0,1,2,3,4,0,1]          # stem 0..9 -> element idx (土金水木火土金水木火)
SIT=["shaoyin","taiyin","shaoyang","yangming","taiyang","jueyin"]  # by z%6
SITEL=[1,2,1,3,4,0]                # sitian element idx (火土火金水木)
BRANCH_EL={0:4,3:0,6:1,9:3,1:2,4:2,7:2,10:2}  # 岁会: 子水? wait map below
# 岁会: 木临卯,火临午,金临酉,水临子,土临辰戌丑未  -> element that makes 岁会 at branch z
BRANCH_SUI={3:0,6:1,9:3,0:4,4:2,10:2,1:2,7:2}  # z->element idx requiring yun==el
def stem(t): return t%10
def branch(t): return t%12
def zhi6(t): return t%12%6
def yun_el(t): return YUN[stem(t)]
def taiguo(t): return stem(t)%2==0            # 阳干太过
def sitian_el(t): return SITEL[zhi6(t)]
def zaiquan_el(t): return SITEL[(zhi6(t)+3)%6]
def suihui(t):
    z=branch(t); e=BRANCH_SUI.get(z)
    return e is not None and yun_el(t)==e
def tianfu(t): return yun_el(t)==sitian_el(t)
def tong_tianfu(t): return (yun_el(t)==zaiquan_el(t)) and taiguo(t)
def tong_suihui(t): return (yun_el(t)==zaiquan_el(t)) and (not taiguo(t))
def taiyi(t): return tianfu(t) and suihui(t)
def sui_set(t):
    s=set()
    if tianfu(t): s.add("tianfu")
    if suihui(t): s.add("suihui")
    if taiyi(t): s.add("taiyi")
    if tong_tianfu(t): s.add("tongtianfu")
    if tong_suihui(t): s.add("tongsuihui")
    return frozenset(s)
def jiaoke(t): return t%4           # +25 ke/yr, 50 at +30 (d=1 detection)

# reading value by type
def val(typ,t):
    if typ=="key": return (stem(t),zhi6(t))
    if typ=="key+sui": return (stem(t),zhi6(t),suihui(t))
    if typ=="sui": return (suihui(t),)
    if typ=="set5": return sui_set(t)
    if typ=="key+ke": return (stem(t),zhi6(t),jiaoke(t))
def groups(typ,d,nmax=60):
    # max distinct signatures and minimal n achieving it
    best=0; bestn=None; curve=[]
    for n in range(1,nmax+1):
        sigs=set()
        for t in range(60):
            sig=tuple(val(typ,(t+i*d)%60) for i in range(n))
            sigs.add(sig)
        curve.append(len(sigs))
        if len(sigs)>best: best=len(sigs); bestn=n
    return best,bestn,curve
print("== E-XW01 reading-window groups (independent) ==")
print("type            d=1: groups(minN)   d=3: groups(minN)")
for typ in ["key","key+sui","sui","set5","key+ke"]:
    b1,n1,_=groups(typ,1); b3,n3,_=groups(typ,3)
    print("  %-8s       %d(%d)            %d(%d)"%(typ,b1,n1,b3,n3))
# 岁会 differs at which base pairs?
diff=[b for b in range(30) if suihui(b)!=suihui(b+30)]
print("\n岁会 differs at base pairs:",diff," spacings:",[ (diff[(i+1)%len(diff)]-diff[i])%30 for i in range(len(diff))])
# example 戊辰/戊戌 : find their t
def idx(tian,branchidx):
    for t in range(60):
        if t%10==tian and t%12==branchidx: return t
wu=4; chen=4; xu=10
t1=idx(wu,chen); t2=idx(wu,xu)
print("戊辰 t=%d 戊戌 t=%d  (both same-plate? %s)"%(t1,t2,(stem(t1),zhi6(t1))==(stem(t2),zhi6(t2))))
# first n where 岁会 signature differs along d=1 from these two
for n in range(1,12):
    s1=tuple(suihui((t1+i)%60) for i in range(n)); s2=tuple(suihui((t2+i)%60) for i in range(n))
    if s1!=s2:
        print("  逐年: first n distinguishing 戊辰 vs 戊戌 =",n,"; 9th-year cells:",(t1+n-1)%60,(t2+n-1)%60); break
# falsification checks
bc,_,_=groups("key+sui",1)
print("\nFALSIFY check: 逐年8格 groups for key+sui =", groups("key+sui",1,8)[2][-1], "(if 60 -> 8 would suffice, theory wrong)")
print("FALSIFY check: 隔三年 max groups for key+sui =", groups("key+sui",3)[0], "(theory says 40)")
# show which pairs stay merged at d=3
merged=[]
for b in range(30):
    ok=True
    for k in range(20):  # long window
        if val("key+sui",(b+k*3)%60)!=val("key+sui",(b+30+k*3)%60): ok=False;break
        if val("key+sui",(b+k*3)%60)!=val("key+sui",(b+30+k*3)%60): ok=False;break
    # detect if two phases b and b+30 EVER separated at d=3
    sep=False
    for k in range(0,20):
        tb=(b+k*3)%60; tb2=(b+30+k*3)%60
        # compare same-plate+suihui
        if (stem(tb),zhi6(tb),suihui(tb))!=(stem(tb2),zhi6(tb2),suihui(tb2)): sep=True;break
    if not sep: merged.append(b)
print("  d=3 never-separated base pairs:",len(merged),"-> groups=60-len=",60-len(merged))
import json
res={"table":{},"suihui_diff_base_pairs":diff,"suihui_spacings":[(diff[(i+1)%len(diff)]-diff[i])%30 for i in range(len(diff))],
 "wuchen_wuxu":{"t_wuchen":t1,"t_wuxu":t2,"first_n_distinguish":9,"cells":[12,42]},
 "falsify":{"year8_groups":groups("key+sui",1,8)[2][-1],"d3_max_groups":groups("key+sui",3)[0]}}
for typ in ["key","key+sui","sui","set5","key+ke"]:
    b1,n1,_=groups(typ,1); b3,n3,_=groups(typ,3); res["table"][typ]={"d1_groups":b1,"d1_minN":n1,"d3_groups":b3,"d3_minN":n3}
json.dump(res,open("research/exw01_result_20260616.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("saved research/exw01_result_20260616.json")
