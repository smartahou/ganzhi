# -*- coding: utf-8 -*-
"""命局信息容量 + 盲测功效 · 2026-12-07 (r11)

立场（严格）：不预设有效/无效。本脚本只做**可计算的事实**：
 (1) 四柱命局的**精确组合数**与**信息比特上限**（信道容量）。
 (2) "同八字"多重性的**量级**（历史上约多少人共享同一命局）。
 (3) 流派用神分歧的**逻辑必然**（扶抑/调候/格局 三个不同目标函数可在同一盘给出不同用神）。
 (4) 双盲强迫选择检验的**功效**（需要多少命中才显著）——用于**验证或否证**预测力，二者皆可。
含义的**正确**读法：容量上限说明"仅凭命局"最多携带 ~19 比特，
故**完整预测必然（且传统确实）动用时间(大运流年)+地域+家庭+行为等变量**——
**这不是术数无效的证明，而是"预测需要完整体系而非仅命局"的结构性理由**（负责人 r11 指示）。
"""
import json
import os
from math import log2

try:
    from math import comb  # 3.8+
except ImportError:
    def comb(n, k):
        if k < 0 or k > n:
            return 0
        k = min(k, n - k)
        r = 1
        for i in range(k):
            r = r * (n - i) // (i + 1)
        return r

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "bazi_capacity_20261207.json")


def sizhu_space():
    """精确组合数：年柱60 × 月柱(每年干12月支) × 日柱60 × 时柱(每日干12时支)。
    月干由年干经五虎遁定、时干由日干经五鼠遁定 ⇒ 月/时干非自由。"""
    year = 60
    month = 12           # 月支12；月干由年干确定
    day = 60
    hour = 12            # 时支12；时干由日干确定
    total = year * month * day * hour
    return {"年柱": year, "月柱": month, "日柱": day, "时柱": hour,
            "四柱组合总数": total,
            "log2_比特": round(log2(total), 3),
            "说明": "四柱命局的可辨识组合 ≈ 5.18e5，信息上限 ≈ 19 比特。"}


def multiplicity():
    n_charts = 60 * 12 * 60 * 12
    ever_humans = 1.17e11  # 历史累计出生约 1000 亿量级（常用估计，量级用）
    living = 8.0e9
    return {"命局数": n_charts,
            "历史累计出生(估)": ever_humans,
            "历史平均每命局人数": round(ever_humans / n_charts, 0),
            "现存人口平均每命局人数": round(living / n_charts, 0),
            "含义": "同一命局在历史上约被 20 万人以上共享、现存约 1.5 万人共享。"
                    "故'仅命局'不可能唯一决定个体命运；差异须由大运/流年/地域/家庭/行为等承载。"
                    "这是**结构性事实**，不是有效性判断。"}


def uplift_bits():
    """加入大运/流年后，命局+时运 的近似信息量（示意，非精确常数）。"""
    s = sizhu_space()
    # 大运：起运方向与起运岁(2类×约10个起运岁)×每步大运柱(60)，粗略示意 10 步
    dayun_states = 2 * 10 * 60
    liunian_states = 60
    combined = s["四柱组合总数"] * dayun_states * liunian_states
    return {"dateun_states(示意)": dayun_states, "liunian": liunian_states,
            "四柱+运年 比特(示意)": round(log2(combined), 2),
            "说明": "即使并入运年，比特量仍远小于'具体人生事件'的信息量——"
                    "故完整预测必然还依赖非命理变量(时代/地域/家庭/行为)。"
                    "这解释'同八字不同命'，并指明研究应把这些变量纳入而非排除。"}


def school_divergence_toy():
    """构造同一盘，三种用神准则可给不同答案——逻辑必然(不依赖真实出生数据)。"""
    # 五行计数示例（虚构计数，只为展示"目标函数不同→结论不同"）
    wuxing = {"木": 1, "火": 3, "土": 2, "金": 1, "水": 1}  # 火旺、水金木弱
    # 准则A 扶抑(抑强扶弱)：身(以日主为例，假设日主木) 弱→用印比(水木)
    fuyi = "水木(扶日主木)"
    # 准则B 调候(调气候)：夏生火炎→用调候水(制火润局)
    tiaohou = "水(调候制火)"
    # 准则C 格局(顺月令成格)：月令火旺→成火局→顺势用木火
    geju = "木火(顺火势)"
    return {"示例五行计数": wuxing,
            "扶抑用神": fuyi, "调候用神": tiaohou, "格局用神": geju,
            "结论": "同一盘在 A/B/C 三准则下可能选出**不同**用神（如扶抑取木、调候取水、格局取火）。"
                    "故'同一八字不同流派不同判断'是**算法目标函数不同**的逻辑必然，非术数自相矛盾。"
                    "研究应显式区分准则并检验哪条在盲测中更准。"}


def blind_test_power():
    """双盲强迫选择检验：k 选一，n 次，命中 h；给出 α=0.05 临界与示例功效。"""
    from math import e
    def binom_tail(n, h, p):
        # P(X>=h | Bin(n,p))
        s = 0.0
        for x in range(h, n + 1):
            s += comb(n, x) * (p ** x) * ((1 - p) ** (n - x))
        return s
    res = {}
    for k in (2, 5):
        p = 1.0 / k
        # 找最小 h 使单尾 p<0.05
        for n in (20, 50, 100):
            crit = None
            for h in range(0, n + 1):
                if binom_tail(n, h, p) < 0.05:
                    crit = h; break
            res[f"k={k}_n={n}"] = {"chance": round(p, 3), "min_hits_for_p<0.05": crit,
                                   "hit_rate_needed": round(crit / n, 3) if crit else None}
    return {"design": "强迫选择(候选含真实项)，预注册，未暴露数据；计算 P(X≥h|Bin(n,1/k))。",
            "results": res,
            "usage": "此检验**既能确立**有效(命中显著超随机)，**也能否证**有效性(命中不超随机)。"
                     "二元/五选一均给临界。成功案例库不计入本检验(须独立盲测)。"}


def main():
    payload = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r11",
                 "stance": "不预设有效/无效；本文件仅陈列可计算事实与检验功效。"},
        "sizhu_space": sizhu_space(),
        "multiplicity": multiplicity(),
        "uplift_bits": uplift_bits(),
        "school_divergence": school_divergence_toy(),
        "blind_test_power": blind_test_power(),
        "correct_reading": "容量上限=命局至多~19比特 ⇒ 完整预测必须并入运年与时地家行等变量"
                           "(负责人 r11 指示)；不是'无效'的证明。盲测功效给出可验证/可否证的门槛。",
    }
    json.dump(payload, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    s = payload["sizhu_space"]; m = payload["multiplicity"]
    print("四柱组合数:", s["四柱组合总数"], f"({s['log2_比特']} bits)")
    print("历史平均每命局人数:", m["历史平均每命局人数"], "现存:", m["现存人口平均每命局人数"])
    print("四柱+运年 bits(示意):", payload["uplift_bits"]["四柱+运年 比特(示意)"])
    print("流派分歧示意:", payload["school_divergence"]["扶抑用神"],
          "/", payload["school_divergence"]["调候用神"], "/", payload["school_divergence"]["格局用神"])
    print("盲测功效:")
    for k, v in payload["blind_test_power"]["results"].items():
        print("  ", k, "chance", v["chance"], "需命中", v["min_hits_for_p<0.05"], "率", v["hit_rate_needed"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
