# -*- coding: utf-8 -*-
def show(path, a, b, label):
    lines = open(path, encoding='utf-8').read().splitlines()
    print("==== %s (%s %d-%d) ====" % (label, path.split('\\')[-1], a, b))
    for i in range(a-1, min(b, len(lines))):
        print(f"{i+1:5d}| {lines[i]}")
    print()

zb = r'C:\projects\ganzhi\tools\zhengshi_batch.py'
bs = r'C:\projects\ganzhi\tools\build_sample.py'
show(zb, 2110, 2120, '汉长安城')
show(zb, 2218, 2228, '归去来兮辞')
show(zb, 2393, 2404, '圣教序')
show(bs, 2248, 2262, 'EVT-0251 白马寺')
