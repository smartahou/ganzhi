# -*- coding: utf-8 -*-
"""去重合并：将批次A中与既有事件重复的两条置空（保留编号槽位），并把其证据合并进既有事件。"""
import io
import re

p = "tools/zhengshi_batch.py"
s = io.open(p, encoding="utf-8").read()


def drop_entry(src, name):
    # 找到以该 name 开头的 dict 并整体替换为 None
    i = src.find('{"name":"%s"' % name)
    if i < 0:
        return src, False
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
    # 吞掉后续逗号+换行
    k = j + 1
    while k < len(src) and src[k] in ",\r\n":
        k += 1
        if src[k - 1] == "\n":
            break
    return src[:i] + "None," + src[k:], True


for nm in ("白马寺创建", "鸠摩罗什入长安译经"):
    s, ok = drop_entry(s, nm)
    print("drop", nm, ok)

patch = '''
PATCH_EXTRA += [
 # 语义去重合并（2026-06-16）：批次A新增条与既有事件重复，证据并入既有条而非重复计数
 {"id":"EVT-0251",
  "add_sources":[{"work":"后汉书·西域传","chapter":"卷88","url":"https://zh.wikisource.org/wiki/後漢書/卷88",
                  "role":"primary","verified":False,"accessed":None,
                  "note":"书目引文（批A合并证据，未逐条核对原文，B级）：「世傳明帝夢見金人，長大，有光明」；佛教官方入华传统叙事"}],
  "add_checks":["后汉书·西域传『世傳明帝夢見金人』——永平求法叙事出处存照（传说成分保留）"]},
 {"id":"EVT-0253",
  "add_sources":[{"work":"高僧传·鸠摩罗什传","chapter":"卷2","url":"https://zh.wikisource.org/wiki/高僧傳",
                  "role":"primary","verified":False,"accessed":None,
                  "note":"书目引文（批A合并证据，未逐条核对原文，B级）：「弘始三年……羅什至長安，於是大集沙門」"}],
  "add_checks":["高僧传·鸠摩罗什传『弘始三年……羅什至長安』——后秦弘始三年(401)入长安译经出处存照"]},
]
'''
s = s.rstrip() + "\n" + patch
io.open(p, "w", encoding="utf-8").write(s)
print("patched, lines now", s.count("\n"))
