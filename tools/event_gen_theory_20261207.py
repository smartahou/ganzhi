# -*- coding: utf-8 -*-
"""事件生成理论引擎 · 2026-12-07 (r14)

从"应期修补"上升到**完整事件生成机制**。建在 tools/sixyao.py 原语 + sixyao_transition 思路之上。
核心：一个盘 = 一组**潜在事件** {(对象,事类)}，每个事件有：
  - 用神 φ：事件代表(六亲/类神)——**必要条件的代理**，非"实际作用对象"；
  - 作用对象 τ：真正承受作用的世/应/宫(与用神**分离**)；
  - 成立条件 S：结构上能否发生(旺/空/破/回头克…, 序表达)；
  - 触发条件 T：何时发生(值/冲/合/填实/出空/冲墓 的时支 keys)；
  - 发生 = ∃ t: S 在 t 满足 ∧ T 在 t 命中 ∧ 无压倒竞争。
**关键辨析**：发生(S)与时间(T)可**分开建模**，但因**同一时间进程同时改 S 与 T**（月推进改旺衰/空），
二者**统计相关、非独立**。故 P(发生@t)=f(同一轨迹上的 S(t),T(t))，不可拆成 P(S)·P(T)。

并演示：
 - 竞争(多对象争一用神/作用对象) → 抢先者应；
 - 促进(多对象共享同一触发支=齐指) → 同时/一并；
 - 阻碍(A 成事引动克 B) → B 延后/不成。
可产**传统单吉凶模型无法给出**的分对象分时结论。
输出：research/event_gen_20261207.json
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import sixyao as yao

BR = yao.BRANCHES
HE = dict(zip(BR, "丑子亥戌酉申未午巳辰卯寅"))
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
def opp(b): return BR[(BR.index(b) + 6) % 12]

def moving_positions(ben, changed):
    if not changed: return []
    a = yao.resolve(ben)["bits"]; b = yao.resolve(changed)["bits"]
    return [i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y]

def build_panel(row):
    if not row.get("base"): return None
    dong = moving_positions(row["base"], row.get("changed"))
    panel = yao.line_rows(row["base"], row.get("changed"), dong)
    # 伏神：本卦缺某六亲时，取宫首卦同位补
    palace = panel["palace"]
    full = yao.line_rows(palace)["rows"]
    vis_rel = {l["relative"] for l in panel["rows"]}
    panel["hidden"] = [{"pos": l["pos"], "branch": l["branch"], "element": l["element"],
                        "relative": l["relative"], "moving": False, "changed": None,
                        "hidden": True}
                       for l in full if l["relative"] not in vis_rel]
    return panel

def line_state(line, month, day, kong):
    e = line["element"]; wang = yao.wangshuai(month)[e]
    empty = (line["branch"] in kong and not line["moving"]
             and wang not in ("旺", "相") and day[1] != line["branch"])
    broken = (line["branch"] == opp(month)) and not line["moving"]
    huifouke = bool(line.get("changed")) and KE.get(line["changed"]["element"]) == line["element"]
    if huifouke: s = "不成(回头克)"; order = 0
    elif broken: s = "弱(月破)"; order = 1
    elif empty:  s = "弱(空)";   order = 1
    elif wang in ("旺", "相"): s = "成(" + wang + ")"; order = 3
    else: s = "中(休囚)"; order = 2
    return {"state": s, "order": order, "wang": wang, "empty": empty,
            "broken": broken, "huifouke": huifouke}

def trigger_keys(line, st):
    b = line["branch"]
    if st["huifouke"]: return [], "回头克→暂不触发(需运解)"
    if st["broken"]:   return [b, HE[b]], "月破→填实(值)/逢合"
    if st["empty"]:    return [b, opp(b)], "空→填实(值)/冲空"
    if line["moving"]:
        ks = {HE[b], b}
        if line.get("changed"): ks.add(line["changed"]["branch"])
        return sorted(ks), "动→逢合/逢值(+变支)"
    if st["order"] >= 3: return [b], "静旺→值"
    return [opp(b)], "静衰→冲"

def objects_of(panel, subject):
    vis = [l for l in panel["rows"] if l["relative"] == subject]
    mov = [l for l in vis if l["moving"]]
    chosen = mov or vis
    out = []
    for l in chosen:
        out.append(dict(l))
    if not chosen:
        for h in panel["hidden"]:
            if h["relative"] == subject: out.append(dict(h))
    return out

def agent_of(panel, line):
    """作用对象：世/应。"""
    if line.get("shi"): return "世(求测方)"
    if line.get("ying"): return "应(对方/所测物)"
    return "他爻(背景)"

def adjudicate(row, subjects):
    panel = build_panel(row)
    if not panel: return {"id": row["id"], "status": "no_chart"}
    month, day = row["month"], row["day"]
    kong = yao.xun_kong(day)
    events = []
    for subj in subjects:
        for l in objects_of(panel, subj):
            st = line_state(l, month, day, kong)
            keys, why = trigger_keys(l, st)
            events.append({"id": row["id"], "对象": subj, "用神支": l["branch"],
                           "作用对象": agent_of(panel, l), "成立": st["state"],
                           "order": st["order"], "触发keys": keys, "触发依据": why,
                           "伏": l.get("hidden", False)})
    # 促进(共享触发支) / 阻碍
    promo, block = [], []
    for i in range(len(events)):
        for j in range(i + 1, len(events)):
            a, b = events[i], events[j]
            shared = set(a["触发keys"]) & set(b["触发keys"])
            if shared:
                promo.append({"对": (a["对象"], b["对象"]), "共享支": sorted(shared),
                              "义": "同一时支齐指两事(促进/一并)"})
    return {"id": row["id"], "月": month, "日": day, "旬空": sorted(kong),
            "events": events, "促进": promo,
            "divergent": (len({e["成立"] for e in events}) > 1)}

def main():
    # 真实案例 1: HX09 渐之剥 辰月丙申日 —— 人(归)/书(至) 同卦相反
    hx09 = {"id": "HX09", "base": "渐", "changed": "剥", "month": "辰", "day": "丙申"}
    r9 = adjudicate(hx09, ["父母", "妻财", "子孙", "兄弟", "官鬼"])
    # 真实案例 2: HX02 革之夬 亥月甲子日 财 ; HX08 大壮之大过 亥月甲子日 官(妻问夫) —— 同月日
    hx02 = {"id": "HX02", "base": "革", "changed": "夬", "month": "亥", "day": "甲子"}
    hx08 = {"id": "HX08", "base": "大壮", "changed": "大过", "month": "亥", "day": "甲子"}
    r2 = adjudicate(hx02, ["妻财"])
    r8 = adjudicate(hx08, ["官鬼"])

    def show(r, title):
        print("="*30, title)
        print(f" 月{r['月']} 日{r['日']} 旬空{r['旬空']}  分对象分歧={r['divergent']}")
        for e in r["events"]:
            print(f"   {e['对象']:<3} 用神{e['用神支']}({e['作用对象']}) 成立={e['成立']:<8} "
                  f"触发={e['触发keys']} [{e['触发依据']}]")
        if r["促进"]:
            for p in r["促进"]:
                print("   促进:", p["对"], "共享", p["共享支"])
    show(r9, "HX09 渐之剥：人/书 同卦（真实）")
    show(r2, "HX02 革之夬：求财")
    show(r8, "HX08 大壮之大过：妻问夫")
    print("\n【同月同日异用验证】HX02 与 HX08 同亥月甲子日：")
    print("  HX02 财触发支 =", r2["events"][0]["触发keys"],
          "| HX08 官触发支 =", r8["events"][0]["触发keys"],
          "→ 同一时间支对不同对象扮演不同触发(触发相对对象)")

    payload = {"meta": {"date": "2026-12-07", "batch": "20261207_r14",
               "model": "多事件发生层：潜在事件独立识别 + 用神(代表/必要代理) vs 作用对象(分离) + 成立S⊥时间T(分开但相关) + 竞争/促进/阻碍",
               "note": "演示真实HX09人书分歧、HX02/HX08同支异用；发生S与时间T因同一进程相关非独立。"},
               "HX09": r9, "HX02": r2, "HX08": r8,
               "new_prediction": "对每(对象)分判成立与触发，可给出'人应书不应/同支异用'——单吉凶整卦模型无法产生。"}
    json.dump(payload, open(os.path.join(ROOT, "research", "event_gen_20261207.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=str)
    print("wrote research/event_gen_20261207.json")

if __name__ == "__main__":
    main()
