"""从标准输入读一条本地 JSON，比较指定立春年与上一年，不主动落盘或联网。
示例用仓库日历测试的合成时刻。输入 {"date":"2000-01-01","time":"12:00","gender":"M","year":2018}
"""
from datetime import datetime
import json
import sys

from yuanhai.engine import annual_contrast, calendar, dayun


def context(data):
    when = datetime.strptime(data["date"]+" "+data["time"],"%Y-%m-%d %H:%M")
    gender,year = data["gender"],data["year"]
    if gender not in ("M","F") or type(year) is not int or not when.year<=year<=when.year+120:
        raise ValueError("须给定 M 或 F，并在出生后 120 年内选择立春年")
    args = (when.year,when.month,when.day,when.hour,when.minute)
    solar = dict(zip(("y","m","d","hour","minute"),args))
    ctx = calendar.pillars_from_datetime(*args)
    steps = dayun.dayun_full(ctx,*args,gender,count=12)["steps"]
    p = [ctx[k+"_gz"] for k in ("year","month","day","hour")]
    return p,solar,steps,year


def run(data):
    return annual_contrast.year_pair(*context(data))


if __name__=="__main__":
    payload = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    print(json.dumps(run(payload),ensure_ascii=False,indent=1))
