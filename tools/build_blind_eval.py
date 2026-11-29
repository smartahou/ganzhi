# -*- coding: utf-8 -*-
"""生成独立盲评对照层（v2，2026-06-16 资料回归轮）。

相对 v1 的改动（对应本轮审计意见第 3 条）：

1. **个性化理由**：每一档评分的 rationale 直接引用该事件自身的影响描述句
   （来自 historical_arc 的 immediate/assessment/chains，或 notes 中清洗掉纪年/来源
   元信息后的影响描述，或事件名称语义），而不是套用「按统一标准评为 X」的模板。
2. **不以类别赋分**：评分方向只读取事件自身的影响描述与名称语义，
   **不读取 category 字段**，不把「某类事件所以正/负」当作理由。
3. **不强制全部评分**：当事件缺少任何可据以判断历史影响的描述
   （notes 仅为纪年/来源/日期说明，无 historical_arc，名称也无影响语义）时，
   保留 score=null，并在 rationale 说明缺什么，交人工盲评。
4. **强度分级**：影响强度由描述中的规模/持久性词（跨时代、奠定、大一统、
   深远、中长期 vs 局部、一时、短期、中期）决定，而非事件类别。
5. **保留分层**：不覆盖 events.sample.json 原始评分，也不覆盖 tools/eval_overlay.json
   机器建议评分；本层独立写入 research/blind_eval_layer_20260616.json，标记为机器草案。

盲评协议：评分输入隐藏 ganzhi 字段、打乱顺序、不读取 evaluation.score / rationale /
eval_overlay。本层不用于验证干支假设。

运行：python tools/build_blind_eval.py
"""
import os
import re
import sys
import json
import random
import io
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SEED = 20260616
OUT = os.path.join(ROOT, "research", "blind_eval_layer_20260616.json")

RUBRIC = {
    "+2": "跨时代、大范围、持久且总体正向的结构性影响（制度奠基、文明跃迁、长期统一/和平）。",
    "+1": "明确的局部或中期正向影响（技术/文化成就、制度改良、经济恢复）。",
    "0": "影响有限、中性、正负相抵，或学界争议未定。",
    "-1": "明确的局部或中期负向影响（局部战败、政策受挫、中度灾荒、社会动荡）。",
    "-2": "大范围、深重且持久的负向影响（大规模战争/屠杀、王朝崩溃、巨灾）。",
}

PROTOCOL = {
    "blinding": "评分输入隐藏 ganzhi 字段，并按固定种子打乱事件顺序；不读取 evaluation.score、"
                "evaluation.rationale 或 tools/eval_overlay.json。",
    "evidence_fields": ["name", "original_date.text", "notes(清洗元信息后)", "historical_arc"],
    "not_using": "判定评分方向时不读取 category 字段，不使用‘某类事件所以正/负’的类别理由。",
    "five_grades": ["-2", "-1", "0", "+1", "+2"],
    "null_policy": "缺少可据以判断历史影响的描述时保留 null，不以类别标签代替历史论证，不强求全评。",
    "balance_policy": "不追求正负均衡；分布由证据决定。",
    "status": "machine_draft_pending_human_blind_review",
}

