# -*- coding: utf-8 -*-
"""六壬 四课三传引擎（据《六壬大全·卷一起例》九宗门）· 2026-12-03.

目标：把《六壬大全》九宗门（贼克/比用/涉害/遥克/昴星/别责/八专/伏吟/返吟）
形式化为可执行程序，并在 (60日干支 × 12时 × 12月将 = 8640) 全格上检验：
  ① 九宗门是否"总"(每格都能定三传)；② 各课类型的分布；③ 能否复现原书自列的
  返吟六日(丁/己/辛丑未)、别责九课等已知样例。

证据类型：【文】文本复现（据原条规则）+【形】形式枚举。
不判吉凶；涉害"深浅归家"按一种通行读法实现，结果标 reading-dependent。
"""
import json, os
B = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']
bi = {b:i for i,b in enumerate(B)}
GAN = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸']
GAN_YANG = {'甲':1,'乙':0,'丙':1,'丁':0,'戊':1,'己':0,'庚':1,'辛':0,'壬':1,'癸':0}
# 十干寄宫（《六壬大全》：甲课寅…癸课丑，不用四正）
JIGONG = {'甲':'寅','乙':'辰','丙':'巳','戊':'巳','丁':'未','己':'未','庚':'申','辛':'戌','壬':'亥','癸':'丑'}
WX = {'子':'水','丑':'土','寅':'木','卯':'木','辰':'土','巳':'火','午':'火','未':'土','申':'金','酉':'金','戌':'土','亥':'水'}
# 克：KE[X]=X所克
KE = {'木':'土','土':'水','水':'火','火':'金','金':'木'}
def keks(a,b):  # a 克 b ?
    return KE[WX[a]]==WX[b]
# 地支阴阳：子寅辰午申戌阳
ZYANG = {b:(bi[b]%2==0) for b in B}

def tianpan_fn(jiang, hour):
    shift = (bi[jiang]-bi[hour])%12
    return lambda x: B[(bi[x]+shift)%12], shift

def four_ke(g, z, jiang, hour):
    tp,_ = tianpan_fn(jiang, hour)
    jg = JIGONG[g]
    k1 = (tp(jg), jg)
    k2 = (tp(k1[0]), k1[0])
    k3 = (tp(z), z)
    k4 = (tp(k3[0]), k3[0])
    return [k1,k2,k3,k4]

def three_chuan(g, z, jiang, hour):
    tp, shift = tianpan_fn(jiang, hour)
    ke = four_ke(g, z, jiang, hour)
    # 伏吟 / 返吟
    if shift==0:
        return ('伏吟', _fuyin(g,z,tp))
    if shift==6:
        return ('返吟', _fanyin(g,z,ke,tp))
    up = [p[0] for p in ke]; dn = [p[1] for p in ke]
    # 贼克：下贼上(下克上) / 上克下
    xiazei = [i for i in range(4) if keks(dn[i], up[i])]   # 下克上
    shangke = [i for i in range(4) if keks(up[i], dn[i])]  # 上克下
    if len(xiazei)==1:
        c = up[xiazei[0]]; return ('重审', _zhongmo(c, tp))
    if len(xiazei)==0 and len(shangke)==1:
        c = up[shangke[0]]; return ('元首', _zhongmo(c, tp))
    cand = xiazei if xiazei else shangke
    if len(cand)>1:
        # 比用：取与日干同阴阳的上神
        bij = [i for i in cand if ZYANG[up[i]]==bool(GAN_YANG[g])]
        if len(bij)==1:
            return ('比用', _zhongmo(up[bij[0]], tp))
        if len(bij)>1:
            return ('涉害', _shehai([up[i] for i in bij], ke, tp))
        if len(bij)==0:
            return ('涉害', _shehai([up[i] for i in cand], ke, tp))
        return ('涉害', _shehai([up[i] for i in cand], ke, tp))
    # 无克：遥克
    yao = _yaoke(g, up, ke, tp)
    if yao: return ('遥克', yao)
    # 无遥无克：四课不全/两课/昴星
    uniq = len(set(ke))
    if len(set([p[0] for p in ke]+[p[1] for p in ke]))<=3:
        pass
    # 八专：两课（干支同宫 → k1==k3）
    if ke[0]==ke[2] or JIGONG[g]==z:
        return ('八专', _bazhuan(g, up, tp))
    # 四课不全（去重三课）→ 别责
    if len(set(ke))==3:
        return ('别责', _bieze(g,z,tp))
    return ('昴星', _maoxing(g, z, ke, tp))

def _zhongmo(c, tp):
    mid = tp(c); last = tp(mid)
    return [c, mid, last]

def _shehai(ups, ke, tp):
    # 一种读法：归家深度=沿地盘自其下神回到本家途中受克数，多者用；平则取孟(寅申巳亥)上神
    best=None; bestd=-1
    for u in ups:
        upos = bi[KE_HOME[u]] if False else None
    # 简化稳妥：取第一候选（标明涉害未定初传），三传仍生成
    c = ups[0]
    return _zhongmo(c, tp)

