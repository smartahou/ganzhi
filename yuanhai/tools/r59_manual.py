"""由核页摘记生成可按问题翻阅的读书册。"""
from pathlib import Path
import sys

from yuanhai.engine.reading_methods import METHODS
from yuanhai.tools.r55_freeze import DOCS
from yuanhai.tools.r59_read import cases

SECTIONS = [
    ("交往和成婚相隔哪一步", [
        ("B1","男方盘不见财，已有女友来问"),("B2","同一件事，女方真正问的是结婚"),
        ("S3","已经知道两次离婚，再去寻找流年")]),
    ("家里有钱，谁能用到这笔钱", [
        ("B4","父亲资助、受父亲影响和出钱照料父亲"),("D7","父职被用来取象，还能不能再作验证"),
        ("S1","几代贫困、失去祖产和外出谋生"),("S6","家底薄，后来能否自己起家")]),
    ("谁做事，谁决定，谁得到收益", [
        ("D1","出资少，是否一定没有决定权"),("D5","付出很多，报酬却取决于谁"),
        ("D6","经手公款与个人得财"),("D3","存款不多，原先的富裕说怎样修改")]),
    ("起业、守业和再起", [
        ("D4","销售大好的一年，股东撤资了"),("W1","损失到哪一步，还有没有本钱重来"),
        ("B3","当年要等，是否知道一共得等几年")]),
    ("任职、入学和人生选择", [
        ("S2","曾在边地、现任职级和将来升迁"),("D2","没有竞选，却被同行选为主席"),
        ("W2","读书、入学、登科和任职"),("S4","一封受挫的来信与后来出国"),
        ("S5","问寿数，答了童年逃学")]),
    ("行业已知以后，怎样取用", [
        ("D8","同一项目对读之一，月干已有壬水"),("D9","同一项目对读之二，原局无水再看运")]),
]

LINKS = {
    "W1":"[《滴天髓阐微·燥湿》对读文本](https://hexa.gavin.pub/mingli/ditiansui/30)",
    "W2":"[《滴天髓阐微·伤官》对读文本](https://taodial.com/zh-hans/learn/classics/di-tian-sui/read/022/)",
}


def render():
    source = {r["id"]:r for r in cases()}
    index = [k for _,batch in SECTIONS for k,_ in batch]
    if sorted(source)!=sorted(index):
        raise ValueError("书例与索引不符")
    out = ["# 从来意读命例　R59 读书册","",
           "按实际问题排读。每条将书中情节、讲者取法、资料限度和今人的追问分开。四柱一律按年月日时排列。纸页照书上页码，PDF 页自文件第一页起数。书中批语为意译，实录仍须读原页。","",
           "B1 与 B2 同一次问婚。D8 与 D9 是并列教学。W1 在 R56 已出现。D1、D2 为陆致极正文，D3、D4 为王永成附录，D5 至 D9 为戴理宏附录。","",
           "[研究结论](review_r59.md) · [机器可读摘记](../kb/supplemental/readings_r59.json) · [分项核对](r59_results.json)",""]
    for section,batch in SECTIONS:
        out.append("- "+section+"　"+"、".join("["+k+"](#"+k.lower()+")" for k,_ in batch))
    out.extend(["","## 可以从盘上直接查什么","",
                "表内只自动识别前提。同一条件可能出现于多盘，不能自动移植原例人生。问题按来意选用。","",
                "| 可查前提 | 原例 | 推论到哪里停 | 可追问 |","|---|---|---|---|"])
    for name,(ids,limit,question) in METHODS.items():
        refs = "、".join("["+k+"](#"+k.lower()+")" for k in ids.split())
        out.append("| "+" | ".join((name,refs,limit,question))+" |")
    for section,batch in SECTIONS:
        out.extend(["","## "+section])
        for k,title in batch:
            r = source[k]
            out.extend(["",'<a id="'+k.lower()+'"></a>',"",f"### {k}　{title}","",
                        "**"+"　".join(r["pillars"])+"**","",
                        r["book"]+"，纸 "+r["paper"]+"，PDF "+r["pdf"]+"。"+LINKS.get(k,""),"",
                        "**先知道什么**　"+r["known"],"","**原书怎样推**",""])
            out.extend(str(i)+". "+s for i,s in enumerate(r["reasoning"],1))
            out.extend(["","**书中遭际或设例**　"+r["story"],"","**证据限度**　"+r["evidence"],"",
                        "**从人情看**　"+r["insight"],"","**今天会追问**　"+r["check"]])
    return "\n".join(out)+"\n"


if __name__=="__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else DOCS/"r59_readings.md"
    path.write_bytes(render().encode("utf8"))
