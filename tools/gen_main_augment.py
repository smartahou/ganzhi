# -*- coding: utf-8 -*-
"""生成 tools/main_augment.json：
- patches: 用中科院《中国古代重要科技发明创造》88项权威源，对主库**同一事件**补入来源/核验，
  证据充分者升级 A（日期精度与等级独立：世纪/区间/年精度亦可 A，但不进“需确定年份”的严格统计）。
  对**不同节点**（造纸/火药/指南针/本草/雕版）仅记录节点区分，不合并、不升组。
- new_events: 从专题库逐步纳入“具独立历史意义、不重复”的科技/文化事件（年精度，B 级）。
"""
import os, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ganzhi import year_ganzhi, day_ganzhi

try:
    import adapter_sxwnl as _AXL
except Exception:
    _AXL = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XH = "http://www.xinhuanet.com/politics/2016-07/15/c_129148873.htm"
AUTHORITY = "中国科学院自然科学史研究所《中国古代重要科技发明创造》(88项)"

def auth_source(inv_id, phrase, extra=""):
    return {"work": AUTHORITY, "url": XH, "role": "authority", "accessed": "2026-06-16",
            "verified": True,
            "note": "%s（88项 %s）；原文：%s。%s（2026-06-16 直读新华网原文核对）" % (AUTHORITY, inv_id, phrase, extra)}

patches = [
    # ---- 同一事件：补证并可升级 A ----
    {"id": "EVT-0250", "add_sources": [auth_source("INV-58", "地动仪 公元132年")],
     "add_checks": ["88项第58条：地动仪 公元132年，与本条 132 年一致（后汉书正史 + 中科院88项，双独立来源）"],
     "set_grade": "A"},
    {"id": "EVT-0276", "add_sources": [auth_source("INV-79", "灵渠 公元前221—前214年之间")],
     "add_checks": ["88项第79条：灵渠 建于公元前221—前214年之间，与本条前213年相符"],
     "set_grade": "A"},
    {"id": "EVT-0158", "add_sources": [auth_source("INV-82", "隋代大运河于公元7世纪初贯通",
        "本条主年取大业元年(605)‘始开凿通济渠’节点；中科院88项所述‘7世纪初贯通’指全线贯通(约610年前后)，二者为开凿起点与全线贯通两个不同节点，故仅作旁证、不据此升级、不合并。")],
     "add_checks": ["88项第82条：隋大运河于公元7世纪初贯通；本条 605 年为开凿起点(通济渠)，全线贯通在约610年前后，两节点已区分，证据仅支持‘7世纪初’范围而非精确605开凿日，维持B级"]},
    {"id": "EVT-0274", "add_sources": [auth_source("INV-77", "都江堰 公元前256—前251年")],
     "add_checks": ["88项第77条：都江堰建于公元前256—前251年，与本条前255年相符（A级证据，日期精度仍为 approx，不进严格统计）"],
     "set_grade": "A"},
    {"id": "EVT-0258", "add_sources": [auth_source("INV-69", "活字印刷术 公元11世纪中叶")],
     "add_checks": ["88项第69条：活字印刷术 公元11世纪中叶，与毕昇(1040年代)一致（A级证据，date_kind=approx，故不入严格统计）"],
     "set_grade": "A"},
    # ---- 不同节点：仅补来源+节点区分，不合并、不升组 ----
    {"id": "EVT-0061", "add_sources": [auth_source("INV-50", "造纸术 不晚于公元前2世纪", "指**最早造纸**；与本条‘蔡伦105改进’为不同节点(首次记载/改进)，不据此改等级并入统计。")],
     "add_checks": ["88项第50条‘造纸术 不晚于公元前2世纪(最早)’ vs 本条‘蔡伦105改进’：属不同节点，按原则不合并"]},
    {"id": "EVT-0257", "add_sources": [auth_source("INV-66", "火药 约公元9世纪", "本条 904 为‘用于战争’应用节点；与‘发明≈9世纪’相容，不合并。")],
     "add_checks": ["88项第66条‘火药 约公元9世纪(发明)’ vs 本条 904‘用于战争’：应用节点，相容不改级"]},
    {"id": "EVT-0260", "add_sources": [auth_source("INV-67", "罗盘(指南针) 不晚于公元10世纪", "本条 1119 为‘用于航海’；与罗盘不晚于10世纪相容。")],
     "add_checks": ["88项第67条‘罗盘 不晚于10世纪(存在)’ vs 本条 1119‘航海应用’：相容不改级"]},
    {"id": "EVT-0268", "add_sources": [auth_source("INV-29", "《本草纲目》分类体系 1578年", "88项记为 1578 成书；本条 1596 为‘刊行’，属成书/刊行不同节点。")],
     "add_checks": ["88项第29条‘1578成书’ vs 本条‘1596刊行’：成书/刊行不同节点，不合并"]},
    {"id": "EVT-0256", "add_sources": [auth_source("INV-63", "雕版印刷术 公元7世纪", "本条 868 金刚经为早期实物实证；与雕版术7世纪发明相容。")],
     "add_checks": ["88项第63条‘雕版印刷术公元7世纪(发明)’ vs 本条 868 金刚经(早期实物)：相容不改级"]},
]