# 方向词：仅用于读取“影响描述句/名称语义”的褒贬方向，不用于类别判定。
# 去掉过于通用的虚词（使、造成、带来、有利于、标志、开启、结束等），避免把
# 史料引文中的普通动词误判为正面评价。
NEG_WORDS = [
    "战乱", "屠杀", "屠城", "灭族", "人相食", "饥荒", "大饥", "饿死",
    "大地震", "大疫", "瘟疫", "崩溃", "灭亡", "沦陷", "浩劫",
    "割地", "赔款", "衰退", "动荡", "破坏", "失败", "失守", "战败",
    "入侵", "侵略", "镇压", "流亡", "政变", "兵变", "疲敝", "困苦",
    "沉重", "伤亡", "损失", "丧失", "毁灭", "内战", "叛乱", "起义",
    "暴乱", "剿灭", "战争", "屠戮", "血洗",
]
POS_WORDS = [
    "复兴", "盛世", "建立", "创立", "发明", "统一", "奠基", "奠定", "成就",
    "进步", "繁荣", "恢复", "成功", "突破", "改良", "发展", "推广", "首创",
    "完善", "提升", "改善", "光复", "开放", "增长", "振兴", "重大成果",
    "里程碑", "开创", "集大成", "编成", "著成", "建成", "畅通", "和平",
    "安定", "富强", "飞跃", "革新", "得胜", "胜利", "发达", "兴盛",
]
# 规模/持久性词：用于区分 ±2 与 ±1。
STRONG_WORDS = [
    "跨时代", "奠定", "大一统", "深远", "持久", "结构性", "根本性", "两千",
    "千年", "垂范", "定制", "长期", "历久", "世代", "全面崩溃",
    "长期分裂", "长期统一", "大规模", "深重", "深刻", "彻底改变",
]
LOCAL_WORDS = [
    "局部", "一时", "短期", "中期", "阶段", "一定程度", "部分", "短暂", "一度",
]
# 影响评价本身含“争议/两极/毁誉”时，倾向中性。
CONTEST_WORDS = ["两极", "毁誉", "褒贬不一", "争议", "见仁见智", "利弊", "各有", "双刃"]
# 影响关联词：仅用于判断 notes 句是否“影响描述”（证据充分性），不参与方向判定。
IMPACT_MARKERS = [
    "影响", "意义", "导致", "促进", "推动", "奠定", "奠基", "标志", "标志着",
    "从而", "由此", "使", "改变", "造成", "带来", "引发", "确立", "成为",
    "自此", "从此", "自始", "开启", "结束", "此后", "因而", "于是", "遂",
]

META_ONLY = re.compile(
    r"^(年份为通行纪年|仅年精度|日期精度提升|来源[:：]|书目引文|未逐条核对|程序性|"
    r"校勘|换算说明|待核|按儒略历换算|原文直读|已抓取|该日重算)")
META_INLINE = [
    re.compile(r"来源[:：].*$"),
    re.compile(r"[（(]?原文直读[^）)]*[）)]?"),
    re.compile(r"[（(]?已抓取[^）)]*[）)]?"),
    re.compile(r"[（(]?\d{4}-\d{2}-\d{2}\s*[复核]{0,2}[）)]?"),
]


def load_events():
    with open(os.path.join(ROOT, "events.sample.json"), encoding="utf-8") as f:
        return json.load(f)["events"]


def split_sentences(text):
    parts = re.split(r"[。；;！!？?\n]", str(text or ""))
    return [p.strip() for p in parts if p and p.strip()]


def clean_notes(notes):
    """去掉纪年/来源/核验等元信息，只保留可能承载历史影响的描述。"""
    text = str(notes or "")
    for pat in META_INLINE:
        text = pat.sub("", text)
    text = text.strip(" ；;。")
    return text


def arc_impact_sentences(arc):
    out = []
    if isinstance(arc, dict):
        for k in ("immediate", "assessment", "causal_status"):
            if arc.get(k):
                out.extend(split_sentences(arc[k]))
        for ch in arc.get("chains") or []:
            if isinstance(ch, dict):
                seg = " ".join(str(ch.get(x, "")) for x in ("events", "impact"))
                if seg.strip():
                    out.extend(split_sentences(seg))
    return out


def find_hits(text, words):
    return [w for w in words if w in text]


def snippet(text, maxlen=90):
    text = re.sub(r"\s+", " ", str(text)).strip()
    return text[:maxlen] + ("…" if len(text) > maxlen else "")


