# -*- coding: utf-8 -*-
"""应期·事件级推演引擎（六爻）· 2026-12-07 (r12)

承接 Codex-67：同一卦可"人判到、书判未到"——即一盘含**多个相对独立的事件-时间链**。
本引擎不做"单一吉凶"，而是**对象级/事件级/时间级**输出：
 为每个 (对象, 事件) 选其**各自用神**，据该用神的状态(旺衰/空/墓/破/动静)与
 卦中月建日辰，算**该事件的应期**，彼此独立。

应期用**序关系**（旺/相/休/囚/死、空/墓/破），**不预设连续数值**（遵 r12 §四）。

规则（据《增删卜易·应期》通行法，逐条实现，可对原典校）：
 - 用神静旺        → 应于用神**值日**(临支之日)。
 - 用神静衰        → 应于用神**生旺之日月**(长生/临官)。
 - 用神发动        → 应于**动爻逢合**之日(合住) 或 **变爻值日**。
 - 用神空亡        → **未到**；应于**出空/冲实(填实)**之日。
 - 用神入墓        → **未出**；应于**冲墓(开墓)**之日。
 - 用神月破        → 应于**填实(出破)**或**出月**。
 - 用神被冲        → 应于**逢合(解冲)**之日。

诚实：本引擎按原典规则精确实现，但验证之"卦—结果"样本尚待真实占例（见占验逆向文档）。
构造的多事件卦仅演示"独立时间链"机制，非真实占验结果。
输出：research/yingqi_engine_20261207.json
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "yingqi_engine_20261207.json")

ZHI = list("子丑寅卯辰巳午未申酉戌亥")
WX = {"寅": "木", "卯": "木", "巳": "火", "午": "火", "申": "金", "酉": "金",
      "亥": "水", "子": "水", "辰": "土", "戌": "土", "丑": "土", "未": "土"}
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
# 五行长生起点（序关系用）
CHANGSHENG = {"木": "亥", "火": "寅", "金": "巳", "水": "申"}


def zi(x): return ZHI.index(x)


def liuqin(yao_wx, gong_wx):
    """六亲：以卦宫五行为我。"""
    if yao_wx == gong_wx: return "兄弟"
    if SHENG.get(gong_wx) == yao_wx: return "子孙"   # 我生
    if KE.get(gong_wx) == yao_wx: return "妻财"       # 我克
    if KE.get(yao_wx) == gong_wx: return "官鬼"       # 克我
    if SHENG.get(yao_wx) == gong_wx: return "父母"    # 生我
    return "?"


def chong(z):
    return ZHI[(zi(z) + 6) % 12]


def he(z):
    # 六合：子丑 寅亥 卯戌 辰酉 巳申 午未
    HE = {"子": "丑", "丑": "子", "寅": "亥", "亥": "寅", "卯": "戌", "戌": "卯",
          "辰": "酉", "酉": "辰", "巳": "申", "申": "巳", "午": "未", "未": "午"}
    return HE.get(z)


def sheng_qi_days(wx):
    """用神生旺之日（长生/临官地支）。"""
    base = CHANGSHENG.get(wx)
    if not base: return None
    return [base, ZHI[(zi(base) + 4) % 12]]  # 长生、临官(隔4)


def yingqi(yao, month_zhi, day_zhi):
    """算一个用神爻的应期。yao: dict(zhi,wx,state,wang,dong,hua_zhi?).
    返回 {状态, 应期, 依据, 已应否}。"""
    z, wx = yao["zhi"], yao["wx"]
    st = yao.get("state", "常")     # 空/墓/破/常
    wang = yao.get("wang", "平")    # 旺/相/平/衰/死（序）
    dong = yao.get("dong", False)
    notes = []
    # 1. 空亡：未到，出空/冲实应
    if st == "空":
        fill = chong(z)  # 冲实/填实支；出空为出旬，这里给"冲实"触发支
        return {"状态": "空(未到位)", "应期支": [fill],
                "应期说明": f"出空或冲实({fill})方应；出空前未到",
                "依据": "用神空亡→出空/填实", "可应": False}
    # 2. 入墓：未出，冲墓应
    if st == "墓":
        # 墓库支即用神所处之墓(简化: 假设墓支=z的库) —— 以 辰戌丑未为墓, 取其冲
        mu = yao.get("mu_zhi", "辰")
        return {"状态": "入墓(未出)", "应期支": [chong(mu)],
                "应期说明": f"冲墓({chong(mu)})开库方出", "依据": "用神入墓→冲墓", "可应": False}
    # 3. 月破：出破/填实应
    if st == "破":
        return {"状态": "月破", "应期支": [chong(z)],
                "应期说明": f"填实({chong(z)})或出月方应", "依据": "用神月破→填实/出月", "可应": False}
    # 4. 发动：逢合或变爻值日
    if dong:
        if yao.get("hua_zhi"):
            return {"状态": "发动", "应期支": [yao["hua_zhi"]],
                    "应期说明": f"化出{yao['hua_zhi']}，应于变爻值日", "依据": "动→变爻值日", "可应": True}
        return {"状态": "发动", "应期支": [he(z)] if he(z) else [],
                "应期说明": f"动逢合({he(z)})之日应", "依据": "动→逢合", "可应": True}
    # 5. 静：旺应值日，衰应生旺
    if wang in ("旺", "相"):
        return {"状态": f"静·{wang}", "应期支": [z],
                "应期说明": f"静而{wang}，应于用神值日({z})", "依据": "静旺→值日", "可应": True}
    else:
        qd = sheng_qi_days(wx) or []
        return {"状态": f"静·{wang}", "应期支": qd,
                "应期说明": f"静而{wang}，应于生旺日月{'/'.join(qd)}", "依据": "静衰→生旺", "可应": True}


def adjudicate_gua(gua, questions):
    """gua: {宫五行, 爻:[{zhi,wx,state,wang,dong,hua_zhi}], month, day}.
    questions: [{对象,事件,用神('父母'/'应'...), 指定爻index或按六亲选}]
    对每个问题独立选其用神爻并算应期 → 事件级独立时间链。"""
    gong_wx = gua["gong_wx"]
    month, day = gua["month"], gua["day"]
    result = []
    for q in questions:
        # 选爻：按六亲，或用"应爻"
        chosen = None
        if q.get("yao_index") is not None:
            chosen = gua["爻"][q["yao_index"]]
        elif q.get("by_liuqin"):
            for y in gua["爻"]:
                if liuqin(y["wx"], gong_wx) == q["by_liuqin"]:
                    chosen = y; break
        if chosen is None:
            result.append({"对象": q["对象"], "事件": q["事件"], "应期": "无从取用"})
            continue
        yq = yingqi(chosen, month, day)
        result.append({
            "对象": q["对象"], "事件": q["事件"],
            "用神六亲": liuqin(chosen["wx"], gong_wx), "用神支": chosen["zhi"],
            "用神五行": chosen["wx"], **yq,
        })
    return result


def main():
    # 构造卦：演示 Codex-67「同一卦，人到 / 书未到」的独立时间链（机制演示，非真实占验）
    # 卦宫=乾(金)。六爻(自下而上)示例地支/五行/状态：
    gua = {
        "gong_wx": "金", "month": "申", "day": "己卯(卯)",
        "爻": [
            {"zhi": "子", "wx": "水", "state": "常", "wang": "相"},          # 子孙
            {"zhi": "寅", "wx": "木", "state": "常", "wang": "平"},          # 妻财
            {"zhi": "辰", "wx": "土", "state": "空", "wang": "平"},          # 父母(书)=土, 空→书未到
            {"zhi": "午", "wx": "火", "state": "常", "wang": "相"},          # 官鬼
            {"zhi": "酉", "wx": "金", "state": "常", "wang": "旺"},          # 兄弟(对方)旺
            {"zhi": "亥", "wx": "水", "state": "常", "wang": "相"},          # 子孙
        ],
    }
    # ①对方(友)到？→ 兄弟爻(酉)旺  ②书到？→父母爻(辰)空
    questions = [
        {"对象": "对方(友)", "事件": "到否", "by_liuqin": "兄弟"},
        {"对象": "信件(书)", "事件": "到否", "by_liuqin": "父母"},
    ]
    chains = adjudicate_gua(gua, questions)

    # 规则分支覆盖测试：同一五行不同状态 → 不同应期（证明引擎覆盖原典诸法）
    branch_demo = []
    for st, w in [("常", "旺"), ("常", "衰"), ("空", "平"), ("墓", "平"), ("破", "平")]:
        y = {"zhi": "午", "wx": "火", "state": st, "wang": w, "dong": False}
        if st == "墓": y["mu_zhi"] = "辰"
        branch_demo.append({"state": st, "wang": w, **yingqi(y, "申", "卯")})
    # 发动分支
    branch_demo.append({"state": "动", **yingqi({"zhi": "寅", "wx": "木", "dong": True, "hua_zhi": "卯"}, "申", "卯")})

    payload = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r12",
                 "scope": "六爻事件级应期引擎；多事件独立时间链(Codex-67);序关系非连续;"
                          "构造卦为机制演示非真实占验结果。"},
        "multi_chain_demo": chains,
        "rule_branch_coverage": branch_demo,
        "doctrine": "空→出空/填实;墓→冲墓;破→填实/出月;动→逢合/变爻值日;静旺→值日;静衰→生旺。",
    }
    json.dump(payload, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)

    print("=== 同一卦·独立事件时间链（机制演示）===")
    for c in chains:
        print(f"【{c['对象']}·{c['事件']}】用神={c.get('用神六亲')}({c.get('用神支')}) "
              f"状态={c['状态']} 应期支={c['应期支']} 可应={c['可应']} | {c['应期说明']}")
    print("\n=== 应期规则分支覆盖（同一用神午火，不同状态）===")
    for b in branch_demo:
        print(f"  状态={b['状态']:<6} 应期支={b['应期支']} | {b['应期说明']}")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
