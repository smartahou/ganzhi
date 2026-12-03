# -*- coding: utf-8 -*-
"""Build research/原典库/manifest.json by scanning fetched files.
Parses the <!-- 原典库抓取记录 --> header, computes SHA256 of text and raw,
groups by work, and records counts. Read-only over library files."""
import os, re, json, hashlib, glob

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(HERE, "research", "原典库")
RAW = os.path.join(LIB, "_raw")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def parse_header(txt):
    m = re.match(r"<!--\s*原典库抓取记录\s*(.*?)-->", txt, re.S)
    meta = {}
    if m:
        for line in m.group(1).splitlines():
            line = line.strip()
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    return meta

def work_from_name(name):
    # e.g. 协纪辨方书__卷01.txt -> 协纪辨方书, part 卷01
    base = os.path.splitext(os.path.basename(name))[0]
    if "__" in base:
        w, p = base.split("__", 1)
        return w, p
    return base, None

entries = []
for path in sorted(glob.glob(os.path.join(LIB, "*.txt"))):
    name = os.path.basename(path)
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()
    meta = parse_header(txt)
    work, part = work_from_name(name)
    # raw file
    rawbase = os.path.splitext(name)[0] + ".wikitext"
    rawpath = os.path.join(RAW, rawbase)
    raw_sha = sha256_file(rawpath) if os.path.exists(rawpath) else None
    entries.append({
        "work": work,
        "part": part,
        "file": "research/原典库/" + name,
        "title": meta.get("title", work),
        "url": meta.get("url"),
        "oldid": meta.get("oldid"),
        "rev_timestamp": meta.get("rev_timestamp"),
        "raw_bytes": int(meta["raw_bytes"]) if meta.get("raw_bytes", "").isdigit() else None,
        "text_sha256": sha256_file(path),
        "raw_sha256": raw_sha,
    })

# Also include legacy curated .md / .txt classics that predate the fetch tool
legacy = []
for pat, work in [
    ("增刪卜易_暗動_旬空_六合_20260616.md", "增刪卜易(节录)"),
    ("三命通会_论十干化气_卷二_20260616.md", "三命通会(节录)"),
    ("奇门_烟波钓叟歌_维基文库.txt", "烟波钓叟歌"),
]:
    p = os.path.join(LIB, pat)
    if os.path.exists(p):
        legacy.append({
            "work": work,
            "file": "research/原典库/" + pat,
            "text_sha256": sha256_file(p),
        })

# group counts
works = {}
for e in entries:
    works.setdefault(e["work"], 0)
    works[e["work"]] += 1

manifest = {
    "library": "术数原典库",
    "generated": "2026-12-03",
    "method": ("zh.wikisource.org 抓取。同时保存 (a) 原始 wikitext 于 _raw/（忠实底本，"
               "保图表模板与异文），(b) 轻度清洗正文于 *.txt（可读）。每文登记 title/url/oldid/"
               "rev_timestamp/raw_bytes/text_sha256/raw_sha256，供复抓比对固定版本。"),
    "integrity": ("完整性：①页面存在且正文非空（长度远超导航样板）；②记录 oldid 固定版本；"
                  "③SHA256 校验。月表/立成等以图片呈现的单元格不含于 wikitext，需注意（见 coverage_notes）。"),
    "counts": {
        "works": len(works),
        "files": len(entries),
        "works_detail": works,
    },
    "entries": entries,
    "legacy_curated": legacy,
    "coverage_notes": [
        "协纪辨方书卷20-31（月表一至十二）在维基文库仅存极少文本（~4KB），因逐日宜忌为影印图像，非转录文本；本原/义例/辨訛/年表/日表/利用正文完整。",
        "六壬大全卷11-12、协纪部分卷 oldid 暂缺（页面最近修订未返回），正文已存，复抓可补齐。",
        "增删卜易仅取六合/暗动/旬空三章节录（legacy），全文未整取。",
    ],
}

out = os.path.join(LIB, "manifest.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

print("works:", len(works), "files:", len(entries))
for w, c in sorted(works.items()):
    print(f"  {w}: {c}")
print("legacy:", len(legacy))
print("->", out)
