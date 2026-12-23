# -*- coding: utf-8 -*-
"""R23: 全语料逐段审计台账。

为每段固定底本段落分配可审计的处置标签：
- 已建模：段落 id 在锚点注册表（现有审计文档/末端端点中被引用）
- 排盘用例、月令用事及藏干应用须逐项核验
- 藏干层核对十二支藏干成员与字序
- 神煞层：明示天乙贵人/驿马/桃花/华盖等，尚未建模
- 诗诀/赋歌层：韵文断语，语义待逐句解析后才能建模
- 喜忌端点层：喜忌篇中可拆成端点（手工待拆）
- 定义层只核对具体十神对应名目
- 女命/小儿/关煞/孤寡等：专题语义层（待专用审计）
- 待审：逐段语义化的待办队列

输出 yuanhai/docs/corpus_audit_ledger.json：全段落处置 + 章节汇总 + 待审样本。
"""
import json, re, os
from collections import Counter, defaultdict
from pathlib import Path
from yuanhai.engine import canggan, shishen
from yuanhai.tools import r13b_audit as base

ROOT = base.ROOT
CORPUS = ROOT / "data" / "corpus.json"
OUT = ROOT / "docs" / "corpus_audit_ledger.json"

# 神煞关键词（用于识别神煞层段落）
SHENSHA = {
    "天乙贵人", "驿马", "桃花", "华盖", "将星", "金舆", "文昌", "孤辰", "寡宿",
    "空亡", "劫煞", "灾煞", "亡神", "阴差阳错", "十恶大败", "吊客", "白虎",
    "天德", "月德", "天乙", "化解", "咸池",
}
SHENSHA_CH = "天乙贵人驿马桃花华盖将星金舆文昌孤辰寡宿空亡劫煞灾煞亡神阴差阳错十恶大败吊客白虎天德月德化解咸池"

# 韵文标识
POEM_MARKS = ("《诗诀》", "诗诀", "歌曰", "赋曰", "诀曰", "口诀", "歌诀")

SHENSHA_EXACT = re.compile("|".join(sorted(SHENSHA, key=len, reverse=True)))

def load_anchors():
    """扫描 repo 内所有已引用的断语锚点 id（YH-xxx-Pyyy / L###）。"""
    anchors = set()
    for dirpath, dirnames, filenames in os.walk(ROOT):
        # 跳过缓存与数据
        parts = set(dirpath.split(os.sep))
        if any(x in parts for x in ("__pycache__", ".git", "data")):
            continue
        for fn in filenames:
            if not fn.endswith((".py", ".md", ".json")):
                continue
            if fn in ("corpus_audit_ledger.json", "xiji_endpoint_queue.json",
                      "r28_audit.py", "xiji_rule_map.json", "r28_results.json",
                      "r29_audit.py", "shishen_rule_map.json", "r29_results.json",
                      "r30_audit.py", "geju_rule_map.json", "r30_results.json",
                      "r31_audit.py", "nvming_rule_map.json", "r31_results.json",
                      "r32_audit.py", "liuqin_rule_map.json", "r32_results.json",
                      "r33_audit.py", "kejia_rule_map.json", "r33_results.json",
                      "r34_audit.py", "zalun_rule_map.json", "r34_results.json",
                      "r35_audit.py", "qunxing_rule_map.json", "r35_results.json",
                      "r36_audit.py", "aizeng_rule_map.json", "r36_results.json",
                      "r37_audit.py", "yaoxiang_rule_map.json", "r37_results.json",
                      "r38_audit.py", "xuanji_rule_map.json", "r38_results.json",
                      "r39_audit.py", "qieyao_rule_map.json", "r39_results.json",
                      "r40_audit.py", "luolu_rule_map.json", "r40_results.json",
                      "r41_audit.py", "renjian_rule_map.json", "r41_results.json",
                      "r42_audit.py", "ximing_rule_map.json", "r42_results.json",
                      "r44_results.json"):
                continue  # 避免台账/派生队列/映射表被自扫描为已建模锚点
            p = os.path.join(dirpath, fn)
            try:
                txt = Path(p).read_text(encoding="utf8")
            except Exception:
                continue
            for m in re.finditer(r"YH-\d{3}-P\d{3}", txt):
                anchors.add(m.group(0))
    # L### locators (不作为段落 id，不纳入段落注册表；单独统计)
    ls = set()
    for dirpath, dirnames, filenames in os.walk(ROOT):
        parts = set(dirpath.split(os.sep))
        if any(x in parts for x in ("__pycache__", ".git", "data")):
            continue
        for fn in filenames:
            if not fn.endswith((".py", ".md", ".json")):
                continue
            p = os.path.join(dirpath, fn)
            try:
                txt = Path(p).read_text(encoding="utf8")
            except Exception:
                continue
            for m in re.finditer(r"\bL\d{3,4}\b", txt):
                ls.add(m.group(0))
    return anchors, ls

