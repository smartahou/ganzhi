# -*- coding: utf-8 -*-
"""事件三维评价的共享加载、校验与展示口径。

三页构建（index.html / research.html / dial.html）都从这里取同一份映射：
- sign: -1/0/1，空评分必须为 None，不能写成 0；
- magnitude: 影响权重 1–5 或 None；
- turbulence: 事件级过程剧烈度 1–5 或 None（不是区域-时间的“社会动荡”）；
- social_turmoil: 区域-时间多源口径，当前未登记，另行展示；
- basis: manual / evidence / heuristic / unregistered。

本模块只读 research/three_dim_extended.json，不写回任何研究数据。
"""
import hashlib
import json
import os
from collections import Counter

AXES = {
    "schema": "three_dim_axes/1",
    "direction": {
        "key": "sign",
        "label": "影响方向",
        "labels": {"-1": "负向", "0": "中性", "1": "正向"},
        "unknown": "未知",
        "note": "净后果；空评分记未知，不并入中性。",
    },
    "scale": {
        "key": "magnitude",
        "label": "影响规模",
        "labels": {"1": "轻微", "2": "较小", "3": "中等", "4": "较大", "5": "决定性"},
        "unknown": "未评估",
        "note": "长期历史影响；与证据等级脱钩。",
    },
    "process": {
        "key": "turbulence",
        "label": "过程剧烈度",
        "labels": {"1": "平缓", "2": "较平缓", "3": "中等", "4": "较剧烈", "5": "剧烈断裂"},
        "unknown": "未登记",
        "note": "事件级过程；不等于区域-时间的社会动荡。",
    },
    "social": {
        "key": "social_turmoil",
        "label": "社会动荡",
        "labels": {},
        "unknown": "未登记",
        "status": "unregistered",
        "note": "区域-时间多源口径；当前未登记，不作事件第四项评分。",
    },
    "basis": {
        "labels": {
            "manual": "人工脉络",
            "evidence": "史实逐条",
            "heuristic": "启发式待核",
            "unregistered": "未登记",
            "derived": "评分/权重直读",
        }
    },
}

ALLOWED_BASIS = {"manual", "evidence", "heuristic", "unregistered"}


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _empty_meta(root):
    return {
        "schema": "",
        "generated_at": "",
        "loaded": False,
        "stale": False,
        "counts": {
            "rows": 0, "sign_known": 0, "sign_unknown": 0,
            "magnitude_known": 0, "magnitude_unknown": 0,
            "process_known": 0, "process_unknown": 0,
            "direction_known": 0, "direction_unknown": 0,
            "scale_known": 0, "scale_unknown": 0,
            "basis": {},
        },
        "checks": {
            "duplicate_ids": 0, "missing_event_ids": 0,
            "score_sign_mismatch": 0, "magnitude_weight_mismatch": 0,
        },
        "source": {},
    }


