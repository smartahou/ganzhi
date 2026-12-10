# -*- coding: utf-8 -*-
"""YH-A-003 五行生克制化关系与制化原则。

依据：YH-P-003《论五行生剋制化（各有所喜所害例）》六组命题。

纪律：
- 生克骨架（谁生谁、谁克谁）为公共历法常识层，主项目历法亦依赖；
- 六组“病药”命题为原文；但“旺/强/衰/弱”的判定阈值原文未给出，
  本模块以可配置阈值（默认：加权分 >= 3.0 视为旺候，<= 1.0 视为衰候）作启发式，
  输出一律标“候选”，不生成确定性结论；制（T1）与泄（T6）并存时并列输出，不裁先后。
"""

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
ELEM_OF_GAN = dict(zip(GAN, "木木火火土土金金水水"))
ELEM_OF_ZHI = dict(zip(ZHI, "水土木木土火火土金金土水"))

SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
WUXING = ["木", "火", "土", "金", "水"]

# 六组命题模板（原文语义）：(类别, 中心行 W, 对手 Y) -> 原文句
TEMPLATES = {
    "T1_WANG_DE_ZHI": {
        "来源": "金旺得火，方成器皿；火旺得水…土旺得木…（YH-P-003 第1段）",
        "pattern": "W 旺 且存在克 W 之 Y",
        "meaning": "旺者得制而成用（候选）",
    },
    "T2_LAI_SHENG_TAI_GUO": {
        "来源": "金赖土生，土多金埋；…水赖金生，金多水浊（第2段）",
        "pattern": "X 生 W 而 X 过强 → W 受病",
        "meaning": "赖生而反被生害",
    },
    "T3_SHENG_TA_TAI_GUO": {
        "来源": "金能生水，水多金沉；…土能生金，金多土变（第3段）",
        "pattern": "W 生 Y 而 Y 过强 → W 受病",
        "meaning": "我生反泄我（儿多母瘦）",
    },
    "T4_KE_TA_YU_QIANG": {
        "来源": "金能剋木，木坚金缺；…火能剋金，金多火熄（第4段）",
        "pattern": "W 克 Y 而 Y 不弱 → W 反伤",
        "meaning": "克他遇强反缺",
    },
    "T5_SHUAI_FENG_KE": {
        "来源": "金衰遇火，必见销鎔；…木弱逢金，必为砍折（第5段）",
        "pattern": "W 衰 且存在克 W 之 Y",
        "meaning": "衰者逢克必败",
    },
    "T6_QIANG_DE_XIE": {
        "来源": "强金得水，方挫其锋；…强土得金，方制其害（第6段）",
        "pattern": "W 强 且存在 W 生之 Y（有泄）",
        "meaning": "强者得泄而成用（候选）",
    },
}

# 原文病象用字（用于报告呈现）
SICKNESS = {
    ("T2", "金", "土"): "土多金埋", ("T2", "火", "木"): "木多火炽",
    ("T2", "水", "金"): "金多水浊", ("T2", "木", "水"): "水多木漂",
    ("T2", "土", "火"): "火多土焦",
    ("T3", "金", "水"): "水多金沉", ("T3", "水", "木"): "木盛水缩",
    ("T3", "木", "火"): "火多木焚", ("T3", "火", "土"): "土多火埋",
    ("T3", "土", "金"): "金多土变",
    ("T4", "金", "木"): "木坚金缺", ("T4", "木", "土"): "土重木折",
    ("T4", "土", "水"): "水多土流", ("T4", "水", "火"): "火多水热",
    ("T4", "火", "金"): "金多火熄",
    ("T5", "金", "火"): "必见销鎔", ("T5", "火", "水"): "必为熄灭",
    ("T5", "水", "土"): "必为淤塞", ("T5", "土", "木"): "必遭倾陷",
    ("T5", "木", "金"): "必为砍折",
    ("T1", "金", "火"): "方成器皿", ("T1", "火", "水"): "方成相济",
    ("T1", "水", "土"): "方成池沼", ("T1", "土", "木"): "方能疏通",
    ("T1", "木", "金"): "方成栋樑",
    ("T6", "金", "水"): "方挫其锋", ("T6", "水", "木"): "方泄其势",
    ("T6", "木", "火"): "方化其顽", ("T6", "火", "土"): "方止其燄",
    ("T6", "土", "金"): "方制其害",
}


