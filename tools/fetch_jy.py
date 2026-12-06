import requests, pathlib, sys, re
from html.parser import HTMLParser
from collections import Counter

chapter = sys.argv[1]
url = f"https://shuyuan.zhiming.life/read/%E5%85%AD%E5%A3%AC%E9%9B%86%E5%BA%94%E9%92%A4/{chapter}"
r = requests.get(url, timeout=40, headers={"User-Agent": "Mozilla/5.0"})
print("status", r.status_code, "bytes", len(r.content), "final", r.url)
r.raise_for_status()
out = pathlib.Path("research/sealed") / f"jy{chapter}_raw.html"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_bytes(r.content)
print("saved", out)

class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.counter = Counter()
        self.candidates = []
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        cls = d.get("class", "")
        self.counter[tag] += 1
        self.stack.append((tag, cls, len(self.get_starttag_text() or "")))
        if any(x in cls for x in ["content", "chapter", "read", "article", "prose"]):
            self.candidates.append((tag, cls))
    def handle_endtag(self, tag):
        if self.stack:
            self.stack.pop()

p = P()
p.feed(r.text)
print("tags", p.counter.most_common(20))
print("candidates", p.candidates[:20])
