# -*- coding: utf-8 -*-
"""
太乙长周期神将生成 · 2026-12-05

原典：《太乙金镜式经》卷05（四库全书本，维基文库 oldid 773936）。
已入库：research/原典库/太乙金镜式经__卷05.txt

实现：
  五福（225年，45年一宫，乾/艮/巽/坤/中）
  大游（元法4320，小周288，36年一宫，起7宫，不游中五）
  小游（大周240，小周24，3年一宫，起1宫；与岁计太乙同构）
  君基（360年，30年一邦，12邦，起戌）
  臣基（360年，小周36，3年一邦）
  民基（360年，12邦，1年一邦）
  四神/天乙/直符（180年，36年一纪，3年一宫，九宫+绛/明/玉）
  地乙：卷05标题有，正文未给独立推法；标未知。

真实算例：
  开元十二年甲子（724），积年13,331；五福在辽东黄始宫，入宫11年。
  同积年大游：元法4320余371，小周288余83 → 9宫，入宫12年（文末“三百七十一年”与371合）。
  小游积年3,361 → 1宫，入宫2年（与核心岁计太乙同构）。

输出：research/taiyi_longperiod_20261205.json
"""

import json
import os
from math import gcd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "taiyi_longperiod_20261205.json")

WUFU = [
    ("黄秘宫", "乾", "西河乾地/西北"),
    ("黄始宫", "艮", "辽东艮地/东北"),
    ("黄室宫", "巽", "东吴巽地/东南"),
    ("黄庭宫", "坤", "西蜀坤地/西南"),
    ("玄师宫", "中", "京都洛阳/中原"),
]
DAYOU = [7, 8, 9, 1, 2, 3, 4, 6]
XIAOYOU = [1, 2, 3, 4, 6, 7, 8, 9]
BANG = ["戌", "亥", "子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉"]
SISHEN = [1, 2, 3, 4, 5, 6, 7, 8, 9, "绛", "明", "玉"]
TIANYI = [6, 7, 8, 9, 1, 2, 3, 4, 5, "绛", "明", "玉"]
ZHIFU = [5, 6, 7, 8, 9, 1, 2, 3, 4, "绛", "明", "玉"]


def wufu(jiyuan):
    p = (jiyuan - 1) % 225
    idx = p // 45
    year_in = p % 45 + 1
    name, pos, direction = WUFU[idx]
    return {"jiyuan": jiyuan, "p": p, "palace_index": idx, "palace": name,
            "position": pos, "direction": direction, "year_in": year_in}


def dayou(jiyuan):
    r = jiyuan % 4320
    s = r % 288
    idx = s // 36
    year_in = s % 36 + 1
    return {"jiyuan": jiyuan, "yuan_year": r, "zhou_year": s,
            "palace_index": idx, "palace": DAYOU[idx], "year_in": year_in}


def xiaoyou(jiyuan):
    p = jiyuan % 240
    s = p % 24
    idx = s // 3
    year_in = s % 3 + 1
    return {"jiyuan": jiyuan, "p": p, "zhou_year": s,
            "palace_index": idx, "palace": XIAOYOU[idx], "year_in": year_in}


def junji(jiyuan):
    p = jiyuan % 360
    idx = p // 30
    return {"jiyuan": jiyuan, "p": p, "bang_index": idx, "bang": BANG[idx],
            "year_in": p % 30 + 1}


def chenji(jiyuan):
    r = jiyuan % 360
    s = r % 36
    idx = s // 3
    return {"jiyuan": jiyuan, "p": r, "small_cycle_year": s,
            "bang_index": idx, "bang": BANG[idx], "year_in": s % 3 + 1}


def minji(jiyuan):
    r = jiyuan % 360
    idx = r % 12
    return {"jiyuan": jiyuan, "p": r, "bang_index": idx, "bang": BANG[idx]}


def _sanshen(jiyuan, order, label):
    r = jiyuan % 180
    ji = r // 36 + 1
    s = r % 36
    idx = s // 3
    return {"jiyuan": jiyuan, "p": r, "ji": ji, "ji_year": s % 36,
            "palace_index": idx, "palace": order[idx], "year_in": s % 3 + 1,
            "label": label}


def sishen(jiyuan):
    return _sanshen(jiyuan, SISHEN, "四神")


def tianyi(jiyuan):
    return _sanshen(jiyuan, TIANYI, "天乙")


def zhifu(jiyuan):
    return _sanshen(jiyuan, ZHIFU, "直符")


def lcm(a, b):
    return a // gcd(a, b) * b


def lcm_all(xs):
    r = 1
    for x in xs:
        r = lcm(r, x)
    return r


# 真实算例：开元十二年甲子（724），积年13,331
JY = 13331
EXAMPLES = {
    "year": 724,
    "jiyuan": JY,
    "wufu": wufu(JY),
    "dayou": dayou(JY),
    "xiaoyou": xiaoyou(3361),
    "junji": junji(JY),
    "chenji": chenji(JY),
    "minji": minji(JY),
    "sishen": sishen(JY),
    "tianyi": tianyi(JY),
    "zhifu": zhifu(JY),
}

