"""R56 先定事再问是否具备条件。实验性结构比较，不对现实结果作断语。"""
from . import flow_destination as flow

START = {"家业":0, "仕途":3}


def chain(p, topic):
    if topic not in START:
        raise ValueError("仅试家业或仕途")
    cycle = flow._walk(flow.rel.ELEM_OF_GAN[p[2][0]],5)
    return flow._walk(cycle[START[topic]],3)


def trace(pillars, topic, luck, year=None):
    """按相生次序列出一组分工见证。撤支时不撤透干。"""
    p, extra = flow._prepare(pillars,luck,year,"分根")
    path = chain(p,topic)
    board = flow._board(p,extra,"分根")
    names = list(flow.PLACES)+["运","岁"]
    witness = flow._witnesses(board,path,False)
    exists = flow._states(witness)
    target = path[2] if topic=="家业" else path[0]
    simple = flow._states(flow._witnesses(board,target,False))
    missing = [el for el in path if not any(el in slot for slot in board)]
    return {"所问":topic, "三环":path, "作用":flow._label(p,path),
            "分工示例":[names[i]+(p+extra)[i][1] for i in min(witness.values(),default=())],
            "缺环":missing, "有各环但不能分位":not missing and not witness,
            "三环可行":flow._profile(exists), "仅看财官":flow._profile(simple)}


def profiles(pillars, topic, luck):
    other = {"家业":"仕途","仕途":"家业"}[topic]
    row = trace(pillars,topic,luck)
    return {"三环":row["三环可行"], "仅看财官":row["仅看财官"],
            "交换所问":trace(pillars,other,luck)["三环可行"]}
