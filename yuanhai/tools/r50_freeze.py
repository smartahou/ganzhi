"""与评注分离，预先保存两种主线、两种异解和对照法的全部顺逆运判断。"""
import json
from pathlib import Path
from yuanhai.engine import experimental_r45, experimental_r48, experimental_r50 as m
from yuanhai.tools import r50_read
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/r50_frozen.json"
INPUT = """癸亥 乙卯 甲寅 乙亥
丙申 癸巳 丙午 甲午
乙亥 己卯 甲寅 甲子
己卯 庚午 甲寅 丁卯
己酉 丙子 庚辰 甲申
辛丑 乙未 庚辰 丁丑
庚辰 壬午 甲午 丙寅
戊申 壬戌 庚申 乙酉
壬申 甲辰 丙寅 丙申
戊戌 丙辰 辛丑 戊戌
己亥 丁卯 庚寅 丙子
甲寅 辛未 癸亥 戊午""".splitlines()
COLUMNS = ("程序主线", "程序异解", "重取", "程序主线仅干支", "AI主线", "AI异解", "AI主线仅干支",
           "原R48", "仅扶身", "G17扶抑", "季节")


def _baseline(p, luck, strength):
    old = experimental_r48.assess(p, luck)["阶段"][-1]["相对原局"]
    r48 = {"助": 1, "损": -1, "平": 0, "欠定": None}[old]
    dm = m.rel.ELEM_OF_GAN[p[2][0]]
    support = m._route("扶身承载", dm)["取向"]
    events = m.effects(p, luck)[:2]
    help_body = sum(m.evaluate(events, support).values())
    climate = m.season(p)
    season = sum(m.evaluate(events, m._route(climate[0], dm)["取向"]).values()) if climate else None
    return {"原R48": r48, "仅扶身": help_body, "季节": season,
            "G17扶抑": {"弱": help_body, "旺": -help_body}.get(strength)}


def run():
    guesses = json.loads((ROOT / "docs/r50_ai.json").read_bytes())
    if len(INPUT) != len(set(INPUT)) or len(INPUT) != len(guesses):
        raise ValueError("重复或缺少试读")
    reports = []
    for i, (source, guess) in enumerate(zip(INPUT, guesses), 1):
        p = tuple(source.split())
        if not calendar_consistent(p):
            raise ValueError("干支不合")
        result = r50_read.compare(p, guess, i)
        strength = experimental_r48._same(experimental_r45._strength(p))
        scores = {}
        for gz, data in result["顺逆各十二步"].items():
            values = {**data, **_baseline(p, gz, strength)}
            scores[gz] = [values[k] for k in COLUMNS]
        reports.append({"序": i, "四柱": list(p), "G17": strength, "主线": result["程序"]["主线"],
                        "异解": result["程序"]["异解"], "预判": scores})
    return {"问题": "同一原局文中明确评价的两步完整大运，哪一步更有利？每盘只计一对。",
            "约定": "主试为程序主线，AI主线为整盘对照。均于原局一次选定。重取允许每运改变路线。"
                   "仅干支两项不计新冲与齐支。优运分高记同向，低为冲突，等分或任一缺分为弃权。"
                   "另列恒选早运、恒选晚运与两说排序相反时的结果，不在揭晓后择优。"
                   "不含半运、纯年、不可对齐、同盘重复或既有同盘。逐项列排除原因。"
                   "作者选例、篇章相关性及模型可能见过原文限制外推。只检验文本方向。",
            "列": list(COLUMNS), "预判": reports}


if __name__ == "__main__":
    data = run()
    if OUT.exists() and data != json.loads(OUT.read_bytes()):
        raise ValueError("已有封存不同，禁止覆盖")
    if not OUT.exists():
        OUT.write_bytes((json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode("utf8"))
    print("已核对封存", len(INPUT), "盘", sum(len(x["预判"]) for x in data["预判"]), "运")
