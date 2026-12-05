import io
import os
import re
from html.parser import HTMLParser

import requests

UA = {"User-Agent": "ganzhi-research/1.0"}


class T(HTMLParser):
    def __init__(self):
        super().__init__(); self.p = []; self.sk = 0
    def handle_starttag(self, t, a):
        if t in ("script", "style"): self.sk += 1
        if t in ("p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4"): self.p.append("\n")
    def handle_endtag(self, t):
        if t in ("script", "style") and self.sk: self.sk -= 1
        if t in ("p", "div", "li", "tr", "h1", "h2", "h3", "h4"): self.p.append("\n")
    def handle_data(self, d):
        if not self.sk: self.p.append(d)


def get(page):
    r = requests.get("https://zh.wikisource.org/w/api.php", params={
        "action": "parse", "page": page, "prop": "text",
        "format": "json", "formatversion": 2,
    }, headers=UA, timeout=90)
    r.raise_for_status()
    p = T(); p.feed(r.json()["parse"]["text"])
    x = "".join(p.p)
    x = re.sub(r"[ \t\u00a0]+", " ", x)
    x = re.sub(r"\n\s*\n+", "\n", x).strip()
    return x


def main():
    os.makedirs(r"research\原典库", exist_ok=True)
    for vol in ["卷19", "卷20", "卷21", "卷22"]:
        title = "黄帝内經素問 (四庫全書本)/" + vol
        try:
            x = get(title)
            out = r"research\原典库\素问_%s_20261205.txt" % vol
            io.open(out, "w", encoding="utf-8").write("<!-- source: " + title + " -->\n\n" + x)
            print(vol, len(x), out)
        except Exception as e:
            print(vol, "ERR", e)


if __name__ == "__main__":
    main()
