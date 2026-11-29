# -*- coding: utf-8 -*-
"""国家地震科学数据中心《中国历史地震目录》(顾功叙主编, 前1831–1969, M>=4.0)
在线查询页服务端渲染的「前 20 条」预览样本落库。
说明：完整目录为「协议共享」，需登录/签约，未开放批量下载；此处仅保存公开查询可见的前 20 条，
并记录字段/日期精度/历法口径/许可检查结论。年份宽度为按时间序推断，需以正式下载为准。
"""
import os, json, urllib.request, re, ssl, datetime
sysp = __import__("sys")
sysp.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ganzhi import year_ganzhi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "datasets", "quake_gujin")
RAW = os.path.join(OUT, "raw")
os.makedirs(RAW, exist_ok=True)

URL = "https://data.earthquake.cn/datashare/report.shtml?PAGEID=earthquake_lsdz"

# 已解析的前 20 条原始单元格（来自在线查询页服务端渲染表），作兜底
EMBEDDED = [
    ['1','-1831','117','06','36','18','--','0.0','','9'],
    ['2','-780','107','48','34','30','--','6.5','','9'],
    ['3','-280','108','48','34','24','--','5.0','VI','9'],
    ['4','-231','114','36','39','54','--','6.5','VIII','9'],
    ['5','-19302','103','54','35','24','--','6.5','','9'],
    ['6','-1860222','105','06','33','48','--','6.5','','9'],
    ['7','-1430610','110','06','32','06','--','5.0','VI','9'],
    ['8','-700601','119','00','36','18','--','7.0','IX','9'],
    ['9','-470417','104','42','34','54','--','6.5','IX','9'],
    ['10','-350711','109','00','34','24','--','5.0','','9'],
    ['11','-26','104','36','28','48','--','5.5','VII','9'],
    ['12','461023','112','30','33','00','--','6.5','VIII','9'],
    ['13','1280223','105','24','34','42','--','6.5','VIII','9'],
    ['14','1380301','103','30','35','48','--','6.75','IX','9'],
    ['15','14310','105','18','34','42','--','7.0','IX','9'],
    ['16','147','112','24','34','42','--','4.75','VI','9'],
    ['17','29407','116','48','32','36','--','5.5','VII','9'],
    ['18','29409','116','00','40','18','--','5.5','VII','9'],
    ['19','3190617','105','18','34','06','--','4.5','','9'],
    ['20','344','114','18','35','24','--','5.5','','9'],
]

