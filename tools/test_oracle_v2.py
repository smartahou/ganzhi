# -*- coding: utf-8 -*-
"""oracle_v2 针对性单元测试：H1 是否用 D、B1 是否独立、消融是否同基、编号。"""

import os

import oracle_v2 as O
import sixyao as S


def feature(t_state="旺", y=True, y_gate=True, j=True, j_gate=False,
            jy=False, jy_gate=False, rj=False, rj_gate=False,
            d=False, sanhe=False):
    def e(present, gate):
        return {"present": present, "gate": gate}
    return {
        "T": {"relative": "父母", "branch": "辰", "element": "土",
              "state": t_state, "moving": False, "shi": True, "ying": False},
        "edges": {
            "Y->T": e(y, y_gate), "J->T": e(j, j_gate),
            "J->Y": e(jy, jy_gate), "R->J": e(rj, rj_gate),
        },
        "D": d, "D_available": True, "sanhe_pending": sanhe,
    }


def test_h1_uses_d():
    f = feature(y=True, y_gate=True, j=False, d=False)
    assert O.b3(f) == "吉"
    assert O.h1(f) == "吉"
    f["D"] = True
    assert O.b4(f) == "凶"
    assert O.h1(f) == "凶", "H1 必须继承 B4 的 D 直止"
    print("PASS h1 uses D / b4")


def test_b1_independent_of_gate_and_mediator():
    # 用神休囚，J 存在但门控未生效，Y 不存在；B1 只看存在，判凶；B3 弃判。
    f = feature(t_state="休", y=False, j=True, j_gate=False)
    assert O.b1(f) == "凶"
    assert O.b3(f) == "弃判"
    # J 生效、无 Y，但有 R 制忌；B1 不看中介，判凶；B3 看中介，判吉。
    f2 = feature(t_state="旺", y=False, j=True, j_gate=True,
                 rj=True, rj_gate=True)
    assert O.b1(f2) == "凶"
    assert O.b3(f2) == "吉"
    print("PASS b1 independent of gate/mediator")


def test_ablation_same_base():
    # 门控消融：同一 B3，仅把 gate 关掉。
    f = feature(t_state="旺", y=True, y_gate=False, j=True, j_gate=True)
    assert O.b3(f) != O.b3(f, no_gate=True)
    # 中介消融：同一 B3，仅去掉 R->J / J->Y 救应。
    f2 = feature(t_state="休", y=False, j=False, rj=True, rj_gate=True)
    assert O.b3(f2) == "吉"
    assert O.b3(f2, no_mediator=True) == "弃判"
    # 顺序消融：同一 B4，仅把 D 拿掉。
    f3 = feature(y=True, y_gate=True, j=False, d=True)
    assert O.b4(f3) == "凶"
    assert O.b4(f3, no_order=True) == "吉"
    # 合冲空破消融：只在 gate_reason 含空/破/合时放松。
    f4 = feature(t_state="休", y=True, y_gate=False, j=False)
    f4["edges"]["Y->T"]["reason"] = "旬空"
    assert O.b3(f4) == "弃判"
    assert O.b3(O.relax_chong_empty(f4)) == "吉"
    print("PASS ablation same base")


def test_numbering():
    f = feature()
    row = O.model_row(f)
    assert set(row) == {"B0", "B1", "B2", "B3", "B4", "H1"}
    assert "M0" not in row
    print("PASS numbering B0-B4/H1")


def test_labels():
    assert O.label_from_result("果于丑日起床。") == "吉"
    assert O.label_from_result("果卒于癸卯日。") == "凶"
    assert O.label_from_result("后蒙恩免死。") == "吉"
    assert O.label_from_result("果于甲寅得之。") == "吉"
    assert O.label_from_result("中途已遭害。") == "凶"
    assert O.label_from_result("原文未载。") == "弃判"
    assert O.label_from_result("后果劝散。") == "弃判"
    print("PASS labels")


def test_field_check():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(root, "research", "oracle_cases", "原典六爻案例库.json")
    rows = S.validate_library(path)
    bad = [r["id"] for r in rows if r["mismatches"]]
    assert len(rows) == 22
    assert set(bad) == {"ZX-026", "ZX-030"}, bad
    print("PASS sixyao field check (20/22; errata ZX-026/ZX-030)")


def test_scope_check():
    import json
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    lib = json.load(open(os.path.join(
        root, "research", "oracle_cases", "原典六爻案例库_v2_20260616.json"),
        encoding="utf-8"))
    hold = json.load(open(os.path.join(
        root, "research", "oracle_cases", "原典六爻案例库_留出输入_v2_20260616.json"),
        encoding="utf-8"))
    cases = lib["cases"] + hold["cases"]
    rows = [S.scope_check(c) for c in cases]
    bad = [r for r in rows if not r["valid"]]
    assert len(rows) == 38
    assert not bad, bad
    zx17 = next(r for r in rows if r["id"] == "ZX-017")
    assert zx17["moving"] == [1] and zx17["changed"] == [1]
    print("PASS scope check (38/38; 变爻只在本位，静爻不主动)")


def test_targets():
    assert O.auto_target("占求财") == "妻财"
    assert O.auto_target("占父近病") == "父母"
    assert O.auto_target("自占病") == "世"
    assert O.manual_target("妻财(卯/寅木)") == "妻财"
    assert O.manual_target("婚(财官)") is None
    print("PASS target mapping")


if __name__ == "__main__":
    test_h1_uses_d()
    test_b1_independent_of_gate_and_mediator()
    test_ablation_same_base()
    test_numbering()
    test_labels()
    test_field_check()
    test_scope_check()
    test_targets()
    print("ALL TESTS PASSED")
