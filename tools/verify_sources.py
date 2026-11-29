# -*- coding: utf-8 -*-
"""
来源自动核对: 对 events.sample.json 中 verified=False 的维基百科来源,
抓取其页面原文(wikitext), 检索事件日期串是否真实出现。

- 核对通过: source.verified = True, note/checks 追加核对记录
- 未检出: 保持 verified=False, checks 追加待人工复核警告
- 结果汇总写入 tools/sources_check.json
- 页面原文缓存于 tools/cache/ (可离线重跑)

用法: python tools/verify_sources.py
"""

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ganzhi import gregorian_to_jdn, jdn_to_julian  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA = os.path.join(ROOT, "events.sample.json")
REPORT = os.path.join(ROOT, "tools", "sources_check.json")
CACHE = os.path.join(ROOT, "tools", "cache")
API = "https://zh.wikipedia.org/w/api.php"
UA = "GanzhiLabDataCheck/0.1 (research; contact: local user)"


def fetch_wikitext(title):
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.md5(title.encode("utf-8")).hexdigest()
    path = os.path.join(CACHE, key + ".txt")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return f.read()
    params = {
        "action": "query", "prop": "revisions", "rvprop": "content",
        "rvslots": "main", "format": "json", "redirects": "1",
        "titles": title,
    }
    url = API + "?" + urllib.parse.urlencode(params)
    last_exc = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.load(resp)
            pages = data.get("query", {}).get("pages", {})
            found_text = None
            for page in pages.values():
                if "missing" in page:
                    return None
                revs = page.get("revisions", [])
                if revs:
                    slots = revs[0].get("slots", {})
                    if "main" in slots:
                        found_text = slots["main"].get("*", "")
                    else:
                        found_text = revs[0].get("*", "")
                    break
            if found_text is None:
                return None
            with open(path, "w", encoding="utf-8") as f:
                f.write(found_text)
            return found_text
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code == 429:
                time.sleep(10 * (attempt + 1))
            else:
                time.sleep(3)
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            time.sleep(3)
    raise last_exc


def disp_year(y):
    return ("前%d" % (1 - y)) if y <= 0 else str(y)


def date_tokens(ev):
    """返回该事件应在来源中出现的日期串组: [(label, [candidates...]), ...]
    每组至少命中一个候选串才算通过。

    注意: 1582年前的来源日期按儒略历记录, 维基百科原文写的是儒略历日期,
    因此须把已换算的格里历日期反推回儒略历再检索。
    区间终点日期也接受“至D日”“－D日”等区间表述。
    """
    g = ev["gregorian"]
    julian_src = g.get("source_calendar") == "julian"
    groups = []
    for key in ("start", "end"):
        d = g.get(key)
        if not d:
            continue
        if d["month"] is None:
            groups.append((disp_year(d["year"]) + "年", [disp_year(d["year"]) + "年"]))
        elif d["day"] is None:
            tok = "%s年%d月" % (disp_year(d["year"]), d["month"])
            groups.append((tok, [tok]))
        else:
            if julian_src:
                jdn = gregorian_to_jdn(d["year"], d["month"], d["day"])
                _, m, dd = jdn_to_julian(jdn)
            else:
                m, dd = d["month"], d["day"]
            cands = ["%d月%d日" % (m, dd)]
            if key == "end":
                cands += ["至%d日" % dd, "－%d日" % dd, "—%d日" % dd, "-%d日" % dd]
            groups.append(("%d月%d日" % (m, dd), cands))
    return groups


def title_from_url(url):
    prefix = "https://zh.wikipedia.org/wiki/"
    if not url.startswith(prefix):
        return None
    return urllib.parse.unquote(url[len(prefix):])


def main():
    with open(DATA, encoding="utf-8") as f:
        data = json.load(f)
    events = data["events"]

    report = {"checked": 0, "verified": 0, "failed": [], "details": []}
    pages_cache = {}

    for ev in events:
        groups = date_tokens(ev)
        for src in ev["sources"]:
            if src.get("verified"):
                continue
            title = title_from_url(src.get("url", ""))
            if not title:
                continue
            report["checked"] += 1
            if title not in pages_cache:
                cached_before = os.path.exists(
                    os.path.join(CACHE, hashlib.md5(title.encode("utf-8")).hexdigest() + ".txt"))
                try:
                    pages_cache[title] = fetch_wikitext(title)
                    if not cached_before:
                        time.sleep(1.2)
                except Exception as exc:  # noqa: BLE001
                    pages_cache[title] = ("__ERROR__", str(exc))
            text = pages_cache[title]

            entry = {"event": ev["id"], "title": title,
                     "tokens": [label for label, _ in groups]}
            if text is None:
                entry["status"] = "page_missing"
            elif isinstance(text, tuple) and text[0] == "__ERROR__":
                entry["status"] = "fetch_error"
                entry["error"] = text[1]
            else:
                missing = [label for label, cands in groups
                           if not any(c in text for c in cands)]
                entry["status"] = "verified" if not missing else "token_missing"
                entry["missing"] = missing

            if entry["status"] == "verified":
                src["verified"] = True
                found = "、".join("“%s”" % label for label, _ in groups)
                src["note"] = "条目原文含日期串%s(自动核对)" % found
                ev["verification"]["checks"].append(
                    "源文核对(自动)：维基百科·%s原文含%s" % (title, found))
                report["verified"] += 1
            else:
                miss = "、".join("“%s”" % t for t in entry.get("missing", entry["tokens"]))
                ev["verification"]["checks"].append(
                    "⚠ 自动核对未通过(%s)：条目·%s 未检出日期串%s，待人工复核"
                    % (entry["status"], title, miss))
                report["failed"].append({"event": ev["id"], "title": title,
                                         "status": entry["status"],
                                         "missing": entry.get("missing")})
            report["details"].append(entry)

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print("自动核对来源数: %d, 通过: %d, 未通过: %d"
          % (report["checked"], report["verified"], len(report["failed"])))
    for item in report["failed"]:
        print("  ✗ %s %s (%s) 未检出: %s" % (
            item["event"], item["title"], item["status"], item.get("missing")))
    print("报告: %s" % os.path.abspath(REPORT))


if __name__ == "__main__":
    sys.exit(main())
