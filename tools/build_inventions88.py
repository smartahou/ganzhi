# -*- coding: utf-8 -*-
"""中国科学院自然科学史研究所《中国古代重要科技发明创造》88 项 → 专题库。
来源: 新华网 2016-07-15 http://www.xinhuanet.com/politics/2016-07/15/c_129148873.htm （权威清单）。
原则:
- 严格区分 发明/首次记载/改进/推广/建成(贯通/始建)/成书出版 等节点(milestone_type)。
- “不晚于/某世纪/某朝代/距今约”**不强行转成确定年份**：保留原始措辞并分类为
  exact_year / no_later_than / century / period / approx_bp / range，precision 如实。
- 仅 exact_year(单一年份且权威确认) 可评 A；其余为 B/近似。
- 成就类不预设“正面”评分；政权建立/制度改革等尤其只作说明，不计评分(stats_eligible=False)。
"""
import os, json, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ganzhi import year_ganzhi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "datasets", "inventions88")
os.makedirs(OUT, exist_ok=True)
SRC_URL = "http://www.xinhuanet.com/politics/2016-07/15/c_129148873.htm"

# (序号, 名称, 年代原始措辞, 大类)
DATA = [
 (1,"干支","商代有干支纪日，汉代以后有干支纪年","科学发现与创造"),
 (2,"阴阳合历","商代后期","科学发现与创造"),
 (3,"圭表","不晚于春秋","科学发现与创造"),
 (4,"十进位值制与算筹记数法","不晚于春秋","科学发现与创造"),
 (5,"小孔成像","公元前4世纪","科学发现与创造"),
 (6,"杂种优势利用","不晚于东周","科学发现与创造"),
 (7,"盈不足术","不晚于战国","科学发现与创造"),
 (8,"二十四节气","起源于战国，成熟于西汉初期","科学发现与创造"),
 (9,"经脉学说","不晚于公元前3世纪末","科学发现与创造"),
 (10,"四诊法","不晚于公元前3世纪末","科学发现与创造"),
 (11,"马王堆地图","不晚于公元前2世纪","科学发现与创造"),
 (12,"勾股容圆","不晚于西汉","科学发现与创造"),
 (13,"线性方程组及解法","不晚于西汉","科学发现与创造"),
 (14,"本草学","东汉初期","科学发现与创造"),
 (15,"天象记录","汉代已较为系统","科学发现与创造"),
 (16,"方剂学","汉代","科学发现与创造"),
 (17,"制图六体","不晚于公元3世纪","科学发现与创造"),
 (18,"律管管口校正","公元3世纪","科学发现与创造"),
 (19,"敦煌星图","公元8世纪初","科学发现与创造"),
 (20,"潮汐表","始见于公元8世纪后半叶","科学发现与创造"),
 (21,"中国珠算","宋代","科学发现与创造"),
 (22,"增乘开方法","不晚于11世纪初","科学发现与创造"),
 (23,"垛积术","不晚于11世纪末","科学发现与创造"),
 (24,"天元术","不晚于13世纪初","科学发现与创造"),
 (25,"一次同余方程组解法","不晚于1247年","科学发现与创造"),
 (26,"法医学体系","1247年","科学发现与创造"),
 (27,"四元术","不晚于1303年","科学发现与创造"),
 (28,"十二等程律","1584年","科学发现与创造"),
 (29,"《本草纲目》分类体系","1578年","科学发现与创造"),
 (30,"系统的岩溶地貌考察","1613—1639年","科学发现与创造"),
 (31,"水稻栽培","距今不少于10000年","技术发明"),
 (32,"猪的驯化","距今约8500年","技术发明"),
 (33,"含酒精饮料的酿造","距今约8000年","技术发明"),
 (34,"髹漆","距今约8000年","技术发明"),
 (35,"粟的栽培","距今不晚于7500-8000年","技术发明"),
 (36,"琢玉","距今7000～8000年","技术发明"),
 (37,"养蚕","距今5000多年","技术发明"),
 (38,"缫丝","距今5000多年","技术发明"),
 (39,"大豆栽培","距今约4000～5000年","技术发明"),
 (40,"块范法","3800多年前","技术发明"),
 (41,"竹子栽培","3000多年前","技术发明"),
 (42,"茶树栽培","周代","技术发明"),
 (43,"柑橘栽培","不晚于东周","技术发明"),
 (44,"以生铁为本的钢铁冶炼技术","春秋早期至汉代","技术发明"),
 (45,"分行栽培（垄作法）","不晚于春秋时期","技术发明"),
 (46,"青铜弩机","不晚于战国时期","技术发明"),
 (47,"叠铸法","战国时期","技术发明"),
 (48,"多熟种植","战国时期","技术发明"),
 (49,"针灸","不晚于公元前3世纪末","技术发明"),
 (50,"造纸术","不晚于公元前2世纪","技术发明"),
 (51,"胸带式系驾法","西汉时期","技术发明"),
 (52,"温室栽培","不晚于公元前1世纪","技术发明"),
 (53,"提花机","不晚于公元前1世纪","技术发明"),
 (54,"指南车","西汉时期","技术发明"),
 (55,"水碓","不晚于西汉末期","技术发明"),
 (56,"新莽铜卡尺","公元9年","技术发明"),
 (57,"扇车","不晚于公元1世纪","技术发明"),
 (58,"地动仪","公元132年","技术发明"),
 (59,"翻车（龙骨车）","公元2世纪","技术发明"),
 (60,"水排","公元1世纪","技术发明"),
 (61,"瓷器","成熟于东汉时期","技术发明"),
 (62,"马镫","不晚于4世纪初","技术发明"),
 (63,"雕版印刷术","公元7世纪","技术发明"),
 (64,"转轴舵","不晚于公元8世纪","技术发明"),
 (65,"水密舱壁","不晚于唐代","技术发明"),
 (66,"火药","约公元9世纪","技术发明"),
 (67,"罗盘（指南针）","不晚于公元10世纪","技术发明"),
 (68,"顿钻（井盐深钻汲制技艺）","不晚于公元11世纪","技术发明"),
 (69,"活字印刷术","公元11世纪中叶","技术发明"),
 (70,"水运仪象台","建成于1092年","技术发明"),
 (71,"双作用活塞式风箱","不晚于宋代","技术发明"),
 (72,"大风车","不晚于12世纪","技术发明"),
 (73,"火箭","不晚于12世纪","技术发明"),
 (74,"火铳（管形火器）","不晚于公元13世纪","技术发明"),
 (75,"人痘接种术","不晚于公元16世纪","技术发明"),
 (76,"曾侯乙编钟","战国早期","工程成就"),
 (77,"都江堰","公元前256—前251年","工程成就"),
 (78,"长城","始建于战国后期，秦代形成“万里长城”","工程成就"),
 (79,"灵渠","公元前221年—前214年之间","工程成就"),
 (80,"秦陵铜车马","秦代","工程成就"),
 (81,"安济桥（敞肩式石拱桥）","建成于公元606年","工程成就"),
 (82,"大运河","隋代大运河于公元7世纪初贯通；京杭大运河于1293年贯通","工程成就"),
 (83,"布达拉宫","始建于公元7世纪，重修于17世纪中叶","工程成就"),
 (84,"苏州园林","四大名园之沧浪亭始建于公元910年前后","工程成就"),
 (85,"沧州铁狮","公元953年","工程成就"),
 (86,"应县木塔","1056年","工程成就"),
 (87,"紫禁城","建成于1420年","工程成就"),
 (88,"郑和航海","1405—1433年","工程成就"),
]