def scrape_live():
    try:
        ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
        req = urllib.request.Request(URL, headers={"User-Agent":"Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=40, context=ctx).read().decode("utf-8","replace")
        rows = re.findall(r'<tr[^>]*>(.*?)</tr>', html, re.S)
        out=[]
        for tr in rows:
            cells=[re.sub(r'<[^>]+>','',c).replace('&nbsp;',' ').strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',tr,re.S)]
            # 按位置取值：序号|空|年月日|空|经|纬|深|震级|烈度|精确度|空
            if len(cells)>=10 and re.match(r'^\d+$',cells[0]) and re.match(r'^-?\d+$',cells[2] or ''):
                date=cells[2]; lonmm=cells[4]; latmm=cells[5]
                lm=re.match(r'(\d+)°(\d+)',lonmm); gm=re.match(r'(\d+)°(\d+)',latmm)
                out.append([cells[0],date,
                            lm.group(1) if lm else '', lm.group(2) if lm else '',
                            gm.group(1) if gm else '', gm.group(2) if gm else '',
                            cells[6] if len(cells)>6 else '--',
                            cells[7] if len(cells)>7 else '',
                            cells[8] if len(cells)>8 else '',
                            cells[9] if len(cells)>9 else ''])
        return out[:20] if out else None
    except Exception:
        return None

def parse_date(s, prev):
    """s: '-18302' 等；按时间序(严格递增)与月日合法性推断 split，返回 (year, month, day, precision)。"""
    neg = s.startswith('-')
    digits = s[1:] if neg else s
    cands = []
    # year-only
    y0 = int(('-' if neg else '')+digits)
    cands.append((y0, None, None))
    if len(digits) >= 3:
        # year + MM
        mm = digits[-2:]
        if mm.isdigit() and 1 <= int(mm) <= 12:
            yv = int(('-' if neg else '')+digits[:-2])
            cands.append((yv, int(mm), None))
        # year + MMDD
        if len(digits) >= 5:
            mmdd = digits[-4:]
            if mmdd.isdigit() and 1 <= int(mmdd[:2]) <= 12 and 1 <= int(mmdd[2:]) <= 31:
                yv = int(('-' if neg else '')+digits[:-4])
                cands.append((yv, int(mmdd[:2]), int(mmdd[2:])))
    # 过滤：年份范围；按时间序取 > prev 的最小 (year,month,day)
    def key(t):
        return (t[0], t[1] if t[1] else 0, t[2] if t[2] else 0)
    valid = [c for c in cands if -1831 <= c[0] <= 1969 and key(c) > key(prev)]
    if not valid:
        valid = cands
    best = min(valid, key=key)
    y,m,d = best
    prec = "day" if d else ("month" if m else "year")
    return y, m, d, prec

def main():
    live = scrape_live()
    rows = live if live else EMBEDDED
    raw_dump = {"source_url": URL, "fetched_utc": datetime.datetime.utcnow().isoformat()+"Z",
                "note": "在线查询页服务端渲染的前 20 条预览（完整目录为协议共享，未批量下载）",
                "rows": rows, "live_fetch": bool(live)}
    with open(os.path.join(RAW, "preview_first20.json"), "w", encoding="utf-8") as f:
        json.dump(raw_dump, f, ensure_ascii=False, indent=1)

    events = []
    prev = (-99999, 0, 0)
    prec_count = {"year":0,"month":0,"day":0}
    for i, r in enumerate(rows):
        seq, dstr = r[0], r[1]
        y, mo, dy, prec = parse_date(dstr, prev)
        prev = (y, mo or 0, dy or 0)
        prec_count[prec]+=1
        lon = None; lat = None
        try:
            lon = float(r[2]) + float(r[3])/60.0
        except: pass
        try:
            lat = float(r[4]) + float(r[5])/60.0
        except: pass
        eid = "GJDZ-%03d" % (i+1)
        # 历法：早期年份历法口径页面未明示（负年为公历回推）；标注为历法待确认
        cal_state = "unconfirmed" if (y < 1582) else "gregorian"
        gz_y = year_ganzhi(y)[0]
        rec = {
            "id": eid,
            "name": "历史地震(顾目预览第%s条)" % seq,
            "period": "古代—近现代", "category": "灾害", "kind": "event",
            "record_type": "earthquake_gujin",
            "original_date": {"calendar": "历法待确认" if y<1582 else "公历",
                              "text": dstr,
                              "note": "国家地震科学数据中心《中国历史地震目录》预览；日期精度逐条不同(年/年月/年月日)，年份宽度为按时间序推断"},
            "gregorian": {"precision": prec,
                          "start": {"year": y, "month": mo, "day": dy},
                          "end": None,
                          "source_calendar": cal_state,
                          "conversion_status": "pending_calendar" if y<1582 else "as_catalog",
                          "display": dstr},
            "ganzhi": {"year": gz_y, "month": None, "day": None, "year_basis": "gregorian_year"},
            "evaluation": {"score": 0, "rationale": "预览样本，不计评分"},
            "evidence_grade": "C",
            "date_kind": "exact" if prec=="day" else "approx",
            "stats_eligible": False,
            "sources": [{"work": "顾功叙主编《中国历史地震目录》(国家地震科学数据中心/中国地震台网中心)",
                         "url": URL, "role": "authority",
                         "note": "前1831–1969, M>=4.0, 协议共享; 引用规范:数据来源于中国地震台网中心 国家地震科学数据中心"}],
            "geo": {"lon": lon, "lat": lat},
            "magnitude": r[7], "intensity": r[8], "precision_code": r[9],
            "lon_min": r[3], "lat_min": r[5],
            "verification": {"checks": [], "conflicts": []},
        }
        events.append(rec)

    out = {"meta": {"dataset": "quake_gujin_preview", "version": "2026-06-16",
                    "counts": {"total": len(events)}, "scope": "仅公开查询前20条预览"},
           "events": events}
    with open(os.path.join(OUT, "gujin_preview.events.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    manifest = {
        "dataset": "quake_gujin_preview",
        "title": "中国历史地震目录（顾功叙主编）— 公开查询前20条预览样本",
        "version": "2026-06-16",
        "source_work": "顾功叙主编《中国历史地震目录》，前1831–1969，破坏性地震 M>=4.0",
        "provider": "国家地震科学数据中心 / 中国地震台网中心",
        "download_entry": "https://data.earthquake.cn/datashare/report.shtml?PAGEID=datasourcelist&dt=8a85efd754e7d6910154e7d691810000",
        "online_query": URL,
        "contact": "datashare@seis.ac.cn（庞老师）",
        "license": "协议共享：需供需双方联系签约后按协议获取与使用；引用规范「数据来源于中国地震台网中心 国家地震科学数据中心」",
        "count_discrepancy": "官方页面数量不一致：数据源页『数据量』5136、『数据摘要』5163、在线查询页『共6055条』；以正式下载为准（本环境未获批量下载，无法定稿）。",
        "download_status": "完整 5,163 条需登录/签约，本环境未开放批量下载；仅取得公开查询可见的前 20 条服务端渲染记录作预览样本。",
        "fields": ["序号","发震时刻(年月日)","发震时刻(时分秒)","经度(度-分)","纬度(度-分)","震源深度(km)","震级","烈度","精确度"],
        "date_precision": "逐条不同：仅年 / 年-月 / 年-月-日。公元前年份不加前导零，YYYYMMDD 宽度不固定（如 -1831 仅年、-19302≈前193年02月、-1860222≈前186年02月22日）；本样本按时间序 + 月日合法性推断拆分，需以正式下载字段为准。",
        "calendar_note": "历法口径：页面以『年月日，公元前为负』表达，未明示儒略/格里；早于1582年的年份按『历法待确认(unconfirmed)』处理，不预设儒略（与主库地震口径一致），日干支不计算。",
        "precision_code_note": "『精确度』列为编码，前20条统一为 9，页面未给释义（疑为精度等级码）。",
        "raw_file": "raw/preview_first20.json",
        "records": len(events),
    }
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("live_fetch =", bool(live))
    print("preview 记录数 =", len(events), "| 精度分布", prec_count)
    for e in events[:5]:
        print(" ", e["id"], e["original_date"]["text"], "->", e["gregorian"]["start"], e["gregorian"]["precision"], e["gregorian"]["source_calendar"])

if __name__ == "__main__":
    main()
