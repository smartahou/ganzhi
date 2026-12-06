# -*- coding: utf-8 -*-
"""六壬死亡/痊愈标签校正（2026-12-07，批次 r11）

依据 Codex 67 批：旧程序先查死/亡单字，再查生/安单字，导致
  - 蒙赦免死→death（DUAN-205）
  - 做酒生理→recover（DUAN-046）
  - 叔父死→问者 death（DUAN-005）
本脚本按全文结局做第一版重标，区分：
  death_target / recover_target / relative_death / pardoned / other_event / unjudgeable
保留旧文件；不把重标版称为最终人工核验。
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = os.path.join(ROOT, "research", "liuren_precision_20261207.json")
OUT = os.path.join(ROOT, "research", "liuren_precision_relabel_20261207.json")

# 第一版重标（按结局主体/否定/事项）
RELABEL = {
    "DUAN-004": ("other_event", "家计/充役/娶妇，无死亡或痊愈"),
    "DUAN-005": ("relative_death", "占宅，叔父死，非问者/宅主"),
    "DUAN-013": ("death_target", "占宅，越十六年果死（主体为宅主）"),
    "DUAN-031": ("relative_death", "占家宅，子多病费尽却死，非问者"),
    "DUAN-040": ("death_target", "占坟/终身，六年酒病更三年终"),
    "DUAN-046": ("other_event", "占前程，妻家做酒生理，享福而终；非痊愈"),
    "DUAN-047": ("death_target", "占前程，终死外州"),
    "DUAN-048": ("other_event", "占前程，历任/丧妻/丁忧，无问者死亡明确句"),
    "DUAN-049": ("other_event", "占前程，改业店屋/水碓，无死亡或痊愈"),
    "DUAN-052": ("other_event", "占科试，得第；非痊愈"),
    "DUAN-053": ("other_event", "占前程，或死或窜指他人，非问者"),
    "DUAN-059": ("death_target", "占终身，须见官而后死"),
    "DUAN-060": ("death_target", "占赴省试，心病，辛酉年卒"),
    "DUAN-062": ("death_target", "占孙前程，孙壬子年身死（目标为孙）"),
    "DUAN-063": ("unjudgeable", "八年丧归：可指丁忧归，不一定本人死"),
    "DUAN-065": ("death_target", "占终身，戊午身丧"),
    "DUAN-066": ("death_target", "占终身，归家而死"),
    "DUAN-067": ("relative_death", "病死三人；非问者"),
    "DUAN-068": ("death_target", "占前程，自然死也"),
    "DUAN-069": ("death_target", "占前程，八十七而终"),
    "DUAN-071": ("death_target", "占终身，五十三岁卒"),
    "DUAN-072": ("relative_death", "妻家子死；非问者"),
    "DUAN-074": ("death_target", "占赴任，本身死于仆手"),
    "DUAN-075": ("relative_death", "父母年高先亡；非问者"),
    "DUAN-080": ("death_target", "占前程，不赴任而死"),
    "DUAN-081": ("other_event", "子墮水几死/妻烧/折足；无目标死亡"),
    "DUAN-082": ("relative_death", "妻死/又死；非问者"),
    "DUAN-085": ("other_event", "占前程，家计荡尽；无死亡或痊愈"),
    "DUAN-086": ("death_target", "占前程，乙卯年死"),
    "DUAN-089": ("other_event", "子病几死/妻产几不得生；非目标死亡"),
    "DUAN-090": ("other_event", "丁母忧/子大病；非目标死亡或痊愈"),
    "DUAN-091": ("death_target", "占赴任，寿尽八月，庚申年八月歿"),
    "DUAN-092": ("other_event", "被拘得赦回家；非死亡或痊愈"),
    "DUAN-094": ("relative_death", "至壬子年一子果死；非问者"),
    "DUAN-096": ("death_target", "占前程，醉后中风而死"),
    "DUAN-099": ("recover_target", "自身大病，移坟后安宁"),
    "DUAN-103": ("death_target", "占终身，庚戌年不禄"),
    "DUAN-106": ("death_target", "占终身，寿七十七，甲午年死"),
    "DUAN-109": ("death_target", "占平生，配英州死"),
    "DUAN-111": ("other_event", "僧过水死，问者受刑；非目标死亡"),
    "DUAN-116": ("death_target", "占前程，配所同死"),
    "DUAN-121": ("relative_death", "占婚，母亡；非问者"),
    "DUAN-131": ("other_event", "求财，岳丈与三百千；非痊愈"),
    "DUAN-132": ("other_event", "平生养息/营生；非死亡或痊愈"),
    "DUAN-134": ("unjudgeable", "仅‘果如先生言’，无明确事件"),
    "DUAN-137": ("other_event", "占店，店被买断/屋死人多；非目标死亡"),
    "DUAN-143": ("other_event", "占前程，归家治生/发财；非痊愈"),
    "DUAN-145": ("recover_target", "及第后大病四十余日方安"),
    "DUAN-169": ("recover_target", "占妻病，数日后渐安，果孕"),
    "DUAN-172": ("death_target", "占自身不安，丙辰年死"),
    "DUAN-173": ("recover_target", "占子病，病果自愈"),
    "DUAN-175": ("death_target", "占病，狂言发喘而死"),
    "DUAN-177": ("death_target", "占儿病，先热渴而后喘死"),
    "DUAN-205": ("pardoned", "蒙恩赦而免死编管；非死亡"),
    "DUAN-209": ("other_event", "得财不善/后有悔；无死亡或痊愈"),
}


def main():
    old = json.load(open(OLD, encoding="utf-8"))
    rows = []
    for r in old["rows"]:
        lab, why = RELABEL.get(r["id"], ("unjudgeable", "未重标"))
        rows.append({**r, "old_label": r["label"], "label": lab, "relabel_reason": why})
    counts = Counter(r["label"] for r in rows)
    # 死亡/痊愈子集
    sub = [r for r in rows if r["label"] in ("death_target", "recover_target")]
    counts_sub = Counter(r["label"] for r in sub)
    # 模型：多数类
    majority = counts_sub.most_common(1)[0][0] if counts_sub else None
    base = sum(1 for r in sub if r["label"] == majority) / len(sub) if sub else None
    # 规则（同旧规则）
    def rule(r):
        f = r["features"]
        if f["guan"] and (f["baihu"] or f["she"]) and not f["zi"]:
            return "death_target"
        if f["zi"] and (not f["guan"] or f["kong_n"] > 0):
            return "recover_target"
        return majority
    rule_acc = sum(1 for r in sub if rule(r) == r["label"]) / len(sub) if sub else None
    # 医学明确子集
    medical_ids = {"DUAN-145", "DUAN-169", "DUAN-172", "DUAN-173", "DUAN-175", "DUAN-177", "DUAN-099"}
    med = [r for r in sub if r["id"] in medical_ids]
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r11",
                 "source": "liuren_precision_20261207.json + Codex 67 批标签错误",
                 "status": "first_pass_full_text_relabel",
                 "warning": "重标为第一版，未逐字双人核验；旧55例实验作废，不作可靠负结果。"},
        "old_counts": dict(Counter(r["old_label"] for r in rows)),
        "new_counts": dict(counts),
        "n": len(rows),
        "death_recover_subset": {"n": len(sub), "counts": dict(counts_sub),
                                 "majority": majority, "majority_acc": base,
                                 "rule_acc": rule_acc},
        "medical_subset": {"n": len(med), "counts": dict(Counter(r["label"] for r in med))},
        "known_errors": [
            {"id": "DUAN-205", "old": "death", "new": "pardoned", "why": "蒙恩赦而免死编管"},
            {"id": "DUAN-046", "old": "recover", "new": "other_event", "why": "做酒生理，原问前程"},
            {"id": "DUAN-005", "old": "death", "new": "relative_death", "why": "叔父死，非问者"}
        ],
        "rows": rows,
        "findings": [
            "旧55例中 death 37/recover 18；重标后 death_target 23/recover_target 4，另 relative_death 8、other 17、pardoned 1、unjudgeable 2。",
            "旧标签把亲属死亡、免死、财务/事业成功混入 death/recover；55例不是死亡/痊愈数据集。",
            "重标后 death/recover 子集 n=27，death 23/recover 4；多数类 0.852，规则仍不可能有统计意义。",
            "明确医学子集仅 7 例（145/169/172/173/175/177/099），不足以做预测模型。",
            "旧实验的负结果撤回：不是‘六壬无增量’的证据，而是标签/对象/否定错误。",
            "需按 Codex 67 的连续全文重标、双人核验、事件谓词/施受角色编码，重建数据集后再做公平基准。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("old", out["old_counts"])
    print("new", out["new_counts"])
    print("sub", out["death_recover_subset"])
    print("medical", out["medical_subset"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
