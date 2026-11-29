# -*- coding: utf-8 -*-
import subprocess, sys, os
root = r'C:\projects\ganzhi'
def run(args, cwd):
    p = subprocess.run([sys.executable]+args, cwd=cwd, capture_output=True, text=True, encoding='utf-8')
    print("EXIT", p.returncode); print(p.stdout[-2500:]);
    if p.stderr: print("[ERR]", p.stderr[-1500:])
    print('-'*60)
print("### schema_check ###")
run([r'tools\schema_check.py', 'schema.json', 'events.sample.json'], root)
print("### verify_final ###")
run([r'_tools\verify_final.py'], root)
