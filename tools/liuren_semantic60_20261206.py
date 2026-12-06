# -*- coding: utf-8 -*-
"""六壬事项级人工语义层（60 条）与消融实验 · 2026-12-06（批次 r3）

来源：research/liuren_duanan_audit60_20261216.json（30 deep + 30 light）。
本文件是单编码者（DeepSeek）的第一版人工语义层；不是盲测，不是独立样本。
标签以“作者对所问事项的主判断”为准，不以整篇吉凶词频或首句关键词为准。
混合 = 同一事项同时含吉/凶或分阶段/分对象；neutral = 天时等无吉凶；unknown = 缺判断。

输出：
  research/liuren_semantic60_20261206.json
  research/liuren_semantic60_ablation_20261206.json
"""
import json
import os
import re
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIT = os.path.join(ROOT, "research", "liuren_duanan_audit60_20261216.json")
OUT = os.path.join(ROOT, "research", "liuren_semantic60_20261206.json")
ABL = os.path.join(ROOT, "research", "liuren_semantic60_ablation_20261206.json")

# cid, matter_group, object_type, author_label, class_spirit, target_kong, rescue, multi_object, note
ROWS = [
 ("LR-001","天时","weather","neutral","其他",0,0,0,"铸印课断次日风雪；天时无吉凶。"),
 ("LR-002","天时","weather","neutral","其他",0,0,0,"润下水局断冬大雪；天时无吉凶。"),
 ("LR-004","宅墓","house","mixed","宅",0,0,0,"利宅不利人；家计因充役/娶妇破。"),
 ("LR-005","宅墓","house","neg","宅",1,0,0,"太岁入宅克宅，家破屋拆成墓地；申空定还俗僧对象。"),
 ("LR-006","宅墓","spouse","mixed","妻",1,0,0,"妻本兄妻，九年/八年相守；条件性，无明确应验。"),
 ("LR-008","宅墓","house","neg","子",0,0,0,"子息乘青龙，一生被子息作吵，家计磨灭。"),
 ("LR-010","宅墓","house","mixed","宅",1,1,0,"支上空亡宅不可得；中传长生+巳店/太阴妇人定买店业。"),
 ("LR-012","宅墓","house","mixed","宅",0,0,1,"一课多事分项应验；编者附二人异论。"),
 ("LR-013","宅墓","house","unknown","宅",0,0,0,"原文自认十六年为及门增入，非邵公意；方法案例。"),
 ("LR-014","宅墓","house","mixed","宅",0,1,0,"凶课因迁居而解；行为介入，不可记作课内救应。"),
 ("LR-044","前程","career","pos","官",0,0,0,"六仪三奇+阴德，断高甲；应验为编者所载。"),
 ("LR-045","前程","career","mixed","官",0,0,1,"一课分断父子两人；亥四申七凑数。"),
 ("LR-047","前程","career","mixed","官",0,0,0,"涉三渊；三授两丁服、妻产亡、死外州；阶段时间线。"),
 ("LR-048","前程","career","mixed","官",0,0,0,"申妻乘六合入棺、亥月将贵、天马天门；跨数十年。"),
 ("LR-049","前程","career","mixed","官",0,0,0,"斫轮虚名、店屋水碓；名/利分离。"),
 ("LR-052","前程","exam","pos","官",0,0,0,"出户课助试；幕贵向日贵、文星学堂。"),
 ("LR-053","前程","career","mixed","官",0,0,0,"满局贵人反多谋；宠妾贱妻/不孝母为条件性劝诫。"),
 ("LR-104","终身","life","neg","宅",0,1,0,"宅旧墓伏尸，八年死五人；掘墓行为介入。"),
 ("LR-106","终身","life","neg","宅",0,0,0,"外服入分、门户分破。"),
 ("LR-113","终身","life","mixed","日干",0,1,0,"六阴备、贪色吐血；改向戒色可延，条件性救应。"),
 ("LR-152","访谒","visit","neg","其他",1,0,0,"子发用三合但辰课不足、庚空不能生；断造墨未毕不出见。"),
 ("LR-154","访谒","visit","mixed","其他",0,0,1,"一课多事：见/不见、宴/不宴，结果分层。"),
 ("LR-158","行人","travel","mixed","财",0,0,0,"亥贵绝克主来，行年申生亥故未归；申辰三合定应期。"),
 ("LR-160","文书","document","pos","父",0,0,0,"月建前一辰定七月；勾陈岁马作鬼、申传送道路。"),
 ("LR-165","病症","health","neg","官",0,0,0,"四午为病符天鬼白虎；37/39/40 分层应期。"),
 ("LR-167","病症","health","pos","父",0,1,0,"父病：寅父母爻白虎、寅长生故不死；移坟后病退。"),
 ("LR-170","病症","health","neg","官",0,0,0,"日投入四课归日、支上未妻、寅加妻爻天后；私情/失物成病。"),
 ("LR-172","病症","health","pos","子",0,0,0,"妻病：丁火胎子、水局为鬼胎；五十怀孕，以受气于秋坚持。"),
 ("LR-205","官讼","lawsuit","mixed","官",0,0,0,"贵人失位、寅加鬼乡、末太阴丑墓；断换衙门/葬老阴人。"),
 ("LR-207","官讼","lawsuit","mixed","官",0,0,0,"顾祖有讼根、午发用天网；配一千八百里为事后数理。"),
 ("LR-003","天时","weather","unknown","其他",0,0,0,"断语遗失，无法评分。"),
 ("LR-007","宅墓","house","unknown","宅",0,0,0,"传用取法争议；方法论案例。"),
 ("LR-009","宅墓","house","neg","宅",0,0,0,"身宅居墓、婢妾相争；婢再归与辰合。"),
 ("LR-011","宅墓","house","neg","宅",0,0,0,"六阴相继、婢死厕、枯树自缢、二子疝气；四年/六年败尽。"),
 ("LR-015","宅墓","house","mixed","宅",0,0,0,"六甲极日六阴，物极必变；六分共居、来年阴人死。"),
 ("LR-016","宅墓","house","neg","财",0,0,0,"三传皆财为家贼；新旧二妾、脏毒、沟渠淤塞。"),
 ("LR-017","宅墓","house","mixed","宅",0,1,0,"日往加辰人广宅狭；移出各自活计，十三年后兴讼；条件性建议。"),
 ("LR-018","宅墓","house","neg","宅",0,0,1,"干支六害，牛马自伤/妇人失明/淫婢/老妇血疾/山地争；一课五断。"),
 ("LR-019","宅墓","house","mixed","宅",0,1,0,"利宅不利人，闭口卦；进人口/胎、移动缸瓮、田水患、道士解和。"),
 ("LR-040","坟地","tomb","neg","父",0,0,0,"艮山坎穴、左无山右两重白虎；子孙贪淫酒败。"),
 ("LR-041","坟地","tomb","pos","父",1,0,0,"前后空穴、山侧阴人坟；辰空发用、戌天空虚坟；葬后中举。"),
 ("LR-042","宅墓","house","neg","宅",1,0,0,"日上空亡克日勾陈，旧事牵己；宅上午蛇羊刃争产，乙卯拆屋四散。"),
 ("LR-043","宅墓","house","neg","子",0,0,0,"本命墓身天网自裹，克子退子、再娶；末财，未年萌芽。"),
 ("LR-046","前程","career","mixed","官",0,0,0,"同课异断（月将不同）；先失后得、妻财助家、功名不可得。"),
 ("LR-050","前程","career","unknown","官",0,0,0,"本命酉，断语缺失/未录。"),
 ("LR-051","前程","career","mixed","官",0,0,0,"干支天罗羊刃，来年父丧、十五年监司、二十三年寿阻。"),
 ("LR-054","前程","career","mixed","官",0,0,0,"登三天但不过关；白虎入宅父母棺白蚁；条件性升迁。"),
 ("LR-055","前程","exam","pos","官",0,1,0,"无金无武有文，改岳庙读书；己酉中举庚戌登科二甲二十一名。"),
 ("LR-057","前程","career","mixed","官",0,0,0,"伏吟戴禄兼职，升转未；因宠妾不廉、解任；伏吟未发待替。"),
 ("LR-059","前程","career","mixed","官",0,0,0,"庚戌及第、子五甲、本人三甲；六月潭州司户七月病死。"),
 ("LR-100","前程","career","mixed","官",0,0,0,"同课异断；三苦、九年心病/四年争产/五年死。"),
 ("LR-101","前程","career","neg","官",0,0,0,"德绝禄丧、妇人主家、病符临身；中风瘫痪、甲子大水宅成溪沟。"),
 ("LR-103","前程","career","neg","官",1,0,0,"官星空、长生学堂空、末丑刑戌天空；晚年孤独无妻子。"),
 ("LR-105","终身","life","neg","日干",0,0,0,"极阴课，享父福、因酒色痨病、四十六岁亡。"),
 ("LR-107","终身","life","pos","日干",0,0,0,"登三天至高至危反富贵；中财末长生，子先死孙送终，寿七十七。"),
 ("LR-108","平生","career","mixed","父",0,0,0,"随身库只利书会；父母在鬼乡作虎，终身书会。"),
 ("LR-109","平生","life","mixed","妻",0,0,0,"堂上丑加寅艮山、水泻西北、怪石；妻财起家、六/七年丧妻、十三年卒。"),
 ("LR-110","平生","life","neg","官",0,0,0,"亥生日官星、羊刃雀入宅、初虎鬼；与弟不足告子，第四年配英州死。"),
 ("LR-111","身位","career","neg","官",0,0,0,"日上破碎鬼克身、干支罗网；受贿被劾、庚戌终；道德/官位混合。"),
 ("LR-213","官讼","lawsuit","mixed","官",0,1,0,"凶课今次免难、六年后恶死；恩赦救应，六年后再犯；阶段性结果。"),
]

