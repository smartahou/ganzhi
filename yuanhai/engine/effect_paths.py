# -*- coding: utf-8 -*-
"""R8f: occurrence-level conditional relations, not a strength or verdict engine."""

# Relation, source ten gods, target ten gods, textual anchors.
RULES = (
    ('食伤制杀', ('食神', '伤官'), ('偏官',), 'YH-P-020'),
    ('偏印夺食', ('偏印',), ('食神',), 'YH-P-024'),
    ('食神生财', ('食神',), ('正财', '偏财'), 'YH-P-015/024'),
    ('伤官生财', ('伤官',), ('正财', '偏财'), 'YH-P-013/016'),
    ('伤官伤官星', ('伤官',), ('正官',), 'YH-P-013/082'),
    ('印制伤官', ('正印', '偏印'), ('伤官',), 'YH-P-055'),
    ('财生杀', ('正财', '偏财'), ('偏官',), 'YH-P-020'),
    ('财克印', ('正财', '偏财'), ('正印', '偏印'), 'YH-P-023'),
    ('杀生印', ('偏官',), ('正印', '偏印'), 'YH-P-019/023'),
    ('财生官', ('正财', '偏财'), ('正官',), 'YH-P-062'),
    ('官生印', ('正官',), ('正印', '偏印'), 'YH-P-062'),
    ('比劫分财', ('比肩', '劫财'), ('正财', '偏财'), 'YH-P-016/017/025'),
)
HE = {frozenset(p) for p in ('甲己', '乙庚', '丙辛', '丁壬', '戊癸')}
# The shared middle occurrence is required, not just the same ten-god name.
CHAINS = {
    ('偏印夺食', '食伤制杀'): '夺食与制杀竞争',
    ('偏印夺食', '食神生财'): '夺食与生财竞争',
    ('财生杀', '杀生印'): '财生杀与杀生印并见',
    ('财克印', '偏印夺食'): '克偏印与夺食竞争',
}


