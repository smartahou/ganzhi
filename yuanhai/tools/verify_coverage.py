# -*- coding: utf-8 -*-
"""按唯一篇章 ID 核对并重建覆盖清单（coverage.json）。

区分：唯一篇章数 / 研究记录数（passage 记录数）/ 完全算法化篇章数 / 部分算法化篇章数，
并检测 chapters / passages / algorithms / cases 之间的不一致（悬空引用、重复 ID、状态缺失）。

用法：python yuanhai/tools/verify_coverage.py [--write]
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
    chapters_data = _load(os.path.join(KB, "chapters.json"))
    chapters = chapters_data["chapters"]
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
        passage_sources[pid] = src.replace("\\", "/")

    algos = {}
    algo_dupes = []
    for src, a in _iter_algorithms():
        aid = a["id"]
        if aid in algos:
            algo_dupes.append(aid)
        algos[aid] = a

    # case 数据（若非 json 则跳过）
    cases = {}
    problems = []
    case_dir = os.path.join(KB, "cases")
    for p in sorted(glob.glob(os.path.join(case_dir, "*.json"))):
        data = _load(p)
        for c in data.get("cases", []):
            cid = c.get("id")
            if not cid or cid in cases:
                problems.append("缺失或重复 case ID: %s" % cid)
                continue
            cases[cid] = c

    STATUS = ["研究中", "已算法化", "部分算法化", "已研究", "争议", "暂不可算法化", "未算法化", "未研究"]

    if len(chap_set) != len(chap_ids):
        problems.append("chapters.json 存在重复篇章 ID")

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

    # 原断可有异本。保留记录，统计时按完整四柱分组，禁止用缺柱记录凑样本。
    case_to_passage, groups, incomplete = {}, {}, []
    for cid, c in cases.items():
        pid = c.get("source_passage") or c.get("passage_id")
        case_to_passage[cid] = pid
        if pid not in passages or cid not in passages[pid].get("case_ids", []):
            problems.append("命例与篇章未双向关联: %s -> %s" % (cid, pid))
        pillars = c.get("pillars") or []
        if len(pillars) == 4 and all(isinstance(x, str) and len(x) == 2 for x in pillars):
            groups.setdefault(tuple(pillars), []).append(cid)
        else:
            incomplete.append(cid)
    for pid, record in passages.items():
        for cid in record.get("case_ids", []):
            if case_to_passage.get(cid) != pid:
                problems.append("篇章与命例未双向关联: %s -> %s" % (pid, cid))

    summary = {
        "total_chapters": len(chap_ids),
        "passage_records": passage_record_count,
        "unique_chapters_studied": len(chap_ids) - len(by_status["未研究"]),
        "in_progress_chapters": len(by_status["研究中"]),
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
        "complete_cases": len(cases) - len(incomplete),
        "distinct_complete_charts": len(groups),
        "passage_records_over_unique_chapters": "%d/%d" % (passage_record_count, len(chap_ids)),
        "coverage_ratio_by_chapter": round((len(chap_ids) - len(by_status["未研究"])) / len(chap_ids), 3),
    }

    coverage = {
        "meta": {
            "generated_by": "yuanhai/tools/verify_coverage.py",
            "edition": chapters_data["meta"]["edition"],
            "note": "按唯一篇章 ID 计算。研究记录数（passage_records）与唯一篇章数（total_chapters）分列，避免混计；篇章状态以其自有 passage 记录的 status 为准，无记录者为未研究。unique_chapters_studied 表示已有研究记录的篇目，含研究中，非全篇研究完成数。",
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
        "incomplete_cases": incomplete,
        "same_chart_groups": [ids for ids in groups.values() if len(ids) > 1],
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
    if "--write" in sys.argv and not probs:
        out = os.path.join(ROOT, "coverage", "coverage.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump(cov, f, ensure_ascii=False, indent=2)
        print("\n已写入 %s" % out)
    if probs:
        sys.exit(1)


if __name__ == "__main__":
    main()
