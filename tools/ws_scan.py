# -*- coding: utf-8 -*-
"""一次性工具: 抓取维基文库正史原文, 检索干支日期串 (A级晋升核验用)"""
import hashlib
import os
import sys
import time
import urllib.parse
import urllib.request

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache")
UA = "GanzhiLabDataCheck/0.1 (research; local user)"


def fetch_ws(title):
    os.makedirs(CACHE, exist_ok=True)
    key = "ws_" + hashlib.md5(title.encode("utf-8")).hexdigest()
    path = os.path.join(CACHE, key + ".txt")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return f.read()
    url = "https://zh.wikisource.org/wiki/" + urllib.parse.quote(title) + "?action=raw"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            text = resp.read().decode("utf-8", "replace")
    except Exception as exc:  # noqa: BLE001
        return "__ERR__ %s" % exc
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    time.sleep(1.0)
    return text


def scan(title, gz):
    text = fetch_ws(title)
    if text.startswith("__ERR__"):
        print(title, "->", text[:80])
        return
    hits = []
    i = 0
    while True:
        i = text.find(gz, i)
        if i < 0:
            break
        hits.append(text[max(0, i - 40):i + 40].replace("\n", " "))
        i += 2
    print("==", title, "| 干支", gz, "命中", len(hits), "处")
    for h in hits[:5]:
        print("   …" + h + "…")


if __name__ == "__main__":
    title, gz = sys.argv[1], sys.argv[2]
    scan(title, gz)