# 章节级处置（按章义与体裁分层）
CHAP_BUCKETS = {
    "YH-011": ("专题层（金神/纳音，待建模）", "金神格基于纳音，纳音层未建"),
    "YH-012": ("六亲层（R32 已映射）", "六亲总篇，R32 已逐条映射"),
    "YH-021": ("赋歌层（语义待逐句解析）", "举要歌韵文"),
    "YH-022": ("论说层（定真论，待拆分）", "论说性文字；异本定真论曾作 G 系旁证（A L456/458）"),
    "YH-024": ("格论层（R30 已映射）", "神趣八法，R30 已逐条映射（见 docs/geju_rule_map.json）"),
    "YH-025": ("杂论口诀层（R34 已映射）", "杂论口诀，R34 已逐条映射"),
    "YH-026": ("群兴论层（R35 已映射）", "群兴论（含宝法第一/第二、寸金搜髓论），R35 已逐条映射"),
    "YH-027": ("论命细法层（R42 已映射）", "论命细法，R42 已逐条映射"),
    "YH-028": ("赋歌层（心镜歌，语义待逐句解析）", "韵文"),
    "YH-029": ("妖祥赋层（R37 已映射）", "妖祥赋/络绎赋，R37 已逐条映射"),
    "YH-030": ("赋歌层（相心赋，语义待逐句解析）", "韵文；性情类"),
    "YH-031": ("玄机赋层（R38 已映射）", "玄机赋，R38 已逐条映射"),
    "YH-032": ("赋歌层（幽微赋，语义待逐句解析）", "韵文"),
    "YH-033": ("赋歌层（五行元理消息赋，语义待逐句解析）", "长赋；含病药/断语大集，最大单一未解析块"),
    "YH-034": ("论说层（造微论，待拆分）", "论说性文字"),
    "YH-035": ("人鑑论层（R41 已映射）", "人鑑论，R41 已逐条映射"),
    "YH-036": ("爱憎赋层（R36 已映射）", "爱憎赋，R36 已逐条映射"),
    "YH-037": ("赋歌层（万金赋，语义待逐句解析）", "韵文"),
    "YH-038": ("挈要捷驰玄妙诀层（R39 已映射）", "挈要捷驰玄妙诀，R39 已逐条映射"),
    "YH-039": ("论说层（渊源集说，待拆分）", "论说性文字"),
    "YH-040": ("科甲歌层（R33 已映射）", "科甲歌，R33 已逐条映射"),
    "YH-041": ("格论层（R30 已映射）", "身弱论，R30 已逐条映射"),
    "YH-042": ("格论层（R30 已映射）", "弃命从杀论，R30 已逐条映射"),
    "YH-043": ("赋歌层（五行生剋赋，语义待逐句解析）", "韵文"),
    "YH-044": ("珞琭子消息赋层（R40 已映射）", "珞琭子消息赋，R40 已逐条映射"),
    "YH-045": ("论说层（八字撮要法，待拆分）", "撮要条文"),
    "YH-046": ("格论层（R30 已映射）", "格局生死引用，R30 已逐条映射"),
    "YH-047": ("文献层（会要命书说）", "书目文献考，非断语"),
}
TEN_GOD_CHAPS = ("YH-006", "YH-007", "YH-008", "YH-009")


def _ten_god_verified(ch, pid):
    """按本章最近的日干示例核对名称，不为同段六亲或断语背书。"""
    dm = None
    for p in ch["paragraphs"]:
        text = p["text"]
        intro = re.match(r"以(.)为例", text)
        if intro:
            dm = intro[1]
        if p["id"] == pid:
            match = re.search(r"见(.)：为(.+)", text)
            if not dm or not match:
                return False
            role = shishen.ten_god(dm, match[1])["name"]
            return role in match[2] or (role == "正印" and "印綬" in match[2])
    return False


def _hidden_verified(text):
    parts = [s for s in re.split("[，；。]", text) if s]
    return ("".join(s[0] for s in parts) == canggan.ZHI and
            all(re.findall("[甲乙丙丁戊己庚辛壬癸]", s[1:]) == canggan.HIDDEN[s[0]]["text_order"]
                for s in parts))


