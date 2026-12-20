# -*- coding: utf-8 -*-
"""One-shot runner for all pending yuanhai audits/tests.

Usage (from repo root):
    python -B yuanhai/tools/run_pending.py

Runs, in order:
  1. unittest: r15j, r15k, r16e, r15m, r16f
  2. result generation: r16e_audit, r15m_audit, r16f_audit
Prints a compact PASS/FAIL summary. Does not touch git.
"""
import subprocess
import sys
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

TESTS = [
    "yuanhai.tests.test_r15j",
    "yuanhai.tests.test_r15k",
    "yuanhai.tests.test_r16e",
    "yuanhai.tests.test_r15m",
    "yuanhai.tests.test_r16f",
]

AUDITS = [
    ("yuanhai.tools.r16e_audit", "yuanhai/docs/r16e_results.json"),
    ("yuanhai.tools.r15m_audit", "yuanhai/docs/r15m_results.json"),
    ("yuanhai.tools.r16f_audit", "yuanhai/docs/r16f_results.json"),
]

def run(cmd):
    print(">> " + " ".join(cmd))
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    out = (p.stdout or "") + (p.stderr or "")
    tail = "\n".join(out.strip().splitlines()[-8:])
    print(tail)
    print("exit=%d" % p.returncode)
    return p.returncode

def main():
    fails = 0
    for t in TESTS:
        fails += run([sys.executable, "-B", "-m", "unittest", t]) != 0
    for mod, out in AUDITS:
        fails += run([sys.executable, "-B", "-m", mod, out]) != 0
    print("PENDING_RUNNER_DONE fails=%d" % fails)
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
