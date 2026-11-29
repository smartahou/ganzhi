# -*- coding: utf-8 -*-
"""把批次文本文件追加进 tools/zhengshi_batch.py（数据通道），并做少量定点替换。"""
import io
import sys

src = sys.argv[1]
s = io.open(src, encoding="utf-8").read()

fixes = {
    ' {"name":"郑国渠？占位剔除","year":0,"category":"科技","period":"秦","book":"","volume":"","url":"","quote":"","grade":"B","note":""},\n': '',
    '"name":"刘向校理中秘藏书","year":-26,': '"name":"刘向校理中秘藏书","year":-25,',
    '"name":"《周髀算经》成书","year":-80,': '"name":"《周髀算经》成书","year":-79,',
}
for a, b in fixes.items():
    s = s.replace(a, b)

io.open(src, "w", encoding="utf-8").write(s)
io.open("tools/zhengshi_batch.py", "a", encoding="utf-8").write(s)
print("appended", s.count('{"name"'), "entries from", src)
