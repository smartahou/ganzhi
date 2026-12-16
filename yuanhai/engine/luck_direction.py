# -*- coding: utf-8 -*-
"""YH-P-071: directional year/luck/day-master checks, no strength inference."""
from . import relations, canggan


def inspect(day, dayun=None, year=None):
    def carriers(gz):
        if not gz:
            return []
        return [{"干": gz[0], "位": "透干"}] + [
            {"干": h["stem"], "位": h["qi"]} for h in canggan.hidden_of(gz[1])]

    def relation(a, b):
        return relations.relation(relations.ELEM_OF_GAN[a], relations.ELEM_OF_GAN[b])

    ys, ds = carriers(year), carriers(dayun)
    # The textual direction is known; layer choice is not. Separate exact
    # stem and main-branch proxies rather than pooling interchangeable nodes.
    ys_ds = [{"岁": y, "运": d, "关系": relation(y["干"], d["干"])}
             for y in ys for d in ds]
    ds_body = [{"运": d, "日主": day, "关系": relation(d["干"], day)} for d in ds]
    paths = [{"岁": a["岁"], "运": a["运"], "日主": day,
              "关系": ["岁生运", "运生身"], "效力": "欠定"}
             for a in ys_ds for b in ds_body
             if a["运"] == b["运"] and a["关系"] == b["关系"] == "生"]
    layers = {}
    for name, y_level, d_level in (("干干", "透干", "透干"),
                                   ("支本气", "本气", "本气"),
                                   ("岁干运支本气", "透干", "本气"),
                                   ("岁支本气运干", "本气", "透干")):
        pair = next((a for a in ys_ds if a["岁"]["位"] == y_level and a["运"]["位"] == d_level), None)
        body = next((b for b in ds_body if b["运"]["位"] == d_level), None)
        layers[name] = {"岁对运": pair, "运对身": body,
                        "三位相生": None if pair is None or body is None else
                        pair["关系"] == body["关系"] == "生"}
    return {"依据": "YH-P-071", "岁运关系": ys_ds, "运身关系": ds_body,
            "三位相生路径": paths,
            "岁克运线索": [a for a in ys_ds if a["关系"] == "克"],
            "分层口径": layers, "效力": "欠定",
            "限制": "原文未指定干支层次或优先级；全藏仅结构检索，不以路径数、相生或相克判现实吉凶"}
