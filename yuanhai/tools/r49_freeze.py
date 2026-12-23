"""R49 只接收无出处四柱和另一路 AI 试读，不读取标签。"""
from pathlib import Path
import json

from yuanhai.engine import experimental_r49 as model
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs/r49_frozen.json"
INPUTS = """戊辰 甲寅 丁卯 戊申
丁巳 辛亥 戊子 戊午
癸亥 癸亥 戊午 甲寅
壬辰 壬寅 戊戌 丙辰
丁卯 甲辰 辛亥 癸巳
壬辰 壬子 甲寅 戊辰
甲申 乙亥 丙戌 庚寅
丙申 己亥 辛未 己亥
丁卯 丁未 庚午 己卯
壬戌 壬子 甲子 戊辰
庚申 戊寅 丙申 乙未
乙卯 丁亥 丁未 庚戌
壬戌 己酉 戊午 丁巳
甲申 丙子 乙酉 丙戌
己巳 戊辰 辛酉 己亥
己巳 戊辰 甲子 辛未""".splitlines()


def run():
    ai = json.loads((ROOT / "docs/r49_ai.json").read_bytes())
    if [r["序"] for r in ai] != list(range(1, len(INPUTS) + 1)) or len(set(INPUTS)) != len(INPUTS):
        raise ValueError("核对试读次序与去重")
    items = []
    for s, guess in zip(INPUTS, ai):
        p = s.split()
        if guess["判断"] not in (model.GOOD, model.HARM, model.UNKNOWN) or not guess["依据"].strip():
            raise ValueError("试读缺失")
        row = model.assess(p)["阶段"][0]
        answers = {**row["竞争读法"], "AI整盘": guess["判断"], "恒定坏印": model.HARM,
                   "恒定有益": model.GOOD}
        items.append({"编号": "H%02d" % guess["序"], "四柱": p, "干支自洽": calendar_consistent(p),
                      "各读": answers, "结构": row["证据"], "AI依据": guess["依据"]})
    return {"设计": "由见文者依财印方向选例打乱，程序作者先收四柱，AI另读同序的四柱与十神。"
                   "只隔离本次原断，不能排除沿用旧材料或模型记忆，不作独立准确率。",
            "计分": "只收原局明确用财抑印或财损所依之印。纯岁运、整体贵贱、单说身弱财旺、财印无关、"
                   "仅余气或恢复原文有歧义之处按原文是否直指财对印裁定。四柱不自洽则另列。"
                   "对同一四柱只计一次，既有同盘另报。逐法报告同向、冲突、弃权，正反分列。"
                   "主试法为撤印后依赖，其他为竞争及基线。没有给出方向算弃权。揭晓后不得改本轮判法。",
            "输入与输出": items}


if __name__ == "__main__":
    data = (json.dumps(run(), ensure_ascii=False, indent=1) + "\n").encode("utf8")
    if OUTPUT.exists() and json.loads(OUTPUT.read_bytes()) != json.loads(data):
        raise ValueError("既有封存发生变化，禁止覆盖")
    if not OUTPUT.exists():
        OUTPUT.write_bytes(data)
    print("已核对封存", len(INPUTS))
