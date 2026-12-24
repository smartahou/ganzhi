"""R50 复试。检验顺势与调候何时反向，冻结的主线只用于对照。"""
from . import canggan, continuity, experimental_r50 as trial, relations as rel
from . import flow_destination, season_constraint, transmission


def _roots(branch):
    return {rel.ELEM_OF_GAN[x["stem"]] for x in canggan.hidden_of(branch)}


def inspect(pillars):
    """先查四支集中在哪一对相生五行。同分时才看原局通根的天干。"""
    p = tuple(pillars)
    trial.whole._check(p, None, None)
    stems = [rel.ELEM_OF_GAN[t[0]] for t in p]
    branches = [rel.ELEM_OF_ZHI[t[1]] for t in p]
    holders = {e: [pos + t[1] for pos,t in zip("年月日时",p) if e in _roots(t[1])] for e in trial.ELEMENTS}
    pairs = {e + rel.SHENG[e]: (e, rel.SHENG[e]) for e in trial.ELEMENTS}
    cover = {k: (sum(v in pair for v in branches), sum(v in pair and bool(holders[v]) for v in stems))
             for k,pair in pairs.items()}
    best = max(cover.values())
    strong = [k for k,v in cover.items() if v == best and best[0] >= 3]
    needed = trial.season(p)
    target = needed[1] if needed else None
    activated = bool(target and target in stems and holders[target])
    warm = [e + target for e in trial.ELEMENTS if rel.SHENG[e] == target] if activated else []
    return {"顺势": strong, "覆盖四支与有根天干": {k:list(v) for k,v in cover.items()},
            "冬夏所需": target, "所需透出": target in stems, "所需之根": holders.get(target, []),
            "若调候须有根": warm or strong,
            "说明": "按四支至少三处集中的相生两行试读。冬火夏水原局透且有根才试验逆调。藏根未扣合冲，"
                  "不足三处时顺势法不判。顺势与逆调两套预期并存，不代原典定用。"}


def scores(p, luck, pairs):
    """支为主，干通根才参与。并列解释保留上下界，不挑一个最有利的。"""
    if not pairs:
        return None
    stem, branch = rel.ELEM_OF_GAN[luck[0]], rel.ELEM_OF_ZHI[luck[1]]
    rooted = any(stem in _roots(t[1]) for t in (*p, luck))
    return {pair: 2 * int(branch in pair) + int(rooted and stem in pair) for pair in pairs}


def compare(a, b):
    if not a or not b or set(a) != set(b):
        return 0
    if all(a[k] > b[k] for k in a):
        return 1
    if all(a[k] < b[k] for k in a):
        return -1
    return 0


def present(pillars, dayun=None, year=None):
    """面向推演报告并列两说。将检验未通过的方向与原典裁决隔离。"""
    report = trial.assess(pillars, dayun, year)
    board = inspect(pillars)
    report["顺逆对照"] = board
    report["裁决"] = "未确立主次"
    report["首轮试验摘要"] = report["摘要"]
    a, b = report["主线"], report["异解"]
    text = ("两种解释尚未分出主次。按" + a["路线"] + "，" + a["目的"]
            + "。按" + b["路线"] + "，" + b["目的"] + "。")
    if board["顺势"] and board["顺势"] != board["若调候须有根"]:
        text += ("顺势看" + "或".join(board["顺势"]) + "。若重调候，" + board["冬夏所需"]
                 + "透而有根，另看" + "或".join(board["若调候须有根"]) + "。")
    if dayun:
        report["所选运的相生两行"] = {k: scores(tuple(pillars), dayun, board[k]) for k in ("顺势", "若调候须有根")}
    if dayun or year:
        s = report["阶段"][-1]
        text += ((dayun + "运" if dayun else "") + (year + "年" if year else "") + "相对原局，"
                 + a["路线"] + "为" + s["主线"]["相对原局"] + "，" + b["路线"] + "为" + s["异解"]["相对原局"] + "。")
        flip = s["若重取"]["方向反转"]
        if flip:
            text += "若改取" + s["若重取"]["路线"] + "，" + "、".join(flip) + "的作用方向会反转。"
    report["摘要"] = text
    report["关系维持"] = continuity.assess(pillars, dayun, year)
    report["成方与月令"] = season_constraint.inspect(pillars)
    report["分项传递"] = transmission.assess(pillars, dayun, year)
    report["源流与落点"] = flow_destination.report(pillars, dayun, year)
    return report
