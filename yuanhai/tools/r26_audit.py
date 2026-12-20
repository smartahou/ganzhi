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

def clean(s):
    return PUNCT.sub("", s).strip()

def split_sentences(text):
    return [s for s in SENT_SPLIT.split(text) if clean(s)]

def extract_obj(s):
    found = [o for o in OBJECT if o in s]
    return sorted(set(found), key=len, reverse=True)[:4]

def attitude_of(s):
    pos = ("喜" in s) or ("宜" in s) or ("吉" in s) or ("可" in s and "不可" not in s) or ("无妨" in s)
    neg = ("忌" in s) or ("不宜" in s) or ("凶" in s) or ("不可" in s) or ("妨" in s and "无妨" not in s)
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
    out = {"端点": rows, "统计": dict(stats), "章节统计": dict(chap_counter),
           "总段落": yh23_count, "候选端点数": len(rows),
           "限制": "纯文本结构抽取，未做语义裁决；同一断语拆分为多句可能重复；客体词表有限，未出现新客体的句子被丢弃；"
                   "“喜/忌”并存句标记待裁；随后需逐条端点验证器关联语义与命例，再合入主评价层。"}
    path = base.ROOT / "docs/xiji_endpoint_queue.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf8")
    print("R26_AUDIT_SAVED", path)
    print(json.dumps({"候选端点数": len(rows), "统计": dict(stats)}, ensure_ascii=False))

if __name__ == "__main__":
    run()
