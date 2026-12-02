# -*- coding: utf-8 -*-
import json,glob,os
print("=== 六爻独立验证集_输入_20261203.json ===")
try:
    d=json.load(open("research/六爻独立验证集_输入_20261203.json",encoding="utf-8"))
    print("type",type(d).__name__,"keys/len", list(d.keys())[:8] if isinstance(d,dict) else len(d))
    items=d.get("cases") or d.get("案例") or d
    if isinstance(items,dict): items=list(items.values())
    print("n=",len(items))
    if items: print("fields:",list(items[0].keys()))
    for it in (items or [])[:10]:
        print("  ",it.get("id") or it.get("编号"), "|", str(it.get("ben") or it.get("本卦")), "|", str(it.get("q") or it.get("所问"))[:30])
except Exception as e: print("ERR",e)
print("\n=== 搜索 DeepSeek 6 案例 (含 deepseek/6条/DS-) ===")
for f in glob.glob("codex-research/*.json")+glob.glob("research/*.json"):
    try: t=open(f,encoding="utf-8").read()
    except: continue
    if ("DeepSeek" in t or "deepseek" in t) and ("卦" in t or "六爻" in t):
        print(" ",os.path.basename(f),"len",len(t))
