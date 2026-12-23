# -*- coding: utf-8 -*-
"""Yuanhai Ziping local research server.

- Serves the independent `yuanhai/` frontend.
- `/api/chart` computes a calendar/structural baseline with sxtwl.
- If Claude provides `yuanhai_engine.py` with `analyze(payload)`, it is used as
  the research-layer engine; otherwise the response is explicitly marked
  `baseline` and judgment rules remain `pending`.
"""
import glob
import hashlib
import importlib
import json
import os
import re
import subprocess
import sys
import traceback
import unicodedata
from collections import Counter
from datetime import date, datetime, timedelta
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote

sys.dont_write_bytecode = True

try:
    import mimetypes
    mimetypes.add_type("font/woff2", ".woff2")
except Exception:
    pass

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(ROOT)
# R6 起平台与研究引擎合并在同一 main 分支、同一目录：yuanhai/engine 与平台并列。
LOCAL_PKG_ROOT = REPO_ROOT
sys.path.insert(0, LOCAL_PKG_ROOT)
sys.path.insert(0, ROOT)
try:
    import sxtwl
except Exception:  # pragma: no cover
    sxtwl = None

TG = "甲乙丙丁戊己庚辛壬癸"
DZ = "子丑寅卯辰巳午未申酉戌亥"
WX = {"甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土",
      "己": "土", "庚": "金", "辛": "金", "壬": "水", "癸": "水"}
YY = {"甲": "阳", "乙": "阴", "丙": "阳", "丁": "阴", "戊": "阳",
      "己": "阴", "庚": "阳", "辛": "阴", "壬": "阳", "癸": "阴"}
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
HIDDEN = {"子": "癸", "丑": "己癸辛", "寅": "甲丙戊", "卯": "乙",
          "辰": "戊乙癸", "巳": "丙庚戊", "午": "丁己", "未": "己丁乙",
          "申": "庚壬戊", "酉": "辛", "戌": "戊辛丁", "亥": "壬甲"}
HE = {frozenset(p) for p in [("子", "丑"), ("寅", "亥"), ("卯", "戌"),
                              ("辰", "酉"), ("巳", "申"), ("午", "未")]}
CHONG = {frozenset(p) for p in [("子", "午"), ("丑", "未"), ("寅", "申"),
                                 ("卯", "酉"), ("辰", "戌"), ("巳", "亥")]}
HAI = {frozenset(p) for p in [("子", "未"), ("丑", "午"), ("寅", "巳"),
                               ("卯", "辰"), ("申", "亥"), ("酉", "戌")]}
SANHE = [("申", "子", "辰"), ("亥", "卯", "未"), ("寅", "午", "戌"), ("巳", "酉", "丑")]
SANHUI = [("寅", "卯", "辰"), ("巳", "午", "未"), ("申", "酉", "戌"), ("亥", "子", "丑")]
JIE_INDEX = {1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23}
JIE_BRANCH = {3: 2, 5: 3, 7: 4, 9: 5, 11: 6, 13: 7, 15: 8, 17: 9, 19: 10, 21: 11, 23: 0, 1: 1}
JQ_NAMES = ["冬至", "小寒", "大寒", "立春", "雨水", "惊蛰", "春分", "清明", "谷雨", "立夏",
            "小满", "芒种", "夏至", "小暑", "大暑", "立秋", "处暑", "白露", "秋分", "寒露",
            "霜降", "立冬", "小雪", "大雪"]
POS = ["年", "月", "日", "时"]


def gz_str(gz):
    return TG[gz.tg] + DZ[gz.dz]


def ten_god(day_stem, other):
    d, o = WX[day_stem], WX[other]
    same = YY[day_stem] == YY[other]
    if d == o:
        return "比肩" if same else "劫财"
    if SHENG[d] == o:
        return "食神" if same else "伤官"
    if KE[d] == o:
        return "偏财" if same else "正财"
    if KE[o] == d:
        return "七杀" if same else "正官"
    if SHENG[o] == d:
        return "偏印" if same else "正印"
    return "?"


def find_jie(y, m, d, forward):
    cur = date(y, m, d)
    step = 1 if forward else -1
    for i in range(1, 40):
        nd = cur + timedelta(days=step * i)
        day = sxtwl.fromSolar(nd.year, nd.month, nd.day)
        if day.hasJieQi() and day.getJieQi() in JIE_INDEX:
            return nd, i
    return None, None


def _jd_of_civil(y, m, d, hh, mm):
    t = sxtwl.Time()
    t.Y, t.M, t.D = y, m, d
    t.h, t.m, t.s = hh, mm, 0
    return float(sxtwl.toJD(t))


def platform_calendar(y, m, d, hour, minute=0):
    """平台历法补充：该出生时刻在本月节气中的位置（节 → 中气 → 下节）。

    只呈现天文位置，不据此判旺衰。研究引擎也会独立计算中气前后，
    页面必须把“中气前后”与命理裁决分开显示。
    """
    if sxtwl is None:
        return {"available": False, "reason": "sxtwl 未安装"}
    if (y, m, d) < (1582, 10, 15):
        return {"available": False,
                "reason": "1582-10-15 前需历史历转换；请以引擎报告的节令为准"}
    birth = date(y, m, d)
    birth_jd = _jd_of_civil(y, m, d, hour, minute)
    terms = []
    for i in range(-40, 46):
        nd = birth + timedelta(days=i)
        try:
            day = sxtwl.fromSolar(nd.year, nd.month, nd.day)
        except Exception:  # noqa: BLE001
            continue
        if not day.hasJieQi():
            continue
        k = int(day.getJieQi())
        jd = float(day.getJieQiJD())
        t = sxtwl.JD2DD(jd)
        terms.append({
            "index": k, "name": JQ_NAMES[k], "jd": jd,
            "is_jie": k in JIE_INDEX,
            "datetime": "{}-{:02d}-{:02d} {:02d}:{:02d}".format(
                int(t.Y), int(t.M), int(t.D), int(t.h), int(t.m)),
        })
    terms.sort(key=lambda x: x["jd"])
    prev_jie = next((t for t in reversed(terms)
                     if t["is_jie"] and t["jd"] <= birth_jd), None)
    next_jie = next((t for t in terms
                     if t["is_jie"] and t["jd"] > birth_jd), None)
    mid = next((t for t in terms
                if (not t["is_jie"]) and prev_jie and t["jd"] > prev_jie["jd"]), None)
    if not prev_jie or not mid:
        return {"available": False, "reason": "节气扫描失败"}
    after_mid = birth_jd >= mid["jd"]
    offset_days = (birth_jd - mid["jd"])
    branch_idx = JIE_BRANCH.get(prev_jie["index"])
    return {
        "available": True,
        "month_jie": {"name": prev_jie["name"], "datetime": prev_jie["datetime"]},
        "month_mid": {"name": mid["name"], "datetime": mid["datetime"]},
        "month_branch": DZ[branch_idx] if branch_idx is not None else None,
        "next_jie": ({"name": next_jie["name"], "datetime": next_jie["datetime"]}
                     if next_jie else None),
        "after_mid": bool(after_mid),
        "offset_days": round(offset_days, 2),
        "note": "平台历法：按北京时间计算该时刻在『节→中气』中的位置；"
                "仅作天文位置呈现，不据此判旺衰。YH-A-026 仅标位置，固定日数待考。",
    }


