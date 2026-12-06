# -*- coding: utf-8 -*-
"""择日 A-E 优先级冲突：C 类提前返回屏蔽 B 类解除（2026-12-07，批次 r6）

不调权重；只比较两种有序裁决：
OLD：A → C → B(release) → D → 默认
NEW：A → B(release) → C → D → 默认

用 2024-01/02 祭祀作开发/反例材料；不是独立验证。
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "zeri_jisi_adjudication_20261206.json")
OUT = os.path.join(ROOT, "research", "zeri_priority_fix_20261207.json")

B = ["月破", "月厌", "往亡", "月害", "四离", "四绝", "刑", "冲", "破", "害"]
C = ["天德", "月德", "天德合", "月德合", "天赦", "天愿"]
D = ["三合", "六合", "四相", "月恩", "天喜", "成", "开"]


def has(ss, name):
    return any(name in s for s in ss)


def b_set(ss):
    return [b for b in ["月破", "月厌", "往亡", "月害", "四离", "四绝"] if has(ss, b)]


def c_set(ss):
    return [c for c in C if has(ss, c)]


def d_set(ss):
    return [d for d in D if has(ss, d)]


def release(bs, cs):
    """明文制化：仅用明确候选，不任意扩展。"""
    out = []
    for b in bs:
        if b == "月破" and "月德合" in cs:
            out.append("月德合解月破")
        elif b == "月厌" and ("天德" in cs or "月德" in cs or "月德合" in cs):
            out.append("天德/月德/月德合解月厌")
        elif b == "往亡" and ("天赦" in cs or "天愿" in cs):
            out.append("天赦/天愿解往亡")
        # 月害暂不设制化：2024-02-23 天德+月害实测为忌，天德不解月害。
    return out


def old_order(ss):
    bs, cs = b_set(ss), c_set(ss)
    if cs:  # C 提前返回，屏蔽 B
        return "宜", {"B": bs, "C": cs, "reason": "C_first"}
    if bs:
        rel = release(bs, cs)
        return ("宜" if rel else "忌"), {"B": bs, "C": cs, "release": rel, "reason": "B"}
    if d_set(ss):
        return "宜", {"D": d_set(ss), "reason": "D"}
    return "平", {"reason": "default"}


def new_order(ss):
    bs, cs = b_set(ss), c_set(ss)
    if bs:
        rel = release(bs, cs)
        return ("宜" if rel else "忌"), {"B": bs, "C": cs, "release": rel, "reason": "B_first"}
    if cs:
        return "宜", {"C": cs, "reason": "C_no_B"}
    if d_set(ss):
        return "宜", {"D": d_set(ss), "reason": "D"}
    return "平", {"reason": "default"}


def main():
    d = json.load(open(SRC, encoding="utf-8"))
    rows = d["rows_jan"] + d["rows_feb"]
    out_rows = []
    for r in rows:
        if r["label"] not in ("宜", "忌"):
            continue
        o, od = old_order(r["shensha"])
        n, nd = new_order(r["shensha"])
        out_rows.append({"date": r["date"], "gz": r["gz"], "label": r["label"],
                         "shensha": r["shensha"], "old": o, "old_detail": od,
                         "new": n, "new_detail": nd})
    def acc(key):
        return sum(1 for r in out_rows if r[key] == r["label"]) / len(out_rows)
    # 反例
    cases = []
    for r in out_rows:
        if r["date"] in ([2024, 2, 23], [2024, 2, 1], [2024, 1, 27], [2024, 2, 16]):
            cases.append(r)
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r6",
                 "scope": "A-E 有序裁决的 C-first vs B-first；2024 祭祀为开发/反例材料，不是独立验证。",
                 "warning": "release 表是候选，不是完整原典；matter-specific taboo 未编码。"},
        "n": len(out_rows),
        "old_acc": acc("old"), "new_acc": acc("new"),
        "always_yi": sum(1 for r in out_rows if r["label"] == "宜") / len(out_rows),
        "rows": out_rows,
        "counterexamples": cases,
        "findings": [
            "OLD 的 C-first 在 C+B 日直接判宜，屏蔽 B 的解除条件；02-23（天德+月害）应忌却判宜。",
            "NEW 的 B-first 先看 B 是否有明文制化：02-01（月破+月德合）宜；02-23（天德+月害，无制化）忌。",
            "01-27（天德+月德+除）仍需 matter-specific 祭祀忌；单靠 A-E 不能解释。",
            "02-16（三合+四相+天喜+成+月恩）仍需版本/事项估值；D 多不等于宜。",
            "修正不是调权重，而是把 B 的条件解除放到 C 之前；C 只在无 B 时直接判宜。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("n", out["n"], "old", out["old_acc"], "new", out["new_acc"], "always_yi", out["always_yi"])
    for r in cases:
        print(r["date"], r["gz"], r["label"], "old", r["old"], "new", r["new"], r["shensha"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
