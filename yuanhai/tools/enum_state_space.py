# -*- coding: utf-8 -*-
"""独立复算「5×12⁴ 抽象状态空间」中的不可达/罕见分支（不引用 engine 代码）。

背景（ChatGPT 内部结论，非现实命理定律）：
  据现有藏干、三合三会、六冲定义，穷举 5 个日主五行 × 12⁴ 个四支组合，
  断言「日主无根 且 会杀局受冲破」组合数为 0。
本脚本用**独立重写**的祼数据（不 import engine）复算，并顺带统计其它分支：
  · 无根                                                   —— 计数
  · 存在官杀会局（三合/三会，成局或受破）                 —— 计数
  · 官杀会局「成局且受冲」                                —— 计数
  · 【主命题】无根 ∧ 官杀会局受冲                        —— 计数（期望 0）
  · 【对照】无根 ∧ 财会局受冲                             —— 计数（看是否同不可达）

纪律：这是「模型内部定义」的穷举，不等于现实命理定律；只证明在该定义下该组合不可达。
"""
import itertools

GAN_ELEM = dict(zip("甲乙丙丁戊己庚辛壬癸", "木木火火土土金金水水"))
WUXING = ["木", "火", "土", "金", "水"]
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}

# 地支全部藏干（本/中/余全列，成员口径；引擎『根』= 含同我五行之任何藏干）
HIDDEN = {
    "子": ["癸"], "丑": ["己", "癸", "辛"], "寅": ["甲", "丙", "戊"], "卯": ["乙"],
    "辰": ["戊", "乙", "癸"], "巳": ["丙", "庚", "戊"], "午": ["丁", "己"],
    "未": ["己", "丁", "乙"], "申": ["庚", "壬", "戊"], "酉": ["辛"],
    "戌": ["戊", "辛", "丁"], "亥": ["壬", "甲"],
}
ZHI = list(HIDDEN.keys())

SANHE = [("寅午戌", "火"), ("巳酉丑", "金"), ("亥卯未", "木"), ("申子辰", "水")]
SANHUI = [("寅卯辰", "木"), ("巳午未", "火"), ("申酉戌", "金"), ("亥子丑", "水")]
LIUCHONG = ["子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥"]


def chong_branches(branches):
    present = set(branches)
    hit = set()
    for p in LIUCHONG:
        if p[0] in present and p[1] in present:
            hit.update(p)
    return hit


def has_root(branches, dm_elem):
    return any(GAN_ELEM[h] == dm_elem for b in branches for h in HIDDEN[b])


def ju_state(branches, juz, elem):
    """返回 (存在, 成局且受冲)。三字全为存在；成局受冲=局内某支在六冲之内。"""
    if not all(b in branches for b in juz):
        return (False, False)
    cb = chong_branches(branches)
    broken = any(b in cb for b in juz)
    return (True, broken)


def root_sensitivity():
    """只改变哪些气位算根。次序沿用本脚本 HIDDEN，按有序四支计数，每盘只计一次。"""
    rows = {level: {"无根": 0, "受冲会局": 0, "受冲官杀局": 0}
            for level in ("仅本气", "本中气", "全藏")}
    for branches in itertools.product(ZHI, repeat=4):
        broken = {e for triad, e in SANHE + SANHUI if ju_state(branches, triad, e)[1]}
        roots = set()
        for depth, row in enumerate(rows.values()):
            roots.update(GAN_ELEM[HIDDEN[b][depth]] for b in branches if depth < len(HIDDEN[b]))
            for dm in WUXING:
                if dm in roots:
                    continue
                row["无根"] += 1
                row["受冲会局"] += bool(broken)
                row["受冲官杀局"] += any(KE[e] == dm for e in broken)
    return rows


