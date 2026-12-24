"""R58 遮页试读。按首个有根据的分歧开口。只接收结构和来意，不读教材或反馈。"""
from . import experimental_r50, practice_reading as pr

CODES = {"A":"身与承载", "B":"格局与制救", "C":"寒暖燥湿", "D":"职业与财源",
         "E":"合作与留财", "F":"运年与阶段", "G":"处境与校时", "H":"其他"}
TOPICS = ("财路","事业","取用","综合")

# 第一项是假设。下列问法为现代重建，不能当作讲者原话或当事人事实。
PROBES = {
    "转折": ("F","变化集中于这一段","与原来相比，职责、客户或结算办法确实是在这一段才改变的吗？",
           "同一情形一直存在，撤回新转折，回查长期条件"),
    "先分": ("E","收入未到已有承诺","拿最近一笔来说，收款之前是否已指定了分给谁或用于何处？",
           "没有事先安排，撤回预分说，再分未收和收到后支用"),
    "后支": ("E","到账后另有支出","这笔钱是否先实际入账，后来才用于其他地方？",
           "从未到账，撤回支出说，先问有没有已经确认的应收款"),
    "换路": ("F","前后的谋生办法不同","有无一次原有本领受限，后来换了交付方式或收入来源的经历？",
           "一直是同一做法，撤回换路说，不指定转折年龄"),
    "承载": ("A","有机会但缺接手条件","最近一次，是否已经有人给出明确机会，却因时间、人手或权限没接住？",
           "机会本身尚未落实，不能解释为接不住"),
    "气候": ("C","先查调候能否改变原有作用","同一种本领在换过工作环境后，能发挥的部分有没有明显不同？",
           "换环境前后表现相同，撤回环境限制的类比，不据此裁定调候"),
    "制救": ("B","外部要求与自身做法相互牵制","是否有一项本来可交付的成果，因权限、规则或审核要求而停下？",
           "没有这样的约束，撤回阻滞说，另查成果是否已有使用者"),
    "格局": ("B","月令所见能否主事","把最显眼的身份拿掉，实际支撑你日常工作的仍是同一项职责吗？",
           "若实际另有所靠，撤回以显职为主的类比"),
    "分配": ("E","共同做事与收益分配有别","最近这件事是否由多人共同完成，而且收益还需要另外分配？",
           "独自完成且自己结算，撤回共同分配说"),
    "来源": ("D","成果能否直接换回收入","主要报酬是否随交付的作品、服务或成交而变化？",
           "报酬按固定职责取得，撤回成果直接计价的类比"),
    "职责": ("D","先分职位和实权","这次变化中，你能自主决定的事项有没有随职称或岗位一起增加？",
           "若只变了名义，撤回实权扩大的解释"),
}


def _candidate(key, evidence):
    code, idea, question, reject = PROBES[key]
    return {"代号":code, "切入":CODES[code], "分歧":key, "根据":evidence,
            "试想":idea, "先问":question, "撤回条件":reject}


def _options(p, ask, r):
    for row in reversed(r["运岁复查"]["层次"][1:]):
        hints = list(row["天合地合"]) + list(row["本层新齐"])
        if row["冲日支财库"] and row["引出日藏财"]:
            hints.append("冲日库且库中财干同到")
        if row["引出月藏财"] and not row["同干原透"]:
            hints.append("月藏财干新透")
        if hints:
            yield "转折", [row["层"]+row["干支"]]+hints
    if ask in ("财路","综合"):
        for x in r["到手前后"]["收支待核"]:
            key = "先分" if pr._role(p[2][0],x["坐处"][1])[0]=="比肩" else "后支"
            yield key, [x["坐处"],"冲"+x["受冲于"]]
    s = r["分段另读"]
    if s["前受制后另有来路"]:
        yield "换路", s["前段偏印"]+s["前段明食神"]+s["后段食伤"]+s["后段财"]
    dm = p[2][0]
    month = p[1][1]
    positions = r["生财与牵制"]
    wealth = r["财从何出"]
    stems = [pos+g for pos,(g,z) in zip("年月日时",p) if pos!="日"]
    roots = positions["与日干同类的支中根"]
    official = [x for x in stems if pr._role(dm,x[-1])[1]=="官杀"]
    exposed = [x for x in positions["食伤"] if x[1]=="干"]
    emerge = [x for x in stems if x[-1] in pr._hidden(month)]
    if not roots and (official or wealth["财透"]):
        yield "承载", [dm+"日四支未见同类藏干"]+official+wealth["财透"]
    climate = experimental_r50.season(p)
    if climate and not any(pr.rel.ELEM_OF_GAN[g]==climate[1] for g,z in p):
        yield "气候", [month+"月",climate[0],"四干不见"+climate[1]]
    if official and (exposed or positions["透印"]):
        yield "制救", official+exposed+positions["透印"]
    if ask=="财路" and positions["透比劫"] and wealth["财透"]:
        yield "分配", positions["透比劫"]+wealth["财透"]
    if emerge and (ask in ("取用","综合") or len(emerge)>1):
        yield "格局", [month+"月藏干外见"]+emerge
    if ask=="事业" and official:
        yield "职责", official
    if ask=="取用":
        yield "承载", [dm+"日"]+(roots or ["四支未见同类藏干"])
    if positions["食伤"] or wealth["财透"] or wealth["各支所藏财"]:
        yield "来源", positions["食伤"]+wealth["财透"]+wealth["各支所藏财"]
    yield "格局", [dm+"日",month+"月",pr._hidden(month)[0]+"为月支本气"]
    yield "承载", [dm+"日"]+(roots or ["四支未见同类藏干"])


def propose(pillars, ask="综合", luck=None, year=None):
    if ask not in TOPICS:
        raise ValueError("未知来意")
    p = tuple(pillars)
    board = pr.read(p,luck,year)
    choices = []
    for key, support in _options(p,ask,board):
        if not choices or PROBES[key][0]!=choices[0]["代号"]:
            choices.append(_candidate(key,support))
        if len(choices)==2:
            break
    return {"首项":choices[0],"另解":choices[1]}
