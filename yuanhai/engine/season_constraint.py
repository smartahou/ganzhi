"""R52 位置反证。只试读《滴天髓阐微》东方两造，不按旋转五行类推全年。"""
from . import canggan, experimental_r48, heju, relations as rel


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
        findings.append(item)
    return {"月支":month, "成方":findings,
            "限制":"仅作原局分歧诊断。齐支不等于成化，月令与同柱支持要分别检查。"
                  "同类藏根与坐下受生分列，均未经独立验证，其他三方不套用东方的判法。"}
