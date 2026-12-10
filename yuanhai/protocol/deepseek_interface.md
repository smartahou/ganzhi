# DeepSeek 协作接口协议 v1（渊海子平专项）

> 分工：本方（知识库/算法/引擎/测试/协议）产出机器可读输出；DeepSeek 只**消费**协议输出做可视化与页面交互，**不回写** KB。
> 协议先行：任何引擎/数据结构变更同步更新本文件与 `sample_report.json`、`sample_case_report.json`。

## 1. 调用入口

```python
from yuanhai.engine import engine

# A. 由出生时间排盘（历法 + 起运）
report = engine.analyze(
    y, m, d, hour, minute=0,
    gender="M",            # "M"/"F"
    name="示例",
    liunian_year=2026,     # 可选，给定则计算流年与大运步
    late_zi_shift=True,    # 子初换日（通行口径，报告内标注）
    dayun_count=10,
)

# B. 由给定四柱回推（原典命例；不排历、不起运）
report = engine.analyze_pillars(
    "辛丑", "乙未", "乙卯", "丙子",
    gender="M",
    liunian_ganzhi="丙午",       # 可选
    dayun_ganzhi="甲午",         # 可选（命例给定之大运）
)
```

输出均为 **纯 JSON 可序列化** 的 `dict`。示例见同目录 `sample_report.json`、`sample_case_report.json`。

## 2. 顶层结构

| 键 | 含义 |
|----|------|
| `meta` | 引擎版本、KB 批次、免责声明（必须原样展示于页面底部） |
| `input` | 输入回显（命例模式含历法口径 `conventions`、`jie_ctx`） |
| `chart` | 四柱、十神、藏干、五行分布、制化候选、阳刃、`static` 静态分析 |
| `dayun` | 起运、十步大运、当年大运步（仅 `analyze`） |
| `rules` | **核心**：逐规则 trace（见 §3） |
| `conclusions` | 触发的规则结论汇总 |
| `conflicts` | 冲突裁决（原文内部两说并列处） |
| `unresolved` | 未决/挂起清单（为何未计算） |
| `citations` | 本次用到的 passage_id / algorithm_id / KB 文件 |

## 3. 规则 trace（`rules[]`）——渲染重点

```jsonc
{
  "rule_id": "R-SS-01",
  "name": "十神结构诊断（伤官/官杀/七杀/成败）",
  "algorithm_ids": ["YH-A-010","YH-A-011","YH-A-012","YH-A-013","YH-A-015"],
  "passage_ids": ["YH-P-013","YH-P-018", "..."],
  "status": "triggered",          // 见 §4
  "inputs": {"日主": "乙"},
  "checks": [                     // 推演过程：为何触发/未触发
    {"desc": "伤官见官", "result": "伤官与正官并见（原文主凶；五行诗诀有例外）", "evidence": "YH-P-013"},
    {"desc": "官杀诊断", "result": "纯杀：正官0、七杀2（合计2）；未及太过阈值", "evidence": "YH-P-018/021/022"}
  ],
  "conclusion": "十神结构：纯杀；七杀制伏要素3项；提示：财印并见、食枭（倒食）并见……",
  "citations": [{"passage_id": "YH-P-022", "quote": "官星要纯，不要杂……混杂为杀，以伤其身。"}],
  "conflicts": [],
  "notes": "本规则只做结构共存判定，不落身旺衰/富贵贫贱/生死结论。"
}
```

**渲染要求（DeepSeek）：**
- 每条规则须同时展示 `conclusion` 与 `checks`（过程可追溯）；
- `citations` 的 `passage_id` 应链到 KB 篇章卡（原文 + 出处），实现“判断→原典”双向引用；
- `conflicts` 非空时，并列展示两说，**不得**替研究者裁决；
- `status=blocked/skipped` 时展示 `checks` 中的“未执行原因”（例：月令司权因底本讹文挂起）。

## 4. `status` 词表（渲染色建议）

| status | 含义 | 建议色 |
|--------|------|--------|
| `triggered` | 规则触发并给出结论 | 主色/实心 |
| `not_triggered` | 检索后确认未触发 | 灰 |
| `indeterminate` | 触发但存在并列读法/欠定 | 琥珀 |
| `conflict` | 命中原文内部矛盾，并列两说 | 红边/双栏 |
| `blocked` | 因底本讹文/缺篇挂起，不计算 | 灰虚线 |
| `skipped` | 缺输入（如未给流年） | 极淡 |

