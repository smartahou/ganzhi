import pathlib, re, sys, html
from html.parser import HTMLParser

chapter = sys.argv[1]
raw = pathlib.Path(f"research/sealed/jy{chapter}_raw.html").read_text(encoding="utf-8", errors="ignore")

class ArticleParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_article = 0
        self.in_p = 0
        self.buf = []
        self.paras = []
    def handle_starttag(self, tag, attrs):
        if tag == "article":
            self.in_article += 1
        if self.in_article and tag == "p":
            self.in_p += 1
            self.buf = []
    def handle_endtag(self, tag):
        if tag == "p" and self.in_p:
            txt = re.sub(r"\s+", " ", "".join(self.buf)).strip()
            self.paras.append(txt)
            self.in_p -= 1
        if tag == "article" and self.in_article:
            self.in_article -= 1
    def handle_data(self, data):
        if self.in_p:
            self.buf.append(data)

p = ArticleParser()
p.feed(raw)
print("paras", len(p.paras))
for i, t in enumerate(p.paras):
    date = bool(re.search(r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]年", t))
    matter = any(x in t for x in ["占", "问", "為", "为"])
    judge = any(x in t for x in ["曰", "断", "應", "应", "果", "後", "后"])
    print(i, len(t), "D" if date else "-", "M" if matter else "-", "J" if judge else "-")
