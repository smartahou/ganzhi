# -*- coding: utf-8 -*-
"""构建两个独立专题数据集：战争库、地震库。
- 复用主库 schema 的事件记录结构（标准化）。
- 保留原始数据于 datasets/*/raw/ 与来源/许可于 datasets/*/manifest.json。
- 不混入 300 条综合历史事件库（events.sample.json）。
- 复用 tools/ganzhi.py::validate_events 做结构自检。
质检要点：
  战争：纪年范围、世纪精度、传说纪年、战役/战争、重名。
  地震：历法口径（1582 前不无条件转换）、重复、主余震、地点/时间标准。
"""
import os, re, json, html, shutil, zipfile
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ganzhi import year_ganzhi, julian_to_jdn, jdn_to_gregorian

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DS = os.path.join(ROOT, "datasets")

def ensure(p):
    os.makedirs(p, exist_ok=True)

# ============ 战争库 ============
def build_war():
    raw_dir = os.path.join(DS, "war", "raw")
    ensure(raw_dir)
    src_xlsx = os.path.join(ROOT, "_tools", "battles-master.xlsx")
    dst_xlsx = os.path.join(raw_dir, "battles-master.xlsx")
    if os.path.exists(src_xlsx) and not os.path.exists(dst_xlsx):
        shutil.copy2(src_xlsx, dst_xlsx)

    z = zipfile.ZipFile(dst_xlsx)
    raw = z.read("xl/worksheets/sheet2.xml").decode("utf-8", "replace")
    CELL_RE = re.compile(r'<c r="([A-Za-z]+)\d+"([^>]*)>(.*?)</c>', re.S)
    ROWP_RE = re.compile(r'<row[^>]*r="(\d+)"[^>]*>(.*?)</row>', re.S)
    def ct(inner):
        m = re.search(r'<t[^>]*>(.*?)</t>', inner, re.S)
        if m:
            return html.unescape(re.sub(r'<[^>]+>', '', m.group(1)))
        m = re.search(r'<v>(.*?)</v>', inner, re.S)
        return m.group(1) if m else ""
    rows = {}
    for rm in ROWP_RE.finditer(raw):
        r = int(rm.group(1)); d = {}
        for cm in CELL_RE.finditer(rm.group(2)):
            d[cm.group(1)] = ct(cm.group(3))
        rows[r] = d

    def parse_year(txt):
        """返回 (start_year, end_year|None, kind, approx)。kind∈ year/century/range。"""
        txt = (txt or "").strip()
        if not txt:
            return None, None, "unknown", True
        m = re.match(r'^(约)?(前)?(\d+)\s*世纪', txt)
        if m:
            n = int(m.group(3))
            if m.group(2):
                return (1 - (n * 100 - 50)), None, "century", True
            return ((n - 1) * 100 + 50), None, "century", True
        # 前A-B年 / A-B年 区间
        m = re.match(r'^(约)?(前)?(\d+)\s*[-–~至]\s*(前)?(\d+)\s*年?$', txt)
        if m:
            a, b = int(m.group(3)), int(m.group(5))
            neg = m.group(2)
            ea = (1 - a if neg else a)
            eb = (1 - b if (neg or m.group(4)) else b)
            if ea > eb:
                ea, eb = eb, ea
            return ea, eb, "range", True
        m = re.match(r'^(约)?(前)?(\d+)\s*年', txt)
        if m:
            yy = int(m.group(3))
            return (1 - yy if m.group(2) else yy), None, "year", bool(m.group(1))
        m = re.match(r'^(约)?(前)?(\d{3,4})$', txt)  # 裸年份
        if m:
            yy = int(m.group(3))
            return (1 - yy if m.group(2) else yy), None, "year", bool(m.group(1))
        return None, None, "unknown", True

    events = []
    excluded = []
    name_seen = {}
    qc = {"total_rows": 0, "parsed": 0, "excluded_undated": 0,
          "century_level": 0, "legendary": 0, "bce": 0,
          "prec_year": 0, "confidence": {"high": 0, "medium": 0, "low": 0},
          "dup_name_groups": 0, "dup_name_records": 0}
    idx = 0
    for r in sorted(rows):
        if r < 16:
            continue
        d = rows[r]
        name = (d.get("A") or "").strip()
        if not name:
            continue
        qc["total_rows"] += 1
        yr, yr_end, prec, approx_yr = parse_year(d.get("B"))
        era = (d.get("C") or "").strip()
        is_legend = (era in ("传说",)) or ("Legendary" in (d.get("D") or ""))
        if yr is None:
            excluded.append({"name": name, "year_text": d.get("B"), "era": era})
            qc["excluded_undated"] += 1
            continue
        idx += 1
        eid = "WAR-%05d" % idx
        approx = approx_yr or is_legend or (prec in ("century", "range"))
        conf = (d.get("J") or "").strip().lower()
        qc["confidence"][conf] = qc["confidence"].get(conf, 0) + 1
        if prec == "century":
            qc["century_level"] += 1
        if prec == "range":
            qc["range_level"] = qc.get("range_level", 0) + 1
        if is_legend:
            qc["legendary"] += 1
        if yr <= 0:
            qc["bce"] += 1
        if prec == "year":
            qc["prec_year"] += 1
        name_seen.setdefault(name, []).append(eid)
        gz_y = year_ganzhi(yr)[0]
        grade = "B" if conf == "high" else "C"
        gprec = "range" if prec == "range" else "year"
        gend = ({"year": yr_end, "month": None, "day": None} if prec == "range" else None)
        rec = {
            "id": eid,
            "name": name,
            "period": era or "未分",
            "category": "战争",
            "kind": "event",
            "record_type": "battle",  # 战役/交战记录（《中国历代战争年表》为战役级）
            "original_date": {"calendar": "农历(中国历史历法)", "text": (d.get("B") or "").strip(),
                              "note": "中华帝国战事录/中国历代战争年表，年精度"},
            "gregorian": {"precision": gprec, "start": {"year": yr, "month": None, "day": None},
                          "end": gend, "source_calendar": "n/a-year-only",
                          "display": ("%s" % (d.get("B") or "").strip())},
            "ganzhi": {"year": gz_y, "month": None, "day": None, "year_basis": "gregorian_year"},
            "evaluation": {"score": 0, "rationale": "参考数据（战争年表），不计历史影响评分"},
            "evidence_grade": grade,
            "date_kind": "approx" if approx else "exact",
            "stats_eligible": (not approx and grade in ("A", "B")),
            "sources": [{"work": "中国历代战争年表(军事科学院编,解放军出版社,2003/2010)",
                         "url": "https://chinawarfare.pages.dev/", "role": "secondary",
                         "note": "中华帝国战事录 battles-master.xlsx"}],
            "geo": {"lon": d.get("H"), "lat": d.get("I")},
            "location_confidence": conf,
            "reign": d.get("E"), "book": d.get("F"), "page": d.get("G"),
            "verification": {"checks": [], "conflicts": []},
        }
        if prec == "century":
            rec["original_date"]["note"] += "；世纪级(近似中心年)"
        if is_legend:
            rec["original_date"]["note"] += "；传说时代(近似纪年)"
        events.append(rec)

    # 重名检测
    for nm, ids in name_seen.items():
        if len(ids) > 1:
            qc["dup_name_groups"] += 1
            qc["dup_name_records"] += len(ids)
            for eid in ids:
                for ev in events:
                    if ev["id"] == eid:
                        ev["possible_duplicate_name"] = True
                        ev["dup_name_count"] = len(ids)
    qc["imported"] = len(events)

    manifest = {
        "dataset": "war",
        "title": "中国战争专题库（中华帝国战事录 / 中国历代战争年表）",
        "version": "2026-06-16",
        "source_work": "中国人民解放军军事科学院编《中国历代战争年表》上/下卷，解放军出版社 2003/2010",
        "source_mirror": "https://chinawarfare.pages.dev/  (data/battles-master.xlsx)",
        "license": "For research and non-commercial use（研究+非商业，需署名）",
        "geocoding": "CHGIS V6（哈佛/复旦，2016）",
        "raw_file": "raw/battles-master.xlsx",
        "precision_note": "全为年/世纪精度；不含月/日，事件记录一律 precision=year，不补足月日。",
        "record_type_note": "《年表》所收为战役/交战(engagement)级记录，名目有时为战役名或军争事类；非全部等同现代'战争'。",
        "qc": qc,
        "fields": ["id","name","period","category","record_type","original_date","gregorian",
                   "ganzhi","evaluation","evidence_grade","date_kind","stats_eligible","sources",
                   "geo","location_confidence","reign","book","page"],
        "records": len(events),
    }
    out = {"meta": {"dataset": "war", "version": "2026-06-16", "counts": {"total": len(events)}},
           "events": events, "excluded_undated": excluded}
    with open(os.path.join(DS, "war", "war.events.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    with open(os.path.join(DS, "war", "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    return out, manifest

# ============ 地震库 ============
def build_quake():
    raw_dir = os.path.join(DS, "earthquake", "raw")
    ensure(raw_dir)
    items = []
    for p in ("noaa_cn_p1.json", "noaa_cn_p2.json"):
        sp = os.path.join(ROOT, "_tools", p)
        if os.path.exists(sp):
            shutil.copy2(sp, os.path.join(raw_dir, p))
            items += json.load(open(sp, encoding="utf-8"))["items"]

    qc = {"total": 0, "day": 0, "month": 0, "year": 0,
          "pre1582_julian": 0, "post1582_gregorian": 0,
          "duplicates": 0, "possible_aftershocks": 0}
    events = []
    # 先按时间排序，便于主余震/重复判定
    items_sorted = sorted([i for i in items if i.get("year")],
                          key=lambda x: (x["year"], x.get("month") or 0, x.get("day") or 0))
    qc["total"] = len(items_sorted)
    seen_key = {}
    prev_main = None
    for i in items_sorted:
        y, mo, dy = i.get("year"), i.get("month"), i.get("day")
        prec = "day" if (mo and dy) else ("month" if mo else "year")
        is_julian = y < 1582
        # 1582 前历法口径未经确认：不预设儒略，标记为 unconfirmed（历法待确认）
        cal = "unconfirmed" if is_julian else "gregorian"
        qc[prec] += 1
        if is_julian:
            qc["pre1582_julian"] += 1
        else:
            qc["post1582_gregorian"] += 1
        eid = "QUAKE-%04d" % (len(events) + 1)
        # 历法口径：1582 前为儒略历，**不无条件转换为格里历**；保留原始数值 + 标记。
        # 日干支仅在 1582 后（格里历）计算；1582 前日干支留空（儒略历日，须先定实日再算）。
        gz_day = None
        if (not is_julian) and prec == "day":
            from ganzhi import gregorian_to_jdn, day_ganzhi_by_jdn
            gz_day = day_ganzhi_by_jdn(gregorian_to_jdn(y, mo, dy))[0]
        gz_year = year_ganzhi(y)[0]
        loc = (i.get("locationName") or "").strip()
        rec = {
            "id": eid,
            "name": (loc + " 地震") if loc else "地震记录",
            "period": "近古—近现代" if y >= 1000 else "古代",
            "category": "灾害",
            "kind": "event",
            "record_type": "earthquake",
            "original_date": {"calendar": ("历法待确认" if is_julian else "公历"),
                              "text": "%d-%s-%s" % (y, mo or "", dy or ""),
                              "note": "NOAA/NCEI Significant Earthquake；%s" % ("1582 前历法口径未经确认(不预设儒略)" if is_julian else "格里口径")},
            "gregorian": {"precision": prec,
                          "start": {"year": y, "month": mo, "day": dy},
                          "end": None, "source_calendar": cal,
                          "conversion_status": ("pending_calendar" if is_julian else "as_catalog"),
                          "display": "%d年%s%s" % (y, ("%d月" % mo) if mo else "", ("%d日" % dy) if dy else "")},
            "ganzhi": {"year": gz_year, "month": None, "day": gz_day, "year_basis": "gregorian_year"},
            "evaluation": {"score": 0, "rationale": "参考数据（地震目录），不计评分"},
            "evidence_grade": "B" if (i.get("eqMagnitude") or i.get("intensity")) else "C",
            "date_kind": "exact",
            "stats_eligible": ((not is_julian) and prec == "day"),
            "sources": [{"work": "NOAA/NCEI Significant Earthquake Database",
                         "url": "https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes/earthquakes",
                         "role": "authority", "note": "HAZEL API 中国子集"}],
            "geo": {"lon": i.get("longitude"), "lat": i.get("latitude")},
            "magnitude": i.get("eqMagnitude"), "intensity": i.get("intensity"),
            "deaths": i.get("deaths") or i.get("deathsTotal"),
            "country": i.get("country"),
            "verification": {"checks": [], "conflicts": []},
        }
        # 重复判定（同 年月日+地点）
        key = (y, mo, dy, loc)
        if prec == "day" and key in seen_key:
            rec["possible_duplicate_of"] = seen_key[key]
            qc["duplicates"] += 1
        else:
            if prec == "day":
                seen_key[key] = eid
        # 主余震启发：同地点、60 天内、震级较小者标记为可能余震
        if prev_main and prec == "day" and prev_main.get("month"):
            try:
                dj = julian_to_jdn(y, mo, dy) - julian_to_jdn(prev_main["year"], prev_main["month"], prev_main["day"])
            except Exception:
                dj = 999
            if abs(dj) <= 60 and loc and loc == prev_main.get("loc") and (i.get("eqMagnitude") or 0) <= (prev_main.get("mag") or 0):
                rec["possible_aftershock_of"] = prev_main.get("id")
                qc["possible_aftershocks"] += 1
        # 更新主震跟踪（同地点较大震级）
        if prec == "day" and (i.get("eqMagnitude") or 0) >= 6.5:
            prev_main = {"year": y, "month": mo, "day": dy, "loc": loc,
                         "id": eid, "mag": i.get("eqMagnitude") or 0}
        events.append(rec)

    qc["imported"] = len(events)
    manifest = {
        "dataset": "earthquake",
        "title": "中国地震专题库（NOAA/NCEI Significant Earthquake, 中国 1000–1911）",
        "version": "2026-06-16",
        "source_work": "NOAA/NCEI Significant Earthquake Database (HAZEL API)",
        "source_url": "https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes/earthquakes",
        "tsunami_portal": "https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes/tsunamis/global-historical-data",
        "license": "US Government work / public domain（但需注意目录本身的历史口径问题）",
        "calendar_policy": "1582 年前记录的历法口径『未经确认』，**不预设为儒略历、不无条件批量转换为格里历**；source_calendar=unconfirmed，conversion_status=pending_calendar，日干支留空，待逐条查证具体历法并定实日后计算。1582 后为格里口径，日干支按 JDN 计算。",
        "qc_caveats": "NOAA 官方提示：历史目录可能存在儒略/格里混用、重复收录、记录密度不均。本库以启发式标记 possible_duplicate_of / possible_aftershock_of，需人工复核。",
        "raw_files": ["raw/noaa_cn_p1.json", "raw/noaa_cn_p2.json"],
        "qc": qc,
        "records": len(events),
    }
    out = {"meta": {"dataset": "earthquake", "version": "2026-06-16", "counts": {"total": len(events)}},
           "events": events}
    with open(os.path.join(DS, "earthquake", "earthquake.events.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    with open(os.path.join(DS, "earthquake", "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    return out, manifest


def main():
    war_out, war_m = build_war()
    qk_out, qk_m = build_quake()
    print("=== 战争库 ===")
    print(json.dumps(war_m["qc"], ensure_ascii=False))
    print("=== 地震库 ===")
    print(json.dumps(qk_m["qc"], ensure_ascii=False))
    # 复用主库校验
    from ganzhi import validate_events
    for name, data in (("战争库", war_out), ("地震库", qk_out)):
        rep = validate_events(data, verbose=False)
        if isinstance(rep, dict):
            errs = rep.get("errors", [])
        else:
            errs = []
        print("[%s] validate_events 错误数=%d" % (name, len(errs)))
        for e in errs[:5]:
            print("   ", e)

if __name__ == "__main__":
    main()