## 5. `chart.static` 静态分析层（P2）

```jsonc
"static": {
  "profile": {"counts": {"偏官": {"stem":1,"hidden":1,"total":2}, "...": {}}, "positions": {...}, "category": {...}},
  "officer": {"正官":0,"七杀":2,"正官可见":false,"七杀可见":true,"官星可见":true},
  "shang": {"伤官存在":true,"伤官见官":false,"伤尽_口径去正官":true,"伤尽_口径去官杀":false,
            "见财":true,"伤官五行分区":"木火伤官"},
  "mix": {"正官":0,"七杀":2,"官杀合计":2,"分类":"纯杀","混杂":false,"太过候选":false,"阈值":3},
  "sha": {"七杀存在":true,"制伏要素":["食伤制杀","印化杀","合杀（贪合忘杀）"],"制伏数":3,
          "忌神":["财生杀（忌）"],"制伏过度提示":true},
  "hints": {"hints":[{"kind":"tension","name":"财印并见","detail":"...","passages":["YH-P-016","YH-P-023"]}]}
}
```

渲染建议：`profile.counts` → 十神分布环/条；`mix` → 官杀纯杂徽标；`sha.制伏要素` → 要素标签；`hints` → 张力/吉配卡片（`kind` 区分 tension/auspicious/dual）。

## 6. 证据层级（每条 KB claim 标注，可选择性展示）

| 标记 | 含义 |
|------|------|
| `原文` | 底本字面明示 |
| `推导` | 依原文文意推出的推论，可争议 |
| `归纳` | 研究者对多段原文的归纳 |
| `假说` | 原创假说（明确标注，不与原文混同） |
| `通行` | 非本书原文的历法/排盘常识（如五虎遁、顺逆起运），仅作计算基础 |

## 7. 稳定性与版本

- 引擎 `meta.version` 与协议 v1 对应；字段**只增不改**，破坏性变更升 v2 并保留旧样例；
- `rule_id`、`passage_id`（YH-P-###）、`algorithm_id`（YH-A-###）、`case_id`（C-YH-###）为**稳定主键**，页面路由可直接用；
- 命例复推**只复现推理要素，不复现结论**；页面不得把古人断语渲染成引擎的确定性预测。

## 8. 尚未接入（勿在页面伪造）

- 月令司权（人元用事日数）——底本讹文，`blocked`；
- 神煞大部（天乙贵人、驿马、空亡、桃花、孤辰寡宿等）——底本缺篇；
- 合局（三合/半合/拱合）判据——底本未见完整篇；
- 旺衰定量阈值——原文未给，当前为启发式（推导层）；
- 岁运冲克吉凶两说——`YH-P-008` 内部矛盾，`conflict` 并列。

## 9. 外部对照数据结构（v1.1 增补，向后兼容）

为第二轮“外部成果对照”新增只读数据结构，**不改变** v1 既有引擎报告字段（只增不改）。
对照库位于 `yuanhai/comparison/`，DeepSeek 侧**只读消费、不回写、不混入引擎规则**：

- `comparison/externals.json`（schema `yuanhai-comparison-externals/1`）：外部项目档案
  （来源典籍、取得材料、不可访问部分、关键算法、与我方印证/分歧、证据等级）。
- `comparison/divergences.json`（schema `yuanhai-comparison-divergences/1`）：逐条分歧记录，
  字段：`topic / related / mine{claim,citations} / theirs{claim,source} / same_input /
  different_output / cause / adjudication / impact`。
- `adjudication` 取值：`双方皆可`｜`我方修正`｜`他方可疑`｜`暂无法确定`｜`后世对照不入规则`。

纪律（与 §7 一致并强调）：
- 外部成果是**平等研究对象**，不以规模/声望/多数裁决；分歧回原典，不依对方裁。
- `他方可疑`/`后世对照不入规则` 的条目**禁止**进入《渊海子平》引擎结论；
  仅可作页面“对照层”展示，并须标 `source_tier=后世对照`。
- 新增 `source_tier` 词表（用于证据分层互鉴）：`原文 / 推导 / 归纳 / 假说 / 通行 / 后世对照`。
- 对照记录与 `<R2>` 内部张力研究（`docs/tension_study.md`）互引：机制假说标 `导出/假说`，
  不得因外部同样主张而降格为“规则”。

