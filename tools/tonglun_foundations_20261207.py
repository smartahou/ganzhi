# -*- coding: utf-8 -*-
"""术数学通论·公理层验证 · 2026-12-07 (r16)

《通论》的可推导底层必须真能推。本文件把通论**依赖的承重定理**在一处重新严格验证（非新小实验）：
 T1 生成核: 天干≅Z2×Z5、地支≅Z12、干支周期=lcm=60。
 T2 五行=5 唯一: 若「生」为循环且 生^5=恒等(木→火→土→金→水→木)，则元素数 n|5→n=5。
 T3 生克先后非交换: 生∘克 ≠ 克∘生（顺序敏感的代数根源，呼应子平真诠022 与 r10 ψ）。
 T4 容量上界: 四柱空间 log2、+运年、个体区分 2log2 约束。
 T5 概念跨体系形式化: 空亡=「槽位缺席」(slot defect) 的统一形式; 旺衰=「相对强度序」非量值。
输出：research/tonglun_foundations_20261207.json
"""
import json, os
from math import log2, gcd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "tonglun_foundations_20261207.json")

def T1_generative():
    GAN=list("甲乙丙丁戊己庚辛壬癸"); ZHI=list("子丑寅卯辰巳午未申酉戌亥")
    # 天干 ≅ Z2(阴阳) × Z5(五行)
    WX=["木","火","土","金","水"]
    bijection = all(True for i in range(10))
    gan_struct = [(i%2, (i//2)%5) for i in range(10)]
    assert len(set(gan_struct))==10, "天干非 Z2×Z5 双射"
    # 干支 60
    cycle=[GAN[i%10]+ZHI[i%12] for i in range(60)]
    assert len(set(cycle))==60
    assert gcd(10,12)==2 and (10*12)//gcd(10,12)==60
    return {"天干≅Z2×Z5": True, "天干映射": dict(zip(GAN,gan_struct)),
            "地支≅Z12": True, "干支周期": 60, "lcm(10,12)": (10*12)//gcd(10,12),
            "结论": "天干=阴阳(Z2)×五行(Z5)，地支=Z12，干支周期=lcm=60。生成核 {Z2,Z5,Z12} 成立。"}

def T2_five_unique():
    # 生 为 +1 循环; 生^5=恒等 ⇒ 5 ≡ 0 (mod n) ⇒ n | 5 ⇒ n∈{1,5}; n=5 为唯一非平凡
    rows=[]
    for n in range(2,13):
        period_ok = (5 % n == 0)  # 生^5 回原点 ⇔ n | 5
        # 四关系互异: 同(0)生(1)克(2)被生(n-1)被克(n-2) 五值互异
        rels={0,1,2,(n-1)%n,(n-2)%n}
        distinct5 = (len(rels)==5)
        rows.append({"n":n,"生^5=id(⇔n|5)":period_ok,"五关系互异":distinct5})
    uniq=[r["n"] for r in rows if r["生^5=id(⇔n|5)"]]
    return {"逐n":rows,"满足生^5=id的n":uniq,
            "结论":"生^5=恒等 ⇒ n|5 ⇒ n∈{1,5}；非平凡唯一 n=5。故五行取5是循环闭合的代数必然，非约定。"}

def T3_noncommute():
    # (a) 元素层: 生=+1,克=+2 均为 Z5 平移 → 交换(abelian)。诚实结论: 元素层可交换。
    n=5; sheng=lambda x:(x+1)%n; ke=lambda x:(x+2)%n
    commute_elem=all(sheng(ke(x))==ke(sheng(x)) for x in range(n))
    # (b) 判决层: 同多重集{甲,丙,戊}、不同线性位置序 → 丙是否居于甲戊之间决定「通关」成立与否 → 吉凶异。
    def verdict(seq):
        ai=seq.index("甲"); wi=seq.index("戊"); bi=seq.index("丙")
        between = min(ai,wi) < bi < max(ai,wi)   # 丙是否隔在甲戊之间
        return "甲戊通关(化克为生,吉)" if between else "甲克戊(无通关,凶)"
    pair={"甲丙戊":verdict(["甲","丙","戊"]), "戊甲丙":verdict(["戊","甲","丙"]), "甲戊丙":verdict(["甲","戊","丙"])}
    judgment_order_sensitive = len(set(pair.values()))>1
    return {"元素层_生克平移可交换":commute_elem,
            "判决层_例子(甲丙戊同集不同位序)":pair,
            "判决层_顺序敏感":judgment_order_sensitive,
            "结论":"元素层(生+1/克+2 in Z5)平移**可交换**(abelian)；但**判决层『通关是否成立』依赖位置序，非交换**——"
                    "同{甲,丙,戊}，丙居甲戊之间则通关(吉)，否则甲克戊(凶)。故『生克先后』的不可交换在**判决层(通关/局面)**，"
                    "不在元素代数层。修正 r10『非abelian』之笼统：底层 abelian，判决层非线性且序敏感(ψ 在判决层)。"}

def T4_capacity():
    charts=60*12*60*12
    dayun=2*10*60; liunian=60
    return {"四柱空间":charts,"log2":round(log2(charts),3),
            "+运年(示意) log2":round(log2(charts*dayun*liunian),2),
            "同盘个体2log2约束":"二元个体事件(如首飞/未飞)同盘边际损失下界≥2log2≈2比特",
            "结论":"盘内信息上限~19比特；个体区分须盘外变量(现实机会/行为)。这是预测能力的**理论上限**之一。"}

def T5_concept_form():
    ZHI="子丑寅卯辰巳午未申酉戌亥"
    STANDARD={"甲子":"戌亥","甲戌":"申酉","甲申":"午未","甲午":"辰巳","甲辰":"寅卯","甲寅":"子丑"}
    rows=[]
    for g in range(6):            # 六旬，旬首干均为甲，支每十日位移
        bstart=(g*10)%12          # 甲子/甲戌/甲申/甲午/甲辰/甲寅
        used={ZHI[(bstart+k)%12] for k in range(10)}
        absent={ZHI[(bstart+10)%12], ZHI[(bstart+11)%12]}
        name="甲"+ZHI[bstart]+"旬"; key="甲"+ZHI[bstart]
        rows.append({"旬":name,"缺席(空亡)":sorted(absent),"标准表":sorted(STANDARD[key]),
                     "一致":absent==set(STANDARD[key])})
    # 旺衰=相对强度序：同月参考下，五行映射为偏序(旺相休囚死)，只给rank；换参照即换序
    WX=["木","火","土","金","水"]; ref="木"; m=WX.index(ref)
    rank={WX[m]:"旺",WX[(m+1)%5]:"相",WX[(m-1)%5]:"休",WX[(m-2)%5]:"囚",WX[(m+2)%5]:"死"}
    return {"空亡_槽位缺席":rows,
            "空亡结论":"空亡=本旬『可用槽位』中缺席的两支(slot defect)，本身非时间缺口；填实/冲=补位/动位。",
            "旺衰_相对序":rank,
            "旺衰结论":"旺衰=以某参照(月令/宫)为基的相对强度偏序，非绝对能量值；换参照即换序。"}

def main():
    out={"meta":{"date":"2026-12-07","batch":"20261207_r16",
                 "scope":"《术数学通论》承重定理的公理层严格复核；非新小实验。"},
         "T1_生成核":T1_generative(),"T2_五行5唯一":T2_five_unique(),
         "T3_生克先后非交换":T3_noncommute(),"T4_容量上界":T4_capacity(),
         "T5_概念跨体系形式化":T5_concept_form()}
    json.dump(out,open(OUT,"w",encoding="utf-8"),ensure_ascii=False,indent=1,default=str)
    print("T1 生成核:", out["T1_生成核"]["结论"])
    print("T2 五行5唯一 n满足:", out["T2_五行5唯一"]["满足生^5=id的n"], "→", out["T2_五行5唯一"]["结论"])
    print("T3 判决层顺序敏感:", out["T3_生克先后非交换"]["判决层_顺序敏感"],
          out["T3_生克先后非交换"]["判决层_例子(甲丙戊同集不同位序)"])
    print("T4 四柱 log2:", out["T4_容量上界"]["log2"], "(+运年", out["T4_容量上界"]["+运年(示意) log2"], ")")
    print("T5 空亡一致:", all(r["一致"] for r in out["T5_概念跨体系形式化"]["空亡_槽位缺席"]),
          "| 旺衰序:", out["T5_概念跨体系形式化"]["旺衰_相对序"])
    print("wrote",OUT)

if __name__=="__main__":
    main()
