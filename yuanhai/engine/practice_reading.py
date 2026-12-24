"""R57 跨书讲例的局部复原。无名四柱输入，不收事迹和原评，不计算吉凶分数。

财的出处、食伤的接续和运岁新到各算一次。实支与夹拱严格分开。
出处和复原边界见 docs/review_r57.md 及 kb/supplemental/readings_r57.json。
"""
from functools import lru_cache
from itertools import combinations

from . import canggan, experimental_r48, heju, relations as rel, shishen
from .zalun_rules import GAN_HE

PLACES = "年月日时"
PAIRS = {frozenset(x) for x in heju.LIUHE}
CLASH = {frozenset(x) for x in heju.LIUCHONG}
BRANCHES = canggan.ZHI


@lru_cache(maxsize=100)
def _role(dm, stem):
    r = shishen.ten_god(dm, stem)
    return r["name"], r["category"]


def _hidden(branch):
    return canggan.HIDDEN[branch]["derived_order"]


def _board(p):
    dm = p[2][0]
    out = []
    for pos,(stem,z) in zip(PLACES,p):
        for where,g in [(pos+"干",stem)]+[(pos+"支"+z+"藏",x) for x in _hidden(z)]:
            if where=="日干":
                continue
            name,cat = _role(dm,g)
            out.append((where+g,g,name,cat))
    return out


def _select(nodes, category=None, role=None, positions=PLACES, shown=None):
    return [label for label,g,name,cat in nodes if label[0] in positions
            and (category is None or cat==category) and (role is None or name==role)
            and (shown is None or (label[1]=="干")==shown)]


def _month(p, nodes):
    month = p[1][1]
    roots = _select(nodes,"财",positions="月",shown=False)
    visible = _select(nodes,"财",shown=True)
    exact = [x for x in visible if x[-1] in _hidden(month)]
    # 同类不等于同干。月本气为财但没有透出也单列，不能以透干代替全部月令关系。
    return {"月支藏财":roots, "月本气为财":bool(roots and roots[0][-1]==_hidden(month)[0]),
            "财透":visible, "各支所藏财":_select(nodes,"财",shown=False), "月藏财同干透":exact,
            "月藏财仅同类透":[x for x in visible if roots and x not in exact]}


def _segments(p, nodes):
    """复原陆氏例65的分段，不把书中的年龄线移植到新盘。"""
    first = _select(nodes,role="偏印",positions="年月")
    eaten = _select(nodes,role="食神",positions="年月",shown=True)
    source = _select(nodes,"食伤",positions="日时")
    target = _select(nodes,"财",positions="日时")
    vault = _select(nodes,"财",positions="日",shown=False)
    last = _select(nodes,"财",positions="时",shown=True)
    links = {"前段偏印":first,"前段明食神":eaten,
             "后段食伤":source,"后段财":target,
             "日藏财与时财同干":[g for g in last if g[-1] in _hidden(p[2][1])],
             "日藏财与时财仅同类":[g for g in last if vault and g[-1] not in _hidden(p[2][1])]}
    # 仅读出与例65相似的窄组合，不能由同支的两个藏干自动断成先阻后通。
    links["前受制后另有来路"] = bool(first and eaten and last and
                                   _select(nodes,"食伤",positions="日",shown=False))
    return links


def _arch(p):
    """仅取两册讲堂用到的相邻同干夹一支及三合两端拱中神。"""
    present = {z for _,z in p}
    out = []
    for i,(a,b) in enumerate(zip(p,p[1:])):
        if a[0]!=b[0]:
            continue
        for first,mid,last in heju.SANHE:
            if {first,last}=={a[1],b[1]} and mid not in present:
                out.append({"两柱":PLACES[i:i+2],"夹支":mid,"来源":"三合拱中"})
        u,v = BRANCHES.index(a[1]), BRANCHES.index(b[1])
        if (v-u)%12 not in (2,10):
            continue
        z = BRANCHES[(u+(1 if (v-u)%12==2 else -1))%12]
        if z not in present:
            out.append({"两柱":PLACES[i:i+2],"夹支":z,"来源":"隔位夹支"})
    return out