COURSES = ["元首","重审","比用","涉害","遥克","昴星","别责","八专","伏吟","返吟",
           "润下","曲直","炎上","稼穑","从革","铸印","乘轩","知一","励德","六仪",
           "三奇","斩关","孤辰","寡宿","天网","元胎","不备","斫轮","赘婿","出户",
           "登三天","涉三渊","顾祖","闭口","周遍","华盖","弹射","三交","高盖","四绝",
           "芜淫","佚女","时遁","炎上","六阴","极阴","三阳","向三阳"]


def parse_course(header):
    for c in COURSES:
        if c in header:
            return c
    return "unknown"


def load_audit():
    d = json.load(open(AUDIT, encoding="utf-8"))
    return {r["cid"]: r for r in d["rows"]}


def build():
    audit = load_audit()
    items = []
    for i, (cid, matter, obj, label, spirit, kong, rescue, multi, note) in enumerate(ROWS):
        r = audit.get(cid, {})
        header = r.get("header", "")
        items.append({
            "item_id": "SEM-%03d" % (i + 1),
            "cid": cid,
            "review_level": r.get("review_level"),
            "section": r.get("section"),
            "matter_group": matter,
            "object_type": obj,
            "author_label": label,
            "class_spirit": spirit,
            "target_kong": int(kong),
            "rescue": int(rescue),
            "multi_object": int(multi),
            "course_type": parse_course(header),
            "header": header,
            "note": note,
            "source": "liuren_duanan_audit60_20261216.json",
        })
    return items


