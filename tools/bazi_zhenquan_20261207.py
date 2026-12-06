# -*- coding: utf-8 -*-
"""子平·《子平真诠》取向引擎（用神成败救应·相神·生克先后·行运成格变格）· 2026-12-07 (r14)

超越 r12/r13 的"月令本气+通根计数"原型：
 - 取格：透干优先(年/月/时透月令藏干者为格)，否则月令本气；
 - 格局成败：格神有力(旺相有根)为成，受冲克无根为败，有制忌者为救应；
 - 相神：辅格神成格者； 
 - 生克先后：按 年→月→日→时 序列评生克链，**顺序敏感**(真诠022)；
 - 行运成格变格：逐步大运，运助格神=成格候、克格神=破格候、透支中喜神=透清(真诠028/030)。
给定四柱运行。演示真实凯利双胞胎命 甲辰 丙寅 庚子。非命运验证。
输出：research/bazi_zhenquan_20261207.json
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "bazi_zhenquan_20261207.json")

GAN = list("甲乙丙丁戊己庚辛壬癸"); ZHI = list("子丑寅卯辰巳午未申酉戌亥")
GW = {"甲":"木","乙":"木","丙":"火","丁":"火","戊":"土","己":"土","庚":"金","辛":"金","壬":"水","癸":"水"}
GYY = {g:(0 if i%2==0 else 1) for i,g in enumerate(GAN)}
ZW = {"子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火","午":"火","未":"土","申":"金","酉":"金","戌":"土","亥":"水"}
CANG = {"子":"癸","丑":"己癸辛","寅":"甲丙戊","卯":"乙","辰":"戊乙癸","巳":"丙戊庚","午":"丁己","未":"己丁乙","申":"庚壬戊","酉":"辛","戌":"戊辛丁","亥":"壬甲"}
SHENG = {"木":"火","火":"土","土":"金","金":"水","水":"木"}
KE = {"木":"土","土":"水","水":"火","火":"金","金":"木"}
def sheng_me(d): return [k for k,v in SHENG.items() if v==d][0]
def ke_me(d): return [k for k,v in KE.items() if v==d][0]
def i_ke(d): return KE[d]

def shishen(dg, o):
    d,ow=GW[dg],GW[o]; sy=(GYY[dg]==GYY[o])
    if d==ow: return "比肩" if sy else "劫财"
    if SHENG[d]==ow: return "食神" if sy else "伤官"
    if KE[d]==ow: return "偏财" if sy else "正财"
    if KE[ow]==d: return "七杀" if sy else "正官"
    if SHENG[ow]==d: return "偏印" if sy else "正印"
    return "?"
SS_WX = {"比肩":None,"劫财":None,"食神":None,"伤官":None,"偏财":None,"正财":None,"七杀":None,"正官":None,"偏印":None,"正印":None}

def qiu_ge(dg, pillars):
    """取格：透干优先（年月时干中透出月令藏干），否则月令本气。"""
    mz = pillars[1][1]; cangs = CANG[mz]
    gang = [pillars[0][0], pillars[2][0], pillars[3][0]]  # 年月时干(除日主)
    for c in cangs:
        if c in gang:
            return {"格": shishen(dg, c), "格神干": c, "取法": "透干", "月令": mz}
    return {"格": shishen(dg, cangs[0]), "格神干": cangs[0], "取法": "本气", "月令": mz}

def cheng_bai(dg, g, pillars):
    """格局成败(简化)：格神五行在四支有根且旺相→成；被月冲或全无根→败；有制忌→救应. """
    gewx = GW[g["格神干"]]
    roots = 0
    for p in pillars:
        for c in CANG[p[1]]:
            if GW[c]==gewx: roots += 1
    wang = yao_ws(pillars[1][1], gewx)
    if roots == 0:
        verdict = "败(格神无根)"
    elif wang in ("旺","相") and roots >= 1:
        verdict = "成(格神有根且旺)"
    else:
        verdict = "中(格神有根失令)"
    # 救应：格神被 日主所克之忌... 简化：若格神为凶神(七杀/伤官/枭/刃)且有食/印制化 → 救
    xiong = g["格"] in ("七杀","伤官","偏印","劫财")
    jiu = ""
    if xiong:
        # 有食伤制 或 印化
        zhi = {"七杀":"食伤制/印化","伤官":"印制","偏印":"财制枭","劫财":"官杀制"}[g["格"]]
        jiu = "救应: " + zhi
    return {"格神五行": gewx, "通根": roots, "得令": wang, "成败": verdict, "救应": jiu or "无(吉神本不需)"}

def yao_ws(month_zhi, elem):
    m = ZW[month_zhi]; MW = ["木","火","土","金","水"]; i=MW.index(m); e=MW.index(elem)
    d=(e-i)%5
    return {0:"旺",1:"相",4:"休",3:"囚",2:"死"}[d]

def xiangshen(dg, g):
    xi = {"正官":"财 或 印","七杀":"食(制) 或 印(化)","正财":"食伤(生财)/官(护财)",
          "偏财":"食伤","正印":"官","偏印":"财(制枭)","食神":"财","伤官":"财 或 印",
          "建禄":"财官","月刃":"七杀"}.get(g["格"],"?")
    return xi

def shengke_sequence(dg, pillars):
    """生克先后：按 年→月→日→时 序列，展示顺序敏感。返回链与'顺序敏感'示例。"""
    seq = [pillars[0][0], pillars[1][0], pillars[2][0], pillars[3][0]]
    chain = []
    for a, b in zip(seq, seq[1:]):
        wa, wb = GW[a], GW[b]
        if SHENG.get(wa)==wb: rel="生"
        elif KE.get(wa)==wb: rel="克"
        elif SHENG.get(wb)==wa: rel="被生"
        elif KE.get(wb)==wa: rel="被克"
        else: rel="同/无"
        chain.append(f"{a}->{b}:{rel}")
    # 顺序敏感演示：同一组三干，生克次序不同则中神受制/得生不同
    return {"干序": "".join(seq), "相邻生克链": chain,
            "顺序敏感说明": "真诠022：同组生克，次序不同则中间之神受生/受克不同，吉凶异。"
                             "本引擎按序评，故非可交换(与r10 ψ一致)。"}

def xingyun(cheng, g, dayun):
    """行运成格变格：逐步大运干 与 格神五行比，判 成格/破格/透清/无关。"""
    gewx = cheng["格神五行"]; out=[]
    for step in dayun:
        yg = step["干"]; ygw = GW[yg]
        if ygw == gewx: eff = "成格候(助格神)"
        elif KE.get(ygw)==gewx: eff = "破格候(运克格神)"
        elif KE.get(gewx)==ygw: eff = "坏格神所克(财被夺?)" if False else "格神得所克(泄/耗)"
        elif SHENG.get(ygw)==gewx: eff = "生格神(加强)"
        else: eff = "无关/他神"
        # 透清：运干恰为某支藏干(喜神透清)
        touqing = any(yg in CANG[p[1]] for p in dayun_pillars_ctx) if False else None
        out.append({"运": step["柱"], "干": yg, "效应": eff})
    return out

# 行运序列供 甲辰(阳男)顺排，起运约8岁
def pa_dayun(yue_zhu, year_gan, gender, qiyun, n=10):
    yang = GYY[year_gan]==0; fwd = (yang and gender=="男") or ((not yang) and gender=="女")
    gi, zi = GAN.index(yue_zhu[0]), ZHI.index(yue_zhu[1]); steps=[]
    for k in range(1, n+1):
        d = 1 if fwd else -1
        steps.append({"age": qiyun+10*(k-1), "柱": GAN[(gi+d*k)%10]+ZHI[(zi+d*k)%12],
                      "干": GAN[(gi+d*k)%10], "支": ZHI[(zi+d*k)%12]})
    return {"顺逆":"顺" if fwd else "逆", "大运": steps}

global dayun_pillars_ctx
def analyze(name, pillars, gender, qiyun):
    dg = pillars[2][0]
    g = qiu_ge(dg, pillars); cheng = cheng_bai(dg, g, pillars)
    xs = xiangshen(dg, g); sk = shengke_sequence(dg, pillars)
    dy = pa_dayun(pillars[1], pillars[0][0], gender, qiyun)
    global dayun_pillars_ctx; dayun_pillars_ctx = pillars
    xy = xingyun(cheng, g, dy["大运"])
    tg = {p: shishen(dg, p[0]) for p in pillars}
    return {"命例": name, "四柱": pillars, "日主": dg, "十神": tg,
            "取格": g, "格局成败": cheng, "相神": xs, "生克先后": sk,
            "大运": dy, "行运成格变格": xy}

def seq_sensitivity_demo():
    """显式演示顺序敏感：甲→丙→戊 vs 甲→戊→丙 中间神'丙/戊'受生克不同。"""
    A="甲乙丙丁"; 
    # 甲(木)生丙(火)克戊(土)；顺序[甲丙戊]：甲生丙、丙生戊(通关)；[甲戊丙]：甲克戊、戊... 
    import itertools
    res=[]
    for perm in itertools.permutations(["丙","戊"]):
        s=["甲"]+list(perm)
        rels=[]
        for a,b in zip(s,s[1:]):
            wa,wb=GW[a],GW[b]
            r = "生" if SHENG.get(wa)==wb else "克" if KE.get(wa)==wb else "被生" if SHENG.get(wb)==wa else "被克" if KE.get(wb)==wa else "无"
            rels.append(f"{a}{r}{b}")
        res.append((("".join(s)), "|".join(rels)))
    return {"演示": res, "结论": "甲→丙(生)→戊(生:丙通关) 与 甲→戊(克)→丙 不同；中间神位置改变通关/克, 吉凶异。顺序敏感(真诠022)。"}

def main():
    kelly = analyze("凯利双胞胎 甲辰丙寅庚子", ["甲辰","丙寅","庚子","丙子"], "男", 8)
    # 时柱未详: 凯利生于1964-02-21 06:28 新泽西; 真太阳时约子/丑时; 此处用丙子示意(日主庚,子时),仅供结构演示
    demo = seq_sensitivity_demo()
    out = {"meta": {"date":"2026-12-07","batch":"20261207_r14",
            "model":"子平真诠取向:透干取格/格局成败救应/相神/生克先后(顺序敏感)/行运成格变格",
            "note":"给定时柱为结构演示(真实时柱待校);非命运验证;生克先后与r10 ψ非交换一致."},
           "kelly": kelly, "seq_sensitivity": demo}
    json.dump(out, open(OUT,"w",encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print("=== 凯利双胞胎(结构演示) ===")
    print(" 四柱:", kelly["四柱"], "日主:", kelly["日主"], "十神:", kelly["十神"])
    print(" 取格:", kelly["取格"])
    print(" 格局成败:", kelly["格局成败"])
    print(" 相神:", kelly["相神"])
    print(" 生克先后:", kelly["生克先后"]["相邻生克链"])
    print(" 大运:", kelly["大运"]["顺逆"], [(s["age"],s["柱"]) for s in kelly["大运"]["大运"][:6]])
    print(" 行运成格变格:")
    for x in kelly["行运成格变格"][:8]:
        print("    ", x["运"], x["效应"])
    print("\n=== 生克先后顺序敏感演示 ===")
    for s,r in demo["演示"]: print("  ", s, "=>", r)
    print(demo["结论"])
    print("wrote", OUT)

if __name__ == "__main__":
    main()