def _formations(branches, wealth):
    # 只说支齐，不说一定化局。
    return ["".join(group)+kind for kind,table in (("三合",heju.SANHE),("三会",heju.SANHUI))
            for group,element in table.items() if element==wealth and set(group)<=branches]


def _touch(p, gz):
    both,clashes = [],[]
    for pos,(g,z) in zip(PLACES,p):
        pair = frozenset((gz[1],z))
        if pair in PAIRS and GAN_HE[g]==gz[0]:
            both.append(pos+g+z)
        if pair in CLASH:
            clashes.append(pos+g+z)
    return both,clashes


def _phase(p, luck, year, arches):
    dm = p[2][0]
    wealth = rel.KE[rel.ELEM_OF_GAN[dm]]
    z = p[2][1]
    bank = next((g[2] for g,e in heju.SANHE.items() if e==wealth),None)
    # 三合末支仅涵盖木火金水，土财不擅定墓库。
    hidden_money = [g for g in _hidden(z) if _role(dm,g)[1]=="财"]
    actual = {b for _,b in p}
    virtual = {x["夹支"] for x in arches}
    rows = []
    for slot,gz in (("原局",None),("大运",luck),("流年",year)):
        if slot!="原局" and not gz:
            continue
        before = _formations(actual,wealth)
        if gz:
            actual.add(gz[1])
        real = _formations(actual,wealth)
        possible = _formations(actual|virtual,wealth)
        row = {"层":slot,"财局实支齐":real,"须借夹支才齐":[x for x in possible if x not in real]}
        if gz:
            name,cat = _role(dm,gz[0])
            both,clash = _touch(p,gz)
            row.update({"干支":gz,"干的十神":name,"天合地合":both,"冲原支":clash,
                        "干合原位":[pos+g for pos,(g,_) in zip(PLACES,p) if GAN_HE[g]==gz[0]],
                        "同干原透":[pos+g for pos,(g,_) in zip(PLACES,p)
                                  if pos!="日" and g==gz[0]],
                        "引出月藏财":cat=="财" and gz[0] in _hidden(p[1][1]),
                        "冲所夹支":sorted(x for x in virtual-actual if frozenset((x,gz[1])) in CLASH),
                        "本层新齐":[x for x in real if x not in before],
                        "引出日藏财":gz[0] in hidden_money,
                        "冲日支财库":z==bank and frozenset((z,gz[1])) in CLASH,
                        "重见原局冲日支之字":gz[1] in {b for _,b in p}
                                      and frozenset((z,gz[1])) in CLASH})
        rows.append(row)
    return {"财五行":wealth, "财库候选":bank,"日支藏财干":hidden_money, "层次":rows}


def _retention(p, nodes, arches):
    """梁讲堂例四的定位，以及《概要》财格论的复核条件，保留原冲。"""
    branches = {z for _,z in p}
    implied = branches | {v["夹支"] for v in arches}
    dm = p[2][0]
    impacts = []
    for i,j in combinations(range(4),2):
        if frozenset((p[i][1],p[j][1])) not in CLASH:
            continue
        for k,l in ((i,j),(j,i)):
            if k==2:
                continue
            g,z = p[k]
            name,category = _role(dm,g)
            if name=="比肩" and _role(dm,_hidden(z)[0])[1]=="财":
                question = "款项未到时是否已经承诺支出或分配"
            elif category=="财":
                question = "款项到账后是否另有支出或转手"
            else:
                continue
            impacts.append({"坐处":PLACES[k]+p[k],"受冲于":PLACES[l]+p[l],"先问":question})
    support = {}
    for name,element in (("食伤",rel.SHENG[rel.ELEM_OF_GAN[dm]]),
                         ("官杀",next(g for g,e in rel.KE.items() if e==rel.ELEM_OF_GAN[dm]))):
        real = _formations(branches,element)
        support[name] = {"明干":_select(nodes,name,shown=True),"实支齐":real,
                         "借夹才齐":[s for s in _formations(implied,element) if s not in real]}
    return {"收支待核":impacts, "财格中比劫的复核条件":support,
            "适用域":"若另已立财格，才查食伤能否转生、官杀能否约束。见字未定有效，借夹不作实支。"}


