# -*- coding: utf-8 -*-
"""化气格（YH-A-028，依据 M 卷三「论造化气/十段锦」）。

原典要点（YH-P-090）：
- 五运化气：甲己化土、乙庚化金、丙辛化水、丁壬化木、戊癸化火。
- 『月令生旺、養庫、臨官之地，方化』『陰陽得合，夫婦匹配，中和之氣而化；太過不及，皆不能化』。
- 『化之真者，名公巨卿；化之假者，孤兒異姓』。

纪律：化气为‘变格’；月令‘生旺養庫臨官’本书未给唯一表格，本模块以‘月令五行对化出五行之旺相休囚’
近似（四时旺相），标‘近似/待考’；真化仅为近似候选；假化不可由近似不满足反推。
"""
from . import relations, hua_competition


HUA_MAP = {
    frozenset(("甲", "己")): "土",
    frozenset(("乙", "庚")): "金",
    frozenset(("丙", "辛")): "水",
    frozenset(("丁", "壬")): "木",
    frozenset(("戊", "癸")): "火",
}


def _month_elem(chart):
    m = chart["pillars"][1]["branch"]
    return relations.ELEM_OF_ZHI[m]


def huagi_profile(chart):
    """检出日干与月干/时干的五合化气，判月令得时（近似），输出真/假化候选。"""
    pillars = chart["pillars"]
    day = pillars[2]["stem"]
    dm_elem = relations.ELEM_OF_GAN[day]
    neigh = [("月干", 1, pillars[1]["stem"]), ("时干", 3, pillars[3]["stem"])]
    me = _month_elem(chart)
    out = []
    for pos, partner_index, stem in neigh:
        key = frozenset((day, stem))
        if key in HUA_MAP and day != stem:
            hua = HUA_MAP[key]
            # 月令得时：月令五行即化出(旺) 或 生化出(相)
            deling = (me == hua) or (relations.SHENG[me] == hua)
            # 化出五行在四柱中的强弱（近似中和判断）
            tong = sum(1 for p in pillars if relations.ELEM_OF_GAN[p["stem"]] == hua)
            tong += sum(1 for p in pillars if relations.ELEM_OF_ZHI[p["branch"]] == hua)
            zhonghe = 1 <= tong <= 3
            baseline = deling and zhonghe
            competition = hua_competition.inspect(
                [p["stem"] for p in pillars], pillars[1]["branch"], partner_index)
            # These are distinct epistemic states, not complementary truth values.
            if competition["原文排除线索"]:
                state = "原文排除线索"
            elif competition["其他竞争待辨"]:
                state = "竞争待辨"
            elif baseline:
                state = "近似真化候选"
            else:
                state = "近似条件不足"
            zhen = state == "近似真化候选"
            out.append({
                "合": day + stem + pos,
                "化出五行": hua,
                "月令五行": me,
                "得令": deling,
                "化出计数": tong,
                "中和": zhonghe,
                "近似真化基线": bool(baseline),
                "竞争条件": competition,
                "真化候选": bool(zhen),
                "假化候选": False,  # no independent criterion established
                "化合状态": state,
                "实际合化": "欠定",
                "原日干读法": "保留（论命细法：如化不成者，可只用本日干断）",
                "evidence": "YH-P-090 / YH-P-052",
            })
    return {
        "日主": day,
        "日主五行": dm_elem,
        "化气候选": out,
        "note": "月令旺相及中和计数为近似；甲日四库月另查争合妒合；其他竞争、藏合与伏象待辨；近似不足不等于假化。不落最终吉凶。",
    }
