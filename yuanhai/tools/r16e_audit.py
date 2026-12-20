# -*- coding: utf-8 -*-
"""R16e: trigger map for the 食伤克官 shadow class across natal charts and
the 60 jiazi luck stems. Counts only, no efficacy; seen material."""
import json
from collections import Counter
from yuanhai.engine import paipan, experimental_r16 as r16
from yuanhai.tools import r13b_audit as base, r13ab_audit as ab, r13ag_audit as ag

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
STATS = [GAN[i % 10] + ZHI[i % 12] for i in range(60)]

def known():
    ks = set(ab.known())
    for path in (ab.PATH, ag.PATH):
        ks |= {tuple(x["pillars"]) for x in json.loads((base.ROOT / path).read_text(encoding="utf8"))["cases"]}
    return ks

def run():
    agg = Counter(); chart_hit = Counter(); top = []
    for p in sorted(known()):
        c = paipan.build_chart_from_pillars(list(p))
        natal = sum(1 for e in r16.shadow_edges(c)["影子边"] if e["边"] == "食伤克官候选(影子)")
        hits = []
        for gz in STATS:
            s = r16.luck_shadow_scan(c, dayun=gz)
            n = sum(1 for e in s["剋官对"] if e["新入"])
            if n:
                hits.append((gz, n))
        if natal:
            chart_hit["原局已有剋官对"] += 1
        if hits:
            chart_hit["任一运新入剋官对"] += 1
            for gz, n in hits:
                agg[gz] += 1
        top.append({"四柱": list(p), "原局": natal, "新入运数": len(hits), "样例": hits[:6]})
    hit_rates = sorted(((v, k) for k, v in agg.items()), reverse=True)[:12]
    return {"盘数": len(known()), "命盘覆盖": dict(chart_hit),
            "运_新入盘数_前12": hit_rates, "逐盘": top,
            "判读": "60 甲子全运扫描仅为『新入剋官对』的触发图：在食伤透/藏而原局无正官载体的盘上，"
                    "任何带来正官（透干或支本气/中余气）的运都会新入该类边。样本盘里多少盘曾被击中即为"
                    "影子类的可检索面；不代表运凶——文本须另证官星为用/受损。",
            "限制": "触发图不是吉凶预测；不区分正官为喜为忌；仅 食伤克官 影子类（不含无锚 官杀克比劫）；全部已见开发。"}

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R16E_AUDIT_SAVED " + str(out))
