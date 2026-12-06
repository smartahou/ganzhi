# -*- coding: utf-8 -*-
"""早期日书建除规则：秦除/楚除/放马滩/丛辰的结构复算（2026-12-06，批次 r4）

数据来源：
- 睡虎地秦简《日书》甲种《秦除》《除》转录：
  https://www.diancang.xyz/leishuwenji/shuihudiqinmuzhujian/32735.html
- 天水放马滩秦简甲种《日书》释文：
  https://w9.ihp.sinica.edu.tw/wenwu/posts/321
- 周波《秦汉简〈日书〉校读札记》（复用/孔家坡/睡虎地对比）：
  https://www.fdgwz.org.cn/Web/Show/1111
- 朱兴国《楚竹书〈周易·革〉“攺日”考释》（除日=害日）：
  http://www.jianbo.sdu.edu.cn/info/1011/1830.htm

核心：
1. 秦除/楚除/放马滩是否共用同一相位函数 f(月建,日支)=(日支-月建) mod 12；
2. 名称集合是否相同；不同名称是否只是循环平移；
3. 同一相位上，秦除、楚除（丛辰）的宜忌函数是否相同；
4. 秦/放马滩/孔家坡同名条目的异同。

注意：建除的输入是（月建, 日支），不是仅干支。不能由 12|60 推出“干支单独决定”。
"""
import json
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "zaoqi_shushu_rules_20261206.json")

MONTHS = ["正月", "二月", "三月", "四月", "五月", "六月",
          "七月", "八月", "九月", "十月", "十一月", "十二月"]
MONTH_BRANCH = ["寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥", "子", "丑"]
BRANCH = "子丑寅卯辰巳午未申酉戌亥"

# 秦除十二名（睡虎地；柀=破，挚=执，盈=满）
QIN_NAMES = ["建", "除", "盈", "平", "定", "执", "柀", "危", "成", "收", "开", "闭"]
QIN_YIJI = {
    "建": "良日也。可以为啬夫，可以祠，利早不利莫，可以入人，始冠、乘车。有为也，吉。",
    "除": "臣妾亡，不得；有病，不死；利市积、彻□□□除地、饮乐。攻盗，不可以执。",
    "盈": "可以筑闲牢，可以产，可以筑宫室、为啬夫。有疾，难起。",
    "平": "可以取妻，入人，起事。",
    "定": "可以藏，为官府室祠。",
    "执": "不可以行，以亡，必执而入公而止。",
    "柀": "毋可以有为也。",
    "危": "可以责执攻击。",
    "成": "可以谋事、起□、兴大事。",
    "收": "可以入人民、马牛、禾粟，入室取妻及它物。",
    "开": "亡者，不得。请谒，得。言盗，得。",
    "闭": "可以劈决池，入臣徒、马牛它牲。",
}

# 楚除十二名（睡虎地《除》十二辰表；按地支子→亥的顺序，赢/媚、柀/彼为异文）
CHU_BRANCH_ORDER = ["濡", "赢", "建", "陷", "柀", "平", "宁", "空", "坐", "盖", "成", "甬"]
CHU_NAMES = ["建", "陷", "柀", "平", "宁", "空", "坐", "盖", "成", "甬", "濡", "赢"]
CHU_VARIANTS = {"柀": ["彼"], "宁": ["定"], "赢": ["媚"]}
# 丛辰十二名（与楚除同相位；绝/击为异文）
CONGCHEN_NAMES = ["交", "害", "阴", "达", "外阳", "外害", "外阴", "绝", "夬光", "秀", "结", "阳"]
CONGCHEN_VARIANTS = {"绝": ["击"]}
CONGCHEN_YIJI = {
    "结": "作事，不成以祭，閵；生子无弟，有弟必死；以寄人，寄人必夺主室。",
    "阳": "百事顺成，邦郡得年，小夫四成，以祭，上下群神享之，乃盈志。",
    "交": "利以实事，凿井，吉；以祭门、行、行水，吉。",
    "害": "利以除凶疠，说（脱）不祥，祭门、行，吉；以祭，最（聚）众必乱者。",
    "阴": "利以家室，祭祀、嫁子、取妇、入材，大吉；以见君上，数达，无咎。",
    "达": "利以行师、出征、见人，以祭，上下皆吉；生子，男吉；女必出于邦。",
    "外阳": "利以建野外，可以田猎，以亡，不得，□门。",
    "外害": "不可以行作，之四方野外，必偶寇盗，见兵。",
    "外阴": "利以祭祀，作事、入材，皆吉；不可以之野外。",
    "绝": "□名曰击日，以生子，窭孤，□人，不得；利以说明组（盟诅），百不祥。",
    "夬光": "利以登高、饮食、猎四方野外，居有室，行有得；以生子，男女必美。",
    "秀": "利以起大事，大祭，吉；冠、制车、折衣常、服带，吉；生子，吉；弟凶。",
}

