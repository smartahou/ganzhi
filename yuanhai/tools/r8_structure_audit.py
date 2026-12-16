"""R8 development counterexamples: structural facts only, no pattern verdict.
Run from repo root: python -B yuanhai/tools/r8_structure_audit.py [--compare-engine]
"""
import argparse
import itertools
import json
from pathlib import Path
import sys

from enum_state_space import HIDDEN, GAN_ELEM, SANHE, LIUCHONG

ROOT = Path(__file__).resolve().parents[2]
POSITIONS = ('年', '月', '日', '时', '运', '岁')


def observations(branches, triad=''):
    pairs = [(POSITIONS[i] + a, POSITIONS[j] + b)
             for (i, a), (j, b) in itertools.combinations(enumerate(branches), 2)
             if a + b in LIUCHONG or b + a in LIUCHONG]
    present = set(branches)
    missing = ''.join(b for b in triad if b not in present)
    hit = ''.join(b for b in triad if any(b in (a[-1], c[-1]) for a, c in pairs))
    return {'支': branches, '缺': missing, '局内受冲': hit, '冲对': pairs,
            '严格成局': bool(triad and not missing and not hit) if triad else None}


def root_positions(branches, elem):
    return [(POSITIONS[i], b, h, depth + 1)
            for i, b in enumerate(branches)
            for depth, h in enumerate(HIDDEN[b]) if GAN_ELEM[h] == elem]


def run(compare_engine=False):
    cases = json.loads((ROOT / 'yuanhai/kb/cases/cases.json').read_text(encoding='utf-8'))['cases']
    holdout = json.loads((ROOT / 'yuanhai/holdout/manifest.json').read_text(encoding='utf-8'))['cases']
    by_id = {c['id']: c for c in cases + holdout}
    rows = {}
    specs = [('C-YH-004', '巳酉丑', '', ''), ('C-YH-005', '巳酉丑', '', ''),
             ('C-YH-006', '巳酉丑', '', ''), ('C-YH-010', '寅午戌', '', ''),
             ('C-YH-012', '亥卯未', '巳', '亥'), ('C-YH-021', '', '', '午'),
             ('C-YH-002', '亥卯未', '亥', '酉'), ('H-03', '寅午戌', '', '')]
    if compare_engine:
        sys.path.insert(0, str(ROOT))
        from yuanhai.engine.heju import heju_profile
    for cid, triad, luck, year in specs:
        pillars = by_id[cid]['pillars']
        natal = ''.join(p[1] for p in pillars)
        phases = [('原局', '')]
        if luck:
            phases.append(('加运', luck))
        if year:
            phases.append(('加年', year))
        if luck and year:
            phases.append(('运年同加', luck + year))
        for phase, extra in phases:
            # When only the year is added, relabel the fifth slot as year.
            row = observations(natal + extra, triad)
            if phase == '加年':
                row['冲对'] = [tuple(x.replace('运', '岁') for x in pair) for pair in row['冲对']]
            if compare_engine:
                chart = {'pillars': [{'branch': p[1]} for p in pillars],
                         'day_master': {'stem': pillars[2][0]}}
                actual = heju_profile(chart, extra)
                assert {frozenset(p['冲']) for p in actual['六冲']} == {
                    frozenset(x[-1] for x in pair) for pair in row['冲对']}, (cid, phase)
                if triad:
                    match = next((x for x in actual['三合'] if x['局'] == triad + '局'), None)
                    assert (match is not None) == (not row['缺']), (cid, phase)
                    if match is not None:
                        assert match['成局'] == row['严格成局'], (cid, phase)
            rows[cid + '/' + phase] = row
    # Synthetic branch-only controls; not asserted as real birth charts.
    for name, branches, triad in [('无冲对照', '丑酉巳子', '巳酉丑'),
                                  ('冲中支对照', '丑酉巳卯', '巳酉丑'),
                                  ('二寅一申', '寅寅子申', ''),
                                  ('一寅一申', '寅辰子申', '')]:
        rows[name] = observations(branches, triad)
    assert rows['C-YH-006/原局']['局内受冲'] == '丑'
    assert rows['H-03/原局']['局内受冲'] == '午'
    assert rows['C-YH-004/原局']['缺'] == '酉'
    assert rows['C-YH-012/运年同加']['局内受冲'] == '亥'
    assert len(rows['C-YH-012/运年同加']['冲对']) == 2
    assert len(rows['C-YH-021/加年']['冲对']) == 2
    assert rows['无冲对照']['严格成局'] is True
    assert len(rows['二寅一申']['冲对']) == 2
    assert len(rows['一寅一申']['冲对']) == 1
    roots = {e: root_positions('辰戌丑未', e) for e in '木水土'}
    assert len(roots['木']) == 2 and len(roots['水']) == 2
    assert all(x[3] > 1 for e in '木水' for x in roots[e])
    assert len(roots['土']) == 4 and all(x[3] == 1 for x in roots['土'])
    return {'范围': '开发对照与合成结构；非盲测、非现实预测', '冲会': rows, '四库藏干': roots}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compare-engine', action='store_true')
    args = parser.parse_args()
    print(json.dumps(run(args.compare_engine), ensure_ascii=False, indent=2))