PERIODS = {
    "五福": 225, "大游": 288, "小游": 24, "君基": 360, "臣基": 36,
    "民基": 12, "四神": 36, "天乙": 36, "直符": 36,
}
CORE = 72
PALACE_LAYER = [45, 36, 3, 30, 3, 1, 3, 3, 3]
YEAR_LAYER = [225, 288, 24, 360, 36, 12, 36, 36, 36]
YUANJI_LAYER = [225, 4320, 240, 360, 360, 360, 180, 180, 180]
COMBINED_PALACE = lcm_all([CORE] + PALACE_LAYER)
COMBINED_YEAR = lcm_all([CORE] + YEAR_LAYER)
COMBINED_YUANJI = lcm_all([CORE] + YUANJI_LAYER)
WITH_EXTRA = lcm_all([CORE] + YUANJI_LAYER + [4560, 456])

# 教学计算：把五福积年13,331同时代入其他神将，只为展示函数形式；
# 未经原典证明这些神将在724年共用同一积年，不能当历史盘局。
TEACHING_NOTE = "以下君基/臣基/民基/四神/天乙/直符用13,331仅为函数演示；" \
                "各神将的独立历元/积年未由原典证明相同，不能作为724年历史盘局。"
for k in ("junji", "chenji", "minji", "sishen", "tianyi", "zhifu"):
    EXAMPLES[k]["historical_use"] = False
    EXAMPLES[k]["note"] = TEACHING_NOTE
EXAMPLES["wufu"]["historical_use"] = True
EXAMPLES["dayou"]["historical_use"] = "partial: 371元法与原文合；宫位为推算"
EXAMPLES["xiaoyou"]["historical_use"] = "structural: 与核心岁计太乙同构"

# 五福宫位/入宫年对相位的可辨识性
WUFU_INFO = {
    "palace_only_candidates": 225 // 5,   # 45 phases per palace
    "palace_and_year_candidates": 1,      # palace+year -> unique mod225
    "one_year_offset_sensitivity": "宫位对55/56两年相同（均黄始），入宫年11/12不同；"
                                   "故宫位不能区分一年偏移，入宫年可以。",
}

PAYLOAD = {
    "meta": {
        "date": "2026-12-05",
        "source": "《太乙金镜式经》卷05（维基文库 oldid 773936）；"
                  "research/原典库/太乙金镜式经__卷05.txt。",
        "scope": "长周期神将的历元、周期、宫位、入宫年；真实开元甲子算例；"
                 "与核心72局的周期耦合。不判吉凶。",
    },
    "examples": EXAMPLES,
    "periods": PERIODS,
    "core_period": CORE,
    "period_layers": {
        "palace_min": {"values": PALACE_LAYER, "lcm_with_core": COMBINED_PALACE},
        "with_year_in": {"values": YEAR_LAYER, "lcm_with_core": COMBINED_YEAR},
        "with_yuanji": {"values": YUANJI_LAYER, "lcm_with_core": COMBINED_YUANJI},
        "with_4560_456": {"lcm_with_core": WITH_EXTRA},
    },
    "teaching_note": TEACHING_NOTE,
    "wufu_identifiability": WUFU_INFO,
    "checks": [
        {"item": "五福开元甲子",
         "expected": "辽东黄始宫，入宫11年",
         "got": f"{EXAMPLES['wufu']['direction']}，入宫{EXAMPLES['wufu']['year_in']}年",
         "match": EXAMPLES["wufu"]["palace_index"] == 1 and EXAMPLES["wufu"]["year_in"] == 11},
        {"item": "大游元法",
         "expected": "积年13331以4320除余371",
         "got": EXAMPLES["dayou"]["yuan_year"],
         "match": EXAMPLES["dayou"]["yuan_year"] == 371},
    ],
    "conclusions": [
        "五福：225年一周，45年一宫，顺序乾（黄秘）→艮（黄始）→巽（黄室）→坤（黄庭）→中（玄师）；用(积年−1) mod225，开元甲子13,331得黄始、入宫11年，与原文合。",
        "大游：元法4320、小周288、36年一宫、起7宫不游中五；13,331 mod4320=371，371 mod288=83，得9宫、入宫12年；371与原文‘三百七十一年’合。",
        "小游：大周240、小周24、3年一宫、起1宫；3,361得1宫、入宫2年，与核心岁计太乙同构（小游即岁计太乙的另一种积年口径）。",
        "君基30年一邦、臣基3年一邦、民基1年一邦，均360年12邦，起戌顺行。",
        "四神/天乙/直符：180年、36年一纪、3年一宫，九宫+绛/明/玉共12位；四神起1宫、天乙起6宫、直符起5宫。",
        "核心72局+五福+大游+小游+三基+四神/天乙/直符：宫位层lcm=360；含入宫年层lcm=7200；含元纪标签（大游4320、小游240等）lcm=21600；再加候选4560/456得410400。",
        "因此136800只是{360,240,225,288,4560,456}这组的共同倍数；它没有纳入大游元法4320，若纳入则升至410400。7200只是‘含入宫年’层，21600是‘含元纪’层，都不是已证的完整盘局最小周期。",
        "五福宫位只有5种，单看宫位可容45个相位；加‘入宫年’才唯一确定 mod225。宫位不能区分一年偏移，入宫年可以。",
        "地乙：卷05标题有，正文未给独立推法；标未知，不臆造。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=str)
    print("examples", json.dumps(EXAMPLES, ensure_ascii=False, indent=1))
    print("period layers", COMBINED_PALACE, COMBINED_YEAR, COMBINED_YUANJI, WITH_EXTRA)
    print("checks", PAYLOAD["checks"])
    print("wrote", OUT)
