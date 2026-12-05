# -*- coding: utf-8 -*-
"""抓取知命书院《六壬断案》28章全文并合并（2026-12-05）。"""
import html
import io
import os
import re
import time

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "research", "原典库")
BASE = "https://shuyuan.zhiming.life/read/%E5%85%AD%E5%A3%AC%E6%96%AD%E6%A1%88/"
UA = {"User-Agent": "Mozilla/5.0 (research)"}


def strip_html(t):
    t = re.sub(r"<script.*?</script>", "", t, flags=re.S)
    t = re.sub(r"<style.*?</style>", "", t, flags=re.S)
    t = re.sub(r"<[^>]+>", "\n", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t\u00a0]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t.strip()


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    parts = []
    for i in range(28):
        url = BASE + str(i)
        r = requests.get(url, headers=UA, timeout=90)
        r.encoding = r.apparent_encoding or "utf-8"
        txt = strip_html(r.text)
        # 去掉页面导航：从第一个案例/弁言附近开始
        m = re.search(r"(弁言|邵彦和大六壬案例集|邵彥和大六壬案例集)", txt)
        if m:
            txt = txt[m.start():]
        # 去掉页脚
        for mark in ["同门典籍", "书院只讲学问", "© 知命书院"]:
            k = txt.find(mark)
            if k > 0:
                txt = txt[:k]
        parts.append(f"\n\n### CHAPTER {i}\n" + txt)
        print(i, r.status_code, len(txt))
        time.sleep(0.3)
    out = os.path.join(OUTDIR, "六壬断案_知命书院_28章_20261205.txt")
    with io.open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    print("wrote", out, "chars", sum(len(x) for x in parts))


if __name__ == "__main__":
    main()
