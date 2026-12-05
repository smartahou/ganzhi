# -*- coding: utf-8 -*-
"""Wikisource search probe for independent historical sources."""
import json
import sys

import requests

UA = {"User-Agent": "ganzhi-research/1.0 (research; contact: none)"}


def search(q, limit=10):
    r = requests.get("https://zh.wikisource.org/w/api.php", params={
        "action": "query", "list": "search", "srsearch": q,
        "format": "json", "srlimit": limit,
    }, headers=UA, timeout=30)
    r.raise_for_status()
    d = r.json()
    out = []
    for x in d.get("query", {}).get("search", []):
        sn = x.get("snippet", "")
        sn = sn.replace('<span class="searchmatch">', "").replace("</span>", "")
        out.append({"title": x["title"], "snippet": sn, "size": x.get("size")})
    return out


def main():
    q = " ".join(sys.argv[1:]) or "明堂 擇日"
    rows = search(q)
    print(json.dumps({"query": q, "rows": rows}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
