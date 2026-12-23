"""R54 标准输入沿用 R53。仅返回原局与运岁作用候选，不保存个人输入。"""
import json
import sys

from yuanhai.engine import dayun, functional_scope as scope
from yuanhai.tools import r53_private


def run(data):
    p, solar, steps, year = r53_private.context(data)
    left, right = [dayun.annual_context(solar, steps, y)[1] for y in (year-1, year)]

    def frame(layer):
        y = layer["流年"]
        return {"流年": y, "已排运限外天数": layer["已排运限外天数"],
                "运段": [{"运": x["大运"], "合的两端": scope.inspect(p, x["大运"], y)["五合"],
                        "印食与财": scope.food_routes(p, x["大运"], y),
                        "只扰动岁合": [scope.exposure(p, y, x["大运"], mode)
                                  for mode in ("不限", "隔即阻", "制或通", "日亦可隔")]}
                       for x in layer["运段"]]}

    return {"原局": scope.inspect(p), "前一年": frame(left), "后一年": frame(right),
            "均有全年覆盖": all(x["运段"] and x["已排运限外天数"] == 0 for x in (left, right)),
            "解释": "只扰动岁合时仅截断原局非日干的一类外用，同干多见者一起处理。"
                   "大运仅提示重合，不给岁运指定远近，不将原局已见的合断为流年新增。"
                   "未判合化、强弱、原局成败或现实事件。"}


if __name__ == "__main__":
    payload = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    print(json.dumps(run(payload), ensure_ascii=False, indent=1))
