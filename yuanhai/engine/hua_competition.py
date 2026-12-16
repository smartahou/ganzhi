"""R8g2: literal scope of 甲己 competition, not a universal 合化 rule."""
PARTNER = dict(zip('甲乙丙丁戊己庚辛壬癸', '己庚辛壬癸甲乙丙丁戊'))
POSITIONS = ('年干', '月干', '日干', '时干')


def inspect(stems, month, partner_index):
    if len(stems) != 4 or partner_index not in (1, 3) or PARTNER[stems[2]] != stems[partner_index]:
        raise ValueError('requires a matching adjacent stem')
    day, partner = stems[2], stems[partner_index]
    same_day = [POSITIONS[i] for i, s in enumerate(stems) if i != 2 and s == day]
    same_partner = [POSITIONS[i] for i, s in enumerate(stems) if i != partner_index and s == partner]
    scope = day == '甲' and month in '辰戌丑未'
    yi = [POSITIONS[i] for i, s in enumerate(stems) if s == '乙'] if day == '甲' else []
    excluded = []
    if scope and same_day:
        excluded.append('争合：另见甲干')
    if scope and yi:
        excluded.append('妒合：另见乙干')
    return {'示例范围': scope, '另见日干': same_day, '另见合干': same_partner,
            '另见乙干': yi, '原文排除线索': excluded,
            '其他竞争待辨': bool(same_partner or (not scope and (same_day or yi)))}