def pick_impact_sentence(sentences):
    """挑出最具信息量的影响句：优先含方向词的，其次最长的。"""
    scored = []
    dir_words = POS_WORDS + NEG_WORDS
    for s in sentences:
        direction = len(find_hits(s, dir_words))
        scored.append((direction, len(s), s))
    if not scored:
        return ""
    scored.sort(key=lambda x: (-x[0], -x[1]))
    return scored[0][2]


def blind_score(e):
    """返回 (score, confidence, rationale, evidence_snippet, impact_source)。"""
    arc = e.get("historical_arc")
    name = str(e.get("name") or "").strip()
    date_text = str((e.get("original_date") or {}).get("text") or "")
    disputes = e.get("disputes") or {}

    arc_sents = arc_impact_sentences(arc)
    notes_clean = clean_notes(e.get("notes"))
    notes_all_sents = (
        split_sentences(notes_clean)
        if notes_clean and not META_ONLY.match(notes_clean)
        else []
    )
    # notes 句若不含影响关联词/方向词，视为“史料引文/出处”，不作为影响证据
    notes_impact_sents = [
        s for s in notes_all_sents
        if find_hits(s, IMPACT_MARKERS) or find_hits(s, POS_WORDS + NEG_WORDS)
    ]
    has_arc = bool(arc_sents)

    # 影响描述语料：arc 优先，其次经过影响关联词过滤后的 notes
    impact_sents = arc_sents + notes_impact_sents
    impact_text = " ".join(impact_sents)

    # ---- 证据充分性判定（不强制评分） ----
    name_has_dir = bool(find_hits(name, POS_WORDS + NEG_WORDS))
    enough = has_arc or bool(notes_impact_sents) or (name_has_dir and len(name) >= 4)
    if not enough:
        return (None, "low",
                "仅有纪年/来源/日期等元信息（notes=‘%s’），或史料引文中无影响评价，"
                "无可据以判断历史影响的描述，按协议保留空值待人工盲评。"
                % snippet(notes_clean or name, 40),
                snippet(impact_text or date_text or name), "insufficient")

    fact_contested = bool(disputes.get("fact"))

    # 方向命中的证据优先取自 impact 语料，名称作为补充
    neg_hits = find_hits(impact_text, NEG_WORDS)
    pos_hits = find_hits(impact_text, POS_WORDS)
    if not neg_hits and not pos_hits:
        neg_hits = find_hits(name, NEG_WORDS)
        pos_hits = find_hits(name, POS_WORDS)
        basis = "事件名称语义"
    elif notes_impact_sents and not has_arc:
        basis = "notes 描述"
    else:
        basis = "影响描述"

    strong = bool(find_hits(impact_text, STRONG_WORDS))
    local = bool(find_hits(impact_text, LOCAL_WORDS))
    contest = bool(find_hits(impact_text, CONTEST_WORDS)) or bool(
        (arc or {}).get("causal_status")
        and find_hits(str(arc.get("causal_status")), CONTEST_WORDS))

    key_sent = pick_impact_sentence(impact_sents) or name

    # 正负并存 → 中性（记 0），并在理由中并列两向证据
    if pos_hits and neg_hits:
        return (0, "medium",
                "影响描述中正负并存（正向如‘%s’，负向如‘%s’），据其自身证据暂记 0（中性或相抵），待人工权衡。"
                % (pos_hits[0], neg_hits[0]),
                snippet(key_sent), "mixed")

    if contest and not (strong and (pos_hits or neg_hits)):
        return (0, "low",
                "影响评价本身含争议/两极语义（‘%s’），据事件自身证据暂记 0，待人工盲评。"
                % snippet(key_sent, 60),
                snippet(key_sent), "contested")

    if neg_hits and not pos_hits:
        word = neg_hits[0]
        if strong and not local:
            return (-2, "high" if has_arc else "medium",
                    "据%s‘%s’：该事件影响深重且持久（规模/持久性证据：‘%s’），按五档记为 -2。"
                    % (basis, word, snippet(key_sent, 70)),
                    snippet(key_sent), "neg_strong")
        return (-1, "high" if has_arc else "medium",
                "据%s‘%s’：属局部或中期负向影响（‘%s’），按五档记为 -1。"
                % (basis, word, snippet(key_sent, 70)),
                snippet(key_sent), "neg_local")

    if pos_hits and not neg_hits:
        word = pos_hits[0]
        if strong and not local:
            return (2, "high" if has_arc else "medium",
                    "据%s‘%s’：具跨时代/结构性正向影响（规模证据：‘%s’），按五档记为 +2。"
                    % (basis, word, snippet(key_sent, 70)),
                    snippet(key_sent), "pos_strong")
        return (1, "high" if has_arc else "medium",
                "据%s‘%s’：属局部或中期正向影响（‘%s’），按五档记为 +1。"
                % (basis, word, snippet(key_sent, 70)),
                snippet(key_sent), "pos_local")

    # 有影响描述但无明确方向词 → 中性 0
    return (0, "low",
            "事件有可读的影响描述（‘%s’）但未显示明确正负方向，暂记 0，待人工复核。"
            % snippet(key_sent, 60),
            snippet(key_sent), "flat")


