# -*- coding: utf-8 -*-
"""专项模块集成检查点：只读校验两侧数据/引擎/协议，不修改任何研究文件。"""

import hashlib
import importlib
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime

FRONTEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(FRONTEND)
SIBLING = os.environ.get("YUANHAI_SIBLING_ROOT",
                         os.path.join(os.path.dirname(REPO), "ganzhi-yuanhai"))
CANDIDATES = [os.environ.get("YUANHAI_RESEARCH_ROOT"),
              os.path.join(SIBLING, "yuanhai"),
              os.path.join(FRONTEND, "research_snapshot", "yuanhai"),
              FRONTEND]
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


def main():
    checks = []

    def check(name, ok, detail="", warn=False):
        checks.append({"check": name, "ok": bool(ok), "detail": detail,
                       "warn": bool(warn) and not ok})

    check("research_root", bool(RESEARCH), RESEARCH or "未找到含 kb/ 的研究根目录")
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

    status_counts = Counter(c.get("status") for c in chapters)
    studied = sum(status_counts.get(k, 0) for k in ("已算法化", "部分算法化", "已研究"))
    check("count:chapters", len(chapters) == summary.get("total_chapters", len(chapters)),
          f"实际 {len(chapters)} / coverage {summary.get('total_chapters')}")
    check("count:passages", len(passages) == summary.get("passage_records", len(passages)),
          f"实际 {len(passages)} / coverage {summary.get('passage_records')}",
          warn=len(passages) > summary.get("passage_records", len(passages)))
    check("count:algorithms", len(algorithms) == summary.get("algorithm_specs", len(algorithms)),
          f"实际 {len(algorithms)} / coverage {summary.get('algorithm_specs')}",
          warn=len(algorithms) > summary.get("algorithm_specs", len(algorithms)))
    check("count:cases", len(cases) == summary.get("cases", len(cases)),
          f"实际 {len(cases)} / coverage {summary.get('cases')}",
          warn=len(cases) > summary.get("cases", len(cases)))
    check("count:studied", studied == summary.get("studied", studied),
          f"实际 {studied} / coverage {summary.get('studied')}")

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
    package_root = os.path.dirname(RESEARCH.rstrip("\\/"))
    if package_root not in sys.path:
        sys.path.insert(0, package_root)
    try:
        eng = importlib.import_module("yuanhai.engine.engine")
        rep = eng.analyze(1990, 5, 20, 14, 30, gender="M", name=None, liunian_year=2026)
        engine_rules = [r.get("rule_id") for r in rep.get("rules", [])]
        missing_in_engine = rule_ids_sample - set(engine_rules)
        check("engine:rule_ids", set(engine_rules) == rule_ids_sample,
              f"引擎 {len(engine_rules)} / 样例 {len(rule_ids_sample)}；样例缺失引擎规则: "
              + ", ".join(sorted(missing_in_engine)) if missing_in_engine else
              f"引擎 {len(engine_rules)} / 样例 {len(rule_ids_sample)}",
              warn=not missing_in_engine)
    except Exception as exc:  # noqa: BLE001
        check("engine:import", False, repr(exc))

    server_path = os.path.join(FRONTEND, "server.py")
    server_text = open(server_path, encoding="utf-8").read() if os.path.exists(server_path) else ""
    abs_paths = [line.strip() for line in server_text.splitlines()
                 if ("C:\\" in line or "C:/" in line) and "http" not in line]
    check("server:no_abs_path", not abs_paths, "发现绝对路径: " + str(abs_paths[:3]))

    counts = {
        "chapters": len(chapters), "studied": studied,
        "passages": len(passages), "algorithms": len(algorithms),
        "cases": len(cases), "externals": len(externals),
        "divergences": len(divergences),
        "by_status": dict(status_counts),
    }
    snap = load(os.path.join(FRONTEND, "research_snapshot", "SOURCE.json"), {}) or {}
    snap_counts = snap.get("counts") or {}
    stale = [k for k in ("chapters", "passages", "algorithms", "cases", "externals", "divergences")
             if snap_counts.get(k) != counts.get(k)]
    check("deploy:snapshot", bool(snap) and not stale,
          ("缺少 research_snapshot/SOURCE.json（可运行 tools/sync_research_snapshot.py）"
           if not snap else "快照计数落后: " + ", ".join(stale) if stale else
           f"快照 {snap.get('generated')} · {snap.get('files')} 文件"),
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
    print(json.dumps({"ok": ok, "research_root": RESEARCH, "counts": counts,
                      "failed": failing, "warnings": warnings},
                     ensure_ascii=False, indent=1))


def write(checks, counts, hashes):
    failing = [c for c in checks if not c["ok"] and not c.get("warn")]
    payload = {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "mode": "read-only integration checkpoint",
        "frontend_root": FRONTEND,
        "research_root": RESEARCH,
        "ok": not failing,
        "checks": checks,
        "warnings": [c for c in checks if not c["ok"] and c.get("warn")],
        "counts": counts,
        "hashes": hashes,
    }
    out = os.path.join(FRONTEND, "data", "integration_checkpoint.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