def relation(a_elem, b_elem):
    """a 对 b 的五行关系。"""
    if a_elem == b_elem:
        return "同"
    if SHENG[a_elem] == b_elem:
        return "生"
    if KE[a_elem] == b_elem:
        return "克"
    if SHENG[b_elem] == a_elem:
        return "被生"
    return "被克"


def weighted_counts(stem_elems, branch_ben, branch_mid_yu, w_ben=1.0, w_mid=0.5, w_yu=0.5):
    """五行加权分布。权重为启发式（推导层），非原文。"""
    counts = {w: 0.0 for w in WUXING}
    for e in stem_elems:
        counts[e] += 1.0
    for e in branch_ben:
        counts[e] += w_ben
    for e in branch_mid_yu:
        counts[e] += w_mid
    return counts


def zhihua_candidates(counts, wang_thr=3.0, ruo_thr=1.0):
    """按六组模板生成制化候选。全部标记候选与不确定性。"""
    out = []
    for W in WUXING:
        cw = counts[W]
        # T1：W 旺且有克 W 之 Y
        if cw >= wang_thr:
            for Y, tgt in KE.items():
                if tgt == W and counts[Y] > 0:
                    out.append({
                        "template": "T1_WANG_DE_ZHI", "center": W, "agent": Y,
                        "statement": "{}{}旺得{}，{}".format(
                            W, "（加权{:.1f}≥{:.1f}）".format(cw, wang_thr), Y,
                            SICKNESS.get(("T1", W, Y), "得制而成用")),
                        "level": "原文（命题）/ 旺衰阈值=推导",
                    })
            # T6：W 强且有 W 生之 Y
            Y6 = SHENG[W]
            if counts[Y6] > 0:
                out.append({
                    "template": "T6_QIANG_DE_XIE", "center": W, "agent": Y6,
                    "statement": "{}{}强得{}，{}".format(
                        W, "（加权{:.1f}≥{:.1f}）".format(cw, wang_thr), Y6,
                        SICKNESS.get(("T6", W, Y6), "得泄而成用")),
                    "level": "原文（命题）/ 旺衰阈值=推导",
                })
        # T5：W 衰且有克 W 之 Y
        if cw <= ruo_thr:
            for Y, tgt in KE.items():
                if tgt == W and counts[Y] > 0:
                    out.append({
                        "template": "T5_SHUAI_FENG_KE", "center": W, "agent": Y,
                        "statement": "{}{}衰遇{}，{}".format(
                            W, "（加权{:.1f}≤{:.1f}）".format(cw, ruo_thr), Y,
                            SICKNESS.get(("T5", W, Y), "逢克必败")),
                        "level": "原文（命题）/ 旺衰阈值=推导",
                    })
        # T2：X 生 W 而 X 过强
        for X, tgt in SHENG.items():
            if tgt == W and counts[X] >= wang_thr and counts[X] > cw:
                out.append({
                    "template": "T2_LAI_SHENG_TAI_GUO", "center": W, "agent": X,
                    "statement": "{}赖{}生，{}".format(
                        W, X, SICKNESS.get(("T2", W, X), "{}多{}病".format(X, W))),
                    "level": "原文（命题）/ 触发阈值=推导",
                })
        # T3：W 生 Y 而 Y 过强
        Y3 = SHENG[W]
        if counts[Y3] >= wang_thr and counts[Y3] > cw:
            out.append({
                "template": "T3_SHENG_TA_TAI_GUO", "center": W, "agent": Y3,
                "statement": "{}能生{}，{}".format(
                    W, Y3, SICKNESS.get(("T3", W, Y3), "{}多{}损".format(Y3, W))),
                "level": "原文（命题）/ 触发阈值=推导",
            })
        # T4：W 克 Y 而 Y 不弱
        Y4 = KE[W]
        if counts[Y4] >= counts[W] and counts[Y4] > 0 and cw > 0:
            out.append({
                "template": "T4_KE_TA_YU_QIANG", "center": W, "agent": Y4,
                "statement": "{}能剋{}，{}".format(
                    W, Y4, SICKNESS.get(("T4", W, Y4), "克他遇强反伤")),
                "level": "原文（命题）/ 触发阈值=推导",
            })
    return out
