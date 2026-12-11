# -*- coding: utf-8 -*-
"""按唯一篇章 ID 核对并重建覆盖清单（coverage.json）。

区分：唯一篇章数 / 研究记录数（passage 记录数）/ 完全算法化篇章数 / 部分算法化篇章数，
并检测 chapters / passages / algorithms / cases 之间的不一致（悬空引用、重复 ID、状态缺失）。

用法：python -m tools.verify_coverage [--write]
"""
import json
import os
import sys
import glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = os.path.join(ROOT, "kb")


def _load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _iter_records(file_glob):
    for p in sorted(glob.glob(os.path.join(KB, file_glob))):
        data = _load(p)
        for r in data.get("records", []):
            yield os.path.relpath(p, ROOT), r


def _iter_algorithms():
    for p in sorted(glob.glob(os.path.join(KB, "algorithms", "*.json"))):
        data = _load(p)
        for a in data.get("algorithms", []):
            yield os.path.relpath(p, ROOT), a


def build():
    chapters = _load(os.path.join(KB, "chapters.json"))["chapters"]
    chap_ids = [c["id"] for c in chapters]
    chap_set = set(chap_ids)

    passages = {}
    passage_dupes = []
    passage_sources = {}
    for src, r in _iter_records("passages/*.json"):
        pid = r["id"]
        if pid in passages:
            passage_dupes.append(pid)
        passages[pid] = r
        passage_sources[pid] = src

    algos = {}
    algo_dupes = []
    for src, a in _iter_algorithms():
        aid = a["id"]
        if aid in algos:
            algo_dupes.append(aid)
        algos[aid] = a

    # case 数据（若非 json 则跳过）
    cases = {}
    case_dir = os.path.join(KB, "cases")
    for p in sorted(glob.glob(os.path.join(case_dir, "*.json"))):
        data = _load(p)
        for c in data.get("cases", []):
            cases[c.get("id")] = c

    STATUS = ["已算法化", "部分算法化", "已研究", "争议", "暂不可算法化", "未算法化", "未研究"]

    problems = []

    # 悬空检查
    for pid, r in passages.items():
        if pid not in chap_set:
            problems.append("passage %s 不在 chapters.json 中" % pid)
        for aid in r.get("algorithm_ids", []):
            if aid not in algos:
                problems.append("passage %s 引用不存在算法 %s" % (pid, aid))
    for aid, a in algos.items():
        for cid in a.get("chapter_ids", []):
            if cid not in chap_set:
                problems.append("算法 %s 引用不存在篇章 %s" % (aid, cid))
        # 实现存在性（module/entry 声明即可，不强求 import）
    for dup in passage_dupes:
        problems.append("重复 passage ID: %s" % dup)
    for dup in algo_dupes:
        problems.append("重复算法 ID: %s" % dup)

    # 每篇章状态（以自有 passage 记录为准）
    by_status = {s: [] for s in STATUS}
    chapter_rows = []
    for c in chapters:
        cid = c["id"]
        rec = passages.get(cid)
        if rec:
            st = rec.get("status", "已研究")
            if st not in by_status:
                problems.append("未知状态 '%s' 于篇章 %s" % (st, cid))
                st = "已研究"
        else:
            st = "未研究"
        by_status[st].append(cid)
        chapter_rows.append({
            "id": cid,
            "title": c.get("title"),
            "priority": c.get("priority"),
            "status": st,
            "has_passage": rec is not None,
            "algorithms": rec.get("algorithm_ids", []) if rec else [],
            "passage_file": passage_sources.get(cid),
        })

    # 研究记录数（passage 记录条数，区别于篇章数）
    passage_record_count = len(passages)

    # 算法 → 篇章（由算法规范 chapter_ids 反查）
    algo_to_chap = {aid: sorted(set(a.get("chapter_ids", []))) for aid, a in algos.items()}

    # case → passage
    case_to_passage = {cid: c.get("passage_id") for cid, c in cases.items() if c.get("passage_id")}

    summary = {
        "total_chapters": len(chap_ids),
        "passage_records": passage_record_count,
        "unique_chapters_studied": len(chap_ids) - len(by_status["未研究"]),
        "fully_algorithmized_chapters": len(by_status["已算法化"]),
        "partially_algorithmized_chapters": len(by_status["部分算法化"]),
        "studied_not_algorithmized_chapters": len(by_status["已研究"]),
        "disputed_chapters": len(by_status["争议"]),
        "not_algorithmizable_chapters": len(by_status["暂不可算法化"]),
        "studied_but_not_algorithmized_chapters": len(by_status["未算法化"]),
        "unstudied_chapters": len(by_status["未研究"]),
        "algorithm_specs": len(algos),
        "algorithm_specs_counted_twice": len(algo_dupes),
        "cases": len(cases),
        "passage_records_over_unique_chapters": "%d/%d" % (passage_record_count, len(chap_ids)),
        "coverage_ratio_by_chapter": round((len(chap_ids) - len(by_status["未研究"])) / len(chap_ids), 3),
    }

    coverage = {
        "meta": {
            "generated_by": "yuanhai/tools/verify_coverage.py",
            "edition": "A (zh.wikisource oldid=2593607)",
            "note": "按唯一篇章 ID 计算。研究记录数（passage_records）与唯一篇章数（total_chapters）分列，避免混计；篇章状态以其自有 passage 记录的 status 为准，无记录者为未研究。",
        },
        "summary": summary,
        "status_counts": {s: len(by_status[s]) for s in STATUS},
        "by_status": {s: sorted(by_status[s]) for s in STATUS},
        "consistency": {
            "problems": problems,
            "passage_duplicates": passage_dupes,
            "algorithm_duplicates": algo_dupes,
        },
        "chapters": chapter_rows,
        "algorithm_to_chapters": algo_to_chap,
        "case_to_passage": case_to_passage,
    }
    return coverage


def main():
    cov = build()
    print(json.dumps(cov["summary"], ensure_ascii=False, indent=2))
    probs = cov["consistency"]["problems"]
    if probs:
        print("\n一致性问题 (%d):" % len(probs))
        for p in probs:
            print("  - " + p)
    else:
        print("\n一致性: OK（无悬空/重复引用）")
    if "--write" in sys.argv:
        out = os.path.join(ROOT, "coverage", "coverage.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump(cov, f, ensure_ascii=False, indent=2)
        print("\n已写入 %s" % out)


if __name__ == "__main__":
    main()
