# -*- coding: utf-8 -*-
"""小规模导入测试：把两份成熟数据映射为库内 schema 子集，写入 _tools 暂存（不混入正本），
并与现有 events.sample.json 做交叠比对。"""
import json, re, zipfile, html, io, sys
sys.path.insert(0, 'tools')
from ganzhi import julian_to_proleptic_gregorian

def astro_year(y):  # 天文年编号
    return y

# ---------- 1) 中华帝国战事录 ----------
z = zipfile.ZipFile('_tools/battles-master.xlsx')
raw = z.read('xl/worksheets/sheet2.xml').decode('utf-8', 'replace')
CELL_RE = re.compile(r'<c r="([A-Za-z]+)\d+"([^>]*)>(.*?)</c>', re.S)
ROWP_RE = re.compile(r'<row[^>]*r="(\d+)"[^>]*>(.*?)</row>', re.S)
def ct(inner):
    m = re.search(r'<t[^>]*>(.*?)</t>', inner, re.S)
    if m: return html.unescape(re.sub(r'<[^>]+>', '', m.group(1)))
    m = re.search(r'<v>(.*?)</v>', inner, re.S)
    return m.group(1) if m else ''
rows = {}
for rm in ROWP_RE.finditer(raw):
    r = int(rm.group(1)); d = {}
    for cm in CELL_RE.finditer(rm.group(2)):
        d[cm.group(1)] = ct(cm.group(3))
    rows[r] = d

def parse_year(txt):
    txt = (txt or '').strip()
    if '世纪' in txt:
        return None, 'approximate'   # 世纪级，近似
    m = re.match(r'^(前)?(\d+)\s*年', txt)
    if not m:
        return None, 'unknown'
    yy = int(m.group(2))
    if m.group(1):
        return 1 - yy, 'year'        # 前N -> 天文年 1-N
    return yy, 'year'

cw = []
for r in sorted(rows):
    if r < 16: continue
    d = rows[r]
    name = (d.get('A') or '').strip()
    if not name: continue
    yr, prec = parse_year(d.get('B'))
    cw.append({
        "name": name, "year_text": d.get('B'), "year_astro": yr, "date_precision": prec,
        "era": d.get('C'), "era_en": d.get('D'), "reign": d.get('E'),
        "book": d.get('F'), "page": d.get('G'),
        "lon": d.get('H'), "lat": d.get('I'), "confidence": d.get('J'),
        "source_work": "中国历代战争年表(军事科学院编, 解放军出版社 2003/2010)",
        "license": "research and non-commercial use",
    })
json.dump({"dataset": "中华帝国战事录/中国历代战争年表", "count": len(cw), "records": cw},
          io.open('_tools/import_test_chinawarfare.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

# ---------- 2) NOAA 地震（中国 1000-1911） ----------
items = []
for p in ('_tools/noaa_cn_p1.json', '_tools/noaa_cn_p2.json'):
    items += json.load(open(p, encoding='utf-8'))['items']
noaa = []
for i in items:
    y, mo, dy = i.get('year'), i.get('month'), i.get('day')
    prec = 'day' if (mo and dy) else ('month' if mo else 'year')
    g = None
    if y and y < 1582 and mo and dy:
        gy, gm, gd = julian_to_proleptic_gregorian(y, mo, dy)
        g = (gy, gm, gd)
    else:
        g = (y, mo, dy)
    noaa.append({
        "year": y, "month": mo, "day": dy, "date_precision": prec,
        "source_calendar": ("julian" if y < 1582 else "gregorian"),
        "gregorian": {"year": g[0], "month": g[1], "day": g[2]} if (mo and dy) else {"year": y, "month": mo, "day": dy},
        "location": i.get('locationName'), "lat": i.get('latitude'), "lon": i.get('longitude'),
        "magnitude": i.get('eqMagnitude'), "intensity": i.get('intensity'),
        "deaths": i.get('deaths') or i.get('deathsTotal'),
        "source_work": "NOAA/NCEI Significant Earthquake Database",
        "license": "US Government work / public domain",
    })
json.dump({"dataset": "NOAA Significant Earthquake (China 1000-1911)", "count": len(noaa), "records": noaa},
          io.open('_tools/import_test_noaa.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------- 3) 与正本交叠比对 ----------
d = json.load(open('events.sample.json', encoding='utf-8'))
evs = d['events']
# 灾害类事件（earthquake）按年匹配 NOAA
def e_year(e): return e['gregorian']['start']['year']
quake_evs = [e for e in evs if e['category'] == '灾害']
print("== NOAA 交叠（灾害类，按近邻年匹配）==")
for e in quake_evs:
    ey = e_year(e)
    cands = [n for n in noaa if n['year'] and abs(n['year'] - ey) <= 1 and ('CHINA' in (n['location'] or ''))]
    if cands:
        for c in cands[:2]:
            print("  %s %s(%d) <-> NOAA %s-%s-%s %s 格里%s" % (
                e['id'], e['name'], ey, c['year'], c['month'], c['day'], c['date_precision'], c['gregorian']))
# 战争类按名称/年 粗匹配
print("== 中华帝国战事录 交叠（战争类抽样，按年±1）==")
war_evs = [e for e in evs if e['category'] == '战争']
print("  库内战争类事件:", len(war_evs), " / 战事录记录:", len(cw))
print("writing staging files done")