CN_NUM = {'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'十':10,
          '十一':11,'十二':12,'十三':13,'十四':14,'十五':15,'十六':16,'十七':17,'十八':18,'十九':19,'二十':20}
def cn(s):
    return CN_NUM.get(s, None)

def period_astro(label):
    """朝代/时期 → 近似 astro 区间(仅说明, 非确定年份)。"""
    m = {
      "商代后期":(-1299,-1046),"商代":(-1599,-1046),
      "西周":(-1045,-771),"东周":(-770,-256),"春秋":(-770,-476),"春秋时期":(-770,-476),"春秋早期":(-770,-650),
      "战国":(-475,-221),"战国时期":(-475,-221),"战国早期":(-475,-350),"战国后期":(-350,-221),
      "西汉":(-202,8),"西汉末期":(-50,8),"东汉":(-24,220),"东汉初期":(24,100),
      "周代":(-1045,-256),"秦代":(-220,-206),
      "唐代":(618,907),"宋代":(960,1279),"元代":(1271,1368),"明代":(1368,1644),"清代":(1644,1911),
    }
    return m.get(label)

def classify(phrase):
    """返回 date 结构：kind, precision, start(astro), latest_year, range, century, period, bp, display。"""
    p = phrase
    d = {"phrase": p, "kind": None, "precision": None, "start_year": None,
         "latest_year": None, "range": None, "century": None, "period": None,
         "approx_bp": None, "display": p}
    # 定型: 建成于/贯通 单一年份
    m = re.search(r'(?:建成于|贯通于|于)?\s*公元\s*(\d+)\s*年', p) or re.search(r'^(\d{3,4})\s*年$', p) or re.search(r'建成于\s*(\d{3,4})\s*年', p)
    # 纯 "1247年/1584年/1578年/1092/953/1056/606/1420" 单年
    m2 = re.fullmatch(r'\s*(\d{3,4})\s*年\s*', p) or re.fullmatch(r'建成于\s*(\d{3,4})\s*年', p)
    # 区间 A—B年 / A～B年 （可含 公元前）
    rng = re.search(r'(公元前)?\s*(\d{2,4})\s*[—\-～~]\s*(?:公元前|前)?\s*(\d{2,4})\s*年?', p)
    # 不晚于
    nlt = p.startswith("不晚于") or "不晚于" in p
    # 世纪
    cen = re.search(r'(公元前)?\s*(\d{1,2})\s*世纪', p)
    # 距今(N)年
    bp = re.search(r'距今.*?(\d{3,5})', p)
    # 单一年份(含公元)
    one = re.search(r'公元\s*(\d+)\s*年', p)

    if nlt and cen:
        # 不晚于 X 世纪
        bce = bool(cen.group(1)); N=int(cen.group(2))
        lo,hi = ( (1-(N*100), 1-((N-1)*100+1)) if bce else ((N-1)*100+1, N*100) )
        d.update(kind="no_later_than", precision="century_bound", latest_year=hi,
                 century={"bce":bce,"n":N,"start_year":lo,"end_year":hi})
        return d
    if nlt:
        # 不晚于某具体年份 或 某朝代
        lab = p.replace("不晚于","").strip()
        amb = re.search(r'(公元前)?\s*(\d+)\s*年\s*(初|末|中叶|后半叶|后半)?', lab)
        if amb:
            bce=bool(amb.group(1)); y=int(amb.group(2))
            yy = (1-y) if bce else y
            d.update(kind="no_later_than", precision="year_bound", latest_year=yy); return d
        pr = period_astro(lab)
        if pr:
            d.update(kind="no_later_than", precision="period_bound", latest_year=pr[1], period=lab); return d
        d.update(kind="no_later_than", precision="description"); return d
    if rng:
        bce=bool(rng.group(1)); a=int(rng.group(2)); b=int(rng.group(3))
        ya=(1-a) if bce else a; yb=(1-b) if bce else b
        d.update(kind="range", precision="range", range=[ya,yb], start_year=ya); return d
    if one:
        y=int(one.group(1)); d.update(kind="exact_year", precision="year", start_year=y); return d
    if m2:
        y=int(m2.group(1)); d.update(kind="exact_year", precision="year", start_year=y); return d
    if cen:
        bce=bool(cen.group(1)); N=int(cen.group(2))
        suffix = p[cen.end():]
        if bce:
            lo,hi=(1-(N*100), 1-((N-1)*100+1))
        else:
            lo,hi=((N-1)*100+1, N*100)
        # 细化(初/末/中叶)
        d.update(kind="century", precision="century", century={"bce":bce,"n":N,"start_year":lo,"end_year":hi},
                 start_year=None, display=p); 
        return d
    if bp:
        n=int(bp.group(1)); d.update(kind="approx_bp", precision="approx", approx_bp=n); return d
    if re.match(r'^\d{3,4}多年前$', p):
        n=int(re.match(r'^(\d{3,4})', p).group(1)); d.update(kind="approx_bp", precision="approx", approx_bp=n); return d
    # 朝代/时期词
    pr = period_astro(p) or period_astro(p.replace("时期","")) 
    if pr:
        d.update(kind="period", precision="period", period=p); return d
    # 复合描述(如 二十四节气 起源于战国成熟于西汉 / 长城 秦代 / 大运河 / 布达拉宫)
    # 抽取最早提到的世纪或年份做“描述性”节点, 不视为确定年份
    first_cen = re.search(r'(公元前)?\s*(\d{1,2})\s*世纪', p)
    if first_cen:
        d.update(kind="description", precision="description_century"); return d
    d.update(kind="description", precision="description"); return d