def relations(branches):
    out = []
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = branches[i], branches[j]
            p = frozenset((a, b))
            if p in HE:
                out.append({"type": "六合", "positions": [POS[i], POS[j]],
                            "branches": [a, b], "status": "structural"})
            if p in CHONG:
                out.append({"type": "六冲", "positions": [POS[i], POS[j]],
                            "branches": [a, b], "status": "structural"})
            if p in HAI:
                out.append({"type": "六害", "positions": [POS[i], POS[j]],
                            "branches": [a, b], "status": "structural"})
    for trio in SANHE:
        if all(x in branches for x in trio):
            out.append({"type": "三合", "positions": [POS[branches.index(x)] for x in trio],
                        "branches": list(trio), "status": "structural"})
    for trio in SANHUI:
        if all(x in branches for x in trio):
            out.append({"type": "三会", "positions": [POS[branches.index(x)] for x in trio],
                        "branches": list(trio), "status": "structural"})
    return out


def baseline(payload):
    if sxtwl is None:
        raise RuntimeError("sxtwl is not installed")
    ds = payload.get("date", "")
    ts = payload.get("time", "12:00")
    sex = payload.get("sex", "male")
    y, m, d = [int(x) for x in ds.split("-")]
    hh = int(ts.split(":")[0]) if ":" in ts else int(ts)
    day = sxtwl.fromSolar(y, m, d)
    ygz, mgz, dgz = day.getYearGZ(), day.getMonthGZ(), day.getDayGZ()
    hgz = day.getHourGZ(hh)
    pillars = {"year": gz_str(ygz), "month": gz_str(mgz),
               "day": gz_str(dgz), "hour": gz_str(hgz)}
    stems = [pillars[k][0] for k in ("year", "month", "day", "hour")]
    branches = [pillars[k][1] for k in ("year", "month", "day", "hour")]
    day_stem = stems[2]
    gods = {}
    for i, s in enumerate(stems):
        if i == 2:
            gods[POS[i]] = "日主"
        else:
            gods[POS[i]] = ten_god(day_stem, s)
    hidden = {}
    for i, b in enumerate(branches):
        hidden[POS[i]] = [{"stem": s, "god": ten_god(day_stem, s)} for s in HIDDEN[b]]
    wx = {"木": 0, "火": 0, "土": 0, "金": 0, "水": 0}
    for s in stems:
        wx[WX[s]] += 1
    for b in branches:
        # branch main element: use its first hidden stem
        wx[WX[HIDDEN[b][0]]] += 1
    # 大运（通用历法基线；起运口径待研究层校订）
    yang = YY[stems[0]] == "阳"
    forward = (yang and sex == "male") or ((not yang) and sex == "female")
    jie_date, days = find_jie(y, m, d, forward)
    start_age = round(days / 3.0, 2) if days else None
    cycles = []
    if start_age is not None:
        base = mgz.tg
        while base % 12 != mgz.dz:
            base += 10
        base %= 60
        for i in range(1, 9):
            idx = (base + (i if forward else -i)) % 60
            g, z = TG[idx % 10], DZ[idx % 12]
            cycles.append({"index": i, "gz": g + z,
                           "start_age": round(start_age + 10 * (i - 1), 2),
                           "start_year": y + int(start_age + 10 * (i - 1))})
    annual = []
    for yy in range(2026, 2036):
        gz = sxtwl.fromSolar(yy, 7, 1).getYearGZ()
        annual.append({"year": yy, "gz": gz_str(gz)})
    # 规则状态
    rules = [
        {"id": "ALG-01", "name": "排四柱", "status": "determined",
         "result": " / ".join(pillars[k] for k in ("year", "month", "day", "hour")),
         "explanation": "通用节气历法基线；年/月以立春与节月为界。", "source_refs": []},
        {"id": "ALG-02", "name": "定十神", "status": "determined",
         "result": "、".join(f"{k}{v}" for k, v in gods.items()),
         "explanation": "以日干为中心，按五行生克与阴阳同异定十神。", "source_refs": ["YH-001"]},
        {"id": "ALG-03", "name": "五行计数", "status": "partial",
         "result": "、".join(f"{k}{v}" for k, v in wx.items()),
         "explanation": "只计天干与地支本气，未加权旺衰；旺衰判断待研究层。", "source_refs": []},
        {"id": "ALG-04", "name": "地支藏干", "status": "determined",
         "result": "；".join(f"{k}藏{''.join(x['stem'] for x in v)}" for k, v in hidden.items()),
         "explanation": "通用藏干表；原典歌诀逐条校订待研究层。", "source_refs": ["YH-003"]},
        {"id": "ALG-05", "name": "刑冲会合害", "status": "determined",
         "result": "、".join(f"{r['type']}{''.join(r['branches'])}" for r in relations(branches)) or "未检出",
         "explanation": "只列结构关系；成立/有效/作用范围待研究层。", "source_refs": []},
        {"id": "ALG-06", "name": "排大运", "status": "partial",
         "result": f"{'顺' if forward else '逆'}行；起运约{start_age}岁" if start_age is not None else "未定",
         "explanation": "通用排法基线；起运口径与交运时刻待 Claude 校订。", "source_refs": []},
        {"id": "ALG-07", "name": "流年", "status": "determined",
         "result": "2026–2035 已列", "explanation": "历法流年干支。", "source_refs": []},
        {"id": "ALG-08", "name": "格局判定", "status": "insufficient",
         "result": "未接入", "explanation": "等待 Claude 研究层的格局算法与条件表。", "source_refs": ["YH-046"]},
        {"id": "ALG-09", "name": "用神/喜忌", "status": "insufficient",
         "result": "未接入", "explanation": "等待 Claude 研究层的用神/喜忌算法。", "source_refs": ["YH-023"]},
        {"id": "ALG-10", "name": "神煞", "status": "insufficient",
         "result": "未接入", "explanation": "等待原典神煞条目与算法化。", "source_refs": ["YH-010"]},
        {"id": "ALG-11", "name": "救应/破格", "status": "insufficient",
         "result": "未接入", "explanation": "等待 Claude 研究层的救应/破格条件。", "source_refs": ["YH-046"]},
    ]
    return {
        "engine": {"name": "baseline-sxtwl", "version": "0.1",
                   "status": "baseline",
                   "note": "历法与结构基线；研究层判断未接入，不编造传统结论。"},
        "input": {"date": ds, "time": ts, "sex": sex,
                  "location": payload.get("location")},
        "pillars": pillars, "ten_gods": gods, "hidden_stems": hidden,
        "five_elements": wx, "relations": relations(branches),
        "luck": {"direction": "forward" if forward else "backward",
                 "start_age": start_age, "start_jie": str(jie_date) if jie_date else None,
                 "cycles": cycles},
        "annual": annual,
        "rules": rules,
        "judgments": [
            {"id": "J-00", "label": "结构排盘已完成", "status": "determined",
             "basis": ["四柱", "十神", "藏干", "五行计数", "结构关系", "大运/流年"],
             "source_refs": []},
            {"id": "J-01", "label": "格局/用神/神煞判断待研究层接入", "status": "pending",
             "basis": [], "source_refs": []}
        ]
    }


def try_claude(payload):
    for path in (os.path.join(ROOT, "yuanhai_engine.py"),
                 os.path.join(ROOT, "..", "research", "yuanhai_engine.py")):
        if os.path.exists(path):
            import importlib.util
            spec = importlib.util.spec_from_file_location("yuanhai_claude_engine", path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            if hasattr(mod, "analyze"):
                out = mod.analyze(payload)
                if isinstance(out, dict) and out.get("pillars"):
                    out.setdefault("engine", {"name": "yuanhai-claude", "status": "research",
                                              "note": "Claude 研究层引擎"})
                    return out
    return None


# ---------- DeepSeek 协议 v1：报告引擎 / 知识库 / 样例 ----------

def protocol_dir():
    dirs = [os.environ.get("YUANHAI_PROTOCOL_DIR"),
            os.path.join(ROOT, "protocol")]
    for d in dirs:
        if d and os.path.isdir(d):
            return d
    return None


def kb_dir():
    dirs = [os.environ.get("YUANHAI_KB_DIR"),
            os.path.join(ROOT, "kb")]
    for d in dirs:
        if d and os.path.isdir(d):
            return d
    return None


def load_json(path, default=None):
    """容错读取并行工作区的 JSON；半写文件跳过并记录，不中断请求。"""
    if not path or not os.path.exists(path):
        return default
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError) as exc:
        sys.stderr.write("skip unreadable json: %s (%s)\n" % (path, exc))
        return default


