# -*- coding: utf-8 -*-
"""择日 A-E 有序裁决 v3：实质修正 C 压 B 的缺陷 · 2026-12-17 (r7)

用户第 V 项：r6 的有序裁决在“第 2 步遇 C 类大吉神且无 A 类专忌便直接返回宜”，
导致第 3、4 步的 B 类通忌及制化条件永不执行，与本报告“C 类不必然压 B 类”自相矛盾。

本 v3 修正为：**先评 B 类（专忌/通忌）再决定 C 是否成立**，并：
  - 区分 A 绝对专忌 / B专忌(德亦犹忌) / B通忌(可解) / C大吉神 / D一般宜神 / E俗忌；
  - 保留多判断（同时成立的多个神煞各自记录处置）；
  - 未知状态保留（遇未归类神煞、或通忌“有德仍忌”存疑时输出 未知，不硬判）；
  - “无宜神”= 默认许可(平/可用)，不是忌。

原典要点（协纪卷10）：
  天德月德等“能解诸凶”；但 往亡、八专、四忌四穷、土府、土符、地囊、归忌、血忌
  “与德合并犹忌”（=德不能解的专忌）；上朔“虽与吉神相并，亦不可用”（=绝对专忌）。

输出：research/zeri_adjudication_v3_20261217.json
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "zeri_adjudication_v3_20261217.json")

A_ABS = {"上朔"}
B_ZHUAN = {"往亡", "八专", "四忌", "四穷", "土府", "土符", "地囊", "归忌", "血忌"}   # 德亦犹忌
B_TONG = {"月破", "月害", "月厌", "月煞", "四废", "五墓"}                                 # 可解
C_DE = {"天德", "月德", "天德合", "月德合", "天赦", "天愿"}
D_YI = {"三合", "六合", "四相", "月恩", "天喜", "开", "成", "除"}
E_SU = {"刀砧", "火血", "长星", "短星", "密日", "五姓修宅", "嫁娶周堂"}
KNOWN = A_ABS | B_ZHUAN | B_TONG | C_DE | D_YI | E_SU | {"平", "收", "建", "破", "闭",
        "月建", "复日", "定", "危", "执"}  # 建除等已知但另层


def classify(ss):
    ss = set(ss)
    return {
        "A": ss & A_ABS,
        "B_zhuang": ss & B_ZHUAN,
        "B_tong": ss & B_TONG,
        "C": ss & C_DE,
        "D": ss & D_YI,
        "E": ss & E_SU,
        "unknown": ss - KNOWN,
    }


def adjudicate_old(ss):
    """r6 缺陷版：第2步 C 且无 A 直接返回宜（跳过 B）。返回 (verdict, why)."""
    c = classify(ss)
    if c["A"]:
        return "忌", "A绝对专忌(上朔)"
    if c["C"]:
        return "宜", "C大吉神且无A → 宜（缺陷：跳过B检查）"
    if c["B_zhuang"] or c["B_tong"]:
        if c["C"]:
            return "宜", "B有德可解"
        return "忌", "B无制化"
    if c["D"]:
        return "宜", "D宜神"
    return "平", "无宜神=平"


def adjudicate_new(ss):
    """v3 修正版：先 B 后 C；保留未知与多判断。"""
    c = classify(ss)
    fired = []
    # 记录每个神煞处置（多判断并存）
    for x in c["A"]:
        fired.append((x, "A绝对专忌→忌"))
    for x in c["B_zhuang"]:
        fired.append((x, "B专忌(德亦犹忌)→忌"))
    for x in c["B_tong"]:
        fired.append((x, "B通忌(可解)"))
    for x in c["C"]:
        fired.append((x, "C大吉神(解诸凶)"))
    for x in c["D"]:
        fired.append((x, "D一般宜神"))
    for x in c["E"]:
        fired.append((x, "E俗忌(不污染正式裁决)"))
    for x in c["unknown"]:
        fired.append((x, "未归类→未知"))

    # 1. 绝对专忌
    if c["A"]:
        return "忌", "A绝对专忌(上朔，虽吉神不并)", fired
    # 2. 专忌（德也不能解）——这是修正点：必须在 C 之前判
    if c["B_zhuang"]:
        return "忌", "B专忌(" + "、".join(sorted(c["B_zhuang"])) + ")，德亦犹忌", fired
    # 3. 通忌：看制化（C德可解；无德则忌；但“有德仍忌”存疑→未知）
    if c["B_tong"]:
        has_de = bool(c["C"])
        # 制化存疑标记（数据曾见“有德仍忌”，如 02-23 天德+月害标忌）
        doubt = has_de and bool(c["B_tong"] & {"月害", "月厌"})
        if has_de and not doubt:
            return "宜", "B通忌+德解(" + "、".join(sorted(c['C'])) + ")→宜/平", fired
        if has_de and doubt:
            return "未知", "B通忌+德，但该类通忌曾见“有德仍忌”→制化存疑，保留未知", fired
        return "忌", "B通忌无制化", fired
    # 4. C 大吉神（此时已无 A/B）
    if c["C"]:
        # 若同时存在未归类神煞，仍可宜，但标注
        return ("宜", "C大吉神，无A/B→宜" + ("（含未归类：未知风险）" if c["unknown"] else ""), fired)
    # 5. D 宜神
    if c["D"]:
        return "宜", "D一般宜神，无A/B/C→宜/平", fired
    # 6. 无宜神 = 默认许可（平/可用），不是忌
    if c["unknown"]:
        return "未知", "无已知宜忌，但含未归类神煞→未知", fired
    return "平", "无A/B/C/D→平/可用(默认许可，不是忌)", fired


# 2024 五条失配（只作开发/诊断，不作验证）
CASES = [
    {"date": "2024-02-01", "gz": "乙未", "ss": ["月破", "月德合"], "label": "宜"},
    {"date": "2024-02-14", "gz": "戊申", "ss": ["月破", "月厌", "往亡"], "label": "宜"},
    {"date": "2024-01-27", "gz": "庚寅", "ss": ["除", "天德", "月德"], "label": "忌"},
    {"date": "2024-02-16", "gz": "庚戌", "ss": ["三合", "四相", "天喜", "成", "月恩"], "label": "忌"},
    {"date": "2024-02-23", "gz": "丁巳", "ss": ["天德", "平", "月害"], "label": "忌"},
    # 合成对照：证明“C 压 B”缺陷（旧=宜，新=忌）
    {"date": "SYN-天德+往亡", "gz": "—", "ss": ["天德", "往亡"], "label": "(合成)"},
    {"date": "SYN-天德+月破(无合)", "gz": "—", "ss": ["天德", "月破"], "label": "(合成)"},
]


def main():
    rows = []
    for case in CASES:
        v_old, why_old = adjudicate_old(case["ss"])
        v_new, why_new, fired = adjudicate_new(case["ss"])
        rows.append({
            "date": case["date"], "gz": case["gz"], "shensha": case["ss"],
            "label_2024": case["label"],
            "old_verdict": v_old, "old_why": why_old,
            "new_verdict": v_new, "new_why": why_new,
            "fired_multi": [{"shensha": x, "disposition": d} for x, d in fired],
            "old_vs_new_differ": v_old != v_new,
            "new_vs_label": ("一致" if v_new == case["label"] else
                             ("未知(未硬判)" if v_new == "未知" else "失配")),
        })
    payload = {
        "meta": {
            "date": "2026-12-17", "batch": "20261217_r7",
            "fix": "v3 先判 B类(专忌/通忌)再决定 C；修复 r6 第2步 C 直接返回宜、跳过 B 的缺陷。",
            "principles": [
                "A绝对专忌(上朔) > B专忌(德亦犹忌) > B通忌(看制化) > C > D > 默认许可(平)。",
                "多判断并存：每个成立神煞各自记录处置，不压成单一总分。",
                "未知保留：未归类神煞、或通忌“有德仍忌”存疑 → 未知，不硬判。",
                "无宜神=平/可用，不是忌。",
                "2024 两月只作开发/失配，不作独立验证。",
            ],
            "warning": "不作现实吉凶预测；只修正裁决结构与展示 old/new 分歧。",
        },
        "classes": {
            "A_abs": sorted(A_ABS), "B_zhuangji": sorted(B_ZHUAN),
            "B_tongji": sorted(B_TONG), "C_de": sorted(C_DE), "D_yi": sorted(D_YI),
            "E_su": sorted(E_SU),
        },
        "rows": rows,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=str)

    print("date             gz     old->new     label  newVsLabel  (differ)")
    for r in rows:
        print(f"{r['date']:<16} {r['gz']:<5} {r['old_verdict']:>3}->{r['new_verdict']:<5} "
              f"{r['label_2024']:<6} {r['new_vs_label']:<10} {'*' if r['old_vs_new_differ'] else ''}")
    print("\n关键修正示例：")
    for r in rows:
        if r["old_vs_new_differ"]:
            print(f"  {r['date']}: 旧={r['old_verdict']} 新={r['new_verdict']}  ({r['new_why']})")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