def mode(xs, default="mixed"):
    if not xs:
        return default
    return Counter(xs).most_common(1)[0][0]


def loo_predict(items, predictor, labels):
    """predictor(train_items, test_item) -> label"""
    preds = []
    for i, it in enumerate(items):
        train = [x for j, x in enumerate(items) if j != i]
        preds.append(predictor(train, it))
    return preds


def evaluate(items, preds, labels):
    ok = [(p, it["author_label"]) for p, it in zip(preds, items) if it["author_label"] in labels]
    if not ok:
        return {"n": 0}
    acc = sum(1 for p, y in ok if p == y) / len(ok)
    per = {}
    for lab in labels:
        tp = sum(1 for p, y in ok if p == lab and y == lab)
        fp = sum(1 for p, y in ok if p == lab and y != lab)
        fn = sum(1 for p, y in ok if p != lab and y == lab)
        prec = tp / (tp + fp) if tp + fp else 0
        rec = tp / (tp + fn) if tp + fn else 0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0
        per[lab] = {"precision": prec, "recall": rec, "f1": f1, "support": sum(1 for _, y in ok if y == lab)}
    macro = sum(v["f1"] for v in per.values()) / len(per)
    return {"n": len(ok), "acc": acc, "macro_f1": macro, "per_class": per,
            "confusion": {y: {p: sum(1 for pp, yy in ok if pp == p and yy == y) for p in labels} for y in labels}}


