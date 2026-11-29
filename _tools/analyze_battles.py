# -*- coding: utf-8 -*-
import zipfile, re, html
path = '_tools/battles-master.xlsx'
z = zipfile.ZipFile(path)
raw = z.read('xl/worksheets/sheet2.xml').decode('utf-8', 'replace')
CELL_RE = re.compile(r'<c r="([A-Za-z]+)\d+"([^>]*)>(.*?)</c>', re.S)
ROWP_RE = re.compile(r'<row[^>]*r="(\d+)"[^>]*>(.*?)</row>', re.S)
def ct(attrs, inner):
    m = re.search(r'<t[^>]*>(.*?)</t>', inner, re.S)
    if m: return html.unescape(re.sub(r'<[^>]+>', '', m.group(1)))
    m = re.search(r'<v>(.*?)</v>', inner, re.S)
    return m.group(1) if m else ''
rows = {}
for rm in ROWP_RE.finditer(raw):
    r = int(rm.group(1)); d = {}
    for cm in CELL_RE.finditer(rm.group(2)):
        d[cm.group(1)] = ct(cm.group(2), cm.group(3))
    rows[r] = d
data = [rows[r] for r in sorted(rows) if r >= 16 and (rows[r].get('A') or '').strip()]
print("battle rows:", len(data))
# date formats
import collections
has_month = [d for d in data if '月' in (d.get('B') or '')]
has_day = [d for d in data if '日' in (d.get('B') or '') or re.search(r'[初廿卅]\d?', (d.get('B') or ''))]
print("Date containing '月':", len(has_month), " '日':", len(has_day))
print("sample dates:", [d.get('B') for d in data[:8]])
# duplicates by name
names = collections.Counter((d.get('A') or '').strip() for d in data)
dup = [(n,c) for n,c in names.items() if c>1]
print("unique names:", len(names), " dup names:", len(dup), " top dup:", dup[:5])
# era distribution
print("era sample:", collections.Counter(d.get('C') for d in data).most_common(8))
# confidence tiers
print("confidence:", collections.Counter((d.get('J') or '').strip() for d in data).most_common())
# how many BCE vs CE
print("前(BCE) count:", sum(1 for d in data if (d.get('B') or '').strip().startswith('前')))
