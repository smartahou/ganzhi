# -*- coding: utf-8 -*-
"""Yuanhai Ziping local research server.

- Serves the independent `yuanhai/` frontend.
- `/api/chart` computes a calendar/structural baseline with sxtwl.
- If Claude provides `yuanhai_engine.py` with `analyze(payload)`, it is used as
  the research-layer engine; otherwise the response is explicitly marked
  `baseline` and judgment rules remain `pending`.
"""
import glob
import json
import os
import re
import sys
import traceback
import unicodedata
from collections import Counter
from datetime import date, datetime, timedelta
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(ROOT)
# 并行开发约定：Claude 的独立 worktree 与本模块同级（可被环境变量覆盖）。
SIBLING_ROOT = os.environ.get("YUANHAI_SIBLING_ROOT",
                              os.path.join(os.path.dirname(REPO_ROOT), "ganzhi-yuanhai"))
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
    for d in (os.path.join(SIBLING_ROOT, "yuanhai", "protocol"),
              os.path.join(ROOT, "protocol")):
        if os.path.isdir(d):
            return d
    return None


def kb_dir():
    for d in (os.environ.get("YUANHAI_KB_DIR"),
              os.path.join(ROOT, "kb"),
              os.path.join(SIBLING_ROOT, "yuanhai", "kb")):
        if d and os.path.isdir(d):
            return d
    return None


_KB_CACHE = {"key": None, "index": None}


def kb_index():
    base = kb_dir()
    if not base:
        return None
    files = sorted(glob.glob(os.path.join(base, "passages", "*.json")) +
                   glob.glob(os.path.join(base, "algorithms", "*.json")))
    key = (base, tuple((f, os.path.getmtime(f)) for f in files))
    if _KB_CACHE["key"] == key:
        return _KB_CACHE["index"]
    passages, algorithms, chapters = {}, {}, {}
    for f in files:
        with open(f, encoding="utf-8") as fh:
            data = json.load(fh)
        for rec in data.get("records", []):
            passages[rec["id"]] = rec
        for rec in data.get("algorithms", []):
            algorithms[rec["id"]] = rec
    chap_file = os.path.join(base, "chapters.json")
    if os.path.exists(chap_file):
        with open(chap_file, encoding="utf-8") as fh:
            for rec in json.load(fh).get("chapters", []):
                chapters[rec["id"]] = rec
    index = {"passages": passages, "algorithms": algorithms,
             "chapters": chapters, "dir": base}
    _KB_CACHE.update(key=key, index=index)
    return index


_ENGINE = {"checked": False, "module": None, "root": None, "rules": None}


def engine_rule_count(eng):
    if _ENGINE["rules"] is not None:
        return _ENGINE["rules"]
    try:
        rep = eng.analyze(1990, 5, 20, 14, 30, gender="M", name=None, liunian_year=2026)
        _ENGINE["rules"] = len(rep.get("rules", []))
    except Exception:
        traceback.print_exc()
        _ENGINE["rules"] = 0
    return _ENGINE["rules"]


def protocol_engine():
    """加载 Claude 的 yuanhai.engine；只读取，不修改其工作区。"""
    if _ENGINE["checked"]:
        return _ENGINE["module"]
    _ENGINE["checked"] = True
    roots = [os.environ.get("YUANHAI_ENGINE_ROOT"), REPO_ROOT, SIBLING_ROOT]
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
    return _ENGINE["module"]


