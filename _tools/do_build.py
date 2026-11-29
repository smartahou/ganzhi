# -*- coding: utf-8 -*-
import subprocess, sys, os
os.chdir(r'C:\projects\ganzhi\tools')
def run(args, label):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True, encoding='utf-8')
    print("=== %s === EXIT %d" % (label, p.returncode))
    out = (p.stdout or '') + (("\n[STDERR]\n" + p.stderr) if p.stderr else '')
    # print last 40 lines
    lines = out.splitlines()
    print("\n".join(lines[-60:]))
    print()
    return p.returncode

run(['build_sample.py'], 'build_sample')
