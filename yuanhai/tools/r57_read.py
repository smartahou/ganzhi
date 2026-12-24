"""R57 无名试读。例子和输入格式见 docs/review_r57.md，标准输入输出，不留存。"""
import json
import sys

from yuanhai.engine import dayun, practice_reading as method
from yuanhai.tools.r9_external_strength import calendar_consistent


def run(data):
    if not isinstance(data,dict) or set(data)-{"四柱","大运","流年","问","运序"}:
        raise ValueError("只接收四柱、所问方向和可选岁运")
    p = data["四柱"]
    if (not isinstance(p,list) or not all(isinstance(x,str) for x in p)
            or not calendar_consistent(p)):
        raise ValueError("请按年月日时给四柱，检查五虎遁与五鼠遁")
    topic = data.get("问","财路")
    if topic not in ("财路","事业"):
        raise ValueError("本轮示范财路或事业")
    detail = method.read(p,data.get("大运"),data.get("流年"))
    periods = data.get("运序",[])
    if not isinstance(periods,list):
        raise ValueError("运序应为干支列表")
    if periods and not any(periods==seq[i:i+len(periods)] for seq in (
            dayun.dayun_sequence(p[1],forward,12) for forward in (True,False)) for i in range(12)):
        raise ValueError("运序须按同一方向连续给出，限前十二步")
    if topic=="事业":
        questions = ["问的是暂时机会，还是连续几年的事业变化？"]
        if periods:
            for item in method.career(p,periods):
                if item["天合地合"]:
                    questions.append(item["运"]+"与"+"、".join(item["天合地合"])+"双合，核对机会来自外部还是本人已具备的条件。")
                if item["冲原支"]:
                    questions.append(item["运"]+"冲"+"、".join(item["冲原支"])+"，先核对此前已有的事业是否发生变化。")
        else:
            questions.append("缺连续运序，仅能看给定一段，不能推先后。")
    else:
        questions = list(detail["待核"])
    return {"问":topic, "面谈提纲":questions, "连续运序":method.career(p,periods),
            "复算":detail, "边界":"运年由输入指定，未核生时和实际交运。面谈问题是现代改写，不能当作已发生的事实。"}


if __name__=="__main__":
    print(json.dumps(run(json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))),
                     ensure_ascii=False,indent=1))
