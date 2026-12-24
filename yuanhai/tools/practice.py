"""按词或例号查实务知识库。复算命令与检索分开，计算不读命例或后文。"""
import argparse
import json
from pathlib import Path

from yuanhai.engine.liang_basics import liang_basics
from yuanhai.engine.practice_structure import age_overlap, lu_trace

ROOT = Path(__file__).resolve().parents[1]
KB = ROOT / "kb"
GUIDE = KB / "practice.md"


def _load(path):
    return json.loads(path.read_bytes())


def cases():
    """按轮次与原例号关联题面和摘记。不同候选时柱仍属一条书例。"""
    panels = {58: _load(ROOT/"docs/r58_questions.json"),
              60: _load(ROOT/"docs/r60_panel.json")["题面"]}
    for n in range(57, 63):
        path = KB / "supplemental" / ("readings_r%d.json" % n)
        source = _load(path)
        rows = source
        if n == 57:
            rows = source["记录"]
        elif n == 61:
            rows = source["案例"]
        elif n == 62:
            rows = [dict(r, id=k) for k, r in source.items()]
        panel = {r["id"]: r for r in panels.get(n, [])}
        for row in rows:
            ident = row["id"]
            front = panel[ident] if panel else row
            if n == 57:
                refs = [source["书目"][s["来源"]]["书名"]+" "+s["页段"] for s in row["讲解"]]
                where = "、".join(dict.fromkeys(refs))
            elif n == 58:
                where = row["book"]+" "+row["page"]
            elif n in (59, 60):
                where = row["book"]+" 纸"+row["paper"]
            elif n == 61:
                where = source["书"].split("纸页")[0]+" 纸"+row["页"]
            else:
                where = row["出处"]
            charts = row["四柱"] if n == 62 else [" ".join(row["四柱"] if n == 61 else front["pillars"])]
            item = {"例号": "R%d/%s" % (n, ident), "四柱": charts, "出处": where,
                    "文件": path.relative_to(ROOT).as_posix(), "摘记": row}
            if panel:
                item["题面"] = front
            yield item


def _compact(text):
    return "".join(text.split()).casefold()


def find(terms):
    """所有检索词须同在一个主题或同一条材料，保留出处与检索入口。"""
    needles = [_compact(t) for t in terms]
    if not needles or not all(needles):
        raise ValueError("请输入非空检索词")

    def matches(text):
        compact = _compact(text)
        return all(t in compact for t in needles)

    topics = []
    for path in [GUIDE, *sorted((KB/"studies").glob("*.md"))]:
        book, *sections = path.read_text("utf8").split("\n## ")
        heading = book.splitlines()[0].lstrip("# ")
        for section in sections:
            if matches(heading + "\n" + section):
                title, body = section.split("\n", 1)
                topics.append({"主题": title, "摘要": body.strip().splitlines()[0],
                               "文件": path.relative_to(ROOT).as_posix()})
    hits = []
    for item in cases():
        if matches(json.dumps(item, ensure_ascii=False)):
            hits.append({key: item[key] for key in ("例号", "四柱", "出处")})
    return {"主题": topics, "书例": hits}


def overlap():
    index = {}
    count = 0
    for item in cases():
        count += 1
        for p in item["四柱"]:
            index.setdefault(_compact(p), set()).add(item["例号"])
    return {"摘记数": count, "同盘待核": {p: sorted(ids) for p, ids in index.items() if len(ids) > 1},
            "说明": "同盘只提示回查来源。未自动合并，也不能从条数推算独立人数。"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="cmd", required=True)
    cmds.add_parser("find", help="全文检索主题和摘记").add_argument("terms", nargs="+")
    cmds.add_parser("show", help="查阅一条完整摘记").add_argument("identifier")
    cmds.add_parser("overlap", help="列出同四柱的摘记，供复核来源")
    cmds.add_parser("liang", help="据梁氏《子平基础概要》并查取格与强弱依据").add_argument(
        "pillars", nargs=4, metavar="柱")
    lu = cmds.add_parser("lu", help="从日干循禄并分别查运岁")
    lu.add_argument("pillars", nargs=4, metavar="柱")
    lu.add_argument("--luck", help="大运干支")
    lu.add_argument("--year", help="流年干支")
    ages = cmds.add_parser("ages", help="比较流年与小运条件对应的虚岁")
    ages.add_argument("birth_year", help="年柱")
    ages.add_argument("birth_hour", help="时柱")
    ages.add_argument("gender", choices=("M", "F"))
    ages.add_argument("annual", help="流年的干、支或整柱")
    ages.add_argument("minor", help="小运的干、支或整柱")
    a = parser.parse_args(argv)
    try:
        if a.cmd == "liang":
            result = liang_basics(a.pillars)
        elif a.cmd == "lu":
            result = lu_trace(a.pillars, a.luck, a.year)
        elif a.cmd == "ages":
            result = age_overlap(a.birth_year, a.birth_hour, a.gender, a.annual, a.minor)
        elif a.cmd == "find":
            result = find(a.terms)
        elif a.cmd == "show":
            result = next((x for x in cases() if x["例号"].casefold() == a.identifier.casefold()), None)
            if not result:
                parser.error("未找到该例，请用完整例号，如 R59/D2")
        else:
            result = overlap()
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
