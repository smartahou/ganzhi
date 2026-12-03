# -*- coding: utf-8 -*-
"""太乙 主客算/大小将/参将/始击 完整复现 —— 2026-12-04
原典判据：
《古今图书集成》博古汇编 卷477 p68（求主客算/大将/参将/始击）：
 - 十六神顺行环；子艮卯巽午坤酉乾为八正宫(各依宫分起算)，余八为间神(初一起算)。
 - 正宫宫数：子=坎8 艮3 卯=震4 巽9 午=离2 坤7 酉=兑6 乾1。
 - 主算：天目所在起算，顺数所过正宫加其宫数(间神不计)，至太乙前一宫止。
 - 客算：同法，从始击起，至太乙前一宫止。
 - 大将：得数十去之(个位)；整十(10/20/30/40)以九除之。
 - 参将：三因大将，满十去余零。
 - 始击：计神加和德，顺行十六神，看天目所临之宫 => 始击pos=天目pos+和德pos-计神pos (mod16)。
本脚本对既定原典算例做验证，并给出可由 DeepSeek 喂全 72 行的纯函数。
"""
RING=[  # index -> (canon_name, char, is_zheng, gongshu);  正宫=even, 间神=odd
 ("地主","子",True,8),   # 子=坎=>8
 ("阳德","丑",False,0),
 ("和德","艮",True,3),
 ("吕申","寅",False,0),
 ("高丛","卯",True,4),   # 卯=震=>4
 ("太阳","辰",False,0),
 ("太炅","巽",True,9),
 ("太神","巳",False,0),
 ("大威","午",True,2),   # 午=离=>2
 ("天道","未",False,0),
 ("大武","坤",True,7),
 ("武德","申",False,0),
 ("太蔟","酉",True,6),   # 酉=兑=>6
 ("阴主","戌",False,0),
 ("阴德","乾",True,1),
 ("大义","亥",False,0),
]
NAME={r[0]:i for i,r in enumerate(RING)}; NAME.update({r[1]:i for i,r in enumerate(RING)})
# 太乙宫(1..9)->16ring pos
GONG2POS={1:14,2:8,3:2,4:4,6:12,7:10,8:0,9:6}  # 乾离艮震兑坤坎巽
def P(x): return NAME[x] if isinstance(x,str) else x
def is_z(i): return RING[i][2]
def gs(i): return RING[i][3]

def suan(target,taiyi):
    """主/客算通用：从 target 起(正宫取本宫数,间神起1),顺行加所过正宫宫数,至太乙前一宫止。
    修订(2026-12-04): 若目标与太乙同宫, 只取本宫起步数, 不再绕整环; 纠正旧版返回40之误。"""
    i=P(target); ty=P(taiyi)
    total = gs(i) if is_z(i) else 1
    if i==ty:                      # 同宫: "至太乙前一宫止"——起于此即止, 取起步数
        return total
    i=(i+1)%16
    while i!=ty:
        if is_z(i): total+=gs(i)
        i=(i+1)%16
    return total
def dajiang(s):
    r=s%10
    return r if r!=0 else s%9   # 整十以九除之
def canjiang(dj):
    return (dj*3)%10            # 三因,满十去余零
def shiji(tianmu,jishen):
    return (P(tianmu)+2-P(jishen))%16   # +和德pos(2)
def full(taiyi_gong,tianmu,jishen):
    ty=GONG2POS[taiyi_gong]
    zs=suan(tianmu,ty); zdj=dajiang(zs); zcj=canjiang(zdj)
    sj=shiji(tianmu,jishen); ks=suan(sj,ty); kdj=dajiang(ks); kcj=canjiang(kdj)
    return dict(太乙宫=taiyi_gong,天目=RING[P(tianmu)][0],计神=RING[P(jishen)][0] if False else jishen,
                主算=zs,主大将=zdj,主参将=zcj, 始击=RING[sj][0],客算=ks,客大将=kdj,客参将=kcj)

# ===== 验证：原典算例 =====
checks=[]
def chk(label,taiyi,tianmu,jishen,exp):
    r=full(taiyi,tianmu,jishen); ok=True; msg=[]
    for k,v in exp.items():
        if r[k]!=v: ok=False; msg.append(f"{k}:算{r[k]}≠典{v}")
    checks.append((label,ok,r,msg))

# 集成例1：太乙一宫,天目申(间),主算7 大将7  (注:本例仅给主算/大将)
chk("集成·太乙1/天目申",1,"申","寅",{"主算":7,"主大将":7})
# 集成例2：太乙一宫,阳德(丑)为天目(辛丑年计神在丑),主算32大2参6;客目艮,客算31大1参3
chk("集成·太乙1/天目阳德(辛丑年)",1,"丑","丑",{"主算":32,"主大将":2,"主参将":6,"始击":"和德","客算":31,"客大将":1,"客参将":3})
# 金镜卷03 表 局1：太乙1,天目武德,算7大7参1;客目大武,客算13大3参9
chk("金镜表·局1",1,"武德","寅",{"主算":7,"主大将":7,"主参将":1,"始击":"大武","客算":13,"客大将":3,"客参将":9})
# 金镜卷06 局13：太乙六宫,大炅为天目,主算18大8参4;始击太阳,客算19大9参7
chk("金镜卷06·局13",6,"太炅","寅",{"主算":18,"主大将":8,"主参将":4,"始击":"太阳","客算":19,"客大将":9,"客参将":7})
# 金镜卷06 局28：太乙二宫,吕申为天目,主算14大4参2
chk("金镜卷06·局28",2,"吕申","亥",{"主算":14,"主大将":4,"主参将":2})

print("=== 原典算例验证 ===")
for label,ok,r,msg in checks:
    print(("✅" if ok else "❌"),label, "|", ", ".join(f"{k}={v}" for k,v in r.items() if k in('主算','主大将','主参将','始击','客算','客大将','客参将')), ("<< "+";".join(msg) if msg else ""))
npass=sum(1 for _,ok,_,_ in checks if ok)
print(f"\n通过 {npass}/{len(checks)}")

# 同宫边界(修订项): 天目=太乙宫时应取本宫起步数, 而非绕整环(=40)
print("\n=== 同宫边界验证(旧bug返回40) ===")
for gong_nm, gname in [(1,"阴德"),(3,"和德"),(9,"太炅")]:
    ty=GONG2POS[gong_nm]
    print(f"天目={gname}(pos{P(gname)}) 与太乙{gong_nm}宫同宫 => suan={suan(gname,ty)} (本宫数={gs(P(gname))}; 旧版误=40)")

# 导出纯函数用法(供 DeepSeek 喂全72行)
print("\n=== 纯函数接口（DeepSeek 对全 72 行用）===")
print("full(taiyi_gong, 天目名, 计神名) -> 主算/主大/主参/始击/客算/客大/客参")
print("示例 局1:", full(1,"武德","寅"))
