# -*- coding: utf-8 -*-
"""生成只读研究快照，使 `yuanhai/` 模块脱离同级工作区也能独立运行。

- 来源：YUANHAI_RESEARCH_ROOT 或同级 ganzhi-yuanhai/yuanhai；
- 目的地：yuanhai/research_snapshot/yuanhai/（保持包结构，供 `from yuanhai.engine import engine`）；
- 只复制 kb/engine/protocol/comparison/coverage/sources 中的 .json/.md/.py；
- 半写入或损坏的 JSON 跳过并记录在 SOURCE.json，不复制脏数据；
- 不修改来源工作区。
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(ROOT)
SIBLING = os.environ.get("YUANHAI_SIBLING_ROOT",
                         os.path.join(os.path.dirname(REPO), "ganzhi-yuanhai"))
CANDIDATES = [("env", os.environ.get("YUANHAI_RESEARCH_ROOT")),
              ("sibling", os.path.join(SIBLING, "yuanhai"))]
SRC = next((p for _, p in CANDIDATES if p and os.path.isdir(os.path.join(p, "kb"))), None)
SRC_KIND = next((k for k, p in CANDIDATES if p and p == SRC), "unknown")
DST_ROOT = os.path.join(ROOT, "research_snapshot")
DST = os.path.join(DST_ROOT, "yuanhai")
DIRS = ["kb", "engine", "protocol", "comparison", "coverage", "sources"]
KEEP_EXT = {".json", ".md", ".py"}
SKIP_DIRS = {"__pycache__", ".git", "reports", ".pytest_cache"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def git(args, cwd):
    try:
        out = subprocess.check_output(["git", "-C", cwd] + args,
                                      stderr=subprocess.DEVNULL)
        return out.decode("utf-8", "replace").strip()
    except Exception:
        return None


def main():
    if not SRC:
        raise SystemExit("未找到研究层来源（可用 YUANHAI_RESEARCH_ROOT 指定含 kb/ 的目录）")
    if os.path.exists(DST_ROOT):
        shutil.rmtree(DST_ROOT)
    os.makedirs(DST)

    skipped, files = [], 0
    for folder in DIRS:
        src_dir = os.path.join(SRC, folder)
        if not os.path.isdir(src_dir):
            continue
        for dirpath, dirnames, filenames in os.walk(src_dir):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            rel_dir = os.path.relpath(dirpath, SRC)
            os.makedirs(os.path.join(DST, rel_dir), exist_ok=True)
            for name in sorted(filenames):
                ext = os.path.splitext(name)[1].lower()
                rel = os.path.join(rel_dir, name)
                if ext not in KEEP_EXT:
                    continue
                if folder == "engine" and ext != ".py":
                    continue
                src_file = os.path.join(dirpath, name)
                if ext == ".json":
                    try:
                        load(src_file)
                    except (OSError, ValueError) as exc:
                        skipped.append({"file": rel.replace("\\", "/"), "error": str(exc)})
                        continue
                shutil.copy2(src_file, os.path.join(DST, rel))
                files += 1

    def read(rel, key, default=None):
        p = os.path.join(DST, rel)
        if not os.path.exists(p):
            return default
        try:
            return load(p).get(key, default)
        except (OSError, ValueError):
            return default

    def count_records(sub, key):
        d = os.path.join(DST, sub)
        if not os.path.isdir(d):
            return 0
        total = 0
        for n in sorted(os.listdir(d)):
            if n.endswith(".json"):
                total += len(read(sub + "/" + n, key, []) or [])
        return total

    counts = {
        "chapters": len(read("kb/chapters.json", "chapters", []) or []),
        "passages": count_records("kb/passages", "records"),
        "algorithms": count_records("kb/algorithms", "algorithms"),
        "cases": len(read("kb/cases/cases.json", "cases", []) or []),
        "externals": len(read("comparison/externals.json", "externals", []) or []),
        "divergences": len(read("comparison/divergences.json", "records", []) or []),
    }
    engine_py = os.path.join(DST, "engine", "engine.py")
    version = None
    if os.path.exists(engine_py):
        with open(engine_py, encoding="utf-8") as fh:
            m = re.search(r'VERSION\s*=\s*"([^"]+)"', fh.read())
        version = m.group(1) if m else None
    src_repo = os.path.dirname(SRC.rstrip("\\/"))
    meta = {
        "schema": "yuanhai-research-snapshot/1",
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source": {
            "kind": SRC_KIND,
            "label": os.path.basename(os.path.dirname(SRC)) + "/" + os.path.basename(SRC),
            "git_branch": git(["rev-parse", "--abbrev-ref", "HEAD"], src_repo),
            "git_commit": git(["rev-parse", "--short", "HEAD"], src_repo),
            "git_dirty": bool(git(["status", "--porcelain"], src_repo)),
        },
        "counts": counts,
        "engine": {"version": version, "files": len([x for x in os.listdir(os.path.join(DST, "engine")) if x.endswith(".py")]) if os.path.isdir(os.path.join(DST, "engine")) else 0},
        "files": files,
        "skipped": skipped,
        "note": "只读快照；服务端优先实时工作区，缺失时回退本快照。",
    }
    with open(os.path.join(DST_ROOT, "SOURCE.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
