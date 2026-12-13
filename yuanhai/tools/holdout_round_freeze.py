# -*- coding: utf-8 -*-
"""留出检验冻结器：只读输入清单，运行引擎并冻结预测。

纪律：
- 只读取 holdout/<round>/manifest.json（无原断）与同目录引擎；不读取外部答案文件；
- 冻结文件记录引擎版本、当前 git 提交、每例 M/F 两套规则 trace；
- 冻结后不得改写；比对只能新增 evaluation 文件。

与引擎侧 tools/holdout_freeze.py 的分工：本工具按平台轮次目录冻结规则 trace，
引擎侧工具按任意 cases 文件冻结 build_chain/tege/analyze 结构面。
"""
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime

sys.dont_write_bytecode = True

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(ROOT)
RESEARCH = os.environ.get("YUANHAI_AUDIT_ROOT") or ROOT
PKG = os.path.dirname(RESEARCH.rstrip("\\/"))
if PKG not in sys.path:
    sys.path.insert(0, PKG)

from yuanhai.engine import engine  # noqa: E402


def sha256_json(obj):
    data = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def source_info():
    try:
        commit = subprocess.check_output(
            ["git", "-C", REPO, "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL).decode().strip()
        branch = subprocess.check_output(
            ["git", "-C", REPO, "rev-parse", "--abbrev-ref", "HEAD"],
            stderr=subprocess.DEVNULL).decode().strip()
        dirty = bool(subprocess.check_output(
            ["git", "-C", REPO, "status", "--porcelain"],
            stderr=subprocess.DEVNULL).strip())
        return {"commit": commit, "branch": branch, "dirty": dirty}
    except Exception:  # noqa: BLE001
        return {}


def freeze_case(case, gender):
    ctx = case.get("given_context") or {}
    rep = engine.analyze_pillars(
        *case["pillars"], gender=gender,
        dayun_ganzhi=ctx.get("dayun"), liunian_ganzhi=ctx.get("liunian"))
    rules = []
    for t in rep.get("rules", []):
        rules.append({
            "rule_id": t.get("rule_id"),
            "status": t.get("status"),
            "conclusion": t.get("conclusion"),
            "checks": [{"desc": c.get("desc"), "result": c.get("result")}
                       for c in (t.get("checks") or [])],
            "passage_ids": t.get("passage_ids") or [],
            "algorithm_ids": t.get("algorithm_ids") or [],
        })
    return {
        "pillars": case["pillars"],
        "gender": gender,
        "given_context": ctx,
        "engine": rep.get("meta"),
        "conclusions": rep.get("conclusions") or [],
        "rules": rules,
        "unresolved": rep.get("unresolved") or [],
        "citations": rep.get("citations") or {},
        "chart": {
            "day_master": rep.get("chart", {}).get("day_master"),
            "pillars": rep.get("chart", {}).get("pillars"),
            "wuxing": rep.get("chart", {}).get("wuxing"),
            "zhihua_candidates": rep.get("chart", {}).get("zhihua_candidates"),
        },
    }


def main():
    round_name = (sys.argv[1] if len(sys.argv) > 1
                  else os.environ.get("YUANHAI_HOLDOUT_ROUND", "r5")).strip()
    base = os.path.join(ROOT, "holdout", round_name)
    manifest_path = os.path.join(base, "manifest.json")
    manifest = json.load(open(manifest_path, encoding="utf-8"))
    if any("original_judgment" in c for c in manifest.get("cases", [])):
        raise SystemExit("清单含原断，拒绝冻结：请把答案移到共享仓库之外")
    cases = []
    for case in manifest.get("cases", []):
        item = {"id": case["id"], "role": case.get("role"),
                "runs": {}}
        for gender in ("M", "F"):
            item["runs"][gender] = freeze_case(case, gender)
        cases.append(item)
    body = {
        "schema": "yuanhai-holdout-frozen/2",
        "round": manifest.get("round") or round_name.upper(),
        "manifest_sha256": hashlib.sha256(
            open(manifest_path, "rb").read()).hexdigest(),
        "answers_sha256": manifest.get("answers_sha256"),
        "engine": {
            "name": getattr(engine, "__name__", "yuanhai.engine.engine"),
            "version": getattr(engine, "VERSION", None),
            "rules": len(engine.analyze(1990, 5, 20, 14, 30).get("rules", [])),
        },
        "source": source_info(),
        "cases": cases,
    }
    frozen_sha = sha256_json(body)
    body["frozen_sha256"] = frozen_sha
    body["frozen_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    out = os.path.join(base, "predictions_frozen.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(body, fh, ensure_ascii=False, indent=1)
    print(json.dumps({
        "frozen": out, "round": body["round"], "cases": len(cases),
        "frozen_sha256": frozen_sha,
        "engine_version": body["engine"]["version"],
        "source": body["source"],
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
