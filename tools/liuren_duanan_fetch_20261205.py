# -*- coding: utf-8 -*-
"""抓取 ctext《六壬断案》全文并抽取邵彦和案例（2026-12-05）。"""
import io
import os
import re
from html.parser import HTMLParser

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "research", "原典库")
URL = "https://ctext.org/wiki.pl?chapter=130164&if=gb"
UA = {"User-Agent": "Mozilla/5.0 (research; one-page fetch)"}


class T(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        if tag in ("p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1
        if tag in ("p", "div", "li", "tr", "h1", "h2", "h3", "h4"):
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def main():
    r = requests.get(URL, headers=UA, timeout=90)
    r.raise_for_status()
    r.encoding = r.apparent_encoding or "utf-8"
    os.makedirs(OUTDIR, exist_ok=True)
    html_path = os.path.join(OUTDIR, "六壬断案_ctext_130164_20261205.html")
    with io.open(html_path, "w", encoding="utf-8") as f:
        f.write(r.text)
    p = T(); p.feed(r.text)
    txt = "".join(p.parts)
    txt = re.sub(r"[ \t\u00a0]+", " ", txt)
    txt = re.sub(r"\n\s*\n+", "\n", txt)
    # 去掉 ctext 导航：从“六壬斷案”正文开始，到 URN 结束
    a = txt.find("《六壬斷案》")
    b = txt.find("[URN]")
    if a >= 0 and b > a:
        txt = txt[a:b]
    out = os.path.join(OUTDIR, "六壬断案_全文_20261205.txt")
    with io.open(out, "w", encoding="utf-8") as f:
        f.write(txt)
    print("html", len(r.text), "text", len(txt))
    print("wrote", html_path)
    print("wrote", out)


if __name__ == "__main__":
    main()
