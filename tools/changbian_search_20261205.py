# -*- coding: utf-8 -*-
"""長編四庫本：择日相关检索（只取 search snippet，不逐卷下载）。"""
import io, json, os, re, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "changbian_search_20261205.json")
API = "https://zh.wikisource.org/w/api.php"
HDR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}

QUERIES = [
    ('明堂+擇日', 'insource:"明堂" insource:"擇日"'),
    ('山陵+擇日', 'insource:"山陵" insource:"擇日"'),
    ('冊命+擇日', 'insource:"冊命" insource:"擇日"'),
    ('權停+祭祀', 'insource:"權停" insource:"祭祀"'),
    ('改日+祭祀', 'insource:"改日" insource:"祭祀"'),
    ('涓日', 'insource:"涓日"'),
]

def api(params):
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HDR)
    return json.loads(urllib.request.urlopen(req, timeout=40).read().decode("utf-8"))

def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)

def main():
    out = []
    for name, q in QUERIES:
        for attempt in range(3):
            try:
                d = api({"action": "query", "list": "search", "srsearch": q,
                         "srlimit": 50, "format": "json", "formatversion": 2})
                break
            except Exception as e:
                print("retry", name, e)
                time.sleep(8)
        else:
            out.append({"query": name, "error": "failed"})
            continue
        hits = d.get("query", {}).get("search", [])
        rows = []
        for h in hits:
            t = h["title"]
            if not t.startswith("續資治通鑑長編 (四庫全書本)/卷"):
                continue
            rows.append({"title": t, "volume": t.rsplit("/卷", 1)[-1],
                         "snippet": strip_tags(h.get("snippet", ""))})
        out.append({"query": name, "srsearch": q, "total": d.get("query", {}).get("searchinfo", {}).get("totalhits"),
                    "hits": rows})
        print(name, "total", d.get("query", {}).get("searchinfo", {}).get("totalhits"), "kept", len(rows))
        time.sleep(6)
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump({"date": "2026-12-05", "source": "維基文庫長編四庫本 search snippets", "queries": out},
                  f, ensure_ascii=False, indent=1)
    print("wrote", OUT)

if __name__ == "__main__":
    main()