# 放马滩甲种建除十二名与宜忌（放1-21）
FANG_NAMES = ["建", "除", "盈", "平", "定", "执", "彼", "危", "成", "收", "开", "闭"]
FANG_YIJI = {
    "建": "建日良日矣，可为啬夫，可以祝祠，可以畜六生，不可入黔首。",
    "除": "除日逃亡不得，癉疾死，可以治啬夫，可以瘢言，君子除罪。",
    "盈": "盈日可筑间牢，可入生，利筑宫室，为小啬夫，有疾难疗。",
    "平": "平日可取妻、祝祠、赐客，可以入黔首，作事吉。",
    "定": "定日可以臧为府，可以祝祠。",
    "执": "执日不可行，行远必执而于公。",
    "彼": "彼日毋可以有为一作矣，虽利彼水。",
    "危": "危日可以责人及执人、系人、外政。",
    "成": "成日可以谋事，可起众，及作有为矣，皆吉。",
    "收": "收日可以民马牛畜生尽可，及人禾稼，可以居处。",
    "开": "开日逃亡不得，可以言谒，谒必得。",
    "闭": "闭日可以决池，入人奴妾。",
}

# 秦/放/孔同名条目异文（周波文）
VARIANTS = [
    {"phase": 3, "name_qin": "平", "qin": "可以取妻，入人，起事。",
     "fang": "可取妻、祝祠、赐客，可以入黔首，作事吉。",
     "kong": "可以娶妇、嫁女，可以入人，起事（据周波缀合改释）。",
     "note": "核心同（娶妻/入人/起事）；放马滩多祝祠、赐客；孔家坡多嫁女。"},
    {"phase": 11, "name_qin": "闭", "qin": "可以劈（脩？）决（陂）池，入臣徒、马牛它牲。",
     "fang": "可以波（陂）渴（堨），入人奴妾。",
     "kong": "可以入马牛、畜生、禾粟，居室，取妻，入奴婢，陂隄。",
     "note": "核心同（陂池/水利、入奴婢/牲畜）；睡虎地作脩陂池，放马滩作陂堨，孔家坡作陂隄；范围有差。"},
]

KEYWORDS = ["娶妻", "取妻", "嫁女", "祭祀", "祠", "行", "入人", "入臣徒", "入奴婢",
            "啬夫", "筑宫室", "筑室", "葬", "攻", "亡", "病", "疾", "狱", "讼",
            "货", "财", "田猎", "行师", "出征", "见人", "冠", "乘车", "开渠", "池"]


def phase(m, d):
    return (BRANCH.index(d) - BRANCH.index(m)) % 12


def build_month_table(names):
    rows = []
    for mi, m in enumerate(MONTH_BRANCH):
        row = []
        for d in BRANCH:
            row.append(names[phase(m, d)])
        rows.append({"month": MONTHS[mi], "month_branch": m, "row": row})
    return rows


def extract_sequence(line, vocab):
    """按出现顺序抽取 vocab 中的名；用于校验原文月表是否与规范序列一致。"""
    out = []
    i = 0
    while i < len(line):
        hit = None
        for name in sorted(vocab, key=len, reverse=True):
            if line.startswith(name, i):
                hit = name
                break
        if hit:
            out.append(hit)
            i += len(hit)
        else:
            i += 1
    return out


def keyword_set(text):
    return set(k for k in KEYWORDS if k in text)


def jaccard(a, b):
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


