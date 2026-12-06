# -*- coding: utf-8 -*-
"""五行 C5 路径消去挑战 · 严格检验与突破 · 2026-12-07 (r10)

挑战（ChatGPT/DeepSeek）：
 五行 = 循环群 C5=Z5。相生 σ=+1、相克 κ=+2。若"关系"只由群元素 φ(路径)=Σ增量 决定，
 则固定起点终点时，插入中介的路径 φ 不变（望远镜消去），C5 **不能**解释"通关/救应改变裁决"。

本脚本严格证明并给出突破：
 (A) 复现消去：φ([κ]) == φ([σ,σ])（起点木、终点土）。故 C5(φ) 单独确实无法区分。
 (B) 中介唯一性：a 到 κ(a) 的单步中介 m 必须 m=a+1（被"生"唯一强制）——C5 解释了"通关中介何以存在且唯一"。
 (C) 判决层 ψ：代入"边型敏感"的判决函子（存在未化解之κ即凶），则 ψ([κ])=凶、ψ([σ,σ])=吉——φ 同、ψ 变。
 (D) 生-非传递：木生火、火生土，但木对土是"克"非"生"；φ 传递(+2)而"生关系"不传递——关系在群层传递、在判决层不传递。
 (E) 结论：挑战对"仅 φ(C5)"成立；由 **双层函子 (φ:→Z5, ψ:→判决幺半群)** 化解——
     通关改的是"词(边序列)"，ψ 敏感于词而非仅端点；C5 的循环结构又保证通关中介存在且唯一。
 (F) 旺衰=独立分级 ω(季节→当令), 空亡=支撑算子 κs(旬支撑外=空)，均是 φ 之外的另一层，不是群关系。
输出：research/wuxing_c5_challenge_20261207.json
"""
import json
import os
import itertools

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "wuxing_c5_challenge_20261207.json")

WX = ["木", "火", "土", "金", "水"]  # 相生序 = index
ix = lambda w: WX.index(w)
SM = "+1(生)"  # σ
KM = "+2(克)"  # κ


def phi(word):
    """路径的群像 φ ∈ Z5：S=+1, K=+2。"""
    s = 0
    for t in word:
        s += 1 if t == "S" else 2
    return s % 5


def endpoint(start, word):
    return WX[(ix(start) + phi(word)) % 5]


# ---------------- (A) 消去复现 ----------------
def part_A():
    a = "木"
    # 木克土：直接一条 κ
    direct = [KM and "K"]
    # 木生火、火生土：两条 σ（通关火）
    mediated = ["S", "S"]
    pa, pm = phi(direct), phi(mediated)
    return {"start": a,
            "direct_word=K": "木→(克)→土", "φ(K)": pa, "endpoint": endpoint(a, direct),
            "mediated_word=S,S": "木→(生)火→(生)土", "φ(S,S)": pm, "endpoint": endpoint(a, mediated),
            "phi_equal": pa == pm,
            "verdict": "φ 相同 ⇒ C5(φ)无法区分直克与通关——挑战成立（对纯 φ 层）。"}


# ---------------- (B) 中介唯一性 ----------------
def part_B():
    res = []
    for a_i in range(5):
        a = WX[a_i]
        b_i = (a_i + 2) % 5
        # 找单步中介 m: a→m 是生(+1)且 m→b 是生(+1)
        meds = [WX[m] for m in range(5)
                if (m - a_i) % 5 == 1 and (b_i - m) % 5 == 1]
        res.append({"a": a, "b": WX[b_i], "mediator(s)": meds,
                    "unique_forced": len(meds) == 1})
    return {"all_pairs": res,
            "claim": "a 到 κ(a) 的单步生-中介唯一 = a+1（如木克土→火）。"
                     "C5 的循环结构强制中介存在且唯一——这正解释为何'通关'用且只能用两位之间的那一行。"}


# ---------------- (C) 判决层 ψ ----------------
def psi_presence(word):
    """判决函子（对抗-存在模型）：路径含未化解 K 即凶，否则吉（生扶）。"""
    return "凶" if "K" in word else "吉"


