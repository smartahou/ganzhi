# -*- coding: utf-8 -*-
"""
Claude v3 案例库独立校验 · 2026-12-03

原则：
  1. 不把 v3 的“装卦”当作原文依据；从 `原文段` 的卦画行重新解析本卦/变卦/动爻。
  2. 用本仓库 `tools/sixyao.py` 独立重算纳支、八宫、世应、六亲、旬空。
  3. 只输出结构/比对结果，不输出原文；失败项保留，不替原文补齐。
  4. 区分静卦（无动爻、无变卦）、未知动爻（符号缺失/块不完整）、
     无变卦（静卦）与缺失变卦（有动爻但未给变卦）。
输出：research/oracle_cases/v3_独立校验_20261203.json
"""

import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sixyao import BY_BITS, PALACE_INFO, line_rows, resolve, try_xun_kong  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "oracle_cases",
                   "增删卜易_重切_v3_20260616.json")
OUT = os.path.join(ROOT, "research", "oracle_cases",
                   "v3_独立校验_20261203.json")

BR = "子丑寅卯辰巳午未申酉戌亥"
EL = "木火土金水"
REL = "父母|兄弟|子孫|子孙|妻財|妻财|官鬼"
MOVE = "○ㄨ×OoX"
YANG = set("⚊○Oo")
YIN = set("⚋ㄨ×Xx")

ROW = re.compile(
    r"^(?P<rel>" + REL + r")(?P<b1>[" + BR + r"])(?P<e1>[" + EL + r"])"
    r"(?P<s1>[" + MOVE + r"⚊⚋])(?P<sy>世|应|應)?"
    r"(?:[　\s]+(?P<rel2>" + REL + r")?(?P<b2>[" + BR + r"])"
    r"(?P<e2>[" + EL + r"])(?P<s2>[⚊⚋])?)?$"
)

TRUNC = ["……", "…", "（缺）", "(缺)", "下缺", "残缺", "佚", "未详", "不详",
         "待核", "以下缺", "原文缺"]


def norm(s):
    return re.sub(r"\s+", "", s or "")


def sha(s):
    return hashlib.sha256(norm(s).encode("utf-8")).hexdigest()


def parse_blocks(text):
    """把连续六爻行按 6 行一块切分；返回 (blocks, bad_groups)。"""
    rows = []
    for ln in (text or "").split("\n"):
        ln2 = re.sub(r"[　\s]+", " ", ln.strip())
        m = ROW.match(ln2)
        if m:
            rows.append(m.groupdict())
    blocks, bad = [], []
    for i in range(0, len(rows), 6):
        chunk = rows[i:i + 6]
        if len(chunk) == 6:
            blocks.append(chunk)
        elif chunk:
            bad.append(len(chunk))
    return blocks, bad


def block_bits(block):
    """块按原文自上而下（六爻→初爻）；返回初爻→六爻的 bits。"""
    bits, dong, unknown = [], [], False
    for r in reversed(block):
        s1 = r["s1"]
        if s1 in YANG:
            bits.append("1")
        elif s1 in YIN:
            bits.append("0")
        else:
            unknown = True
            bits.append("?")
        if s1 in MOVE:
            dong.append(len(bits))
    return "".join(bits), dong, unknown


def block_bian(block):
    """从第二半解析变卦 bits；缺任何一行则返回 None。"""
    bits = []
    for r in reversed(block):
        s2 = r["s2"]
        if s2 == "⚊":
            bits.append("1")
        elif s2 == "⚋":
            bits.append("0")
        else:
            return None
    return "".join(bits)


def declared_bits(name):
    if not name or str(name).startswith("无"):
        return None
    try:
        h = resolve(str(name))
        return h["bits"] if h else None
    except KeyError:
        return None


def compare_zhuang(block, declared):
    """独立重算装卦，与 v3 装卦逐位比对。"""
    bits, _dong, unknown = block_bits(block)
    if unknown or "?" in bits:
        return ["zhuang_unverifiable"], None
    if bits not in BY_BITS:
        return ["zhuang_unverifiable"], None
    h = BY_BITS[bits]
    mine = line_rows(h["full"])
    out = []
    if not declared:
        return ["zhuang_missing"], h
    p = PALACE_INFO[bits]
    if declared.get("宫") != p["palace"]:
        out.append("zhuang_palace")
    if declared.get("世") != p["shi"]:
        out.append("zhuang_shi")
    if declared.get("应") != p["ying"]:
        out.append("zhuang_ying")
    rows = declared.get("爻") or []
    if len(rows) != 6:
        out.append("zhuang_rows")
        return out, h
    for exp, got in zip(mine["rows"], rows):
        if got.get("位") != exp["pos"]:
            out.append("zhuang_pos")
        if got.get("支") != exp["branch"]:
            out.append("zhuang_branch_%d" % exp["pos"])
        if got.get("五行") != exp["element"]:
            out.append("zhuang_element_%d" % exp["pos"])
        if got.get("六亲") != exp["relative"]:
            out.append("zhuang_relative_%d" % exp["pos"])
    return sorted(set(out)), h


