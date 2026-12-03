# -*- coding: utf-8 -*-
"""Fetch all available 欽定協紀辨方書 volumes + 太乙金鏡式經 卷NN."""
import subprocess, sys, os, time
here = os.path.dirname(os.path.abspath(__file__))
f = os.path.join(here, "ws_fetch.py")
for n in range(1, 37):
    subprocess.run([sys.executable, f, "欽定協紀辨方書 (四庫全書本)",
                    "--subpage", "卷%02d" % n, "--out", "协纪辨方书"])
# 太乙 金鏡式經 volumes: 卷NN (with 卷 prefix)
for n in range(1, 11):
    subprocess.run([sys.executable, f, "太乙金鏡式經 (四庫全書本)",
                    "--subpage", "卷%02d" % n, "--out", "太乙金镜式经"])
print("ALL DONE")