def milestone_type(name, section, phrase):
    t = name + phrase
    # 节点/动作优先判定（先于大类默认，确保“首次记载/改进/推广/建成”等区分）
    if "贯通" in t: return "建成(贯通)"
    if ("始建于" in t) or ("始建" in t): return "始建"
    if ("建成" in t): return "建成"
    if re.search(r'改进|改良', t): return "改进"
    if re.search(r'始见|最早|首次', t): return "首次记载"
    if "推广" in t: return "推广"
    if "成熟" in phrase: return "成熟定型"
    # 大类默认
    if section == "科学发现与创造": return "科学发现"
    if section == "工程成就": return "工程建成"
    return "发明"

def lcs_len(a, b):
    if not a or not b: return 0
    prev = [0]*(len(b)+1); best=0
    for i in range(1, len(a)+1):
        cur=[0]*(len(b)+1)
        ai=a[i-1]
        for j in range(1, len(b)+1):
            if ai==b[j-1]:
                cur[j]=prev[j-1]+1
                if cur[j]>best: best=cur[j]
        prev=cur
    return best

def period_of(y):
    for lo,hi,nm in [(-9999,-222,"先秦"),(-221,220,"秦汉"),(221,589,"魏晋南北朝"),(590,959,"隋唐五代"),(960,1367,"宋元"),(1368,1839,"明清"),(1840,1911,"清(近代)"),(1912,9999,"近现代")]:
        if lo<=y<=hi: return nm
    return "上古(史前)"

