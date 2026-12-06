# -*- coding: utf-8 -*-
"""应期引擎 v2（修正版）· 2026-12-07 (r13；原误标12-08，r14更正) — 修 ChatGPT 指出的 5 个 bug

**不改动冻结规格** 67-行人应期竞争.py；本文件是**独立修正实现**，建在正确原语 tools/sixyao.py 上：
 bug1 月破填实：改 用神冲支 → 用神本支(填实) + 六合(逢合)  [增删卜易 月破逢合/填实]
 bug2 十二长生临官：+4 → +3（阳顺 长生→临官 3 步）(本处若用长生立改用 3)
 bug3 旬空：改 任意输入 → 由日干支算 (sixyao.xun_kong)
 bug4 用真实 HX 案例（非构造卦）
 bug5 月建/日辰 真正参与状态（旺衰/空由月日算）
 bug6 多状态：空/破/旺衰/动变/回头克 同时判（不再单一 state）

规则（增删卜易 旬空章+应期，逐条）：
 - 真空/月破当空: 旺相/动/日建同支生扶者不空; 月建冲用神=月破
 - 静旺→值; 静衰→冲; 动→合/值(+变支); 空→填实(值)/冲空; 月破→填实(值)/逢合
 - 动化回头克 → blocked(不宜)
输出：research/yingqi_v2_20261207.json；并在真实 HX 上对照 observed。
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import sixyao as yao

BR = yao.BRANCHES
HE = dict(zip(BR, "丑子亥戌酉申未午巳辰卯寅"))
def opp(b): return BR[(BR.index(b) + 6) % 12]
def rel(a, b): return (yao.WUXING.index(b) - yao.WUXING.index(a)) % 5  # 1=生我? 定义同 67: (b-a)%5,2=克

def extract(row):
    if not row.get("base"): return None
    before = yao.resolve(row["base"]); after = yao.resolve(row.get("changed")) if row.get("changed") else before
    moving = [i for i, p in enumerate(zip(before["bits"], after["bits"]), 1) if p[0] != p[1]]
    panel = yao.line_rows(row["base"], row.get("changed"), moving)
    hidden = yao.line_rows(panel["palace"])["rows"]
    panel["hidden"] = [{"pos": l["pos"], "branch": l["branch"], "relative": l["relative"],
                        "element": l["element"]} for l in hidden
                       if l["relative"] not in {x["relative"] for x in panel["rows"]}]
    return panel

def states(line, month, day, kong):
    e = line["element"]; ws = yao.wangshuai(month)[e]
    empty = (line["branch"] in kong and ws not in ("旺", "相")
             and not line["moving"] and day[1] != line["branch"])
    broken = (line["branch"] == opp(month))            # 月建冲用神=月破
    return ws, empty, broken

def yingqi(line, month, day, kong):
    """返回 (status, candidates, reason)."""
    ch = line.get("changed")
    if ch and rel(ch["element"], line["element"]) == 2:   # 变克用=回头克
        return "blocked", [], "动化回头克"
    ws, empty, broken = states(line, month, day, kong)
    if broken:                                             # bug1 修正: 值+合, 非冲
        return "possible", [line["branch"], HE[line["branch"]]], "月破填实/逢合(值+合)"
    if empty:                                              # bug3: 空由日算
        return "possible", [line["branch"], opp(line["branch"])], "空填实(值)/冲空"
    if line["moving"]:
        cand = sorted({HE[line["branch"]], line["branch"], ch["branch"]}) if ch else sorted({HE[line["branch"]], line["branch"]})
        return "possible", cand, "动逢合/逢值(+变支)"
    if ws in ("旺", "相"):
        return "possible", [line["branch"]], "静旺逢值"
    return "possible", [opp(line["branch"])], "静衰逢冲"

def select(lines, subject):
    vis = [l for l in lines if l["relative"] == subject]
    mov = [l for l in vis if l["moving"]]
    return mov or vis, "visible"

def adjudicate(row):
    panel = extract(row)
    if not panel: return {"id": row["id"], "status": "abstain_no_chart"}
    month, day = row["month"], row["day"]
    kong = yao.xun_kong(day)
    lines = panel["rows"]
    sel, how = select(lines, row["subject"])
    if not sel:
        hid = [h for h in panel["hidden"] if h["relative"] == row["subject"]]
        if hid:
            line = dict(hid[0]); line.setdefault("changed", None); line.setdefault("moving", False)
            st, cand, why = yingqi(line, month, day, kong)
            return {"id": row["id"], "用神": "伏"+row["subject"], "status": st, "cands": cand, "why": "伏神:"+why, "kong": sorted(kong)}
        return {"id": row["id"], "status": "abstain_no_yongshen", "kong": sorted(kong)}
    outs = []
    for line in sel:
        st, cand, why = yingqi(line, month, day, kong)
        outs.append({"pos": line["pos"], "支": line["branch"], "status": st, "cands": cand, "why": why})
    blocked = all(o["status"] == "blocked" for o in outs)
    status = "not_obtained" if blocked else ("occurred" if any(o["status"] == "possible" for o in outs) else "unresolved")
    cands = sorted({c for o in outs if o["status"] == "possible" for c in o["cands"]})
    return {"id": row["id"], "subject": row["subject"], "kong": sorted(kong), "lines": outs, "status": status, "cands": cands}

def main():
    inp = json.load(open(os.path.join(ROOT, "codex-research", "67-行人章输入.json"), encoding="utf-8"))
    labels = {c["id"]: c for c in json.load(open(os.path.join(ROOT, "codex-research", "67-行人章结果标注.json"), encoding="utf-8"))["narrative"]}
    out = []
    print("%-7s %-9s %-7s %-10s %-12s %s" % ("id", "subject", "grain", "model", "observed", "cand_hit"))
    for row in inp:
        r = adjudicate(row)
        lab = labels.get(row["id"], {})
        obs = lab.get("observed", {})
        ob = obs.get("branch"); g = row.get("grain") or obs.get("grain")
        hit = (ob in r.get("cands", [])) if (ob and g == obs.get("grain") and g) else None
        r["observed"] = obs; r["author"] = lab.get("author")
        r["cand_hit_observed"] = hit
        out.append(r)
        print("%-7s %-9s %-7s %-10s %-12s %s" % (row["id"], row.get("subject"), str(g),
              r.get("status"), str(ob), ("✓" if hit else "✗" if hit is False else "-")))
    json.dump({"meta": {"date": "2026-12-08", "batch": "20261208_r13",
               "note": "独立修正实现(修5 bug),建於sixyao原语;非冻结规格;真实HX案例,构造性零。",
               "rules": "月破=值+合;空=值+冲;静旺值;静衰冲;动合值+变;回头克blocked。"},
               "cases": out}, open(os.path.join(ROOT, "research", "yingqi_v2_20261207.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=str)
    # HX09 人/书 对照（真实同卦两事件相反）
    print("\n=== HX09 渐之剥 同卦两事件（真实案例）===")
    for rid in ("HX09A", "HX09B"):
        r = next(x for x in out if x["id"] == rid)
        print(" ", rid, r.get("subject"), "status=", r["status"], "cands=", r.get("cands"),
              "observed=", r.get("observed"), "hit=", r["cand_hit_observed"])

if __name__ == "__main__":
    main()
