# -*- coding: utf-8 -*-
W=["木","火","土","金","水"]  # 0..4
KE={0:2,2:4,4:1,1:3,3:0}      # 木克土,土克水,水克火,火克金,金克木
pairs=[("甲","己","土"),("乙","庚","金"),("丙","辛","水"),("丁","壬","木"),("戊","癸","火")]
yw={"甲":"木","丙":"火","戊":"土","庚":"金","壬":"水"}
yinw={"乙":"木","丁":"火","己":"土","辛":"金","癸":"水"}
print("十干五合：阳干克阴干 & 化气 u=(2x+2) mod 5")
ok=0
for a,b,hua in pairs:
    yang = a if a in yw else b
    yin  = b if a in yw else a
    x=W.index(yw[yang]); y=W.index(yinw[yin]); u=(2*x+2)%5
    print("  %s%s：%s(%s)克%s(%s) 阳克阴=%s；x=%d(%s) u=(2*%d+2)%%5=%d(%s) 化气=%s %s"%(
        a,b,yang,yw[yang],yin,yinw[yin],KE[x]==y,x,W[x],x,u,W[u],hua,"OK" if W[u]==hua else "X"))
    ok+= (W[u]==hua and KE[x]==y)
print("匹配:",ok,"/5")
print("结构注记: u=(2x+2) mod 5 即'施克阳干本五行x -> 化气五行', 与五运(甲己土运等)同式。")