def is_under(path, root):
    try:
        return os.path.commonpath([os.path.abspath(path), os.path.abspath(root)]) == \
            os.path.abspath(root)
    except ValueError:
        return False


def coverage_summary(cov):
    """归一 R3/R4 两种 coverage 结构，统一“已研究”口径。

    - R3：summary.unique_chapters_studied / coverage_ratio_by_chapter
    - R4：summary.studied / coverage_ratio / summary.status_counts
    `studied` 只计 已研究/已算法化/部分算法化（不含“争议”），与 gen_coverage.py 一致；
    争议条目另计 disputed。
    """
    cov = cov or {}
    summary = cov.get("summary") or {}
    status_counts = cov.get("status_counts") or summary.get("status_counts") or {}
    studied = summary.get("unique_chapters_studied")
    if studied is None:
        studied = summary.get("studied")
    if studied is None:
        studied = sum(v for k, v in status_counts.items() if k != "未研究")
    disputed = summary.get("disputed_chapters")
    if disputed is None:
        disputed = summary.get("disputed")
    if disputed is None:
        disputed = status_counts.get("争议", 0)
    ratio = summary.get("coverage_ratio_by_chapter")
    if ratio is None:
        ratio = summary.get("coverage_ratio")
    return {
        "total_chapters": summary.get("total_chapters"),
        "passage_records": summary.get("passage_records"),
        "algorithm_specs": summary.get("algorithm_specs"),
        "cases": summary.get("cases"),
        "studied": studied,
        "disputed": disputed,
        "algorithmized": summary.get("fully_algorithmized_chapters",
                                     status_counts.get("已算法化")),
        "partially_algorithmized": summary.get("partially_algorithmized_chapters",
                                               status_counts.get("部分算法化")),
        "not_algorithmizable": summary.get("not_algorithmizable_chapters",
                                           status_counts.get("暂不可算法化")),
        "not_algorithmized": summary.get("studied_but_not_algorithmized_chapters",
                                         status_counts.get("未算法化")),
        "touched": studied,
        "coverage_ratio": ratio,
        "status_counts": dict(status_counts),
    }


_KB_CACHE = {"key": None, "index": None}


def kb_index():
    base = kb_dir()
    if not base:
        return None
    files = sorted(glob.glob(os.path.join(base, "passages", "*.json")) +
                   glob.glob(os.path.join(base, "algorithms", "*.json")))
    cov_path = os.path.join(os.path.dirname(base), "coverage", "coverage.json")
    key = (base, tuple((f, os.path.getmtime(f)) for f in files),
           os.path.getmtime(cov_path) if os.path.exists(cov_path) else None)
    if _KB_CACHE["key"] == key:
        return _KB_CACHE["index"]
    passages, algorithms, chapters = {}, {}, {}
    errors = []
    for f in files:
        data = load_json(f)
        if data is None:
            errors.append(os.path.relpath(f, base).replace("\\", "/"))
            continue
        for rec in data.get("records", []):
            passages[rec["id"]] = rec
        for rec in data.get("algorithms", []):
            algorithms[rec["id"]] = rec
    chap_file = os.path.join(base, "chapters.json")
    chap_data = load_json(chap_file, {}) or {}
    for rec in chap_data.get("chapters", []):
        chapters[rec["id"]] = rec
    # coverage.json 是研究进度的权威口径；chapters.json 的状态仅作历史元数据。
    coverage = load_json(cov_path, {}) or {}
    for rec in coverage.get("chapters", []):
        cid = rec.get("id")
        if cid in chapters:
            chapters[cid] = dict(chapters[cid], status=rec.get("status", chapters[cid].get("status")),
                                 algorithms=rec.get("algorithms", chapters[cid].get("algorithms")))
    index = {"passages": passages, "algorithms": algorithms,
             "chapters": chapters, "dir": base, "errors": errors,
             "coverage": coverage}
    _KB_CACHE.update(key=key, index=index)
    return index


_ENGINE = {"checked": False, "module": None, "root": None, "rules": None,
           "rule_ids": None, "kb_batch": None, "algorithm_ids": None,
           "passage_ids": None}


def engine_rule_info(eng):
    if _ENGINE["rules"] is not None:
        return _ENGINE["rules"], _ENGINE["rule_ids"] or []
    try:
        rep = eng.analyze(1990, 5, 20, 14, 30, gender="M", name=None, liunian_year=2026)
        rules = rep.get("rules", [])
        cites = rep.get("citations") or {}
        _ENGINE["rules"] = len(rules)
        _ENGINE["rule_ids"] = [r.get("rule_id") for r in rules]
        _ENGINE["algorithm_ids"] = sorted(
            {a for r in rules for a in (r.get("algorithm_ids") or [])} |
            set(cites.get("algorithms") or []))
        _ENGINE["passage_ids"] = sorted(
            {p for r in rules for p in (r.get("passage_ids") or [])} |
            set(cites.get("passages") or []))
        _ENGINE["kb_batch"] = (rep.get("meta") or {}).get("kb_batch")
    except Exception:
        traceback.print_exc()
        _ENGINE["rules"] = 0
        _ENGINE["rule_ids"] = []
        _ENGINE["algorithm_ids"] = []
        _ENGINE["passage_ids"] = []
        _ENGINE["kb_batch"] = None
    return _ENGINE["rules"], _ENGINE["rule_ids"]


def engine_kb_audit(idx):
    """引擎实际引用的算法/篇章 vs KB 声明状态的对账（只读，不修改研究层）。"""
    eng = protocol_engine()
    if eng is None or not idx:
        return {"available": False,
                "reason": "引擎或 KB 未接入"}
    engine_rule_info(eng)
    runtime_algs = set(_ENGINE["algorithm_ids"] or [])
    runtime_passages = set(_ENGINE["passage_ids"] or [])
    kb_algs = idx["algorithms"]
    # 只有“已算法化/部分算法化”才被平台显示为已有算法规格；二者都必须能在运行时 trace 中找到。
    declared = {aid: a for aid, a in kb_algs.items()
                if a.get("status") in ("已算法化", "部分算法化")}
    unwired = []
    for aid in sorted(set(declared) - runtime_algs):
        a = kb_algs[aid]
        unwired.append({
            "id": aid,
            "name": a.get("name"),
            "status": a.get("status"),
            "formalization_level": a.get("formalization_level"),
            "chapter_ids": a.get("chapter_ids", []),
        })
    undeclared = [{"id": aid,
                   "name": (kb_algs.get(aid) or {}).get("name"),
                   "status": (kb_algs.get(aid) or {}).get("status")}
                  for aid in sorted(runtime_algs - set(kb_algs))]
    unknown_passages = sorted(p for p in runtime_passages if p not in idx["passages"])
    return {
        "available": True,
        "runtime_algorithms": sorted(runtime_algs),
        "declared_implemented": sorted(declared),
        "unwired": unwired,
        "undeclared": undeclared,
        "unknown_passages": unknown_passages,
        "ok": not unwired and not undeclared and not unknown_passages,
        "note": "unwired=KB 标为已算法化/部分算法化、但引擎 trace 未引用；"
                "undeclared=引擎引用但 KB 无记录；unknown_passages=引文不在 KB。",
    }


