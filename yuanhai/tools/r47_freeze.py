"""先锁定输出，再做文本校读。不得把标签或例号传给预测器。"""
import json
from pathlib import Path

from yuanhai.engine import experimental_r47
from yuanhai.tools.r9_external_strength import calendar_consistent

INPUTS = (
    (298, "壬子 丙午 辛酉 辛卯"),
    (298, "癸未 壬戌 癸巳 壬子"),
    (298, "戊子 甲寅 己未 丁卯"),
    (298, "甲辰 癸酉 丙子 辛卯"),
    (294, "丙戌 辛丑 丁巳 壬寅"),
    (298, "丁卯 癸丑 庚辰 丙子"),
    (292, "甲申 丙寅 乙卯 辛巳"),
    (292, "丁巳 丁未 辛巳 壬辰"),
    (292, "甲戌 丁卯 己巳 乙亥"),
    (298, "癸酉 甲子 己未 乙亥"),
    (292, "戊申 庚申 癸亥 戊午"),
)
OUT = Path(__file__).resolve().parents[1] / "docs/r47_frozen.json"


def run():
    records = []
    for i, (section, raw) in enumerate(INPUTS, 1):
        p = raw.split()
        if not calendar_consistent(p):
            raise ValueError("需复校输入")
        d = "丁巳" if i == 6 else None
        records.append({"序": i, "来源节号": section, "四柱": p, "运": d,
                        "预测": experimental_r47.assess(p, d)})
    return {"设计": "搜集者已读原文，建模者收到四柱和节号。第七盘为旧盘，其他盘仍须复核去重。"
                    "此次为预先封存的挑战，选例相关，不计随机独立命中率。",
            "计分": "先看原文是否明确点名官或杀为用、为贵、为夫或去留。官、杀必须可辨，泛称官杀、"
                    "只说结果、只讲财印及有无的均单列。原局与大运分开。明确合的双方另按具体位置检查，"
                    "同分含指定对象只计相容。优先对象与直接去留不可混成同一任务。"
                    "原文点名角色与模型唯一角色同为吻合，相反或模型断无候选为冲突，并列为弃权。"
                    "混见盘另报。多明制对月杀的程度只收明示不足或太过。", "封存": records}


if __name__ == "__main__":
    payload = (json.dumps(run(), ensure_ascii=False, indent=1) + "\n").encode("utf8")
    if OUT.exists() and OUT.read_bytes() != payload:
        raise ValueError("封存结果不一致，禁止覆盖")
    if not OUT.exists():
        OUT.write_bytes(payload)
    print("核验完成", OUT.name)
