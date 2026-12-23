"""制杀评注的运岁可行性。只检验时间约束，不读结局，不校改命例。

python -B -m yuanhai.tools.r45_calendar
"""
import json
from datetime import date
from importlib.util import find_spec
from pathlib import Path

SUPPLEMENT = Path(__file__).resolve().parents[1] / "kb/supplemental"


def _sources():
    rows = {}
    for name in ("effect_challenge_r11u", "control_evidence_r10s"):
        cases = json.loads((SUPPLEMENT / (name + ".json")).read_text(encoding="utf8"))["cases"]
        rows.update({c["id"]: c for c in cases})
    # R10S-01 仅给壬申运，缺流年。R11U-05 的旧表只录制伏判词，此处单列同页时间读法。
    for key in ("R11U-05", "R10S-02", "R10S-04"):
        c = rows[key]
        case = {k: c[k] for k in ("source", "locator", "pillars")}
        if key == "R11U-05":
            if c["pillars"] != ["丙戌", "丙申", "甲午", "丙寅"] or not c["source"].endswith("/v3-048/"):
                raise ValueError("R11U-05 命例或出处变化，需复核运岁")
            case.update(luck="寅", year="丙戌", reading="补录电子整理本时间读法“行寅运丙戌年”，未核影印")
        else:
            case.update(luck=c["context"]["dayun"], year=c["context"]["liunian"])
        yield key, case


def _windows(case):
    from yuanhai.engine import calendar as cal, dayun, experimental_r44
    from yuanhai.tools.r43_calendar import YEAR_DAYS
    from yuanhai.tools.r44_audit import _births

    pillars, luck = case["pillars"], case["luck"]
    births = list(_births(pillars))
    result = {}
    for direction, world in dayun.worlds(pillars[0]).items():
        seq = dayun.dayun_sequence(pillars[1], world["forward"], n=12)
        matches = [(i, gz) for i, gz in enumerate(seq, 1) if gz == luck or gz[1] == luck]
        if not matches:
            continue
        # 十二步内每支仅出现一次。原文只给运支时，不预选顺逆或运干。
        (index, pillar), = matches
        gender = "M" if world["gender"] == "男" else "F"
        rows = []
        for birth, hour, ctx in births:
            step = dayun.dayun_full(ctx, *birth, hour, 0, gender, index)["steps"][-1]
            if step["ganzhi"] != pillar:
                raise ValueError("顺逆排运不一致")
            parts = experimental_r44.intersecting_years(ctx["jd_birth"], step, YEAR_DAYS)
            # 先切开整个运段，再找同名流年，避免把出生丙戌年当作待验的丙戌年。
            part = next((p for p in parts if p["流年"] == case["year"]), None)
            year = part["公历年"] if part else None
            full = bool(part and part["起点"] == cal._lichun_jd_of_year(year)
                        and part["终点"] == cal._lichun_jd_of_year(year + 1))
            rows.append({"birth": date(*birth).isoformat(), "event_year": year,
                         "full_year": full, "days": round(part["交集天数"], 3) if part else 0})
        result[direction] = {"pillar": pillar, "step": index, "rows": rows}
    return result


def run():
    available = find_spec("sxtwl") is not None
    cases = dict(_sources())
    for c in cases.values():
        c["worlds"] = _windows(c) if available else None
    return {
        "available": available, "cases": cases,
        "scope": "电子整理本。假设生于850–1619年，推算格里历，北京时取时支中点，顺逆各排十二运。"
                 "三日一岁，起运岁数取三位小数，每年365.2422日。立春换年，交集左闭右开。"
                 "同一生日的顺逆是两种假设。仅检验运岁相容，不证人物、事件或制伏程度。",
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
