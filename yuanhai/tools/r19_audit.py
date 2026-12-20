# -*- coding: utf-8 -*-
"""R19: 印轴岁运规则 —— 官运不妨 / 财运破印（P046 端点）。

端点 YH-009-P046 己卯丁卯丙辰壬辰：用卯印、用癸官，官印两全少年清要；
- 癸亥运（癸=正官透）「亦不妨」→ 官运不妨（R-IND-2）。
- 庚申年（庚=偏财透，申本气庚；申中壬七杀）「七杀生申，破印不吉」→ 财运破印凶（R-IND-1）。

预登记规则（印格 = 月支本气为印）：
- R-IND-1：印格 ∧ 岁运干或运支本气五行为财 → 凶候选（财剋印）。
- R-IND-2：印格 ∧ 岁运干或运支本气五行为官（且非财）→ 不妨（官印相生，非凶）。
判定：文本「不妨」为非凶 → R-IND-2 吻合；文本「不吉」为凶 → R-IND-1 吻合。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, canggan, shishen, relations

def month_print(chart):
    month = chart["pillars"][1]["branch"]
    mq = [h for h in canggan.hidden_of(month) if h["qi"] == "本气"][0]["stem"]
    dm = chart["day_master"]["stem"]
    tg = shishen.ten_god(dm, mq)["name"]
    return tg in ("正印", "偏印"), tg

def stage_elems(gz):
    stem_elem = relations.ELEM_OF_GAN[gz[0]]
    bq = [h for h in canggan.hidden_of(gz[1]) if h["qi"] == "本气"][0]["stem"]
    return stem_elem, relations.ELEM_OF_GAN[bq]

def run():
    chart = paipan.build_chart_from_pillars(["己卯", "丁卯", "丙辰", "壬辰"])
    dm = chart["day_master"]["stem"]
    dm_elem = relations.ELEM_OF_GAN[dm]
    cai = relations.KE[dm_elem]
    guan = [k for k, v in relations.KE.items() if v == dm_elem][0]
    ok, tg = month_print(chart)
    rows = []
    for gz, text, side in (("癸亥", "亦不妨", "非凶"), ("庚申", "七杀生申破印，不吉", "凶")):
        se, be = stage_elems(gz)
        r1 = (cai in (se, be))
        r2 = (guan in (se, be)) and not r1
        if r1:
            pred = "凶候选"
        elif r2:
            pred = "不妨"
        else:
            pred = "中性"
        if pred == "凶候选" and side == "凶":
            v = "吻合(R-IND-1)"
        elif pred == "不妨" and side == "非凶":
            v = "吻合(R-IND-2)"
        elif pred == "中性":
            v = "弃权"
        else:
            v = "冲突"
        rows.append({"运": gz, "干五行": se, "支本气五行": be,
                     "R-IND-1财": r1, "R-IND-2官": r2,
                     "预测": pred, "文本": text, "文本侧": side, "判定": v})
    # 对照：岳飞盘（印格？甲子日 乙卯月? 月支卯本气乙=劫财，非印格 → 印轴不适用）
    yf = paipan.build_chart_from_pillars(["癸未", "乙卯", "甲子", "己巳"])
    yf_ok, yf_tg = month_print(yf)
    return {
        "端点": rows,
        "评分": dict(Counter(r["判定"] for r in rows)),
        "月印判定": {"P046": tg, "印格": ok},
        "岳飞对照": {"月支十神": yf_tg, "印格": yf_ok, "印轴适用": False},
        "依据": ["YH-009-P046 官印两全；癸亥运亦不妨；庚申年七杀生申破印不吉",
                 "YH-007-P027（印喜官生）系冻结 H 系既有读法"],
        "判读": "印轴岁运两条规则在 P046 的两阶段上 2/2 吻合；岳飞盘月支非印（劫财刃），印轴正确弃权。"
                "该规则簇与食伤-财-官簇（r17）正交：同一运势可能在两簇各得方向，需在推演器层做合并（下一轮）。",
        "限制": "端点只有一命例两阶段；庚申例中『七杀生申』按支本气+中气简化；未含官杀混杂判读；全部已见。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R19_AUDIT_SAVED " + str(out))
