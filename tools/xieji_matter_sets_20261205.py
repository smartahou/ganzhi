# -*- coding: utf-8 -*-
"""把《协纪辨方书》卷十一“用事宜忌”解析为 事项→所忌集合。

目的：不是复刻全部铺注，而是检验“从重”能否写成严重度全序 max。
若各事项的所忌集合大量不可比（互不包含），则“取上界”在全称意义上不良定义。

输出：research/xieji_matter_sets_20261205.json
"""
import io
import json
import os
import re
from itertools import combinations

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "原典库", "协纪辨方书__卷11.txt")
OUT = os.path.join(ROOT, "research", "xieji_matter_sets_20261205.json")

# 卷十一出现的忌神名（按长度降序做最长匹配）
SHA = [
    "土王用事後", "月建", "月破", "平日", "收日", "滿日", "閉日", "開日",
    "劫煞", "災煞", "月煞", "月刑", "月害", "月厭", "厭對", "大時", "遊禍",
    "天吏", "四廢", "往亡", "五墓", "四忌", "四窮", "兵禁", "大煞", "八專",
    "專日", "伐日", "五離", "九空", "歸忌", "天賊", "小耗", "大耗", "四耗",
    "五虛", "九焦", "土府", "土符", "地囊", "復日", "重日", "血支", "血忌",
    "天火", "九坎", "招搖", "咸池", "八風", "觸水龍", "地火", "死神", "死氣",
    "四擊", "遊禍", "月虛", "五富", "天恩", "天赦", "天願", "月恩", "四相",
    "時徳", "王日", "民日", "三合", "六合", "五合", "開日", "成日", "危日",
    "破日", "除日", "滿日", "收日", "閉日", "建日", "平日", "定日", "執日",
]
SHA = sorted(set(SHA), key=len, reverse=True)

# 60 事顺序（卷十一开头的通书六十事）；用于给忌集块一个可读标签
MATTERS = [
    "祭祀", "祈福", "求嗣", "上冊受封", "上表章", "襲爵受封", "會親友", "入學",
    "冠帶", "出行", "上官赴任", "臨政親民", "結婚姻", "納采問名", "嫁娶",
    "進人口", "移徙", "遠迴", "安牀", "解除", "沐浴", "剃頭", "整手足甲",
    "求醫療病", "療目", "針刺", "裁衣", "築隄防", "修造動土", "豎柱上梁",
    "修倉庫", "鼓鑄", "苫蓋", "經絡", "醞釀", "開市", "立券", "交易", "納財",
    "開倉庫", "出貨財", "修置産室", "開渠穿井", "安碓磑", "補垣塞穴",
    "掃舍宇", "修飾垣墻", "平治道塗", "破屋壊垣", "伐木", "捕捉", "畋獵",
    "取魚", "乘船渡水", "栽種", "牧養", "納畜", "破土", "安葬", "啓攢",
]


def parse_sha(line):
    out = []
    i = 0
    while i < len(line):
        for w in SHA:
            if line.startswith(w, i):
                out.append(w)
                i += len(w)
                break
        else:
            i += 1
    # 去重保序
    seen = set(); res = []
    for x in out:
        if x not in seen:
            seen.add(x); res.append(x)
    return res


def main():
    text = io.open(SRC, encoding="utf-8").read()
    lines = [ln.strip().strip("　") for ln in text.splitlines()]
    blocks = []
    for ln in lines:
        if ln.startswith("忌") and len(ln) > 1:
            s = ln[1:]
            blocks.append({"raw": s, "sha": parse_sha(s)})
    # 给块编号；事项标签用 60 事顺序近似（不强行断言一一对应）
    for i, b in enumerate(blocks):
        b["idx"] = i
        b["matter_guess"] = MATTERS[i] if i < len(MATTERS) else None
    # 只取有 3 个以上煞的块做集合关系
    good = [b for b in blocks if len(b["sha"]) >= 3]
    sets = [set(b["sha"]) for b in good]
    pair = {"subset": 0, "superset": 0, "equal": 0, "incomparable": 0, "n": 0}
    examples_incomp = []
    for i, j in combinations(range(len(good)), 2):
        A, B = sets[i], sets[j]
        pair["n"] += 1
        if A == B:
            pair["equal"] += 1
        elif A < B:
            pair["subset"] += 1
        elif B < A:
            pair["superset"] += 1
        else:
            pair["incomparable"] += 1
            if len(examples_incomp) < 8:
                examples_incomp.append({
                    "i": good[i]["matter_guess"], "j": good[j]["matter_guess"],
                    "only_i": sorted(A - B), "only_j": sorted(B - A),
                })
    # 天吏/月害：在同时含两者的块中，比较集合包含
    both = [b for b in good if "天吏" in b["sha"] and "月害" in b["sha"]]
    tl_vs_yh = []
    for b in both:
        A, B = set(b["sha"]), set(b["sha"])
        tl_vs_yh.append({
            "matter": b["matter_guess"],
            "has_tianli": "天吏" in A, "has_yuehai": "月害" in B,
            "tianli_minus_yuehai": sorted(A - B),  # 同一块内无意义，仅占位
        })
    # 统计每个煞在多少块中出现；月破/天吏/月害/月厭 的共现
    freq = {}
    for b in good:
        for s in b["sha"]:
            freq[s] = freq.get(s, 0) + 1
    co = {}
    for a, c in [("天吏", "月害"), ("天吏", "月破"), ("月害", "月破"),
                 ("月厭", "月破"), ("月建", "月破")]:
        co[f"{a}+{c}"] = sum(1 for b in good if a in b["sha"] and c in b["sha"])
    payload = {
        "meta": {
            "date": "2026-12-05",
            "source": "《欽定協紀辨方書》卷十一“用事”各事項宜忌條；四庫全書本維基文庫轉錄。",
            "note": "忌集塊按原文‘忌…’行抽取；matter_guess 僅按六十事順序近似標註，未逐條校對事項標題，集合關係分析不依賴該標籤。",
        },
        "n_blocks": len(blocks), "n_good": len(good),
        "pair_relations": pair,
        "incomparable_examples": examples_incomp,
        "cooccurrence": co,
        "freq_top": sorted(freq.items(), key=lambda kv: -kv[1]),
        "blocks": good,
        "conclusion_hint": "若 incomparable 占比高，則各事項的所忌集合不是全序；‘從重取上界’只能是局部規則，不能作為全書統一裁決。",
    }
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print("blocks", len(blocks), "good", len(good))
    print("pair", pair)
    print("co", co)
    print("top", payload["freq_top"][:12])
    for e in examples_incomp[:5]:
        print("INCOMP", e)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
