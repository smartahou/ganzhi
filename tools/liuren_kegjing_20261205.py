# -*- coding: utf-8 -*-
"""
六壬《课经集》原典案例库 · 2026-12-05

目标：从《六壬大全》卷七—卷十（课经集一~四）抽取全部“如…日…时…将…”
原典课例，逐条计算四课、九宗门三传，并与原典明载之三传/天将对照。

不做吉凶预测；只做：
  1) 输入（日干支、时支、月将）→ d=(将-时) mod12；
  2) 四课、课体、三传的独立复算；
  3) 原典若明载三传（“三传XXX”“传得/逢/见XXX”或三传天将格），逐条比对；
  4) 统计一致率、失配清单，供后续“类神/天将/救应”研究定位。

输出：
  research/liuren_kegjing_cases_20261205.json
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "liuren_kegjing_cases_20261205.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import liuren_nine_20261203 as LN  # noqa: E402

BRANCHES = LN.BRANCHES
BIDX = LN.BIDX
STEMS = LN.STEMS
JIGONG = LN.JIGONG

JIANG_ABBR = {
    "贵": "贵人", "蛇": "螣蛇", "朱": "朱雀", "合": "六合", "勾": "勾陈",
    "龙": "青龙", "空": "天空", "虎": "白虎", "常": "太常", "玄": "玄武",
    "阴": "太阴", "后": "天后",
}

DAY_RE = re.compile(r"([甲乙丙丁戊己庚辛壬癸])([子丑寅卯辰巳午未申酉戌亥])日")
SHI_RE = re.compile(r"([子丑寅卯辰巳午未申酉戌亥])时")
JIANG_RE = re.compile(r"([子丑寅卯辰巳午未申酉戌亥])将")
MONTH_RE = re.compile(r"(闰)?([正一二三四五六七八九十]{1,3})月")
SANC_RE = re.compile(r"(?:三传|传得|传逢|传见|传是)([子丑寅卯辰巳午未申酉戌亥]{3})")
PAIR_RE = re.compile(r"^([子丑寅卯辰巳午未申酉戌亥])[ 　]*([贵蛇朱合勾龙空虎常玄阴后])$")

CN = {"正": 1, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6,
      "七": 7, "八": 8, "九": 9, "十": 10, "十一": 11, "十二": 12}


def cn_month(tok):
    if tok in CN:
        return CN[tok]
    return None


def day_index(stem, branch):
    for n in range(60):
        if STEMS[n % 10] == stem and BRANCHES[n % 12] == branch:
            return n
    return None


def month_to_jiang(m):
    # 正月亥将、二月戌将、三月酉将…… 将index=(12-m)%12
    return BRANCHES[(12 - m) % 12]


TITLES = ("课", "格", "卦", "法")


def split_sections(lines):
    """按短标题行（…课/格/卦）切分，返回 [(title, start_line_idx, [lines])]。"""
    secs = []
    cur_title = None
    cur_start = 0
    cur = []
    for i, ln in enumerate(lines):
        s = ln.strip().replace("　", "").replace(" ", "")
        is_title = (2 <= len(s) <= 8 and s.endswith(("课", "格", "卦"))
                    and "如" not in s and "日" not in s and "时" not in s
                    and not s.startswith("象曰"))
        if is_title:
            if cur_title is not None:
                secs.append((cur_title, cur_start, cur))
            cur_title = s
            cur_start = i
            cur = []
        else:
            cur.append(ln)
    if cur_title is not None:
        secs.append((cur_title, cur_start, cur))
    return secs


def parse_grid(lines, start):
    """从 start 之后尝试解析三传天将三行：返回 [(branch, jiang)], idx_end。"""
    j = start
    # 跳至出现 pair 行
    seq = []
    k = j
    while k < len(lines) and k < start + 12:
        s = lines[k].strip().replace("　", "")
        if not s:
            k += 1
            continue
        m = PAIR_RE.match(s)
        if m:
            seq.append((m.group(1), m.group(2)))
            k += 1
            if len(seq) == 3:
                return seq, k
        else:
            if seq:
                break
            # 该行不是传行，继续找一次
            if "日" in s and "时" in s:
                break
        k += 1
    return (seq if len(seq) == 3 else None), k


def process_volume(path):
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    lines = raw.splitlines()
    # 去掉文件头注释块（--> 之前）
    body_start = 0
    for i, ln in enumerate(lines):
        if "-->" in ln:
            body_start = i + 1
            break
    lines = lines[body_start:]
    secs = split_sections(lines)
    cases = []
    for title, _start, sec in secs:
        for i, ln in enumerate(sec):
            s = ln.strip()
            if "如" not in s:
                continue
            md = DAY_RE.search(s)
            ms = SHI_RE.search(s)
            if not md or not ms:
                continue
            stem, branch = md.group(1), md.group(2)
            shi = ms.group(1)
            # 将：显式 X将 优先；否则 月将
            mj = JIANG_RE.search(s)
            jiang = None
            jiang_src = None
            if mj:
                jiang = mj.group(1)
                jiang_src = "explicit"
            else:
                mm = MONTH_RE.search(s)
                if mm:
                    m = cn_month(mm.group(2))
                    if m:
                        jiang = month_to_jiang(m)
                        jiang_src = "month%d" % m
            if jiang is None:
                continue
            n = day_index(stem, branch)
            if n is None:
                continue
            d = (BIDX[jiang] - BIDX[shi]) % 12
            cls = LN.classify_nine(n, d)
            lessons = LN.lessons(n, d)
            # 明载三传
            stated = None
            msc = SANC_RE.search(s)
            if msc:
                stated = msc.group(1)
            grid, _end = parse_grid(sec, i + 1)
            grid_sanc = "".join(g[0] for g in grid) if grid else None
            cases.append({
                "volume": os.path.basename(path),
                "ke": title,
                "sentence": s[:120],
                "day": stem + branch,
                "n": n,
                "shi": shi,
                "jiang": jiang,
                "jiang_src": jiang_src,
                "d": d,
                "rule": cls["rule"],
                "computed_sanc": "".join(cls["sanc"]) if cls["sanc"] else None,
                "stated_sanc": stated,
                "grid_sanc": grid_sanc,
                "grid_jiang": [JIANG_ABBR.get(g[1], g[1]) for g in grid] if grid else None,
                "lessons": [{"role": x["role"], "upper": x["upper"],
                             "lower": x["lower_label"], "rel": x["rel"]}
                            for x in lessons],
            })
    return cases


def shehai_depth_forward(upper, d, include_start=True):
    """顺数（+1）版本，用于检验课经是否支持“前行归本家”。"""
    p = (BIDX[upper] - d) % 12
    home = BIDX[upper]
    depth = 0
    q = p
    first = True
    while True:
        if q == home:
            break
        if include_start or not first:
            if LN.ke(LN.BRANCH_ELEM[q], LN.BRANCH_ELEM[home]):
                depth += 1
        if q == home:
            break
        q = (q + 1) % 12
        first = False
        if q == p:
            break
    return depth, p


def run_all(vols):
    all_cases = []
    for v in vols:
        p = os.path.join(ROOT, "research", "原典库", v)
        all_cases.extend(process_volume(p))
    return all_cases


def dedup(all_cases):
    seen = set()
    uniq = []
    for c in all_cases:
        key = (c["volume"], c["ke"], c["day"], c["shi"], c["jiang"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(c)
    return uniq


def score(uniq):
    def check(c):
        comp = c["computed_sanc"]
        ref = c["stated_sanc"] or c["grid_sanc"]
        if ref is None:
            return None
        return comp == ref
    verified = [c for c in uniq if (c["stated_sanc"] or c["grid_sanc"]) is not None]
    matches = [c for c in verified if check(c)]
    mismatches = [c for c in verified if check(c) is False]
    return verified, matches, mismatches


def main():
    vols = ["六壬大全__7.txt", "六壬大全__8.txt",
            "六壬大全__9.txt", "六壬大全__10.txt"]

    # baseline：现行（逆数）实现
    original_depth = LN.shehai_depth
    all_cases = run_all(vols)
    uniq = dedup(all_cases)
    v0, m0, x0 = score(uniq)
    base_rate = (len(m0) / len(v0)) if v0 else None

    # 改正：顺数（+1）
    LN.shehai_depth = shehai_depth_forward
    all_cases_f = run_all(vols)
    uniq_f = dedup(all_cases_f)
    v1, m1, x1 = score(uniq_f)
    LN.shehai_depth = original_depth
    fwd_rate = (len(m1) / len(v1)) if v1 else None

    verified, matches, mismatches = v0, m0, x0

    # 去重（同卷同日同时同将同课）
    seen = set()
    uniq = []
    for c in all_cases:
        key = (c["volume"], c["ke"], c["day"], c["shi"], c["jiang"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(c)

    # 对照：优先 stated，其次 grid
    def check(c):
        comp = c["computed_sanc"]
        ref = c["stated_sanc"] or c["grid_sanc"]
        if ref is None:
            return None
        return comp == ref

    verified = [c for c in uniq if (c["stated_sanc"] or c["grid_sanc"]) is not None]
    matches = [c for c in verified if check(c)]
    mismatches = [c for c in verified if check(c) is False]

    payload = {
        "meta": {
            "date": "2026-12-05",
            "source": "《六壬大全》卷七—卷十 课经集一~四（四库全书本，维基文库转录）",
            "scope": "抽取原典课例输入（日/时/将），独立复算四课与九宗门三传，与原典明载三传对照。",
            "note": "将=月将；显式‘X将’优先；‘N月将’按 将=(12-N) 推得。不做吉凶预测。",
        },
        "n_cases": len(uniq),
        "n_with_reference": len(verified),
        "n_match": len(matches),
        "n_mismatch": len(mismatches),
        "match_rate": (len(matches) / len(verified)) if verified else None,
        "by_ke": {},
        "cases": uniq,
        "mismatches": [{"ke": c["ke"], "day": c["day"], "shi": c["shi"],
                        "jiang": c["jiang"], "rule": c["rule"],
                        "computed": c["computed_sanc"],
                        "stated": c["stated_sanc"], "grid": c["grid_sanc"]}
                       for c in mismatches],
    }
    by_ke = {}
    for c in uniq:
        by_ke.setdefault(c["ke"], 0)
        by_ke[c["ke"]] += 1
    payload["by_ke"] = by_ke

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)

    print("cases", len(uniq), "with ref", len(verified),
          "match", len(matches), "mismatch", len(mismatches))
    print("FORWARD(顺数): with ref", len(v1), "match", len(m1),
          "mismatch", len(x1), "rate", fwd_rate)
    for m in x1[:15]:
        print("FWD-MISMATCH", m["ke"], m["day"], m["shi"], m["jiang"],
              "rule", m["rule"], "computed", m["computed_sanc"],
              "stated", m["stated_sanc"], "grid", m["grid_sanc"])
    print("by_ke(top):", sorted(by_ke.items(), key=lambda x: -x[1])[:15])
    for m in payload["mismatches"][:25]:
        print("MISMATCH", m)


if __name__ == "__main__":
    main()
