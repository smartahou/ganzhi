"""R8e: compare the subject and phase of the 印绶死绝 condition."""


def death_scope(day_stem, print_positions, phases, wealth_hits, stage):
    """Keep each candidate print stem, its natal carrier, and phase distinct.

    stage(stem, branch) is the existing engine's twelve-stage function.
    No choice of effective print, rescue, or final outcome is inferred.
    """
    stems = {}
    for p in print_positions:
        stems.setdefault(p["stem"], []).append(dict(p))
    wealth_sources = {p["源"] for p in wealth_hits
                      if p["十神"] in ("正财", "偏财") and p["位"] in ("干", "本气")}
    rows = []
    for source, gz in phases:
        if not gz:
            continue
        branch = gz[1]
        subject = stage(day_stem, branch)[0]
        prints = [{"干": stem, "原局位置": stems[stem], "长生": stage(stem, branch)[0]}
                  for stem in stems]
        rows.append({"源": source, "干支": gz, "日主长生": subject,
                     "印干长生": prints, "财显": source in wealth_sources})
    day_dead = [r["源"] for r in rows if r["日主长生"] in ("死", "绝")]
    print_dead = [r["源"] for r in rows
                  if any(p["长生"] in ("死", "绝") for p in r["印干长生"])]
    wealth_luck = any(r["源"] == "大运" and r["财显"] for r in rows)

    def alternatives(sources):
        return {"同运": wealth_luck and "大运" in sources,
                "运年并见": wealth_luck and "流年" in sources}

    return {"阶段": rows, "财运线索": wealth_luck,
            "日主口径": alternatives(day_dead), "印干口径": alternatives(print_dead),
            "未决": "取何印为用、死绝主语与跨阶段适用性及救应均待辨"}