def main():
    items = build()
    # 只保留有语义标签的 pos/neg/mixed 用于主评价；neutral/unknown 单列
    labels3 = ["pos", "neg", "mixed"]
    labels2 = ["pos", "neg"]
    data = {
        "meta": {
            "date": "2026-12-06", "batch": "20261206_r3",
            "source": "liuren_duanan_audit60_20261216.json",
            "coder": "DeepSeek（单编码者；Claude 交叉复核待做）",
            "n": len(items),
            "label_rule": "以作者对所问事项的主判断为准；混合=同事项吉凶/阶段/对象并存；neutral=天时；unknown=缺判断。",
            "warning": "人工第一版；非盲、非独立；不得当准确率估计。",
            "counts": dict(Counter(x["author_label"] for x in items)),
            "matter_counts": dict(Counter(x["matter_group"] for x in items)),
        },
        "items": items,
    }
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # 模型
    def majority(train, it):
        return mode([x["author_label"] for x in train if x["author_label"] in labels3], "mixed")

    def matter(train, it):
        xs = [x["author_label"] for x in train if x["matter_group"] == it["matter_group"] and x["author_label"] in labels3]
        return mode(xs, mode([x["author_label"] for x in train if x["author_label"] in labels3], "mixed"))

    def course(train, it):
        xs = [x["author_label"] for x in train if x["course_type"] == it["course_type"] and x["author_label"] in labels3]
        return mode(xs, mode([x["author_label"] for x in train if x["author_label"] in labels3], "mixed"))

    def object_model(train, it):
        xs = [x["author_label"] for x in train if x["object_type"] == it["object_type"] and x["author_label"] in labels3]
        return mode(xs, mode([x["author_label"] for x in train if x["author_label"] in labels3], "mixed"))

    def spirit_model(train, it):
        xs = [x["author_label"] for x in train if x["class_spirit"] == it["class_spirit"] and x["author_label"] in labels3]
        return mode(xs, mode([x["author_label"] for x in train if x["author_label"] in labels3], "mixed"))

    def kong_rule(train, it):
        if it["target_kong"] == 1:
            return "neg"
        return mode([x["author_label"] for x in train if x["author_label"] in labels3], "mixed")

    def rescue_rule(train, it):
        if it["rescue"] == 1:
            return "pos"
        return mode([x["author_label"] for x in train if x["author_label"] in labels3], "mixed")

    def combined_rule(train, it):
        base = mode([x["author_label"] for x in train if x["author_label"] in labels3], "mixed")
        if it["rescue"] == 1:
            return "pos"
        if it["target_kong"] == 1:
            return "neg"
        if it["object_type"] in ("lawsuit", "career") and it["class_spirit"] == "官":
            return "neg" if it["matter_group"] in ("官讼", "前程") else base
        if it["object_type"] in ("house", "tomb") and it["class_spirit"] == "宅":
            return "negative" if False else "mixed"
        return base

    models = {
        "majority": majority,
        "matter_prior": matter,
        "course_prior": course,
        "object_prior": object_model,
        "class_spirit_prior": spirit_model,
        "kong_rule": kong_rule,
        "rescue_rule": rescue_rule,
        "combined_rule": combined_rule,
    }
    abl = {"meta": {"date": "2026-12-06", "batch": "20261206_r3", "n": len(items),
                    "scope": "LOO-CV；3类与2类；人工语义标签；非独立样本。",
                    "warning": "n小、类别不平衡、单编码；结果只用于诊断模型是否有增量，不作确认。"},
           "three_class": {}, "binary": {}}
    for name, fn in models.items():
        preds = loo_predict(items, fn, labels3)
        abl["three_class"][name] = evaluate(items, preds, labels3)
        # binary: 只评 pos/neg，mixed/neutral/unknown 排除
        preds_b = [p if p in labels2 else "neg" for p in preds]  # mixed fallback to neg as conservative
        abl["binary"][name] = evaluate(items, preds_b, labels2)
    # 额外：只保留 pos/neg 样本，训练也只用 pos/neg
    posneg = [x for x in items if x["author_label"] in labels2]
    abl["binary_posneg_only"] = {}
    for name, fn in (("majority", majority), ("matter_prior", matter),
                     ("course_prior", course), ("object_prior", object_model),
                     ("class_spirit_prior", spirit_model), ("kong_rule", kong_rule),
                     ("rescue_rule", rescue_rule), ("combined_rule", combined_rule)):
        preds = loo_predict(posneg, fn, labels2)
        abl["binary_posneg_only"][name] = evaluate(posneg, preds, labels2)
    json.dump(abl, open(ABL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print("counts", data["meta"]["counts"])
    print("matter", data["meta"]["matter_counts"])
    for name in models:
        print(name, "3c", round(abl["three_class"][name].get("acc", 0), 3),
              "macroF1", round(abl["three_class"][name].get("macro_f1", 0), 3),
              "bin", round(abl["binary_posneg_only"][name].get("acc", 0), 3),
              "n", abl["binary_posneg_only"][name].get("n"))
    print("wrote", OUT, ABL)


if __name__ == "__main__":
    main()
