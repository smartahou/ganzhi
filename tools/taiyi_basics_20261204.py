# -*- coding: utf-8 -*-
"""
太乙基础数学：积年、宫位、天目、计神与周期 · 2026-12-04

据《太乙金镜式经》卷01/02/03（四库本，oldid 773927/773930/…）：
  - 周纪法 360、元法 72、太乙小周 24、纪法 60；
  - 太乙顺行八宫、不游中五、三年一宫；
  - 天目起武德，顺行十六神，遇阴德/大武重留一算；
  - 计神起寅，行十二辰（方向/积年起点待核）；
  - 卷03 五子元立成：72 局，列太乙/天目/主算/大将/参将/客目/客算/大将/参将/计神。

本文只做可确定的基础周期与状态空间；主客算/大将/参将的公式推导留待下一阶段，
不把 72 局表当作已推导公式。
输出：research/taiyi_basics_20261204.json
"""

import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "taiyi_basics_20261204.json")

PALACES = [1, 2, 3, 4, 6, 7, 8, 9]  # 顺行八宫，不游中五

# 十六神（卷02）：从武德起，顺行
SHEN16 = ["武德", "太蔟", "阴主", "阴德", "大义", "地主", "阳德", "和德",
          "吕申", "高丛", "太阳", "太炅", "太神", "大威", "天道", "大武"]
# 遇阴德、大武重留一算 -> 18 步
SHEN18 = []
for s in SHEN16:
    SHEN18.append(s)
    if s in ("阴德", "大武"):
        SHEN18.append(s)
assert len(SHEN18) == 18

ZHOU = 360
YUAN = 72
XIAOZHOU = 24
JI = 60
SHANGYUAN = 1937281  # 上元甲子到唐甲子（卷01）


def taiyi_year(jiyuan):
    r = jiyuan % ZHOU
    r72 = r % YUAN
    r24 = r72 % XIAOZHOU
    palace_index = r24 // 3
    years_in = r24 % 3
    palace = PALACES[palace_index]
    # 天目：72 元内 18 步
    tianmu_index = r72 % 18
    # 计神：起寅，行十二辰；方向未定，本文给逆行候选
    jishen_state = jiyuan % JI
    jishen_reverse = (2 - jishen_state) % 12
    return {
        "jiyuan": jiyuan,
        "r360": r, "r72": r72, "r24": r24,
        "palace": palace, "years_in_palace": years_in,
        "tianmu": SHEN18[tianmu_index], "tianmu_index": tianmu_index,
        "jishen_state": jishen_state,
        "jishen_reverse_branch": "子丑寅卯辰巳午未申酉戌亥"[jishen_reverse],
    }


# 周期验证
def period(keyfn, limit=2000):
    vals = [keyfn(taiyi_year(y)) for y in range(limit)]
    for p in range(1, limit // 2):
        if all(vals[i] == vals[i + p] for i in range(limit - p)):
            return p
    return None


P_PALACE = period(lambda x: x["palace"])
P_TIANMU = period(lambda x: x["tianmu"])
P_JISHEN = period(lambda x: x["jishen_state"])
P_JISHEN_BRANCH = period(lambda x: x["jishen_reverse_branch"])
P_PALACE_TIANMU = period(lambda x: (x["palace"], x["tianmu_index"]))
P_ALL = period(lambda x: (x["palace"], x["tianmu_index"], x["jishen_state"]), 4000)

assert P_PALACE == 24
assert P_TIANMU == 18
assert P_PALACE_TIANMU == 72
assert P_JISHEN == 60
assert P_JISHEN_BRANCH == 12
assert P_ALL == 360

# 前 20 年样例
SAMPLES = [taiyi_year(SHANGYUAN + k) for k in range(20)]

# 七十二局的状态空间：太乙×天目
STATES_72 = []
for r in range(72):
    STATES_72.append({
        "r": r,
        "palace": PALACES[(r % 24) // 3],
        "tianmu": SHEN18[r % 18],
        "tianmu_index": r % 18,
    })
UNIQUE_72 = {(x["palace"], x["tianmu_index"]) for x in STATES_72}
assert len(UNIQUE_72) == 72

# 卷03 五子元表首行（阳局）仅作样例登记，不据此推公式
WUZI_ROW_SAMPLE = {
    "row": "子（阳局首行）",
    "太乙": 1,
    "天目": "武德",
    "主算": 7,
    "主大将": "7坤",
    "主参将": "1乾",
    "客目": "大武",
    "客算": 13,
    "客大将": "3艮",
    "客参将": 9,
    "计神": "寅",
    "source": "太乙金镜式经卷03 五子元立成（阳局）",
}

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "太乙岁计基础：积年/宫位/天目/计神/周期；主客算与大小将公式未推导。",
        "source": "太乙金镜式经卷01–03（四库本）；太乙秘书待对勘。",
    },
    "constants": {
        "周纪": ZHOU, "元法": YUAN, "小周": XIAOZHOU, "纪法": JI,
        "上元积年_to_唐甲子": SHANGYUAN,
        "palaces": PALACES,
        "shen16": SHEN16,
        "shen18": SHEN18,
    },
    "periods": {
        "太乙宫": P_PALACE,
        "天目": P_TIANMU,
        "太乙+天目": P_PALACE_TIANMU,
        "计神状态(60甲子)": P_JISHEN,
        "计神支(仅12支)": P_JISHEN_BRANCH,
        "三者联合": P_ALL,
    },
    "samples": SAMPLES,
    "states72": STATES_72,
    "states72_unique": len(UNIQUE_72),
    "wuzi_row_sample": WUZI_ROW_SAMPLE,
    "conclusions": [
        "太乙宫三年一移、顺行八宫不游中五，周期 24 年（8 宫×3 年）。",
        "天目起武德、顺行十六神，遇阴德/大武重留一算，周期 18 年。",
        "太乙+天目联合周期 lcm(24,18)=72 年，对应卷03 五子元 72 局的状态空间。",
        "计神以 60 年周期计；三者联合 lcm(72,60)=360 年，对应周纪法 360。计神若只取十二支，支周期仅 12 年；60 年周期属于‘积年/纪’状态，不是支本身。",
        "故 72 局不是任意表：它是太乙宫 24 与天目 18 的最小公倍数；360 周纪是再加计神 60 后的联合周期。",
        "主客算/主客大小将的具体公式未推导；卷03 五子元表提供 72 行原典数据，下一阶段用于反推/校验。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    print("periods", PAYLOAD["periods"])
    print("samples")
    for s in SAMPLES[:12]:
        print(" ", s)
    print("72 unique", len(UNIQUE_72))
    print("wrote", OUT)
