# -*- coding: utf-8 -*-
"""术数学通论·承重理论 审查修正版 v2 · 2026-12-07 (r17)

回应 ChatGPT 对 tonglun_foundations 的 5 条审查。**严禁把定义/示例/恒等式/人为程序结果当作已验证传统机制。**
本文件只保留**能被数学证明或明确标为条件/示意**的陈述；其余降级。
输出：research/tonglun_foundations_v2_20261207.json
"""
import json, os
from math import log2, gcd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "tonglun_foundations_v2_20261207.json")
GAN=list("甲乙丙丁戊己庚辛壬癸"); ZHI=list("子丑寅卯辰巳午未申酉戌亥")

def A1_gan_set_vs_group():
    """审查1：区分 集合双射 / 群同构 / 实际五行配属。"""
    # (a) 集合双射: 10 个天干 ↔ 10 个 (a,b) 对 — 平凡成立
    bij_set = len(set((i%2, i//2) for i in range(10)))==10
    # (b) 群同构: 天干循环群 = Z10(加法)。Z10 ≅ Z2×Z5 (CRT, gcd(2,5)=1) via i↦(i mod2, i mod5)
    crt = [(i%2, i%5) for i in range(10)]
    crt_iso = (len(set(crt))==10)
    # 验证 CRT 是群同态: (i+j mod10) ↦ (i+j mod2, i+j mod5) 一致
    def phi(i): return (i%2, i%5)
    hom = all(phi((i+j)%10)==((phi(i)[0]+phi(j)[0])%2,(phi(i)[1]+phi(j)[1])%5)
              for i in range(10) for j in range(10))
    # (c) 五行配属 i//2 (甲乙木...) 是否 = CRT 分量 i%5? 否
    wuxing_assign = {GAN[i]:(i//2) for i in range(10)}   # 0木1火2土3金4水(甲乙木…)
    crt_comp     = {GAN[i]:(i%5) for i in range(10)}
    same = (wuxing_assign==crt_comp)
    return {"(a)集合双射":bij_set,"(b)Z10≅Z2×Z5(CRT i↦(i%2,i%5))":crt_iso,
            "CRT确为群同态":hom,
            "(c)五行配属i//2 == CRT分量i%5":same,
            "五行配属例":{GAN[i]:["木","火","土","金","水"][i//2] for i in range(10)},
            "结论":"天干**群结构**=Z10≅Z2×Z5（CRT，经 (奇偶, mod5)）；但传统**五行配属**(甲乙木丙丁火…=i//2)"
                    "**不等于**群分量(i%5)，是**独立约定**。故『天干=阴阳×五行』只在'阴阳=奇偶(群层)'成立，"
                    "『五行配属』是配属约定，非群同构。修正 r16 把配属当群结构的混淆。"}

def A2_five_conditional():
    """审查2：不假设'生五次回原点再证元素数=5'(循环论证)。改为**条件性最小模型**：
       若要求 生/克/被生/被克 四种**有向关系互异且完备**(铺满全部非零差)，则 n=5 是唯一最小解。
       这是条件刻画，不解释'为何选择五'。"""
    rows=[]
    for n in range(2,13):
        rels={1%n,2%n,(n-1)%n,(n-2)%n}
        distinct=len(rels)==4
        covers=(rels==set(range(1,n)))
        rows.append({"n":n,"四关系互异":distinct,"铺满非零差":covers,"条件满足":distinct and covers})
    ok=[r["n"] for r in rows if r["条件满足"]]
    return {"逐n":rows,"满足条件(四关系互异且完备)的n":ok,
            "结论":"**条件性**：若一个二元生成(生/克)的有向关系系统要求 {生,克,被生,被克} 四类**互异且完备**"
                    "(覆盖全部非零差)，则唯一 n=5。**这不证明传统为何选五**——它是'给定此建模目标则n=5'的"
                    "**最小模型刻画**，非'五被必然选中'的推导。选五仍含自然计数(五材/五星)的约定。"}

def A3_tongguan_downgrade():
    """审查3：甲丙戊/甲戊丙 通关吉凶 = 程序人为定义，**非**原典验证。降级为概念示意。"""
    # 只陈述结构事实: 元素层 生=+1,克=+2 in Z5 平移可交换(abelian) — 这是数学事实
    sheng=lambda x:(x+1)%5; ke=lambda x:(x+2)%5
    commute=all(sheng(ke(x))==ke(sheng(x)) for x in range(5))
    return {"元素层_生克平移可交换(数学事实)":commute,
            "通关吉凶示例": "甲丙戊→(我程序判)通关吉 / 甲戊丙→(我程序判)克凶",
            "定级":"**仅为程序内定义的概念示意，非已验证传统规律**。",
            "传统验证所需(尚未取得)":"须 子平真诠〈生克先后〉原典具体条件 + 一个合法盘式(五虎遁可行、"
                                    "非伪造)对照；本项**未完成**，不得称已验证。",
            "可保留的弱结论":"仅'元素层 abelian；若判决对位置序敏感，则判决必是非线性/非群函数'这一**条件性结构命题**，"
                            "且'序敏感'在传统是否为真**待原典核**。"}

def A4_capacity_conditional():
    """审查4：四柱容量只是**特定信息表达的上界**，不能推出'所有命理预测必须加盘外变量'。"""
    charts=60*12*60*12
    return {"四柱空间":charts,"log2_上界":round(log2(charts),3),
            "严格含义":"对'四柱字面'这一特定编码，可区分状态≤518400，信息≤~19比特。",
            "**不可**推出":"不能由此断言'所有命理预测必须并入盘外变量'——传统可能使用非字面编码(运/年/神煞/象)、"
                          "或预测的目标本就粗于个体(阶段/类别)。",
            "可保留的弱结论":"仅'**若**仅以四柱字面为输入且要求个体级区分，则信息不足'——条件句，非全称否定。"}

def A5_kongwang_role():
    """审查5：旬空两支缺席可数学推导；但**其在不同术数中的作用不能由缺席直接推出**。"""
    STANDARD={"甲子":"戌亥","甲戌":"申酉","甲申":"午未","甲午":"辰巳","甲辰":"寅卯","甲寅":"子丑"}
    rows=[]
    for g in range(6):
        bstart=(g*10)%12; used={ZHI[(bstart+k)%12] for k in range(10)}
        absent={ZHI[(bstart+10)%12],ZHI[(bstart+11)%12]}; key="甲"+ZHI[bstart]
        rows.append({"旬":key,"缺席":sorted(absent),"标准":sorted(STANDARD[key]),"一致":absent==set(STANDARD[key])})
    return {"旬空两支缺席(数学事实)":rows,
            "数学结论":"每旬10日占10支，余2支缺席——**纯组合事实**，可推导。",
            "**不可**推出":"空亡在六爻/子平/奇门中的**作用**(何时阻、何时待填、何时可动)**不能**由'缺席'直接推出；"
                          "须各术数**独立原典/经验**确立(如六爻'旺不为空'等属经验条款)。",
            "降级":"r16『空亡=时域缺口/slot defect 解释其作用』越界；只保留『slot缺席』的数学层，"
                    "作用层归各术数经验。"}

def main():
    out={"meta":{"date":"2026-12-07","batch":"20261207_r17",
            "scope":"承重理论审查修正；区分 数学事实/条件模型/示意/经验，禁以程序定义冒充传统机制。"},
         "A1":A1_gan_set_vs_group(),"A2":A2_five_conditional(),"A3":A3_tongguan_downgrade(),
         "A4":A4_capacity_conditional(),"A5":A5_kongwang_role()}
    json.dump(out,open(OUT,"w",encoding="utf-8"),ensure_ascii=False,indent=1,default=str)
    print("A1:",out["A1"]["结论"])
    print("A2:",out["A2"]["结论"])
    print("A3:",out["A3"]["定级"])
    print("A4 严格含义:",out["A4"]["严格含义"])
    print("A5 数学结论:",out["A5"]["数学结论"])
    print("wrote",OUT)

if __name__=="__main__":
    main()