def uniq(xs):
    out = []
    for x in xs:
        if x not in out:
            out.append(x)
    return out


with open(SRC, encoding="utf-8") as f:
    V = json.load(f)
CASES = V.get("cases", [])

rows = []
for c in CASES:
    text = c.get("原文段") or ""
    obj = c.get("客观输入") or {}
    flags = []
    detail = {}

    blocks, bad = parse_blocks(text)
    detail["blocks"] = len(blocks)
    detail["bad_groups"] = bad
    if not blocks:
        flags.append("no_hexagram_parsed")
    if bad:
        flags.append("incomplete_hexagram_block")
    if len(blocks) > 1:
        flags.append("multi_hexagram_block")
    if len(blocks) > 1:
        detail["spill_blocks"] = len(blocks) - 1

    # 下一案例头（不是同段问答）
    headers = len(re.findall(r"又如|又占|[子丑寅卯辰巳午未申酉戌亥]月[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]日占", text))
    if headers > 1:
        flags.append("next_case_header")

    if blocks:
        b0 = blocks[0]
        bits, dong, unknown = block_bits(b0)
        bian_bits = block_bian(b0)
        detail["parsed_ben_bits"] = bits
        detail["parsed_dong"] = dong
        detail["parsed_bian_bits"] = bian_bits

        if unknown or "?" in bits:
            flags.append("unknown_moving_symbol")
        dben = declared_bits(obj.get("本卦"))
        dbian = declared_bits(obj.get("变卦"))
        if dben is None:
            flags.append("declared_ben_missing_or_unknown")
        elif bits != dben:
            flags.append("ben_name_mismatch")
        else:
            detail["parsed_ben"] = BY_BITS[bits]["full"]

        # 静 / 动 / 无变卦 / 缺失变卦
        if not dong:
            if obj.get("变卦") and dbian is not None:
                flags.append("bian_without_moving")
            else:
                flags.append("static_gua")
        else:
            if not obj.get("变卦"):
                flags.append("bian_missing")
            elif dbian is None:
                flags.append("declared_bian_unknown")
            elif bian_bits is None:
                flags.append("unknown_bian_symbol")
            elif bian_bits != dbian:
                flags.append("bian_name_mismatch")
            else:
                diff = [i + 1 for i in range(6) if bits[i] != bian_bits[i]]
                if diff != dong:
                    flags.append("dong_bian_conflict")
                detail["diff_positions"] = diff

        # 装卦独立重算
        zf, h = compare_zhuang(b0, c.get("装卦"))
        flags.extend(zf)
        if h is not None and c.get("装卦"):
            # 世应字段另比
            p = PALACE_INFO[h["bits"]]
            if c["装卦"].get("世") == p["shi"] and c["装卦"].get("应") == p["ying"]:
                detail["zhuang_shi_ying_ok"] = True
        # 变卦装卦
        if obj.get("变卦") and bian_bits and "?" not in bian_bits and bian_bits in BY_BITS:
            if not c.get("变卦装卦"):
                flags.append("bian_zhuang_missing")
            else:
                ch = BY_BITS[bian_bits]
                mine = line_rows(ch["full"])
                p2 = PALACE_INFO[ch["bits"]]
                got = c["变卦装卦"]
                if got.get("宫") != p2["palace"]:
                    flags.append("bian_zhuang_palace")
                if got.get("世") != p2["shi"]:
                    flags.append("bian_zhuang_shi")
                if got.get("应") != p2["ying"]:
                    flags.append("bian_zhuang_ying")
                grows = got.get("爻") or []
                if len(grows) != 6:
                    flags.append("bian_zhuang_rows")
                else:
                    for exp, g in zip(mine["rows"], grows):
                        if g.get("位") != exp["pos"]:
                            flags.append("bian_zhuang_pos")
                        if g.get("支") != exp["branch"]:
                            flags.append("bian_zhuang_branch_%d" % exp["pos"])
                        if g.get("五行") != exp["element"]:
                            flags.append("bian_zhuang_element_%d" % exp["pos"])
                        if g.get("六亲") != exp["relative"]:
                            flags.append("bian_zhuang_relative_%d" % exp["pos"])
        elif obj.get("变卦") and not dong:
            pass

    # 旬空
    dk = try_xun_kong(obj.get("日辰") or "")
    if dk is None:
        flags.append("day_unparsed")
    elif c.get("旬空"):
        mine = set(dk)
        theirs = set(c["旬空"])
        if mine != theirs:
            flags.append("xunkong_mismatch")
            detail["xunkong_mine"] = "".join(sorted(mine))
            detail["xunkong_v3"] = c["旬空"]

    # 断语/结果与原文段
    src = norm(text)
    duan = norm(c.get("作者断语"))
    res = norm(c.get("记载结果"))
    dpos = src.find(duan) if duan else -1
    rpos = src.find(res) if res else -1
    if duan and dpos < 0:
        flags.append("duan_not_in_source")
    if res and rpos < 0:
        flags.append("result_not_in_source")
    if duan and res and dpos >= 0 and rpos >= 0 and rpos < dpos:
        flags.append("result_before_duan")
    if res and not duan:
        flags.append("result_without_duan")
    if duan and not res:
        flags.append("duan_without_result")
    if any(t in text for t in TRUNC):
        flags.append("truncation_marker")

    rows.append({
        "new_id": c.get("new_id"),
        "chapter": (c.get("来源") or {}).get("chapter"),
        "flags": uniq(flags),
        "detail": detail,
        "objective_key": [obj.get("月建"), obj.get("日辰"),
                          obj.get("本卦"), obj.get("变卦")],
        "text_sha": sha(text),
        "duan_sha": sha(c.get("作者断语")),
        "result_sha": sha(c.get("记载结果")),
        "has_result": bool(res),
        "has_duan": bool(duan),
    })

