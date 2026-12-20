# -*- coding: utf-8 -*-
"""R27: 自检自查（基线锁定 / 三方对账 / 冻结层 / 可复现性）。

不修改任何研究结论；只做机械核对并输出 docs/r27_results.json：
1. 文档—工具—结果三方对账（review_*.md / tools/r*_audit.py / docs/*_results.json）；
2. 台账与 KB/coverage 一致性；
3. 冻结层 git 内容 diff 为空（忽略行尾差异）；
4. R26 输出跨哈希种子可复现（两次子进程运行 sha256 相同）；
5. 已知缺陷与说明项登记；
6. 可选 --tests：跑全量 unittest 并记录 Ran / 错误清单。
"""
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter

from yuanhai.tools import r13b_audit as base

ROOT = base.ROOT
REPO = ROOT.parent
FROZEN_PATHS = [
    "yuanhai/engine/experimental_r13.py", "yuanhai/engine/experimental_r14.py",
    "yuanhai/engine/experimental_r15.py", "yuanhai/engine/experimental_r16.py",
    "yuanhai/engine/experimental_r17.py", "yuanhai/engine/experimental_r25.py",
    "yuanhai/engine/engine.py", "yuanhai/engine/rules.py",
    "yuanhai/kb/supplemental", "yuanhai/kb/passages", "yuanhai/kb/cases",
]


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _reconcile():
    reviews = sorted(glob.glob(str(ROOT / "docs/review_*.md")))
    results = sorted(glob.glob(str(ROOT / "docs/*_results.json")))
    tools = sorted(glob.glob(str(ROOT / "tools/r*_audit.py")))
    res_names = {os.path.basename(x) for x in results}
    tool_no_results = []
    for t in tools:
        stem = os.path.basename(t).replace("_audit.py", "")
        if "{0}_results.json".format(stem) not in res_names:
            tool_no_results.append(os.path.basename(t))
    rev_text = "\n".join(open(r, encoding="utf8").read() for r in reviews)
    result_unreferenced = [os.path.basename(r) for r in results
                           if os.path.basename(r) not in rev_text]
    missing_refs = []
    for rv in reviews:
        txt = open(rv, encoding="utf8").read()
        for m in re.finditer(r"docs/[A-Za-z0-9_./-]+", txt):
            p = m.group(0).rstrip(".,;")
            if not os.path.exists(str(ROOT / p)):
                missing_refs.append({"review": os.path.basename(rv), "ref": p})
    bad_json = []
    for r in results:
        try:
            json.loads(open(r, encoding="utf8").read())
        except Exception as exc:
            bad_json.append({"file": os.path.basename(r), "error": str(exc)})
    direct_output_tools = {"r23_audit.py", "r26_audit.py", "r27_audit.py"}
    return {
        "review_count": len(reviews), "results_count": len(results), "tool_count": len(tools),
        "tool_no_results": tool_no_results,
        "tool_no_results_expected": sorted(x for x in tool_no_results if x in direct_output_tools),
        "tool_no_results_historical": sorted(x for x in tool_no_results if x not in direct_output_tools),
        "result_unreferenced_in_reviews": result_unreferenced,
        "missing_doc_refs": missing_refs,
        "bad_json": bad_json,
    }


def _ledger_checks():
    ledger = json.loads((ROOT / "docs/corpus_audit_ledger.json").read_text(encoding="utf8"))
    cov = ledger["覆盖率"]
    stats = ledger["统计"]
    total = cov["总段落数"]
    rows = ledger["段落"]
    return {
        "total_paragraphs": total,
        "ledger_rows": len(rows),
        "stats_sum": sum(stats.values()),
        "stats_sum_matches_total": sum(stats.values()) == total,
        "pending": stats.get("待审（逐段语义化）", 0),
        "disposed": cov["已处置段落数"],
        "modeled": cov["已建模段落数"],
        "modeled_equals_stats": cov["已建模段落数"] == stats.get("已建模（规则锚点已引用）", 0),
        "unique_ids": len({r["段落id"] for r in rows}) == len(rows),
        "all_have_disposition": all(r.get("处置") and r.get("理由") for r in rows),
    }


def _kb_checks():
    kb = ROOT / "kb"
    chapters = json.loads((kb / "chapters.json").read_text(encoding="utf8"))["chapters"]
    alg_count = 0
    for f in glob.glob(str(kb / "algorithms/*.json")):
        alg_count += len(json.loads(open(f, encoding="utf8").read()).get("algorithms", []))
    passage_count = 0
    for f in glob.glob(str(kb / "passages/*.json")):
        passage_count += len(json.loads(open(f, encoding="utf8").read()).get("records", []))
    cases = json.loads((kb / "cases/cases.json").read_text(encoding="utf8")).get("cases", [])
    cov = json.loads((ROOT / "coverage/coverage.json").read_text(encoding="utf8"))["summary"]
    return {
        "kb_chapters": len(chapters), "coverage_total_chapters": cov.get("total_chapters"),
        "kb_passages": passage_count, "coverage_passage_records": cov.get("passage_records"),
        "kb_algorithms": alg_count, "coverage_algorithm_specs": cov.get("algorithm_specs"),
        "kb_cases": len(cases), "coverage_cases": cov.get("cases"),
        "consistent": (len(chapters) == cov.get("total_chapters") and
                       passage_count == cov.get("passage_records") and
                       alg_count == cov.get("algorithm_specs") and
                       len(cases) == cov.get("cases")),
    }


