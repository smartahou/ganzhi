# -*- coding: utf-8 -*-
"""R8f: occurrence-level conditional relations, not a strength or verdict engine."""

# Relation, source ten gods, target ten gods, textual anchors.
RULES = (
    ('食伤制杀', ('食神', '伤官'), ('偏官',), 'YH-P-020'),
    ('偏印夺食', ('偏印',), ('食神',), 'YH-P-024'),
    ('食神生财', ('食神',), ('正财', '偏财'), 'YH-P-015/024'),
    ('财生杀', ('正财', '偏财'), ('偏官',), 'YH-P-020'),
    ('财克印', ('正财', '偏财'), ('正印', '偏印'), 'YH-P-023'),
    ('杀生印', ('偏官',), ('正印', '偏印'), 'YH-P-019/023'),
)
HE = {frozenset(p) for p in ('甲己', '乙庚', '丙辛', '丁壬', '戊癸')}
# The shared middle occurrence is required, not just the same ten-god name.
CHAINS = {
    ('偏印夺食', '食伤制杀'): '夺食与制杀竞争',
    ('偏印夺食', '食神生财'): '夺食与生财竞争',
    ('财生杀', '杀生印'): '财生杀与杀生印并见',
    ('财克印', '偏印夺食'): '克偏印与夺食竞争',
}


def analyze_paths(positions):
    """Input shishen_profile.positions; output only potential edges/chains.

    Each original carrier has a separate id. No effect is declared active,
    no transitive cancellation is performed, and no outcome is inferred.
    """
    nodes = []
    for god, carriers in positions.items():
        for p in carriers:
            nodes.append({'id': len(nodes), '十神': god, **p})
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
            if (b['十神'] == '偏官' and a['where'] == b['where'] == 'stem'
                    and frozenset((a['stem'], b['stem'])) in HE):
                add(a, b, '合杀', 'YH-P-020')
    chains = []
    for a in edges:
        for b in edges:
            name = CHAINS.get((a['关系'], b['关系']))
            if name and a['目标'] == b['源'] and a['源'] != b['目标']:
                chains.append({'类型': name, '路径': [a['源'], a['目标'], b['目标']],
                               '关系': [a['关系'], b['关系']], '作用': '欠定'})
    return {'载体': nodes, '潜在关系': edges, '竞争路径': chains,
            '限制': '未裁月令、旺衰、距离、合化、作用优先级；不以边或路径数量判成败'}
