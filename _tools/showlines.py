# -*- coding: utf-8 -*-
import sys
path = sys.argv[1]; a=int(sys.argv[2]); b=int(sys.argv[3])
lines=open(path,encoding='utf-8').read().splitlines()
for i in range(a-1,min(b,len(lines))):
    print(f"{i+1:5d}| {lines[i]}")
