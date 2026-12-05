# -*- coding: utf-8 -*-
"""Fetch a Wikisource page wikitext and save a plain-ish text extract."""
import io
import json
import os
import re
import sys
from html.parser import HTMLParser

import requests

UA = {"User-Agent": "ganzhi-research/1.0 (research)"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "research", "原典库")


def fetch(title):
    r = requests.get("https://zh.wikisource.org/w/api.php", params={
        "action": "parse", "page": title, "prop": "wikitext",
        "format": "json", "formatversion": "2",
    }, headers=UA, timeout=60)
    r.raise_for_status()
    d = r.json()
    if "error" in d:
        raise RuntimeError(d["error"])
    return d["parse"]["wikitext"]


def fetch_rendered(title):
    r = requests.get("https://zh.wikisource.org/w/api.php", params={
        "action": "parse", "page": title, "prop": "text",
        "format": "json", "formatversion": "2",
    }, headers=UA, timeout=60)
    r.raise_for_status()
    d = r.json()
    if "error" in d:
        raise RuntimeError(d["error"])
    return d["parse"]["text"]


class _Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "sup"):
            self.skip += 1
        if tag in ("p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "sup") and self.skip:
            self.skip -= 1
        if tag in ("p", "div", "li", "tr", "h1", "h2", "h3", "h4"):
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def html_to_text(html):
    p = _Text(); p.feed(html)
    txt = "".join(p.parts)
    txt = re.sub(r"[ \t\u00a0]+", " ", txt)
    txt = re.sub(r"\n\s*\n+", "\n\n", txt)
    return txt.strip()


def clean(w):
    # 去除常见 wiki 标记，保留正文
    w = re.sub(r"<ref[^>]*>.*?</ref>", "", w, flags=re.S)
    w = re.sub(r"<ref[^>]*/>", "", w)
    w = re.sub(r"\{\{[^{}]*\}\}", "", w)
    w = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", w)
    w = re.sub(r"'''?", "", w)
    w = re.sub(r"^=+\s*(.*?)\s*=+$", r"\1", w, flags=re.M)
    w = re.sub(r"^[*#:;]+\s*", "", w, flags=re.M)
    w = re.sub(r"\n{3,}", "\n\n", w)
    return w.strip()


def main():
    title = sys.argv[1]
    outname = sys.argv[2] if len(sys.argv) > 2 else re.sub(r"[^\w\u4e00-\u9fff]+", "_", title) + ".txt"
    w = fetch(title)
    txt = clean(w)
    if len(txt) < 200:
        html = fetch_rendered(title)
        txt = html_to_text(html)
        mode = "rendered"
    else:
        mode = "wikitext"
    os.makedirs(OUTDIR, exist_ok=True)
    out = os.path.join(OUTDIR, outname)
    with io.open(out, "w", encoding="utf-8") as f:
        f.write(f"<!-- source: zh.wikisource.org / {title} (mode={mode}) -->\n\n")
        f.write(txt)
    print("title", title, "raw", len(w), "clean", len(txt), "mode", mode)
    print("wrote", out)


if __name__ == "__main__":
    main()
