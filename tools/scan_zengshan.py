# -*- coding: utf-8 -*-
import re, html
t = open("research/原典/增刪卜易_wikisource_rendered_20260616.html", encoding="utf-8", errors="ignore").read()
t = re.sub(r"<[^>]+>", "", t)
t = html.unescape(t)

def ctx(kw, n=2, w=150):
    idxs = [m.start() for m in re.finditer(re.escape(kw), t)]
    print("\n### %s  (%d hits)" % (kw, len(idxs)))
    for i in idxs[:n]:
        print("  …" + t[max(0, i-w):i+w].replace("\n", " ") + "…")

for kw in ["黃金策","易林補遺","卜筮正宗","卜筮全書","古法","覺子","野鶴曰",
           "貪合","絆","沖空","沖實","日破","暗動","月破","出空","填實","出月",
           "應期","主應","靜","生助"]:
    if kw in t:
        ctx(kw)
