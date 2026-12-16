"""Seasonal tendency hypothesis, separate from the twelve stages and strength."""
import math

GAN = dict(zip('甲乙丙丁戊己庚辛壬癸', '木木火火土土金金水水'))
SEASONS = ('春', '夏', '秋', '冬')
BRANCH_SEASON = {b: season for bs, season in zip(('寅卯辰', '巳午未', '申酉戌', '亥子丑'), SEASONS) for b in bs}
PEAK_SEASON = dict(zip('木火金水', SEASONS))


def seasonal_hypothesis(stem, branch, stage):
    """Four-season ordering hypothesis, not a rule established by the text."""
    element = GAN[stem]
    season = BRANCH_SEASON[branch]
    peak = PEAK_SEASON.get(element)
    delta = (SEASONS.index(peak) - SEASONS.index(season)) % 4 if peak else None
    trend = {0: '本季', 1: '进气假说', 2: '对季待辨', 3: '退气假说', None: '土的四季口径待辨'}[delta]
    return {'干': stem, '月支': branch, '季节': season, '长生': stage(stem, branch)[0],
            '四季趋势': trend, '层级': '假说', '限制': '非旺衰结论；四库月内部司权未定'}


def month_depth(ctx):
    """Use exact Julian dates, never rounded display dates or a fabricated time."""
    if not isinstance(ctx, dict):
        return {'状态': '欠定'}
    birth = ctx.get('birth_jd')
    prev = (ctx.get('prev_jie') or {}).get('jd')
    nxt = (ctx.get('next_jie') or {}).get('jd')
    mid = (ctx.get('zhongqi') or {}).get('jd')
    def finite(x):
        return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
    if not all(finite(x) for x in (birth, prev, nxt)) or not prev <= birth < nxt:
        return {'状态': '欠定', '原因': '缺少或不符合节界的真实时刻'}
    out = {'状态': '已计算', '节后日数': birth - prev, '距下节日数': nxt - birth,
           '月内进度': (birth - prev) / (nxt - prev), '中气位置': '欠定', '层级': '历法事实'}
    if finite(mid) and prev < mid < nxt:
        out['中气位置'] = '后' if birth >= mid else '前'
        out['距中气日数'] = birth - mid
    return out
