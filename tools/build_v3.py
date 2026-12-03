# -*- coding: utf-8 -*-
# 从本地《增刪卜易》全文按“完整占问”边界重切，独立装卦，生成 v3。
import re,html,json,hashlib
RAW="research/原典/增刪卜易_wikisource_raw_20260616.txt"
raw=open(RAW,encoding="utf-8",errors="replace").read()
t=re.sub(r"<br\s*/?>","\n",raw); t=re.sub(r"<[^>]+>","",t); t=html.unescape(t)
CH={"復":"复","臨":"临","節":"节","恆":"恒","兌":"兑","過":"过","訟":"讼","師":"师","蠱":"蛊","觀":"观",
 "賁":"贲","剝":"剥","無":"无","頤":"颐","漸":"渐","歸":"归","豐":"丰","渙":"涣","濟":"济","澤":"泽",
 "風":"风","離":"离","謙":"谦","隨":"随","損":"损","壯":"壮","晉":"晋","為":"为","變":"变","應":"应",
 "財":"财","孫":"孙","動":"动","陰":"阴","陽":"阳","靜":"静","剋":"克"}
def norm(s): return "".join(CH.get(c,c) for c in s)
tn=norm(t)
TRIBIT={"乾":(1,1,1),"兑":(1,1,0),"离":(1,0,1),"震":(1,0,0),"巽":(0,1,1),"坎":(0,1,0),"艮":(0,0,1),"坤":(0,0,0)}
XZ={"天":"乾","地":"坤","雷":"震","风":"巽","水":"坎","火":"离","山":"艮","泽":"兑"}
FULL=["乾为天","坤为地","水雷屯","山水蒙","水天需","天水讼","地水师","水地比","风天小畜","天泽履",
"地天泰","天地否","天火同人","火天大有","地山谦","雷地豫","泽雷随","山风蛊","地泽临","风地观",
"火雷噬嗑","山火贲","山地剥","地雷复","天雷无妄","山天大畜","山雷颐","泽风大过","坎为水","离为火",
"泽山咸","雷风恒","天山遁","雷天大壮","火地晋","地火明夷","风火家人","火泽睽","水山蹇","雷水解",
"山泽损","风雷益","泽天夬","天风姤","泽地萃","地风升","泽水困","水风井","泽火革","火风鼎",
"震为雷","艮为山","风山渐","雷泽归妹","雷火丰","火山旅","巽为风","兑为泽","风水涣","水泽节",
"风泽中孚","雷山小过","水火既济","火水未济"]
def bits_from_full(name):
    m=re.match(r"^([乾兑离震巽坎艮坤])为([天地雷风水火山泽])$",name)
    if m: g=m.group(1); return TRIBIT[g]+TRIBIT[g]
    if len(name)<2: return None
    u=XZ.get(name[0]); l=XZ.get(name[1])
    if not u or not l: return None
    return TRIBIT[l]+TRIBIT[u]
NAME2BITS={f:bits_from_full(f) for f in FULL}
DAN={}
for f in FULL:
    m=re.match(r"^([乾兑离震巽坎艮坤])为([天地雷风水火山泽])$",f)
    DAN[m.group(1) if m else (f[2] if len(f)==3 else f[2:])]=f
ALLNAMES=sorted(set(list(NAME2BITS)+list(DAN)),key=len,reverse=True)
ALT="|".join(re.escape(x) for x in ALLNAMES)
def resolve(nm):
    if not nm: return None,None
    nm=nm.strip().replace("卦","")
    if nm in NAME2BITS: return nm,NAME2BITS[nm]
    if nm in DAN: return DAN[nm],NAME2BITS[DAN[nm]]
    return None,None
INNER={"乾":("子","寅","辰"),"兑":("巳","卯","丑"),"离":("卯","丑","亥"),"震":("子","寅","辰"),"巽":("丑","亥","酉"),"坎":("寅","辰","午"),"艮":("辰","午","申"),"坤":("未","巳","卯")}
OUTER={"乾":("午","申","戌"),"兑":("亥","酉","未"),"离":("酉","未","巳"),"震":("午","申","戌"),"巽":("未","巳","卯"),"坎":("申","戌","子"),"艮":("戌","子","寅"),"坤":("丑","亥","酉")}
PURE={"乾":(1,1,1,1,1,1),"坤":(0,0,0,0,0,0),"震":(1,0,0,1,0,0),"巽":(0,1,1,0,1,1),"坎":(0,1,0,0,1,0),"离":(1,0,1,1,0,1),"艮":(0,0,1,0,0,1),"兑":(1,1,0,1,1,0)}
GWU={"乾":"金","兑":"金","离":"火","震":"木","巽":"木","坎":"水","艮":"土","坤":"土"}
ZHI_WU={"子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火","午":"火","未":"土","申":"金","酉":"金","戌":"土","亥":"水"}
SHENG={"木":"火","火":"土","土":"金","金":"水","水":"木"}; KE={"木":"土","土":"水","水":"火","火":"金","金":"木"}
def liuqin(yw,me):
    if yw==me: return "兄弟"
    if SHENG[yw]==me: return "父母"
    if SHENG[me]==yw: return "子孙"
    if KE[yw]==me: return "官鬼"
    if KE[me]==yw: return "妻财"