def analyze_paths(positions, day_stem=None):
    """Input shishen_profile.positions; output only potential edges/chains.

    Each original carrier has a separate id. No effect is declared active,
    no transitive cancellation is performed, and no outcome is inferred.
    """
    nodes = []
    for god, carriers in positions.items():
        for p in carriers:
            nodes.append({'id': len(nodes), '十神': god, **p})
    if day_stem is not None:
        nodes.append({'id': len(nodes), '十神': '日主', 'stem': day_stem,
                      'position': '日', 'where': 'stem', 'qi': None})
    edges = []

    def add(a, b, name, basis):
        edges.append({'源': a['id'], '目标': b['id'], '关系': name,
                      '依据': basis, '作用': '待辨'})

    for a in nodes:
        for b in nodes:
            if a['id'] == b['id']:
                continue
            for name, src, dst, basis in RULES:
                if a['十神'] in src and b['十神'] in dst:
                    add(a, b, name, basis)
            # R11u: the annotated 喜忌篇 辛日/癸丙 example explicitly
            # describes 癸 water damaging 丙 officer. The project's taxonomy
            # names 癸 食神 here, so keep a separate elemental candidate.
            # Do not generalize to other day stems or silently rename 食神.
            if (day_stem == '辛' and a['stem'] == '癸' and a['十神'] == '食神'
                    and b['stem'] == '丙' and b['十神'] == '正官'):
                add(a, b, '食神克官候选', 'R11U-13 评注喜忌篇 癸水破丙官（待影印）')
            if b['十神'] == '日主':
                if a['十神'] in ('正印', '偏印'):
                    add(a, b, '印生身', 'YH-P-062')
                elif a['十神'] in ('比肩', '劫财'):
                    add(a, b, '比劫助身', 'YH-P-064/068')
                elif a['十神'] == '偏官':
                    add(a, b, '杀攻身', 'YH-P-062')
                elif a['十神'] == '正官':
                    add(a, b, '官克身', 'YH-P-017 A L482')
                elif a['十神'] in ('正财', '偏财'):
                    # Effect on the body, NOT a reversal of elemental control.
                    add(a, b, '财耗身', 'YH-P-016/017 A L436/482')
                elif a['十神'] in ('食神', '伤官'):
                    # Effect on the producer, NOT 食伤 generating the body.
                    add(a, b, '食伤泄身', 'YH-P-013/015 A L279/387/407')
            if (b['十神'] == '偏官' and a['十神'] != '日主'
                    and frozenset((a['stem'], b['stem'])) in HE):
                if a['where'] == b['where'] == 'stem':
                    add(a, b, '合杀', 'YH-P-020')
                elif a['where'] == 'hidden' and b['where'] == 'stem':
                    # Only the three already documented natal scopes.
                    # The hidden-stem identity alone is not enough: 卯 contains
                    # only 乙, 子 only 癸; recover the branch from the set of
                    # hidden stems at that original position (not from qi).
                    natal = ('年', '月', '日', '时')
                    members = {n['stem'] for n in nodes
                               if n['position'] == a['position'] and n['where'] == 'hidden'}
                    basis = None
                    if (day_stem == '甲' and a['stem'] == '乙' and b['stem'] == '庚'
                            and members == {'乙'} and b['position'] in natal):
                        if a['position'] == '月':
                            basis = 'YH-P-026 卯月藏乙合庚（限定候选）'
                        elif a['position'] == '时':
                            basis = 'YH-P-049 卯时藏乙合庚（评注待校）'
                    elif (day_stem == '壬' and a['stem'] == '癸' and b['stem'] == '戊'
                          and a['position'] == '日' and members == {'癸'} and b['position'] in natal):
                        basis = 'YH-P-020 壬日坐子藏癸合戊（限定候选）'
                    if basis:
                        add(a, b, '合杀', basis)
    chains = []
    for a in edges:
        for b in edges:
            name = CHAINS.get((a['关系'], b['关系']))
            if name and a['目标'] == b['源'] and a['源'] != b['目标']:
                chains.append({'类型': name, '路径': [a['源'], a['目标'], b['目标']],
                               '关系': [a['关系'], b['关系']], '作用': '欠定'})
    # Follow exact node IDs, not merely an element or ten-god category.
    transmission = []
    templates = (('财生官', '官生印', '印生身'), ('财生杀', '杀攻身'), ('财生官', '官克身'))
    def extend(path, sequence):
        if not sequence:
            transmission.append({'路径': path, '关系': list(template),
                                 '依据': 'YH-P-017 A L482（财官压力路径推导）' if template == ('财生官','官克身') else 'YH-P-062', '作用': '欠定'})
            return
        for edge in edges:
            if edge['关系'] == sequence[0] and edge['源'] == path[-1] and edge['目标'] not in path:
                extend(path + [edge['目标']], sequence[1:])
    for template in templates:
        for edge in edges:
            if edge['关系'] == template[0]:
                extend([edge['源'], edge['目标']], template[1:])
    # Two functions of the same peer occurrence; neither cancels the other.
    peer_tradeoffs = []
    for a in edges:
        if a['关系'] != '比劫助身':
            continue
        for b in edges:
            if b['关系'] == '比劫分财' and b['源'] == a['源']:
                peer_tradeoffs.append({'比劫载体': a['源'], '扶身边': a, '分财边': b,
                                      '作用': '欠定', '依据': 'YH-P-016/025/064/068'})
    return {'载体': nodes, '潜在关系': edges, '竞争路径': chains,
            '比劫扶身分财竞争': peer_tradeoffs,
            '传递路径': transmission,
            '限制': '未裁月令、旺衰、距离、合化、作用优先级；不以边或路径数量判成败；财耗身、食伤泄身指对日主的作用方向而非五行生克箭头；有效不等于有害'}