def engine_report(payload):
    eng = protocol_engine()
    if eng is None:
        raise RuntimeError("研究层引擎未接入：未找到 yuanhai/engine（可设 YUANHAI_ENGINE_ROOT）")
    mode = payload.get("mode") or "birth"
    if mode == "pillars":
        pillars = payload.get("pillars") or []
        if len(pillars) != 4 or not all(isinstance(p, str) and len(p) == 2 for p in pillars):
            raise ValueError("四柱模式需要 4 个干支字符串")
        return eng.analyze_pillars(
            *pillars,
            gender=payload.get("gender") or "M",
            name=payload.get("name"),
            liunian_ganzhi=payload.get("liunian_ganzhi"),
            dayun_ganzhi=payload.get("dayun_ganzhi"),
        )
    ds = payload.get("date") or ""
    ts = payload.get("time") or "12:00"
    y, m, d = [int(x) for x in ds.split("-")]
    parts = ts.split(":")
    hh = int(parts[0])
    mm = int(parts[1]) if len(parts) > 1 else 0
    sex = payload.get("sex") or "male"
    gender = "F" if sex in ("female", "F", "女") else "M"
    return eng.analyze(
        y, m, d, hh, mm,
        gender=gender,
        name=payload.get("name"),
        liunian_year=int(payload.get("liunian_year") or 2026),
        late_zi_shift=bool(payload.get("late_zi_shift", True)),
        dayun_count=int(payload.get("dayun_count") or 10),
    )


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
    """将 KB 篇章记录的原文与阅读层段落做去标点精确锚定。"""
    idx = kb_index()
    corpus_path = os.path.join(ROOT, "data", "corpus.json")
    if not idx or not os.path.exists(corpus_path):
        return {"available": False, "passages": {}, "chapters": {}}
    key = (idx["dir"], os.path.getmtime(corpus_path), _KB_CACHE.get("key"))
    if _MAP_CACHE["key"] == key:
        return _MAP_CACHE["data"]
    with open(corpus_path, encoding="utf-8") as fh:
        corpus = json.load(fh)
    pnorm, owner = {}, {}
    for ch in corpus.get("chapters", []):
        for p in ch.get("paragraphs", []):
            pnorm[p["id"]] = normalize_text(p.get("text", ""))
            owner[p["id"]] = ch["id"]
    mapping, by_chapter = {}, {}
    for pid, rec in idx["passages"].items():
        texts = [t for t in rec.get("original_text", []) if t]
        if not texts:
            continue
        longest = max(texts, key=len)
        n = normalize_text(longest)
        if len(n) < 16:
            continue
        windows = []
        for start in (0, max(0, len(n) // 2 - 20), max(0, len(n) - 40)):
            w = n[start:start + 40]
            if len(w) >= 16 and w not in windows:
                windows.append(w)
        found = None
        for w in windows:
            for para_id, pn in pnorm.items():
                if w in pn:
                    found = para_id
                    break
            if found:
                break
        if found:
            mapping[pid] = {
                "paragraph": found,
                "chapter": owner[found],
                "title": rec.get("title"),
                "status": rec.get("status"),
                "quote": longest[:80],
            }
            by_chapter.setdefault(owner[found], []).append(pid)
    data = {"available": True, "passages": mapping, "chapters": by_chapter,
            "method": "原文 NFKC 归一、去标点后取 40 字窗口精确匹配"}
    _MAP_CACHE.update(key=key, data=data)
    return data


def compare_data():
    """本地外部项目对照 + Claude 结构化对照（若已写入）。"""
    base = {}
    local = os.path.join(ROOT, "data", "comparisons.json")
    if os.path.exists(local):
        with open(local, encoding="utf-8") as fh:
            base = json.load(fh)
    claude_path = None
    for p in (os.environ.get("YUANHAI_COMPARE_FILE"),
              os.path.join(SIBLING_ROOT, "yuanhai", "comparisons", "comparisons.json"),
              os.path.join(SIBLING_ROOT, "yuanhai", "protocol", "comparisons.json"),
              os.path.join(ROOT, "data", "comparisons_claude.json")):
        if p and os.path.exists(p):
            claude_path = p
            break
    claude = None
    if claude_path:
        with open(claude_path, encoding="utf-8") as fh:
            claude = json.load(fh)
    if claude:
        for key in ("projects", "texts", "algorithms", "charts"):
            got = claude.get(key) or []
            seen = {x.get("id") for x in base.get(key, []) if isinstance(x, dict)}
            base.setdefault(key, [])
            base[key].extend(x for x in got if isinstance(x, dict) and x.get("id") not in seen)
        versions = claude.get("versions") or {}
        base.setdefault("versions", {})
        for key in ("snapshots", "changes"):
            if versions.get(key):
                base["versions"].setdefault(key, []).extend(versions[key])
        if claude.get("unresolved"):
            base.setdefault("unresolved", [])
            base["unresolved"].extend(claude["unresolved"])
    base.setdefault("meta", {})
    base["meta"]["claude_comparison"] = {
        "present": claude is not None,
        "path": os.path.relpath(claude_path, REPO_ROOT) if claude_path else None,
    }
    return base


def platform_stats():
    corpus_path = os.path.join(ROOT, "data", "corpus.json")
    corpus = {}
    if os.path.exists(corpus_path):
        with open(corpus_path, encoding="utf-8") as fh:
            corpus = json.load(fh)
    chapters = corpus.get("chapters", [])
    idx = kb_index()
    research = {"chapters": 0, "by_status": {}, "passages": 0, "algorithms": 0, "cases": 0}
    kb_cases = []
    if idx:
        status = Counter(c.get("status", "未研究") for c in idx["chapters"].values())
        research = {
            "chapters": len(idx["chapters"]),
            "by_status": dict(status),
            "passages": len(idx["passages"]),
            "algorithms": len(idx["algorithms"]),
            "cases": 0,
        }
        case_file = os.path.join(idx["dir"], "cases", "cases.json")
        if os.path.exists(case_file):
            with open(case_file, encoding="utf-8") as fh:
                kb_cases = json.load(fh).get("cases", [])
            research["cases"] = len(kb_cases)
    eng = protocol_engine()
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
            "rules": engine_rule_count(eng) if eng else 0,
        },
        "protocol": {"version": "v1", "samples": 2},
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
                    return self._send(200, json.load(fh))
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
                    if os.path.exists(f):
                        with open(f, encoding="utf-8") as fh:
                            cases = json.load(fh).get("cases", [])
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