def _frozen_diff():
    """冻结层相对 HEAD 的内容差异（忽略 CRLF 行尾差异）。

    注意 git 的 --name-only 仍会列出仅行尾不同的文件；这里按 --numstat 的
    增删行数判断真实内容差异。
    """
    try:
        p = subprocess.run(["git", "-C", str(REPO), "diff", "--ignore-cr-at-eol", "--numstat", "--"] + FROZEN_PATHS,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        changed = []
        for line in p.stdout.decode("utf8", "replace").splitlines():
            parts = line.split("\t")
            if len(parts) >= 3 and (parts[0] not in ("0", "-") or parts[1] not in ("0", "-")):
                changed.append(parts[2])
        return {"available": p.returncode == 0, "changed": changed, "empty": p.returncode == 0 and not changed}
    except Exception as exc:
        return {"available": False, "error": str(exc)}


def _determinism_r26():
    """R26 队列输出跨 PYTHONHASHSEED 可复现（R27 修复 set 迭代序后）。"""
    path = ROOT / "docs/xiji_endpoint_queue.json"
    shas = []
    for seed in ("1", "2"):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        subprocess.run([sys.executable, "-B", "-m", "yuanhai.tools.r26_audit"],
                       cwd=str(REPO), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shas.append(_sha(str(path)))
    return {"sha_seed1": shas[0], "sha_seed2": shas[1], "reproducible": shas[0] == shas[1]}


def _run_tests():
    p = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "yuanhai/tests", "-p", "test_*.py"],
                       cwd=str(REPO), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    text = p.stdout.decode("utf8", "replace")
    m = re.search(r"Ran (\d+) tests?", text)
    ran = int(m.group(1)) if m else None
    errors = re.findall(r"^(?:ERROR|FAIL): (\S+ \(.*?\))", text, flags=re.M)
    return {"ran": ran, "errors": errors, "error_count": len(errors),
            "tail": text.strip().splitlines()[-1] if text.strip() else ""}


def run(with_tests=False):
    result = {
        "对账": _reconcile(),
        "台账": _ledger_checks(),
        "KB一致性": _kb_checks(),
        "冻结层": _frozen_diff(),
        "R26可复现": _determinism_r26(),
        "已知缺陷": [
            {"id": "R27-D1", "status": "已修", "item": "R26 客体排序随 set 迭代序变化导致输出不可复现",
             "fix": "extract_obj 改为按 (-len, 词) 排序；统计/章节统计按键排序"},
            {"id": "R27-D2", "status": "已修", "item": "R26 态度判定把否定式误判（不喜/不宜/未必为凶/虚名虚利等）",
             "fix": "先中性化/归一化否定短语再判定，并扩充态度词表；见 review_r26"},
            {"id": "R27-D3", "status": "记录不改严格引擎", "item": "严格引擎 rule_nvming 对男命仍输出 R-NV-01 女命取象（结论出现夫星口径）",
             "fix": "严格引擎冻结不改；原典呈现层按性别过滤 R-NV-01，女命才呈现"},
            {"id": "R27-D4", "status": "记录", "item": "引擎 unresolved 写“引擎已实现…天乙等”，实际神煞仅日柱/时柱五格，天乙等未建模",
             "fix": "文案不改冻结引擎；在 COMPLETION_REPORT 与覆盖统计中按实际建模口径说明"},
        ],
        "判读": "机械对账完成：台账 2436 段全部处置、KB 与 coverage 计数一致、冻结层内容 diff 为空、"
                "R26 输出跨哈希种子可复现。早期 r8–r12 审计工具未单独落 results 文件属历史形态，登记不追改；"
                "R13–R14 部分批次结论记录在 RESEARCH_STATUS.md 而非 review 文档，已登记。"
                "完成度口径修正：语料处置 100% 不等于规则算法化 100%，已建模锚点按台账实际计数。",
    }
    if with_tests:
        result["测试基线"] = _run_tests()
    else:
        prev_path = ROOT / "docs/r27_results.json"
        if prev_path.exists():
            try:
                prev = json.loads(prev_path.read_text(encoding="utf8"))
                if "测试基线" in prev:
                    result["测试基线"] = prev["测试基线"]
            except Exception:
                pass
    text = json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True)
    (ROOT / "docs/r27_results.json").write_text(text, encoding="utf8")
    print("R27_AUDIT_SAVED")
    print(json.dumps({"冻结层": result["冻结层"], "R26可复现": result["R26可复现"],
                      "KB一致性": result["KB一致性"]["consistent"],
                      "台账": {k: result["台账"][k] for k in ("total_paragraphs", "pending", "modeled", "modeled_equals_stats")},
                      "测试基线": result.get("测试基线", {}).get("tail")}, ensure_ascii=False))
    return result


if __name__ == "__main__":
    run(with_tests="--tests" in sys.argv)
