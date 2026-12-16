"""R8h2: explicit rescue relations in 继善篇; presence is not efficacy."""

# Attacker, target, remedy, source anchor. Preserve the two narrow water/fire examples.
TEXT_RULES = (
    ('庚辛', '甲乙', '丙丁', '庚辛来伤甲乙，丙丁先见无危'),
    ('丙丁', '庚辛', '壬癸', '丙丁反剋庚辛，壬癸遇之不畏'),
    ('甲乙', '戊己', '庚辛', '戊己愁逢甲乙，干头须要庚辛'),
    ('戊己', '壬癸', '甲乙', '壬癸透露戊己，甲乙临之有救'),
    ('壬', '丙', '戊', '壬来剋丙，须要戊字当头'),
    ('癸', '丁', '己', '癸去伤丁，却喜己来相制'),
)


def inspect(day, annual, pillars):
    """Separate 日犯岁 and 岁犯日, and visible vs hidden remedy carriers."""
    carriers = []
    for i, p in enumerate(pillars):
        if i != 2:
            carriers.append({'柱位': p['position'], '干': p['stem'], '载体': '透干'})
        carriers.extend({'柱位': p['position'], '干': h['stem'], '载体': h['qi']}
                        for h in p['hidden'])
    out = []
    for direction, attacker, target in (('日犯岁君', day, annual), ('岁犯日主', annual, day)):
        for a, b, meds, quote in TEXT_RULES:
            if attacker in a and target in b:
                matches = [dict(x) for x in carriers if x['干'] in meds]
                out.append({'方向': direction, '施克干': attacker, '受克干': target,
                            '原文制敌干': list(meds), '原局透干': [x for x in matches if x['载体'] == '透干'],
                            '原局藏干': [x for x in matches if x['载体'] != '透干'],
                            '原文': quote, '依据': 'YH-P-050', '效力': '待辨'})
    # 太岁篇明确甲日戊岁另见己合甲；不能将己干误当作岁干。
    if day == '甲' and annual == '戊':
        matches = [dict(x) for x in carriers if x['干'] == '己']
        out.append({'方向': '日犯岁君', '施克干': day, '受克干': annual,
                    '原文制敌干': ['己'], '原局透干': [x for x in matches if x['载体'] == '透干'],
                    '原局藏干': [x for x in matches if x['载体'] != '透干'],
                    '原文': '或得己合甲亦解之', '依据': 'YH-P-006', '效力': '待辨', '机制': '合施克干'})
    return out