def palace_of(bits):
    for g,pb in PURE.items():
        def flip(idx):
            l=list(pb)
            for i in idx: l[i]^=1
            return tuple(l)
        gens=[(flip([]),6),(flip([0]),1),(flip([0,1]),2),(flip([0,1,2]),3),(flip([0,1,2,3]),4),(flip([0,1,2,3,4]),5),(flip([0,1,2,4]),4),(flip([4]),3)]
        for bb,shi in gens:
            if bb==bits: return g,shi
    return None,None
def TRI_(b):
    for k,v in TRIBIT.items():
        if v==tuple(b): return k
def zhi_of(bits):
    lo=TRI_(bits[0:3]); up=TRI_(bits[3:6]); return list(INNER[lo])+list(OUTER[up])
def zhuang(bits):
    g,shi=palace_of(bits); me=GWU.get(g); zhi=zhi_of(bits); ying=((shi+2)%6)+1 if shi else None
    rows=[{"位":i+1,"支":z,"五行":ZHI_WU[z],"六亲":liuqin(ZHI_WU[z],me) if me else "?"} for i,z in enumerate(zhi)]
    return {"宫":g,"宫五行":me,"世":shi,"应":ying,"爻":rows}
STEM="甲乙丙丁戊己庚辛壬癸"; BR="子丑寅卯辰巳午未申酉戌亥"
def xunkong(day):
    m=re.match(r"([甲乙丙丁戊己庚辛壬癸])([子丑寅卯辰巳午未申酉戌亥])",day or "")
    if not m: return None
    s=STEM.index(m.group(1)); b=BR.index(m.group(2)); start=(b-s)%12
    return BR[(start+10)%12]+BR[(start+11)%12]
HDR=re.compile(r"(?:又如|又有|有|又)?([子丑寅卯辰巳午未申酉戌亥])月([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])日[^占\n]{0,8}?占([^。得\n]{0,40}?)得("+ALT+r")(?:(?:之|变)("+ALT+r"))?(?:卦)?")
heads=[(m.start(),m) for m in HDR.finditer(tn)]
print("候选占例 header 命中:",len(heads))
chap=re.compile(r"([\u4e00-\u9fa5]{2,12}(?:章|篇))第?[一二三四五六七八九十百零〇0-9]*")
recs=[]; seen=set()
for i,(pos,m) in enumerate(heads):
    end=heads[i+1][0] if i+1<len(heads) else min(pos+1500,len(t))
    seg=t[pos:end].strip()
    month=m.group(1)+"月"; day=m.group(2); q=m.group(3); ben=m.group(4); bian=m.group(5)
    benf,benb=resolve(ben); bianf,bianb=resolve(bian)
    key=(month,day,benf,bianf,re.sub(r"\s","",seg)[:20])
    if key in seen: continue
    seen.add(key)
    cm=list(chap.finditer(t[:pos])); chapter=cm[-1].group(1) if cm else None
    tseg=norm(seg)
    m1=re.search(r"(断曰|断之曰|予曰|余曰|予断|余断)",tseg)
    m2=None
    if m1:
        mm=re.search(r"(果[于於]|后果|后果|果应|果應|至期|到期|及期|果如|果于|果於)",tseg[m1.start():])
        if mm: m2=m1.start()+mm.start()
    duan=seg[m1.start():(m2 if m2 else len(seg))] if m1 else None
    result=seg[m2:] if m2 else None
    recs.append({"new_id":None,"来源":{"char_start":pos,"chapter":chapter},
      "客观输入":{"月建":month,"日辰":day,"所问":q,"本卦":benf or ben,"变卦":bianf or bian},
      "装卦":zhuang(benb) if benb else None,"变卦装卦":zhuang(bianb) if bianb else None,
      "旬空":xunkong(day),"作者断语":duan,"记载结果":result,"原文段":seg[:1400]})
for i,r in enumerate(recs): r["new_id"]="NU3-%03d"%(i+1)
ok=sum(1 for r in recs if r["装卦"])
meta={"source":RAW,"source_sha256":hashlib.sha256(raw.encode('utf-8')).hexdigest(),
      "method":"按 <月>月<日>日[主语]占<问>得<本卦>[之/变<卦>] 头切分完整占问(非定长)；独立装卦；繁简归一",
      "n_units":len(recs),"n_zhuang_ok":ok}
json.dump({"meta":meta,"cases":recs},open("research/oracle_cases/增删卜易_重切_v3_20260616.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("切分后独立占问:",len(recs),"  装卦成功:",ok)
for r in recs[:8]:
    Z=r["装卦"]; o=r["客观输入"]
    print(" ",r["new_id"],o["月建"],o["日辰"],"占",o["所问"],"得",o["本卦"],("之"+o["变卦"]) if o["变卦"] else "",
          ("| 宫%s%s 世%s应%s 空%s"%(Z["宫"],Z["宫五行"],Z["世"],Z["应"],r["旬空"])) if Z else "| 装卦失败")