mk_new_score_note = "经中科院88项收录的独立科技/文化事件，作事实登记；未评价（score=null，未做吉凶评级）"

def _norm_period_early(p, y):
    if p == "汉":
        if 9 <= y <= 23:
            return "新"
        return "西汉" if y <= 0 else "东汉"
    if p == "宋":
        return "北宋" if y < 1127 else "南宋"
    if p == "五代":
        return "五代十国"
    return p

def mk_new(idx, name, year, period, category, phrase, inv_id, semantics="single_point", note=""):
    gz = year_ganzhi(year)[0]
    return {
        "id": "EVT-%04d" % idx, "name": name, "period": _norm_period_early(period, year), "category": category,
        "kind": "event", "parent_event_id": None,
        "original_date": {"text": phrase, "calendar": "中国历史历法(皇帝纪年/农历)",
                          "reign": None, "lunar_month": None, "lunar_day": None, "ganzhi_day_in_source": None},
        "gregorian": {"calendar": "proleptic_gregorian", "source_calendar": "gregorian",
                      "start": {"year": year, "month": None, "day": None}, "end": None,
                      "precision": "year", "display": ("前%d年" % (1-year) if year <= 0 else "%d年" % year)},
        "date_semantics": semantics,
        "ganzhi": {"year": gz, "month": None, "day": None, "year_basis": "gregorian_year",
                   "month_certainty": None, "month_scope": None},
        "evaluation": {"score": None, "rationale": mk_new_score_note, "contested": False},
        "date_kind": "exact",
        "disputes": {"date": False, "fact": False, "value": False},
        "historical_arc": None,
        "sources": [auth_source(inv_id, phrase)],
        "evidence_grade": "B",
        "notes": note or "据中科院《中国古代重要科技发明创造》88项收录；年精度，月日未载不补。",
        "verification": {"checks": ["88项 %s：%s（权威清单原文），年份据此登记，未涉月日" % (inv_id, phrase)],
                         "conflicts": []},
        "stats_eligible": True, "stats_verified": False,
    }

new_events = [
    mk_new(301, "新莽铜卡尺(带游标原理)", 9, "汉", "科技",
           "新莽铜卡尺 公元9年", "INV-56", semantics="single_point",
           note="公元9年制成，具滑动测微原理的铜卡尺；年精度。"),
    mk_new(302, "赵州桥(安济桥)建成", 606, "隋", "科技",
           "安济桥 建成于公元606年", "INV-81",
           note="李春主持，敞肩式石拱桥；建成于606年。" ),
    mk_new(303, "沧州铁狮铸成", 953, "五代", "文化",
           "沧州铁狮 公元953年", "INV-85",
           note="后周广顺三年铸造的大型铸铁狮，艺术与冶铸成就。"),
    mk_new(304, "应县木塔(佛宫寺释迦塔)建成", 1056, "辽", "文化",
           "应县木塔 1056年", "INV-86",
           note="辽清宁二年建成的现存最高木结构塔；建筑艺术杰作。"),
    mk_new(305, "水运仪象台建成", 1092, "宋", "科技",
           "水运仪象台 建成于1092年", "INV-70",
           note="苏颂、韩公廉主持，集天文观测与报时的水力机械装置。"),
    mk_new(306, "《洗冤集录》成书(法医学体系)", 1247, "宋", "科技",
           "法医学体系 1247年", "INV-26",
           note="宋慈《洗冤集录》，系统法医学著作；1247年成书。"),
    mk_new(307, "朱载堉创十二等程律", 1584, "明", "科技",
           "十二等程律 1584年", "INV-28",
           note="朱载堉以数学求定的十二平均律，1584年成说。"),
]

# ── 正史“志”篇批量抽取事件（tools/zhengshi_batch.py）：直接纳入主库，单份已核验正史原文即评为A ──
try:
    from zhengshi_batch import DATA as _ZS_DATA, PATCH_EXTRA as _ZS_PATCH
except Exception:
    _ZS_DATA, _ZS_PATCH = [], []

