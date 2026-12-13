# -*- coding: utf-8 -*-
"""专项模块集成检查点：只读校验两侧数据/引擎/协议，不修改任何研究文件。"""

import hashlib
import importlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime

sys.dont_write_bytecode = True

FRONTEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(FRONTEND)
SIBLING = os.environ.get("YUANHAI_SIBLING_ROOT",
                         os.path.join(os.path.dirname(REPO), "ganzhi-yuanhai"))
SNAPSHOT = os.path.join(FRONTEND, "research_snapshot", "yuanhai")
PREFER_SNAPSHOT = os.environ.get("YUANHAI_DATA_SOURCE", "live").strip().lower() in (
    "snapshot", "stable", "dev")
CANDIDATES = [os.environ.get("YUANHAI_RESEARCH_ROOT")]
CANDIDATES += ([SNAPSHOT, os.path.join(SIBLING, "yuanhai")] if PREFER_SNAPSHOT
               else [os.path.join(SIBLING, "yuanhai"), SNAPSHOT])
CANDIDATES.append(FRONTEND)
RESEARCH = next((p for p in CANDIDATES if p and os.path.isdir(os.path.join(p, "kb"))), None)


def sha256(path):
    if not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


SKIPPED = []


def load(path, default=None):
    if not path or not os.path.exists(path):
        return default
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError) as exc:
        SKIPPED.append("%s (%s)" % (os.path.basename(path), exc))
        return default


def record_glob(folder):
    out = []
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if name.endswith(".json"):
            data = load(os.path.join(folder, name), {})
            out.extend(data.get("records", []))
    return out


def norm(path):
    return os.path.normcase(os.path.normpath(path or "")).replace("\\", "/")


def git(args, cwd):
    try:
        p = subprocess.run(["git", "-C", cwd] + args, stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL)
        return p.returncode, p.stdout.decode("utf-8", "replace").rstrip()
    except Exception:  # noqa: BLE001
        return None, ""