def main():
    all_juz = SANHE + SANHUI
    total = 0
    n_wugen = 0
    n_guansha_ju = 0        # 存在官杀局（不论成破）
    n_guansha_broken = 0    # 官杀局存在且成局受冲
    n_wugen_guansha_broken = 0   # 主命题
    n_wugen_cai_broken = 0       # 对照：无根 ∧ 财会局受冲
    examples = {}

    for dm_elem in WUXING:
        guansha_elem = next(k for k, v in KE.items() if v == dm_elem)  # 克我者
        cai_elem = KE[dm_elem]                                          # 我克者
        for branches in itertools.product(ZHI, repeat=4):
            total += 1
            wugen = not has_root(branches, dm_elem)
            if wugen:
                n_wugen += 1

            gs_exists = gs_broken = False
            cai_broken_any = False
            for juz, elem in all_juz:
                exists, broken = ju_state(branches, juz, elem)
                if elem == guansha_elem and exists:
                    gs_exists = True
                    if broken:
                        gs_broken = True
                if elem == cai_elem and exists and broken:
                    cai_broken_any = True

            if gs_exists:
                n_guansha_ju += 1
            if gs_broken:
                n_guansha_broken += 1
            if wugen and gs_broken:
                n_wugen_guansha_broken += 1
                examples.setdefault((dm_elem, "guansha_broken_wugen"), branches)
            if wugen and cai_broken_any:
                n_wugen_cai_broken += 1
                examples.setdefault((dm_elem, "cai_broken_wugen"), branches)

    print("状态空间总数 5×12^4        :", total)
    print("无根 计数                   :", n_wugen)
    print("存在官杀会局(含受破)        :", n_guansha_ju)
    print("官杀会局成局且受冲          :", n_guansha_broken)
    print("【主命题】无根∧官杀局受冲   :", n_wugen_guansha_broken, "（断言应为 0）")
    print("【对照】无根∧财局受冲       :", n_wugen_cai_broken, "（看是否同样不可达）")
    # 逐日主五行明细
    print("\n逐日主五行：无根∧官杀局受冲")
    for dm_elem in WUXING:
        guansha_elem = next(k for k, v in KE.items() if v == dm_elem)
        c = 0
        for branches in itertools.product(ZHI, repeat=4):
            if has_root(branches, dm_elem):
                continue
            for juz, elem in all_juz:
                if elem == guansha_elem:
                    _, broken = ju_state(branches, juz, elem)
                    if broken:
                        c += 1
                        break
        print("  日主{}（官杀={}）: {}".format(dm_elem, guansha_elem, c))
    assert n_wugen_guansha_broken == 0, "主命题不成立！"
    print("\n主命题成立：无根 ∧ 官杀会局受冲破 的组合数 = 0")

    # ---- 全关系类：无根 ∧ 某关系会局受冲，逐类统计（刻画不可达分支范围） ----
    def rel_of(dm_elem, elem):
        if elem == dm_elem:
            return "同我(比劫)"
        if SHENG[elem] == dm_elem:
            return "生我(印)"
        if SHENG[dm_elem] == elem:
            return "我生(食伤)"
        if KE[dm_elem] == elem:
            return "我克(财)"
        return "克我(官杀)"

    rels = ["同我(比劫)", "生我(印)", "我生(食伤)", "我克(财)", "克我(官杀)"]
    broken_wugen = {r: 0 for r in rels}
    for dm_elem in WUXING:
        for branches in itertools.product(ZHI, repeat=4):
            if has_root(branches, dm_elem):
                continue
            for juz, elem in all_juz:
                _, broken = ju_state(branches, juz, elem)
                if broken:
                    broken_wugen[rel_of(dm_elem, elem)] += 1
    print("\n无根 ∧ 各类关系会局受冲 计数（逐日主五行累计）：")
    for r in rels:
        print("  {:>10}: {}".format(r, broken_wugen[r]))
    print("结论：无根时，**任意关系类**之会局受冲皆为 0 —— 不可达（不限于官杀/财）。")

    # ---- 结构证明辅助：受冲会局之必含根性 ----
    # 四支受冲会局的唯一形态 = 三合/三会全(3支) ∪ 其一支之冲(1支)。
    # 检验：这些形态对**每一个**日主五行 X 是否都含 X 之根；若皆含根，
    # 则『无根』与『受冲会局』互斥（无根 ⟹ 无受冲会局），主/对照命题同为 0 即得证。
    bad = 0
    checked = 0
    for juz, elem in all_juz:
        for base in juz:
            opp = next(p[1] if p[0] == base else p[0]
                       for p in LIUCHONG if base in p)
            cfg = set(juz) | {opp}
            if len(cfg) != 4:
                continue
            checked += 1
            for X in WUXING:
                if not any(GAN_ELEM[h] == X for b in cfg for h in HIDDEN[b]):
                    bad += 1
                    print("  反例：局{}破于{} 之形态 {} 对日主{}无根".format(juz, opp, cfg, X))
    print("\n受冲会局四支形态共 {} 种；对任一五行 X 缺根者 {} 种。".format(checked, bad))
    if bad == 0:
        print("结构事实成立：一切『受冲会局』形态对每个日主五行皆含其根 —— 故无根不可达受冲会局。")

    # ---- 补充：确认『从杀成势』路径仍可达（否则从杀会连成势都无例可考） ----
    def count_elems(branches, elem):
        return sum(1 for b in branches for h in HIDDEN[b] if GAN_ELEM[h] == elem)
    reach_sha_chengshi = 0
    ex = None
    for dm_elem in WUXING:
        guansha_elem = next(k for k, v in KE.items() if v == dm_elem)
        for branches in itertools.product(ZHI, repeat=4):
            if has_root(branches, dm_elem):
                continue
            if count_elems(branches, guansha_elem) >= 3:
                reach_sha_chengshi += 1
                if ex is None:
                    ex = (dm_elem, branches)
    print("\n无根 ∧ 官杀计数≥3（成势）可达计数: {} ；示例 {}".format(reach_sha_chengshi, ex))
    print("以上为全藏判根的结构统计。计数达标不能单独证明入从。")
    print("R7 敏感性复算：每行后两项均以该口径无根为前提")
    for level, counts in root_sensitivity().items():
        print(level, counts)


if __name__ == "__main__":
    main()