def load(root, events=None):
    """加载并校验三维底表；返回 rows/by_id/meta。缺失文件时全部保持未知。"""
    path = os.path.join(root, "research", "three_dim_extended.json")
    events_path = os.path.join(root, "events.sample.json")
    if not os.path.exists(path):
        return {"rows": [], "by_id": {}, "meta": _empty_meta(root), "axes": AXES}

    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    rows = raw.get("events", [])
    meta = _empty_meta(root)
    meta["schema"] = raw.get("schema", "")
    meta["generated_at"] = raw.get("generated_at", "")
    meta["loaded"] = True
    meta["source"] = raw.get("source", {}) or {}
    meta["concept_independent"] = raw.get("concept_independent")
    meta["social_turmoil"] = raw.get("social_turmoil", {}) or {}
    if raw.get("checks"):
        meta["checks"] = dict(raw["checks"])

    if events is None:
        with open(events_path, encoding="utf-8") as f:
            events = json.load(f).get("events", [])
    ev_by_id = {e["id"]: e for e in events}
    ids = [r.get("id") for r in rows]
    dup = len(ids) - len(set(ids))
    missing = len(set(ids) - set(ev_by_id))
    meta["checks"]["duplicate_ids"] = dup
    meta["checks"]["missing_event_ids"] = missing
    assert dup == 0, "三维底表存在重复 ID：%d" % dup
    assert missing == 0, "三维底表引用未知事件：%d" % missing

    sign_known = sign_unknown = 0
    mag_known = mag_unknown = 0
    proc_known = proc_unknown = 0
    basis_count = Counter()
    for r in rows:
        eid = r.get("id")
        ev = ev_by_id[eid]
        score = r.get("score", (ev.get("evaluation") or {}).get("score"))
        expected_sign = None if score is None else (1 if score > 0 else (-1 if score < 0 else 0))
        direction = r["impact_direction"] if "impact_direction" in r else r.get("sign")
        if direction != expected_sign:
            meta["checks"]["score_sign_mismatch"] += 1
            raise AssertionError("三维方向与评分不一致：%s（direction=%r，score=%r）" % (eid, direction, score))
        sign_known += 1 if direction is not None else 0
        sign_unknown += 1 if direction is None else 0

        mag = r["impact_scale"] if "impact_scale" in r else r.get("magnitude")
        assert mag is None or (isinstance(mag, int) and 1 <= mag <= 5), "影响规模越界：%s" % eid
        weight = ev.get("impact_weight")
        if mag != weight:
            meta["checks"]["magnitude_weight_mismatch"] += 1
            raise AssertionError("三维规模与影响权重不一致：%s（scale=%r，weight=%r）" % (eid, mag, weight))
        mag_known += 1 if mag is not None else 0
        mag_unknown += 1 if mag is None else 0

        proc = r["turmoil_proxy"] if "turmoil_proxy" in r else r.get("turbulence")
        assert proc is None or (isinstance(proc, int) and 1 <= proc <= 5), "过程剧烈度越界：%s" % eid
        proc_known += 1 if proc is not None else 0
        proc_unknown += 1 if proc is None else 0

        basis = r.get("basis")
        assert basis in ALLOWED_BASIS, "未知三维依据：%s（%r）" % (eid, basis)
        basis_count[basis] += 1

    meta["counts"] = {
        "rows": len(rows),
        "sign_known": sign_known,
        "sign_unknown": sign_unknown,
        "magnitude_known": mag_known,
        "magnitude_unknown": mag_unknown,
        "process_known": proc_known,
        "process_unknown": proc_unknown,
        "direction_known": sign_known,
        "direction_unknown": sign_unknown,
        "scale_known": mag_known,
        "scale_unknown": mag_unknown,
        "basis": dict(basis_count),
    }

    recorded_sha = (meta["source"] or {}).get("events_sha256")
    actual_sha = _sha256(events_path) if os.path.exists(events_path) else None
    meta["stale"] = bool(recorded_sha and actual_sha and recorded_sha != actual_sha)
    meta["source"]["events_sha256_actual"] = actual_sha

    by_id = {r["id"]: r for r in rows}
    return {"rows": rows, "by_id": by_id, "meta": meta, "axes": AXES}


def normalized(row):
    """三页共用的三维字段形状；未知值保持 None。"""
    direction = row["impact_direction"] if "impact_direction" in row else row.get("sign")
    scale = row["impact_scale"] if "impact_scale" in row else row.get("magnitude")
    process = row["turmoil_proxy"] if "turmoil_proxy" in row else row.get("turbulence")
    return {
        # 页面沿用短名；数据底表同时保留新口径字段。
        "sign": direction,
        "magnitude": scale,
        "turbulence": process,
        "impact_direction": direction,
        "impact_scale": scale,
        "turmoil_proxy": process,
        "basis": row.get("basis"),
        "turb_note": row.get("turb_note") or "",
    }


def attach(events, data):
    """把底表中的三维记录挂到事件对象；未登记事件不添加 three。"""
    by_id = data.get("by_id", {})
    for e in events:
        row = by_id.get(e.get("id"))
        if row is not None:
            e["three"] = normalized(row)
    return events
