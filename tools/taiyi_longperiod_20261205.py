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
    "五福": 225, "大游": 288, "小游": 24, "君基": 360, "臣基": 360,
    "民基": 360, "四神": 180, "天乙": 180, "直符": 180,
}
CORE = 72
COMBINED_CORE = lcm_all([CORE] + list(PERIODS.values()))
WITH_EXTRA = lcm_all([COMBINED_CORE, 4560, 456])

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
    "combined_period_core_plus_gods": COMBINED_CORE,
    "combined_with_extra_4560_456": WITH_EXTRA,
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
        "核心72局+五福+大游+小游+三基+四神/天乙/直符的最小共同周期为7200=2^5·3^2·5^2；再加入候选4560/456才得136800。136800不是金镜本文诸神的完整最小周期。",
        "五福宫位只有5种，单看宫位可容45个相位；加‘入宫年’才唯一确定 mod225。宫位不能区分一年偏移，入宫年可以。",
        "地乙：卷05标题有，正文未给独立推法；标未知，不臆造。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=str)
    print("examples", json.dumps(EXAMPLES, ensure_ascii=False, indent=1))
    print("combined core+gods", COMBINED_CORE, "with 4560/456", WITH_EXTRA)
    print("checks", PAYLOAD["checks"])
    print("wrote", OUT)
