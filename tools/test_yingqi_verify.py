# -*- coding: utf-8 -*-
"""yingqi_verify 单元测试：覆盖已修正的严重错误。"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yingqi_verify as Y  # noqa: E402


def case(pred, act, qday=None, qyear=None, pe=None, ae=None):
    return {
        "predicted": pred, "actual": act,
        "占问日期": qday, "占问年": qyear,
        "预测事项": pe, "实际事项": ae,
    }


def run(c):
    return Y.evaluate_case(c)


def test_ganzhi_legal():
    assert Y.gz_legal("甲子")
    assert Y.gz_legal("乙丑")
    assert not Y.gz_legal("甲丑")
    assert not Y.gz_legal("乙子")
    assert Y.parse_token("甲子日")[0] == "day_gz"
    assert Y.parse_token("甲丑日")[0] == "invalid"


def test_same_kind_compares_value():
    # 旧 bug：甲子日/乙丑日曾直接 exact
    r = run(case(["甲子日"], ["乙丑日"]))
    assert r["final_status"] == "miss", r
    assert not r["counted_as_exact"]
    r = run(case(["甲子日"], ["甲子日"]))
    assert r["final_status"] == "exact", r
    assert r["counted_as_exact"]


def test_same_set_is_not_exact():
    r = run(case(["五六月"], ["五六月"]))
    assert r["final_status"] == "same_set", r
    assert not r["counted_as_exact"]
    r = run(case(["五六月"], ["五月"]))
    assert r["final_status"] == "member", r
    assert not r["counted_as_exact"]


def test_relative_needs_anchor():
    # 无锚点：明日 vs 甲子日 不可换算
    r = run(case(["明日"], ["甲子日"]))
    assert r["final_status"] == "unverified", r
    assert not r["counted_as_exact"]
    # 有锚点：丙申日 + 明日 = 丁酉日
    r = run(case(["明日"], ["丁酉日"], qday="丙申日"))
    assert r["final_status"] == "exact", r
    assert r["anchor_used"]
    # 锚点错误：丙申日 + 明日 ≠ 戊戌日
    r = run(case(["明日"], ["戊戌日"], qday="丙申日"))
    assert r["final_status"] == "miss", r


def test_relative_year_needs_anchor():
    r = run(case(["次年"], ["乙巳年"]))
    assert r["final_status"] == "unverified", r
    # 甲辰年 + 次年 = 乙巳年
    r = run(case(["次年"], ["乙巳年"], qyear="甲辰年"))
    assert r["final_status"] == "exact", r
    r = run(case(["次年"], ["丙午年"], qyear="甲辰年"))
    assert r["final_status"] == "miss", r


def test_day_branch_bidirectional():
    r = run(case(["壬戌日"], ["戌日"]))
    assert r["final_status"] == "branch", r
    r = run(case(["戌日"], ["壬戌日"]))
    assert r["final_status"] == "branch", r
    r = run(case(["戌日"], ["壬申日"]))
    assert r["final_status"] == "miss", r


def test_year_set_bidirectional():
    r = run(case(["甲子年"], ["子丑年"]))
    assert r["final_status"] == "member", r
    r = run(case(["子丑年"], ["甲子年"]))
    assert r["final_status"] == "member", r
    r = run(case(["子丑年"], ["子丑年"]))
    assert r["final_status"] == "same_set", r


def test_partial_incomparable_not_exact():
    # 日支命中，但申时未预判：整例不得 exact
    r = run(case(["壬戌日"], ["戌日", "申时"]))
    assert r["final_status"] == "partial", r
    assert not r["counted_as_exact"]


def test_event_mismatch_blocks_exact():
    r = run(case(["八月"], ["八月"], pe="任地", ae="丁艰"))
    assert r["final_status"] == "event_mismatch", r
    assert not r["counted_as_exact"]


def test_time_scale_mismatch_not_exact():
    r = run(case(["午时"], ["午年"]))
    assert r["final_status"] == "abstain", r
    assert not r["counted_as_exact"]


def test_question_day_parse():
    assert Y.parse_question_day("午月戊午") == "戊午"
    assert Y.parse_question_day("辰月戊辰") == "戊辰"
    assert Y.parse_question_day("不是干支") is None


def test_invalid_ganzhi_case():
    r = run(case(["甲丑日"], ["甲丑日"]))
    assert r["final_status"] == "invalid_ganzhi", r
    assert not r["counted_as_exact"]


def test_old_seed_regressions():
    # NU3-058：断明日，实际本日 → miss
    r = run(case(["明日"], ["本日", "申时"], qday="巳月丙申", pe="雨", ae="雨"))
    assert r["final_status"] == "miss", r
    # NU3-116：壬申日 → 壬申日
    r = run(case(["壬申日"], ["壬申日"], qday="辰月戊辰", pe="生产", ae="生产"))
    assert r["final_status"] == "exact", r
    # NU3-125：今日 vs 本日 → relative
    r = run(case(["今日"], ["本日"], qday="申月壬子", pe="子病", ae="子病"))
    assert r["final_status"] == "relative", r


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
    print("ALL YINGQI TESTS PASSED:", len(fns))