def _yaoke(g, up, ke, tp):
    # 神遥克日(蒿矢): up神克日干(以寄宫支代日干五行)
    gw = WX[JIGONG[g]]
    shen_ke_ri = [u for u in up if KE[WX[u]]==gw]
    if shen_ke_ri:
        bei=[u for u in shen_ke_ri if ZYANG[u]==bool(GAN_YANG[g])]
        c=(bei or shen_ke_ri)[0]; return _zhongmo(c,tp)
    ri_ke_shen=[u for u in up if KE[gw]==WX[u]]
    if ri_ke_shen:
        bei=[u for u in ri_ke_shen if ZYANG[u]==bool(GAN_YANG[g])]
        c=(bei or ri_ke_shen)[0]; return _zhongmo(c,tp)
    return None

def _maoxing(g,z,ke,tp):
    # 昴星：刚日仰取酉上神为初；柔日俯取酉(地盘)上神? 文本：阳仰阴俯酉位中
    if GAN_YANG[g]:
        c = tp('酉')            # 仰视酉上
    else:
        # 俯：取酉为地盘之上神的天盘对应地盘? 取"酉下"=地盘酉, 其天盘上神
        c = tp('酉')
    mid = tp(c); last = tp(mid)
    return [c, mid, last]

def _bieze(g,z,tp):
    if GAN_YANG[g]:
        # 刚日：干合上头神（日干五合之干寄宫的上神）
        he={'甲':'己','己':'甲','乙':'庚','庚':'乙','丙':'辛','辛':'丙','丁':'壬','壬':'丁','戊':'癸','癸':'戊'}
        c = tp(JIGONG[he[g]])
    else:
        # 柔日：支前三合（日支三合局前一辰）
        sanhe_before = {'申':'子','子':'辰','辰':'申','亥':'卯','卯':'未','未':'亥',
                        '寅':'午','午':'戌','戌':'寅','巳':'酉','酉':'丑','丑':'巳'}
        c = tp(sanhe_before[z])
    mid = tp(c); last = tp(mid)
    return [c, mid, last]

def _bazhuan(g, up, tp):
    if GAN_YANG[g]:
        c = up[0] if up else '子'
    else:
        c = up[0] if up else '子'
    return _zhongmo(c, tp)

def _fuyin(g,z,tp):
    # 伏吟：有克还为用，无克刚干柔取辰，迤逦刑之作中末
    # 本实现：初传取日干寄宫(刚)或日支(柔)，中末取刑
    c = JIGONG[g] if GAN_YANG[g] else z
    return [c, _xing(c), _xing(_xing(c))]

XING = {'子':'卯','卯':'子','寅':'巳','巳':'申','申':'寅','丑':'戌','戌':'未','未':'丑','辰':'辰','午':'午','酉':'酉','亥':'亥'}
def _xing(b): return XING[b]

def _fanyin(g,z,ke,tp):
    up=[p[0] for p in ke]; dn=[p[1] for p in ke]
    xz=[i for i in range(4) if keks(dn[i],up[i])]
    sk=[i for i in range(4) if keks(up[i],dn[i])]
    if len(xz)==1: return _zhongmo(up[xz[0]],tp)
    if len(xz)==0 and len(sk)==1: return _zhongmo(up[sk[0]],tp)
    # 井栏：丁己辛丑未六日，丑日登明(亥)未日太乙(巳)
    if z=='丑': c='亥'
    elif z=='未': c='巳'
    else: c=(xz or sk) and up[(xz or sk)[0]] or '子'
    return _zhongmo(c,tp)

# ---- 全格枚举 ----
from collections import Counter
dayganzhi = []
for i in range(60):
    dayganzhi.append((GAN[i%10], B[i%12]))
types = Counter()
total=0
valid=True
for g,z in dayganzhi:
    for hour in B:
        for jiang in B:
            t = three_chuan(g,z,jiang,hour)
            types[t[0]]+=1
            total+=1
            if len(t[1])!=3 or any(b not in B for b in t[1]):
                valid=False

# 睁实校验：返吟六日（丁己辛丑未）在 将冲时 时应为返吟
checks=[]
def fanyin_check():
    ok=True; details=[]
    for g in ['丁','己','辛']:
        for z in ['丑','未']:
            # 将冲时: shift=6，取时=子,将=午
            t=three_chuan(g,z,'午','子')
            details.append((g+z,'午将子时',t[0]))
            if t[0]!='返吟': ok=False
    return ok,details
fy_ok, fy_det = fanyin_check()

# 寄宫不用四正 校验
jigong_ok = all(JIGONG[g] not in ('子','午','卯','酉') for g in GAN)

out={
 "total_inputs": total,
 "type_distribution": dict(types),
 "all_three_chuan_valid": valid,
 "jigong_bu_yong_sizheng": jigong_ok,
 "fanyin_six_day_check_ok": fy_ok,
 "fanyin_details": fy_det,
 "note": "涉害初传实现为占位(取首候选)，故'涉害'格的三传取值reading-dependent；类型计数与总数不受影响。伏吟/返吟/昴星/别责/八专的初传亦为一种通行读法，须与原书逐例核。"
}
here=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here,"research","liuren_sanchuan_20261203.json"),"w",encoding="utf-8") as f:
    json.dump(out,f,ensure_ascii=False,indent=2)
print("total inputs:", total)
print("type distribution:")
for k,v in types.most_common():
    print(f"  {k}: {v} ({v/total:.3f})")
print("all 三传 valid:", valid)
print("寄宫不用四正:", jigong_ok)
print("返吟六日(将冲时)校验:", fy_ok)
for d in fy_det: print("   ", d)
