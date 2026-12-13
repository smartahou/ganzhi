# -*- coding: utf-8 -*-
"""留出命例『冻结—揭盲』工具（第 4 项：独立验证）。

流程（先冻结预测，后揭原断）：
  1. 输入 cases 文件：JSON，形如
       {"cases": [{"id": "H-02", "pillars": ["甲","子",...四柱干支], "gender": "M",
                   "dayun": "庚申"(可空), "liunian": "辛酉"(可空)}]}
     注意：**输入文件不含原断**；原断单独保管，本工具不读取。
  2. 运行：python tools/holdout_freeze.py <cases.json> <out_freeze.json>
  3. 本工具对每例运行 build_chain / tege / analyze_pillars，落盘引擎**冻结预测**，
     并对全部预测算 SHA256 承诺（commitment）。揭盲时只需比对该 hash 不变，
     即可证明「预测在揭晓前已冻结、事后未被篡改」。

纪律：冻结的是『结构 + 候选 + 欠定 + 多读并列』，不含任何吉凶后验；揭盲评分另见文档
  docs/holdout_protocol_r6.md。与 DeepSeek 的留出集协调为外部流程，本工具只保证
  引擎侧可独立复核、可复算。
"""
import json
import sys
import os
import hashlib
import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine import tuiyan, tege, paipan, engine  # noqa: E402


def _predict(case):
    pillars = case["pillars"]
    gender = case.get("gender", "M")
    dayun = case.get("dayun")
    liunian = case.get("liunian")
    chain = tuiyan.build_chain(pillars, gender=gender,
                               dayun_ganzhi=dayun, liunian_ganzhi=liunian)
    chart = paipan.build_chart_from_pillars(pillars, gender)
    tg = tege.tege_profile(chart)
    rep = engine.analyze_pillars(pillars[0], pillars[1], pillars[2], pillars[3],
                                 gender=gender, liunian_ganzhi=liunian, dayun_ganzhi=dayun)
    # 仅取可复核之结构面（不取 narrative 之类包含时间戳者）
    return {
        "pillars": pillars,
        "gender": gender,
        "dayun": dayun,
        "liunian": liunian,
        "chain_steps": [{"step": s["step"], "finding": s["finding"],
                         "certainty": s["certainty"], "alternatives": s["alternatives"]}
                        for s in chain["chain"]],
        "tege_candidates": tg["候选"],
        "rule_conclusions": [{"rule_id": c["rule_id"], "status": c["status"],
                              "statement": c["statement"]} for c in rep["conclusions"]],
    }


def _canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def freeze(cases_path, out_path):
    with open(cases_path, encoding="utf-8-sig") as f:
        data = json.load(f)
    cases = data.get("cases", data if isinstance(data, list) else [])
    preds = {}
    for c in cases:
        preds[c["id"]] = _predict(c)
    commitment = hashlib.sha256(_canonical(preds).encode("utf-8")).hexdigest()
    bundle = {
        "meta": {
            "tool": "holdout_freeze",
            "engine_version": engine.VERSION,
            "frozen_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "case_count": len(preds),
            "sha256": commitment,
            "note": "揭盲前冻结预测；sha256 覆盖全部 predictions（canonical JSON）。",
        },
        "predictions": preds,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(bundle, f, ensure_ascii=False, indent=2)
    print("frozen {} cases -> {}".format(len(preds), out_path))
    print("sha256(commitment) =", commitment)
    return commitment


def verify(freeze_path):
    """复算既有冻结文件的 commitment，确认预测未被篡改。"""
    with open(freeze_path, encoding="utf-8") as f:
        bundle = json.load(f)
    recomputed = hashlib.sha256(_canonical(bundle["predictions"]).encode("utf-8")).hexdigest()
    ok = (recomputed == bundle["meta"]["sha256"])
    print("commitment match:", ok, "|", recomputed)
    return ok


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--verify":
        sys.exit(0 if verify(sys.argv[2]) else 1)
    if len(sys.argv) < 3:
        print("usage: python tools/holdout_freeze.py <cases.json> <out_freeze.json>")
        print("       python tools/holdout_freeze.py --verify <freeze.json>")
        sys.exit(2)
    freeze(sys.argv[1], sys.argv[2])
