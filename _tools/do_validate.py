# -*- coding: utf-8 -*-
import subprocess, sys, os
os.chdir(r'C:\projects\ganzhi\tools')
def run(args, label, tail=50):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True, encoding='utf-8')
    out = (p.stdout or '') + (("\n[STDERR]\n" + p.stderr) if p.stderr else '')
    lines = out.splitlines()
    print("=== %s === EXIT %d" % (label, p.returncode))
    print("\n".join(lines[-tail:]))
    print()
    return p.returncode
run(['ganzhi.py'], 'ganzhi.py 全量校验', 40)
run(['audit.py'], 'audit.py', 60)
run(['schema_check.py'], 'schema_check.py', 30)