def classify(ch, p):
    pid = p["id"]
    text = p["text"]
    chap_id = ch["id"]

    # 1. 已建模（锚点注册表命中）
    if pid in ANCHORS:
        return "已建模（规则锚点已引用）", "该段落作为已有研究批次的原典锚点被引用"

    # R44 只有能直接核对的基础映射才列为内置。篇名和单个关键词不能代替判读。
    if "如【" in text:
        return "命例层（待核原断）", "能排四柱不能证明能复推原断"
    if chap_id == "YH-004":
        return "生剋制化与岁运（待逐段核验）", "含制化、太岁、排运等不同内容，需逐段核实"
    if chap_id == "YH-005":
        return "伤官论（待逐段核验）", "十神名称可计算，伤官条件与例外需分别验证"
    if chap_id == "YH-002":
        return "月令用事（待逐段核验）", "节后用事日数与藏干成员表分开核验"
    if chap_id == "YH-003" and _hidden_verified(text):
        return "藏干层（引擎已内置）", "已逐支核对藏干字面及原文顺序，气位仍为推导"
    if chap_id == "YH-001":
        if _ten_god_verified(ch, pid):
            return "定义层（引擎已内置）", "十神名称与引擎一致，仅覆盖名目，六亲和其他断语另审"
        return "基础概念（待逐段核验）", "未通过十神名目核验或非十神对照"
    if "暗藏" in text:
        return "藏干应用（待逐段核验）", "含暗藏的条件断语需单独验证"

    # 4. 神煞格层（YH-010 阳刃/日刃/魁罡/日贵/日德，R25 已建模）
    if chap_id == "YH-010":
        return "神煞格层（阳刃/日刃/魁罡/日贵/日德，R25 已建模）", "YH-010 神煞章条文，experimental_r25 已建模并留 P030 端点"

    # 4b. 六亲层（YH-012 六亲总篇，R32 已逐条映射；先于神煞关键词命中）
    if chap_id == "YH-012":
        return "六亲层（R32 已映射）", "六亲总篇条文，R32 已逐条分类映射（见 docs/liuqin_rule_map.json）"

    # 4c. 科甲歌层（YH-040 子平百章论科甲歌 / 四言独步，R33 已逐条映射；先于神煞关键词命中）
    if chap_id == "YH-040":
        return "科甲歌层（R33 已映射）", "科甲歌条文，R33 已逐条分类映射（见 docs/kejia_rule_map.json）"

    # 4d. 杂论口诀层（YH-025 论说层，R34 已逐条映射；先于神煞关键词命中）
    if chap_id == "YH-025":
        return "杂论口诀层（R34 已映射）", "杂论口诀条文，R34 已逐条分类映射（见 docs/zalun_rule_map.json）"

    # 4e. 群兴论层（YH-026 论说层，R35 已逐条映射；先于神煞关键词命中）
    if chap_id == "YH-026":
        return "群兴论层（R35 已映射）", "群兴论（含宝法、寸金搜髓论）条文，R35 已逐条分类映射（见 docs/qunxing_rule_map.json）"

    # 4f. 爱憎赋层（YH-036 赋歌层，R36 已逐条映射；先于神煞关键词命中）
    if chap_id == "YH-036":
        return "爱憎赋层（R36 已映射）", "爱憎赋条文，R36 已逐条分类映射（见 docs/aizeng_rule_map.json）"

    # 4g. 妖祥赋层（YH-029 赋歌层，R37 已逐条映射；先于神煞关键词命中）
    if chap_id == "YH-029":
        return "妖祥赋层（R37 已映射）", "妖祥赋/络绎赋条文，R37 已逐条分类映射（见 docs/yaoxiang_rule_map.json）"

    # 4h. 玄机赋层（YH-031 赋歌层，R38 已逐条映射；先于神煞关键词命中）
    if chap_id == "YH-031":
        return "玄机赋层（R38 已映射）", "玄机赋条文，R38 已逐条分类映射（见 docs/xuanji_rule_map.json）"

    # 4i. 挈要捷驰玄妙诀层（YH-038 赋歌层，R39 已逐条映射；先于神煞关键词命中）
    if chap_id == "YH-038":
        return "挈要捷驰玄妙诀层（R39 已映射）", "挈要捷驰玄妙诀条文，R39 已逐条分类映射（见 docs/qieyao_rule_map.json）"

    # 4j. 珞琭子消息赋层（YH-044 赋歌层，R40 已逐条映射；先于神煞关键词命中）
    if chap_id == "YH-044":
        return "珞琭子消息赋层（R40 已映射）", "珞琭子消息赋条文，R40 已逐条分类映射（见 docs/luolu_rule_map.json）"

    # 4k. 人鑑论层（YH-035 论说层，R41 已逐条映射；先于神煞关键词命中）
    if chap_id == "YH-035":
        return "人鑑论层（R41 已映射）", "人鑑论条文，R41 已逐条分类映射（见 docs/renjian_rule_map.json）"

    # 4l. 论命细法层（YH-027 论说层，R42 已逐条映射；先于神煞关键词命中）
    if chap_id == "YH-027":
        return "论命细法层（R42 已映射）", "论命细法条文，R42 已逐条分类映射（见 docs/ximing_rule_map.json）"

    # 5. 神煞层（SHENSHA 关键词命中）
    if SHENSHA_EXACT.search(text):
        return "神煞层（待建模）", "段落出现神煞关键词，当前框架未建模神煞，仅作原文记录"

    # 5. 诗诀/赋歌层（韵文断语）
    if any(mk in text for mk in POEM_MARKS):
        return "诗诀/赋歌层（语义待逐句解析）", "韵文断语，需先完成逐句语义化才能转化为可检验端点"

    # 6. 喜忌端点层（YH-023 喜忌篇，R26 已拆句 / R28 已逐条映射）
    if chap_id == "YH-023":
        return "喜忌端点层（R26 拆句 / R28 映射）", "喜忌篇章节，R26 已拆为 99 句候选，R28 已逐条分类映射（见 docs/xiji_rule_map.json）"

    # 8. 女命/小儿/关煞专题语义层
    if chap_id in ("YH-013", "YH-014", "YH-015", "YH-016", "YH-017", "YH-018", "YH-019"):
        return "专题语义层（R31 已映射）", "女命/小儿/关煞条文，R31 已逐条分类映射（见 docs/nvming_rule_map.json）"

    # 8b. 十神论层（六/七/八/九章未锚段落，R29 已逐条映射）
    if chap_id in TEN_GOD_CHAPS:
        return "十神论层（R29 已映射）", "十神论章节剩余条文，R29 已逐条分类映射（见 docs/shishen_rule_map.json）"

    # 8c. 章节级分层（赋歌/论说/格论/专题/文献）
    if chap_id in CHAP_BUCKETS:
        return CHAP_BUCKETS[chap_id]

    # 9. 其他待审
    return "待审（逐段语义化）", "未匹配任何已知层级，待人工逐段语义化后归入上层之一"

