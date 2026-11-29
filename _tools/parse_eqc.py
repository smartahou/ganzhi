# -*- coding: utf-8 -*-
"""解析国家地震科学数据中心《中国历史地震目录》在线查询页服务端渲染的记录表。"""
import urllib.request, re, sys, ssl
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0"}
def get(url):
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=40, context=ctx).read().decode("utf-8", "replace")

url = sys.argv[1] if len(sys.argv) > 1 else "https://data.earthquake.cn/datashare/report.shtml?PAGEID=earthquake_lsdz"
html = get(url)
# 找到数据表：包含 "发震时刻" 表头
# 提取所有 <tr>...</tr>
rows = re.findall(r'<tr[^>]*>(.*?)</tr>', html, re.S)
print("tr count:", len(rows))
hits = 0
for tr in rows:
    cells = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)
    cells = [re.sub(r'<[^>]+>', '', c).replace('&nbsp;', ' ').strip() for c in cells]
    if any(re.match(r'^-\d+$', c) or re.match(r'^-?\d{1,7}$', c) for c in cells) and len(cells) >= 7:
        # 打印前 20 条
        print(cells)
        hits += 1
        if hits >= 25:
            break
print("data-ish rows:", hits)
