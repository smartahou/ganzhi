# -*- coding: utf-8 -*-
"""Scientific Data 2026 新版中国地震目录 (M>=4.7, 2300 BC–2024 AD) 专题库构建。
来源: figshare 10.6084/m9.figshare.31054762 (CC BY 4.0)。
- 若本地存在完整 xlsx(_tools/sd_quake.xlsx 且为有效zip)，解析全量三表；
- 否则使用查看器样本(raw/preview_from_viewer.json)建"预览库"并记 download_status。
- 历法: 论文明确采用格里历(proleptic Gregorian)+北京时间；故可据此算日干支(无需儒略假设)。
- 区域: 含中国及邻区，按经纬粗判 china_core(73–135E,18–54N) vs adjacent(近似, 见manifest)。
"""
import os, json, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ganzhi import year_ganzhi, gregorian_to_jdn, day_ganzhi_by_jdn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "datasets", "quake_sd")
RAW = os.path.join(OUT, "raw")
os.makedirs(RAW, exist_ok=True)
XLSX = os.path.join(ROOT, "_tools", "sd_quake.xlsx")

def valid_xlsx(p):
    try:
        return zipfile.is_zipfile(p) and os.path.getsize(p) > 100000
    except Exception:
        return False

def read_xlsx(p):
    """极简 xlsx 解析：返回 {sheetname: [[cell,...],...]}。"""
    z = zipfile.ZipFile(p)
    # shared strings
    sst = []
    if "xl/sharedStrings.xml" in z.namelist():
        import html
        x = z.read("xl/sharedStrings.xml").decode("utf-8", "replace")
        for m in re.finditer(r"<si>(.*?)</si>", x, re.S):
            texts = re.findall(r"<t[^>]*>(.*?)</t>", m.group(1), re.S)
            sst.append(html.unescape("".join(texts)))
    # workbook sheet order
    wb = z.read("xl/workbook.xml").decode("utf-8", "replace")
    sheets = re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', wb)
    rels = z.read("xl/_rels/workbook.xml.rels").decode("utf-8", "replace")
    relmap = dict(re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', rels))
    result = {}
    for name, rid in sheets:
        tgt = relmap.get(rid, "")
        path = "xl/" + tgt.lstrip("/") if not tgt.startswith("xl/") else tgt
        if path not in z.namelist():
            cand = [n for n in z.namelist() if n.endswith(tgt.split("/")[-1])]
            if not cand:
                continue
            path = cand[0]
        sx = z.read(path).decode("utf-8", "replace")
        rows = []
        for rm in re.finditer(r"<row[^>]*>(.*?)</row>", sx, re.S):
            cells = []
            for cm in re.finditer(r'<c r="([A-Z]+)\d+"([^>]*)>(.*?)</c>', rm.group(1), re.S):
                attrs = cm.group(2); inner = cm.group(3)
                t = re.search(r't="([^"]+)"', attrs)
                v = re.search(r"<v>(.*?)</v>", inner, re.S)
                val = v.group(1) if v else ""
                if t and t.group(1) == "s" and val != "":
                    val = sst[int(val)] if int(val) < len(sst) else val
                else:
                    ist = re.search(r"<t[^>]*>(.*?)</t>", inner, re.S)
                    if ist: val = ist.group(1)
                cells.append((cm.group(1), val))
            rows.append(cells)
        result[name] = rows
    return result

def cell_map(rowcells):
    return {col: val for col, val in rowcells}

def parse_date(s):
    s = (s or "").strip()
    neg = False
    if s.upper().startswith("BC"):
        neg = True; s = s[2:].strip()
    parts = s.split(".")
    def num(x):
        x = x.strip()
        if x in ("--", "", "-"): return None
        try: return int(re.sub(r"[^0-9]", "", x) or 0) or None
        except Exception: return None
    y = num(parts[0]) if parts else None
    mo = num(parts[1]) if len(parts) > 1 else None
    dy = num(parts[2]) if len(parts) > 2 else None
    if y is None: return None
    astro = (1 - y) if neg else y
    prec = "day" if dy else ("month" if mo else "year")
    return astro, mo, dy, prec

def region_flag(lon, lat):
    try:
        lon = float(lon); lat = float(lat)
    except Exception:
        return "unknown"
    if 73 <= lon <= 135 and 18 <= lat <= 54:
        return "china_core_or_near"
    return "adjacent"

def make_event(eid, rec, cols):
    m = cell_map(rec) if isinstance(rec, list) and rec and isinstance(rec[0], tuple) else None
    return None

def build_events_from_rows(rows, cols, prefix):
    events = []
    for r in rows:
        # rows may be raw lists (preview) or [(col,val),...] (xlsx)
        if isinstance(r, list) and r and isinstance(r[0], tuple):
            d = cell_map(r)
        else:
            d = {cols[i]: (r[i] if i < len(r) else "") for i in range(len(cols))}
        date = d.get("Year.Month.Day", "")
        pd = parse_date(date)
        if not pd:
            continue
        astro, mo, dy, prec = pd
        lon = d.get("Longitude(°/E)"); lat = d.get("Latitude(°/N)")
        gz_y = year_ganzhi(astro)[0]
        gz_d = None
        if prec == "day":
            gz_d = day_ganzhi_by_jdn(gregorian_to_jdn(astro, mo, dy))[0]
        reg = region_flag(lon, lat)
        events.append({
            "id": "%s-%05d" % (prefix, len(events) + 1),
            "name": "地震(%s)" % date,
            "period": "古代" if astro < 1000 else "近古—近现代",
            "category": "灾害", "kind": "event", "record_type": "earthquake_sd",
            "original_date": {"calendar": "公历(proleptic Gregorian, 论文口径)",
                              "text": date, "note": "Scientific Data 2026；格里历+北京时间；--表示缺失"},
            "gregorian": {"precision": prec,
                          "start": {"year": astro, "month": mo, "day": dy}, "end": None,
                          "source_calendar": "gregorian", "conversion_status": "as_paper_gregorian",
                          "display": date},
            "ganzhi": {"year": gz_y, "month": None, "day": gz_d, "year_basis": "gregorian_year"},
            "evaluation": {"score": 0, "rationale": "参考地震目录，不计评分"},
            "evidence_grade": "B",
            "date_kind": "exact" if prec == "day" else "approx",
            "stats_eligible": (prec == "day"),
            "region": reg,
            "sources": [{"work": "Earthquake Catalog M>=4.7 (2300 BC–2024 AD) for China, Scientific Data 2026",
                         "url": "https://doi.org/10.6084/m9.figshare.31054762", "role": "authority",
                         "note": "CC BY 4.0；Source码见 Sources 表"}],
            "geo": {"lon": lon, "lat": lat},
            "magnitude": d.get("Magnitude"), "magnitude_type": d.get("Magnitude Type"),
            "depth": d.get("Depth"), "intensity": d.get("Epicentral Intensity"),
            "source_code": d.get("Source"), "hour_min_sec": d.get("Hour-Minute-Second"),
            "verification": {"checks": [], "conflicts": []},
        })
    return events

def main():
    had_full = valid_xlsx(XLSX)
    if had_full:
        sheets = read_xlsx(XLSX)
        # 找三表名
        names = list(sheets.keys())
        pre = None; post = None; src = None
        for nm in names:
            if re.search(r"Pre", nm, re.I): pre = nm
            elif re.search(r"Post", nm, re.I): post = nm
            elif re.search(r"Source", nm, re.I): src = nm
        # 取列名（第一行）
        def cols_of(nm):
            rows = sheets.get(nm, [])
            if not rows: return []
            first = [v for c, v in rows[0]]
            return first
        events = []
        for nm in (pre, post):
            if not nm: continue
            rows = sheets[nm]
            header = [v for c, v in rows[0]]
            events += build_events_from_rows(rows[1:], header, "SDQ")
        download_status = "full_download_OK"
        total_note = "全量解析"
    else:
        pv = json.load(open(os.path.join(RAW, "preview_from_viewer.json"), encoding="utf-8"))
        events = build_events_from_rows(pv["pre1900"], pv["columns_pre1900"], "SDQpre")
        events += build_events_from_rows(pv["post1900"], pv["columns_post1900"], "SDQpost")
        download_status = "region_blocked_preview_only"
        total_note = "仅查看器样本（Pre-1900 49 + Post-1900 11）。ndownloader 域在本网络全域403。"

    from collections import Counter
    prec_c = Counter(e["gregorian"]["precision"] for e in events)
    reg_c = Counter(e["region"] for e in events)
    out = {"meta": {"dataset": "quake_sd", "version": "2026-06-16",
                    "counts": {"total": len(events)}}, "events": events}
    with open(os.path.join(OUT, "sd.events.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    # 交叉核对：与 NOAA 地震库、顾目预览按 (年,月,日) 精确 + 经纬度(±0.5) 匹配，防重复计数/重复换历
    def datekey(e):
        s = e["gregorian"]["start"]
        return (s["year"], s["month"], s["day"])
    def close(a, b):
        try:
            return abs(float(a["geo"]["lon"]) - float(b["geo"]["lon"])) <= 0.5 and abs(float(a["geo"]["lat"]) - float(b["geo"]["lat"])) <= 0.5
        except Exception:
            return False
    noaa = json.load(open(os.path.join(ROOT, "datasets", "earthquake", "earthquake.events.json"), encoding="utf-8"))["events"]
    gi = json.load(open(os.path.join(ROOT, "datasets", "quake_gujin", "gujin_preview.events.json"), encoding="utf-8"))["events"]
    main_all = json.load(open(os.path.join(ROOT, "events.sample.json"), encoding="utf-8"))["events"]
    main_q = [e for e in main_all if ("震" in e.get("name", ""))]
    noaa_idx = {}
    for e in noaa:
        noaa_idx.setdefault(datekey(e), []).append(e)
    gi_idx = {}
    for e in gi:
        gi_idx.setdefault(datekey(e), []).append(e)
    main_idx = {}
    for e in main_q:
        main_idx.setdefault(datekey(e), []).append(e)
    crosswalk = []
    for e in events:
        if e["gregorian"]["precision"] != "day":
            continue
        k = datekey(e)
        for other, lib, idx in ((noaa, "earthquake", noaa_idx), (gi, "quake_gujin", gi_idx), (main_q, "main", main_idx)):
            for o in idx.get(k, []):
                if close(e, o):
                    crosswalk.append({"sd_id": e["id"], "library": lib, "library_id": o["id"],
                                      "match": "same_date_and_location(±0.5°)",
                                      "note": "疑似同一事件，统计时应去重、勿重复换历"})
    with open(os.path.join(OUT, "crosswalk.json"), "w", encoding="utf-8") as f:
        json.dump({"version": "2026-06-16", "count": len(crosswalk), "crosswalk": crosswalk}, f, ensure_ascii=False, indent=1)

    manifest = {
        "dataset": "quake_sd",
        "title": "新版中国强震目录 M≥4.7 (2300BC–2024AD) — Scientific Data 2026 专题库",
        "version": "2026-06-16",
        "citation": "An updated catalog of earthquakes with M≥4.7 from 2300 BC to 2024 AD for China's new seismic zonation map. Scientific Data (2026).",
        "paper": "https://pmc.ncbi.nlm.nih.gov/articles/PMC13736898/",
        "dataset_doi": "10.6084/m9.figshare.31054762",
        "dataset_url": "https://figshare.com/articles/dataset/Destructive_Earthquake_Catalog_2300_BC_2024_AD_for_China/31054762?file=67008989",
        "license": "CC BY 4.0",
        "stated_records": 16403,
        "stated_span": "2300 BC – 2024 AD (4,324 years), M≥4.7, 65°E–141°E, 3°N–57°N",
        "coverage_note": "覆盖中国及邻区；不能全部计为中国境内地震。本库以 region=china_core_or_near(73–135E,18–54N 粗判) vs adjacent 区分，属近似初筛，需人工校核。",
        "calendar": "论文明确采用格里历(proleptic Gregorian) + 北京时间；故日干支按格里历 JDN 计算（不涉儒略假设）。",
        "sheets": ["Catalog_Pre-1900", "Catalog_Post-1900", "Sources"],
        "fields_pre1900": ["ID","Source","Year.Month.Day","Hour-Minute-Second","Longitude(°/E)","Latitude(°/N)","Magnitude Type","Magnitude","Depth","Epicentral Intensity"],
        "fields_post1900": ["ID","Source","Year.Month.Day","Hour-Minute-Second","Longitude(°/E)","Latitude(°/N)","Magnitude Type","Magnitude","Depth","Epicentral Intensity","Macro-longitude","Macro-latitude"],
        "date_precision": "逐条不同：年 / 年.月 / 年.月.日；缺失以 '--' 标记（如 BC193.02.--）。",
        "missing_tokens": {"date":"--", "time":"00-00-00.0", "depth":"0(历史常缺)", "intensity":"0 或 '≥Ⅸ'"},
        "download_status": download_status,
        "download_note": "figshare ndownloader 域在本网络(含真实浏览器)全域返回 403（区域封锁）；已核对元数据/许可/字段/精度/缺失/历法，并以查看器样本建预览库。可在可访问网络重跑本脚本解析全量 16,403 条。",
        "qc": {"imported": len(events), "precision": dict(prec_c), "region": dict(reg_c),
               "crosswalk_hits": len(crosswalk)},
        "raw_file": "raw/preview_from_viewer.json",
    }
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("full_xlsx:", had_full, "| events:", len(events), "| precision:", dict(prec_c), "| region:", dict(reg_c), "| crosswalk:", len(crosswalk))

if __name__ == "__main__":
    main()
