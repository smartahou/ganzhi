# -*- coding: utf-8 -*-
"""应期引擎 v2：修正月破填实/临官偏移/旬空/月建日辰，并用真实卦审计（2026-12-07，r12）

保留 v1；修正：
  1. 月破填实不能取冲支：改为用神本支值日（填实）/出月。
  2. 临官 = 长生 +3，不是 +4（+4 是帝旺）。
  3. 旬空由日干支计算（己卯→申酉），不靠人工输入。
  4. 月建/日辰实际参与：月破、日冲、旺衰、旬空。
  5. 用神多现时按动/旺/不空破排序；保留候选与不确定。
  6. 真实卦：HX02/HX08/HX09/HX10；不再用构造卦当原典例。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import sixyao as S  # noqa: E402

OUT = os.path.join(ROOT, "research", "yingqi_engine_v2_20261207.json")
ZHI = list("子丑寅卯辰巳午未申酉戌亥")
HE = {"子": "丑", "丑": "子", "寅": "亥", "亥": "寅", "卯": "戌", "戌": "卯",
      "辰": "酉", "酉": "辰", "巳": "申", "申": "巳", "午": "未", "未": "午"}
CHANGSHENG = {"木": "亥", "火": "寅", "金": "巳", "水": "申", "土": "申"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}


def chong(z):
    return ZHI[(ZHI.index(z) + 6) % 12]


def sheng_days(wx):
    base = CHANGSHENG.get(wx)
    if not base:
        return []
    # 长生、临官(+3)、帝旺(+4)
    return [base, ZHI[(ZHI.index(base) + 3) % 12], ZHI[(ZHI.index(base) + 4) % 12]]


def chart(ben, bian, month, day):
    hb = S.resolve(ben)
    hc = S.resolve(bian) if bian else None
    dong = []
    if hb and hc:
        dong = [i + 1 for i, (a, b) in enumerate(zip(hb["bits"], hc["bits"])) if a != b]
    h = S.line_rows(ben, bian, dong)
    if not h:
        return None
    kong = S.xun_kong(day)
    wmap = S.wangshuai(month)
    month_b = month[0]
    day_b = day[1] if len(day) > 1 else day[0]
    for r in h["rows"]:
        r["kong"] = r["branch"] in kong
        r["month_po"] = month_b == chong(r["branch"])
        r["day_chong"] = day_b == chong(r["branch"])
        r["wang"] = wmap.get(r["element"], "平")
        r["algo_state"] = ("空" if r["kong"] else "破" if r["month_po"] else
                           "动" if r["moving"] else "常")
    h["month"] = month
    h["day"] = day
    h["kong"] = sorted(kong)
    return h


def select_yao(h, subject):
    cands = [r for r in h["rows"] if r["relative"] == subject]
    if not cands:
        return None, []
    def score(r):
        s = 0
        s += 3 if r["moving"] else 0
        s += 2 if r["wang"] in ("旺", "相") else 0
        s += 1 if not r["kong"] else 0
        s += 1 if not r["month_po"] else 0
        s += 0.5 if r["shi"] else 0
        return s
    ranked = sorted(cands, key=score, reverse=True)
    return ranked[0], ranked


def yingqi_v2(r, h):
    z, wx = r["branch"], r["element"]
    # 动化回头克优先于空：空且回头克，仍是难成
    if r["moving"] and r.get("changed"):
        cb = r["changed"]["branch"]; cw = r["changed"]["element"]
        if KE.get(cw) == wx:
            return {"状态": "动化回头克", "应期支": [],
                    "应期层": "日", "可应": False,
                    "说明": f"动化{cb}({cw})回头克用神{z}({wx})，事难成",
                    "规则": "动化回头克→不成/难成"}
    if r["kong"]:
        # 空：出空值日/冲实均可，保留两支；未出空之前不判已应
        return {"状态": "空(未到位)", "应期支": [z, chong(z)],
                "应期层": "日/旬", "可应": "出空后",
                "说明": f"旬空({','.join(h['kong'])})，出空值日({z})或冲实({chong(z)})方应；出空前未到",
                "规则": "空→出空值日/冲实"}
    if r["month_po"]:
        # 修正：填实取本支值日，不取冲支；出月为月层备选
        return {"状态": "月破", "应期支": [z],
                "应期层": "日", "可应": False,
                "说明": f"月建{h['month']}冲{z}=月破；填实取本支{z}值日（不取冲支{chong(z)}），或出月",
                "规则": "月破→填实(本支)/出月"}
    # 动化回头克（已在上方处理）；动爻忌神克用神：逢合/值日应（HX08 申动克寅，巳合申）
    moving_ke = []
    for o in h["rows"]:
        if o["moving"] and KE.get(o["element"]) == wx:
            moving_ke.append(o["branch"])
    if moving_ke:
        cand = []
        for b in moving_ke:
            if HE.get(b): cand.append(HE[b])
            cand.append(b)
        return {"状态": "忌神动克", "应期支": cand,
                "应期层": "日", "可应": True,
                "说明": f"动爻{'/'.join(moving_ke)}克用神，逢合或值日应",
                "规则": "忌神动→逢合/值日"}
    if r["moving"]:
        if r.get("changed"):
            cb = r["changed"]["branch"]
            return {"状态": "发动", "应期支": [cb],
                    "应期层": "日", "可应": True,
                    "说明": f"动化{cb}，应于变爻值日", "规则": "动→变爻值日"}
        return {"状态": "发动", "应期支": [HE.get(z)],
                "应期层": "日", "可应": True,
                "说明": f"动逢合({HE.get(z)})应", "规则": "动→逢合"}
    if r["wang"] in ("旺", "相"):
        return {"状态": f"静·{r['wang']}", "应期支": [z],
                "应期层": "日", "可应": True,
                "说明": f"静而{r['wang']}，应于用神值日({z})", "规则": "静旺→值日"}
    days = sheng_days(wx)
    return {"状态": f"静·{r['wang']}", "应期支": days,
            "应期层": "日", "可应": True,
            "说明": f"静而{r['wang']}，应于长生/临官/帝旺{ '/'.join(days) }",
            "规则": "静衰→生旺"}


CASES = [
    {"id": "HX02", "month": "亥", "day": "甲子", "ben": "革", "bian": "夬",
     "subject": "妻财", "event": "return", "observed": "巳"},
    {"id": "HX08", "month": "亥", "day": "甲子", "ben": "大壮", "bian": "大过",
     "subject": "官鬼", "event": "return", "observed": "巳"},
    {"id": "HX09A", "month": "辰", "day": "丙申", "ben": "渐", "bian": "剥",
     "subject": "妻财", "event": "courier_return", "observed": "申"},
    {"id": "HX09B", "month": "辰", "day": "丙申", "ben": "渐", "bian": "剥",
     "subject": "父母", "event": "letter", "observed": "not_obtained"},
    {"id": "HX10", "month": "酉", "day": "癸酉", "ben": "师", "bian": "临",
     "subject": "兄弟", "event": "return", "observed": "亥"},
]


def main():
    results = []
    for c in CASES:
        h = chart(c["ben"], c["bian"], c["month"], c["day"])
        if not h:
            results.append({**c, "error": "无法装卦"})
            continue
        y, ranked = select_yao(h, c["subject"])
        if not y:
            fushen = None
            try:
                pure = S.resolve(h["palace"])
                if pure:
                    for pr in S.line_rows(h["palace"], None, [])["rows"]:
                        if pr["relative"] == c["subject"]:
                            fushen = {"pos": pr["pos"], "branch": pr["branch"],
                                      "element": pr["element"], "relative": pr["relative"],
                                      "note": "本宫首卦同位伏神；需看飞神生克，未自动判应期"}
                            break
            except Exception:
                pass
            results.append({**c, "error": "用神不现", "fushen": fushen, "rows": h["rows"]})
            continue
        yq = yingqi_v2(y, h)
        hit = c["observed"] in (yq.get("应期支") or []) if c["observed"] not in ("not_obtained", "unknown") else None
        results.append({
            "id": c["id"], "event": c["event"], "subject": c["subject"],
            "month": c["month"], "day": c["day"], "kong": h["kong"],
            "palace": h["palace"], "palace_element": h["palace_element"],
            "yao": {"pos": y["pos"], "branch": y["branch"], "element": y["element"],
                    "relative": y["relative"], "moving": y["moving"],
                    "changed": y["changed"], "kong": y["kong"],
                    "month_po": y["month_po"], "day_chong": y["day_chong"],
                    "wang": y["wang"], "algo_state": y["algo_state"]},
            "candidates": [{"pos": r["pos"], "branch": r["branch"], "relative": r["relative"],
                            "moving": r["moving"], "kong": r["kong"], "wang": r["wang"],
                            "month_po": r["month_po"]} for r in ranked],
            "yingqi": yq, "observed": c["observed"], "hit": hit,
            "feature_provenance": "algo: 旬空/月破/日冲/旺衰/动变；无人工旺衰输入"
        })
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r12",
                 "source": "增删卜易行人章 HX02/HX08/HX09/HX10 + sixyao 装卦",
                 "scope": "真实卦审计；修正月破填实/临官/旬空/月建日辰；B 类，不是独立预测。",
                 "warning": "n=5；观测支来自原书叙述；hit 只说明候选集包含，不是命中率。"},
        "corrections": [
            "月破填实取本支值日，不取冲支",
            "临官=长生+3（原+4 是帝旺）",
            "旬空由日干支计算：己卯→申酉",
            "月建/日辰参与月破、日冲、旺衰",
            "用神多现按动/旺/不空破排序，保留候选",
            "真实卦替代构造卦"
        ],
        "cases": results
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in results:
        print("=" * 20, r["id"], r.get("subject"), r.get("event"))
        print("kong", r.get("kong"), "yao", r.get("yao"))
        print("yingqi", r.get("yingqi"), "observed", r.get("observed"), "hit", r.get("hit"))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
