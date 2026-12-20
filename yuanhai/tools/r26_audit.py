# -*- coding: utf-8 -*-
"""R26: 喜忧篇（YH-023）自动化拆分器 —— 把 135 段喜忧断语拆成端点候选队列。

抽取规则（纯文本结构，不做语义裁决）：
- 按句号切分，每句作为一个候选端点；
- 句中同时包含 态度词（喜/忌/宜/不宜/吉/凶/无妨/可/不可）与 客体词（五行/十神/格局/运限），则建立一个端点候选；
- 建议标签：包含喜/宜/吉/可/无妨 → 喜候选；包含忌/不宜/凶/不可 → 忌候选；两者并存 → 待裁；
- 建议层级：喜忧端点层→待验证（需后续端点验证器关联语义与命例）。
输出 docs/xiji_endpoint_queue.json：候选清单 + 统计。
"""
import json, re, codecs
from collections import Counter
from yuanhai.tools import r13b_audit as base

ATTITUDE = {"喜", "忌", "宜", "不宜", "吉", "凶", "可", "不可", "无妨", "妨", "宜避", "忌讳"}
OBJECT = {"木", "火", "土", "金", "水", "财", "官", "杀", "印", "比劫", "食伤", "偏财", "正财",
          "正官", "偏官", "正印", "偏印", "食神", "伤官", "比肩", "劫财", "七杀", "正杀", "官杀",
          "官星", "杀星", "印星", "食星", "伤星", "金局", "火局", "木局", "水局", "土局",
          "身旺", "身弱", "旺", "弱", "大运", "岁运", "流年", "月令", "日主", "命局", "格局",
          "夺食", "合杀", "破印", "伤官见官"}

SENT_SPLIT = re.compile(r"[。！？\.\!\?]")
PUNCT = re.compile(r"[\s，、；：‘’“”（）【】《》—-]")

# R27 修正：原 R26 只做子串匹配，“不喜/不宜/未必为凶”等否定式被误判为喜或忌。
# 先中性化/归一化否定与条件短语，再按态度词判定；结果顺序固定，避免 set 迭代随
# 哈希种子变化导致审计输出不可复现（R27 自检发现）。
NEUTRALIZE = ("未必为凶", "未必为灾", "未必凶", "未必灾", "无破", "无伤", "无危", "无忧",
              "官刑不犯", "不犯", "不忌", "虚名虚利", "六乙鼠贵")
POSITIVE_MAP = (("无妨", "喜"), ("不妨", "喜"), ("少病", "喜"))
NEGATIVE_MAP = (("不喜", "忌"), ("不宜", "忌"), ("不可", "忌"), ("切忌", "忌"),
                ("忌见", "忌"), ("怕逢", "忌"), ("怕", "忌"), ("畏", "忌"), ("嫌", "忌"),
                ("憎", "忌"), ("恶", "忌"), ("损寿", "损"), ("富屋贫人", "贫"))
POS_WORDS = ("喜", "宜", "吉", "可", "贵", "福", "寿", "权", "利", "富", "成", "登科",
             "安然", "良", "称意", "金榜", "封", "尊")
NEG_WORDS = ("忌", "凶", "灾", "殃", "祸", "损", "破", "败", "贫", "贱", "夭", "死", "病",
             "疾", "伤", "忧", "难", "苦", "孤", "孤寒", "虚名虚利", "逐马", "刑", "剋", "克",
             "滞", "困", "厄", "薄", "非", "常人", "寒士", "费力", "羸弱", "灰心", "挫志",
             "漂流", "埋没", "倾", "不久", "气散")

def clean(s):
    return PUNCT.sub("", s).strip()

def split_sentences(text):
    return [s for s in SENT_SPLIT.split(text) if clean(s)]

def extract_obj(s):
    found = [o for o in OBJECT if o in s]
    return sorted(set(found), key=lambda x: (-len(x), x))[:4]

def normalize_attitude(s):
    t = s
    for w in NEUTRALIZE:
        t = t.replace(w, "")
    for a, b in POSITIVE_MAP:
        t = t.replace(a, b)
    for a, b in NEGATIVE_MAP:
        t = t.replace(a, b)
    return t

def attitude_of(s):
    t = normalize_attitude(s)
    pos = any(w in t for w in POS_WORDS)
    neg = any(w in t for w in NEG_WORDS)
    if pos and neg:
        return "待裁（并见）"
    if pos:
        return "喜候选"
    if neg:
        return "忌候选"
    return "中性（待辨）"

def run():
    text = codecs.open(base.ROOT / "data/corpus.json", encoding="utf8").read()
    data = json.loads(text)
    rows = []; stats = Counter(); chap_counter = Counter(); yh23_count = 0
    for ch in data["chapters"]:
        if ch["id"] != "YH-023":
            continue
        yh23_count = len(ch["paragraphs"])
        for p in ch["paragraphs"]:
            pid = p["id"]
            for si, raw in enumerate(split_sentences(p["text"])):
                s = clean(raw)
                if not s:
                    continue
                objs = extract_obj(s)
                att = attitude_of(s)
                if not objs:
                    continue
                alt = len(rows) + 1
                rows.append({"端点id": "XJ-%03d" % alt, "段落id": pid, "句号": si+1,
                             "建议标签": att, "客体": objs, "原句": s})
                stats[att] += 1
                chap_counter[att] += 1
    out = {"端点": rows, "统计": dict(sorted(stats.items())), "章节统计": dict(sorted(chap_counter.items())),
           "总段落": yh23_count, "候选端点数": len(rows),
           "限制": "纯文本结构抽取，未做语义裁决；同一断语拆分为多句可能重复；客体词表有限，未出现新客体的句子被丢弃；"
                   "“喜/忌”并存句标记待裁；R27 已修正否定式（不喜/不宜/未必为凶等）并固定排序；"
                   "随后需逐条端点验证器关联语义与命例（R28 映射），再合入主评价层。"}
    path = base.ROOT / "docs/xiji_endpoint_queue.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf8")
    print("R26_AUDIT_SAVED", path)
    print(json.dumps({"候选端点数": len(rows), "统计": dict(stats)}, ensure_ascii=False))

if __name__ == "__main__":
    run()
