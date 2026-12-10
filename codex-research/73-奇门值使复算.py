"""独立复算《御定奇门宝鉴》阳四19–24式的值使与八门。"""

import json
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from qimen_continuous_20261205 import B, G, door_layout, plate, state, z9step


PALACES = (1, 2, 3, 4, 6, 7, 8, 9)
# 八门、书中未寄宫的值使，分别抄自《御定奇门宝鉴》影印第190–192页。
PRINTED = (
    ("伤开景死生休杜惊", 4), ("休死伤杜开惊生景", 5),
    ("休死伤杜开惊生景", 6), ("生惊杜景休开伤死", 7),
    ("惊杜休生死景开伤", 8), ("杜休死惊伤生景开", 9),
)


def audit():
    civil = (2024, 3, 12)
    for method, span, threshold in product(("chaibu", "chaojie"), (5, 15), (8, 9, 10)):
        calendrical = state(*civil, run_len=span, threshold=threshold, method=method)
        assert (calendrical["gz"], calendrical["dun"], calendrical["ju"]) == ("乙亥", "阳", 4)
    rows = []
    for branch, (printed, printed_raw) in enumerate(PRINTED, 6):
        stem = (2 * (G.index(calendrical["gz"][0]) % 5) + branch) % 10
        hour = G[stem] + B[branch]
        baseline = plate("阳", 4, hour)
        raw = z9step(baseline["H"], stem, 1)
        proposed = door_layout(baseline["zs_door"], raw)
        original = "".join(baseline["doors"][i] for i in PALACES)
        compared = "".join(proposed[i] for i in PALACES)
        assert (raw, compared) == (printed_raw, printed)
        rows.append({"式": branch + 13, "时柱": hour, "原盘": printed, "仓库": original, "先数后寄": compared,
                     "影印值使不寄": printed_raw, "仓库值使": baseline["Pf"],
                     "仓库符合宫数": sum(p == o for p, o in zip(printed, original))})
    assert [r["仓库符合宫数"] for r in rows] == [0, 8, 8, 8, 8, 8]
    return rows


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
