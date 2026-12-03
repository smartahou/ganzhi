# -*- coding: utf-8 -*-
"""
太乙秘书七十二局解析 · 2026-12-04

把《太乙秘书》阳局/阴局七十二局的逐局文本解析为独立数据：
  局号、干支组、太乙宫、天目、主算、主大将、主参将、
  客算、客大将、客参将、计神、原文。
不推导公式；只做可追溯的数据化。
输出：research/taiyi_72_table_20261204.json
"""

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "原典库", "太乙秘书.txt")
OUT = os.path.join(ROOT, "research", "taiyi_72_table_20261204.json")

TEXT = open(SRC, encoding="utf-8").read()
# 截取到“太乙总图”之前，避免把后文规则混入
TEXT = TEXT.split("○ 太乙总图")[0]

CN = {"〇": 0, "零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
      "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}

SHEN_NAMES = ["地主", "阳德", "和德", "吕申", "高丛", "太阳", "太炅", "太神",
              "大威", "天道", "大武", "武德", "太簇", "阴主", "阴德", "大义"]


def cn2int(s):
    if s is None:
        return None
    s = s.strip()
    if not s:
        return None
    if s == "单":
        return 1
    if "不出中宫" in s:
        return 5
    m = re.search(r"[〇零一二三四五六七八九十]+", s)
    if not m:
        return None
    t = m.group(0)
    if t in ("单",):
        return 1
    if "十" in t:
        a, _, b = t.partition("十")
        tens = CN.get(a, 1) if a else 1
        ones = CN.get(b, 0) if b else 0
        return tens * 10 + ones
    # 多字但无十：取最后一个数字（如“单一”）
    return CN.get(t[-1])


def field(text, name):
    m = re.search(name + r"([^，,。]*)", text)
    return m.group(1).strip() if m else None


def parse_block(block):
    body = "".join(block)
    p = cn2int(field(body, "太乙在"))
    # 太乙在X宫
    m = re.search(r"太乙在([一二三四六七八九])宫", body)
    palace = cn2int(m.group(1)) if m else None
    tianmu = field(body, r"天目(?:文昌将临)?")
    if tianmu is None:
        # 个别局作“主将文昌大威”，即文昌（天目）临大威
        m_tm = re.search(r"主将文昌(.{0,4})", body)
        tianmu = m_tm.group(1).strip() if m_tm else None
    if tianmu:
        tianmu = re.split(r"[（(]", tianmu)[0].strip()
    zh算 = field(body, "主算")
    zhu_da = field(body, "主大将")
    zhu_can = field(body, "主参将")
    ke_suan = field(body, "客算")
    # 始击将后常带“掩/击/临/格”等注，先截取后段，再匹配已知神名
    m = re.search(r"始击将(.{0,14})", body)
    seg = m.group(1) if m else ""
    seg = seg.replace("大阳", "太阳").replace("大阴", "太阴")
    seg = seg.replace("大簇", "太簇").replace("大炅", "太炅").replace("大神", "太神")
    ke_mu = next((s for s in SHEN_NAMES if s in seg), None)
    ke_mu_note = ""
    if ke_mu is None and not m:
        # 无“始击将”句：如“客目掩”，只记状态，不把“掩”当成神名
        seg2 = field(body, r"客目(.{0,6})") or ""
        ke_mu_note = seg2.strip()
        ke_mu = next((s for s in SHEN_NAMES if s in seg2), None)
    ke_da = field(body, "客大将")
    ke_can = field(body, "客参将")
    ji = field(body, "计神")
    return {
        "taiji_palace": palace,
        "tianmu": tianmu,
        "zhu_suan_raw": zh算, "zhu_suan": cn2int(zh算),
        "zhu_da_raw": zhu_da, "zhu_da": cn2int(zhu_da),
        "zhu_can_raw": zhu_can, "zhu_can": cn2int(zhu_can),
        "ke_suan_raw": ke_suan, "ke_suan": cn2int(ke_suan),
        "ke_mu_raw": ke_mu, "ke_mu": (ke_mu or "").strip(),
        "ke_mu_note": ke_mu_note,
        "ke_da_raw": ke_da, "ke_da": cn2int(ke_da),
        "ke_can_raw": ke_can, "ke_can": cn2int(ke_can),
        "jishen_raw": ji, "jishen": (ji or "").strip(),
        "text": body.strip(),
    }


def parse_section(text, label):
    blocks = []
    current = None
    for line in text.splitlines():
        if line.startswith("●"):
            if current:
                blocks.append(current)
            current = [line]
        elif current is not None:
            if line.startswith("○"):
                blocks.append(current)
                current = None
            else:
                current.append(line)
    if current:
        blocks.append(current)
    rows = []
    for b in blocks:
        head = b[0]
        m = re.match(r"● 第([一二三四五六七八九十]+)局", head)
        if not m:
            continue
        num = cn2int(m.group(1))
        ganzhi = re.findall(r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]", head)
        row = {"section": label, "no": num, "ganzhi_group": ganzhi}
        row.update(parse_block(b))
        rows.append(row)
    return rows


yang_text, yin_text = TEXT.split("○ 定主客胜负阴局七十二局")
yang = parse_section(yang_text, "阳")
yin = parse_section(yin_text, "阴")
MISSING_YANG = [i for i in range(1, 73) if i not in {r["no"] for r in yang}]
MISSING_YIN = [i for i in range(1, 73) if i not in {r["no"] for r in yin}]
print("missing yang", MISSING_YANG, "yin", MISSING_YIN)
assert len(yang) + len(MISSING_YANG) == 72
assert len(yin) + len(MISSING_YIN) == 72

# 解析覆盖统计
def coverage(rows):
    keys = ["taiji_palace", "tianmu", "zhu_suan", "zhu_da", "zhu_can",
            "ke_suan", "ke_mu", "ke_da", "ke_can", "jishen"]
    return {k: sum(1 for r in rows if r[k] not in (None, "")) for k in keys}


PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "source": "research/原典库/太乙秘书.txt（维基文库 oldid=1378612）",
        "note": "独立解析数据；不作为公式答案。逐局原文保留，便于复核。",
    },
    "yang": yang,
    "yin": yin,
    "missing_yang": MISSING_YANG,
    "missing_yin": MISSING_YIN,
    "coverage": {"阳": coverage(yang), "阴": coverage(yin)},
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1)
    print("yang/yin", len(yang), len(yin))
    print("coverage", PAYLOAD["coverage"])
    for r in yang[:6]:
        print(r["no"], r["ganzhi_group"], r["taiji_palace"], r["tianmu"],
              r["zhu_suan"], r["zhu_da"], r["zhu_can"],
              r["ke_suan"], r["ke_da"], r["ke_can"], r["jishen"])
    print("wrote", OUT)