def changsheng_context(eng, rep):
    """直读引擎 changsheng 模块，显示日主在岁运支的十二长生（不另立规则）。"""
    try:
        pkg = (getattr(eng, "__package__", "") or "").rstrip(".")
        cs = importlib.import_module((pkg + ".changsheng") if pkg else "changsheng")
    except Exception:  # noqa: BLE001
        return {"available": False, "reason": "changsheng 模块未接入"}
    dm = ((rep.get("chart") or {}).get("day_master") or {}).get("stem")
    if not dm:
        return {"available": False, "reason": "缺少日主"}
    items = []
    cur = (rep.get("dayun") or {}).get("current_step") or {}
    inp = rep.get("input") or {}
    dayun = cur.get("ganzhi") or (inp.get("dayun") if isinstance(inp.get("dayun"), str) else None)
    li = inp.get("liunian")
    liunian = li.get("ganzhi") if isinstance(li, dict) else (li if isinstance(li, str) else None)
    for src, gz in (("大运", dayun), ("流年", liunian)):
        if not gz or len(gz) < 2:
            continue
        try:
            stage = cs.stage(dm, gz[1])[0]
        except Exception:  # noqa: BLE001
            continue
        items.append({"源": src, "ganzhi": gz, "支": gz[1], "stage": stage})
    if not items:
        return {"available": False, "reason": "未提供大运/流年干支"}
    return {
        "available": True,
        "day_master": dm,
        "items": items,
        "note": "直读引擎 changsheng（YH-A-032）；阳顺阴逆为通行排法；"
                "只显示日主在岁运支的十二长生，不另判吉凶。",
    }

def holdout_status():
    """留出检验状态：只暴露输入与冻结指纹，不暴露原断答案。"""
    base = os.path.join(ROOT, "holdout")
    r5 = os.path.join(base, "r5")
    root = r5 if os.path.isdir(r5) else base
    manifest = load_json(os.path.join(root, "manifest.json"), {}) or {}
    frozen = load_json(os.path.join(root, "predictions_frozen.json"), {}) or {}
    status = load_json(os.path.join(root, "status.json"), {}) or {}
    if not manifest:
        return {"available": False}
    cases = manifest.get("cases") or []
    return {
        "available": True,
        "round": manifest.get("round") or ("R5" if root == r5 else "R4"),
        "title": manifest.get("title"),
        "discipline": manifest.get("discipline"),
        "status": "frozen" if frozen else "pending",
        "frozen_at": frozen.get("frozen_at"),
        "frozen_sha256": frozen.get("frozen_sha256"),
        "engine": (frozen.get("engine") or {}),
        "answers_sha256": manifest.get("answers_sha256"),
        "evaluation_sha256": status.get("evaluation_sha256"),
        "evaluation_summary": status.get("summary"),
        "answer_policy": manifest.get("answer_policy"),
        "cases": [{"id": c.get("id"), "role": c.get("role"),
                   "source_passage": c.get("source_passage"),
                   "pillars": c.get("pillars"), "gender": c.get("gender"),
                   "contamination": c.get("contamination")} for c in cases],
    }


