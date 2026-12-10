# -*- coding: utf-8 -*-
"""Build Yuanhai data module from the local Wikisource text."""
import json
import os
import re
from collections import Counter, OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "..", "research", "原典库", "渊海子平.txt")
OUT = os.path.join(ROOT, "data")
os.makedirs(OUT, exist_ok=True)

HEAD_RE = re.compile(
    r"^(基础|论天干地支暗藏总诀|又地支藏遁歌|《论五行生剋制化》各有所喜所害例|"
    r"渊海子平十神|伤官说|论食神|正官论|论七杀|【渊海子平】神煞|论金神|"
    r"六亲总篇|论小儿关煞|论妇人总诀|阴命赋|女命总断歌|女命富贵贫贱篇|"
    r"女命贵格|女命贱格|【渊海子平】赋论|子平举要歌|详解定真论|喜忌篇|"
    r"神趣八法|杂论口诀|群兴论|论命细法|心镜歌|妖祥赋|相心赋|玄机赋|"
    r"幽微赋|五行元理消息赋|造微论|人鑑论|爱憎赋|万金赋|"
    r"挈要捷驰玄妙诀|渊源集说|子平百章论科甲歌|身弱论|弃命从杀论|"
    r"五行生剋赋|珞琭子消息赋|论八字撮要法|格局生死引用|会要命书说)$"
)

# 术语种子：只做原典摘录与索引；现代释义/算法留待 Claude。
TERMS = [
    ("ganzhi", "干支", "基础", ["干支", "天干", "地支", "甲子"]),
    ("ten_gods", "十神", "十神", ["十神", "比肩", "劫财", "食神", "伤官", "正官", "七杀", "正财", "偏财", "印綬", "梟神"]),
    ("five_elements", "五行", "五行", ["五行", "生剋", "生克", "制化"]),
    ("hidden_stems", "地支藏干", "干支", ["藏", "遁", "暗藏"]),
    ("pattern", "格局", "格局", ["格局", "成格", "破格", "贵格", "贱格"]),
    ("yongshen", "用神/喜忌", "格局", ["用神", "喜忌", "所喜", "所害"]),
    ("relations", "刑冲会合", "关系", ["刑", "冲", "合", "害", "会"]),
    ("shensha", "神煞", "神煞", ["神煞", "煞", "金神", "关煞"]),
    ("luck", "大运流年", "运限", ["大运", "流年", "行运", "岁运"]),
    ("liuqin", "六亲", "六亲", ["六亲", "父母", "兄弟", "妻财", "子息"]),
    ("strength", "旺衰", "五行", ["旺", "衰", "身弱", "身强"]),
    ("female", "女命", "专题", ["女命", "妇人", "阴命"]),
    ("child", "小儿", "专题", ["小儿", "关煞"]),
    ("geju_life", "格局生死", "格局", ["格局生死", "生死"]),
]

CATEGORIES = [
    {"id": "base", "name": "基础", "desc": "干支、阴阳、五行与十神的基本关系。"},
    {"id": "ten_gods", "name": "十神", "desc": "以日干为中心的十类关系。"},
    {"id": "five_elements", "name": "五行", "desc": "生克制化与旺衰。"},
    {"id": "ganzhi", "name": "干支", "desc": "天干地支、藏干与月令。"},
    {"id": "pattern", "name": "格局", "desc": "格局成立、破败与救应。"},
    {"id": "relations", "name": "关系", "desc": "刑冲会合害等结构关系。"},
    {"id": "shensha", "name": "神煞", "desc": "原典所列神煞与关煞。"},
    {"id": "luck", "name": "运限", "desc": "大运、流年与岁运。"},
    {"id": "special", "name": "专题", "desc": "女命、小儿等专题篇章。"},
    {"id": "liuqin", "name": "六亲", "desc": "六亲定位与亲属关系。"},
]
CAT_BY_NAME = {c["name"]: c["id"] for c in CATEGORIES}


def clean_lines():
    raw = open(SRC, encoding="utf-8").read()
    raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    lines = []
    for ln in raw.splitlines():
        s = ln.strip()
        if not s:
            continue
        if s.startswith("[[") or s.startswith("{{"):
            continue
        lines.append(s)
    return lines