def run():
    global ANCHORS
    corpus = json.loads(CORPUS.read_text(encoding="utf8"))
    ANCHORS, LS = load_anchors()
    ledger = {"段落": [], "章节": [], "统计": Counter(), "未命中锚点样本": []}
    chap_counter = defaultdict(Counter)
    for ch in corpus["chapters"]:
        for p in ch["paragraphs"]:
            tag, reason = classify(ch, p)
            ledger["段落"].append({
                "段落id": p["id"], "章节": ch["id"], "章节标题": ch["title"],
                "文本长度": len(p["text"]), "处置": tag, "理由": reason,
                "文本": p["text"][:200],
            })
            chap_counter[ch["id"]][tag] += 1
            ledger["统计"][tag] += 1
        ledger["章节"].append({
            "章节": ch["id"], "标题": ch["title"],
            "段落数": len(ch["paragraphs"]),
            "处置分布": dict(chap_counter[ch["id"]]),
        })
    # 待审样本（前 20）
    pending = [s for s in ledger["段落"] if s["处置"] == "待审（逐段语义化）"]
    ledger["待审样本"] = pending[:20]
    # 统计转 plain dict
    stats = dict(ledger["统计"])
    ledger["统计"] = stats
    total = corpus and sum(len(c["paragraphs"]) for c in corpus["chapters"]) or 1
    ledger["覆盖率"] = {
        "口径": "已建模段落数沿用历史字段，仅统计出现引用的段落。基础内置只核对十神名称和藏干成员。二者不能推算整书完成率。",
        "引用段落数": stats.get("已建模（规则锚点已引用）", 0),
        "基础映射核对段数（排除已引用）": sum(v for k, v in stats.items() if "引擎已内置" in k),
        "总段落数": total,
        "已处置段落数": total - stats.get("待审（逐段语义化）", 0),
        "已建模段落数": stats.get("已建模（规则锚点已引用）", 0),
        "待审占比": round(100 * stats.get("待审（逐段语义化）", 0) / total, 2),
        "已引用断语锚点数": len(ANCHORS),
        "已引用 L 标签数": len(LS),
    }
    OUT.write_text(json.dumps(ledger, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf8")
    print("R23_AUDIT_SAVED", OUT)
    print(json.dumps(ledger["覆盖率"], ensure_ascii=False, indent=1))

if __name__ == "__main__":
    run()
