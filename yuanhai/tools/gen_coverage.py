# -*- coding: utf-8 -*-
"""生成全书覆盖清单 coverage/coverage.json。见文件头说明。"""
import glob
import io
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
KB = os.path.join(ROOT, "yuanhai", "kb")


def _load(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def main():
    chapters = _load(os.path.join(KB, "chapters.json"))
    passages = {}
    for p in glob.glob(os.path.join(KB, "passages", "*.json")):
        for r in _load(p).get("records", []):
            passages[r["id"]] = r
    algorithms = {}
    for p in glob.glob(os.path.join(KB, "algorithms", "*.json")):
        for a in _load(p).get("algorithms", []):
            algorithms[a["id"]] = a
    cases = {}
    cp = os.path.join(KB, "cases", "cases.json")
    if os.path.exists(cp):
        for c in _load(cp).get("cases", []):
            cases[c["id"]] = c

    status_counts, by_status, rows = {}, {}, []
    for ch in chapters["chapters"]:
        st = ch["status"]
        status_counts[st] = status_counts.get(st, 0) + 1
        by_status.setdefault(st, []).append(ch["id"])
        rows.append({
            "id": ch["id"], "title": ch["title"], "priority": ch["priority"],
            "status": st, "has_passage": ch["id"] in passages,
            "algorithms": ch.get("algorithms", []),
            "passage_file": (ch.get("passages") or [None])[0],
        })

    total = len(chapters["chapters"])
    studied = sum(1 for c in chapters["chapters"]
                  if c["status"] in ("已研究", "已算法化", "部分算法化"))
    out = {
        "meta": {
            "generated_by": "yuanhai/tools/gen_coverage.py",
            "edition": chapters["meta"].get("edition"),
            "updated": chapters["meta"].get("updated"),
            "note": "覆盖率=已研究/已算法化/部分算法化 占全部篇目。",
        },
        "summary": {
            "total_chapters": total,
            "studied": studied,
            "algorithmized": sum(1 for c in chapters["chapters"] if c["status"] == "已算法化"),
            "partially_algorithmized": sum(1 for c in chapters["chapters"] if c["status"] == "部分算法化"),
            "disputed": sum(1 for c in chapters["chapters"] if c["status"] == "争议"),
            "unstudied": sum(1 for c in chapters["chapters"] if c["status"] == "未研究"),
            "coverage_ratio": round(studied / total, 3),
            "passage_records": len(passages),
            "algorithm_specs": len(algorithms),
            "cases": len(cases),
            "status_counts": status_counts,
        },
        "by_status": by_status,
        "chapters": rows,
        "algorithm_to_chapters": {aid: a.get("chapter_ids", []) for aid, a in algorithms.items()},
        "case_to_passage": {cid: c.get("source_passage") for cid, c in cases.items()},
    }
    dest = os.path.join(ROOT, "yuanhai", "coverage")
    if not os.path.isdir(dest):
        os.makedirs(dest)
    with io.open(os.path.join(dest, "coverage.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps(out["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
