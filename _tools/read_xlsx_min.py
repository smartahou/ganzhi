# -*- coding: utf-8 -*-
"""极简 xlsx 读取器（支持 inlineStr / v / sharedStrings）。"""
import zipfile, re, sys

path = sys.argv[1] if len(sys.argv) > 1 else '_tools/battles-master.xlsx'
sheet = sys.argv[2] if len(sys.argv) > 2 else 'xl/worksheets/sheet2.xml'
dumpr = int(sys.argv[3]) if len(sys.argv) > 3 else 4
z = zipfile.ZipFile(path)

sst = []
try:
    raw = z.read('xl/sharedStrings.xml').decode('utf-8', 'replace')
    for m in re.finditer(r'<t[^>]*>(.*?)</t>', raw, re.S):
        sst.append(re.sub(r'<[^>]+>', '', m.group(1)))
except KeyError:
    pass

CELL_RE = re.compile(r'<c r="([A-Za-z]+)\d+"([^>]*)>(.*?)</c>', re.S)
ROWP_RE = re.compile(r'<row[^>]*r="(\d+)"[^>]*>(.*?)</row>', re.S)

def cell_text(attrs, inner):
    if 't="inlineStr"' in attrs or '<is>' in inner:
        m = re.search(r'<t[^>]*>(.*?)</t>', inner, re.S)
        return re.sub(r'<[^>]+>', '', m.group(1)) if m else ''
    m = re.search(r'<v>(.*?)</v>', inner, re.S)
    if not m:
        return ''
    v = m.group(1)
    if 't="s"' in attrs:
        try: return sst[int(v)]
        except Exception: return v
    return v

raw = z.read(sheet).decode('utf-8', 'replace')
rows = {}
maxr = 0
for rm in ROWP_RE.finditer(raw):
    r = int(rm.group(1)); inner = rm.group(2); maxr = max(maxr, r)
    d = {}
    for cm in CELL_RE.finditer(inner):
        d[cm.group(1)] = cell_text(cm.group(2), cm.group(3))
    rows[r] = d

cols = sorted({c for d in rows.values() for c in d}, key=lambda x: (len(x), x))
print("sheet=%s rows(max)=%d cols=%s" % (sheet, maxr, cols))
for r in range(1, dumpr + 1):
    if r in rows:
        print(r, {c: rows[r].get(c, '') for c in cols})

# 统计非空数据行（以A列非空且长度>某阈值为战斗名）
data = [(r, rows[r]) for r in rows if r >= 6]
nonempty = [(r, d) for r, d in data if (d.get('A') or '').strip()]
print("非空数据行(>=6行, A列非空):", len(nonempty))
