# -*- coding: utf-8 -*-
"""R22: 大运立柱世界（experimental）。

大运排法：年干阴阳 × 性别 决定顺逆，起于月柱，顺/逆行走六十甲子环。
- 阳年男 / 阴年女：顺排；阳年女 / 阴年男：逆排。
本模块只提供纯函数，不落任何默认世界；端点检验用于反向锁定命例隐含世界。
"""
JIAZI = []
_GAN = "甲乙丙丁戊己庚辛壬癸"
_ZHI = "子丑寅卯辰巳午未申酉戌亥"
_ji = 0
while len(JIAZI) < 60:
    JIAZI.append(_GAN[_ji % 10] + _ZHI[_ji % 12])
    _ji += 1

def _yang_year(year_gz):
    return _GAN.index(year_gz[0]) % 2 == 0

def worlds(year_gz):
    """Return dict of possible worlds: {'顺': forward_bool_true_gender...,}"""
    yang = _yang_year(year_gz)
    return {
        "顺": {"gender": "男" if yang else "女", "forward": True},
        "逆": {"gender": "女" if yang else "男", "forward": False},
    }

def dayun_sequence(month_gz, forward, n=10):
    """从月柱开始（不含月柱本身），顺/逆取 n 个大运柱。"""
    idx = JIAZI.index(month_gz)
    step = 1 if forward else -1
    return [JIAZI[(idx + step * (k + 1)) % 60] for k in range(n)]

def implied_world(year_gz, month_gz, named_pillars):
    """检验哪些世界包含全部被文本点名的运柱。返回 {世界: {'运序列': [...], '全部命中': bool}}"""
    out = {}
    for wname, w in worlds(year_gz).items():
        seq = dayun_sequence(month_gz, w["forward"], n=12)
        hit = all(p in seq for p in named_pillars)
        out[wname] = {"性别": w["gender"], "forward": w["forward"], "运序列": seq, "全部命中": hit}
    return out