# 组装重复/事件簇
obj_groups = defaultdict(list)
res_groups = defaultdict(list)
text_groups = defaultdict(list)
for r in rows:
    obj_groups[tuple(r["objective_key"])].append(r["new_id"])
    if r["has_result"]:
        res_groups[r["result_sha"]].append(r["new_id"])
    text_groups[r["text_sha"]].append(r["new_id"])

obj_dup = {k: v for k, v in obj_groups.items() if len(v) > 1}
res_dup = {k: v for k, v in res_groups.items() if len(v) > 1}
text_dup = {k: v for k, v in text_groups.items() if len(v) > 1}

# 事件簇：同月日
md_groups = defaultdict(list)
for r in rows:
    md_groups[(r["objective_key"][0], r["objective_key"][1])].append(r["new_id"])
md_dup = {k: v for k, v in md_groups.items() if len(v) > 1}

ERROR_FLAGS = {
    "ben_name_mismatch", "bian_name_mismatch", "dong_bian_conflict",
    "zhuang_palace", "zhuang_shi", "zhuang_ying", "zhuang_rows",
    "bian_zhuang_palace", "bian_zhuang_shi", "bian_zhuang_ying",
    "bian_zhuang_rows", "xunkong_mismatch", "duan_not_in_source",
    "result_not_in_source", "result_before_duan",
    "declared_ben_missing_or_unknown", "bian_missing",
    "bian_without_moving", "no_hexagram_parsed",
}
PREFIX_ERROR = ("zhuang_branch_", "zhuang_element_", "zhuang_relative_",
                "bian_zhuang_branch_", "bian_zhuang_element_",
                "bian_zhuang_relative_")


def has_error(flags):
    return any(f in ERROR_FLAGS or f.startswith(PREFIX_ERROR) for f in flags)


clean = [r for r in rows if not has_error(r["flags"])]
full_chain = [r for r in rows if r["has_duan"] and r["has_result"]
              and not has_error(r["flags"])]
clean_full = [r for r in full_chain if "multi_hexagram_block" not in r["flags"]
              and tuple(r["objective_key"]) not in obj_dup]

