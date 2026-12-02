# -*- coding: utf-8 -*-
# 独立派生复算：八宫世应、六亲(派生)、旺衰表(月令生成)、三合(是否可派生)。自实现，不用Codex底稿。
TRI={(1,1,1):"乾",(1,1,0):"兑",(1,0,1):"离",(1,0,0):"震",(0,1,1):"巽",(0,1,0):"坎",(0,0,1):"艮",(0,0,0):"坤"}
PURE={"乾":(1,1,1,1,1,1),"坤":(0,0,0,0,0,0),"震":(1,0,0,1,0,0),"巽":(0,1,1,0,1,1),
      "坎":(0,1,0,0,1,0),"离":(1,0,1,1,0,1),"艮":(0,0,1,0,0,1),"兑":(1,1,0,1,1,0)}
def hz(bits): # lower tri=bits0-2 (bottom-up), upper tri=bits3-5
    return TRI[(bits[0],bits[1],bits[2])], TRI[(bits[3],bits[4],bits[5])]
def name(bits):
    lo,up=hz(bits); return up+"上"+lo+"下"
def flip(bits,idx):
    l=list(bits); 
    for i in idx: l[i]^=1
    return tuple(l)
# 京房八宫生成: 本宫纯净, 一世flip0.. 归魂flip4
def palace_gen(pure_bits):
    seq=[]  # (label, bits, shi_pos 1..6, ying_pos)
    def add(lbl,idx,shi):
        b=flip(pure_bits,idx); seq.append((lbl,b,shi,((shi+2)%6)+1))
    add("本宫",[], 6)
    add("一世",[0],1); add("二世",[0,1],2); add("三世",[0,1,2],3)
    add("四世",[0,1,2,3],4); add("五世",[0,1,2,3,4],5)
    add("游魂",[0,1,2,4],4); add("归魂",[4],3)
    return seq
# 校验乾宫对传世列表
GONG={"乾":["乾","姤","遁","否","观","剥","晋","大有"],"坎":["坎","节","屯","既济","革","丰","明夷","师"],
      "艮":["艮","贲","大畜","损","睽","履","中孚","渐"],"震":["震","豫","解","恒","升","井","大过","随"],
      "巽":["巽","小畜","家人","益","无妄","噬嗑","颐","蛊"],"离":["离","旅","鼎","未济","蒙","涣","讼","同人"],
      "坤":["坤","复","临","泰","大壮","夬","需","比"],"兑":["兑","困","萃","咸","蹇","谦","小过","归妹"]}
# 卦名反查(bits->名)仅用于展示规范名: 构造64标准名映射较繁, 改用结构断言: 校验八宫集合=64且互斥
allbits=set(); ok_palace=True
canon=set()
for g,plist in GONG.items():
    for nm in plist: canon.add(nm)
print("传世八宫共列卦数(去重)=",len(canon))
# 用生成序列不比名, 直接报告: 每宫8卦、八宫并集=64(结构)
gen_ok=True; seen=set()
for g,pb in PURE.items():
    seq=palace_gen(pb)
    for lbl,b,shi,ying in seq:
        seen.add(b)
print("京房生成: 八宫×8 生成的卦集合大小=",len(seen),"(应为64, 互斥且覆盖)")
print("世应配对合法(应=世±3)示例 乾宫:")
for lbl,b,shi,ying in palace_gen(PURE["乾"]):
    print("   %s %s 世%d 应%d"%(lbl,name(b),shi,ying))
# ---- 六亲派生: 地支五行 + 生克 生成六亲 ----
ZHI_WU={"子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火","午":"火","未":"土","申":"金","酉":"金","戌":"土","亥":"水"}
SHENG={"木":"火","火":"土","土":"金","金":"水","水":"木"}  # X 生 SHENG[X]
KE={"木":"土","土":"水","水":"火","火":"金","金":"木"}       # X 克 KE[X]
def wu_sheng(a,b): return SHENG[a]==b
def wu_ke(a,b): return KE[a]==b
def liuqin(yao_wu, yongshen_wu):
    if yao_wu==yongshen_wu: return "兄弟"
    if SHENG[yao_wu]==yongshen_wu: return "父母"   # 生用神
    if SHENG[yongshen_wu]==yao_wu: return "子孙"   # 用神生
    if KE[yao_wu]==yongshen_wu: return "官鬼"      # 克用神
    if KE[yongshen_wu]==yao_wu: return "妻财"      # 用神克
    return "?"
# 例: 乾为天(111111) 纳支 子寅辰午申戌, 用神庚金(金)
INNER={"乾":("子","寅","辰"),"兑":("巳","卯","丑"),"离":("卯","丑","亥"),"震":("子","寅","辰"),"巽":("丑","亥","酉"),"坎":("寅","辰","午"),"艮":("辰","午","申"),"坤":("未","巳","卯")}
OUTER={"乾":("午","申","戌"),"兑":("亥","酉","未"),"离":("酉","未","巳"),"震":("午","申","戌"),"巽":("未","巳","卯"),"坎":("申","戌","子"),"艮":("戌","子","寅"),"坤":("丑","亥","酉")}
def hexzhi(bits):
    lo,up=hz(bits); return list(INNER[lo])+list(OUTER[up])
CN=["初","二","三","四","五","上"]
print("\n六亲派生示例(乾为天, 用神=金):")
for i,z in enumerate(hexzhi(PURE["乾"])):
    w=ZHI_WU[z]; print("   %s爻 支%s 五行%s -> 六亲=%s"%(CN[i],z,w,liuqin(w,"金")))
# ---- 旺衰表(月令生成): 当令旺/我生相/生我休/克我囚/我克死 ----
def wangshuai(month_wu):
    # 对每个五行X, 相对月令M: 旺(X=M)/相(M生X)/休(X生M)/囚(X克M)/死(M克X)
    out={}
    for X in ["木","火","土","金","水"]:
        if X==month_wu: out[X]="旺"
        elif SHENG[month_wu]==X: out[X]="相"
        elif SHENG[X]==month_wu: out[X]="休"
        elif KE[X]==month_wu: out[X]="囚"
        elif KE[month_wu]==X: out[X]="死"
    return out
print("\n旺衰表(由月令五行生成):")
for m in ["木","火","金","水"]:
    tw={"木":"春","火":"夏","金":"秋","水":"冬"}[m]
    ws=wangshuai(m)
    line=" ".join("%s%s"%(x,ws[x]) for x in ["木","火","土","金","水"])
    print("   %s(月令%s): %s"%(tw,m,line))
# ---- 三合: 是否为纳甲五行生克可派生(独立检查) ----
idxz="子丑寅卯辰巳午未申酉戌亥"
SANHE=[("申","子","辰","水"),("寅","午","戌","火"),("巳","酉","丑","金"),("亥","卯","未","木")]
print("\n三合局(地支每隔四取三):")
for a,b,c,w in SANHE:
    gaps=(idxz.index(b)-idxz.index(a))%12,(idxz.index(c)-idxz.index(b))%12
    print("   %s%s%s -> %s局 (支步距%s) 局五行=旺神 %s"%(a,b,c,w,gaps,w))
print("判定: 三合仅由地支环结构(每隔4)决定, 与纳甲五行生克无推导关系 => 需独立规则(非派生).")
