# -*- coding: utf-8 -*-
import re,html
raw=open("research/原典/增刪卜易_wikisource_raw_20260616.txt",encoding="utf-8",errors="replace").read()
t=re.sub(r"<br\s*/?>","\n",raw); t=re.sub(r"<[^>]+>","",t); t=html.unescape(t)
print("cleaned len",len(t))
pat=re.compile(r"([子丑寅卯辰巳午未申酉戌亥]月)?([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]日)?占([^\n，。得]{2,30}?)得([\u4e00-\u9fa5]{1,3}卦?|[\u4e00-\u9fa5]{2,6}之[\u4e00-\u9fa5]{2,6})")
ms=list(pat.finditer(t))
print("date+占+得 matches:",len(ms))
for m in ms[:12]:
    print("  @%d: %s"%(m.start(), t[m.start():m.start()+90].replace("\n"," ")))
print("\n--- lines with 得…之… ---")
cnt=0
for line in t.split("\n"):
    s=line.strip()
    if ("得" in s and "之" in s and ("占" in s or "日" in s)) and 4<len(s)<60:
        print("  ",s); cnt+=1
        if cnt>15: break
