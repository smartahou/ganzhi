# -*- coding: utf-8 -*-
"""Fetch Wikisource pages (raw wikitext) into research/原典库.
Saves both raw wikitext and a light-cleaned reading text, plus a metadata line
with title, canonical URL, oldid, byte length and fetch date.

Usage:
  python tools/ws_fetch.py "TITLE" [--subpage 1-12] [--out NAME]
  python tools/ws_fetch.py "六壬大全" --subpage 1-12 --out 六壬大全
  python tools/ws_fetch.py "遁甲演義" --out 遁甲演義
"""
import json, sys, os, re, time, datetime, urllib.request, urllib.parse

API = "https://zh.wikisource.org/w/api.php"
BASE = "https://zh.wikisource.org/wiki/"
HDR = {"User-Agent": "ganzhi-research-bot/1.0 (academic)"}
LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "原典库")
RAW = os.path.join(LIB, "_raw")

def safe(name):
    return re.sub(r'[\\/:*?"<>|\s]+', "_", name)

def api_get(params):
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HDR)
    return json.loads(urllib.request.urlopen(req, timeout=40).read().decode("utf-8"))

def get_oldid(title):
    try:
        d = api_get({"action":"query","prop":"revisions","titles":title,
                     "rvprop":"ids|timestamp|size","format":"json"})
        pages = d["query"]["pages"]
        for _, pg in pages.items():
            if "missing" in pg:
                return None
            rev = pg.get("revisions", [{}])[0]
            return rev
    except Exception as e:
        return {"error": str(e)}
    return None

def fetch_raw(title):
    url = BASE + urllib.parse.quote(title) + "?action=raw"
    req = urllib.request.Request(url, headers=HDR)
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8")

TEMPLATE_NAV = re.compile(r"\{\{[^{}]*\}\}")
def light_clean(wt):
    s = wt
    # remove templates iteratively (nav/infobox), keep nothing
    for _ in range(6):
        s2 = TEMPLATE_NAV.sub("", s)
        if s2 == s:
            break
        s = s2
    # wiki links [[a|b]] -> b ; [[a]] -> a
    s = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"\[\[([^\]]*)\]\]", r"\1", s)
    # external links [url text] -> text
    s = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", s)
    s = re.sub(r"\[https?://\S+\]", "", s)
    # bold/italic
    s = s.replace("'''", "").replace("''", "")
    # html tags
    s = re.sub(r"<[^>]+>", "", s)
    # headers == x == -> x
    s = re.sub(r"^=+\s*(.*?)\s*=+\s*$", r"\1", s, flags=re.M)
    # collapse >2 blank lines
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()

def save_one(title, outname=None, part=None):
    label = title if not part else f"{title}/{part}"
    rev = get_oldid(label)
    if rev is None:
        print(f"MISSING: {label}")
        return False
    try:
        wt = fetch_raw(label)
    except Exception as e:
        print(f"FETCHERR: {label}: {e}")
        return False
    base = safe(outname or title)
    if part:
        base = f"{base}__{safe(part)}"
    os.makedirs(RAW, exist_ok=True)
    with open(os.path.join(RAW, base + ".wikitext"), "w", encoding="utf-8") as f:
        f.write(wt)
    cleaned = light_clean(wt)
    oldid = (rev.get("revid") or rev.get("oldid")) if isinstance(rev, dict) else None
    ts = rev.get("timestamp") if isinstance(rev, dict) else None
    if rev is None:
        oldid = None; ts = None
    today = datetime.date.today().isoformat()
    header = (f"<!-- 原典库抓取记录\n"
              f"title: {label}\n"
              f"url: {BASE}{urllib.parse.quote(label)}\n"
              f"oldid: {oldid}\n"
              f"rev_timestamp: {ts}\n"
              f"raw_bytes: {len(wt.encode('utf-8'))}\n"
              f"fetch_date: {today}\n"
              f"source: zh.wikisource.org (CC BY-SA 4.0 / PD-old)\n"
              f"-->\n\n")
    with open(os.path.join(LIB, base + ".txt"), "w", encoding="utf-8") as f:
        f.write(header + cleaned)
    print(f"OK: {label}  oldid={oldid}  bytes={len(wt.encode('utf-8'))}  -> {base}.txt")
    return True

def parse_range(spec):
    # "1-12" -> ['1'..'12']; "09,14-19,21" -> list
    parts = []
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if "-" in chunk:
            a, b = chunk.split("-")
            a, b = a.strip(), b.strip()
            width = len(a)
            for i in range(int(a), int(b) + 1):
                parts.append(str(i).zfill(width))
        elif chunk:
            parts.append(chunk)
    return parts

def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return
    title = args[0]
    subpage = None
    outname = None
    i = 1
    while i < len(args):
        if args[i] == "--subpage":
            subpage = args[i+1]; i += 2
        elif args[i] == "--out":
            outname = args[i+1]; i += 2
        else:
            i += 1
    if subpage:
        parts = parse_range(subpage)
        ok = 0
        for p in parts:
            if save_one(title, outname, part=p):
                ok += 1
            time.sleep(0.4)
        print(f"DONE {ok}/{len(parts)} subpages of {title}")
    else:
        save_one(title, outname)

if __name__ == "__main__":
    main()
