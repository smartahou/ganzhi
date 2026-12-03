# -*- coding: utf-8 -*-
import os, sys
from pypdf import PdfReader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(ROOT, "research", "原典库", "吴羽_唐代祭祀择日.pdf")
out = os.path.join(ROOT, "research", "原典库", "吴羽_唐代祭祀择日_全文.txt")
reader = PdfReader(src)
print("pages", len(reader.pages))
with open(out, "w", encoding="utf-8") as f:
    for i, p in enumerate(reader.pages, 1):
        t = p.extract_text() or ""
        f.write(f"\n\n===== PDFPAGE {i} =====\n")
        f.write(t)
print("wrote", out)
