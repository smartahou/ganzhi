# -*- coding: utf-8 -*-
"""正面/建设性历史事件库（政权建立/制度改革/科技发明/文化成就/经济发展）。
目的：纠正综合/专题库过度集中于战争与灾害的偏置。取教科书级确证“年”级事件，
      不虚构精度；来源为标准参考，证据多为 B 级；不计入主库严格统计。
"""
import os, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ganzhi import year_ganzhi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "datasets", "achievements")
os.makedirs(OUT, exist_ok=True)

# (历史年份串, 名称, 类别, 备注)  年份串: "前356" / "105" / "约480"
DATA = [
 ("前1046","周武王克商·西周建立","政权建立","牧野之战后周代商"),
 ("前221","秦统一·秦朝建立","政权建立","秦始皇灭六国,郡县制"),
 ("前202","西汉建立","政权建立","刘邦称帝,定都长安"),
 ("9","新朝建立","政权建立","王莽代汉"),
 ("25","东汉建立","政权建立","光武帝刘秀,定都洛阳"),
 ("220","曹魏建立","政权建立","曹丕代汉"),
 ("221","蜀汉建立","政权建立","刘备称帝于成都"),
 ("229","孙吴建立","政权建立","孙权称帝"),
 ("265","西晋建立","政权建立","司马炎代魏"),
 ("317","东晋建立","政权建立","司马睿,定都建康"),
 ("386","北魏建立","政权建立","拓跋珪"),
 ("420","南朝宋建立","政权建立","刘裕代晋"),
 ("502","南朝梁建立","政权建立","萧衍"),
 ("557","南朝陈建立","政权建立","陈霸先"),
 ("581","隋朝建立","政权建立","杨坚代周"),
 ("618","唐朝建立","政权建立","李渊,定都长安"),
 ("907","后梁建立(五代始)","政权建立","朱温代唐"),
 ("960","北宋建立","政权建立","赵匡胤陈桥兵变"),
 ("1127","南宋建立","政权建立","赵构,定都临安"),
 ("1271","元朝建立","政权建立","忽必烈建国号大元"),
 ("1368","明朝建立","政权建立","朱元璋,定都应天"),
 ("1636","后金改国号大清","政权建立","皇太极"),
 ("前356","商鞅变法","制度改革","秦孝公任用商鞅"),
 ("前127","推恩令","制度改革","汉武帝削弱诸侯"),
 ("485","北魏均田制","制度改革","太和九年颁行"),
 ("605","科举制创立","制度改革","隋炀帝设进士科"),
 ("780","两税法","制度改革","杨炎,建中元年"),
 ("1069","王安石变法","制度改革","熙宁二年,青苗/募役等"),
 ("1381","黄册里甲制","制度改革","洪武十四年,户籍赋役"),
 ("1581","一条鞭法","制度改革","张居正,万历九年,赋役折银"),
 ("1723","摊丁入亩","制度改革","雍正,丁银摊入田赋"),
 ("1898","戊戌变法","制度改革","百日维新"),
 ("1905","废科举","制度改革","清廷停科举,兴学堂"),
 ("105","蔡伦改进造纸术","科技发明","元兴元年奏上,植物纤维纸"),
 ("132","张衡候风地动仪","科技发明","阳嘉元年,测震"),
 ("约480","祖冲之精算圆周率","科技发明","精确到小数点后七位(约)"),
 ("605","赵州桥(李春)","科技发明","约605年建成,敞肩石拱桥"),
 ("724","僧一行子午线测量","科技发明","开元十二年,世界首次实测"),
 ("868","《金刚经》雕版印刷","科技发明","现存最早纪年雕版印刷品"),
 ("1041","毕昇活字印刷","科技发明","庆历间,胶泥活字(约1041—1048)"),
 ("1044","《武经总要》载火药配方","科技发明","世界最早成文火药配方之一"),
 ("1088","沈括《梦溪笔谈》","科技发明","总结宋代科技"),
 ("1578","李时珍《本草纲目》","科技发明","成书1578,刊行1596"),
 ("1637","宋应星《天工开物》","科技发明","综合性技术百科"),
 ("前91","司马迁《史记》","文化成就","约成书于太始/征和间"),
 ("82","班固《汉书》","文化成就","约建初间成书"),
 ("366","敦煌莫高窟始凿","文化成就","前秦建元二年"),
 ("460","云冈石窟开凿","文化成就","北魏和平初,昙曜五窟"),
 ("646","玄奘《大唐西域记》","文化成就","取经归来后撰成"),
 ("753","鉴真东渡弘法","文化成就","天宝年间六次东渡"),
 ("约1380","《三国演义》成书","文化成就","罗贯中,元末明初(约)"),
 ("约1550","《西游记》成书","文化成就","吴承恩,明代(约)"),
 ("约1791","《红楼梦》刊行","文化成就","程甲本1791(成书更早)"),
 ("605","隋大运河开凿","经济发展","大业年间通济渠/永济渠等"),
 ("714","设市舶使","经济发展","唐开元二年,管理海外贸易"),
 ("1023","交子(纸币)发行","经济发展","北宋天圣元年,四川官营,世界最早纸币"),
 ("1405","郑和下西洋","经济发展","永乐三年首航,远洋贸易"),
 ("1757","广州一口通商","经济发展","乾隆二十二年,十三行"),
]

