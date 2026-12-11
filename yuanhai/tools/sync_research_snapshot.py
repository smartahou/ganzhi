# -*- coding: utf-8 -*-
"""生成只读研究快照，使 `yuanhai/` 模块脱离同级工作区也能独立运行。

稳定性门禁（默认）：
- 来源 git 工作区必须干净；
- 所有 JSON 必须可解析；
- coverage 声明计数必须与实际数据一致；
- 协议样例的 rule_id 必须与引擎实际输出一致。

任一条不满足时默认拒绝写入，避免把 Claude 正在写入的中间状态固化为快照。
确需保存开发态时显式使用 `--allow-dev`，SOURCE.json 会标 `stability: dev`。
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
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
COUNT_KEYS = {"chapters": "total_chapters", "passages": "passage_records",
              "algorithms": "algorithm_specs", "cases": "cases"}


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


def walk_json(folder):
    base = os.path.join(SRC, folder)
    if not os.path.isdir(base):
        return
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            if name.endswith(".json"):
                yield os.path.join(dirpath, name)


def count_records(folder, key):
    total = 0
    for path in walk_json(folder) or []:
        try:
            total += len(load(path).get(key, []) or [])
        except (OSError, ValueError):
            continue
    return total


def engine_rules():
    pkg_root = os.path.dirname(SRC.rstrip("\\/"))
    if pkg_root not in sys.path:
        sys.path.insert(0, pkg_root)
    try:
        from yuanhai.engine import engine
        rep = engine.analyze(1990, 5, 20, 14, 30, gender="M",
                             name=None, liunian_year=2026)
        return [r.get("rule_id") for r in rep.get("rules", [])], None
    except Exception as exc:  # noqa: BLE001
        return [], repr(exc)


def audit_source():
    skipped = []
    for folder in DIRS:
        for path in walk_json(folder) or []:
            try:
                load(path)
            except (OSError, ValueError) as exc:
                skipped.append({"file": os.path.relpath(path, SRC).replace("\\", "/"),
                                "error": str(exc)})
    counts = {
        "chapters": len(load(os.path.join(SRC, "kb", "chapters.json")).get("chapters", []))
        if os.path.exists(os.path.join(SRC, "kb", "chapters.json")) else 0,
        "passages": count_records("kb/passages", "records"),
        "algorithms": count_records("kb/algorithms", "algorithms"),
        "cases": len(load(os.path.join(SRC, "kb", "cases", "cases.json")).get("cases", []))
        if os.path.exists(os.path.join(SRC, "kb", "cases", "cases.json")) else 0,
        "externals": len(load(os.path.join(SRC, "comparison", "externals.json")).get("externals", []))
        if os.path.exists(os.path.join(SRC, "comparison", "externals.json")) else 0,
        "divergences": len(load(os.path.join(SRC, "comparison", "divergences.json")).get("records", []))
        if os.path.exists(os.path.join(SRC, "comparison", "divergences.json")) else 0,
    }
    src_repo = os.path.dirname(SRC.rstrip("\\/"))
    branch = git(["rev-parse", "--abbrev-ref", "HEAD"], src_repo)
    commit = git(["rev-parse", "--short", "HEAD"], src_repo)
    dirty = bool(git(["status", "--porcelain"], src_repo))
    coverage = {}
    cov_path = os.path.join(SRC, "coverage", "coverage.json")
    if os.path.exists(cov_path):
        try:
            coverage = load(cov_path)
        except (OSError, ValueError):
            coverage = {}
    declared = (coverage.get("summary") or {})
    mismatch = []
    for key, cov_key in COUNT_KEYS.items():
        want = declared.get(cov_key)
        if want is not None and want != counts.get(key):
            mismatch.append("%s: coverage %s / actual %s" % (cov_key, want, counts.get(key)))
    sample_rules = []
    sample_path = os.path.join(SRC, "protocol", "sample_report.json")
    if os.path.exists(sample_path):
        try:
            sample_rules = [r.get("rule_id") for r in load(sample_path).get("rules", [])]
        except (OSError, ValueError):
            sample_rules = []
    got_rules, engine_error = engine_rules()
    reasons = []
    if dirty:
        reasons.append("来源工作区存在未提交改动")
    if skipped:
        reasons.append("存在未完成/损坏的 JSON: " + ", ".join(x["file"] for x in skipped))
    if mismatch:
        reasons.append("coverage 计数滞后: " + "; ".join(mismatch))
    if engine_error:
        reasons.append("引擎无法导入: " + engine_error)
    elif sample_rules and set(sample_rules) != set(got_rules):
        reasons.append("协议样例 %d 条 / 引擎 %d 条" % (len(sample_rules), len(got_rules)))
    return {
        "counts": counts,
        "skipped": skipped,
        "coverage": {"declared": declared, "mismatch": mismatch},
        "engine": {"rules": got_rules, "error": engine_error},
        "sample_rules": sample_rules,
        "source": {"kind": SRC_KIND,
                   "label": os.path.basename(os.path.dirname(SRC)) + "/" + os.path.basename(SRC),
                   "git_branch": branch, "git_commit": commit, "git_dirty": dirty},
        "stability": "stable" if not reasons else "dev",
        "stability_reasons": reasons,
    }


def copy_snapshot(audit):
    if os.path.exists(DST_ROOT):
        shutil.rmtree(DST_ROOT)
    os.makedirs(DST)
    files = 0
    for folder in DIRS:
        base = os.path.join(SRC, folder)
        if not os.path.isdir(base):
            continue
        for dirpath, dirnames, filenames in os.walk(base):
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
                if any(x["file"] == rel.replace("\\", "/") for x in audit["skipped"]):
                    continue
                shutil.copy2(src_file, os.path.join(DST, rel))
                files += 1
    return files


def main():
    if not SRC:
        raise SystemExit("未找到研究层来源（可用 YUANHAI_RESEARCH_ROOT 指定含 kb/ 的目录）")
    parser = argparse.ArgumentParser()
    parser.add_argument("--allow-dev", action="store_true",
                        help="允许保存开发态快照（SOURCE.json 标 stability=dev）")
    args = parser.parse_args()
    audit = audit_source()
    if audit["stability"] != "stable" and not args.allow_dev:
        print(json.dumps({"refused": True, "source": SRC, "audit": audit},
                         ensure_ascii=False, indent=1))
        raise SystemExit(1)

    files = copy_snapshot(audit)
    version = None
    engine_py = os.path.join(DST, "engine", "engine.py")
    if os.path.exists(engine_py):
        with open(engine_py, encoding="utf-8") as fh:
            m = re.search(r'VERSION\s*=\s*"([^"]+)"', fh.read())
        version = m.group(1) if m else None
    meta = {
        "schema": "yuanhai-research-snapshot/2",
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "stability": audit["stability"],
        "stability_reasons": audit["stability_reasons"],
        "source": audit["source"],
        "counts": audit["counts"],
        "coverage": audit["coverage"],
        "engine": {"version": version, "rules": len(audit["engine"]["rules"]),
                   "files": len([x for x in os.listdir(os.path.join(DST, "engine"))
                                 if x.endswith(".py")])
                   if os.path.isdir(os.path.join(DST, "engine")) else 0},
        "sample_rules": len(audit["sample_rules"]),
        "files": files,
        "skipped": audit["skipped"],
        "note": "只读快照；服务端优先实时工作区，缺失时回退本快照。stability=stable 才视为已验证检查点。",
    }
    with open(os.path.join(DST_ROOT, "SOURCE.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
