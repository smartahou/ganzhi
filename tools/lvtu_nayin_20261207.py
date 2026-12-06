# -*- coding: utf-8 -*-
"""早期术数生成机制 · 音律/纳音/斗建/岁星 检验 · 2026-12-07 (r8)

依据《淮南子·天文训》(ctext 天文訓)：
  - 三分损益十二律：下生者倍(×2/3)，上生者四(×4/3)（n3070）。
  - 律数：黃鍾81 林鍾54 太蔟72 南呂48 姑洗64 應鍾42 蕤賓57 大呂76 夷則51 夾鍾68 無射45 仲呂60。
  - 一律生五音，十二律为六十音，因而六之，六六三十六，三百六十音以当一岁之日。
  - 干支日配律：甲子仲呂之徵、丙子夾鍾之羽、戊子黃鍾之宮、庚子無射之商、壬子夷則之角。
  - 斗建：斗指子冬至、十五日一节气、音比黃鐘...
  - 二十八宿距度（n3072）：角12亢9氐15房5心5尾18箕11¼斗26牵牛8须女12虚10危17营室16东壁9奎16娄12胃14昴11毕16觜嶲2参9东井33舆鬼4柳15星7张18翼18轸17。

输出：research/lvtu_nayin_20261207.json
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "lvtu_nayin_20261207.json")

# (律名, 淮南子律数, 生法: 下=takes 2/3, 上=takes 4/3, None=黄钟本)
LU = [
    ("黄钟", 81, None), ("林钟", 54, "下"), ("太蔟", 72, "上"), ("南吕", 48, "下"),
    ("姑洗", 64, "上"), ("应钟", 42, "下"), ("蕤宾", 57, "上"), ("大吕", 76, "上"),
    ("夷则", 51, "下"), ("夹钟", 68, "上"), ("无射", 45, "下"), ("仲吕", 60, "上"),
]
GAN = list("甲乙丙丁戊己庚辛壬癸")
ZHI = list("子丑寅卯辰巳午未申酉戌亥")
# 五音对应（淮南子：黄钟宫、太蔟商、姑洗角、林钟徵、南吕羽）
WUYIN = {"宫": "黄钟", "商": "太蔟", "角": "姑洗", "徵": "林钟", "羽": "南吕"}
# 干支日配律（天文训原文，子日）
GANZHI_RI_LU = {"甲子": "仲吕(徵)", "丙子": "夹钟(羽)", "戊子": "黄钟(宫)",
                "庚子": "无射(商)", "壬子": "夷则(角)"}


def sanfen():
    """三分损益：从黄钟81起，按 下×2/3 / 上×4/3 生成；返回精确分数与取整。"""
    from fractions import Fraction
    rows = []
    cur = Fraction(81)
    rows.append(("黄钟", Fraction(81), "本"))
    for name, num, mode in LU[1:]:
        cur = cur * (Fraction(2, 3) if mode == "下" else Fraction(4, 3))
        rows.append((name, cur, mode))
    return [{"律": n, "精确": str(fr), "小数": round(float(fr), 3), "淮南子律数": num, "生法": mode}
            for (n, fr, mode), (_, num, _) in zip(rows, LU)]


def counts():
    return {
        "一均五音": 5,
        "十二律×5": 12 * 5,            # =60音
        "×6": 12 * 5 * 6,               # =360音
        "三百六十音当岁日": "360音 = 一年360日之数（天文训明文）",
        "含义": "以律为准的音数体系，是后世纳音（六十甲子配五行）的算术前身：60音对应六十甲子。",
    }


def doujian():
    # 斗建：子月冬至起，15日一节气；列12律配月建（简）
    seq = [("子", "冬至", "黄钟"), ("丑", "大寒", "无射"), ("寅", "立春/雨水", "南吕/夷则"),
           ("卯", "春分", "夹钟/蕤宾"), ("辰", "谷雨", "姑洗"), ("巳", "小满", "太蔟"),
           ("午", "夏至", "黄钟"), ("未", "大暑", "太蔟"), ("申", "处暑", "姑洗"),
           ("酉", "秋分", "蕤宾"), ("戌", "霜降", "夷则"), ("亥", "小雪", "无射")]
    return {"rule": "斗柄所指定月建；十五日一节气；音比某律",
            "monthbuild_lu": [{"支": a, "节气": b, "律": c} for a, b, c in seq],
            "note": "斗建=历法约定；律配=数学/象征；二者由'斗柄'观测与'律数'算术耦合。"}


def xiu28():
    du = {"角": 12, "亢": 9, "氐": 15, "房": 5, "心": 5, "尾": 18, "箕": 11.25,
          "斗": 26, "牵牛": 8, "须女": 12, "虚": 10, "危": 17, "营室": 16, "东壁": 9,
          "奎": 16, "娄": 12, "胃": 14, "昴": 11, "毕": 16, "觜嶲": 2, "参": 9,
          "东井": 33, "舆鬼": 4, "柳": 15, "星": 7, "张": 18, "翼": 18, "轸": 17}
    vals = list(du.values())
    return {"n": len(vals), "sum": round(sum(vals), 2), "min": min(vals), "max": max(vals),
            "note": "淮南子距度；极不等(2°~33°)，非28等分；sum≈365¼度。",
            "verdict": "28宿是选定的宿数与真实距度，不是把天球28等分。"}


def suixing():
    return {"rule": "岁星12岁行28宿(天文训：太阴在四仲行三宿、四钩行二宿，二八十六三四十二)",
            "true_period_year": 11.86,
            "superchen": "12年名义 vs 11.86真实 → 超辰补偿(约定)；无统一恒等式",
            "six_day_shift": "岁迁六日(天文训)，七十岁复至甲子；与上朔6n同源假设",
            "verdict": "岁星有真核(11.86)，纪年体系是约定+补偿;6日推移是历法算术。"}


def main():
    payload = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r8",
                 "source": "《淮南子·天文训》ctext 天文訓",
                 "scope": "自然周期/历法约定/数学生成/象征取义 分别标注。"},
        "sanfen_sunyi_12lu": sanfen(),
        "shengcheng_counts": counts(),
        "wuyin_to_lu": WUYIN,
        "ganzhiri_to_lu": GANZHI_RI_LU,
        "doujian": doujian(),
        "ershibaxiu": xiu28(),
        "suixing_taisui": suixing(),
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=str)

    print("三分损益十二律：")
    for r in payload["sanfen_sunyi_12lu"]:
        print(f"  {r['律']:<3} 精确{r['精确']!s:<10} 小数{r['小数']:<7} 律数{r['淮南子律数']:<3} 生法{r['生法']}")
    print("音数：一均5 →", payload["shengcheng_counts"]["十二律×5"], "→",
          payload["shengcheng_counts"]["×6"], "(当岁日)")
    print("干支配律(子日):", GANZHI_RI_LU)
    print("28宿 sum:", payload["ershibaxiu"]["sum"], "min/max:", payload["ershibaxiu"]["min"], payload["ershibaxiu"]["max"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
