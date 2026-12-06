# -*- coding: utf-8 -*-
"""五运六气 2027–2035 前瞻预测 v2（不改 v1） · 2026-12-06

v1：wuyun_predictions_2026_2035_20261216.json，SHA256 3557...，含 2026（已发生/暴露）
    且只列 2026/2028/2031/2033/2034，缺 2027、2029、2030、2032、2035。
v2：只做 2027–2035；排除 2026；按 P01–P10 的候选方向给出 P07 上下半年方向。
    方向性、非数值；2027 结果未发生；生成后冻结。
输出：research/wuyun_predictions_2027_2035_v2_20261206.json
      research/wuyun_predictions_2027_2035_v2_20261206_commitment.json
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import wuyun_liuqi_climate_20261205 as W  # noqa: E402

OUT = os.path.join(ROOT, "research", "wuyun_predictions_2027_2035_v2_20261206.json")
COMMIT = os.path.join(ROOT, "research", "wuyun_predictions_2027_2035_v2_20261206_commitment.json")
V1_HASH = "3557f47109e259d875784d88706ae457a86b2bd5c7d08522fcd4ba535f2a4555"

DIR = {"火": "warmer", "水": "colder", "土": "wetter", "金": "drier", "木": "windier"}


def main():
    preds = []
    for y in range(2027, 2036):
        gz = W.gan_zhi(y); g = gz[0]; z = gz[1]
        elem, tai = W.SUIYUN[g]
        sit = W.SITIAN[z]; zai = W.ZAIQUAN[sit]
        tags = [f"{elem}运{tai}"]
        if g == "戊": tags.append("P01火太过")
        if g == "丙": tags.append("P03水太过")
        if g in ("戊", "丙"):
            tags.append("P02/P04候选" if g == "戊" else "P04候选")
        # P07 方向
        upper = DIR.get(sit[0] if sit[0] in DIR else sit[1], "no_strong")
        lower = DIR.get(zai[0] if zai[0] in DIR else zai[1], "no_strong")
        # 五行取首字：少阴君火→少? 用映射
        sit_elem = {"少阴君火": "火", "少阳相火": "火", "太阴湿土": "土",
                    "阳明燥金": "金", "太阳寒水": "水", "厥阴风木": "木"}[sit]
        zai_elem = {"少阴君火": "火", "少阳相火": "火", "太阴湿土": "土",
                    "阳明燥金": "金", "太阳寒水": "水", "厥阴风木": "木"}[zai]
        upper = DIR[sit_elem]; lower = DIR[zai_elem]
        pred = {
            "year": y, "gz": gz, "yun": f"{elem}运{tai}",
            "sitian": sit, "zaiquan": zai,
            "tags": tags + [f"司天{sit}", f"在泉{zai}"],
            "p07": {"boundary": "大暑（候选；立秋敏感性）",
                    "upper_half": sit, "upper_direction": upper,
                    "lower_half": zai, "lower_direction": lower,
                    "confidence": "low", "note": "P07 方向性；五行到气候只取粗方向，不作数值。"},
            "primary": g in ("戊", "丙"),
            "confidence": "medium" if gz == "戊申" else ("low" if g not in ("戊", "丙") else "low"),
        }
        if gz == "戊申":
            pred["p02"] = {"direction": "summer_heat above baseline", "confidence": "medium",
                           "basis": "P02 天符火年（戊申）"}
        if gz == "辛亥":
            pred["p03_reverse"] = {"direction": "winter_cold below baseline", "confidence": "low",
                                   "basis": "P03 反向：水运不及"}
        preds.append(pred)
    meta = {
        "date": "2026-12-06", "version": "v2",
        "status": "FROZEN_PROSPECTIVE_2027_2035",
        "excludes_2026": "2026 已发生/项目层面暴露，不作严格前瞻",
        "v1": "research/wuyun_predictions_2026_2035_20261216.json",
        "v1_sha256": V1_HASH,
        "station": "CHM00054511 BEIJING",
        "baseline": "1991-2020 station climatology, computed only after freeze",
        "rules": ["P01-P10 原典命题", "P07 岁半=大暑（主）/立秋（敏感）", "方向性，非数值",
                  "不得看到 2027+ 结果后改方向/指标/站点", "修订另建 v3"],
        "note": "v2 只补 2027–2035；不覆盖 v1；2026 不在 v2。",
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "predictions": preds}, f, ensure_ascii=False, indent=1)
    h = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    commit = {"file": os.path.basename(OUT), "sha256": h, "date": "2026-12-06",
              "status": "FROZEN_PROSPECTIVE_2027_2035", "v1_sha256": V1_HASH,
              "note": "v2 生成于 2027 之前；未读取 2027+ 观测；不修改 v1。"}
    with open(COMMIT, "w", encoding="utf-8") as f:
        json.dump(commit, f, ensure_ascii=False, indent=1)
    print("wrote", OUT, "sha256", h)
    print("wrote", COMMIT)
    for p in preds:
        print(p["year"], p["gz"], p["yun"], p["sitian"], p["zaiquan"],
              p["p07"]["upper_direction"], p["p07"]["lower_direction"], p["primary"])


if __name__ == "__main__":
    main()
