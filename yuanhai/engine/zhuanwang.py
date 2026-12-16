"""R8b: separate observations from adjudication for 稼穑 (YH-P-092)."""


def jiase_checks(wood, water):
    """Presence counts only; no assumption that a present stem is effective.

    wood/water use shishen_profile.star_presence's fields. Return observations
    and unresolved conditions; the text does not justify a final verdict.
    """
    def item(label, result):
        return {"格": "稼穑格", "项": label, "判": result, "evidence": "YH-P-092"}

    observations = [item("原局水财", "有水财；原文允许原局水为财，不等于财运之忌"
                         if water["合计"] else "未见水财；不据此单独判定成败"),
                    item("岁运条件", "东方及北方财运另论；本项未输入岁运，不裁决")]
    pending = []
    if wood["合计"]:
        pending.append(item("木克土待辨", "见木透干，须辨实际克制与救应，不能仅凭存在判破格"
                            if wood["透干"] else
                            "仅见藏木，不能据藏干存在否定原文无木克；实际克制欠定"))
    return observations, pending
