# -*- coding: utf-8 -*-
"""Search zh.wikisource via API; list matching titles with size."""
import json, sys, urllib.request, urllib.parse

API = "https://zh.wikisource.org/w/api.php"
HDR = {"User-Agent": "ganzhi-research-bot/1.0"}

def search(term, limit=12):
    params = {
        "action": "query",
        "list": "search",
        "srsearch": term,
        "srlimit": str(limit),
        "srnamespace": "0",
        "format": "json",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HDR)
    data = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))
    return data.get("query", {}).get("search", [])

def main():
    for term in sys.argv[1:]:
        print(f"=== {term} ===")
        for r in search(term):
            print(f"  {r['title']}\tlen={r.get('size')}")
        print()

if __name__ == "__main__":
    main()
