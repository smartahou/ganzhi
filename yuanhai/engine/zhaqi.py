"""R8d: month-storehouse-specific evidence; not a final pattern verdict."""

STOREHOUSES = "辰戌丑未"
FINANCE_OFFICER = frozenset(("正财", "偏财", "正官", "偏官"))
PRINT = frozenset(("正印", "偏印"))


def inspect_storehouse(pillars, clash_pairs, luck_branch=None, year_branch=None):
    """Observe exact stem exposure and position-level six-clash pairs.

    Scope: 杂气 in the month, not every hidden stem in the chart.  Only 六冲
    is evaluated here; 刑/破/害, actual opening, strength and success are not.
    The day stem is the subject, not an exposed usable star.
    """
    month = pillars[1]
    if month["branch"] not in STOREHOUSES:
        return None
    eligible = []
    for h in month["hidden"]:
        if h["ten_god"] not in FINANCE_OFFICER | PRINT:
            continue
        carriers = [p["position"] for i, p in enumerate(pillars)
                    if i != 2 and p["stem"] == h["stem"]]
        eligible.append({"干": h["stem"], "十神": h["ten_god"],
                         "气位": h["qi"], "透出柱位": carriers})
    scope = ("财官" if any(h["十神"] in FINANCE_OFFICER for h in eligible)
             else "仅印" if eligible else "无")
    pairs = {frozenset(pair) for pair in clash_pairs}
    positions = [(p["position"], p["branch"]) for p in pillars]
    natal_count = len(positions)
    if luck_branch:
        positions.append(("运", luck_branch))
    if year_branch:
        positions.append(("岁", year_branch))
    natal, new = [], []
    for i, (pos, branch) in enumerate(positions):
        for j in range(i + 1, len(positions)):
            other_pos, other_branch = positions[j]
            if frozenset((branch, other_branch)) in pairs:
                hit = {"柱位": [pos, other_pos], "支": branch + other_branch}
                (natal if j < natal_count else new).append(hit)
    month_natal = [x for x in natal if "月" in x["柱位"]]
    month_new = [x for x in new if "月" in x["柱位"]]
    return {"月支": month["branch"], "范围": scope, "月藏候选": eligible,
            "原局冲对": natal, "新增冲对": new,
            "月库原局冲对": month_natal, "月库新增冲对": month_new,
            "全局重复冲线索": bool(natal and new),
            "月库重复冲线索": bool(month_natal and month_new),
            "已输入岁运支": bool(luck_branch or year_branch),
            "未核": ["刑", "破", "害", "实际开库", "身旺", "其他格局轻重"]}