def _advice(month, sections, phase, retention, source, peer, seal):
    notes = []
    if month["月藏财同干透"]:
        notes.append("月支所藏的财也在天干出现。接着查财从何来、靠谁承接。")
    elif month["月支藏财"]:
        notes.append("月中有财，先分清藏支和透干，不能因没有同干透出就排除财。")
    elif source and (month["财透"] or month["各支所藏财"]):
        notes.append("月中未见财，另查食伤生财的条件。")
    else:
        notes.append("月令这一条还不足以说明收入来源。")
    if not month["财透"] and month["各支所藏财"]:
        notes.append("财不在天干，地支仍有藏财。不能从未透推出没有收入。")
    if sections["前受制后另有来路"]:
        notes.append("年月偏印与食神并见，日支另有食伤可生时财。先查做事方式是否改变，转折年龄待核。")
    if peer and month["财透"]:
        notes.append("比劫和财同时外露。要分清同伴提供助力还是参与分配。")
    asked = set()
    for check in retention["收支待核"]:
        if check["先问"] in asked:
            continue
        asked.add(check["先问"])
        notes.append(check["坐处"]+"与"+check["受冲于"]+"相冲。先问"+check["先问"]+"。")
    if seal and source:
        notes.append("印与食伤并见，要查学习和制度是支持产出还是限制发挥。")
    for row in phase["层次"][1:]:
        prefix = row["层"]+row["干支"]
        if row["引出月藏财"]:
            notes.append(prefix+"见月支所藏的同一财干。原有资源有没有变成有明确条件的收入机会？")
        if row["干的十神"] in ("食神","伤官") and row["同干原透"]:
            notes.append(prefix+"重见原来外露的"+row["干的十神"]+"。核对原有技能或产出是否再次被需要。")
        if row["重见原局冲日支之字"]:
            notes.append(prefix+"重现原有的日支冲，须先区分旧问题反复和新变化。")
        if row["本层新齐"]:
            notes.append(prefix+"补齐财局的实支。还要查原有渠道是否能用。")
        if row["冲日支财库"] and row["引出日藏财"]:
            notes.append(prefix+"冲日支财库，库中财干同到。先查资源何时可动用。")
        if row["须借夹支才齐"]:
            notes.append(prefix+"涉及夹拱。去掉借来的支，财局条件就不齐。")
        if row["天合地合"]:
            notes.append(prefix+"与"+"、".join(row["天合地合"])+"干支皆合。需问是短期变化还是长期转向。")
    return notes


def read(pillars, luck=None, year=None):
    """入参为干支，不按题名、作者、生平或原判选法。每项保存可查的位置。"""
    p = tuple(pillars)
    experimental_r48._check(p,luck,year)
    nodes = _board(p)
    month,sections,arches = _month(p,nodes),_segments(p,nodes),_arch(p)
    phase = _phase(p,luck,year,arches)
    retention = _retention(p,nodes,arches)
    source = _select(nodes,"食伤")
    peer = _select(nodes,"比劫",shown=True)
    seal = _select(nodes,"印",shown=True)
    return {"身份":"跨书实验，只复原讲例中可以明确定位的步骤。",
            "四柱":list(p),"先问":"所问是靠什么取得收入、能留多少，还是事业何时转向？",
            "财从何出":month, "生财与牵制":{"食伤":source,"透印":seal,"透比劫":peer,
                                       "与日干同类的支中根":_select(nodes,"比劫",shown=False)},
            "分段另读":sections, "夹拱假设":arches, "运岁复查":phase,
            "到手前后":retention, "待核":_advice(month,sections,phase,retention,source,peer,seal),
            "止于":"只列关系与可追问的变化。未定强弱、成化与制化程度，不能据此锁定职业、金额或必然遭遇。"}


def career(pillars, steps):
    """按原序列出每一步运与四柱的合、冲。保留先后，不能由一次双合直接推出事业。"""
    p = tuple(pillars)
    experimental_r48._check(p,None,None)
    result = []
    for gz in steps:
        if not gz:
            raise ValueError("缺运柱")
        experimental_r48._check(p,gz,None)
        both,clash = _touch(p,gz)
        result.append({"运":gz,"天合地合":both,"冲原支":clash})
    return result
