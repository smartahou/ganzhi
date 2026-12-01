# -*- coding: utf-8 -*-
"""
生成可双击打开的单文件网页 index.html (数据探索视图)

- 读取 events.sample.json, 把数据内嵌进 HTML, 不需要服务器/联网
- 年干支、日干支分布, 六十甲子热力格, 筛选, 事件详情
- 仅用于查看/检查数据, 不是最终产品前端

运行: python tools/build_viewer.py
"""

import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA = os.path.join(ROOT, "events.sample.json")
OUT = os.path.join(ROOT, "index.html")

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<link rel="icon" href="data:,">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>历史干支实验室 · 数据视图</title>
<style>
  :root {
    --bg: #0e1014;
    --panel: #161920;
    --panel2: #1c2029;
    --line: #2a2f3a;
    --text: #e9e4d8;
    --muted: #9aa0ab;
    --gold: #c9a86a;
    --gold-dim: #8a744a;
    --red: #c06a5e;
    --green: #6f9f7a;
    --blue: #6d8fb5;
  }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; background: var(--bg); color: var(--text); }
  body {
    font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans SC", system-ui, sans-serif;
    font-size: 14px;
    line-height: 1.6;
  }
  h1, h2, h3, .serif { font-family: "Noto Serif SC", "Source Han Serif SC", "Songti SC", STSong, SimSun, serif; }
  a { color: var(--gold); text-decoration: none; }
  a:hover { text-decoration: underline; }

  .wrap { max-width: 1280px; margin: 0 auto; padding: 28px 20px 60px; }

  header { border-bottom: 1px solid var(--line); padding-bottom: 18px; margin-bottom: 22px; }
  .title-row { display: flex; align-items: baseline; gap: 14px; flex-wrap: wrap; }
  h1 { font-size: 26px; margin: 0; letter-spacing: 2px; color: var(--gold); font-weight: 600; }
  .subtitle { color: var(--muted); font-size: 13px; }
  .meta-line { margin-top: 6px; color: var(--muted); font-size: 12px; }
  .notice {
    margin-top: 14px; padding: 10px 14px; border: 1px dashed var(--gold-dim);
    background: rgba(201,168,106,.06); border-radius: 6px; font-size: 12.5px; color: #d6cbb4;
  }

  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin: 20px 0; }
  .card { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 12px 14px; }
  .card .k { color: var(--muted); font-size: 12px; }
  .card .v { font-size: 24px; color: var(--gold); font-family: "Noto Serif SC", "Songti SC", SimSun, serif; }
  .card .v small { font-size: 12px; color: var(--muted); margin-left: 4px; }

  .filters {
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
    background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 12px 14px;
  }
  .filters label { color: var(--muted); font-size: 12px; margin-right: 4px; }
  select, input[type=search] {
    background: var(--panel2); color: var(--text); border: 1px solid var(--line);
    border-radius: 6px; padding: 5px 8px; font-size: 13px; outline: none;
  }
  select:focus, input[type=search]:focus { border-color: var(--gold-dim); }
  input[type=search] { min-width: 200px; }
  button.ghost {
    background: transparent; color: var(--muted); border: 1px solid var(--line);
    border-radius: 6px; padding: 5px 10px; cursor: pointer; font-size: 12px;
  }
  button.ghost:hover { color: var(--gold); border-color: var(--gold-dim); }
  .export-box { display: inline-flex; gap: 6px; align-self: center; }
  .export-box button { white-space: nowrap; }
  .filter-state { margin-left: auto; color: var(--muted); font-size: 12px; }
  .filter-state b { color: var(--gold); font-weight: 600; }
  .mode-tabs { display: inline-flex; border: 1px solid var(--line); border-radius: 6px; overflow: hidden; }
  .mode-tabs button { background: transparent; color: var(--muted); border: 0; padding: 5px 10px; font-size: 12px; cursor: pointer; }
  .mode-tabs button.on { background: var(--gold); color: #14120c; }
  th[data-sort] { cursor: pointer; user-select: none; }
  th[data-sort]:hover { color: var(--gold); }
  .sort-mark { color: var(--gold); font-weight: 700; }
  .card.subdued .v { font-size: 18px; color: #b7ae9a; }
  .user-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; color: var(--muted); font-size: 13px; }

  section { margin-top: 26px; }
  .sec-head { display: flex; align-items: baseline; gap: 12px; flex-wrap: wrap; margin-bottom: 10px; }
  h2 { font-size: 17px; margin: 0; color: #d9d3c5; font-weight: 600; letter-spacing: 1px; }
  .sec-head .hint { color: var(--muted); font-size: 12px; }
  .dim-tabs { display: inline-flex; border: 1px solid var(--line); border-radius: 6px; overflow: hidden; }
  .dim-tabs button {
    background: transparent; color: var(--muted); border: 0; padding: 4px 12px;
    font-size: 12px; cursor: pointer;
  }
  .dim-tabs button.on { background: var(--gold); color: #14120c; }
  .dim-tabs button:focus-visible { outline: 1px solid var(--gold-dim); }

  .charts { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
  @media (max-width: 900px) { .charts { grid-template-columns: 1fr; } }
  .chart-panel { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 14px; }
  .chart-title { color: var(--muted); font-size: 12px; margin-bottom: 10px; }
  .bar-row { display: flex; align-items: center; gap: 8px; margin: 4px 0; cursor: pointer; border-radius: 4px; padding: 1px 2px; }
  .bar-row:hover { background: rgba(201,168,106,.06); }
  .bar-row:focus-visible { outline: 1px solid var(--gold-dim); }
  .bar-row.active { background: rgba(201,168,106,.14); outline: 1px solid var(--gold-dim); }
  .bar-label { width: 28px; text-align: center; color: #cfc8b8; font-family: "Noto Serif SC", SimSun, serif; font-size: 13px; flex: none; }
  .bar-track { flex: 1; height: 12px; background: rgba(255,255,255,.04); border-radius: 3px; overflow: hidden; display: flex; }
  .bar-track .seg { height: 100%; }
  .bar-track .seg:last-child { border-radius: 0 3px 3px 0; }
  .seg.pos { background: var(--green); }
  .seg.neg { background: var(--red); }
  .seg.mid { background: #6a7280; }
  .bar-count { width: 54px; text-align: right; color: var(--muted); font-size: 12px; flex: none; }
  .legend { display: flex; gap: 14px; color: var(--muted); font-size: 11.5px; margin-top: 10px; }
  .dot { display: inline-block; width: 8px; height: 8px; border-radius: 2px; margin-right: 4px; }

  .grid60 { display: grid; grid-template-columns: repeat(10, 1fr); gap: 4px; }
  .cell {
    text-align: center; padding: 5px 2px; border-radius: 4px; font-size: 11.5px;
    border: 1px solid var(--line); cursor: pointer; color: #cfc8b8;
    font-family: "Noto Serif SC", SimSun, serif; user-select: none;
  }
  .cell:hover { border-color: var(--gold-dim); }
  .cell:focus-visible { outline: 1px solid var(--gold-dim); }
  .cell.active { outline: 1px solid var(--gold); background: rgba(201,168,106,.18); }
  .cell .n { display: block; font-size: 10px; color: var(--muted); font-family: system-ui, sans-serif; }

  .table-wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: 8px; }
  table { width: 100%; border-collapse: collapse; background: var(--panel); }
  th, td { padding: 8px 10px; border-bottom: 1px solid var(--line); text-align: left; font-size: 13px; white-space: nowrap; }
  th { background: var(--panel2); color: var(--muted); font-weight: 500; font-size: 12px; position: sticky; top: 0; }
  tbody tr { cursor: pointer; }
  tbody tr:hover { background: rgba(201,168,106,.06); }
  tbody tr:focus-visible { outline: 1px solid var(--gold-dim); outline-offset: -1px; }
  td.name { white-space: normal; min-width: 240px; }
  td.name .sub { color: var(--muted); font-size: 11.5px; }
  .tag { display: inline-block; padding: 1px 6px; border-radius: 3px; font-size: 11px; border: 1px solid var(--line); color: var(--muted); margin-left: 6px; }
  .grade { font-weight: 600; }
  .grade.A { color: var(--gold); }
  .grade.B { color: var(--blue); }
  .grade.C { color: var(--red); }
  .score { display: inline-block; min-width: 34px; text-align: center; border-radius: 3px; padding: 0 6px; font-size: 12px; }
  .score.s2 { background: rgba(111,159,122,.25); color: #a9d2b1; }
  .score.s1 { background: rgba(111,159,122,.12); color: #9cc3a4; }
  .score.s0 { background: rgba(120,128,140,.18); color: #b9c0ca; }
  .score.sm1 { background: rgba(192,106,94,.15); color: #d8a29a; }
  .score.sm2 { background: rgba(192,106,94,.28); color: #e2aca4; }
  .score.snull { background: transparent; color: var(--muted); border: 1px dashed var(--line); }
  .th-sub { display: block; color: var(--muted); font-size: 10px; font-weight: 400; white-space: nowrap; }
  .three-mini { display: inline-flex; flex-direction: column; gap: 0; white-space: nowrap; line-height: 1.45; font-size: 11.5px; }
  .tm-dir { font-weight: 600; }
  .tm-dir.neg { color: var(--red); }
  .tm-dir.pos { color: var(--green); }
  .tm-dir.neu { color: var(--muted); }
  .tm-sub { color: var(--muted); font-size: 10px; }
  .tm-sub b { color: #d9d3c5; font-weight: 500; font-family: var(--mono); }
  .tm-sub .unknown { color: var(--muted); border-bottom: 1px dashed var(--line); }
  .tm-k { color: var(--muted); font-size: 10.5px; }
  .tm-v { color: #d9d3c5; font-family: var(--mono); }
  .tm-v.unknown { color: var(--muted); border-bottom: 1px dashed var(--line); }
  .three-none { color: var(--muted); }
  .three-mobile { display: none; }
  .tm-label { color: var(--faint); font-size: 9.5px; margin-right: 3px; }
  @media (max-width: 720px) {
    .three-col { display: none; }
    .three-mobile { display: inline-flex; align-items: center; gap: 2px; margin-top: 3px; }
    .three-mobile .tm-dir { font-size: 12.5px; }
    .three-mobile .tm-sub { font-size: 10.5px; }
  }
  .seg.unrev { background: #454c5b; }
  .gz { font-family: "Noto Serif SC", SimSun, serif; }
  .empty { padding: 30px; text-align: center; color: var(--muted); }

  /* modal */
  .overlay {
    position: fixed; inset: 0; background: rgba(0,0,0,.66); display: none;
    align-items: flex-start; justify-content: center; padding: 40px 16px; z-index: 50; overflow-y: auto;
  }
  .overlay.on { display: flex; }
  .modal {
    width: 100%; max-width: 760px; background: var(--panel); border: 1px solid var(--gold-dim);
    border-radius: 10px; padding: 22px 24px; position: relative;
  }
  .modal h3 { margin: 0 0 4px; font-size: 20px; color: var(--gold); letter-spacing: 1px; }
  .modal .close {
    position: absolute; top: 12px; right: 14px; background: transparent; border: 0;
    color: var(--muted); font-size: 20px; cursor: pointer;
  }
  .modal .close:hover { color: var(--gold); }
  .kv { display: grid; grid-template-columns: 110px 1fr; gap: 6px 12px; margin: 14px 0; }
  .kv .k { color: var(--muted); font-size: 12px; padding-top: 2px; }
  .kv .v { font-size: 13.5px; }
  .block { border-top: 1px dashed var(--line); padding-top: 12px; margin-top: 12px; }
  .block h4 { margin: 0 0 6px; font-size: 13px; color: #d9d3c5; }
  .three-sub { color: var(--muted); font-size: 11px; font-weight: 400; margin-left: 8px; }
  .three-axis { display: grid; gap: 7px; margin: 9px 0 7px; }
  .ta-row { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; font-size: 12.5px; }
  .ta-k { width: 54px; color: var(--muted); font-size: 12px; flex: none; }
  .ta-dir { font-weight: 600; }
  .ta-dir.neg { color: var(--red); }
  .ta-dir.pos { color: var(--green); }
  .ta-dir.neu { color: var(--muted); }
  .ta-meter { display: inline-flex; gap: 2px; }
  .ta-meter i { width: 13px; height: 7px; border-radius: 1px; background: rgba(255,255,255,.08); }
  .ta-meter.mag i.on { background: var(--gold); }
  .ta-meter.turb i.on { background: var(--blue); }
  .ta-v { font-family: var(--mono); color: #d9d3c5; font-size: 12px; }
  .ta-note { color: var(--muted); font-size: 11px; }
  .ta-unknown { color: var(--muted); font-size: 11.5px; border: 1px dashed var(--line); border-radius: 3px; padding: 0 5px; }
  .ta-basis { color: var(--muted); font-size: 11.5px; margin-top: 6px; line-height: 1.7; }
  .ta-note-line { color: var(--muted); font-size: 11px; margin-top: 4px; line-height: 1.7; }
  .cross-links { display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 13px; }
  .src-item { margin: 4px 0; font-size: 12.5px; color: #c8c2b4; overflow-wrap: anywhere; }
  .src-item a { word-break: break-all; }
  .src-item .role { color: var(--muted); }
  .src-item .vmark { font-size: 11px; padding: 0 4px; border-radius: 3px; border: 1px solid var(--line); color: var(--muted); margin-left: 6px; }
  .src-item .vmark.ok { color: var(--green); border-color: rgba(111,159,122,.4); }
  .checks { margin: 0; padding-left: 18px; color: #c8c2b4; font-size: 12.5px; }
  .notes { color: #c8c2b4; font-size: 12.5px; background: rgba(255,255,255,.03); border-left: 2px solid var(--gold-dim); padding: 8px 10px; border-radius: 0 4px 4px 0; }
  .arc-lead { color: #c8c2b4; font-size: 12.5px; margin-bottom: 10px; }
  .arc-row { display: flex; gap: 10px; margin: 8px 0; padding-left: 2px; position: relative; }
  .arc-row .h { flex: 0 0 86px; text-align: right; font-size: 12px; color: var(--gold); white-space: nowrap; padding-top: 1px; }
  .arc-row .c { flex: 1 1 auto; border-left: 1px solid var(--line); padding-left: 12px; }
  .arc-row .cev { color: var(--text); font-size: 12.8px; }
  .arc-row .cim { color: var(--muted); font-size: 12px; margin-top: 2px; }
  .arc-status { margin-top: 10px; font-size: 12px; color: var(--muted); }
  .arc-status b { color: var(--gold); font-weight: 600; }
  .tag-arc { font-size: 11px; padding: 0 5px; border-radius: 3px; border: 1px solid rgba(201,168,106,.4); color: var(--gold); margin-left: 6px; }

  footer { margin-top: 40px; color: var(--muted); font-size: 11.5px; border-top: 1px solid var(--line); padding-top: 14px; line-height: 1.9; }
  .mono { font-family: Consolas, "Courier New", monospace; }
  #tbody tr { content-visibility: auto; contain-intrinsic-size: 0 54px; }
</style>
</head>
<body>
<div class="wrap">

  <header>
    <div class="title-row">
      <h1>历史干支实验室</h1>
      <span class="subtitle" id="subtitle">数据探索视图 · 推算格里历</span>
      <span class="export-box" title="JSON 为无损数据正本（可回灌分析）；Markdown 为人读友好摘要（嵌套结构有损）">
        <button class="ghost" id="btnExportJson">导出 JSON</button>
        <button class="ghost" id="btnExportMd">导出 Markdown</button>
        <button class="ghost" id="btnImport" title="导入 JSON（校验结构后可恢复研究数据与个人评分）">导入 JSON</button>
        <input type="file" id="fileImport" accept=".json,application/json" style="display:none">
      </span>
      <span style="margin-left:auto;display:flex;gap:16px;font-size:13px;">
        <a href="research.html" style="color:#c9a86a;">研究工作台 →</a>
        <a href="dial.html" style="color:#c9a86a;">六十甲子圆盘 →</a>
      </span>
    </div>
    <div class="meta-line" id="metaLine"></div>
    <div class="notice" id="notice"></div>
  </header>

  <div class="cards" id="cards"></div>

  <div class="filters">
    <span class="mode-tabs" id="modeTabs" title="已核验统计=仅A级且非节点非近似；扩展探索（默认）=非节点非近似非C级（含大量B级，仅供探索）；全部=不筛选">
      <button data-mode="verified">已核验统计</button>
      <button data-mode="explore" class="on">扩展探索</button>
      <button data-mode="all">全部</button>
    </span>
    <span><label>时期</label><select id="fPeriod"></select></span>
    <span><label>类别</label><select id="fCategory"></select></span>
    <span><label>等级</label><select id="fGrade"></select></span>
    <span><label>精度</label><select id="fPrecision"></select></span>
    <span><label>类型</label><select id="fKind">
      <option value="">全部</option><option value="event">仅事件</option><option value="node">仅节点</option>
    </select></span>
    <span><label>核验</label><select id="fVerified">
      <option value="">全部</option><option value="yes">有已核对来源</option><option value="no">无已核对来源</option>
    </select></span>
    <span><label>日期</label><select id="fDateKind">
      <option value="">全部</option><option value="exact">确证日期</option><option value="approx">近似日期</option>
    </select></span>
    <span><label>争议</label><select id="fDispute">
      <option value="">全部</option><option value="date">日期争议</option><option value="fact">事实争议</option><option value="value">评价争议</option>
    </select></span>
    <span><label>评分</label><select id="fScore" title="未评价(score=null)与中性(0)严格区分">
      <option value="">全部</option><option value="null">未评价</option>
      <option value="2">+2 重大正面</option><option value="1">+1 一般正面</option><option value="0">0 中性</option>
      <option value="-1">−1 一般负面</option><option value="-2">−2 重大负面</option>
    </select></span>
    <input type="search" id="fSearch" placeholder="搜索事件名 / 说明…">
    <button class="ghost" id="btnReset">重置</button>
    <span class="filter-state" id="filterState"></span>
  </div>

  <section>
    <div class="sec-head">
      <h2>干支分布</h2>
      <div class="dim-tabs" id="dimTabs">
        <button data-dim="year" class="on">年干支</button>
        <button data-dim="month" title="月干支已按节气月界计算；仅对完全落在单一节气月且不含交节日的记录填唯一月柱，交节日无时刻或跨节气月者留空。月干支覆盖是干支计算覆盖率，与日期精度无关">月干支</button>
        <button data-dim="day">日干支</button>
      </div>
      <div class="dim-tabs" id="metricTabs" title="干支分布统计口径">
        <button data-metric="count" class="on">事件数量</button>
        <button data-metric="sentiment">正负倾向</button>
        <button data-metric="base">基础评分</button>
        <button data-metric="weighted">历史影响加权</button>
      </div>
      <span class="hint" id="dimHint"></span>
    </div>
    <div class="charts">
      <div class="chart-panel">
        <div class="chart-title">十天干</div>
        <div id="stemChart"></div>
      </div>
      <div class="chart-panel">
        <div class="chart-title">十二地支</div>
        <div id="branchChart"></div>
      </div>
    </div>
    <div class="chart-panel" style="margin-top:14px">
      <div class="chart-title">六十甲子（点击格子筛选）</div>
      <div class="grid60" id="grid60"></div>
      <div class="legend">
        <span><i class="dot" style="background:var(--green)"></i>正面(+1/+2)</span>
        <span><i class="dot" style="background:var(--red)"></i>负面(-1/-2)</span>
        <span><i class="dot" style="background:#6a7280"></i>中性(0)</span>
        <span><i class="dot" style="background:#454c5b"></i>未评价(null，进事实频率、不进吉凶分母)</span>
      </div>
    </div>
  </section>
  </section>

  <section>
    <div class="sec-head">
      <h2>事件列表</h2>
      <span class="hint" id="tableHint"></span>
    </div>
    <p class="fine" id="threeHint" style="margin:-4px 0 10px;"></p>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th data-sort="date">公历日期 <span class="sort-mark"></span></th>
            <th>事件</th>
            <th class="three-col" title="方向=评分符号；规模=影响权重 1–5；过程=事件级过程剧烈度 1–5（旧底表）；社会动荡按区域-时间口径未登记；证据等级单列">三维影响<span class="th-sub">方向 · 规模/过程</span></th>
            <th>时期</th>
            <th>类别</th>
            <th>精度</th>
            <th>年干支</th>
            <th>月干支</th>
            <th>日干支</th>
            <th data-sort="grade" title="证据等级只表示来源与日期可靠性，不是历史重要性">证据等级 <span class="sort-mark"></span></th>
            <th data-sort="score" title="评分=默认方向与强度；×权重为加权贡献">评分 <span class="sort-mark"></span></th>
          </tr>
        </thead>
        <tbody id="tbody"></tbody>
      </table>
    </div>
  </section>

  <footer>
    数据文件：events.sample.json（已核验统计与扩展探索样本见页首）· 校验工具：tools/ganzhi.py + tools/audit.py ·
    数据源调查：sources.md · 核验记录：validation.md · 数据修订记录：revision_log.md<br>
    事件级过程底表：research/three_dim_extended.json（154/1003） ·
    社会动荡按《动荡度量_三维修正》区域-时间口径未登记 ·
    旧三轴定义：research/三维评价与影响归属.md<br>
    本页为研究对象视图：评分是可修改的分析标签，不代表唯一历史判断；证据等级不等于历史重要性；近似日期不进入已核验/扩展统计。
  </footer>
</div>

<div class="overlay" id="overlay">
  <div class="modal">
    <button class="close" id="btnClose">×</button>
    <div id="modalBody"></div>
  </div>
</div>

<script>
const EMBEDDED_RAW = __DATA__;
const STEMS = "甲乙丙丁戊己庚辛壬癸".split("");
const BRANCHES = "子丑寅卯辰巳午未申酉戌亥".split("");
const SIXTY = [];
for (let i = 0; i < 60; i++) SIXTY.push(STEMS[i % 10] + BRANCHES[i % 12]);

const state = {
  period: "", category: "", grade: "", precision: "", search: "",
  kind: "", verified: "", dateKind: "", dispute: "", score: "",
  dim: "year", metric: "count", ganzhi: null,
  mode: "explore", sort: { key: "date", dir: 1 },
};

// ---- 个人研究层（默认评分与个人评分分离） ----
const USER_KEY = "ganzhi_user_layer_v1";
const DATA_KEY = "ganzhi_dataset_v1";
const MODE_KEY = "ganzhi_viewer_mode_v1";
const DEFAULT_MODE = "explore";
let userLayer = { scores: {}, notes: {}, flags: {}, weights: {} };

function loadUserLayer() {
  try {
    const raw = localStorage.getItem(USER_KEY);
    if (raw) {
      const obj = JSON.parse(raw);
      userLayer = { scores: obj.scores || {}, notes: obj.notes || {}, flags: obj.flags || {}, weights: obj.weights || {} };
    }
  } catch (e) { /* ignore corrupt layer */ }
}
function saveUserLayer() {
  try { localStorage.setItem(USER_KEY, JSON.stringify(userLayer)); } catch (e) {}
}
function effScore(ev) {
  const u = userLayer.scores[ev.id];
  return typeof u === "number" ? u : ev.evaluation.score;
}
// 历史影响权重（1—5级）：用户覆盖优先，否则取数据内 impact_weight，null=待评估。
function effWeight(ev) {
  const w = userLayer.weights[ev.id];
  if (typeof w === "number") return Math.min(5, Math.max(1, Math.round(w)));
  if (typeof ev.impact_weight === "number") return Math.min(5, Math.max(1, Math.round(ev.impact_weight)));
  return null; // 待评估：不参与加权口径
}
// 综合评价 = 基础评分 × 影响权重；未评价或待评估权重均为 null。
// 家族净影响份额：与 build_sample.py 的 _FAMILY 口径一致——跨年家族成员按"父方向×分解份额"计，
// 避免母子重复累计、也避免把全局影响堆在起始年份；用户若覆盖该事件评分/权重，则按其输入即时计算。
function weightedScore(ev) {
  const hasUser = (typeof userLayer.scores[ev.id] === "number") || (typeof userLayer.weights[ev.id] === "number");
  if (!hasUser && ev.family_net && typeof ev.family_net.sign === "number" && typeof ev.family_net.share === "number") {
    return ev.family_net.sign * ev.family_net.share;
  }
  const s = effScore(ev);
  const w = effWeight(ev);
  if (typeof s !== "number" || w == null) return null;
  return s * w;
}
// 基础评分净贡献：家族只由父事件计一次(子事件 net_base=null 不计)，与后端 base_score_sum 同口径。
function baseContrib(ev) {
  const hasUserScore = typeof userLayer.scores[ev.id] === "number";
  if (!hasUserScore && ev.family_net && typeof ev.net_base === "number") return ev.net_base;
  if (!hasUserScore && ev.family_net && ev.net_base === null) return null;
  const s = effScore(ev);
  return typeof s === "number" ? s : null;
}
function userEdited(ev) {
  return typeof userLayer.scores[ev.id] === "number" || !!userLayer.notes[ev.id] || !!userLayer.flags[ev.id];
}

// ---- 数据源：优先使用导入数据（经结构校验），否则用页面内嵌数据 ----
function validateDataset(d) {
  if (!d || typeof d !== "object") return "不是对象";
  if (!Array.isArray(d.events)) return "缺少 events 数组";
  if (!d.meta || typeof d.meta.version !== "string") return "缺少 meta.version";
  const ids = new Set();
  for (const e of d.events) {
    if (!e || typeof e.id !== "string" || !e.id) return "存在无 id 的事件";
    if (ids.has(e.id)) return "存在重复 id：" + e.id;
    if (!e.gregorian || !e.gregorian.start || !e.gregorian.precision) return "事件 " + e.id + " 缺少 gregorian 结构";
    ids.add(e.id);
  }
  return "";
}
function cmpVersion(a, b) {
  const pa = String(a || "0").split(".").map((n) => parseInt(n, 10) || 0);
  const pb = String(b || "0").split(".").map((n) => parseInt(n, 10) || 0);
  for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
    const x = pa[i] || 0, y = pb[i] || 0;
    if (x !== y) return x - y;
  }
  return 0;
}

function loadDataset() {
  try {
    const raw = localStorage.getItem(DATA_KEY);
    if (raw) {
      const d = JSON.parse(raw);
      if (validateDataset(d)) { localStorage.removeItem(DATA_KEY); return { data: EMBEDDED_RAW, imported: false }; }
      // 旧导入缓存处理：导入数据版本低于页面内嵌版本时自动失效，避免陈旧数据覆盖新库；
      // 个人评分层（USER_KEY）独立存储，不受影响。
      const embeddedV = (EMBEDDED_RAW.meta || {}).version;
      if (cmpVersion((d.meta || {}).version, embeddedV) < 0) {
        localStorage.removeItem(DATA_KEY);
        return { data: EMBEDDED_RAW, imported: false, staleImported: true };
      }
      return { data: d, imported: true };
    }
  } catch (e) { localStorage.removeItem(DATA_KEY); }
  return { data: EMBEDDED_RAW, imported: false };
}
const LOADED = loadDataset();
const RAW = LOADED.data;
const EVENTS = RAW.events;

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g,
  (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function startKey(ev) {
  const s = ev.gregorian.start;
  return s.year * 10000 + (s.month || 1) * 100 + (s.day || 1);
}

function scoreClass(score) {
  if (score === null || score === undefined) return "snull";
  if (score === 2) return "s2";
  if (score === 1) return "s1";
  if (score === 0) return "s0";
  if (score === -1) return "sm1";
  return "sm2";
}

function scoreText(score) {
  if (score === null || score === undefined) return "未评价";
  return score > 0 ? "+" + score : String(score);
}

const DIR_LABEL = { "-1": "负向", "0": "中性", "1": "正向" };
const MAG_LABEL = { 1: "轻微", 2: "较小", 3: "中等", 4: "较大", 5: "决定性" };
const TURB_LABEL = { 1: "平缓", 2: "较平缓", 3: "中等", 4: "较剧烈", 5: "剧烈断裂" };
const BASIS_LABEL = { manual: "人工脉络", evidence: "史实逐条", heuristic: "启发式待核", derived: "评分/权重直读" };

function threeInfo(ev) {
  const sc = ev.evaluation ? ev.evaluation.score : null;
  const sign = (sc === null || sc === undefined) ? null : (sc > 0 ? 1 : sc < 0 ? -1 : 0);
  const reg = ev.three || null;
  return {
    sign: reg ? reg.sign : sign,
    magnitude: reg ? reg.magnitude : (typeof ev.impact_weight === "number" ? ev.impact_weight : null),
    turbulence: reg ? reg.turbulence : null,
    basis: reg ? reg.basis : "derived",
    note: reg ? (reg.turb_note || "") : "",
    registered: !!reg
  };
}

function dirClass(sign) {
  return sign === -1 ? "neg" : sign === 1 ? "pos" : sign === 0 ? "neu" : "unknown";
}

function threeTitle(ev, t) {
  return "方向=" + (t.sign == null ? "未知" : DIR_LABEL[t.sign]) +
    "；规模=" + (t.magnitude == null ? "未知" : t.magnitude + "/5 " + (MAG_LABEL[t.magnitude] || "")) +
    "；过程=" + (t.turbulence == null ? "未登记" : t.turbulence + "/5 " + (TURB_LABEL[t.turbulence] || "")) +
    "；社会动荡=未登记（区域-时间口径）；证据等级 " + ev.evidence_grade + " 单列";
}

function threeCell(ev) {
  const t = threeInfo(ev);
  if (t.sign == null && t.magnitude == null) {
    return '<span class="three-none" title="未登记三维评估；不推断">—</span>';
  }
  const dir = t.sign == null ? "未知" : DIR_LABEL[t.sign];
  return '<span class="three-mini" title="' + esc(threeTitle(ev, t)) + '">' +
    '<span class="tm-dir ' + dirClass(t.sign) + '">' + dir + "</span>" +
    '<span class="tm-sub">规模 <b>' + (t.magnitude == null ? "—" : t.magnitude) + "</b> · 过程 " +
      (t.turbulence == null ? '<span class="unknown">—</span>' : "<b>" + t.turbulence + "</b>") + "</span>" +
    "</span>";
}

function meter(n, cls) {
  if (n == null) return '<span class="ta-unknown">未登记</span>';
  let s = '<span class="ta-meter ' + cls + '">';
  for (let i = 1; i <= 5; i++) s += '<i class="' + (i <= n ? "on" : "") + '"></i>';
  return s + "</span>";
}

function isScored(ev) {
  const s = effScore(ev);
  return typeof s === "number";
}

function baseFiltered() {
  const q = state.search.trim().toLowerCase();
  return EVENTS.filter((ev) => {
    const isNode = (ev.kind || "event") === "node";
    const isApprox = (ev.date_kind || "exact") === "approx";
    const verifiedOk = (ev.stats_verified != null) ? ev.stats_verified : (ev.evidence_grade === "A" && !isNode && !isApprox);
    const exploreOk = (ev.stats_eligible != null) ? ev.stats_eligible : (ev.evidence_grade !== "C" && !isNode && !isApprox);
    if (state.mode === "verified" && !verifiedOk) return false;
    if (state.mode === "explore" && !exploreOk) return false;
    if (state.kind && (ev.kind || "event") !== state.kind) return false;
    const hasVerified = (ev.sources || []).some((s) => s.verified);
    if (state.verified === "yes" && !hasVerified) return false;
    if (state.verified === "no" && hasVerified) return false;
    if (state.dateKind && (ev.date_kind || "exact") !== state.dateKind) return false;
    if (state.dispute && !((ev.disputes || {})[state.dispute])) return false;
    if (state.score === "null") {
      if (isScored(ev)) return false;
    } else if (state.score !== "") {
      if (effScore(ev) !== parseInt(state.score, 10)) return false;
    }
    if (state.period && ev.period !== state.period) return false;
    if (state.category && ev.category !== state.category) return false;
    if (state.grade && ev.evidence_grade !== state.grade) return false;
    if (state.precision && ev.gregorian.precision !== state.precision) return false;
    if (q) {
      const hay = (ev.name + " " + ev.notes + " " + ev.period + " " + ev.evaluation.rationale).toLowerCase();
      if (hay.indexOf(q) < 0) return false;
    }
    return true;
  });
}

function ganzhiValue(ev) {
  if (state.dim === "day") return ev.ganzhi.day;
  if (state.dim === "month") return ev.ganzhi.month;
  return ev.ganzhi.year;
}
// 基础评分/历史影响加权统计时，非独立子事件（有父事件在统计集合中且非独立转折节点）
// 不单独计入，避免母子重复累计同一影响；独立转折节点照常参与。
function isDupChild(ev, baseIds) {
  return !!(ev.parent_event_id && baseIds.has(ev.parent_event_id) && !ev.independent_node);
}

function tableFiltered() {
  const rows = baseFiltered();
  if (!state.ganzhi) return rows;
  return rows.filter((ev) => ganzhiValue(ev) === state.ganzhi);
}

function fillSelect(id, values, placeholder) {
  const el = $(id);
  el.innerHTML = '<option value="">' + placeholder + "</option>" +
    values.map((v) => '<option value="' + esc(v) + '">' + esc(v) + "</option>").join("");
}

const uniq = (arr) => Array.from(new Set(arr));

function initFilters() {
  fillSelect("fPeriod", uniq(EVENTS.map((e) => e.period)), "全部时期");
  fillSelect("fCategory", uniq(EVENTS.map((e) => e.category)), "全部类别");
  fillSelect("fGrade", ["A", "B", "C"], "全部等级");
  fillSelect("fPrecision", ["year", "month", "day", "range"], "全部精度");
}

function renderCards(rows) {
  const total = EVENTS.length;
  const excluded = total - rows.length;
  const verifiedN = rows.filter((e) => (e.sources || []).some((s) => s.verified)).length;
  const n = rows.length || 1;
  const pct = (k) => Math.round((100 * rows.filter((e) => e.gregorian.precision === k).length) / n) + "%";
  const scored = rows.filter(isScored);
  const unevaluatedN = rows.length - scored.length;
  let scoreSum = 0, scoreN = 0, scoreLabel = "基础评分";
  if (state.metric === "weighted") {
    const _vals = rows.map((e) => weightedScore(e)).filter((v) => v != null);
    scoreN = _vals.length;
    scoreSum = _vals.reduce((s, v) => s + v, 0);
    scoreLabel = "加权评分";
  } else {
    const _vals = rows.map((e) => baseContrib(e)).filter((v) => v != null);
    scoreN = _vals.length;
    scoreSum = _vals.reduce((s, v) => s + v, 0);
  }
  const scoreAvg = scoreN ? scoreSum / scoreN : 0;
  const monthN = rows.filter((e) => e.ganzhi.month).length;
  const ds = (RAW.meta && RAW.meta.counts && RAW.meta.counts.dimension_samples) || null;
  const dimCard = ds
    ? ["干支有效样本 年/月/日", ds.year_ganzhi + " / " + ds.month_exact + " / " + ds.day_ganzhi, "条",
       "月仅计唯一值；月歧义 " + ds.month_ambiguous + "、未计算 " + ds.month_insufficient_precision + "（全库口径，见 meta.counts.dimension_samples）", " subdued"]
    : null;
  const cards = [
    ["纳入统计样本", rows.length, "条", "全部 " + total + " 条；当前排除 " + excluded + " 条（模式/筛选）", ""],
    ["含已核对来源", verifiedN, "条", "其余来源尚未逐条核对", ""],
    ["精度覆盖 年/月/日", pct("year") + " / " + pct("month") + " / " + pct("day"), "", "另区间 " + pct("range") + "；指日期精度", ""],
    ["月干支覆盖", monthN, "条", "按节气月界计算（干支覆盖率，与日期精度无关）", " subdued"],
  ].concat(dimCard ? [dimCard] : []).concat([
    ["未评价", unevaluatedN, "条", "score=null：进事实频率，不进吉凶评分分母", " subdued"],
    [scoreLabel + "均值", (scoreAvg > 0 ? "+" : "") + scoreAvg.toFixed(2), "", "总分 " + (scoreSum > 0 ? "+" : "") + scoreSum + "；有效样本 " + scoreN + " 条（含个人评分）", " subdued"],
  ]);
  $("cards").innerHTML = cards.map((c) =>
    '<div class="card' + c[4] + '"><div class="k">' + c[0] + '</div><div class="v">' + c[1] +
    (c[2] ? "<small>" + c[2] + "</small>" : "") + '</div><div class="k" style="font-size:11px;margin-top:2px">' + c[3] + "</div></div>").join("");
}

function stackWidths(rows) {
  // 未评价(score=null)进入事实频率（total），但不进入吉凶评分分母（pos/neg/mid）。
  let pos = 0, neg = 0, mid = 0, unrev = 0;
  rows.forEach((e) => {
    const s = effScore(e);
    if (typeof s !== "number") unrev++;
    else if (s > 0) pos++;
    else if (s < 0) neg++;
    else mid++;
  });
  return { pos, neg, mid, unrev, total: rows.length };
}

function renderBars(el, labels, rows, valueOf, isBranch) {
  const baseIds = new Set(rows.map((e) => e.id));
  const metric = state.metric;
  function groupStats(label) {
    const sub = rows.filter((e) => valueOf(e) === label);
    const nondup = sub.filter((e) => !isDupChild(e, baseIds));
    const st = { n: sub.length, pos: 0, neg: 0, mid: 0, unrev: 0, scoreSum: 0, scoreN: 0, wSum: 0, wN: 0 };
    sub.forEach((e) => {
      const s = effScore(e);
      if (typeof s !== "number") st.unrev++;
      else if (s > 0) st.pos++;
      else if (s < 0) st.neg++;
      else st.mid++;
    });
    nondup.forEach((e) => {
      const s = baseContrib(e);
      if (typeof s === "number") { st.scoreSum += s; st.scoreN++; }
      const w = weightedScore(e);
      if (w != null) { st.wSum += w; st.wN++; }
    });
    return st;
  }
  const stats = {};
  labels.forEach((l) => { stats[l] = groupStats(l); });
  let max = 1;
  labels.forEach((l) => {
    const st = stats[l];
    if (metric === "count") max = Math.max(max, st.n);
    else if (metric === "sentiment") max = Math.max(max, st.pos + st.neg + st.mid + st.unrev);
    else if (metric === "base") max = Math.max(max, Math.abs(st.scoreSum));
    else if (metric === "weighted") max = Math.max(max, Math.abs(st.wSum));
  });
  el.innerHTML = labels.map((label) => {
    const st = stats[label];
    const act = state.ganzhi === label ? " active" : "";
    const pct = (n) => (Math.min(1, Math.abs(n) / max) * 100) + "%";
    let track = "", countTxt = "";
    if (metric === "sentiment") {
      track = (st.pos ? '<span class="seg pos" style="width:' + pct(st.pos) + '"></span>' : "") +
              (st.neg ? '<span class="seg neg" style="width:' + pct(st.neg) + '"></span>' : "") +
              (st.mid ? '<span class="seg mid" style="width:' + pct(st.mid) + '"></span>' : "") +
              (st.unrev ? '<span class="seg unrev" style="width:' + pct(st.unrev) + '" title="未评价 ' + st.unrev + ' 条"></span>' : "");
      countTxt = st.n + " 条";
    } else if (metric === "count") {
      track = '<span class="seg mid" style="width:' + pct(st.n) + '"></span>';
      countTxt = st.n + " 条"; // 事件数量：不显示正号
    } else {
      const val = metric === "base" ? st.scoreSum : st.wSum;
      const num = metric === "base" ? st.scoreN : st.wN;
      if (val > 0) track += '<span class="seg pos" style="width:' + pct(val) + '"></span>';
      if (val < 0) track += '<span class="seg neg" style="width:' + pct(val) + '"></span>';
      countTxt = (val > 0 ? "+" : "") + val + "（" + num + "条" + (metric === "weighted" ? "已评估" : "已评价") + "）";
    }
    return '<div class="bar-row' + act + '" data-gz="' + esc(label) + '" role="button" tabindex="0">' +
      '<span class="bar-label">' + label + "</span>" +
      '<span class="bar-track">' + track + "</span>" +
      '<span class="bar-count">' + countTxt + "</span>" +
    "</div>";
  }).join("");
  el.querySelectorAll(".bar-row").forEach((row) => {
    row.addEventListener("click", () => toggleGanzhi(row.getAttribute("data-gz")));
    row.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggleGanzhi(row.getAttribute("data-gz")); }
    });
  });
}

function renderGrid(rows) {
  const baseIds = new Set(rows.map((e) => e.id));
  const metric = state.metric;
  const counts = {}, pos = {}, neg = {}, mid = {}, unrev = {}, sums = {};
  rows.forEach((e) => {
    const v = ganzhiValue(e);
    if (!v) return;
    counts[v] = (counts[v] || 0) + 1;
    const s = effScore(e);
    if (typeof s !== "number") unrev[v] = (unrev[v] || 0) + 1;
    else if (s > 0) pos[v] = (pos[v] || 0) + 1;
    else if (s < 0) neg[v] = (neg[v] || 0) + 1;
    else mid[v] = (mid[v] || 0) + 1;
    if (metric === "base" || metric === "weighted") {
      const val = metric === "base" ? baseContrib(e) : weightedScore(e);
      if (val != null && !isDupChild(e, baseIds)) sums[v] = (sums[v] || 0) + val;
    }
  });
  const useScore = metric === "base" || metric === "weighted";
  const max = useScore ? Math.max(1, ...Object.values(sums).map((v) => Math.abs(v))) : Math.max(1, ...Object.values(counts));
  const metricLabel = { count: "事件数量", sentiment: "正负倾向", base: "基础评分", weighted: "历史影响加权" }[metric];
  $("grid60").innerHTML = SIXTY.map((gz) => {
    const n = counts[gz] || 0;
    const p = pos[gz] || 0, q = neg[gz] || 0, m0 = mid[gz] || 0, u = unrev[gz] || 0;
    const evaluated = p + q + m0;
    const act = state.ganzhi === gz ? " active" : "";
    let style = "", label = "";
    if (metric === "count") {
      label = n ? String(n) : "·";  // 事件数量：不显示正号
      if (n) {
        const alpha = (0.12 + 0.55 * (n / max)).toFixed(3);
        style = ' style="background:rgba(201,168,106,' + alpha + ')"';
      }
    } else if (metric === "sentiment") {
      label = n ? String(n) : "·";
      if (evaluated > 0) {
        const mean = (p - q) / evaluated;
        const a = (0.10 + 0.55 * Math.abs(mean)).toFixed(3);
        style = mean >= 0
          ? ' style="background:rgba(111,159,122,' + a + ')"'
          : ' style="background:rgba(192,106,94,' + a + ')"';
      } else if (n > 0) {
        style = ' style="background:rgba(120,128,140,0.14)"';
      }
    } else {
      const sum = sums[gz] || 0;
      label = sum ? (sum > 0 ? "+" : "") + sum : (n > 0 ? "0" : "·");
      if (sum !== 0) {
        const a = (0.12 + 0.55 * (Math.abs(sum) / max)).toFixed(3);
        style = sum >= 0
          ? ' style="background:rgba(111,159,122,' + a + ')"'
          : ' style="background:rgba(192,106,94,' + a + ')"';
      } else if (n > 0) {
        style = ' style="background:rgba(120,128,140,0.14)"';
      }
    }
    const warn = n > 0 && n < 5 ? "（样本<5，谨慎解读）" : "";
    let tip;
    if (metric === "count") {
      tip = n ? gz + "\n事件 " + n + " 条" + warn : gz + "\n无样本";
    } else if (metric === "sentiment") {
      tip = gz + "\n正负倾向：正 " + p + " / 负 " + q + " / 中 " + m0 + " / 未评价 " + u + warn;
    } else {
      const sum = sums[gz] || 0;
      tip = gz + "\n" + metricLabel + " " + (sum > 0 ? "+" : "") + sum +
        "（事件 " + n + " 条，已评价 " + evaluated + " 条）" + warn;
    }
    return '<div class="cell' + act + '" data-gz="' + esc(gz) + '"' + style +
      ' title="' + esc(tip) + '" role="button" tabindex="0">' + gz +
      '<span class="n">' + label + "</span></div>";
  }).join("");
  $("grid60").querySelectorAll(".cell").forEach((cell) => {
    cell.addEventListener("click", () => {
      const gz = cell.getAttribute("data-gz");
      const n = counts[gz] || 0;
      if (!n) return;
      toggleGanzhi(gz);
    });
    cell.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        const gz = cell.getAttribute("data-gz");
        if ((counts[gz] || 0) > 0) toggleGanzhi(gz);
      }
    });
  });
}

function toggleGanzhi(gz) {
  state.ganzhi = state.ganzhi === gz ? null : gz;
  render();
}

function renderTable(rows) {
  const body = $("tbody");
  if (!rows.length) {
    body.innerHTML = '<tr><td colspan="11" class="empty">没有符合条件的事件</td></tr>';
    return;
  }
  const gradeOrder = { A: 0, B: 1, C: 2 };
  const sorted = rows.slice().sort((a, b) => {
    const d = state.sort.dir;
    if (state.sort.key === "score") {
      const av = effScore(a), bv = effScore(b);
      const an = typeof av !== "number", bn = typeof bv !== "number";
      if (an !== bn) return an ? 1 : -1;          // 未评价恒排在已评价之后
      if (!an && av !== bv) return (av - bv) * d;
      return startKey(a) - startKey(b);
    }
    if (state.sort.key === "grade") {
      return ((gradeOrder[a.evidence_grade] || 9) - (gradeOrder[b.evidence_grade] || 9)) * d || startKey(a) - startKey(b);
    }
    return (startKey(a) - startKey(b)) * d;
  });
  const precZh = { year: "年", month: "月", day: "日", range: "区间" };
  body.innerHTML = sorted.map((ev) => {
    const kindTag = ev.kind === "node" ? '<span class="tag">节点</span>' : "";
    const approxTag = ev.date_kind === "approx" ? '<span class="tag">近似日期</span>' : "";
    const discDate = ev.disputes && ev.disputes.date ? '<span class="tag">日期争议</span>' : "";
    const arcTag = ev.historical_arc ? '<span class="tag-arc">有历史脉络</span>' : "";
    const mine = typeof userLayer.scores[ev.id] === "number" ? '<span class="tag">个人评分</span>' : "";
    const grade = ev.evidence_grade;
    const sc = effScore(ev);
    const wgt = effWeight(ev);
    const wsc = weightedScore(ev);
    const scoreCell = typeof sc !== "number"
      ? '<span class="score snull">未评价</span>'
      : '<span class="score ' + scoreClass(sc) + '" title="默认 ' + scoreText(ev.evaluation.score) + '，影响权重×' + wgt + '">' +
          scoreText(sc) + '</span> <span class="xw">×' + wgt + "→" + (wsc > 0 ? "+" : "") + wsc + "</span>";
    return '<tr data-id="' + ev.id + '" tabindex="0" role="button">' +
      "<td>" + esc(ev.gregorian.display) + "</td>" +
      '<td class="name">' + esc(ev.name) + kindTag + approxTag + discDate + arcTag + mine + '<div class="sub">' +
        esc(ev.id) + " · " + esc(ev.original_date.text) + "</div>" +
        '<span class="three-mobile"><span class="tm-label">三维</span>' + threeCell(ev) + "</span></td>" +
      '<td class="three-col">' + threeCell(ev) + "</td>" +
      "<td>" + esc(ev.period) + "</td>" +
      "<td>" + esc(ev.category) + "</td>" +
      "<td>" + esc(precZh[ev.gregorian.precision] || ev.gregorian.precision) + "</td>" +
      '<td class="gz">' + esc(ev.ganzhi.year || "—") + "</td>" +
      '<td class="gz">' + esc(ev.ganzhi.month || "—") + "</td>" +
      '<td class="gz">' + esc(ev.ganzhi.day || "—") + "</td>" +
      '<td><span class="grade ' + grade + '" title="证据等级只表示来源与日期可靠性，不是历史重要性">' + grade + "</span></td>" +
      "<td>" + scoreCell + "</td>" +
    "</tr>";
  }).join("");
  body.querySelectorAll("tr[data-id]").forEach((tr) => {
    tr.addEventListener("click", () => openDetail(tr.getAttribute("data-id")));
    tr.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openDetail(tr.getAttribute("data-id")); }
    });
  });
}

function render() {
  const rows = baseFiltered();
  const visible = tableFiltered();
  renderCards(visible);

  const dimRows = rows.filter((e) => ganzhiValue(e));
  renderBars($("stemChart"), STEMS, dimRows, (e) => (ganzhiValue(e) || "")[0], false);
  renderBars($("branchChart"), BRANCHES, dimRows, (e) => (ganzhiValue(e) || "")[1], true);
  renderGrid(dimRows);

  $("dimHint").textContent = state.dim === "year"
    ? "统计有年干支的事件（" + dimRows.length + " 条）；点击干支筛选"
    : state.dim === "month"
    ? "统计已按节气月界计算月干支的事件（" + dimRows.length + " 条）；点击干支筛选。未计算=日期不足日精度；交节日/跨节气月者为计算后歧义（保留候选），与未计算严格区分；月干支覆盖与日期精度无关"
    : "仅统计日精度事件（" + dimRows.length + " 条）；点击干支筛选";

  const f = [];
  if (state.period) f.push(state.period);
  if (state.category) f.push(state.category);
  if (state.grade) f.push(state.grade + " 级");
  if (state.precision) f.push(state.precision + " 精度");
  if (state.kind) f.push(state.kind === "node" ? "仅节点" : "仅事件");
  if (state.verified) f.push(state.verified === "yes" ? "有已核对来源" : "无已核对来源");
  if (state.dateKind) f.push(state.dateKind === "approx" ? "近似日期" : "确证日期");
  if (state.dispute) f.push({ date: "日期争议", fact: "事实争议", value: "评价争议" }[state.dispute]);
  if (state.score) f.push(state.score === "null" ? "未评价" : "评分=" + scoreText(parseInt(state.score, 10)));
  if (state.search) f.push('搜索"' + state.search + '"');
  if (state.ganzhi) f.push("干支=" + state.ganzhi);
  $("filterState").innerHTML = "显示 <b>" + visible.length + "</b> / " + EVENTS.length +
    " 条" + (f.length ? "（" + esc(f.join(" · ")) + "）" : "") + " · 模式：" +
    (state.mode === "verified" ? "已核验统计" : state.mode === "explore" ? "扩展探索" : "全部");

  renderTable(visible);
}

function openDetail(id) {
  const ev = EVENTS.find((e) => e.id === id);
  if (!ev) return;
  const g = ev.gregorian, gz = ev.ganzhi, evl = ev.evaluation;
  const hasVerified = (ev.sources || []).some((s) => s.verified);
  const disc = ev.disputes || {};
  const discTags = [
    disc.date ? "日期争议" : "", disc.fact ? "事实争议" : "", disc.value ? "评价争议" : "",
  ].filter(Boolean).map((t) => '<span class="tag">' + t + "</span>").join(" ");

  const srcHtml = ev.sources.map((s, i) => {
    const link = s.url ? '<a href="' + esc(s.url) + '" target="_blank" rel="noopener">' + esc(s.url) + "</a>" : "";
    const vmark = s.verified ? '<span class="vmark ok">已核对</span>' : '<span class="vmark">未核对</span>';
    return '<div class="src-item">· ' + esc(s.work) +
      (s.chapter ? "（" + esc(s.chapter) + "）" : "") +
      ' <span class="role">[' + esc(s.role) + "]</span>" + vmark +
      (s.note ? '<div class="role" style="padding-left:12px">' + esc(s.note) + "</div>" : "") +
      (link ? '<div style="padding-left:12px">' + link + "</div>" : "") +
      "</div>";
  }).join("");
  const checks = (ev.verification.checks || []).map((c) => "<li>" + esc(c) + "</li>").join("");
  const conflicts = (ev.verification.conflicts || []).map((c) => "<li>" + esc(c) + "</li>").join("");
  const altScores = (evl.alt_scores || []).map((a) =>
    "<span class='tag'>备选 " + scoreText(a.score) + "：" + esc(a.reason) + "</span>").join(" ");

  const gzYear = gz.year || "";
  const indexedInResearch = ev.evidence_grade === "A" && g.precision === "day" && ev.date_kind === "exact";
  const crossHtml =
    '<div class="block"><h4>跨视图关联</h4><div class="cross-links">' +
    (gzYear
      ? '<a href="dial.html?gz=' + encodeURIComponent(gzYear) + '">六十甲子圆盘 · 看 ' + esc(gzYear) + ' 年扇区 →</a>'
      : '<span class="role">年干支缺失，圆盘无对应扇区</span>') +
    (indexedInResearch
      ? '<a href="research.html?event=' + encodeURIComponent(ev.id) + '">研究工作台 · 该事件 →</a>'
      : '<a href="research.html#eventEntry">研究工作台 · 按日期或事件检索 →</a>') +
    '</div><div class="role" style="margin-top:5px;font-size:11.5px;">只做跨页定位，不改变本页筛选与底层数据。</div></div>';

  const t = threeInfo(ev);
  const td = RAW.meta.three_dim || {};
  const threeNote = t.registered
    ? "依据：" + (BASIS_LABEL[t.basis] || t.basis) + (t.note ? " · " + esc(t.note) : "")
    : "方向与规模由研究默认评分、影响权重直接读取；过程剧烈度未登记，保持未知。";
  const threeHtml =
    '<div class="block"><h4>三维影响 <span class="three-sub">方向 · 规模 · 过程 · 社会动荡</span></h4>' +
    '<div class="three-axis">' +
      '<div class="ta-row"><span class="ta-k">方向</span><span class="ta-dir ' + dirClass(t.sign) + '">' +
        (t.sign == null ? "未知（未评价）" : DIR_LABEL[t.sign]) + "</span>" +
        '<span class="ta-note">净后果' + (evl.contested ? " · 评分有争议" : "") + "</span></div>" +
      '<div class="ta-row"><span class="ta-k">规模</span>' + meter(t.magnitude, "mag") +
        '<span class="ta-v">' + (t.magnitude == null ? "—" : t.magnitude + "/5") + "</span>" +
        '<span class="ta-note">' + (t.magnitude == null ? "未评估" : (MAG_LABEL[t.magnitude] || "") + " · 长期历史影响") + "</span></div>" +
      '<div class="ta-row"><span class="ta-k">过程</span>' + meter(t.turbulence, "turb") +
        '<span class="ta-v">' + (t.turbulence == null ? "—" : t.turbulence + "/5") + "</span>" +
        '<span class="ta-note">' + (t.turbulence == null ? "未登记 · 不推断" : (TURB_LABEL[t.turbulence] || "") + " · 事件级过程") + "</span></div>" +
      '<div class="ta-row"><span class="ta-k">社会动荡</span><span class="ta-unknown">未登记</span>' +
        '<span class="ta-note">区域-时间多源口径 · 待构造</span></div>' +
    "</div>" +
    '<div class="ta-basis">' + threeNote + "</div>" +
    '<div class="ta-note-line">过程是事件级旧三维底表，不等于社会动荡；社会动荡按修正版区域-时间口径尚未登记。证据等级 <b>' +
      esc(ev.evidence_grade) + "</b> 只表示来源与日期可靠性，不参与以上各轴；个人评分/权重不改写底表。</div>" +
    '<div class="ta-note-line"><a href="research/动荡度量_三维修正_20260616.md" target="_blank" rel="noopener">三维修正口径</a> · ' +
      '<a href="research/三维评价与影响归属.md" target="_blank" rel="noopener">旧三轴定义</a> · 过程已登记 ' +
      (td.registered == null ? 0 : td.registered) + "/" + (td.total == null ? EVENTS.length : td.total) + "</div></div>";

  const arcHtml = ev.historical_arc ? (() => {
    const arc = ev.historical_arc;
    const rows = (arc.chains || []).map((c) =>
      '<div class="arc-row"><div class="h">' + esc(c.horizon) + '<br><span style="color:var(--muted)">' + esc(c.years) + '</span></div>' +
      '<div class="c"><div class="cev">' + esc(c.events) + '</div><div class="cim">' + esc(c.impact) + '</div></div></div>'
    ).join("");
    return '<div class="block"><h4>历史脉络（辅助阅读，不参与干支统计；衔接当年评价与后续影响）</h4>' +
      '<div class="arc-lead">' + esc(arc.immediate) + '</div>' + rows +
      '<div class="arc-status"><b>脉络性质：</b>' + esc(arc.causal_status || "未标注") + '</div></div>';
  })() : "";

  const userScore = userLayer.scores[ev.id];
  const userNote = userLayer.notes[ev.id] || "";
  const flagged = !!userLayer.flags[ev.id];
  const userHtml =
    '<div class="block"><h4>我的评价（与默认评分分离，仅存本机，随导出携带）</h4>' +
    '<div class="user-row"><label>个人评分</label>' +
    '<select id="userScore">' +
    '<option value="">沿用默认（' + scoreText(evl.score) + '）</option>' +
    [-2, -1, 0, 1, 2].map((v) =>
      '<option value="' + v + '"' + (userScore === v ? " selected" : "") + ">" + scoreText(v) + "</option>").join("") +
    "</select>" +
    '<label style="margin-left:10px"><input type="checkbox" id="userFlag"' + (flagged ? " checked" : "") + "> 标记为待核查</label></div>" +
    '<textarea id="userNote" rows="2" placeholder="个人备注（不修改底层数据）……" style="width:100%;background:var(--panel2);color:var(--text);border:1px solid var(--line);border-radius:6px;padding:6px 8px;font-size:13px;margin-top:8px">' + esc(userNote) + "</textarea>" +
    '<div style="margin-top:6px"><button class="ghost" id="btnResetUser">恢复默认</button></div></div>';

  $("modalBody").innerHTML =
    "<h3>" + esc(ev.name) + "</h3>" +
    '<div class="sub" style="color:var(--muted);font-size:12px">' + esc(ev.id) + " · " +
      esc(ev.period) + " · " + esc(ev.category) + " · " +
      (ev.kind === "node" ? "关键节点（不重复计入主统计）" : "整体事件") + " " + discTags + "</div>" +

    '<div class="block"><h4>① 基本信息与标准化日期</h4>' +
    '<div class="kv">' +
      "<span class='k'>推算格里历</span><span class='v'>" + esc(g.display) + "（" + esc(PREC_ZH[g.precision] || g.precision) + "精度）</span>" +
      "<span class='k'>日期性质</span><span class='v'>" + (ev.date_kind === "approx"
        ? "近似日期（仅大致时期/代表年份，不进已核验统计）" : "史料可确证日期") + "</span>" +
      "<span class='k'>年干支</span><span class='v gz'>" + (gz.year
        ? esc(gz.year) + "（公历口径）"
        : "—" + (gz.year_note ? "（" + esc(gz.year_note) + "）" : "")) + "</span>" +
      "<span class='k'>日干支</span><span class='v gz'>" + esc(gz.day || "—") +
        (gz.day ? "（由连续日序计算；仅代表该时点）" : "") + "</span>" +
      "<span class='k'>月干支</span><span class='v'>" +
        (gz.month ? "<span class='gz'>" + esc(gz.month) + "</span>（节气月界计算，唯一月柱）"
          : gz.month_certainty === "ambiguous"
          ? '<span style="color:var(--muted)">计算后存歧义（交节日±2日或跨节气月），候选：' + esc((gz.month_candidates || []).join(" / ") || "—") + "</span>"
          : gz.month_certainty === "undetermined"
          ? '<span style="color:var(--muted)">区间过长，无法确定月柱</span>'
          : '<span style="color:var(--muted)">未计算（日期不足日精度）</span>') +
        "</span>" +
      "<span class='k'>证据等级</span><span class='v'><span class='grade " + ev.evidence_grade + "'>" +
        ev.evidence_grade + "</span>" +
        (hasVerified ? " 含已核对来源" : " 尚无已核对来源") +
        '<span class="role">（来源/日期可靠性，不是历史重要性）</span></span>' +
    "</div></div>" +
    threeHtml +
    crossHtml +

    '<div class="block"><h4>② 原始史料纪日</h4>' +
    '<div class="kv"><span class="k">史料原文日期</span><span class="v">' + esc(ev.original_date.text) + "</span></div>" +
    srcHtml + "</div>" +

    '<div class="block"><h4>③ 日期转换与验证依据</h4>' +
    '<div class="kv"><span class="k">来源历法</span><span class="v">' +
      esc(g.source_calendar === "julian" ? "儒略历 → 推算格里历（见 notes 换算记录）" : "格里历（无需换算）") +
    "</span></div>" +
    (checks ? '<ul class="checks">' + checks + "</ul>" : '<div class="role">暂无程序校验记录</div>') +
    (conflicts ? '<div class="role" style="margin-top:6px"><b>已知冲突备记：</b></div><ul class="checks">' + conflicts + "</ul>" : "") +
    "</div>" +

    '<div class="block"><h4>④ 评价（默认评分，可修改）</h4>' +
    '<div class="kv"><span class="k">默认评分</span><span class="v"><span class="score ' + scoreClass(evl.score) + '">' +
      scoreText(evl.score) + "</span> " + esc(evl.rationale) +
      (altScores ? "<div>" + altScores + "</div>" : "") + "</span></div></div>" +
    '<div class="kv"><span class="k">历史影响权重</span><span class="v"><select id="wArc">' +
      '<option value=""' + (effWeight(ev) == null ? " selected" : "") + ">待评估</option>" +
      [1, 2, 3, 4, 5].map(function (w) {
        return '<option value="' + w + '"' + (effWeight(ev) === w ? " selected" : "") +
          ">" + w + "（" + { 1: "轻微", 2: "较小", 3: "中等", 4: "较大", 5: "决定性" }[w] + "）</option>";
      }).join("") +
      '</select> （综合评价 = 默认评分 × 权重；修改仅保存于本地浏览器，不改写数据文件）</span></div>' +
    userHtml +
    arcHtml +
    (ev.notes ? '<div class="block"><h4>说明与方法注记</h4><div class="notes">' + esc(ev.notes) + "</div></div>" : "");

  // 个人层交互
  $("userScore").addEventListener("change", (e) => {
    const v = e.target.value;
    if (v === "") delete userLayer.scores[ev.id];
    else userLayer.scores[ev.id] = parseInt(v, 10);
    saveUserLayer();
    render();
  });
  $("wArc").addEventListener("change", (e) => {
    const v = parseInt(e.target.value, 10);
    if (!isNaN(v) && v >= 1 && v <= 5) userLayer.weights[ev.id] = v;
    else delete userLayer.weights[ev.id];
    saveUserLayer();
    openDetail(ev.id);
    render();
  });
  $("userFlag").addEventListener("change", (e) => {
    if (e.target.checked) userLayer.flags[ev.id] = true;
    else delete userLayer.flags[ev.id];
    saveUserLayer();
    render();
  });
  $("userNote").addEventListener("change", (e) => {
    const v = e.target.value.trim();
    if (v) userLayer.notes[ev.id] = v;
    else delete userLayer.notes[ev.id];
    saveUserLayer();
    render();
  });
  $("btnResetUser").addEventListener("click", () => {
    delete userLayer.scores[ev.id];
    delete userLayer.notes[ev.id];
    delete userLayer.flags[ev.id];
    delete userLayer.weights[ev.id];
    saveUserLayer();
    openDetail(ev.id);
    render();
  });

  $("overlay").classList.add("on");
}

function closeDetail() { $("overlay").classList.remove("on"); }

// ---- 导出：JSON 为无损数据正本（可回灌），Markdown 为人读摘要 ----
const PREC_ZH = { year: "年", month: "月", day: "日", range: "区间" };

function downloadFile(filename, content, mime) {
  const blob = new Blob([content], { type: mime + ";charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function exportStamp() {
  const d = new Date();
  return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
}

function exportJSON() {
  // 三维影响为当前研究底表的派生展示，不写入导出正本，避免与主库版本脱钩。
  const out = JSON.parse(JSON.stringify(RAW));
  out.events.forEach((e) => { delete e.three; });
  if (out.meta) delete out.meta.three_dim;
  out._user_layer = userLayer;
  downloadFile("ganzhi-events-" + exportStamp() + ".json", JSON.stringify(out, null, 2), "application/json");
}

function mdEscape(s) {
  return String(s == null ? "" : s).replace(/\|/g, "\\|").replace(/\n/g, " ");
}

function exportMarkdown() {
  const meta = RAW.meta;
  const rows = EVENTS.slice().sort((a, b) => startKey(a) - startKey(b));
  const L = [];
  L.push("# " + meta.title);
  L.push("");
  L.push("> 时间范围：" + meta.time_range + " · 数据版本 v" + meta.version +
    " · 生成于 " + meta.generated_at + " · 共 " + rows.length + " 条事件");
  L.push("");
  L.push("字段说明：`评分` 为当年即时状态（-2..+2，可修改的分析标签，非定论）；`脉络` 为三段因果链（短期/中期/远期），每链标注“事件 → 影响”，链止于可独立标注的事件条目，不做全称性延伸。");
  L.push("");
  L.push("## 汇总");
  L.push("");
  L.push("| 维度 | 分布 |");
  L.push("|---|---|");
  const cat = {}, prec = {}, grade = {};
  let arcCount = 0;
  rows.forEach((e) => {
    cat[e.category] = (cat[e.category] || 0) + 1;
    prec[e.gregorian.precision] = (prec[e.gregorian.precision] || 0) + 1;
    grade[e.evidence_grade] = (grade[e.evidence_grade] || 0) + 1;
    if (e.historical_arc) arcCount++;
  });
  L.push("| 类别 | " + Object.entries(cat).map(([k, v]) => k + " " + v).join("、") + " |");
  L.push("| 精度 | " + Object.entries(prec).map(([k, v]) => (PREC_ZH[k] || k) + " " + v).join("、") + " |");
  L.push("| 等级 | " + Object.entries(grade).map(([k, v]) => k + " " + v).join("、") + " |");
  L.push("| 带历史脉络 | " + arcCount + " 条 |");
  L.push("");
  L.push("## 事件");
  L.push("");
  rows.forEach((ev) => {
    const g = ev.gregorian, gz = ev.ganzhi, evl = ev.evaluation;
    L.push("### " + g.display + " · " + ev.name + (ev.historical_arc ? "（有脉络）" : ""));
    L.push("");
    L.push("- ID：" + ev.id + " · 年干支：" + (gz.year || "—") +
      (gz.year_basis === "lunar_year_source" ? "（按史料农历年）" : "") +
      (gz.day ? " · 日干支：" + gz.day : ""));
    L.push("- 时期：" + ev.period + " · 类别：" + ev.category +
      " · 精度：" + (PREC_ZH[g.precision] || g.precision) + " · 可信等级：" + ev.evidence_grade +
      (ev.kind === "node" ? " · 节点" : ""));
    L.push("- 史料日期：" + mdEscape(ev.original_date.text) +
      " · 来源历法：" + (g.source_calendar === "julian" ? "儒略历→推算格里历" : "格里历"));
    L.push("- 评分：" + scoreText(evl.score) + (evl.contested ? "（有争议）" : "") + " — " + mdEscape(evl.rationale));
    if (ev.historical_arc) {
      const arc = ev.historical_arc;
      L.push("- 即时评价：" + mdEscape(arc.immediate));
      L.push("- 脉络评估：" + mdEscape(arc.assessment));
      L.push("- 因果链：");
      (arc.chains || []).forEach((c) => {
        L.push("  - " + c.horizon + "（" + c.years + "）：" + mdEscape(c.events) + " → " + mdEscape(c.impact));
      });
      L.push("- 脉络性质：" + mdEscape(arc.causal_status));
    }
    L.push("- 来源：" + ev.sources.map((s) =>
      mdEscape(s.work) + (s.chapter ? "·" + mdEscape(s.chapter) : "") +
      (s.verified ? "（已核对）" : "（未核对）")).join("；"));
    if (ev.notes) L.push("- 备注：" + mdEscape(ev.notes));
    L.push("");
  });
  downloadFile("ganzhi-events-" + exportStamp() + ".md", L.join("\n"), "text/markdown");
}

function bind() {
  $("fPeriod").addEventListener("change", (e) => { state.period = e.target.value; render(); });
  $("fCategory").addEventListener("change", (e) => { state.category = e.target.value; render(); });
  $("fGrade").addEventListener("change", (e) => { state.grade = e.target.value; render(); });
  $("fPrecision").addEventListener("change", (e) => { state.precision = e.target.value; render(); });
  $("fKind").addEventListener("change", (e) => { state.kind = e.target.value; render(); });
  $("fVerified").addEventListener("change", (e) => { state.verified = e.target.value; render(); });
  $("fDateKind").addEventListener("change", (e) => { state.dateKind = e.target.value; render(); });
  $("fDispute").addEventListener("change", (e) => { state.dispute = e.target.value; render(); });
  $("fScore").addEventListener("change", (e) => { state.score = e.target.value; render(); });
  $("fSearch").addEventListener("input", (e) => { state.search = e.target.value; render(); });
  $("btnReset").addEventListener("click", () => {
    state.period = state.category = state.grade = state.precision = state.search = "";
    state.kind = state.verified = state.dateKind = state.dispute = state.score = "";
    state.ganzhi = null;
    ["fPeriod", "fCategory", "fGrade", "fPrecision", "fKind", "fVerified", "fDateKind", "fDispute", "fScore"]
      .forEach((id) => { $(id).value = ""; });
    $("fSearch").value = "";
    render();
  });
  $("modeTabs").querySelectorAll("button").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.mode = btn.getAttribute("data-mode");
      try { localStorage.setItem(MODE_KEY, state.mode); } catch (e) {}
      $("modeTabs").querySelectorAll("button").forEach((b) => b.classList.toggle("on", b === btn));
      render();
    });
  });
  $("metricTabs").querySelectorAll("button").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.metric = btn.getAttribute("data-metric");
      $("metricTabs").querySelectorAll("button").forEach((b) => b.classList.toggle("on", b === btn));
      render();
    });
  });
  $("dimTabs").querySelectorAll("button").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (btn.disabled) return;
      state.dim = btn.getAttribute("data-dim");
      state.ganzhi = null;
      $("dimTabs").querySelectorAll("button").forEach((b) => b.classList.toggle("on", b === btn));
      render();
    });
  });
  document.querySelectorAll("th[data-sort]").forEach((th) => {
    th.addEventListener("click", () => {
      const key = th.getAttribute("data-sort");
      if (state.sort.key === key) state.sort.dir = -state.sort.dir;
      else state.sort = { key, dir: 1 };
      document.querySelectorAll("th[data-sort] .sort-mark").forEach((m) => { m.textContent = ""; });
      th.querySelector(".sort-mark").textContent = state.sort.dir > 0 ? " ↑" : " ↓";
      renderTable(tableFiltered());
    });
  });
  $("btnClose").addEventListener("click", closeDetail);
  $("overlay").addEventListener("click", (e) => { if (e.target === $("overlay")) closeDetail(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeDetail(); });
  $("btnExportJson").addEventListener("click", exportJSON);
  $("btnExportMd").addEventListener("click", exportMarkdown);

  // 导入：结构校验后写入本地存储，刷新后生效；_user_layer 一并恢复
  $("btnImport").addEventListener("click", () => $("fileImport").click());
  $("fileImport").addEventListener("change", (e) => {
    const f = e.target.files && e.target.files[0];
    if (!f) return;
    const rd = new FileReader();
    rd.onload = () => {
      let d;
      try { d = JSON.parse(rd.result); } catch (err) { alert("JSON 解析失败：" + err.message); return; }
      const ul = d && d._user_layer;
      d = d && d._user_layer ? Object.assign({}, d) : d;
      if (d) delete d._user_layer;
      const errMsg = validateDataset(d);
      if (errMsg) { alert("结构校验失败：" + errMsg); return; }
      try { localStorage.setItem(DATA_KEY, JSON.stringify(d)); } catch (err) { alert("写入本地存储失败：" + err.message); return; }
      if (ul) {
        userLayer = { scores: ul.scores || {}, notes: ul.notes || {}, flags: ul.flags || {} };
        saveUserLayer();
      }
      location.reload();
    };
    rd.readAsText(f);
  });
}

function init() {
  loadUserLayer();
  // URL 参数共享筛选：index.html?gz=甲子&dim=year&mode=all
  const params = new URLSearchParams(location.search);
  if (params.get("gz")) { state.ganzhi = params.get("gz"); }
  if (params.get("dim") === "day" || params.get("dim") === "year" || params.get("dim") === "month") { state.dim = params.get("dim"); }
  const urlMode = params.get("mode");
  if (urlMode === "verified" || urlMode === "explore" || urlMode === "all") {
    state.mode = urlMode;
  } else {
    const savedMode = localStorage.getItem(MODE_KEY);
    state.mode = (savedMode === "verified" || savedMode === "explore" || savedMode === "all")
      ? savedMode : DEFAULT_MODE;
  }

  const meta = RAW.meta;
  const gradeN = {};
  EVENTS.forEach((e) => { gradeN[e.evidence_grade] = (gradeN[e.evidence_grade] || 0) + 1; });
  const verifiedN = EVENTS.filter((e) => (e.sources || []).some((s) => s.verified)).length;
  const arcN = EVENTS.filter((e) => e.historical_arc).length;
  const monthN = EVENTS.filter((e) => e.ganzhi.month).length;

  $("subtitle").textContent = "数据探索视图 · " + meta.time_range + " · 推算格里历";
  $("metaLine").textContent = meta.title + " · 数据格式 v" + meta.version +
    " · 生成于 " + meta.generated_at + (LOADED.imported ? " · 【已载入导入数据】" : "");

  const td = meta.three_dim || {};
  $("threeHint").innerHTML = "三维影响：方向=研究默认评分的符号（" + (td.score_known == null ? "—" : td.score_known) +
    "/" + (td.total || meta.counts.total) + "），规模=影响权重（" + (td.impact_known == null ? "—" : td.impact_known) +
    "/" + (td.total || meta.counts.total) + "），过程=事件级过程剧烈度（" + (td.registered == null ? 0 : td.registered) +
    "/" + (td.total || meta.counts.total) + " 已登记）；社会动荡=区域-时间口径未登记，保持未知。证据等级 A/B/C 只表示来源/日期可靠性，不是历史重要性；过程剧烈度也不等于社会动荡。";

  $("notice").innerHTML =
    "研究对象而非终稿：评分是可修改的分析标签。<b>默认统计模式=扩展探索</b>（非节点·非近似·非C级，" +
    (meta.counts && meta.counts.stats_eligible != null ? meta.counts.stats_eligible : "—") + " 条，仅供探索）；" +
    "已核验统计另要求 A 级（" +
    (meta.counts && meta.counts.stats_verified != null ? meta.counts.stats_verified : "—") + " 条）；" +
    "A 级 " + (gradeN.A || 0) + " 条（须有已核对一手来源）、含已核对来源共 " + verifiedN + " 条；" +
    "<b>未评价(score=null) " + (meta.counts && meta.counts.unevaluated != null ? meta.counts.unevaluated : "—") +
    " 条</b>：参与事实频率（事件计数/干支分布），不参与吉凶评分分布及其分母，与你打的个人评分分离、一律保留；" +
    "日干支由连续日序模 60 计算并经正史原文对照（见 validation.md）；" +
    "月干支已按节气月界统一计算：唯一月柱 " + monthN + " 条，交节日/跨节气月者为计算后歧义（保留候选），日期不足日精度者为未计算；" +
    (meta.counts && meta.counts.dimension_samples
      ? "各维度实际有效样本：年干支 " + meta.counts.dimension_samples.year_ganzhi +
        " · 月干支(唯一) " + meta.counts.dimension_samples.month_exact +
        "（歧义 " + meta.counts.dimension_samples.month_ambiguous + " / 未计算 " + meta.counts.dimension_samples.month_insufficient_precision +
        "）· 日干支 " + meta.counts.dimension_samples.day_ganzhi + "；" : "") +
    arcN + " 条带历史脉络（辅助阅读，不参与统计）。" +
    (LOADED.imported ? ' 【已载入导入数据】<a href="#" id="clearImport">清除导入数据，恢复内嵌版本</a>' : "") +
    (LOADED.staleImported ? ' 检测到旧版本导入缓存（低于内嵌 v' + meta.version + '），已自动清除。' : "");

  const clearBtn = $("clearImport");
  if (clearBtn) {
    clearBtn.addEventListener("click", (e) => {
      e.preventDefault();
      localStorage.removeItem(DATA_KEY);
      location.reload();
    });
  }

  initFilters();
  $("modeTabs").querySelectorAll("button").forEach((b) =>
    b.classList.toggle("on", b.getAttribute("data-mode") === state.mode));
  $("dimTabs").querySelectorAll("button").forEach((b) =>
    b.classList.toggle("on", b.getAttribute("data-dim") === state.dim));
  bind();
  render();
}

init();
</script>
</body>
</html>
"""


def attach_three_dim(data):
    """把已登记的三维影响并入页面数据；不写回正本，未登记项保持缺失。"""
    path = os.path.join(ROOT, "research", "three_dim_extended.json")
    if not os.path.exists(path):
        data["meta"]["three_dim"] = {"registered": 0, "total": len(data["events"])}
        return
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    rows = raw.get("events", [])
    by_id = {e["id"]: e for e in data["events"]}
    assert len(rows) == 154, "三维底表应为 154 条"
    basis = {}
    for r in rows:
        ev = by_id.get(r["id"])
        assert ev is not None, "三维底表引用未知事件 %s" % r["id"]
        sc = ev["evaluation"]["score"]
        sign = 0 if sc is None else (1 if sc > 0 else (-1 if sc < 0 else 0))
        assert r["sign"] == sign, "三维方向与主库评分不一致: %s" % r["id"]
        assert r["magnitude"] == ev.get("impact_weight"), "三维规模与影响权重不一致: %s" % r["id"]
        assert 1 <= int(r["turbulence"]) <= 5, "过程剧烈度越界: %s" % r["id"]
        assert r["basis"] in ("manual", "evidence", "heuristic"), "未知三维依据: %s" % r["id"]
        basis[r["basis"]] = basis.get(r["basis"], 0) + 1
        ev["three"] = {
            "sign": r["sign"],
            "magnitude": r["magnitude"],
            "turbulence": r["turbulence"],
            "basis": r["basis"],
            "turb_note": r.get("turb_note") or "",
        }
    data["meta"]["three_dim"] = {
        "registered": len(rows),
        "total": len(data["events"]),
        "basis": basis,
        "score_known": sum(1 for e in data["events"] if e["evaluation"]["score"] is not None),
        "impact_known": sum(1 for e in data["events"] if e.get("impact_weight") is not None),
        "source": "research/three_dim_extended.json",
        "note": "sign=评分符号；magnitude=影响权重；turbulence=事件级过程剧烈度，仅已登记项有值；社会动荡按区域-时间口径未登记。",
    }


def main():
    with open(DATA, encoding="utf-8") as f:
        data = json.load(f)
    attach_three_dim(data)
    html = TEMPLATE.replace("__DATA__", json.dumps(data, ensure_ascii=False))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print("写入 %s (%d 条事件, %.1f KB)" % (os.path.abspath(OUT), len(data["events"]), len(html) / 1024.0))


if __name__ == "__main__":
    main()
