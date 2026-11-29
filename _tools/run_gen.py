# -*- coding: utf-8 -*-
import subprocess, sys, os
os.chdir(r'C:\projects\ganzhi\tools')
p = subprocess.run([sys.executable, 'gen_main_augment.py'], capture_output=True, text=True, encoding='utf-8')
print("EXIT", p.returncode)
print("STDOUT(first line):", p.stdout.splitlines()[0] if p.stdout else "")
print("STDERR:", p.stderr[-3000:])
