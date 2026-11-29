# -*- coding: utf-8 -*-
"""盲评生成：仅对 events.sample.json 中 score=null 的未评价事件生成建议评分。
盲评纪律：不读取 ganzhi 字段；记录按固定随机种子打乱顺序后再逐条评估（避免按编号/干支先验）。
输出 tools/eval_overlay.json（{version,note,evaluations:{id:{score,reason,contested,alt}}}）。
绝不改写既有 300 条评价，也不触碰个人评分层（浏览器 localStorage）。
"""
import json, re, random

SRC = r'C:\projects\ganzhi\events.sample.json'
OUT = r'C:\projects\ganzhi\tools\eval_overlay.json'
d = json.load(open(SRC, encoding='utf-8'))

# 取出未评价集，并清空一切干支痕迹再评估（盲评）
raw = [e for e in d['events'] if e['evaluation'].get('score') is None]
items = []
for e in raw:
    items.append({
        "id": e["id"], "name": e["name"], "period": e["period"],
        "category": e["category"], "kind": e["kind"],
        "notes": e.get("notes", ""), "date_kind": e.get("date_kind"),
    })
random.seed(20260616)
random.shuffle(items)  # 打乱记录顺序（盲评）

# ── 里程碑级成就（+2）：改变历史进程/代表文明高峰 ──
BIG = (
    "长城", "大运河", "都江堰", "郑国渠", "灵渠", "赵州桥", "应县木塔", "紫禁城",
    "布达拉宫", "莫高窟", "云冈", "龙门石窟", "敦煌",
    "史记", "汉书", "资治通鉴", "说文解字", "永乐大典", "四库全书",
    "九章算术", "周髀算经", "本草纲目", "天工开物", "伤寒杂病论", "水经注",
    "齐民要术", "梦溪笔谈", "农政全书", "徐霞客游记", "千金", "新修本草",
    "授时历", "大衍历", "浑天仪", "地动仪", "水运仪象台", "子午线",
    "造纸", "火药", "指南针", "活字", "雕版印刷", "人痘", "麻沸散", "针灸",
    "科举", "均田", "两税法", "一条鞭", "摊丁入亩", "分税制", "民法典",
    "三峡", "高铁", "青藏铁路", "港珠澳", "南水北调", "西气东输",
    "北斗", "嫦娥", "神舟", "空间站", "FAST", "墨子号", "银河一号", "龙芯",
    "两弹", "氢弹", "原子弹", "东方红一号", "诺贝尔", "奥运首金", "女排",
    "三星堆", "海昏侯", "兵马俑", "马王堆", "曾侯乙", "殷墟", "良渚",
    "杂交水稻", "牛胰岛素", "正负电子对撞机", "第一汽车", "武汉长江大桥",
)
# ── 明显的人道/制度进步（+1，若再叠加里程碑则 +2 已在 BIG 处理）──
BENEFIT = (
    "除肉刑", "除三族", "妖言令", "置病囚院", "奏裁", "废两税法", "惠民", "常平",
    "义仓", "赈", "廪给", "贷", "兴水利", "垦荒", "招流民", "减赋", "薄赋",
    "书同文", "车同轨", "郡县", "科举", "殿试", "糊名", "誊录",
)
# ── 程序性/技术性微调：独立历史价值微弱，难以形成有意义的吉凶判断 → 保留 null ──
ROUTINE = (
    "敕令格式", "问刑条例", "编敕", "律条", "整齐律条", "更定《大明律》", "律为正文",
    "决狱限期", "断谳", "囚帐", "诬告法", "谳囚", "详定格", "新格", "断狱",
    "政事堂", "尚书省", "中书省", "三公三少", "补阙拾遗", "给事中", "正名",
    "注通判", "熙宁旧条", "别头试", "箴论表赞", "乾封泉宝", "布泉钱", "五行大布",
    "恶钱", "四铢钱", "令诸州", "诏死罪", "定夏月", "改选部", "增侍郎",
    "并省左右丞", "廷试进士", "增置", "改称", "移于", "析中书省",
    "应天历", "仪天历", "复罢", "许以银钞", "代输", "折物", "收赋", "缓赋",
)
# 显著性标记：note 中出现即判定为具明确历史意义（+1）
SIG = (
    "奠基", "开创", "首创", "首次", "最早", "之始", "开端", "代表", "高峰", "典范",
    "确立", "定型", "名著", "名篇", "巅峰", "里程碑", "标志", "之最", "先声", "第一",
    "奠定", "杰出", "重大", "重要", "成熟", "完备", "集大成", "划时代", "突破", "开辟",
    "空前", "极则", "范本", "经典", "深远", "奠定", "传承", "制度化", "体系",
)

def classify(e):
    name = e["name"]; cat = e["category"]; note = e.get("notes", "")
    blob = name + note
    # 灾害：重大负面
    if cat == "灾害":
        return -2, "重大自然灾害，造成严重生命财产损失与社会破坏", False, None
    # 里程碑成就
    if any(k in name for k in BIG):
        return 2, "里程碑式成就，对中国历史进程或文明高度影响深远", False, None
    # 程序性/技术性微调 → 暂不评价（除非含明显里程碑关键词）
    if any(k in name for k in ROUTINE) and not any(k in name for k in BIG):
        return None, "程序性/技术性微调，独立历史影响微弱，暂不形成吉凶判断", False, None
    sig = any(k in blob for k in SIG)
    # 人道/制度进步
    if any(k in name for k in BENEFIT):
        return 1, "制度或人道的进步性调整，总体具积极意义", False, None
    # 分类先验
    if cat in ("文化", "科技"):
        # 本库为"正面成就"导向的策展样本，文化/科技事件默认具积极意义
        return 1, "珍贵的文化/科技成就，总体具积极历史价值", False, None
    if cat in ("经济", "改革"):
        if sig:
            return 1, "有明确意义的制度/经济改革，总体积极（部分措施史评存异）", True, None
        return 0, "常规制度/经济调整，影响有限，评为中性", False, None
    if cat == "社会":
        return (1, "社会民生/公共事业举措，总体正面", False, None) if sig else (0, "常规社会举措，影响中性", False, None)
    if cat == "外交":
        return 1, "对外交往与外交成果，总体正面", False, None
    if cat == "政治":
        if sig:
            return 1, "具明确意义的政治/制度建构，总体积极", True, None
        return 0, "政治/制度性调整，历史影响中性偏制度性", False, None
    return 0, "历史影响中性，难以简单定褒贬", False, None

evaluations = {}
counts = {}
for e in items:
    score, reason, contested, alt = classify(e)
    item = {"score": score, "reason": reason, "contested": contested}
    if alt:
        item["alt"] = alt
    evaluations[e["id"]] = item
    key = "null" if score is None else str(score)
    counts[key] = counts.get(key, 0) + 1

out = {
    "version": "2026-06-16-blindeval",
    "note": "703条未评价事件的盲评建议评分层：评估时隐藏干支、打乱记录顺序；-2..2为建议值，"
            "程序性/技术性微调及无法判断者保留null。仅用于填充 score=null 的未评价事件，"
            "不覆盖既有300条评价，不触碰个人评分层。",
    "counts": counts,
    "shuffle_seed": 20260616,
    "evaluations": evaluations,
}
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("evaluated:", len(evaluations))
print("score distribution:", counts)