summary = {
    "n_units": len(rows),
    "n_first_block_parsed": sum(1 for r in rows if r["detail"].get("blocks")),
    "n_no_hexagram": sum(1 for r in rows if "no_hexagram_parsed" in r["flags"]),
    "n_incomplete_block": sum(1 for r in rows if "incomplete_hexagram_block" in r["flags"]),
    "n_multi_block": sum(1 for r in rows if "multi_hexagram_block" in r["flags"]),
    "n_next_case_header": sum(1 for r in rows if "next_case_header" in r["flags"]),
    "n_static": sum(1 for r in rows if "static_gua" in r["flags"]),
    "n_static_with_bian": sum(1 for r in rows if "bian_without_moving" in r["flags"]),
    "n_moving_with_bian": sum(1 for r in rows if r["detail"].get("parsed_dong")
                              and r["detail"].get("parsed_bian_bits")),
    "n_bian_missing": sum(1 for r in rows if "bian_missing" in r["flags"]),
    "n_unknown_moving": sum(1 for r in rows if "unknown_moving_symbol" in r["flags"]),
    "n_ben_mismatch": sum(1 for r in rows if "ben_name_mismatch" in r["flags"]),
    "n_bian_mismatch": sum(1 for r in rows if "bian_name_mismatch" in r["flags"]),
    "n_dong_conflict": sum(1 for r in rows if "dong_bian_conflict" in r["flags"]),
    "n_zhuang_error": sum(1 for r in rows if any(f.startswith("zhuang_") for f in r["flags"])),
    "n_bian_zhuang_error": sum(1 for r in rows if any(f.startswith("bian_zhuang_") for f in r["flags"])),
    "n_xunkong_mismatch": sum(1 for r in rows if "xunkong_mismatch" in r["flags"]),
    "n_duan_not_in_source": sum(1 for r in rows if "duan_not_in_source" in r["flags"]),
    "n_result_not_in_source": sum(1 for r in rows if "result_not_in_source" in r["flags"]),
    "n_result_before_duan": sum(1 for r in rows if "result_before_duan" in r["flags"]),
    "n_full_chain": len(full_chain),
    "n_clean_full_chain": len(clean_full),
    "n_clean": len(clean),
    "duplicate_objective_groups": len(obj_dup),
    "duplicate_objective_extra": sum(len(v) - 1 for v in obj_dup.values()),
    "duplicate_result_groups": len(res_dup),
    "duplicate_text_groups": len(text_dup),
    "shared_month_day_groups": len(md_dup),
    "shared_month_day_extra": sum(len(v) - 1 for v in md_dup.values()),
    "counting_note": "n_moving_with_bian 指原文首块有动爻且有变列（含 v3 变卦字段为空的 9 条）；n_static 指无动爻；两类互斥。",
}

L3_SRC = os.path.join(ROOT, "research", "oracle_cases",
                      "v3全链32_核验_20260616.json")
L3_VS_CLEAN = None
if os.path.exists(L3_SRC):
    with open(L3_SRC, encoding="utf-8") as f:
        L3 = json.load(f)
    l3_ids = {str(r.get("id")) for r in L3 if r.get("L3")}
    clean_ids = {r["new_id"] for r in clean_full}
    only_l3 = sorted(l3_ids - clean_ids)
    L3_VS_CLEAN = {
        "l3_ids": sorted(l3_ids),
        "clean_ids": sorted(clean_ids),
        "only_l3": only_l3,
        "only_clean": sorted(clean_ids - l3_ids),
        "only_l3_reasons": {
            rid: next((r["flags"] for r in rows if r["new_id"] == rid), [])
            for rid in only_l3
        },
        "note": "9 L3 与 7 clean 同属 NU3 v3；差异仅为 only_l3；不能把两者说成不同案例集。",
    }

payload = {
    "meta": {
        "date": "2026-12-03",
        "source": "research/oracle_cases/增删卜易_重切_v3_20260616.json",
        "policy": "从原文段重解析卦画；用 tools/sixyao.py 独立重算；不采信 v3 装卦作为原文依据；不输出原文。",
        "scope": "结构/卦画/动变/装卦/旬空/断语结果定位/事件簇；不判吉凶，不拟合预测。",
        "limits": [
            "原文段可能含下一案例；multi_hexagram_block 只标出，不替 Claude 重切。",
            "断语/结果只在原文段内做定位，不做语义核对。",
            "静卦与未知动爻、无变卦与缺失变卦已分开计数。",
            "未逐字核刻；引文与卦画以项目内转录为准。",
        ],
    },
    "summary": summary,
    "rows": rows,
    "l3_vs_clean": L3_VS_CLEAN,
    "duplicates": {
        "objective": {str(k): v for k, v in obj_dup.items()},
        "result": {k: v for k, v in res_dup.items()},
        "text": {k: v for k, v in text_dup.items()},
        "month_day": {str(k): v for k, v in md_dup.items()},
    },
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

print(json.dumps(summary, ensure_ascii=False, indent=1))
print("wrote", OUT)