def part_C():
    a = "木"
    return {"ψ(K)": psi_presence(["K"]), "ψ(S,S)": psi_presence(["S", "S"]),
            "φ(K)": phi(["K"]), "φ(S,S)": phi(["S", "S"]),
            "result": "同 φ(=2)，ψ 由凶→吉。通关改变的是'词(边序列)'，ψ 敏感于词；"
                      "故判决变化由 ψ 承担，非 φ。",
            "verdict": "C5(φ) + 判决函子 ψ = 双层结构，化解挑战。"}


# ---------------- (D) 生-非传递 ----------------
def part_D():
    # 木生火(S), 火生土(S): φ=2=木到土的'克'元素；但'生关系'是否传递？
    a, b, c = "木", "火", "土"
    s_ab = (ix(b) - ix(a)) % 5 == 1   # a生b
    s_bc = (ix(c) - ix(b)) % 5 == 1   # b生c
    s_ac = (ix(c) - ix(a)) % 5 == 1   # a生c?
    return {"木生火": s_ab, "火生土": s_bc, "木生土(直接)": s_ac,
            "φ(木→土)": (ix(c) - ix(a)) % 5,
            "note": "生关系不传递（木不直接生土，反为克）；但群像 +1∘+1=+2 传递。"
                    "关系在群层传递，在'生/克边型'层不传递。"}


# ---------------- (F) 旺衰与空亡作为独立层 ----------------
def part_F():
    # 旺衰 ω：季节(当令五行) —— 独立于关系群的另一层（示例：春木旺、夏火旺、四季土旺、秋金旺、冬水旺）
    season_lord = {"春": "木", "夏": "火", "四季": "土", "秋": "金", "冬": "水"}
    # 空亡 κs：旬支撑。用 Z12 旬；示例日甲子旬空 戌亥
    zhi = list("子丑寅卯辰巳午未申酉戌亥")
    def xunkong(gz_head_index):
        return [(gz_head_index + 10) % 12, (gz_head_index + 11) % 12]
    jiazi_xun_kong = [zhi[i] for i in xunkong(0)]
    return {"旺衰ω": season_lord,
            "旺衰_claim": "旺衰是 ω:季节→当令五行 的独立分级，调制'同关系的效力'，不可由 C5 关系导出。",
            "空亡示例(甲子旬)": jiazi_xun_kong,
            "空亡_claim": "空亡是支撑算子 κs(Z12 旬10 日外的 2 支=空)，是'该元素当下有无载体'的存在/时域条件，非群关系。"}


def main():
    payload = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r10",
                 "topic": "五行 C5 路径消去挑战：严格检验与双层函子突破"},
        "A_elimination": part_A(),
        "B_mediator_uniqueness": part_B(),
        "C_verdict_functor": part_C(),
        "D_sheng_nontransitive": part_D(),
        "F_wanngshuai_kongwang_layers": part_F(),
        "synthesis": {
            "challenge_valid_against": "仅 φ(C5) 单层",
            "resolution": "双层函子：φ:(词,·)→(Z5,+) 给'哪个元素/方位'；ψ:(词,·)→判决幺半群 给'吉凶'。"
                          "通关把词 K 改写为 S·S（φ 不变、ψ 变），C5 结构又保证该中介存在且唯一。",
            "implication": "救应/通关不是加权重或能量，而是'词重写 + 判决函子敏感于边型'；"
                           "纯群(abelian)因望远镜消去不能承载，故必须非仅群的判决层。",
        },
    }
    json.dump(payload, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    A = payload["A_elimination"]
    print("(A) φ(K)=%d φ(S,S)=%d 相等=%s endpoint=%s" % (A["φ(K)"], A["φ(S,S)"], A["phi_equal"], A["endpoint"]))
    print("(B) 中介唯一性：全对皆唯一 =", all(p["unique_forced"] for p in payload["B_mediator_uniqueness"]["all_pairs"]))
    C = payload["C_verdict_functor"]
    print("(C) ψ(K)=%s ψ(S,S)=%s (φ 同) → 通关翻转判决于 ψ 层" % (C["ψ(K)"], C["ψ(S,S)"]))
    D = payload["D_sheng_nontransitive"]
    print("(D) 木生火=%s 火生土=%s 木生土=%s (生不传递,群像+2传递)" % (D["木生火"], D["火生土"], D["木生土(直接)"]))
    F = payload["F_wanngshuai_kongwang_layers"]
    print("(F) 旺衰ω:", F["旺衰ω"], "| 空亡示例:", F["空亡示例(甲子旬)"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
