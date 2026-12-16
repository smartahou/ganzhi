"""R8c: pattern-specific textual conditions, not a final pattern verdict."""

RULES = {
    "炎上格": ("水", "金", "东方运为喜，水乡金地为忌；怕冲，须身旺"),
    "润下格": ("土", "火", "西方运为喜，土运及东南另辨；怕冲克"),
    "从革格": ("火", "木", "庚辛旺运为喜，南方火运及冲刑库破另辨"),
    "曲直格": ("金", "土", "北方水运生木，西方金运为忌；东北口径另见M本"),
}


def checks(candidate, officer, wealth):
    """Consume presence counts (not strength) and the strict structural baseline.

    Return observations, unresolved conditions, and explicit literal exclusions.
    The last list is NOT a general prediction of misfortune or final格局裁决.
    """
    name = candidate["格"]
    control, cai, luck = RULES[name]

    def item(label, result):
        return {"格": name, "项": label, "判": result, "evidence": "YH-P-092"}

    def level(p):
        if p["透干"]:
            return "透干"
        if p["本气"]:
            return "支本气"
        if p["合计"]:
            return "仅中余气"
        return "未见"

    ctrl, money = level(officer), level(wealth)
    obs = [item("原局" + control, ctrl), item("原局" + cai, money),
           item("岁运条件", luck + "；未输入岁运，不裁决")]
    pending, exclusions = [], []
    if name == "曲直格" and officer["透干"]:
        exclusions.append(item("庚辛明透", "不满足曲直不见庚辛条件（透干读法）；非吉凶结论"))
    elif officer["合计"]:
        pending.append(item(control + "之作用", ctrl + "；实际克制、制化及原文范围欠定"))
    if name == "曲直格" and ctrl in ("仅中余气", "支本气"):
        pending.append(item("藏金适用范围", "藏庚辛是否属于原文不见庚辛的范围欠定；木局本身不必含金"))
    if name == "炎上格":
        obs.append(item("无水严格读法", "不满足全藏无水" if officer["合计"] else "满足全藏无水"))
        pending.append(item("身旺成势", "须另证身旺及火势；三字齐不等于最终成格"))
    if name == "从革格" and wealth["合计"]:
        pending.append(item("木与间革", "金木间革（异本有金水）适用条件待校；不套一律忌财"))
    if not candidate.get("成局", True):
        pending.append(item("局内受冲", "严格无冲基线未满足；作用是否被破坏欠定"))
    return obs, pending, exclusions