def workspace_status():
    """当前 main 工作区状态；有未提交改动时提示平台读到的是开发态。"""
    repo = REPO_ROOT
    if not os.path.exists(os.path.join(repo, ".git")):
        return {"available": False}
    try:
        p = subprocess.run(["git", "-C", repo, "status", "--porcelain"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        changed = [line[3:] for line in p.stdout.decode("utf-8", "replace").splitlines()
                   if len(line) > 3]
        b = subprocess.run(["git", "-C", repo, "rev-parse", "--abbrev-ref", "HEAD"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        c = subprocess.run(["git", "-C", repo, "rev-parse", "--short", "HEAD"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        return {"available": True, "branch": b.stdout.decode().strip(),
                "commit": c.stdout.decode().strip(),
                "dirty": bool(changed), "changed": changed[:12]}
    except Exception:  # noqa: BLE001
        return {"available": False}


def protocol_engine():
    """加载同目录的 yuanhai.engine；只读取，不修改研究层。"""
    if _ENGINE["checked"]:
        return _ENGINE["module"]
    _ENGINE["checked"] = True
    roots = [os.environ.get("YUANHAI_ENGINE_ROOT"), LOCAL_PKG_ROOT]
    for root in roots:
        if not root or not os.path.isdir(os.path.join(root, "yuanhai", "engine")):
            continue
        if root not in sys.path:
            sys.path.insert(0, root)
        try:
            from yuanhai.engine import engine as eng
            if hasattr(eng, "analyze"):
                _ENGINE.update(module=eng, root=root)
                break
        except Exception:
            traceback.print_exc()
    if _ENGINE["module"] is None and os.path.isdir(os.path.join(ROOT, "engine")):
        # 合并/独立部署布局：engine/ 与 server.py 同级
        if ROOT not in sys.path:
            sys.path.insert(0, ROOT)
        try:
            from engine import engine as eng
            if hasattr(eng, "analyze"):
                _ENGINE.update(module=eng, root=ROOT)
        except Exception:
            traceback.print_exc()
    return _ENGINE["module"]


def _input_gender(payload):
    """兼容排盘的 sex 和给定四柱的 gender，冲突时不静默反转排运方向。"""
    aliases = {"m":"M","male":"M","男":"M","男命":"M",
               "f":"F","female":"F","女":"F","女命":"F"}
    values = set()
    for key in ("sex", "gender"):
        raw = payload.get(key)
        if raw is None or not str(raw).strip():
            continue
        value = aliases.get(str(raw).strip().lower())
        if not value:
            raise ValueError("排运性别请用男、女、M、F、male 或 female")
        values.add(value)
    if len(values) > 1:
        raise ValueError("sex 和 gender 不一致，无法确定排运方向")
    return next(iter(values),"M")


def engine_report(payload):
    eng = protocol_engine()
    if eng is None:
        raise RuntimeError("研究层引擎未接入：未找到 yuanhai/engine（可设 YUANHAI_ENGINE_ROOT）")
    mode = payload.get("mode") or "birth"
    if mode == "pillars":
        pillars = payload.get("pillars") or []
        if len(pillars) != 4 or not all(isinstance(p, str) and len(p) == 2 for p in pillars):
            raise ValueError("四柱模式需要 4 个干支字符串")
        rep = attach_chain(attach_lock(eng.analyze_pillars(
            *pillars,
            gender=_input_gender(payload),
            name=payload.get("name"),
            liunian_ganzhi=payload.get("liunian_ganzhi"),
            dayun_ganzhi=payload.get("dayun_ganzhi"),
        )))
        rep["platform_changsheng"] = changsheng_context(eng, rep)
        return rep
    ds = payload.get("date") or ""
    ts = payload.get("time") or "12:00"
    y, m, d = [int(x) for x in ds.split("-")]
    parts = ts.split(":")
    hh = int(parts[0])
    mm = int(parts[1]) if len(parts) > 1 else 0
    gender = _input_gender(payload)
    rep = attach_chain(attach_lock(eng.analyze(
        y, m, d, hh, mm,
        gender=gender,
        name=payload.get("name"),
        liunian_year=int(payload.get("liunian_year") or 2026),
        late_zi_shift=bool(payload.get("late_zi_shift", True)),
        dayun_count=int(payload.get("dayun_count") or 10),
    )))
    rep["platform_calendar"] = platform_calendar(y, m, d, hh, mm)
    pcal = rep["platform_calendar"]
    chart_pillars = (rep.get("chart") or {}).get("pillars") or []
    if pcal.get("available") and pcal.get("month_branch") and len(chart_pillars) > 1:
        engine_branch = chart_pillars[1].get("branch")
        if engine_branch and engine_branch != pcal["month_branch"]:
            nxt = (pcal.get("next_jie") or {}).get("name") or "下一节"
            rep.setdefault("platform_notes", []).append({
                "item": "月柱判界",
                "note": "平台历法：出生时刻在%s前，月支应为%s；引擎报告月支为%s。"
                        "该差异由晚子时移位参与节气判界导致（独立审计项 calendar_late_zi_jie），"
                        "页面并列显示，不自行改判。" % (nxt, pcal["month_branch"], engine_branch),
            })
    rep["platform_changsheng"] = changsheng_context(eng, rep)
    return rep


def present_payload(payload):
    """R28 原典呈现：严格引擎报告 + 实验层聚合（只读，不改引擎输出）。"""
    rep = engine_report(payload)
    mode = payload.get("mode") or "birth"
    if mode == "pillars":
        pillars = list(payload.get("pillars") or [])
        gender = _input_gender(payload)
    else:
        pillars = [p.get("ganzhi") for p in (rep.get("chart") or {}).get("pillars", [])]
        gender = (rep.get("input") or {}).get("gender") or "M"
    steps = (rep.get("dayun") or {}).get("steps") or []
    dayun_gz = payload.get("dayun_ganzhi")
    if not dayun_gz and steps:
        idx = payload.get("dayun_index")
        if idx is None:
            cur = (rep.get("dayun") or {}).get("current_step")
            dayun_gz = cur.get("ganzhi") if cur else None
        else:
            try:
                dayun_gz = steps[int(idx) % len(steps)].get("ganzhi")
            except Exception:
                dayun_gz = steps[0].get("ganzhi")
    year_gz = payload.get("liunian_ganzhi") or ((rep.get("input") or {}).get("liunian") or {}).get("ganzhi")
    try:
        from yuanhai.engine import presentation
    except Exception:
        from engine import presentation
    automatic = mode != "pillars" and not payload.get("dayun_ganzhi") and payload.get("dayun_index") is None
    pres = presentation.build(pillars, gender=gender, dayun_gz=dayun_gz,
                              year_gz=year_gz, report=rep, auto_dayun=automatic)
    return {"report": rep, "presentation": pres}


def xiji_map_data():
    path = os.path.join(ROOT, "docs", "xiji_rule_map.json")
    qpath = os.path.join(ROOT, "docs", "xiji_endpoint_queue.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    queue = load_json(qpath, {}) or {}
    return {"available": True, "map": data, "queue_stats": queue.get("统计"),
            "queue_total": queue.get("候选端点数")}


def shishen_map_data():
    path = os.path.join(ROOT, "docs", "shishen_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def geju_map_data():
    path = os.path.join(ROOT, "docs", "geju_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def nvming_map_data():
    path = os.path.join(ROOT, "docs", "nvming_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def liuqin_map_data():
    path = os.path.join(ROOT, "docs", "liuqin_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def kejia_map_data():
    path = os.path.join(ROOT, "docs", "kejia_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def zalun_map_data():
    path = os.path.join(ROOT, "docs", "zalun_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def qunxing_map_data():
    path = os.path.join(ROOT, "docs", "qunxing_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def aizeng_map_data():
    path = os.path.join(ROOT, "docs", "aizeng_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def yaoxiang_map_data():
    path = os.path.join(ROOT, "docs", "yaoxiang_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def xuanji_map_data():
    path = os.path.join(ROOT, "docs", "xuanji_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def qieyao_map_data():
    path = os.path.join(ROOT, "docs", "qieyao_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def luolu_map_data():
    path = os.path.join(ROOT, "docs", "luolu_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def renjian_map_data():
    path = os.path.join(ROOT, "docs", "renjian_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def ximing_map_data():
    path = os.path.join(ROOT, "docs", "ximing_rule_map.json")
    if not os.path.exists(path):
        return {"available": False}
    data = load_json(path, {}) or {}
    return {"available": True, "map": data}


def study_meta():
    """研习页数据：全书覆盖摘要、分层地图、严格引擎规则清单、喜忌篇映射。"""
    try:
        from yuanhai.engine import presentation
    except Exception:
        from engine import presentation
    book = presentation.book_summary()
    rules = []
    eng = protocol_engine()
    if eng is not None:
        try:
            rep = eng.analyze(1990, 5, 20, 12, 0, gender="M", liunian_year=2026)
            for r in rep.get("rules", []):
                rules.append({"rule_id": r.get("rule_id"), "name": r.get("name"),
                              "algorithm_ids": r.get("algorithm_ids") or [],
                              "passage_ids": r.get("passage_ids") or [],
                              "notes": r.get("notes") or ""})
        except Exception:
            traceback.print_exc()
    return {"available": True, "book": book, "rules": rules,
            "xiji": xiji_map_data(), "shishen": shishen_map_data(), "geju": geju_map_data(),
            "nvming": nvming_map_data(), "liuqin": liuqin_map_data(),
            "kejia": kejia_map_data(), "zalun": zalun_map_data(),
            "qunxing": qunxing_map_data(), "aizeng": aizeng_map_data(),
            "yaoxiang": yaoxiang_map_data(), "xuanji": xuanji_map_data(),
            "qieyao": qieyao_map_data(), "luolu": luolu_map_data(),
            "renjian": renjian_map_data(), "ximing": ximing_map_data()}


def sample_path(kind):
    name = "sample_case_report.json" if kind == "case" else "sample_report.json"
    for d in (protocol_dir(), os.path.join(ROOT, "data", "protocol")):
        if d and os.path.exists(os.path.join(d, name)):
            return os.path.join(d, name)
    return None


def normalize_text(s):
    s = unicodedata.normalize("NFKC", s or "")
    return re.sub(r"[\s\W_]+", "", s, flags=re.UNICODE)


_MAP_CACHE = {"key": None, "data": None}


def passage_map():
    """将 KB 篇章记录的原文与阅读层段落做去标点锚定（精确 + 6-gram 近似）。"""
    idx = kb_index()
    corpus_path = os.path.join(ROOT, "data", "corpus.json")
    if not idx or not os.path.exists(corpus_path):
        return {"available": False, "passages": {}, "chapters": {}}
    key = (idx["dir"], os.path.getmtime(corpus_path), _KB_CACHE.get("key"))
    if _MAP_CACHE["key"] == key:
        return _MAP_CACHE["data"]
    with open(corpus_path, encoding="utf-8") as fh:
        corpus = json.load(fh)
    ctext, cranges, owner = {}, {}, {}
    para_exact = {}
    gram_index = {}
    for ch in corpus.get("chapters", []):
        cid = ch["id"]
        parts, ranges, pos = [], [], 0
        for p in ch.get("paragraphs", []):
            n = normalize_text(p.get("text", ""))
            ranges.append((pos, pos + len(n), p["id"]))
            owner[p["id"]] = cid
            para_exact.setdefault(n, []).append(p["id"])
            parts.append(n)
            pos += len(n)
            grams = set(n[i:i + 6] for i in range(max(0, len(n) - 5)))
            for g in grams:
                gram_index.setdefault(g, set()).add(p["id"])
        ctext[cid] = "".join(parts)
        cranges[cid] = ranges

    def locate(window):
        for cid, full in ctext.items():
            at = full.find(window)
            if at >= 0:
                for start, end, pid in cranges[cid]:
                    if start <= at < end:
                        return cid, pid
        return None

    mapping, by_chapter = {}, {}
    for pid, rec in idx["passages"].items():
        edition = (rec.get("locator") or {}).get("edition")
        if edition and edition != "A":
            # 非 A 底本不映射到 A 阅读层，避免把明本文字错配到维基段落。
            continue
        texts = [t for t in rec.get("original_text", []) if t]
        if not texts:
            continue
        windows = []
        for t in texts:
            n = normalize_text(t)
            for start in (0, max(0, len(n) // 2 - 18), max(0, len(n) - 36)):
                w = n[start:start + 36]
                if len(w) >= 18 and w not in windows:
                    windows.append(w)
        found, method, score = None, None, None
        for w in windows:
            hit = locate(w)
            if hit:
                found, method, score = hit, "exact", 1.0
                break
        if not found:
            # 短句型记录（如「正气官星。财官两旺。」逐条列举）无 36 字窗口，按段落全等匹配。
            for t in texts[:6]:
                n = normalize_text(t)
                cand = para_exact.get(n) if len(n) >= 2 else None
                if cand and len(cand) == 1:
                    found, method, score = (owner[cand[0]], cand[0]), "phrase", 1.0
                    break
        if not found:
            target = set()
            for t in texts:
                n = normalize_text(t)
                target.update(n[i:i + 6] for i in range(max(0, len(n) - 5)))
            scores = Counter()
            for g in target:
                for para in gram_index.get(g, ()):
                    scores[para] += 1
            if scores and target:
                para, shared = scores.most_common(1)[0]
                ratio = shared / len(target)
                if shared >= 10 and ratio >= 0.5:
                    found, method, score = (owner[para], para), "fuzzy", round(ratio, 2)
        if found:
            cid, para = found
            mapping[pid] = {
                "paragraph": para,
                "chapter": cid,
                "title": rec.get("title"),
                "status": rec.get("status"),
                "algorithm_ids": rec.get("algorithm_ids", []),
                "quote": max(texts, key=len)[:80],
                "method": method,
                "score": score,
            }
            by_chapter.setdefault(cid, []).append(pid)
    data = {"available": True, "passages": mapping, "chapters": by_chapter,
            "method": "原文 NFKC 归一、去标点；先 36 字精确窗口，再短句逐段匹配，最后 6-gram 近似（仅定位，不作校勘结论）"}
    _MAP_CACHE.update(key=key, data=data)
    return data


def compare_data():
    """本地外部项目对照 + Claude 外部档案与理论分歧（只读）。"""
    base = load_json(os.path.join(ROOT, "data", "comparisons.json"), {}) or {}
    claude_dirs = [os.environ.get("YUANHAI_COMPARISON_DIR"),
                   os.path.join(ROOT, "comparison")]
    comparison_dir = next((d for d in claude_dirs if d and os.path.isdir(d)), None)
    claude = {"externals": [], "divergences": [], "schema": None,
              "updated": None, "paths": []}
    if comparison_dir:
        for name, key in (("externals.json", "externals"),
                          ("divergences.json", "divergences")):
            p = os.path.join(comparison_dir, name)
            data = load_json(p)
            if data:
                claude[key] = data.get(key) or data.get("records") or []
                claude["schema"] = data.get("schema") or claude["schema"]
                claude["updated"] = data.get("updated") or claude["updated"]
                claude["note"] = data.get("note")
                claude["paths"].append(os.path.relpath(p, REPO_ROOT))
    sample_record = None
    for d in (protocol_dir(), os.path.join(ROOT, "protocol")):
        p = os.path.join(d, "sample_comparison_record.json") if d else None
        sample_record = load_json(p)
        if sample_record:
            break
    claude["sample_record"] = sample_record
    # 兼容旧版 comparisons.json 合并（若存在）
    legacy_path = None
    for p in (os.environ.get("YUANHAI_COMPARE_FILE"),
              os.path.join(ROOT, "comparison", "comparisons.json"),
              os.path.join(ROOT, "protocol", "comparisons.json"),
              os.path.join(ROOT, "data", "comparisons_claude.json")):
        if p and os.path.exists(p):
            legacy_path = p
            break
    if legacy_path:
        legacy = load_json(legacy_path, {}) or {}
        for key in ("projects", "texts", "algorithms", "charts"):
            seen = {x.get("id") for x in base.get(key, []) if isinstance(x, dict)}
            base.setdefault(key, [])
            base[key].extend(x for x in (legacy.get(key) or [])
                             if isinstance(x, dict) and x.get("id") not in seen)
        versions = legacy.get("versions") or {}
        base.setdefault("versions", {})
        for key in ("snapshots", "changes"):
            if versions.get(key):
                base["versions"].setdefault(key, []).extend(versions[key])
        if legacy.get("unresolved"):
            base.setdefault("unresolved", [])
            base["unresolved"].extend(legacy["unresolved"])
        claude["legacy_path"] = os.path.relpath(legacy_path, REPO_ROOT)
    base["claude"] = claude
    base.setdefault("meta", {})
    base["meta"]["claude_comparison"] = {
        "present": bool(claude["externals"] or claude["divergences"] or legacy_path),
        "externals": len(claude["externals"]),
        "divergences": len(claude["divergences"]),
        "updated": claude["updated"],
        "paths": claude["paths"],
    }
    return base


def file_sha256(path):
    if not path or not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def versions_data():
    idx = kb_index()
    corpus = os.path.join(ROOT, "data", "corpus.json")
    eng = protocol_engine()
    rules, rule_ids = engine_rule_info(eng) if eng else (0, [])
    coverage = idx.get("coverage") if idx else None
    cmp_data = compare_data()
    claude = cmp_data.get("claude", {})
    case_count = 0
    if idx:
        case_file = os.path.join(idx["dir"], "cases", "cases.json")
        case_count = len((load_json(case_file, {}) or {}).get("cases", []))
    protocol_sample = None
    for d in (protocol_dir(), os.path.join(ROOT, "protocol")):
        if d and os.path.exists(os.path.join(d, "sample_report.json")):
            protocol_sample = os.path.join(d, "sample_report.json")
            break
    cov = coverage_summary(coverage)
    status_counts = cov["status_counts"]
    studied = cov["studied"]
    actual_passages = len(idx["passages"]) if idx else 0
    actual_algorithms = len(idx["algorithms"]) if idx else 0
    actual_chapters = len(idx["chapters"]) if idx else 0
    declared_cases = cov["cases"]
    consistent = (cov["passage_records"] in (None, actual_passages) and
                  cov["algorithm_specs"] in (None, actual_algorithms) and
                  cov["total_chapters"] in (None, actual_chapters) and
                  declared_cases in (None, case_count) and
                  studied in (None, sum(v for k, v in status_counts.items()
                                        if k != "未研究")))
    return {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "protocol": {
            "version": "v1.1",
            "sample_report_sha256": file_sha256(protocol_sample),
        },
        "reading": {
            "edition": "Wikisource oldid 2593607",
            "corpus_sha256": file_sha256(corpus),
        },
        "research": {
            "engine": {
                "version": getattr(eng, "VERSION", None) if eng else None,
                "rules": rules,
                "rule_ids": rule_ids,
                "root": _ENGINE.get("root"),
                "kb_batch": _ENGINE.get("kb_batch"),
                "source": "local",
                "audit": engine_kb_audit(idx),
            },
            "kb": {
                "updated": (coverage or {}).get("meta", {}).get("updated"),
                "chapters": actual_chapters or cov["total_chapters"],
                "passages": actual_passages or cov["passage_records"],
                "algorithms": actual_algorithms or cov["algorithm_specs"],
                "cases": case_count,
                "by_status": dict(status_counts),
                "studied": studied,
                "disputed": cov["disputed"],
                "integrity": {"degraded": bool(idx and idx.get("errors")),
                              "errors": (idx.get("errors") if idx else [])},
                "coverage": {
                    "declared_passages": cov["passage_records"],
                    "declared_algorithms": cov["algorithm_specs"],
                    "declared_studied": studied,
                    "declared_cases": declared_cases,
                    "actual_passages": actual_passages,
                    "actual_algorithms": actual_algorithms,
                    "actual_studied": sum(v for k, v in status_counts.items()
                                          if k != "未研究"),
                    "actual_cases": case_count,
                    "coverage_ratio": cov["coverage_ratio"],
                    "consistent": consistent,
                },
                "coverage_sha256": file_sha256(os.path.join(os.path.dirname(idx["dir"]),
                                                            "coverage", "coverage.json")) if idx else None,
                "chapters_sha256": file_sha256(os.path.join(idx["dir"], "chapters.json")) if idx else None,
            },
            "comparison": {
                "updated": claude.get("updated"),
                "externals": len(claude.get("externals", [])),
                "divergences": len(claude.get("divergences", [])),
            },
        },
        "holdout": holdout_status(),
        "checkpoint": {
            "mode": "read-only",
            "main_root": REPO_ROOT,
            "kb_dir": kb_dir(),
            "data_source": "local",
            "workspace": workspace_status(),
        },
    }


def version_lock():
    """报告可复现定位：引擎、KB、协议与快照版本；不暴露绝对路径。"""
    idx = kb_index()
    eng = protocol_engine()
    rules, rule_ids = engine_rule_info(eng) if eng else (0, [])
    sample = None
    for d in (protocol_dir(), os.path.join(ROOT, "protocol")):
        p = os.path.join(d, "sample_report.json") if d else None
        if p and os.path.exists(p):
            sample = p
            break
    kb = {}
    if idx:
        case_file = os.path.join(idx["dir"], "cases", "cases.json")
        kb = {
            "source": "local",
            "chapters": len(idx["chapters"]),
            "passages": len(idx["passages"]),
            "algorithms": len(idx["algorithms"]),
            "cases": len((load_json(case_file, {}) or {}).get("cases", [])),
            "chapters_sha256": file_sha256(os.path.join(idx["dir"], "chapters.json")),
            "coverage_sha256": file_sha256(os.path.join(os.path.dirname(idx["dir"]),
                                                        "coverage", "coverage.json")),
            "integrity": {"degraded": bool(idx.get("errors")),
                          "errors": idx.get("errors", [])},
        }
    return {
        "schema": "yuanhai-platform-lock/2",
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "protocol": {"version": "v1.1", "sample_sha256": file_sha256(sample)},
        "engine": {
            "version": getattr(eng, "VERSION", None) if eng else None,
            "rules": rules,
            "rule_ids": rule_ids,
            "kb_batch": _ENGINE.get("kb_batch"),
            "source": "local",
        },
        "kb": kb,
        "workspace": workspace_status(),
    }


def attach_lock(rep):
    if isinstance(rep, dict):
        rep.setdefault("platform", version_lock())
    return rep


def chain_module():
    for name in ("yuanhai.engine.tuiyan", "engine.tuiyan"):
        try:
            return importlib.import_module(name)
        except Exception:
            continue
    return None


def attach_chain(rep):
    """把 Claude 的完整推演链附加到报告；失败不阻断报告本身。"""
    if not isinstance(rep, dict):
        return rep
    chart = rep.get("chart") or {}
    pillars = ["".join([p.get("stem", ""), p.get("branch", "")])
               for p in (chart.get("pillars") or [])]
    if len(pillars) != 4 or not all(len(p) == 2 for p in pillars):
        return rep
    inp = rep.get("input") or {}
    cur = (rep.get("dayun") or {}).get("current_step") or {}
    dayun = cur.get("ganzhi") or inp.get("dayun")
    li = inp.get("liunian")
    liunian = li.get("ganzhi") if isinstance(li, dict) else li
    mod = chain_module()
    if mod is None:
        rep["chain"] = {"available": False, "reason": "tuiyan 模块未接入"}
        return rep
    try:
        rep["chain"] = mod.build_chain(
            pillars,
            gender=inp.get("gender") or "M",
            dayun_ganzhi=dayun,
            liunian_ganzhi=liunian,
            jie_ctx=inp.get("jie_ctx"),
        )
    except Exception as exc:  # noqa: BLE001
        traceback.print_exc()
        rep["chain"] = {"available": False, "reason": str(exc)}
    notes = []
    for item in rep.get("unresolved", []):
        if "合局" in (item.get("item") or "") and "待据" in (item.get("reason") or ""):
            notes.append({
                "item": "合局",
                "note": "R4 已由 YH-A-025 实现三合/三会成局与受破（六冲）；半合/拱合仍标待考。引擎 unresolved 文案为 R2 遗留，未反映 R3/R4 已实现部分。",
            })
    if notes:
        rep["platform_notes"] = notes
    return rep


def editions_data():
    """Claude 底本清单、对校本状态与已知异文；并汇总篇章 locator 中实际出现的底本。"""
    candidates = []
    if kb_dir():
        candidates.append(os.path.join(os.path.dirname(kb_dir()), "sources", "MANIFEST.json"))
    candidates.append(os.path.join(ROOT, "sources", "MANIFEST.json"))
    manifest, path = None, None
    for p in candidates:
        data = load_json(p)
        if data:
            manifest, path = data, p
            break
    idx = kb_index()
    editions = {}
    if idx:
        for rec in idx["passages"].values():
            loc = rec.get("locator") or {}
            eid = loc.get("edition")
            if not eid:
                continue
            item = editions.setdefault(eid, {
                "id": eid, "books": [], "volumes": [], "sources": [], "passages": [],
            })
            for key, field in (("books", "book"), ("volumes", "volume"), ("sources", "source")):
                val = loc.get(field)
                if val and val not in item[key]:
                    item[key].append(val)
            item["passages"].append({"id": rec.get("id"), "title": rec.get("title"),
                                     "status": rec.get("status")})
    registered = {e.get("id") for e in (manifest or {}).get("editions", [])}
    passage_editions = []
    for item in editions.values():
        item["registered"] = item["id"] in registered
        item["count"] = len(item["passages"])
        passage_editions.append(item)
    passage_editions.sort(key=lambda x: x["id"])
    if not manifest and not passage_editions:
        return {"available": False, "manifest": None, "passage_editions": []}
    return {"available": True,
            "path": os.path.relpath(path, REPO_ROOT) if path else None,
            "manifest": manifest or {},
            "passage_editions": passage_editions}


def platform_stats():
    corpus_path = os.path.join(ROOT, "data", "corpus.json")
    corpus = load_json(corpus_path, {}) or {}
    chapters = corpus.get("chapters", [])
    idx = kb_index()
    research = {"chapters": 0, "by_status": {}, "passages": 0, "algorithms": 0, "cases": 0}
    kb_cases = []
    if idx:
        cov = coverage_summary(idx.get("coverage"))
        status = cov["status_counts"]
        studied = cov["studied"]
        case_file = os.path.join(idx["dir"], "cases", "cases.json")
        kb_cases = (load_json(case_file, {}) or {}).get("cases", [])
        actual = {
            "chapters": len(idx["chapters"]),
            "passages": len(idx["passages"]),
            "algorithms": len(idx["algorithms"]),
            "cases": len(kb_cases),
            "studied": sum(v for k, v in status.items() if k != "未研究"),
        }
        research = {
            "chapters": actual["chapters"],
            "by_status": status,
            "studied": studied,
            "touched": cov["touched"],
            "passages": actual["passages"],
            "algorithms": actual["algorithms"],
            "cases": actual["cases"],
        }
        research["integrity"] = {"degraded": bool(idx.get("errors")),
                                 "errors": idx.get("errors", [])}
        research["coverage"] = {
            "declared_passages": cov["passage_records"],
            "declared_algorithms": cov["algorithm_specs"],
            "declared_studied": studied,
            "declared_cases": cov["cases"],
            "actual_passages": actual["passages"],
            "actual_algorithms": actual["algorithms"],
            "actual_studied": actual["studied"],
            "actual_cases": actual["cases"],
            "coverage_ratio": cov["coverage_ratio"],
            "consistent": (cov["passage_records"] in (None, actual["passages"]) and
                           cov["algorithm_specs"] in (None, actual["algorithms"]) and
                           cov["total_chapters"] in (None, actual["chapters"]) and
                           cov["cases"] in (None, actual["cases"]) and
                           studied == actual["studied"]),
        }
    eng = protocol_engine()
    rule_count, rule_ids = engine_rule_info(eng) if eng else (0, [])
    return {
        "reading": {
            "chapters": len(chapters),
            "chapters_with_text": sum(1 for c in chapters if c.get("paragraphs")),
            "paragraphs": sum(len(c.get("paragraphs", [])) for c in chapters),
            "terms": len(corpus.get("terms", [])),
            "source": "data/corpus.json",
        },
        "research": dict(research, source=idx["dir"] if idx else None),
        "engine": {
            "available": eng is not None,
            "version": getattr(eng, "VERSION", None) if eng else None,
            "rules": rule_count,
            "rule_ids": rule_ids,
            "kb_batch": _ENGINE.get("kb_batch"),
            "source": "local",
            "audit": engine_kb_audit(idx),
        },
        "protocol": {"version": "v1.1", "samples": 2},
        "data_source": "local",
        "workspace": workspace_status(),
        "holdout": holdout_status(),
        "cases": kb_cases,
    }


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _send(self, code, obj):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _read_json(self):
        n = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(n).decode("utf-8") or "{}")

    def do_GET(self):
        try:
            if self.path.startswith("/api/health"):
                eng = protocol_engine()
                return self._send(200, {"ok": True, "sxtwl": sxtwl is not None,
                                        "engine": eng is not None,
                                        "kb": kb_index() is not None})
            if self.path.startswith("/api/report/meta"):
                eng = protocol_engine()
                return self._send(200, {
                    "engine": {"available": eng is not None,
                               "version": getattr(eng, "VERSION", None) if eng else None,
                               "root": _ENGINE["root"]},
                    "kb": {"available": kb_index() is not None, "dir": kb_dir()},
                    "protocol": {"dir": protocol_dir(),
                                 "samples": {k: bool(sample_path(k))
                                             for k in ("chart", "case")}},
                })
            if self.path.startswith("/api/report/sample/"):
                kind = self.path.split("?", 1)[0].rstrip("/").split("/")[-1]
                path = sample_path(kind)
                if not path:
                    return self._send(404, {"error": "样例不存在"})
                with open(path, encoding="utf-8") as fh:
                    sample = json.load(fh)
                return self._send(200, attach_chain(sample))
            if self.path.startswith("/api/versions"):
                return self._send(200, versions_data())
            if self.path.startswith("/api/xiji/map"):
                return self._send(200, xiji_map_data())
            if self.path.startswith("/api/study/meta"):
                return self._send(200, study_meta())
            if self.path.startswith("/api/kb/editions"):
                return self._send(200, editions_data())
            if self.path.startswith("/api/stats"):
                stats = platform_stats()
                return self._send(200, stats)
            if self.path.startswith("/api/compare"):
                return self._send(200, compare_data())
            if self.path.startswith("/api/kb/map"):
                return self._send(200, passage_map())
            if self.path.startswith("/api/kb/cases"):
                idx = kb_index()
                cases = []
                if idx:
                    f = os.path.join(idx["dir"], "cases", "cases.json")
                    cases = (load_json(f, {}) or {}).get("cases", [])
                return self._send(200, {"available": bool(cases), "cases": cases})
            if self.path.startswith("/api/kb/index"):
                idx = kb_index()
                if not idx:
                    return self._send(404, {"error": "KB 未接入"})
                passages = {pid: {k: rec.get(k) for k in
                                  ("id", "title", "chapter_id", "status")}
                            for pid, rec in idx["passages"].items()}
                algorithms = {aid: {"id": rec.get("id"), "name": rec.get("name"),
                                    "status": rec.get("status"),
                                    "formalization_level": rec.get("formalization_level")}
                              for aid, rec in idx["algorithms"].items()}
                alg_by_chapter = {}
                for rec in idx["passages"].values():
                    cid = rec.get("chapter_id")
                    if cid:
                        alg_by_chapter.setdefault(cid, set()).update(rec.get("algorithm_ids", []))
                chapters = {}
                for cid, rec in idx["chapters"].items():
                    algs = set(rec.get("algorithm_ids", [])) | alg_by_chapter.get(cid, set())
                    chapters[cid] = {
                        "id": rec.get("id"),
                        "title": rec.get("title"),
                        "group_label": rec.get("group_label"),
                        "status": rec.get("status"),
                        "volume": rec.get("volume"),
                        "algorithm_ids": sorted(algs),
                    }
                return self._send(200, {"available": True, "dir": idx["dir"],
                                        "passages": passages, "algorithms": algorithms,
                                        "chapters": chapters})
            if self.path.startswith("/api/kb/passage/"):
                pid = unquote(self.path.split("/api/kb/passage/", 1)[1].split("?", 1)[0].strip("/"))
                idx = kb_index()
                rec = idx["passages"].get(pid) if idx else None
                if not rec:
                    return self._send(404, {"error": "未找到篇章记录 " + pid})
                chapter = idx["chapters"].get(rec.get("chapter_id"))
                algs = []
                for aid in rec.get("algorithm_ids", []):
                    a = idx["algorithms"].get(aid)
                    if a:
                        algs.append({"id": a.get("id"), "name": a.get("name"),
                                     "status": a.get("status")})
                return self._send(200, {"passage": rec, "chapter": chapter, "algorithms": algs})
            if self.path.startswith("/api/kb/algorithm/"):
                aid = unquote(self.path.split("/api/kb/algorithm/", 1)[1].split("?", 1)[0].strip("/"))
                idx = kb_index()
                rec = idx["algorithms"].get(aid) if idx else None
                if not rec:
                    return self._send(404, {"error": "未找到算法记录 " + aid})
                chapters = []
                for cid in rec.get("chapter_ids", []):
                    c = idx["chapters"].get(cid)
                    if c:
                        chapters.append(c)
                return self._send(200, {"algorithm": rec, "chapters": chapters})
        except Exception as e:
            traceback.print_exc()
            return self._send(500, {"error": str(e)})
        return super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/report"):
            try:
                return self._send(200, engine_report(self._read_json()))
            except RuntimeError as e:
                return self._send(503, {"error": str(e)})
            except Exception as e:
                traceback.print_exc()
                return self._send(400, {"error": str(e)})
        if self.path.startswith("/api/present"):
            try:
                return self._send(200, present_payload(self._read_json()))
            except RuntimeError as e:
                return self._send(503, {"error": str(e)})
            except Exception as e:
                traceback.print_exc()
                return self._send(400, {"error": str(e)})
        if not self.path.startswith("/api/chart"):
            return self._send(404, {"error": "not found"})
        try:
            payload = self._read_json()
            out = try_claude(payload) or baseline(payload)
            return self._send(200, out)
        except Exception as e:
            traceback.print_exc()
            return self._send(400, {"error": str(e)})


if __name__ == "__main__":
    port = int(os.environ.get("YUANHAI_PORT", "8765"))
    print(f"Yuanhai research platform: http://127.0.0.1:{port}/")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