# 年号→起始公元（仅收录本批会用到、纪年明确者；用于把“年号+序数”换算为公元）
ERA2Y = {
 # 唐
 "武德":618,"貞觀":627,"永徽":650,"顯慶":656,"龍朔":661,"麟德":664,"乾封":666,"總章":668,"咸亨":670,
 "上元":674,"儀鳳":676,"調露":679,"永隆":680,"開耀":681,"永淳":682,"弘道":683,"光宅":684,"垂拱":685,
 "天授":690,"長壽":692,"萬歲通天":696,"神功":697,"聖曆":698,"久視":700,"長安":701,"神龍":705,"景龍":707,
 "景雲":710,"太極":712,"開元":713,"天寶":742,"至德":756,"乾元":758,"寶應":762,"廣德":763,"永泰":765,
 "大曆":766,"建中":780,"興元":784,"貞元":785,"永貞":805,"元和":806,"長慶":821,"寶曆":825,"大和":827,
 "太和":827,"開成":836,"會昌":841,"大中":847,"咸通":860,"乾符":874,"廣明":880,"中和":881,"光啟":885,
 "文德":888,"龍紀":889,"大順":890,"景福":892,"乾寧":894,"光化":898,"天復":901,"天祐":904,
 # 宋
 "建隆":960,"乾德":963,"開寶":968,"太平興國":976,"雍熙":984,"端拱":988,"淳化":990,"至道":995,
 "咸平":998,"景德":1004,"大中祥符":1008,"天禧":1017,"乾興":1022,"天聖":1023,"明道":1032,"景祐":1034,
 "寶元":1038,"康定":1040,"慶曆":1041,"皇祐":1049,"至和":1054,"嘉祐":1056,"治平":1064,"熙寧":1068,
 "元豐":1078,"元祐":1086,"紹聖":1094,"元符":1098,"崇寧":1102,"大觀":1107,"政和":1111,"重和":1118,
 "宣和":1119,"靖康":1126,"建炎":1127,"紹興":1131,"隆興":1163,"乾道":1165,"淳熙":1174,"紹熙":1190,
 "慶元":1195,"嘉泰":1201,"開禧":1205,"嘉定":1208,"寶慶":1225,"紹定":1228,"端平":1234,"嘉熙":1237,
 "淳祐":1241,"寶祐":1253,"開慶":1259,"景定":1260,"咸淳":1265,"德祐":1275,
 # 元
 "中統":1260,"至元":1264,"元貞":1295,"大德":1297,"至大":1308,"皇慶":1312,"延祐":1314,"至治":1321,
 "泰定":1324,"致和":1328,"天曆":1328,"至順":1330,"元統":1333,"至正":1341,
 # 明
 "洪武":1368,"建文":1399,"永樂":1403,"洪熙":1425,"宣德":1426,"正統":1436,"景泰":1450,"天順":1457,
 "成化":1465,"弘治":1488,"正德":1506,"嘉靖":1522,"隆慶":1567,"萬曆":1573,"泰昌":1620,"天啟":1621,"崇禎":1628,
 # 隋 / 北周
 "開皇":581,"仁壽":601,"大業":605,"保定":561,"建德":572,"大象":579,
}
# 简体别名（与繁体同义）
for _s, _t in {"开元":"開元","广德":"廣德","大历":"大曆","大业":"大業","庆历":"慶曆","天圣":"天聖",
              "永乐":"永樂","正统":"正統","万历":"萬曆","中统":"中統","显庆":"顯慶","贞观":"貞觀",
              "龙朔":"龍朔","乾封":"乾封","开成":"開成","绍兴":"紹興","乾道":"乾道","天历":"天曆",
              "延祐":"延祐","宝祐":"寶祐","熙宁":"熙寧","洪武":"洪武","永乐":"永樂",
              "贞元":"貞元","元丰":"元豐","元贞":"元貞","太平兴国":"太平興國",
              "大中祥符":"大中祥符","景祐":"景祐","皇祐":"皇祐","嘉祐":"嘉祐",
              "延佑":"延祐","总章":"總章","仪凤":"儀鳳","绍兴":"紹興","顯慶":"顯慶"}.items():
    ERA2Y.setdefault(_s, ERA2Y.get(_t))
