"""R52 位置反证。只试读《滴天髓阐微》东方两造，不按旋转五行类推全年。"""
from . import canggan, experimental_r48, heju, relations as rel


def _conflict(p, force, control, visible):
    outlet = rel.SHENG[force]
    drains = [pos+gz for pos,gz in zip("年月日时",p) if rel.ELEM_OF_GAN[gz[0]]==outlet]
    if not visible or not drains:
        return None
    feeds = [pos+gz for pos,gz in zip("年月日时",p)
             if rel.SHENG[rel.ELEM_OF_GAN[gz[0]]]==control]
    action = outlet+"克"+control
    return {"同一作用":action, "泄方者":drains, "制方者":visible,
            "另透生制者":feeds,
            "取制": {"目的":control+"制"+force, "若作用成立":action+"使制方者受损",
                     "撤去泄方者":"该项损害消失，但还要查制者能否独立生效"},
            "取泄": {"目的":force+"生"+outlet, "若作用成立":action+"可去妨碍顺泄的制者",
                     "撤去泄方者":"同时失去出口和去制的这一条途径"},
            "撤去制方者":"该项争议消失，不表示全局已无分歧",
            "限制":"两说以不同目的为前提。只列透干间可能的作用，未裁合化、强弱或隔位能否实际克及。"}


def inspect(pillars):
    p = tuple(pillars)
    experimental_r48._check(p, None, None)
    month = p[1][1]
    branches = {s[1] for s in p}
    findings = []
    for group, force in heju.SANHUI.items():
        if not set(group) <= branches:
            continue
        control = next(k for k in rel.WUXING if rel.KE[k] == force)
        visible = [pos+gz for pos,gz in zip("年月日时",p) if rel.ELEM_OF_GAN[gz[0]]==control]
        seated = [s for s in visible if rel.SHENG[rel.ELEM_OF_ZHI[s[-1]]]==control]
        roots = [pos+gz for pos,gz in zip("年月日时",p)
                 if any(rel.ELEM_OF_GAN[t["stem"]]==control for t in canggan.hidden_of(gz[1]))]
        supplies = [pos+gz for pos,gz in zip("年月日时",p)
                    if rel.SHENG[rel.ELEM_OF_ZHI[gz[1]]]==control]
        support = month == group[2] and rel.SHENG[rel.ELEM_OF_ZHI[month]] == control
        item = {"齐支":"".join(group), "方":force, "制者":control, "制者透处":visible,
                "制者坐生处":seated, "同类藏根":roots, "支本气生制者":supplies,
                "方中本气当令":month in group[:2], "季土当令并生制者":support,
                "月令假说":"保留", "同柱假说":"保留"}
        # 只在木日、东方齐、两金透时比较。不能以“不见支持”直接推出忌。
        if force=="木" and rel.ELEM_OF_GAN[p[2][0]]=="木" and len(visible)>=2:
            if month in group[:2]:
                item["月令假说"] = "先查顺泄，金来制木可能激起冲突"
            elif support:
                item["月令假说"] = "先查金制木，火再制金可能去其所用"
        if seated:
            item["同柱假说"] = control+"在同柱受生，另查其能否发挥作用"
        item["制者支持"] = ("未透不比" if not visible else "有藏根并坐生" if roots and seated
                          else "仅有藏根" if roots else "仅坐生" if seated else "两者均未见")
        item["制泄分歧"] = _conflict(p,force,control,visible)
        findings.append(item)
    return {"月支":month, "成方":findings,
            "限制":"仅作原局分歧诊断。齐支不等于成化，月令与同柱支持要分别检查。"
                  "同类藏根与坐下受生分列，均未经独立验证，其他三方不套用东方的判法。"}