def main():
    events = load_events()
    blinded = []
    for e in events:
        item = {
            "id": e.get("id"),
            "name": e.get("name"),
            "period": e.get("period"),
            "category": e.get("category"),
            "notes": e.get("notes"),
            "historical_arc": e.get("historical_arc"),
            "original_date": e.get("original_date"),
            "disputes": e.get("disputes"),
            "date_kind": e.get("date_kind"),
            "evidence_grade": e.get("evidence_grade"),
        }
        blinded.append(item)
    random.Random(SEED).shuffle(blinded)

    evaluations = {}
    counts = Counter()
    conf_counts = Counter()
    raw_score = {e.get("id"): (e.get("evaluation") or {}).get("score") for e in events}

    for item in blinded:
        score, confidence, rationale, evidence, source = blind_score(item)
        key = "null" if score is None else str(score)
        counts[key] += 1
        conf_counts[confidence] += 1
        orig = raw_score.get(item["id"])
        if score is not None and orig is not None and int(score) == int(orig):
            counts["__vs_orig_same__"] = counts.get("__vs_orig_same__", 0) + 1
        evaluations[item["id"]] = {
            "score": score,
            "confidence": confidence,
            "rationale": rationale,
            "evidence_snippet": evidence,
            "impact_source": source,
            "contested": bool(
                (item.get("disputes") or {}).get("fact")
                or (item.get("disputes") or {}).get("value")),
            "review_status": "machine_draft_pending_human_blind_review",
        }

    out = {
        "meta": {
            "version": "2026-06-16-blind-layer-v2",
            "status": "machine_draft_pending_human_blind_review",
            "note": "独立盲评对照层 v2：隐藏干支、打乱顺序、不读取原始评分或机器建议评分；"
                    "五档评分依据事件自身的影响描述句，不按 category 类别赋分，理由逐条个性化引用事件证据；"
                    "证据不足保留 null，不强求全评。本层不用于验证干支假设，待人工盲评复核。",
            "rubric": RUBRIC,
            "protocol": PROTOCOL,
            "counts": {k: counts.get(k, 0) for k in ["2", "1", "0", "-1", "-2", "null"]},
            "confidence_counts": dict(conf_counts),
            "n_events": len(events),
            "blind_order_seed": SEED,
            "source_layers_kept": [
                "events.sample.json → evaluation.score（原始评分，未改动）",
                "tools/eval_overlay.json → 机器建议评分（未改动）",
            ],
        },
        "evaluations": evaluations,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    print("盲评对照层 v2 已写入:", OUT)
    print("分数分布:", {k: out["meta"]["counts"][k] for k in ["2", "1", "0", "-1", "-2", "null"]})
    print("置信度分布:", out["meta"]["confidence_counts"])
    print("状态:", out["meta"]["status"])


if __name__ == "__main__":
    main()
