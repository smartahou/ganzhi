# -*- coding: utf-8 -*-
"""《續資治通鑑長編》(四庫全書本) 择日/明堂/山陵/册命史料批量抽取。

只做资料获取与段落抽取，不做统计结论。
输出：research/changbian_zeri_corpus_20261205.json
"""
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "changbian_zeri_corpus_20261205.json")
API = "https://zh.wikisource.org/w/api.php"
HDR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}

TERMS = ["擇日", "涓日", "諏日", "卜日", "明堂", "山陵", "冊命", "權停", "改日", "神在"]
KEYWORDS = ["擇日", "涓日", "諏日", "卜日", "明堂", "山陵", "冊命", "權停", "改日", "神在", "大饗", "親祠", "有司擇"]


def api_get(params):
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HDR)
    for attempt in range(3):
        try:
            return json.loads(urllib.request.urlopen(req, timeout=40).read().decode("utf-8"))
        except Exception as e:
            if attempt == 2:
                raise
            time.sleep(1.5)


def search(term, limit=50, offset=0):
    d = api_get({"action": "query", "list": "search", "srsearch": 'insource:"%s"' % term,
                 "srlimit": limit, "sroffset": offset, "format": "json", "formatversion": 2})
    return d.get("query", {}).get("search", []), d.get("continue", {}).get("sroffset", 0)


def fetch_wikitext(title):
    d = api_get({"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main",
                 "titles": title, "format": "json", "formatversion": 2})
    pages = d.get("query", {}).get("pages", [])
    if not pages or "revisions" not in pages[0]:
        return None
    return pages[0]["revisions"][0]["slots"]["main"]["content"]


def clean(wt):
    s = wt
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"<ref[^>]*/>", "", s)
    s = re.sub(r"<onlyinclude>|</onlyinclude>|<poem>|</poem>|<noinclude>|</noinclude>", "", s)
    s = re.sub(r"</?[a-zA-Z][^>]*>", "", s)
    # 常用模板
    s = re.sub(r"\{\{YL\|([^}|]+)\}\}", r"\1", s)
    s = re.sub(r"\{\{\*\|([^}|]+)\}\}", r"\1", s)
    s = re.sub(r"\{\{SK anchor\|([^}|]+)\}\}", r"\1", s)
    s = re.sub(r"\{\{SK notes\|([^}]*)\}\}", r"（注：\1）", s)
    s = re.sub(r"\{\{SKchar\|\d+\}\}", "", s)
    s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = s.replace("　", " ")
    s = re.sub(r"[ \t]+", " ", s)
    return s


def paragraphs(text):
    text = text.replace("\r", "")
    parts = re.split(r"\n+", text)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        out.append(p)
    return out


def main():
    titles = {}
    for term in TERMS:
        off = 0
        for _ in range(4):
            hits, off = search(term, 50, off)
            for h in hits:
                t = h["title"]
                if t.startswith("續資治通鑑長編 (四庫全書本)/卷"):
                    titles.setdefault(t, set()).add(term)
            if not off:
                break
    print("candidate volumes", len(titles))
    rows = []
    for i, (title, terms) in enumerate(sorted(titles.items()), 1):
        try:
            wt = fetch_wikitext(title)
        except Exception as e:
            rows.append({"title": title, "error": repr(e), "terms": sorted(terms)})
            continue
        if wt is None:
            rows.append({"title": title, "error": "no_revision", "terms": sorted(terms)})
            continue
        text = clean(wt)
        ps = [p for p in paragraphs(text) if any(k in p for k in KEYWORDS)]
        vol = title.rsplit("/卷", 1)[-1]
        rows.append({"title": title, "volume": vol, "terms": sorted(terms),
                     "n_paragraphs": len(ps), "paragraphs": ps})
        print(i, title, "paras", len(ps))
        time.sleep(0.25)
    payload = {
        "meta": {
            "date": "2026-12-05",
            "source": "維基文庫《續資治通鑑長編 (四庫全書本)》via MediaWiki API",
            "terms": TERMS,
            "keywords": KEYWORDS,
            "note": "只抽含关键词的段落；未做句读/纪日换算；四庫本有转录讹字，重要条目须与影印本交叉核对。",
        },
        "n_volumes": len(rows),
        "volumes": rows,
    }
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print("wrote", OUT)
    n_paras = sum(len(r.get("paragraphs", [])) for r in rows)
    print("total paragraphs", n_paras)


if __name__ == "__main__":
    main()