def main():
    qin_table = build_month_table(QIN_NAMES)
    chu_table = build_month_table(CHU_NAMES)
    cong_table = build_month_table(CONGCHEN_NAMES)
    fang_table = build_month_table(FANG_NAMES)
    # 原文月表逐行抽取名称序列，与规范序列比对；不是构造性自证。
    # 秦除原文 12 月表（diancang）与放马滩 放1-12 的逐月首句核对
    qin_source = [
        "正月建寅，除卯，盈辰，平巳，定午，执未，柀申，危酉，成戌，收亥，开子，闭丑。",
        "二月建卯，除辰，盈巳，平午，定未，执申，柀酉，危戌，成亥，收子，开丑，闭寅。",
        "三月建辰，除巳，盈午，平未，定申，执酉，柀戌，危亥，成子，收丑，开寅，闭卯。",
        "四月建巳，除午，盈未，平申，定酉，执戌，柀亥，危子，成丑，收寅，开卯，闭辰。",
        "五月建午，除未，盈申，平酉，定戌，执亥，柀子，危丑，成寅，收卯，开辰，闭巳。",
        "六月建未，除申，盈酉，平戌，定亥，执子，柀丑，危寅，成卯，收辰，开巳，闭午。",
        "七月建申，除酉，盈戌，平亥，定子，执丑，柀寅，危卯，成辰，收巳，开午，闭未。",
        "八月建酉，除戌，盈亥，平子，定丑，执寅，柀卯，危辰，成巳，收午，开未，闭申。",
        "九月建戌，除亥，盈子，平丑，定寅，执卯，柀辰，危巳，成午，收未，开申，闭酉。",
        "十月建亥，除子，盈丑，平寅，定卯，执辰，柀巳，危午，成未，收申，开酉，闭戌。",
        "十一月建子，除丑，盈寅，平卯，定辰，执巳，柀午，危未，成申，收酉，开戌，闭亥。",
        "十二月建丑，除寅，盈卯，平辰，定巳，执午，柀未，危申，成酉，收戌，开亥，闭子。",
    ]
    qin_seqs = [extract_sequence(line, set(QIN_NAMES)) for line in qin_source]
    qin_source_ok = all(seq == QIN_NAMES for seq in qin_seqs)
    fang_source = [
        "正月建寅除卯盈辰平巳定午执未彼申危酉成戌收亥开子闭丑",
        "二月建卯除辰盈已平午定未执申彼酉危戌成亥收子开丑闭寅",
        "三月建辰除已盈午平未定申执酉彼戌危亥成子收丑开寅闭卯",
        "四月建已除午盈未平申定酉执戌彼亥危子成丑收寅开卯闭辰",
        "五月建午除未盈申平酉定戌执亥彼子危丑成寅收卯开辰闭巳",
        "六月建未除申盈酉平戌定亥执子彼丑危寅成卯收辰开已闭午",
        "七月建申除酉盈戌平亥定子执丑彼寅危卯成辰收已开午闭未",
        "八月建酉除戌盈亥平子定丑执寅彼卯危辰成已收午开未闭申",
        "九月建戌除亥盈子平丑定寅执卯彼辰危已成午收未开申闭酉",
        "十月建亥除子盈丑平寅定卯执辰彼已危午成未收申开酉闭戌",
        "十一月建子除丑盈寅平卯定辰执已彼午危未成申收酉开戌闭亥",
        "十二月建丑除寅盈卯平辰定已执午彼未危申成酉收戌开亥闭子",
    ]
    fang_seqs = [extract_sequence(line, set(FANG_NAMES)) for line in fang_source]
    fang_source_ok = all(seq == FANG_NAMES for seq in fang_seqs)
    chu_source_ok = (CHU_BRANCH_ORDER[2:] + CHU_BRANCH_ORDER[:2]) == CHU_NAMES
    # 名称集合分析
    shared_qin_chu = sorted(set(QIN_NAMES) & set(CHU_NAMES))
    shared_qin_cong = sorted(set(QIN_NAMES) & set(CONGCHEN_NAMES))
    shared_chu_cong = sorted(set(CHU_NAMES) & set(CONGCHEN_NAMES))
    # 三套名称的相位对照
    crosswalk = []
    for k in range(12):
        crosswalk.append({"phase": k, "qin": QIN_NAMES[k], "chu": CHU_NAMES[k],
                          "congchen": CONGCHEN_NAMES[k],
                          "fang": FANG_NAMES[k]})
    # 丛辰/秦除宜忌关键词重叠（粗粒度）
    overlaps = []
    for k in range(12):
        qn = QIN_NAMES[k]
        cn = CONGCHEN_NAMES[k]
        qk = keyword_set(QIN_YIJI[qn])
        ck = keyword_set(CONGCHEN_YIJI[cn])
        overlaps.append({"phase": k, "qin": qn, "congchen": cn,
                         "jaccard": round(jaccard(qk, ck), 3),
                         "qin_kw": sorted(qk), "cong_kw": sorted(ck)})
    # 秦/放马滩/孔家坡同名条目
    variant_rows = []
    for v in VARIANTS:
        qn = v["name_qin"]
        variant_rows.append({**v,
                             "qin_kw": sorted(keyword_set(v["qin"])),
                             "fang_kw": sorted(keyword_set(v["fang"])),
                             "kong_kw": sorted(keyword_set(v["kong"])),
                             "jaccard_qin_fang": round(jaccard(keyword_set(v["qin"]), keyword_set(v["fang"])), 3)})
    out = {
        "meta": {
            "date": "2026-12-06", "batch": "20261206_r4",
            "scope": "秦除/楚除/放马滩/丛辰的相位、名称与宜忌结构；真实释文，不用假设周期。",
            "warning": "释文有异文/残字；柀/彼、盈/满、宁/定、赢/媚、绝/击等按通行读法，待原简复核。",
            "input_space": "建除的输入是（月建, 日支）；不是仅干支。12|60 不意味着干支单独决定建除。"
        },
        "sources": [
            {"id": "S1", "name": "睡虎地秦简《日书》甲种《秦除》《除》", "url": "https://www.diancang.xyz/leishuwenji/shuihudiqinmuzhujian/32735.html"},
            {"id": "S2", "name": "天水放马滩秦简甲种《日书》释文", "url": "https://w9.ihp.sinica.edu.tw/wenwu/posts/321"},
            {"id": "S3", "name": "周波《秦汉简〈日书〉校读札记》", "url": "https://www.fdgwz.org.cn/Web/Show/1111"},
            {"id": "S4", "name": "朱兴国《楚竹书〈周易·革〉“攺日”考释》", "url": "http://www.jianbo.sdu.edu.cn/info/1011/1830.htm"},
            {"id": "S5", "name": "《睡虎地秦简〈日书〉“楚除”的性质及其他》（影像 PDF，未 OCR）", "url": "https://www1.ihp.sinica.edu.tw/storage/w2_file/3149UTxdruk.pdf"}
        ],
        "phase_function": "f(月建 m, 日支 d) = (index(d) - index(m)) mod 12；k=0 为建，k=1 为除/陷/害，余顺行。",
        "verification": {
            "qin_source_sequence_ok": qin_source_ok,
            "chu_source_sequence_ok": chu_source_ok,
            "fang_source_sequence_ok": fang_source_ok,
            "qin_sequence": qin_seqs[0],
            "fang_sequence": fang_seqs[0],
            "note": "从原文 12 月表逐行抽取名称序列，与规范相位序列逐项比对；楚除用十二辰表子→亥顺序的循环移位核对。"
        },
        "tables": {
            "qin": qin_table,
            "chu": chu_table,
            "congchen": cong_table,
            "fang": fang_table
        },
        "names": {
            "qin": QIN_NAMES, "chu": CHU_NAMES, "congchen": CONGCHEN_NAMES, "fang": FANG_NAMES,
            "shared_qin_chu": shared_qin_chu,
            "shared_qin_congchen": shared_qin_cong,
            "shared_chu_congchen": shared_chu_cong,
            "n_shared_qin_chu": len(shared_qin_chu)
        },
        "crosswalk": crosswalk,
        "yiji": {"qin": QIN_YIJI, "congchen": CONGCHEN_YIJI, "fang": FANG_YIJI},
        "valuation_overlap": overlaps,
        "variants": variant_rows,
        "findings": [
            "秦除、楚除、放马滩共用同一相位函数 (日支−月建) mod 12；三套名称不是同一个集合。",
            "秦除与楚除共享 4 个名（建、平、柀、成）；其余 8 个不同。不是循环平移，而是不同的命名/判断系统。",
            "秦除 phase1=除，楚除 phase1=陷，丛辰 phase1=害；朱兴国文指出除日=害日，与本表相位一致。",
            "同一相位上，秦除与丛辰的宜忌函数部分重叠但不相同；例如 phase1 秦除重‘臣妾亡/市积/除地’，丛辰害日重‘除凶疠/祭门行’。",
            "放马滩与秦除同名条目核心相近，但范围/附加项不同（平日多祝祠赐客；闭日作陂堨/入人奴妾 vs 脩陂池/入臣徒）。",
            "建除依赖月建；即使 12|60，也不能说建除由干支单独决定。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("verify", out["verification"])
    print("shared qin/chu", shared_qin_chu, len(shared_qin_chu))
    print("shared qin/cong", shared_qin_cong)
    print("crosswalk")
    for r in crosswalk:
        print(r)
    print("overlap", [(o["phase"], o["qin"], o["congchen"], o["jaccard"]) for o in overlaps])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
