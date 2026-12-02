import json,sys
sys.path.insert(0,"tools")
import zg_core as z
def audit_file(path):
    d=json.load(open(path,encoding="utf-8"))
    cases=d if isinstance(d,list) else (d.get("cases") or d.get("案例"))
    issues={}; clean=0
    for c in cases:
        cid=c["id"]; s=z.zhuang(c["ben"]); prob=[]
        if c.get("shi") is not None and c["shi"]!=s["shi"]: prob.append("shi%s->S%s"%(c["shi"],s["shi"]))
        if c.get("ying") is not None and c["ying"]!=s["ying"]: prob.append("ying%s->Y%s"%(c["ying"],s["ying"]))
        for i,row in enumerate(c.get("liuyao") or []):
            tok=row.split("|")
            if len(tok)<3: continue
            body=tok[1]; mark=tok[2]
            if len(body)>=4:
                lq=body[:2]; zr=body[2]
                if lq in ("父母","兄弟","子孙","妻财","官鬼") and lq!=s["lq"][i]: prob.append("L%dq%s->%s"%(i+1,lq,s["lq"][i]))
                if zr in z.ZHI and zr!=s["zhi"][i]: prob.append("L%dz%s->%s"%(i+1,zr,s["zhi"][i]))
            if mark=="世" and (i+1)!=s["shi"]: prob.append("L%dMshi->%d"%(i+1,s["shi"]))
            if mark=="应" and (i+1)!=s["ying"]: prob.append("L%dMying->%d"%(i+1,s["ying"]))
        dong=c.get("dong") or []; bits2=z.flip(s["bits"],[x-1 for x in dong]); bian=c.get("bian")
        if bian and "无" not in str(bian) and z.name2bits(bian)!=bits2: prob.append("bian%s->%sNO"%(dong,bian))
        if prob: issues[cid]=prob
        else: clean+=1
    return len(cases),clean,issues
if __name__=="__main__":
    for lab,p in [("ORIG","research/oracle_cases/原典六爻案例库.json"),("V2","research/oracle_cases/原典六爻案例库_v2_20260616.json")]:
        n,cl,iss=audit_file(p)
        print("===== %s n=%d ok=%d ====="%(lab,n,cl))
        for cid,ps in iss.items(): print("  %s: %s"%(cid,"; ".join(ps)))
