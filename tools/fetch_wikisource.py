# -*- coding: utf-8 -*-
"""抓取维基文库正史“志”篇正文（action=parse 取 HTML→纯文本），保存到 _tools/ws/。
用法: python tools/fetch_wikisource.py "明史/卷078" ...   （不传参则抓默认清单）"""
import urllib.request, urllib.parse, ssl, json, os, re, sys, html
ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_tools", "ws")
os.makedirs(OUT, exist_ok=True)

DEFAULT = [
 "漢書/卷024上","漢書/卷024下",
 "新唐書/卷051","新唐書/卷052","新唐書/卷044","新唐書/卷046",
 "舊唐書/卷048","舊唐書/卷049","舊唐書/卷043",
 "宋史/卷173","宋史/卷174","宋史/卷155","宋史/卷161",
 "明史/卷077","明史/卷078","明史/卷069","明史/卷072",
 "元史/卷093","元史/卷081",
]

def strip_tags(s):
    s = re.sub(r'<style[\s\S]*?</style>', '', s)
    s = re.sub(r'<script[\s\S]*?</script>', '', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    s = re.sub(r'\n{2,}', '\n', s)
    return s

def fetch(title):
    u = "https://zh.wikisource.org/w/api.php?action=parse&page=" + urllib.parse.quote(title) + \
        "&prop=text&format=json&formatversion=2&redirects=1"
    r = urllib.request.Request(u, headers={'User-Agent':'ganzhi-research/1.0 (academic)'})
    b = urllib.request.urlopen(r, timeout=60, context=ctx).read()
    j = json.loads(b)
    if "error" in j:
        return None, j["error"].get("info","err")
    txt = strip_tags(j["parse"]["text"])
    return txt, None

def main(titles):
    for t in titles:
        try:
            txt, err = fetch(t)
            if err: print(t, "ERR", err); continue
            fn = os.path.join(OUT, t.replace("/","_")+".txt")
            open(fn, "w", encoding="utf-8").write(txt)
            print("%-16s OK %d chars -> %s" % (t, len(txt), os.path.basename(fn)))
        except Exception as e:
            print(t, "EXC", str(e)[:80])

if __name__ == "__main__":
    main(sys.argv[1:] if len(sys.argv) > 1 else DEFAULT)
