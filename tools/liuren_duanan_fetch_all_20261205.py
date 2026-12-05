# -*- coding: utf-8 -*-
"""Fetch multiple ctext 六壬斷案 chapters/resources and save text."""
import io
import os
import re
from html.parser import HTMLParser

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "research", "原典库")
UA = {"User-Agent": "Mozilla/5.0 (research; one-page fetch)"}
IDS = ["130164", "991217", "484620", "435398"]


class T(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts = []; self.skip = 0
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"): self.skip += 1
        if tag in ("p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4"): self.parts.append("\n")
    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip: self.skip -= 1
        if tag in ("p", "div", "li", "tr", "h1", "h2", "h3", "h4"): self.parts.append("\n")
    def handle_data(self, data):
        if not self.skip: self.parts.append(data)


def main():
    for cid in IDS:
        # resource pages use res=; chapters use chapter=
        if cid == "130164":
            url = f"https://ctext.org/wiki.pl?if=gb&chapter={cid}"
        else:
            url = f"https://ctext.org/wiki.pl?if=gb&res={cid}"
        try:
            r = requests.get(url, headers=UA, timeout=90)
            r.encoding = r.apparent_encoding or "utf-8"
            p = T(); p.feed(r.text)
            txt = "".join(p.parts)
            txt = re.sub(r"[ \t\u00a0]+", " ", txt)
            txt = re.sub(r"\n\s*\n+", "\n", txt)
            out = os.path.join(OUTDIR, f"六壬断案_res{cid}_20261205.txt")
            with io.open(out, "w", encoding="utf-8") as f:
                f.write(txt)
            print(cid, r.status_code, len(r.text), len(txt), "cases", len(re.findall(r"^\d+）", txt, flags=re.M)))
        except Exception as e:
            print(cid, "ERR", e)


if __name__ == "__main__":
    main()