def main():
    checks = []

    def check(name, ok, detail="", warn=False):
        checks.append({"check": name, "ok": bool(ok), "detail": detail,
                       "warn": bool(warn) and not ok})

    check("research_root", bool(RESEARCH),
          os.path.relpath(RESEARCH, REPO).replace("\\", "/") if RESEARCH
          else "未找到含 kb/ 的研究根目录")
    main_top_rc, main_top = git(["rev-parse", "--show-toplevel"], REPO)
    main_branch_rc, main_branch = git(["rev-parse", "--abbrev-ref", "HEAD"], REPO)
    main_dirty_rc, main_dirty = git(["status", "--porcelain"], REPO)
    main_head_rc, main_head = git(["rev-parse", "--short", "main"], REPO)
    tracked_outside, untracked_outside = [], []
    for line in main_dirty.splitlines():
        if len(line) <= 3:
            continue
        status, path = line[:2], line[3:]
        if path == "yuanhai" or path.startswith("yuanhai/"):
            continue
        if status.strip() == "??":
            untracked_outside.append(path)
        else:
            tracked_outside.append(path)
    check("isolation:branch", main_branch_rc == 0 and main_branch not in ("main", "master"),
          "工作分支 %s；main %s" % (main_branch, main_head),
          warn=main_branch_rc is None)
    check("isolation:main_untouched", main_top_rc == 0 and not tracked_outside,
          "main %s；已跟踪范围外改动 %d%s" % (
              main_head, len(tracked_outside),
              ("（" + "、".join(tracked_outside[:5]) + "）") if tracked_outside else ""),
          warn=main_top_rc is None)
    check("isolation:outside_untracked", not untracked_outside,
          "未跟踪的范围外文件/目录（不纳入本模块提交）: " +
          "、".join(untracked_outside[:5]) if untracked_outside else "无",
          warn=True)
    tracked_rc, tracked = git(["ls-files", "--error-unmatch", "yuanhai/server.py"], REPO)
    check("isolation:module_tracked", tracked_rc == 0,
          "yuanhai/server.py 已纳入版本控制" if tracked_rc == 0 else "未被主仓跟踪",
          warn=tracked_rc is None)
    research_is_snapshot = bool(RESEARCH and
                                norm(RESEARCH).startswith(
                                    norm(os.path.join(FRONTEND, "research_snapshot"))))
    if research_is_snapshot:
        snap = load(os.path.join(FRONTEND, "research_snapshot", "SOURCE.json"), {}) or {}
        src = snap.get("source") or {}
        check("isolation:research_worktree", snap.get("stability") == "stable",
              "只读快照 %s / %s" % (src.get("git_commit") or "—", snap.get("stability") or "—"),
              warn=True)
        check("isolation:research_dirty", True, "只读快照，无实时工作区写入")
    else:
        research_repo = os.path.dirname(RESEARCH.rstrip("\\/"))
        res_top_rc, res_top = git(["rev-parse", "--show-toplevel"], research_repo)
        res_branch_rc, res_branch = git(["rev-parse", "--abbrev-ref", "HEAD"], research_repo)
        res_dirty_rc, res_dirty = git(["status", "--porcelain"], research_repo)
        check("isolation:research_worktree", res_top_rc == 0 and
              norm(res_top) != norm(main_top) and res_branch != main_branch,
              "research %s / %s" % (res_top or "非 git 目录", res_branch),
              warn=res_top_rc is None)
        check("isolation:research_dirty", res_dirty_rc == 0 and not res_dirty,
              "%d 个未提交文件" % len(res_dirty.splitlines()) if res_dirty else "工作区干净",
              warn=True)
    if not RESEARCH:
        write(checks, {}, {}, {})
        return
    kb = os.path.join(RESEARCH, "kb")
    protocol = os.path.join(RESEARCH, "protocol")
    comparison = os.path.join(RESEARCH, "comparison")
    coverage_path = os.path.join(RESEARCH, "coverage", "coverage.json")
    required = [
        os.path.join(kb, "chapters.json"),
        os.path.join(kb, "cases", "cases.json"),
        os.path.join(protocol, "deepseek_interface.md"),
        os.path.join(protocol, "sample_report.json"),
        os.path.join(protocol, "sample_case_report.json"),
        os.path.join(comparison, "externals.json"),
        os.path.join(comparison, "divergences.json"),
        os.path.join(RESEARCH, "engine", "engine.py"),
    ]
    for p in required:
        check("file:" + os.path.relpath(p, RESEARCH), os.path.exists(p))

    chapters = load(os.path.join(kb, "chapters.json"), {}).get("chapters", [])
    passages = record_glob(os.path.join(kb, "passages"))
    algorithms = []
    alg_dir = os.path.join(kb, "algorithms")
    for name in sorted(os.listdir(alg_dir)) if os.path.isdir(alg_dir) else []:
        if name.endswith(".json"):
            algorithms.extend(load(os.path.join(alg_dir, name), {}).get("algorithms", []))
    cases = load(os.path.join(kb, "cases", "cases.json"), {}).get("cases", [])
    coverage = load(coverage_path, {}) or {}
    summary = coverage.get("summary", {})
    divergences = load(os.path.join(comparison, "divergences.json"), {}).get("records", [])
    externals = load(os.path.join(comparison, "externals.json"), {}).get("externals", [])
    check("json_parse", not SKIPPED,
          "跳过（并行写入未完成）: " + "; ".join(SKIPPED) if SKIPPED else "全部可解析",
          warn=True)

    for label, records in (("passages", passages), ("algorithms", algorithms),
                           ("cases", cases), ("chapters", chapters)):
        ids = [r.get("id") for r in records]
        dup = [k for k, v in Counter(ids).items() if v > 1]
        check("unique_ids:" + label, not dup, "重复: " + ", ".join(dup[:5]) if dup else f"{len(ids)} 条")

    known = {r.get("id") for r in passages} | {r.get("id") for r in algorithms} | \
            {r.get("id") for r in cases}
    unresolved_refs = []

    def expand(ref):
        found = re.findall(r"(YH-P-\d{3}|YH-A-\d{3}|C-YH-\d{3})", ref)
        m = re.match(r"^(YH-P-\d{3})[~～](\d{3})$", ref)
        if m:
            start, end = int(m.group(1)[-3:]), int(m.group(2))
            if end - start <= 20:
                found = ["YH-P-%03d" % i for i in range(start, end + 1)]
        return found

    for rec in divergences:
        for ref in rec.get("related", []):
            if not isinstance(ref, str):
                continue
            ids = expand(ref)
            if ref.startswith(("YH-P-", "YH-A-", "C-YH-")):
                for rid in ids or [ref]:
                    if rid not in known:
                        unresolved_refs.append(f"{rec.get('id')}->{rid}")
    check("divergence_refs", not unresolved_refs,
          "未解析: " + ", ".join(unresolved_refs[:8]) if unresolved_refs else f"{len(divergences)} 条记录")

    chapter_ids = {c.get("id") for c in chapters}
    orphan_passages = [p.get("id") for p in passages
                       if p.get("chapter_id") and p.get("chapter_id") not in chapter_ids]
    check("passage_chapter_refs", not orphan_passages,
          "chapter_id 未在 chapters.json（阅读层以原文锚定兜底）: " +
          ", ".join(orphan_passages[:8]) if orphan_passages else f"{len(passages)} 条记录",
          warn=True)

    # coverage.json 是研究进度的权威口径；兼容 R3/R4 两种结构。
    status_counts = coverage.get("status_counts") or summary.get("status_counts") or {}
    studied = summary.get("unique_chapters_studied")
    if studied is None:
        studied = summary.get("studied")
    if studied is None:
        studied = sum(v for k, v in status_counts.items() if k != "未研究")
    status_sum = sum(status_counts.values())
    check("coverage:status_sum", status_counts and
          status_sum == summary.get("total_chapters", status_sum),
          f"状态合计 {status_sum} / coverage 总篇 {summary.get('total_chapters')}", warn=True)
    check("count:chapters", len(chapters) == summary.get("total_chapters", len(chapters)),
          f"实际 {len(chapters)} / coverage {summary.get('total_chapters')}", warn=True)
    check("count:passages", len(passages) == summary.get("passage_records", len(passages)),
          f"实际 {len(passages)} / coverage {summary.get('passage_records')}", warn=True)
    check("count:algorithms", len(algorithms) == summary.get("algorithm_specs", len(algorithms)),
          f"实际 {len(algorithms)} / coverage {summary.get('algorithm_specs')}", warn=True)
    check("count:cases", len(cases) == summary.get("cases", len(cases)),
          f"实际 {len(cases)} / coverage {summary.get('cases')}", warn=True)
    check("count:studied", studied == sum(v for k, v in status_counts.items()
                                          if k != "未研究"),
          f"coverage 已研究 {studied} / 状态合计 "
          f"{sum(v for k, v in status_counts.items() if k != '未研究')}",
          warn=True)

    sample = load(os.path.join(protocol, "sample_report.json"), {})
    sample_rules = sample.get("rules", [])
    allowed = {"triggered", "not_triggered", "indeterminate", "conflict", "blocked", "skipped"}
    bad_status = [r.get("rule_id") for r in sample_rules if r.get("status") not in allowed]
    check("protocol:status", not bad_status, "非法状态: " + ", ".join(bad_status[:5]))
    check("protocol:top_keys",
          all(k in sample for k in ("meta", "input", "chart", "dayun", "rules",
                                    "conclusions", "conflicts", "unresolved", "citations")),
          "顶层字段")
    check("protocol:dayun", "start" in sample.get("dayun", {}) and
          "steps" in sample.get("dayun", {}), "大运结构")

    rule_ids_sample = {r.get("rule_id") for r in sample_rules}
    engine_rules = []
    engine_algorithms = set()
    engine_passages = set()
    declared_algs = set()
    package_root = os.path.dirname(RESEARCH.rstrip("\\/"))
    if package_root not in sys.path:
        sys.path.insert(0, package_root)
    try:
        eng = importlib.import_module("yuanhai.engine.engine")
        rep = eng.analyze(1990, 5, 20, 14, 30, gender="M", name=None, liunian_year=2026)
        cites = rep.get("citations") or {}
        engine_rules = [r.get("rule_id") for r in rep.get("rules", [])]
        engine_algorithms = ({a for r in rep.get("rules", [])
                              for a in (r.get("algorithm_ids") or [])} |
                             set(cites.get("algorithms") or []))
        engine_passages = ({p for r in rep.get("rules", [])
                            for p in (r.get("passage_ids") or [])} |
                           set(cites.get("passages") or []))
        missing_in_engine = rule_ids_sample - set(engine_rules)
        check("engine:rule_ids", set(engine_rules) == rule_ids_sample,
              f"引擎 {len(engine_rules)} / 样例 {len(rule_ids_sample)}；样例缺失引擎规则: "
              + ", ".join(sorted(missing_in_engine)) if missing_in_engine else
              f"引擎 {len(engine_rules)} / 样例 {len(rule_ids_sample)}",
              warn=not missing_in_engine)
        declared_algs = {a.get("id") for a in algorithms
                         if a.get("status") in ("已算法化", "部分算法化")}
        unwired = sorted(declared_algs - engine_algorithms)
        undeclared = sorted(engine_algorithms - {a.get("id") for a in algorithms})
        unknown_passages = sorted(engine_passages - {p.get("id") for p in passages})
        check("engine:algorithms_wired", not unwired,
              "KB 标为已/部分算法化但引擎 trace 未引用: " + ", ".join(unwired)
              if unwired else f"{len(declared_algs)} 个声明算法均可在 trace 中找到",
              warn=True)
        check("engine:algorithms_declared", not undeclared,
              "引擎引用但 KB 无算法记录: " + ", ".join(undeclared) if undeclared else "无",
              warn=True)
        check("engine:passage_refs", not unknown_passages,
              "引擎引文不在 KB: " + ", ".join(unknown_passages) if unknown_passages else "无",
              warn=True)
    except Exception as exc:  # noqa: BLE001
        check("engine:import", False, repr(exc))

    server_path = os.path.join(FRONTEND, "server.py")
    server_text = open(server_path, encoding="utf-8").read() if os.path.exists(server_path) else ""
    abs_paths = [line.strip() for line in server_text.splitlines()
                 if ("C:\\" in line or "C:/" in line) and "http" not in line]
    check("server:no_abs_path", not abs_paths, "发现绝对路径: " + str(abs_paths[:3]))

    audit = load(os.path.join(FRONTEND, "data", "engine_audit.json"), {}) or {}
    audit_results = audit.get("results") or []
    audit_failed = [r for r in audit_results if not r.get("ok")]
    check("engine:independent_audit", bool(audit_results) and not audit_failed,
          ("未运行 tools/audit_engine.py" if not audit_results else
           "%d/%d 通过；失败: %s" % (len(audit_results) - len(audit_failed), len(audit_results),
                                    ", ".join(r.get("id", "?") for r in audit_failed))),
          warn=True)

    holdout_root = os.path.join(FRONTEND, "holdout", "r5")
    if not os.path.isdir(holdout_root):
        holdout_root = os.path.join(FRONTEND, "holdout")
    holdout_manifest = load(os.path.join(holdout_root, "manifest.json"), {}) or {}
    holdout_frozen = load(os.path.join(holdout_root, "predictions_frozen.json"), {}) or {}
    holdout_status_data = load(os.path.join(holdout_root, "status.json"), {}) or {}
    check("holdout:frozen", bool(holdout_manifest) and bool(holdout_frozen),
          "%s · %d 例 · %s%s" % (
              holdout_manifest.get("round", "?"),
              len(holdout_manifest.get("cases") or []),
              (holdout_frozen.get("frozen_sha256") or "未冻结")[:12],
              " · 已评估" if holdout_status_data.get("summary") else ""),
          warn=True)

    counts = {
        "chapters": len(chapters), "studied": studied,
        "passages": len(passages), "algorithms": len(algorithms),
        "cases": len(cases), "externals": len(externals),
        "divergences": len(divergences),
        "by_status": dict(status_counts),
        "declared_cases": summary.get("cases"),
        "declared_studied": studied,
        "engine_algorithms": sorted(engine_algorithms),
        "unwired_algorithms": sorted(declared_algs - engine_algorithms),
        "undeclared_algorithms": sorted(engine_algorithms - {a.get("id") for a in algorithms}),
        "audit_failed": [r.get("id") for r in audit_failed],
        "holdout": {
            "round": holdout_manifest.get("round"),
            "cases": len(holdout_manifest.get("cases") or []),
            "frozen_sha256": holdout_frozen.get("frozen_sha256"),
            "evaluated": bool(holdout_status_data.get("summary")),
        },
    }
    snap = load(os.path.join(FRONTEND, "research_snapshot", "SOURCE.json"), {}) or {}
    snap_counts = snap.get("counts") or {}
    stale = [k for k in ("chapters", "passages", "algorithms", "cases", "externals", "divergences")
             if snap_counts.get(k) != counts.get(k)]
    snap_stable = snap.get("stability") == "stable"
    check("deploy:snapshot", bool(snap) and snap_stable and not stale,
          ("缺少 research_snapshot/SOURCE.json（可运行 tools/sync_research_snapshot.py）"
           if not snap else "快照为开发态（%s）" % snap.get("stability")
           if not snap_stable else "快照计数落后: " + ", ".join(stale) if stale else
           f"稳定快照 {snap.get('generated')} · {snap.get('files')} 文件"),
          warn=True)
    hashes = {
        "coverage": sha256(coverage_path),
        "chapters": sha256(os.path.join(kb, "chapters.json")),
        "sample_report": sha256(os.path.join(protocol, "sample_report.json")),
        "corpus": sha256(os.path.join(FRONTEND, "data", "corpus.json")),
        "server": sha256(server_path),
        "engine": sha256(os.path.join(RESEARCH, "engine", "engine.py")),
    }
    write(checks, counts, hashes)
    failing = [c for c in checks if not c["ok"] and not c.get("warn")]
    warnings = [c for c in checks if not c["ok"] and c.get("warn")]
    ok = not failing
    stability = "stable" if ok and not warnings else "dev"
    print(json.dumps({"ok": ok, "stability": stability, "research_root": RESEARCH,
                      "counts": counts, "failed": failing, "warnings": warnings},
                     ensure_ascii=False, indent=1))


def write(checks, counts, hashes):
    failing = [c for c in checks if not c["ok"] and not c.get("warn")]
    warnings = [c for c in checks if not c["ok"] and c.get("warn")]
    payload = {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "mode": "read-only integration checkpoint",
        "frontend_root": os.path.relpath(FRONTEND, REPO).replace("\\", "/"),
        "research_root": os.path.relpath(RESEARCH, REPO).replace("\\", "/") if RESEARCH else None,
        "ok": not failing,
        "stability": "stable" if not failing and not warnings else "dev",
        "checks": checks,
        "failed": failing,
        "warnings": warnings,
        "counts": counts,
        "hashes": hashes,
    }
    out = os.path.join(FRONTEND, "data", "integration_checkpoint.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
