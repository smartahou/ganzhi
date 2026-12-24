"""R62 对照名位与主事。二元关系是研究假说，不是原典吉凶裁决。"""
from . import experimental_r47, experimental_r48

OFFICE = ("正官", "偏官")
SEAL = ("正印", "偏印")
OUTPUT = ("食神", "伤官")
PAIRS = {"官印": (OFFICE, SEAL), "制杀": (OUTPUT, ("偏官",)), "印与食伤": (SEAL, OUTPUT)}
METHODS = ("岁见官杀",) + tuple(PAIRS)


def marks(pillars, year, luck=None):
    """记录流年与原局、运组成的配对。每个位置可追溯，不按重复次数计分。"""
    p = tuple(pillars)
    experimental_r48._check(p, luck, year)
    if not year:
        raise ValueError("须指定流年")
    nodes = [x for x in experimental_r47._nodes(p, luck, year) if x["层"] in ("透干", "本气")]
    annual = [x for x in nodes if x["位置"] == "流年"]
    fixed = [x for x in nodes if x["位置"] != "流年"]

    def label(x):
        return x["名"] + x["神"]

    found = {"岁见官杀": [label(x) for x in annual if x["神"] in OFFICE]}
    for name, (left, right) in PAIRS.items():
        found[name] = [[label(a), label(b)] for y in annual for z in fixed
                       for a, b in ((y, z), (z, y)) if a["神"] in left and b["神"] in right]
    return found


def select(frames, method):
    """只选唯一有该信号的键。两端同有或同无均不选。"""
    if len(frames) < 2:
        raise ValueError("至少两个时点")
    hits = [key for key, frame in frames.items() if frame[method]]
    return hits[0] if len(hits) == 1 else None