def build():
    lines = clean_lines()
    chapters = []
    cur = None
    for s in lines:
        if HEAD_RE.match(s):
            cur = {"id": f"YH-{len(chapters)+1:03d}", "order": len(chapters) + 1,
                   "title": s, "paragraphs": []}
            chapters.append(cur)
        else:
            if cur is None:
                cur = {"id": "YH-000", "order": 0, "title": "篇前", "paragraphs": []}
                chapters.append(cur)
            cur["paragraphs"].append({"id": f"{cur['id']}-P{len(cur['paragraphs'])+1:03d}",
                                      "text": s})
    # 术语索引
    term_index = OrderedDict()
    for tid, term, cat, aliases in TERMS:
        hits = []
        for ch in chapters:
            for p in ch["paragraphs"]:
                if any(a in p["text"] for a in aliases):
                    hits.append({"chapter": ch["id"], "paragraph": p["id"],
                                 "title": ch["title"]})
                    if len(hits) >= 12:
                        break
            if len(hits) >= 12:
                break
        term_index[tid] = {"id": tid, "term": term, "category": CAT_BY_NAME.get(cat, cat),
                           "aliases": aliases, "hits": hits}
    corpus = {
        "meta": {
            "title": "渊海子平",
            "subtitle": "《渊海子平》数字研究平台 · 原典层",
            "source": "zh.wikisource.org",
            "url": "https://zh.wikisource.org/wiki/%E6%B7%B5%E6%B5%B7%E5%AD%90%E5%B9%B3",
            "oldid": "2593607",
            "fetched": "2026-12-03",
            "license": "CC BY-SA 4.0 / PD-old",
            "note": "原典正文来自本地原典库；现代释义、算法与命例由 Claude 研究层接入。",
            "chapter_count": len(chapters),
            "paragraph_count": sum(len(c["paragraphs"]) for c in chapters),
        },
        "chapters": chapters,
        "terms": list(term_index.values()),
    }
    with open(os.path.join(OUT, "corpus.json"), "w", encoding="utf-8") as f:
        json.dump(corpus, f, ensure_ascii=False, indent=2)

    # 知识库种子
    entries = []
    for tid, term, cat, aliases in TERMS:
        refs = term_index[tid]["hits"][:3]
        excerpt = ""
        if refs:
            first = refs[0]
            ch = next(c for c in chapters if c["id"] == first["chapter"])
            p = next(p for p in ch["paragraphs"] if p["id"] == first["paragraph"])
            excerpt = p["text"][:220]
        entries.append({
            "id": tid, "term": term, "category": CAT_BY_NAME.get(cat, cat),
            "aliases": aliases,
            "status": "original_excerpt",
            "meaning": None,
            "meaning_status": "待Claude校订",
            "source_refs": refs,
            "excerpt": excerpt,
            "conditions": None,
            "algorithm": None,
            "relations": [],
            "exceptions": None,
            "examples": [],
            "provenance": "原典摘录；现代释义、成立条件、算法与争议待 Claude 研究层接入。",
        })
    # 结构化关系（仅概念依赖，不是命理判断）
    rel = {
        "ten_gods": ["five_elements", "ganzhi"],
        "five_elements": ["ganzhi", "strength"],
        "hidden_stems": ["ganzhi", "ten_gods"],
        "pattern": ["ten_gods", "yongshen", "relations"],
        "yongshen": ["pattern", "strength", "relations"],
        "relations": ["ganzhi"],
        "luck": ["ganzhi", "pattern"],
        "liuqin": ["ten_gods"],
        "strength": ["five_elements", "relations"],
        "female": ["pattern", "liuqin"],
        "child": ["relations", "shensha"],
        "geju_life": ["pattern", "yongshen"],
        "shensha": ["ganzhi", "relations"],
        "ganzhi": [],
    }
    for e in entries:
        e["relations"] = rel.get(e["id"], [])
    kb = {
        "meta": {
            "title": "《渊海子平》理论知识库",
            "version": "0.1-seed",
            "note": "原典摘录 + 概念依赖；释义/算法/争议/命例由 Claude 研究层补全。",
            "categories": CATEGORIES,
        },
        "entries": entries,
        "term_index": {e["term"]: e["id"] for e in entries},
    }
    with open(os.path.join(OUT, "knowledge.json"), "w", encoding="utf-8") as f:
        json.dump(kb, f, ensure_ascii=False, indent=2)

    # 算法清单（基线/待接入）
    algorithms = [
        {"id": "ALG-01", "name": "排四柱", "category": "历法", "status": "baseline",
         "depends_on": [], "trigger": "出生日期、时刻、地点", "output": "年柱/月柱/日柱/时柱",
         "source_refs": [], "note": "通用历法基线；待 Claude 按《渊海子平》口径校订。"},
        {"id": "ALG-02", "name": "定十神", "category": "十神", "status": "baseline",
         "depends_on": ["ALG-01"], "trigger": "日干与其余天干/藏干", "output": "十神标签",
         "source_refs": ["YH-001"], "note": "以日干为中心的十神映射；胜负/喜忌待研究层。"},
        {"id": "ALG-03", "name": "五行计数与旺衰", "category": "五行", "status": "partial",
         "depends_on": ["ALG-01"], "trigger": "四柱干支、月令", "output": "五行分布/旺衰候选",
         "source_refs": [], "note": "只做计数与月令提示，不输出吉凶。"},
        {"id": "ALG-04", "name": "地支藏干", "category": "干支", "status": "baseline",
         "depends_on": ["ALG-01"], "trigger": "四柱地支", "output": "藏干表",
         "source_refs": [], "note": "通用藏干表；原典歌诀待逐条校订。"},
        {"id": "ALG-05", "name": "刑冲会合害", "category": "关系", "status": "baseline",
         "depends_on": ["ALG-01"], "trigger": "四柱地支", "output": "关系边",
         "source_refs": [], "note": "结构关系；成立/有效/作用范围待研究层。"},
        {"id": "ALG-06", "name": "排大运", "category": "运限", "status": "partial",
         "depends_on": ["ALG-01"], "trigger": "年干阴阳、性别、月柱、节气", "output": "大运序列/起运",
         "source_refs": [], "note": "通用排法基线；起运口径待 Claude 校订。"},
        {"id": "ALG-07", "name": "流年", "category": "运限", "status": "baseline",
         "depends_on": ["ALG-01"], "trigger": "年份", "output": "流年干支",
         "source_refs": [], "note": "历法基线。"},
        {"id": "ALG-08", "name": "格局判定", "category": "格局", "status": "pending",
         "depends_on": ["ALG-02", "ALG-03", "ALG-05"], "trigger": "月令、透干、会合、救应", "output": "格局候选/成立/破败",
         "source_refs": ["YH-045"], "note": "等待 Claude 研究层算法接口。"},
        {"id": "ALG-09", "name": "用神/喜忌", "category": "格局", "status": "pending",
         "depends_on": ["ALG-08"], "trigger": "格局、旺衰、调候", "output": "用神候选/喜忌",
         "source_refs": ["YH-009"], "note": "等待 Claude 研究层算法接口。"},
        {"id": "ALG-10", "name": "神煞", "category": "神煞", "status": "pending",
         "depends_on": ["ALG-01"], "trigger": "干支、月令、年支", "output": "神煞命中",
         "source_refs": ["YH-006"], "note": "等待原典条目与算法化。"},
        {"id": "ALG-11", "name": "救应/破格", "category": "格局", "status": "pending",
         "depends_on": ["ALG-08", "ALG-09"], "trigger": "格局冲突、合冲、制化", "output": "救应/破格/条件不足",
         "source_refs": ["YH-045"], "note": "等待 Claude 研究层。"},
        {"id": "ALG-12", "name": "命例验证", "category": "研究", "status": "pending",
         "depends_on": ["ALG-08", "ALG-09", "ALG-10", "ALG-11"], "trigger": "原典命例", "output": "原断/程序/分歧",
         "source_refs": [], "note": "等待原典命例录入。"},
    ]
    with open(os.path.join(OUT, "algorithms.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": {"version": "0.1-seed", "note": "算法状态与依赖；研究层待接入。"},
                   "algorithms": algorithms}, f, ensure_ascii=False, indent=2)

    # 覆盖进度
    cov = []
    for ch in chapters:
        n = len(ch["paragraphs"])
        cov.append({"chapter": ch["id"], "title": ch["title"], "paragraphs": n,
                    "original": "done", "indexed": "done" if n else "pending",
                    "algorithmized": "partial" if ch["title"] in ("基础", "又地支藏遁歌") else "pending",
                    "examples": 0})
    coverage = {
        "meta": {"date": "2026-12-10", "note": "原典层已录；研究层进度以 Claude 知识库为准。"},
        "summary": {
            "chapters": len(chapters),
            "paragraphs": sum(len(c["paragraphs"]) for c in chapters),
            "original_done": len(chapters),
            "terms_indexed": len(TERMS),
            "algorithms_total": len(algorithms),
            "algorithms_baseline": sum(1 for a in algorithms if a["status"] == "baseline"),
            "algorithms_partial": sum(1 for a in algorithms if a["status"] == "partial"),
            "algorithms_pending": sum(1 for a in algorithms if a["status"] == "pending"),
            "examples": 0,
        },
        "chapters": cov,
        "issues": [
            "现代释义、成立条件、算法逻辑与争议解释待 Claude 研究层接入。",
            "原典命例尚未录入；命例实验室当前为空态。",
            "底本、异文与篇章分级待校订；当前仅保留 Wikisource 固定版本。",
            "大运起运、格局/用神/神煞判断尚未作为确认性算法输出。",
        ],
    }
    with open(os.path.join(OUT, "coverage.json"), "w", encoding="utf-8") as f:
        json.dump(coverage, f, ensure_ascii=False, indent=2)

    # 命例空态 + schema
    examples = {
        "meta": {"version": "0.1", "note": "等待 Claude 录入原典命例；不要用现代案例冒充原典命例。"},
        "schema": {
            "id": "YH-EX-001", "source_chapter": "YH-000", "source_text": "原文",
            "birth": {"date": "YYYY-MM-DD", "time": "HH:MM", "location": "地点", "sex": "male|female"},
            "original_judgment": "古人断语", "original_outcome": "所载结果",
            "program_judgment": "程序输出", "diff": "一致/分歧/无法解释",
            "notes": "研究备注"
        },
        "examples": []
    }
    with open(os.path.join(OUT, "examples.json"), "w", encoding="utf-8") as f:
        json.dump(examples, f, ensure_ascii=False, indent=2)

    # 引擎契约
    contract = {
        "version": "0.1",
        "engine": "yuanhai-claude",
        "input": {"date": "YYYY-MM-DD", "time": "HH:MM", "sex": "male|female",
                  "location": {"name": "", "lon": 0, "lat": 0}},
        "output": {
            "pillars": {"year": "", "month": "", "day": "", "hour": ""},
            "ten_gods": {}, "five_elements": {}, "hidden_stems": {},
            "luck": {"start_age": 0, "direction": "forward|backward", "cycles": []},
            "rules": [{"id": "", "name": "", "status": "determined|disputed|insufficient|not_triggered",
                       "inputs": [], "result": "", "source_refs": [], "explanation": ""}],
            "judgments": [{"id": "", "label": "", "confidence": "", "basis": [], "source_refs": []}]
        },
        "status": "waiting-for-claude",
        "note": "前端只消费该契约；未接入时使用历法基线与 pending 状态，不编造传统判断。"
    }
    with open(os.path.join(OUT, "engine_contract.json"), "w", encoding="utf-8") as f:
        json.dump(contract, f, ensure_ascii=False, indent=2)

    print("chapters", len(chapters), "paragraphs", corpus["meta"]["paragraph_count"])
    print("terms", len(TERMS), "algorithms", len(algorithms))
    print("wrote", OUT)


if __name__ == "__main__":
    build()
