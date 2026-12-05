# -*- coding: utf-8 -*-
"""
《六壬毕法赋》100法结构化 · 2026-12-05

从《六壬大全》卷十一、卷十二抽取毕法 100 法名目与正文课例，按事项/机制归类，
为“类神—用神—天将—三传—救应”的判断层研究建立索引。

不做吉凶预测；只做原典结构抽取与分类统计。
输出：research/liuren_bifa_202605.json
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "liuren_bifa_20261205.json")

CN_NUM = "一二三四五六七八九十百"


def load(path):
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    # strip header comment block
    idx = txt.find("-->")
    return txt[idx + 3:] if idx >= 0 else txt


def parse(paths):
    text = "\n".join(load(p) for p in paths)
    # 法名：第X法：NAME，可连续
    names = re.findall(r"第([一二三四五六七八九十百]+)法：([^，。\n]+)", text)
    # dedup keep order, fix numbering (原文 52/53 号重出)
    seen = {}
    ordered = []
    for num, name in names:
        key = name.strip()
        if key not in seen:
            seen[key] = num
            ordered.append((num, key))
    return text, ordered


# 事项归类（关键词）
MATTERS = {
    "官禄科第": ["升迁", "官职", "官", "甲第", "催官", "禄", "贵", "帘幕"],
    "求财": ["财", "钱", "费", "得不足", "脱"],
    "婚姻胎产": ["婚", "胎", "孕", "妻", "夫妇", "女"],
    "疾病丧死": ["病", "医", "死", "丧", "墓虎", "缟", "伏尸"],
    "词讼盗贼": ["讼", "盗", "擒贼", "网罗", "关隔", "鬼"],
    "出行迁移": ["出行", "迁", "旅程", "动", "进退", "逃"],
    "家宅": ["宅", "屋", "干", "支", "人宅"],
    "谋为成败": ["始终", "成", "谋", "举", "事", "吉", "凶"],
}

MECHANISMS = {
    "引从": ["引从", "前后", "首尾"],
    "空亡": ["空", "旬内"],
    "合冲": ["合", "冲", "三六合"],
    "墓库": ["墓", "入墓", "坐墓", "乘墓"],
    "旺衰生死": ["旺", "禄", "死", "绝", "生", "败"],
    "传财化鬼": ["财化鬼", "鬼化财"],
    "贵神天乙": ["贵", "天乙"],
    "白虎": ["虎"],
    "螣蛇": ["蛇"],
    "类神不在": ["不入", "非占", "现类", "常问"],
}


def classify(name, text_blob):
    m = [k for k, kws in MATTERS.items() if any(w in name for w in kws)]
    mech = [k for k, kws in MECHANISMS.items() if any(w in name for w in kws)]
    return m, mech


def count_examples(text):
    # 课例：如X日 / 干支日 + 加
    days = re.findall(r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]日", text)
    jia = len(re.findall(r"加[子丑寅卯辰巳午未申酉戌亥]", text))
    return len(days), jia


def main():
    p11 = os.path.join(ROOT, "research", "原典库", "六壬大全__11.txt")
    p12 = os.path.join(ROOT, "research", "原典库", "六壬大全__12.txt")
    text, ordered = parse([p11, p12])

    # 切分每法正文：以“<法名>第X”或“名 第X”定位
    rows = []
    for i, (num, name) in enumerate(ordered):
        matters, mechs = classify(name, text)
        rows.append({
            "idx": i + 1,
            "num_cn": num,
            "name": name,
            "matters": matters,
            "mechanisms": mechs,
        })

    n_days, n_jia = count_examples(text)
    from collections import Counter
    mc = Counter()
    mec = Counter()
    for r in rows:
        for x in r["matters"]:
            mc[x] += 1
        for x in r["mechanisms"]:
            mec[x] += 1

    payload = {
        "meta": {
            "date": "2026-12-05",
            "source": "《六壬大全》卷十一《毕法赋》上、卷十二《毕法赋》下（四库全书本，维基文库转录）",
            "scope": "抽取100法名目（原文第52/53号重出），按事项与机制关键词归类；统计正文所含课例（干支日+加）。",
            "note": "归类为关键词近似，供检索；不是原书分类。不做吉凶预测。",
        },
        "n_fa": len(rows),
        "matter_counts": dict(mc),
        "mechanism_counts": dict(mec),
        "n_day_examples": n_days,
        "n_jia_examples": n_jia,
        "fa": rows,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print("n_fa", len(rows), "day_examples", n_days, "jia", n_jia)
    print("matters", dict(mc))
    print("mech", dict(mec))
    for r in rows[:6] + rows[-6:]:
        print(r["idx"], r["num_cn"], r["name"], r["matters"], r["mechanisms"])


if __name__ == "__main__":
    main()
