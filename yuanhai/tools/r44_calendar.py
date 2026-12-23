"""A460 历日相容性。只检验文本时间约束，不回填生日或确认事件。

python -B -m yuanhai.tools.r44_calendar
"""
import json
from datetime import date
from importlib.util import find_spec
from pathlib import Path

SOURCE = "YH-007-P038"
TIMES = ("03:00", "04:00", "04:59")


def _source():
    path = Path(__file__).resolve().parents[1] / "data/corpus.json"
    corpus = json.loads(path.read_text(encoding="utf8"))
    text, = (p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]
             if p["id"] == SOURCE)
    anchors = ("四月下旬", "早年行戊午己未运", "值五十九岁，入癸亥", "六十五岁，逢壬辰年")
    if not all(s in text for s in anchors):
        raise ValueError("A460 时间锚点变化，须重新校读")
    return text.split("【")[1].split("】")[0].split("，")


def _new_year(y):
    """正月初一北京时零点。sxtwl 返回历史历，1582 前不能直接当推算格里历。"""
    from yuanhai.engine import calendar as cal
    d = cal.sxtwl.fromLunar(y, 1, 1, False)
    return cal.hist_to_jdn(d.getSolarYear(), d.getSolarMonth(), d.getSolarDay()) - 0.5


def _rows(pillars):
    from yuanhai.engine import calendar as cal, dayun
    from yuanhai.tools.r43_calendar import YEAR_DAYS

    worlds = dayun.implied_world(*pillars[:2], ["戊午", "己未", "辛酉", "壬戌", "癸亥"])
    if not worlds["顺"]["全部命中"] or worlds["逆"]["全部命中"]:
        raise ValueError("A460 顺逆排运条件变化")
    for y in range(850, 1620):
        if cal.year_ganzhi_of_astro_year(y) != pillars[0]:
            continue
        for jdn in range(cal.jdn_from_gregorian(y, 1, 1), cal.jdn_from_gregorian(y + 1, 1, 1)):
            if cal.day_ganzhi_by_jdn(jdn) != pillars[2]:
                continue
            birth = cal.greg_from_jdn(jdn)
            ctx = cal.pillars_from_datetime(*birth, 4)
            if ctx["month_gz"] != pillars[1]:
                continue
            lunar, _ = cal.day_obj(*birth)
            if lunar.getLunarYear(True) != y or cal.year_ganzhi_of_astro_year(y + 64) != "壬辰":
                raise ValueError("出生年与虚岁六十五的年序不符")
            a, b, c, d = (_new_year(y + n) for n in (58, 59, 64, 65))
            r, s = (cal._lichun_jd_of_year(y + n) for n in (64, 65))
            lixia = ctx["jie_ctx"]["prev_jie"]["jd"]
            row = {"birth": date(*birth).isoformat(), "lunar_month": lunar.getLunarMonth(),
                   "leap": lunar.isLunarLeap(), "lunar_day": lunar.getLunarDay(),
                   "solar_day": jdn - int(lixia + 0.5) + 1, "samples": {}}
            for clock in TIMES:
                h, m = map(int, clock.split(":"))
                v = cal.pillars_from_datetime(*birth, h, m)
                if [v[k + "_gz"] for k in ("year", "month", "day", "hour")] != pillars:
                    raise ValueError("寅时样点跨越柱界，须分段核算")
                step = dayun.dayun_full(v, *birth, h, m, "M", count=6)["steps"][-1]
                if step["ganzhi"] != "癸亥":
                    raise ValueError("第六运不符")
                lo, hi = (v["jd_birth"] + step[k] * YEAR_DAYS for k in ("start_age", "end_age"))
                # 第六运、壬辰年和虚岁六十五必须在同一时刻成立。各区间左闭右开。
                row["samples"][clock] = {
                    "since_lixia": v["jd_birth"] - lixia, "age": step["start_age"],
                    "entry": date(*cal.greg_from_jdn(int(lo + 0.5))).isoformat(),
                    "enter_59": a <= lo < b, "present_59": max(a, lo) < min(b, hi),
                    "renchen_days": round(max(0, min(s, hi) - max(r, lo)), 3),
                    "joint_days": max(0, min(s, hi, d) - max(r, lo, c)),
                }
            yield row


def _summary(rows, clock):
    pairs = [(r, r["samples"][clock]) for r in rows]
    out = {k: [r["birth"] for r, v in pairs if v[k]] for k in ("enter_59", "present_59")}
    out["joint_65"] = [r["birth"] for r, v in pairs if v["joint_days"] > 0]
    for name, condition in (
        ("lunar", lambda r, v: r["lunar_month"] == 4 and not r["leap"] and r["lunar_day"] >= 21),
        ("solar_elapsed", lambda r, v: v["since_lixia"] >= 20),
        ("solar_civil", lambda r, v: r["solar_day"] >= 21),
    ):
        late = [r["birth"] for r, v in pairs if condition(r, v)]
        out[name] = {"late": late, **{
            k: [x for x in late if x in out[k] and x in out["joint_65"]]
            for k in ("enter_59", "present_59")}}
    return out


def run():
    pillars = _source()
    available = find_spec("sxtwl") is not None
    rows = list(_rows(pillars)) if available else []
    by_time = {t: _summary(rows, t) for t in TIMES} if available else {}
    # 判界后才压缩报告精度。
    for row in rows:
        for v in row["samples"].values():
            v["since_lixia"] = round(v["since_lixia"], 6)
            v["joint_days"] = round(v["joint_days"], 3)
    return {
        "source_id": SOURCE, "pillars": pillars, "available": available, "rows": rows,
        "by_time": by_time,
        "scope": "假设850–1619年推算格里历，北京时寅时三点抽样。男顺排，三日一岁，365.2422日/年。"
                 "正月初一换虚岁，立春换干支年。强读为虚岁59内交运，弱读为该岁与运相交。"
                 "分读下旬为非闰四月廿一起、立夏满20日、交节日算初一的第21日起。"
                 "各读法另须虚岁65、壬辰、癸亥运三者相交。仅作假设检验，不证史实或当时历制。",
    }


if __name__ == "__main__":
    if not __package__:
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    print(json.dumps(run(), ensure_ascii=False, indent=2))