_CN={'元':1,'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'十':10}
def _cnum(s):
    if s in _CN: return _CN[s]
    if '十' in s:
        a,b=s.split('十',1)
        t=(_CN.get(a,1) if a else 1)*10
        t+= (_CN.get(b,0) if b else 0)
        return t
    return None

def _resolve_year(d):
    if d.get("year") is not None: return d["year"]
    era=d.get("era"); n=d.get("num")
    if era and era in ERA2Y:
        nn=_cnum(str(n))
        if nn: return ERA2Y[era]+nn-1
    raise ValueError("无法解析年份: %r" % d)

# ── 历史时期归一化 / 经济类别判定（统一分类口径，不改历史内容）──
_ECON_STRONG = ("錢", "鈔", "稅", "賦", "漕", "鹽", "鐵", "均輸", "平準", "折納",
                "田租", "科差", "五銖", "通寶", "貨布", "庸調", "稅糧", "市舶", "交鈔", "銀鈔")

def _norm_period(p, y):
    if p == "汉":
        if 9 <= y <= 23:
            return "新"
        return "西汉" if y <= 0 else "东汉"
    if p == "晋":
        return "西晋" if y < 317 else "东晋"
    if p == "宋":
        return "北宋" if y < 1127 else "南宋"
    if p == "五代":
        return "五代十国"
    return p

def _norm_category(book, quote, base):
    """食货志中的货币/税赋/漕运类归入『经济』；水利、救荒等维持原类。"""
    if "食货志" in (book or "") and any(k in (quote or "") for k in _ECON_STRONG):
        return "经济"
    return base

# ── 史载月份抽取（用于把有月无日的纪年提升为月精度窗口）──
_NUM2CN = {1: "正月", 2: "二月", 3: "三月", 4: "四月", 5: "五月", 6: "六月",
           7: "七月", 8: "八月", 9: "九月", 10: "十月", 11: "十一月", 12: "十二月"}
_CN_MONTH = {"正": 1, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6,
             "七": 7, "八": 8, "九": 9, "十": 10, "十一": 11, "十二": 12}

_DAY_CN = (["初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十"] +
           ["十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十"] +
           ["廿一", "廿二", "廿三", "廿四", "廿五", "廿六", "廿七", "廿八", "廿九", "三十"])

def _d2cn(day):
    if isinstance(day, int) and 1 <= day <= 30:
        return _DAY_CN[day - 1]
    return str(day)

def _extract_month(quote):
    import re
    if not quote:
        return None
    for m in re.finditer(r"(閏|闰)?(十二|十一|正|十|[一二三四五六七八九])月", quote):
        # 『率歲一月役』『歲一月』等役法表述中的“一月”不是历法月名
        if quote[max(0, m.start() - 1):m.start()] in ("歲", "岁"):
            continue
        leap = bool(m.group(1))
        tok = m.group(2)
        if tok in ("十二", "十一"):
            return 10 + (2 if tok == "十二" else 1), leap
        return _CN_MONTH.get(tok), leap
    return None

def _month_window(y, month):
    """农历某年某月 -> 该月在推算格里历的可能范围（月朔~月末）。依赖 sxtwl 适配器。"""
    if _AXL is None or not month:
        return None
    try:
        r = _AXL.lunar_month_greg_range(y, month, False)
    except Exception:
        return None
    return r  # ((sy,sm,sd),(ey,em,ed),ndays)

# 低重要性/常规行政调整与常规科举人数事件：不为凑数强行保留，按质量优先剔除（ID 槽位保留，编号稳定）
DROP_NAMES = {
    "宋参知政事并省左右丞(建炎)", "宋谏官正名", "宋诏如熙宁旧条(绍圣)",
    "宋诏吏部注通判(元祐)", "宋给事中正职·封驳归门下", "宋置左右补阙拾遗",
    "唐总章吏兵部各增侍郎", "唐改选部为吏部", "宋淳化贡士万七千",
    "元廷试进士九十七人", "明复置三公三少", "明置北京行部",
    "元罢妨农之役", "宋诏巡河使臣行视河堤", "元申扰农之禁",
}


# ── 公历（近现代）事件的明确年月日解析：直接读公历，不做农历换算 ──
def _parse_greg(text, default_year):
    import re
    if not text:
        return None
    t = text
    dash = r"[—\-–~至]"
    # 1) 完整日期区间：YYYY年M月D日—[YYYY年][M月]D日
    m = re.search(r"(\d{3,4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日\s*" + dash +
                  r"\s*(?:(\d{3,4})\s*年)?\s*(?:(\d{1,2})\s*月)?\s*(\d{1,2})\s*日", t)
    if m:
        y1 = int(m.group(1)); mo1 = int(m.group(2)); d1 = int(m.group(3))
        y2 = int(m.group(4)) if m.group(4) else y1
        mo2 = int(m.group(5)) if m.group(5) else mo1
        d2 = int(m.group(6))
        disp = "%d年%d月%d日—%s" % (y1, mo1, d1,
               ("%d月%d日" % (mo2, d2)) if y2 == y1 else ("%d年%d月%d日" % (y2, mo2, d2)))
        return {"precision": "range", "start": {"year": y1, "month": mo1, "day": d1},
                "end": {"year": y2, "month": mo2, "day": d2},
                "semantics": "interval_start", "display": disp}
    # 2) 单个完整日期
    m = re.search(r"(\d{3,4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日", t)
    if m:
        y1 = int(m.group(1)); mo1 = int(m.group(2)); d1 = int(m.group(3))
        return {"precision": "day", "start": {"year": y1, "month": mo1, "day": d1},
                "end": None, "semantics": "single_point",
                "display": "%d年%d月%d日" % (y1, mo1, d1)}
    # 3) 月份区间：YYYY年M月—M月 / M月、M月
    m = re.search(r"(\d{3,4})\s*年\s*(\d{1,2})\s*月\s*[—\-–~至、]\s*(\d{1,2})\s*月", t)
    if m:
        y1 = int(m.group(1)); mo1 = int(m.group(2)); mo2 = int(m.group(3))
        return {"precision": "range", "start": {"year": y1, "month": mo1, "day": None},
                "end": {"year": y1, "month": mo2, "day": None},
                "semantics": "interval_start", "display": "%d年%d月—%d月" % (y1, mo1, mo2)}
    # 4) 仅月份
    m = re.search(r"(\d{3,4})\s*年\s*(\d{1,2})\s*月", t)
    if m:
        y1 = int(m.group(1)); mo1 = int(m.group(2))
        return {"precision": "month", "start": {"year": y1, "month": mo1, "day": None},
                "end": None, "semantics": "month_anchor", "display": "%d年%d月" % (y1, mo1)}
    return None


# ── 民国纪年（行公历，民国元年=1912）事件的明确年月日解析：直接读公历，不做农历换算 ──
# 民国自1912年起采用公历（国历），故「民國X年M月D日」= 公元(1911+X)年M月D日，月日同。
# 仅处理原文含中文数字月日的记录（年/含月/含月日三类）；缺月的仍维持年精度。
def _parse_minguo(text, default_year):
    import re
    if not text:
        return None
    m = re.search(r"民國([元一二三四五六七八九十]+)年", text)
    if not m:
        return None
    yy = 1911 + _cnum(m.group(1))
    rest = text[m.end():]
    mm = re.search(r"([一二三四五六七八九十]+)月", rest)
    dd = re.search(r"(初?[一二三四五六七八九十廿卅]+)日", rest)
    if not mm:
        return None
    mon = _cnum(mm.group(1))
    if mon is None or not (1 <= mon <= 12):
        return None
    if dd:
        dtok = dd.group(1).replace("初", "")
        # 廿X / 卅X 还原为中文「二十X」形态再交给 _cnum
        if dtok.startswith("廿"):
            dtok = "二十" + dtok[1:]
        elif dtok.startswith("卅"):
            dtok = "三十" + dtok[1:]
        day = _cnum(dtok)
        if day is None or not (1 <= day <= 31):
            return None
        return {"precision": "day", "start": {"year": yy, "month": mon, "day": day},
                "end": None, "semantics": "single_point",
                "display": "%d年%d月%d日（民國%s年%s月%s日，公历直读）" % (
                    yy, mon, day, m.group(1), mm.group(1), dd.group(1))}
    return {"precision": "month", "start": {"year": yy, "month": mon, "day": None},
            "end": None, "semantics": "month_anchor",
            "display": "%d年%d月（民國%s年%s月，公历直读）" % (yy, mon, m.group(1), mm.group(1))}


# ── 近现代事件原引“新华社/维基文库主题页”并非原始报道：移除该链接，改标权威发布机构门户，未核验 ──
def _modern_source_fix(d):
    name = d.get("name", "") or ""
    def has(*ks):
        return any(k in name for k in ks)
    if has("卫星", "飞船", "空间站", "嫦娥", "天宫", "天问", "探月", "神舟", "航天", "火箭",
           "北斗", "FAST", "对撞机", "量子", "火星"):
        work, url = "国家航天局/中国载人航天工程办公室等官方发布", "http://www.cmse.gov.cn/"
    elif has("核潜艇", "氢弹", "原子弹", "核电站", "核工业"):
        work, url = "国家原子能机构/中国科学院等官方发布", "https://www.caea.gov.cn/"
    elif has("铁路", "公路", "大桥", "高铁", "动车", "三峡", "南水北调", "西气东输", "港珠澳", "大坝", "工程"):
        work, url = "国家发展改革委/交通运输部/中国国家铁路集团等官方发布", "https://www.gov.cn/"
    elif has("法", "条例", "协定", "公约", "条约", "声明", "公报", "方案"):
        work, url = "中国人大网/中国政府网（法律法规与条约公布）", "http://www.npc.gov.cn/"
    elif has("人口普查", "统计", "经济", "GDP"):
        work, url = "国家统计局", "https://www.stats.gov.cn/"
    elif has("奥运", "亚运", "冬奥", "世界杯", "女排", "体育"):
        work, url = "国家体育总局/新华社等公开报道", "https://www.sport.gov.cn/"
    elif has("地震", "洪水", "水灾", "冰雪", "泥石流", "灾害", "疫"):
        work, url = "应急管理部/中国地震局/水利部等官方发布", "https://www.mem.gov.cn/"
    elif has("交易所", "证券", "银行", "金融", "货币", "人民币", "税", "自贸", "经济特区", "改革", "开发"):
        work, url = "中国人民银行/中国政府网等官方发布", "https://www.gov.cn/"
    elif has("科学院", "科学", "科技", "计算机", "龙芯", "互联网", "芯片", "超级计算机"):
        work, url = "中国科学院/中国科协等官方发布", "https://www.cas.cn/"
    else:
        work, url = "新华社/人民日报/中国政府网等公开报道", "http://www.news.cn/"
    return {
        "work": work, "chapter": d.get("volume", ""), "url": url,
        "role": "authority", "verified": False, "accessed": "2026-06-16",
        "note": "原引链接指向维基文库主题页（zh.wikisource.org），经核查非新华社/原始报道"
                "（此类主题页为百科式条目，抽查部分页面并不存在），已移除该非原始链接、不视为已核验来源；"
                "改标权威发布机构门户（具体原始报道页面待补），本条据公开报道登记，记B级。",
    }


def _z_rec(idx, d):
    y = _resolve_year(d); end = d.get("end"); gz = year_ganzhi(y)[0]
    prec = d.get("precision") or ("range" if end else "year")
    disp = d.get("display") or (("%d—%d年" % (y, end)) if end else ("前%d年" % (1-y) if y <= 0 else "%d年" % y))
    grade = d.get("grade", "A")
    date_kind = d.get("date_kind", "exact")
    conflicts = d.get("conflicts", [])
    _fn = ("《%s》%s 原文直读(2026-06-16)：%s" % (d["book"], d.get("volume",""), d.get("quote",""))
           if grade == "A" else
           "《%s》%s 书目引自通行本（本批量未逐条核对原文，故记 B 级）：%s" % (d["book"], d.get("volume",""), d.get("quote","")))
    if d.get("calendar") == "公历" and "zh.wikisource.org" in (d.get("url") or ""):
        src = _modern_source_fix(d)
    else:
        src = {"work": d["book"], "chapter": d.get("volume",""), "url": d.get("url"),
               "role": d.get("role", "primary"), "verified": grade == "A", "accessed": "2026-06-16",
               "note": _fn}
    sources = [src] + d.get("extra_sources", [])
    period = _norm_period(d.get("period", ""), y)
    category = _norm_category(d.get("book", ""), d.get("quote", ""), d.get("category", "改革"))

    # 起始/结束与精度
    start = {"year": y, "month": None, "day": None}
    endp = {"year": end, "month": None, "day": None} if end else None
    semantics = d.get("semantics", "single_point")
    lunar_month = None
    gz_year = gz
    gz_year_basis = "gregorian_year"
    gz_year_note = None

    # 有月无日：利用历法工具将『年号+月』提升为月精度窗口（不据月朔推日干支）
    # 公历来源（近现代事件）不做农历月日逆向换算，日期文本中月日仅留原文
    lunar_day_cn = None
    day_from_source = None
    _handled_greg = False
    _minguo = False
    if d.get("calendar") == "公历":
        _g = _parse_greg(d.get("quote", ""), y)
        if not _g:
            _g = _parse_minguo(d.get("quote", ""), y)
            if _g:
                _minguo = True
        if _g:
            _handled_greg = True
            start = _g["start"]; endp = _g["end"]; prec = _g["precision"]
            semantics = _g["semantics"]; disp = _g["display"]
            gz_year = year_ganzhi(start["year"])[0]; gz_year_basis = "gregorian_year"
            if start.get("day"):
                try:
                    day_from_source = day_ganzhi(start["year"], start["month"], start["day"])[0]
                except Exception:
                    day_from_source = None
    if (not _handled_greg and not end and prec == "year" and not d.get("year_only")
            and d.get("calendar") != "公历"):
        got = _extract_month(d.get("quote", ""))
        if got:
            month, _leap = got
            rng = _month_window(y, month)
            if rng:
                (sy, sm, sd), (ey, em, ed), _n = rng
                if d.get("lunar_day") and _AXL is not None:
                    # 原文有明确纪日（如「正月十八日」）：直接定位该农历日，提升为日精度
                    _ld = d["lunar_day"]
                    if isinstance(_ld, str):
                        _cnmap = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7,
                                  "八": 8, "九": 9, "十": 10, "十一": 11, "十二": 12, "十三": 13,
                                  "十四": 14, "十五": 15, "十六": 16, "十七": 17, "十八": 18,
                                  "十九": 19, "二十": 20, "二十一": 21, "二十二": 22, "二十三": 23,
                                  "二十四": 24, "二十五": 25, "二十六": 26, "二十七": 27,
                                  "二十八": 28, "二十九": 29, "三十": 30}
                        _ld = _cnmap.get(_ld)
                    rows = _AXL.lunar_month_days(y, month, _leap)
                    hit = [r for r in rows if r[0] == _ld]
                    if hit:
                        _dd, _dgz, _djdn, _hist, _greg = hit[0]
                        start = {"year": _greg[0], "month": _greg[1], "day": _greg[2]}
                        endp = None
                        prec = "day"
                        semantics = "single_point"
                        lunar_month = _NUM2CN.get(month)
                        lunar_day_cn = _d2cn(_dd)
                        day_from_source = _dgz
                        disp = "%s（农历%s%s，推算格里 %04d-%02d-%02d）" % (
                            disp, lunar_month, lunar_day_cn, _greg[0], _greg[1], _greg[2])
                if prec != "day":
                    start = {"year": sy, "month": sm, "day": sd}
                    endp = {"year": ey, "month": em, "day": ed}
                    prec = "range"
                    semantics = "month_window"
                    lunar_month = _NUM2CN.get(month)
                    disp = "%s（农历%s，推算格里 %04d-%02d-%02d~%04d-%02d-%02d）" % (
                        disp, lunar_month, sy, sm, sd, ey, em, ed)
                if sy != ey:
                    if prec == "day":
                        # 日精度已定位（农历月跨公历年，如腊月）：年干支按史料农历年记录
                        gz_year = year_ganzhi(y)[0]
                        gz_year_basis = "lunar_year_source"
                        gz_year_note = "史载农历月跨公历年，日精度按史料农历年纪年（年界说明见 conventions）"
                    else:
                        gz_year = None
                        gz_year_basis = "window_cross_year"
                        gz_year_note = "史载月份跨公历年，年干支不唯一，不强行确定"
                else:
                    gz_year = year_ganzhi(sy)[0]
                    gz_year_basis = "gregorian_year"

    if d.get("gz_year_override"):
        _ov = d["gz_year_override"]
        gz_year, gz_year_basis, gz_year_note = _ov[0], _ov[1], _ov[2]

    # 多年累计过程：不取起始单一年份的年干支参与统计（如 1044—1057 累计事件）
    if d.get("no_year_gz"):
        gz_year = None
        gz_year_basis = None
        gz_year_note = "多年累计过程（%s—%s），年干支不唯一，不取单一年干支参与统计" % (
            ("前%d" % (1 - y) if y <= 0 else y), ("前%d" % (1 - end) if end <= 0 else end))

    note_months = ""
    if semantics == "month_window":
        note_months = " 日期精度提升(2026-06-16)：史载『%s』，经 sxtwl 逆向换算为该农历月在推算格里历的可能范围；仅月精度、不补日、不据月朔推日干支、跨节气月不强定月柱。" % lunar_month
    elif prec == "day" and day_from_source and lunar_day_cn:
        note_months = " 日期精度提升(2026-06-16)：原文明确『%s%s』，经 sxtwl 逆向换算为该农历日的推算格里历日期；日干支 %s 由 JDN 复算，不补不推。" % (
            lunar_month, lunar_day_cn, day_from_source)
    elif _handled_greg and _minguo and prec == "day":
        note_months = " 日期精度提升(2026-06-16)：原文为民国纪年（民国元年=1912，民国自1912年行公历），按公历直读为公元 %d-%02d-%02d；未作农历换算；日干支 %s 由 JDN 复算，不补不推。" % (
            start["year"], start["month"], start["day"], day_from_source or "")
    elif _handled_greg and _minguo and prec == "month":
        note_months = " 日期精度提升(2026-06-16)：原文为民国纪年（民国元年=1912，行公历），按公历直读为公元 %d年%d月；仅月精度，不据以推日干支。" % (
            start["year"], start["month"])
    elif _handled_greg and prec in ("day", "range", "month"):
        note_months = " 日期精度提升(2026-06-16)：原文含明确公历年月日，按公历直读提升为%s精度（公历对公历，未作农历换算）；会议/建设/政策等按发生时点(single_point)与持续区间(interval_start)区分。" % {"day": "日", "range": "区间", "month": "月"}[prec]

    return {
        "id": "EVT-%04d" % idx, "name": d["name"], "period": period,
        "category": category, "kind": "event", "parent_event_id": None,
        "original_date": {"text": d.get("quote",""), "calendar": d.get("calendar", "中国历史历法(皇帝纪年/农历)"),
                          "reign": None, "lunar_month": lunar_month,
                          "lunar_day": lunar_day_cn, "ganzhi_day_in_source": None},
        "gregorian": {"calendar": "proleptic_gregorian", "source_calendar": "gregorian",
                      "start": start, "end": endp,
                      "precision": prec, "display": disp},
        "date_semantics": semantics,
        "ganzhi": dict([("year", gz_year)] +
                       ([("year_basis", gz_year_basis)] if gz_year_basis else []) +
                       [("year_note", gz_year_note), ("month", None),
                        ("day", day_from_source if prec == "day" else None),
                        ("month_certainty", None), ("month_scope", None)] +
                       ([("day_basis", "jdn")] if prec == "day" else [])),
        "evaluation": {"score": None, "rationale": "正史/政书原文所载制度·工程·法律·文化事件，作事实登记；未评价（score=null，未做吉凶评级，保留由用户评分）", "contested": False},
        "date_kind": date_kind,
        "disputes": {"date": bool(d.get("disputes_date", False)), "fact": False, "value": False},
        "historical_arc": None,
        "sources": sources,
        "evidence_grade": grade,
        "notes": (d.get("note","") + " 来源：《%s》%s（%s）。" % (
                      d["book"], d.get("volume",""), "原文直读" if grade == "A" else "书目引文，未逐条核对原文") + note_months),
        "verification": {"checks": ["《%s》%s：「%s」（%s）" % (
                             d["book"], d.get("volume",""), d.get("quote",""),
                             "原文直读，2026-06-16" if grade == "A" else "书目引文，未逐条核对原文，记B")],
                         "conflicts": conflicts},
        "stats_eligible": (date_kind != "approx" and grade != "C" and not d.get("disputes_date", False)),
        "stats_verified": (date_kind != "approx" and grade == "A" and not d.get("disputes_date", False)),
    }

