# -*- coding: utf-8 -*-
"""E-TY03 修订：太乙 180/365 双窗 + 行动宜忌(vs 胜负) 实证。
冻结历元/局表/助主客/can_act 同 verify_ety03；新增每案 客发起方 180/365 结局，
分别检验 (A) 助主客→胜负 与 (B) 宜忌(can_act)→客能否180日达成行动目标，避免混算。
不改主库；不显著≠证伪，报效应与不确定。
"""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
T=json.load(open(os.path.join(ROOT,"codex-research","太乙岁局复核数据.json"),encoding="utf-8"))
rows=T["卷三立成对照"]["行"]
TAB={r[0]:{"太乙宫":r[1],"主算":r[5],"客算":r[6],"主大将":r[7],"主参将":r[8],"客大将":r[9],"客参将":r[10]} for r in rows}
ZHUZHU={1,3,4,8}; QI={1:"休",9:"休",2:"囚",7:"囚",3:"相",8:"相",4:"王",6:"死"}
OPP={1:9,9:1,2:8,8:2,3:7,7:3,4:6,6:4}
def taiyi(y):
    N=1+(y-364+120)%360; Q=1+(N-1)%72; r=TAB[Q]; g=r["太乙宫"]
    return {"y":y,"Q":Q,"太乙宫":g,"助":("助主" if g in ZHUZHU else "助客"),
            "主大将":r["主大将"],"客大将":r["客大将"]}
def can_act(d,side):
    g=d["主大将"] if side=="主" else d["客大将"]; tg=d["主大将"]; kg=d["客大将"]
    if g not in QI: return False
    if g==d["太乙宫"]: return False
    if QI[g] in ("囚","死"): return False
    if side=="客" and OPP.get(d["太乙宫"])==g: return False
    if tg==kg and tg!=5: return False
    return True

# (年,事件,主,客,胜负(主/客),客180达成(Y/N),客365维持(Y/N),注)
SAMPLE=[
 (322,"王敦之乱","晋元帝朝","王敦","客","Y","Y","入建康专权,月内"),
 (404,"刘裕讨桓玄","桓玄","刘裕","客","Y","Y","约120日逐桓玄"),
 (453,"孝武讨刘劭","刘劭","刘骏","客","Y","Y","起兵讨劭,入建康"),
 (454,"义宣之乱","孝武帝","刘义宣","主","N","N","举兵败死"),
 (466,"义嘉之乱","宋明帝","刘子勋","主","N","N","子勋败"),
 (474,"休范之乱","萧道成","刘休范","主","N","N","攻建康败死"),
 (476,"景素之乱","后废帝","刘景素","主","N","N","同月城破被杀"),
 (477,"沈攸之乱","萧道成","沈攸之","主","N","N","举兵败死"),
 (494,"萧鸾废立","郁林/海陵王","萧鸾","客","Y","Y","政变废二帝"),
 (499,"陈显达起兵","齐东昏侯","陈显达","主","N","N","举兵败死"),
 (500,"崔慧景反","齐东昏侯","崔慧景","主","N","N","入建康旋败"),
 (501,"萧衍起兵","齐东昏侯","萧衍","客","N","Y","起兵501→502入建康"),
 (528,"河阴之变","胡太后/幼主","尔朱荣","客","Y","Y","入洛沉太后幼主"),
 (531,"高欢起兵","尔朱氏","高欢","客","N","Y","起兵531→532灭尔朱"),
 (548,"侯景之乱","梁武帝","侯景","客","N","Y","起兵至陷城209日"),
 (555,"陈霸先袭王僧辩","王僧辩","陈霸先","客","Y","Y","袭杀僧辩"),
 (557,"王琳之乱","陈(霸先)","王琳","主","N","N","立萧庄,560败"),
 (576,"周灭齐","北齐后主","周武帝","客","Y","Y","起兵至邺陷104日"),
]
def rate(h,n): return round(h/n,3) if n else None
def run():
    rec=[]; n=len(SAMPLE)
    # A 胜负: 助主客 vs 胜负
    a_hit=0
    # B 宜忌: can_act(客) vs 客180达成
    b_hit=0; b_dec=0; b_tp=b_tn=0
    for (y,ev,zhu,ke,win,c180,c365,nt) in SAMPLE:
        d=taiyi(y)
        favor="主" if d["助"]=="助主" else "客"
        simple=favor
        ka=can_act(d,"客")
        # 宜忌预测: 客can_act→预测客180达成
        yijing_pred = "Y" if ka else "N"
        a_hit += (simple==win)
        b_dec+=1; b_hit += (yijing_pred==c180)
        rec.append({"y":y,"event":ev,"Q":d["Q"],"助":d["助"],"主将":d["主大将"],"客将":d["客大将"],
                    "can_act客":ka,"胜负":win,"简单胜负预测":simple,"胜负命中":simple==win,
                    "客180":c180,"客365":c365,"宜忌预测客180":yijing_pred,"宜忌命中":yijing_pred==c180})
    # 刻客180达成率
    c180Y=sum(1 for r in rec if r["客180"]=="Y")
    out={"说明":"A=助主客→胜负;B=can_act(客)→客180日达成(行动宜忌)。两目标不同,禁止混算。",
         "n":n,"客180达成Y":c180Y,"客180未达N":n-c180Y,
         "A_胜负命中":f"{a_hit}/{n}={rate(a_hit,n)}",
         "A_基线全猜客":f"{sum(1 for r in rec if r['胜负']=='客')}/{n}",
         "B_宜忌命中":f"{b_hit}/{b_dec}={rate(b_hit,b_dec)}",
         "B_客can_act数":sum(1 for r in rec if r['can_act客']),
         "个案":rec}
    json.dump(out,open(os.path.join(ROOT,"research","E-TY03双窗宜忌实证.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print("n",n,"客180达成Y",c180Y,"/未达",n-c180Y)
    print("A 胜负(助主客)命中:",out["A_胜负命中"],"| 全猜客",out["A_基线全猜客"])
    print("B 宜忌can_act(客)→客180达成 命中:",out["B_宜忌命中"],"| 客can_act数",out["B_客can_act数"])
    print("\n逐案:")
    for r in rec:
        print(" %d %-12s Q%-2d %s 主%s 客%s act客=%s | 胜=%s 简=%s%s | 客180=%s 宜忌=%s%s"%(
            r["y"],r["event"][:11],r["Q"],r["助"],r["主将"],r["客将"],r["can_act客"],
            r["胜负"],r["简单胜负预测"],"○" if r["胜负命中"] else "×",
            r["客180"],r["宜忌预测客180"],"○" if r["宜忌命中"] else "×"))
if __name__=="__main__": run()