def main():
    events=[]
    for no,name,phrase,section in DATA:
        d=classify(phrase)
        mt=milestone_type(name,section,phrase)
        # 综合年份用于分期/干支(仅当确定单一或区间起点)
        yr = d.get("start_year")
        if yr is None and d.get("range"): yr=d["range"][0]
        if yr is None and d.get("latest_year") is not None and d.get("precision") in ("year_bound","century_bound"): yr=d["latest_year"]  # 仅用于分期参照
        gz = year_ganzhi(yr)[0] if (d.get("kind")=="exact_year" and yr is not None) else None
        grade = "A" if d.get("kind")=="exact_year" else ("C" if d.get("kind")=="approx_bp" else "B")
        # 二分期参照(说明用)
        per = period_of(yr) if yr is not None else "上古(史前)"
        ev={
            "id":"INV-%02d"%(no),
            "name":name,"period":per,"category":"科技发明创造" if section=="技术发明" else ("科学发现" if section=="科学发现与创造" else "工程成就"),
            "kind":"event","record_type":"invention88",
            "milestone_type":mt,
            "original_date":{"calendar":"历史纪年（含不晚于/世纪/朝代/距今等原始措辞）",
                             "text":phrase,"note":"中科院自然科学史所88项；未强行转为确定年份"},
            "date_detail":d,
            "gregorian":{"precision":("year" if d["kind"]=="exact_year" else d["precision"]),
                         "start":{"year":(d["start_year"] if d["kind"]=="exact_year" else (d["range"][0] if d.get("range") else None)),
                                  "month":None,"day":None},
                         "end":( {"year":d["range"][1],"month":None,"day":None} if d.get("range") else None),
                         "source_calendar":"historical_phrase","conversion_status":"kept_as_phrase",
                         "display":phrase},
            "ganzhi":{"year":gz,"month":None,"day":None,"year_basis":"gregorian_year" if gz else None},
            "evaluation":{"score":0,"rationale":"成就类条目不预设正面/负面评分，仅作事实登记"},
            "evidence_grade":grade,
            "date_kind":("exact" if d["kind"]=="exact_year" else "approx"),
            "stats_eligible":False,
            "sources":[{"work":"中国科学院自然科学史研究所《中国古代重要科技发明创造》(88项)","url":SRC_URL,
                        "role":"authority","note":"%s；年代原文：%s"%(section,phrase)}],
            "verification":{"checks":[],"conflicts":[]},
        }
        events.append(ev)
    # 去重/重叠 : 与主库(events.sample.json) 与 成就库(achievements)
    mainev=json.load(open(os.path.join(ROOT,"events.sample.json"),encoding="utf-8"))["events"]
    ache=json.load(open(os.path.join(ROOT,"datasets","achievements","achievements.events.json"),encoding="utf-8"))["events"]
    abbr=lambda s: re.sub(r'[（）()·、\s《》]','',s or '')
    def near(a,b):
        a=abbr(a); b=abbr(b)
        if not a or not b: return False
        # 包含(短名长度>=2) 或 最长公共子串>=3（避免“中国/第一”等2字误报）
        if (a in b or b in a) and min(len(a),len(b))>=2: return True
        return lcs_len(a,b)>=3
    overlaps=[]
    for ev in events:
        for pool,lib in ((mainev,"main"),(ache,"achievements")):
            for o in pool:
                if near(ev["name"], o["name"]):
                    overlaps.append({"inv_id":ev["id"],"inv_name":ev["name"],"library":lib,"other_id":o["id"],"other_name":o["name"],
                                     "note":"同名/近名，疑似同一或相关节点；保各自原始资料，不合并"})
                    break
    # 用 88 项权威年代印证主库相关事件（推进300条考据；不改主库，不改年份）
    def myear(e):
        return e.get("gregorian",{}).get("start",{}).get("year")
    cross=[]
    for ov in overlaps:
        if ov["library"]!="main": continue
        inv=[e for e in events if e["id"]==ov["inv_id"]][0]
        m=[e for e in mainev if e["id"]==ov["other_id"]]
        if not m: continue
        m=m[0]; dd=inv["date_detail"]; my=myear(m); k=dd.get("kind")
        status=None
        if my is None: status="main_year_unknown"
        elif k=="exact_year":
            status="exact_match" if my==dd.get("start_year") else "both_fixed_mismatch"
        elif k=="range":
            status="within_range" if dd["range"][0]<=my<=dd["range"][1] else "outside_range"
        elif k=="no_later_than" and isinstance(dd.get("latest_year"),int):
            status="consistent(<=terminal_bound)" if my<=dd["latest_year"] else "later_than_bound"
        elif k=="century":
            c=dd["century"]; lo=c["start_year"]; hi=c["end_year"]
            status="within_century" if lo<=my<=hi else "outside_century"
        else:
            status="qualitative_check"
        cross.append({"main_id":m["id"],"main_name":m["name"],"main_year":my,"main_grade":m.get("evidence_grade"),
                      "inv_id":inv["id"],"inv_name":inv["name"],"inv_phrase":inv["original_date"]["text"],
                      "inv_kind":k,"inv_grade":inv["evidence_grade"],"status":status,
                      "note":"经《中科院自然科学史所88项》印证相关节点；仅作旁证，不据此擅改主库年份/等级"})
    with open(os.path.join(OUT,"crosscheck_main.json"),"w",encoding="utf-8") as f:
        json.dump({"count":len(cross),"crosscheck":cross},f,ensure_ascii=False,indent=1)

    out={"meta":{"dataset":"inventions88","version":"2026-06-16","source":"中科院自然科学史所88项(新华网)",
                 "counts":{"total":len(events)},
                 "kinds":{k:sum(1 for e in events if e["date_detail"]["kind"]==k) for k in set(e["date_detail"]["kind"] for e in events)},
                 "milestones":{k:sum(1 for e in events if e["milestone_type"]==k) for k in set(e["milestone_type"] for e in events)}},
         "events":events}
    with open(os.path.join(OUT,"inventions88.events.json"),"w",encoding="utf-8") as f:
        json.dump(out,f,ensure_ascii=False,indent=1)
    with open(os.path.join(OUT,"overlaps.json"),"w",encoding="utf-8") as f:
        json.dump({"count":len(overlaps),"overlaps":overlaps},f,ensure_ascii=False,indent=1)
    manifest={"dataset":"inventions88","title":"中国古代重要科技发明创造(88项)专题库","version":"2026-06-16",
        "source_work":"中国科学院自然科学史研究所《中国古代重要科技发明创造》","source_url":SRC_URL,
        "records":len(events),
        "sections":{"科学发现与创造":30,"技术发明":45,"工程成就":13},
        "principle":"区分发明/首次记载/改进/推广/建成/成书节点；“不晚于/世纪/朝代/距今”保留原措辞并分类，不强行转确定年份",
        "date_kinds":out["meta"]["kinds"],"milestones":out["meta"]["milestones"],
        "evidence":"exact_year(权威确认单年)→A；no_later_than/century/period/range→B；approx_bp→C",
        "note":"成就类不预设正面评分；stats_eligible=False；与主库/成就库同名仅登记重叠，不合并。"}
    with open(os.path.join(OUT,"manifest.json"),"w",encoding="utf-8") as f:
        json.dump(manifest,f,ensure_ascii=False,indent=2)
    print("inventions88:",len(events),"| date_kinds:",out["meta"]["kinds"],"| milestones:",out["meta"]["milestones"],"| overlaps:",len(overlaps))

if __name__=="__main__":
    main()