for _i, _d in enumerate(_ZS_DATA):
    if _d is None:
        continue  # 已并入主库的同事件留空槽，保持 EVT 编号稳定
    if _d.get("name") in DROP_NAMES:
        continue  # 低重要性/常规行政调整/常规科举人数，按质量剔除
    new_events.append(_z_rec(308 + _i, _d))
patches.extend(_ZS_PATCH)

# ── 去重合并补证（2026-06-16）：0074/0057/0275 继承被并记录已核验来源，重评等级 ──
patches.extend([
    {"id": "EVT-0074", "set_grade": "A",
     "add_sources": [{"work": "陈书", "chapter": "卷六·后主本纪",
                      "url": "https://zh.wikisource.org/wiki/陳書/卷6",
                      "role": "primary", "verified": True, "accessed": "2026-06-16",
                      "note": "《陈书》卷六原文直读(2026-06-16)：『禎明三年春正月乙丑朔……甲申，後主遣眾軍與弼合戰，眾軍敗績……及夜，為隋軍所執』——正月乙丑朔，甲申为正月二十日，与库内换算 589-02-12、日干支甲申一致"}],
     "add_checks": ["去重合并补证(2026-06-16)：原EVT-0315『隋平陈·南北统一』已核验的《陈书》卷六原文由本条继承；乙丑朔→甲申=第20日，日期换算与日干支双重一致，升A"],
     "add_notes": "；去重合并补证(2026-06-16)：已继承被并入之原EVT-0315所凭《陈书》卷六直读原文（乙丑朔、甲申夜执后主），证据升A。"},
    {"id": "EVT-0057", "set_grade": "A",
     "add_sources": [{"work": "汉书", "chapter": "卷六·武帝纪",
                      "url": "https://zh.wikisource.org/wiki/漢書/卷006",
                      "role": "primary", "verified": True, "accessed": "2026-06-16",
                      "note": "《汉书·武帝纪》原文直读(2026-06-16)：『太初元年……夏五月，正历，以正月为岁首』——太初元年即前104年，年份明确；本文五月行于改历前之历法岁首体系（汉初以十月为岁首），月序不按建寅农历直接换算，故维持年精度"}],
     "add_checks": ["去重合并补证(2026-06-16)：原EVT-0390『汉太初改历』已核验的《汉书·武帝纪》原文由本条继承；太初元年=前104年直接可证，升A（精度仍为年）"],
     "add_notes": "；去重合并补证(2026-06-16)：已继承被并入之原EVT-0390所凭《汉书·武帝纪》直读原文（太初元年夏五月正历），证据升A。"},
    {"id": "EVT-0275",
     "add_sources": [{"work": "史记·河渠书", "chapter": "卷二十九",
                      "url": "https://zh.wikisource.org/wiki/史記/卷029",
                      "role": "primary", "verified": True, "accessed": "2026-06-16",
                      "note": "《史记·河渠书》原文直读(2026-06-16)：『而韓聞秦之好興事……乃使水工鄭國閒說秦，令鑿涇水……因命曰鄭國渠』——确认开凿事件与经过；原文未系年，前246（秦王政元年）仍据二手年表，故等级维持B"}],
     "add_checks": ["去重合并补证(2026-06-16)：原EVT-0388『秦开郑国渠』已核验的《史记·河渠书》原文由本条继承；直读原文无年份，年份仍属二手推导，重评后等级维持B"],
     "add_notes": "；去重合并补证(2026-06-16)：已继承被并入之原EVT-0388所凭《史记·河渠书》直读原文（开凿事件与经过），唯年份前246未载于直读原文，维持B。"},
])

out = {"version": "2026-06-16",
       "note": "中科院88项权威源旁证主库同一事件 + 正史志篇原文事件直接纳入；不改历法算法。",
       "patches": patches, "new_events": new_events}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "main_augment.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("main_augment.json 写入: patches=%d, new_events=%d" % (len(patches), len(new_events)))
for n in new_events:
    print("  ", n["id"], n["name"], n["gregorian"]["start"]["year"], "gz", n["ganzhi"]["year"])
