# -*- coding: utf-8 -*-
"""核验辅助：抓取维基文库 action=raw 纯原文，按句子切分，仅输出匹配关键词的上下文。

目的：在有限上下文内真实核对史籍原文，每次只保留命中句（含前后约 60 字），
不把整页塞进上下文。

用法：
  python tools/verify_helper.py "漢書/卷024上" "五銖|代田|元鼎|征和" [词2 ...]
"""
import sys
import io
import re
import urllib.request
import urllib.parse

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def fetch_raw(title, depth=0):
    url = "https://zh.wikisource.org/w/index.php?title=%s&action=raw" % urllib.parse.quote(title)
    req = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ganzhi-research/1.0"})
    text = urllib.request.urlopen(req, timeout=40).read().decode("utf-8")
    m = re.match(r"\s*#REDIRECT\s*\[\[([^\]]+)\]\]", text, re.IGNORECASE)
    if m and depth < 4:
        target = m.group(1).split("#")[0].strip()
        return fetch_raw(target, depth + 1)
    return text


def split_sentences(text):
    # 按常见中文标点切句，保留标点在句末
    parts = re.split(r"([。！？；\n])", text)
    out = []
    i = 0
    while i < len(parts):
        seg = parts[i]
        p = parts[i + 1] if i + 1 < len(parts) else ""
        if seg.strip() or p.strip():
            out.append((seg + p).strip())
        i += 2
    return [s for s in out if s.strip()]


def main():
    title = sys.argv[1]
    patterns = sys.argv[2:]
    text = fetch_raw(title)
    sents = split_sentences(text)
    joined = "\n".join(sents)
    found = 0
    MAX_TOTAL = 20
    MAX_PER_PAT = 2
    for pat in patterns:
        n_pat = 0
        for m in re.finditer(pat, joined):
            if found >= MAX_TOTAL or n_pat >= MAX_PER_PAT:
                break
            a = max(0, m.start() - 70)
            b = min(len(joined), m.end() + 70)
            print("[[%s]] ...%s..." % (pat, joined[a:b].replace("\n", " / ")))
            found += 1
            n_pat += 1
    print("---- matches_shown:", found, " sentences:", len(sents), " chars:", len(text))


if __name__ == "__main__":
    main()
