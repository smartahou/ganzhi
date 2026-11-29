# -*- coding: utf-8 -*-
"""F批次去重合并：史记、九章算术新条并入既有事件，保留编号槽位置空。"""
import io

p = "tools/zhengshi_batch.py"
s = io.open(p, encoding="utf-8").read()


def _end_of_dict(src, i):
    depth = 0
    j = i
    while True:
        c = src[j]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    k = j + 1
    while k < len(src) and src[k] in ",\r\n":
        k += 1
        if src[k - 1] == "\n":
            break
    return k


def drop_entry_at(src, i):
    k = _end_of_dict(src, i)
    return src[:i] + "None," + src[k:]


# 1) 删除批次A的“司马迁发愤著《史记》”
i = s.find('{"name":"司马迁发愤著《史记》"')
if i >= 0:
    s = drop_entry_at(s, i)
    print("drop 司马迁发愤著《史记》")

# 2) 删除批次A的《九章算术》成书（后汉书注引版本），保留旧条
i = s.find('{"name":"《九章算术》成书"')
while i >= 0:
    k = _end_of_dict(s, i)
    if "后汉书·郑玄传注引" in s[i:k]:
        s = drop_entry_at(s, i)
        print("drop 《九章算术》成书(注引版)")
        break
    i = s.find('{"name":"《九章算术》成书"', k)

patch = '''
PATCH_EXTRA += [
 # 语义去重合并（批次F）：证据并入既有条，避免同一著作重复计数
 {"id":"EVT-0249",
  "add_sources":[{"work":"汉书·司马迁传","chapter":"卷62","url":"https://zh.wikisource.org/wiki/漢書/卷062",
                  "role":"primary","verified":False,"accessed":None,
                  "note":"书目引文（批次F合并证据，B级）：「遷既被刑之後……退而深惟曰」；记发愤著书始末"}],
  "add_checks":["汉书·司马迁传载受刑后发愤著书——与本条成书(前90)互补：太初元年(前104)始作、征和初基本成书"]},
 {"id":"EVT-0279",
  "add_sources":[{"work":"后汉书·郑玄传注引","chapter":"","url":"https://zh.wikisource.org/wiki/後漢書/卷35",
                  "role":"primary","verified":False,"accessed":None,
                  "note":"书目引文（批次F合并证据，B级）：「（鄭玄）始通……九章算術」"}],
  "add_checks":["成书年代存在公元前1世纪—公元1世纪诸说（本条取前50，另有公元50年说），已记争议，不重复立条"]},
]
'''
s = s.rstrip() + "\n" + patch
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
