# -*- coding: utf-8 -*-
"""Probe zh.wikisource for existence/length of candidate classic titles.
Uses MediaWiki API to avoid downloading full pages. Read-only."""
import json, sys, urllib.request, urllib.parse

API = "https://zh.wikisource.org/w/api.php"
HDR = {"User-Agent": "ganzhi-research-bot/1.0 (academic; contact: local)"}

def query(titles):
    out = {}
    # API allows up to 50 titles per request
    for i in range(0, len(titles), 40):
        chunk = titles[i:i+40]
        params = {
            "action": "query",
            "prop": "info",
            "titles": "|".join(chunk),
            "format": "json",
            "redirects": "1",
        }
        url = API + "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers=HDR)
        data = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))
        q = data.get("query", {})
        pages = q.get("pages", {})
        norm = {}
        for r in q.get("redirects", []):
            norm[r["from"]] = r["to"]
        for pid, pg in pages.items():
            title = pg.get("title")
            out[title] = {
                "missing": "missing" in pg,
                "length": pg.get("length", 0),
                "pageid": pg.get("pageid"),
            }
    return out, norm

def main():
    titles = sys.argv[1:]
    if not titles:
        print("usage: python ws_probe.py TITLE [TITLE ...]")
        return
    res, norm = query(titles)
    for t in titles:
        tt = norm.get(t, t)
        info = res.get(tt)
        if info is None:
            print(f"{t}\t?redirect->{tt}\tNOTFOUND")
        else:
            status = "MISSING" if info["missing"] else f"OK len={info['length']} id={info['pageid']}"
            print(f"{t}\t{status}")

if __name__ == "__main__":
    main()