# 区间(含端点)：astro 年
PERIOD_RANGES = [
 (-9999,-222,"先秦"),(-221,220,"秦汉"),(221,589,"魏晋南北朝"),(590,959,"隋唐五代"),
 (960,1367,"宋元"),(1368,1839,"明清"),(1840,1911,"清(近代)"),(1912,9999,"近现代"),
]
def period_of(y):
    for lo,hi,name in PERIOD_RANGES:
        if lo <= y <= hi: return name
    return "近现代"

def parse_year(s):
    s=s.strip()
    if s.startswith("前"): return 1-int(s[1:])
    if s.startswith("约"): return int(s.replace("约",""))
    return int(s)

def main():
    events=[]
    for i,(ys,name,cat,note) in enumerate(DATA):
        approx = ys.startswith("约")
        y = parse_year(ys)
        gz = year_ganzhi(y)[0]
        events.append({
            "id":"POS-%03d"%(i+1),
            "name":name,"period":period_of(y),"category":cat,"kind":"event",
            "record_type":"achievement",
            "original_date":{"calendar":"公历/历史纪年","text":ys+"年",
                             "note":("约" if approx else "")+"年级；来源为标准参考"},
            "gregorian":{"precision":"year","start":{"year":y,"month":None,"day":None},
                         "end":None,"source_calendar":"historical_year",
                         "conversion_status":"as_year","display":ys+"年"},
            "ganzhi":{"year":gz,"month":None,"day":None,"year_basis":"gregorian_year"},
            "evaluation":{"score":0,"rationale":"正面事件条目，说明性库，不计评分"},
            "evidence_grade":"C" if ("传说" in note) else "B",
            "date_kind":"approx" if approx else "year",
            "stats_eligible":False,
            "sources":[{"work":"通行历史年表/百科（如《中国大百科全书》、通行史著）","url":None,
                        "role":"secondary","note":note}],
            "verification":{"checks":[],"conflicts":[]},"note":note,
        })
    from collections import Counter
    cat=Counter(e["category"] for e in events); period=Counter(e["period"] for e in events)
    out={"meta":{"dataset":"achievements","version":"2026-06-16",
                 "purpose":"正面/建设性事件子集，纠正战争灾害偏置",
                 "counts":{"total":len(events)},"by_category":dict(cat),"by_period":dict(period)},
         "events":events}
    with open(os.path.join(OUT,"achievements.events.json"),"w",encoding="utf-8") as f:
        json.dump(out,f,ensure_ascii=False,indent=1)
    manifest={"dataset":"achievements","title":"正面/建设性历史事件库","version":"2026-06-16",
        "records":len(events),"by_category":dict(cat),"by_period":dict(period),
        "scope":"政权建立/制度改革/科技发明/文化成就/经济发展五类；年为精度（少数约年），不虚构月日",
        "evidence":"标准参考（通行史著/百科），多为 B 级；不计入主库严格统计(stats_eligible=False)",
        "purpose":"与 war/earthquake 专题库对照，纠正过度集中于战争与灾害",
        "note":"说明性精选库；年代取教科书级确证年份，建议关键条目二次核校具体纪日。"}
    with open(os.path.join(OUT,"manifest.json"),"w",encoding="utf-8") as f:
        json.dump(manifest,f,ensure_ascii=False,indent=2)
    print("achievements events:",len(events),"| category:",dict(cat),"| period:",dict(period))

if __name__=="__main__":
    main()
