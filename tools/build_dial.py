# -*- coding: utf-8 -*-
"""生成 dial.html: 六十甲子圆盘视图 (年干支=扇区, 半径=年代, 颜色=评价)"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "events.sample.json")
OUT = os.path.join(ROOT, "dial.html")


TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<link rel="icon" href="data:,">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>历史干支实验室 · 六十甲子圆盘</title>
<style>
  :root {
    --bg: #0e1014;
    --panel: #161920;
    --line: #2a2f3a;
    --text: #e9e4d8;
    --muted: #9aa0ab;
    --gold: #c9a86a;
    --gold-dim: #8a744a;
  }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; background: var(--bg); color: var(--text); }
  body { font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans SC", system-ui, sans-serif; font-size: 14px; }
  h1, .serif { font-family: "Noto Serif SC", "Source Han Serif SC", "Songti SC", STSong, SimSun, serif; }
  a { color: var(--gold); text-decoration: none; }
  a:hover { text-decoration: underline; }
  .wrap { max-width: 1060px; margin: 0 auto; padding: 22px 20px 36px; }
  header { border-bottom: 1px solid var(--line); padding-bottom: 16px; margin-bottom: 18px; }
  .title-row { display: flex; align-items: baseline; gap: 14px; flex-wrap: wrap; }
  h1 { font-size: 24px; margin: 0; letter-spacing: 2px; color: var(--gold); font-weight: 600; }
  .subtitle { color: var(--muted); font-size: 13px; }
  .nav { margin-left: auto; font-size: 13px; }
  .notice {
    margin-top: 12px; padding: 9px 13px; border: 1px dashed var(--gold-dim);
    background: rgba(201,168,106,.06); border-radius: 6px; font-size: 12.5px; color: #d6cbb4;
  }
  .controls {
    display: flex; flex-wrap: wrap; gap: 8px 18px; align-items: center;
    background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 10px 14px;
  }
  .stage { display: flex; justify-content: center; margin-top: 10px; }
  #dial { width: min(calc(100vw - 48px), 760px); height: auto; overflow: visible; }
  .stage { overflow: visible; }
  svg text { user-select: none; }
  .legend { display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: center; }
  .lg { display: flex; align-items: center; gap: 7px; cursor: pointer; user-select: none;
        padding: 2px 7px; border-radius: 5px; border: 1px solid transparent; font-size: 12.5px; }
  .lg:hover { background: rgba(255,255,255,.04); }
  .lg.off { opacity: .32; }
  .lg .dot { width: 10px; height: 10px; border-radius: 50%; flex: none; }
  .lg .nm { color: var(--muted); }
  .lg .ct { color: var(--text); font-variant-numeric: tabular-nums; }
  .chk { display: flex; gap: 14px; margin-left: auto; }
  .chk label { display: flex; align-items: center; gap: 6px; color: var(--muted); font-size: 12.5px; cursor: pointer; }
  .stat-line { width: 100%; color: #6f7787; font-size: 12px; margin-top: 2px; }
  .stat-line b { color: #cfc6b2; font-weight: 600; }
  svg { width: 100%; height: auto; display: block; }
  .gz-label { font-size: 11.5px; fill: #8b93a5; font-family: "Noto Serif SC", "Songti SC", SimSun, serif; }
  .gz-label.gold { fill: var(--gold); }
  .guide { font-size: 9.5px; fill: #5b6373; font-variant-numeric: tabular-nums; }
  .hub-t { fill: var(--gold); font-size: 15px; letter-spacing: 2px; font-family: "Noto Serif SC", "Songti SC", SimSun, serif; }
  .hub-s { fill: #7d8698; font-size: 10.5px; }
  .ev { cursor: pointer; transition: opacity .15s; }
  .ev:hover { stroke-width: 2.5px; }
  .evg.hidden { display: none; }
  .evg.sel .ev { stroke-width: 2.4; }
  .sector { cursor: pointer; }
  .sector:hover { fill: rgba(201,168,106,0.07); }
  #tip {
    position: fixed; pointer-events: auto; z-index: 10; max-width: 330px;
    max-height: calc(100vh - 36px); overflow-y: auto;
    background: #1c2029; border: 1px solid var(--gold-dim); border-radius: 7px;
    padding: 9px 12px; font-size: 12.5px; line-height: 1.65; display: none;
    box-shadow: 0 6px 24px rgba(0,0,0,.5);
  }
  #tip .t-name { color: var(--text); font-size: 13.5px; font-family: "Noto Serif SC", "Songti SC", SimSun, serif; }
  #tip .t-line { color: var(--muted); }
  #tip .t-line b { color: #cfc6b2; font-weight: 600; }
  #tip .t-link { color: #b8c0cb; padding: 1px 0; }
  #tip .t-link:hover { color: var(--gold); }
  .pill { display: inline-block; padding: 0 7px; margin-right: 5px; border-radius: 9px;
          font-size: 11px; line-height: 17px; border: 1px solid var(--line); color: var(--muted); }
  .pill.a { color: var(--gold); border-color: var(--gold-dim); }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="title-row">
      <h1>六十甲子圆盘</h1>
      <span class="subtitle">年干支 = 扇区 · 半径 = 年代(越古越靠内) · 颜色 = 评价</span>
      <span class="nav"><a href="index.html">← 表格视图</a><span style="color:#3a4150;margin:0 10px;">·</span><a href="research.html">研究工作台</a></span>
    </div>
    <div class="notice">
      外圈 60 刻 = 六十甲子一周（甲子居顶、顺时针）。每个事件按<strong>年干支</strong>落到对应扇区，
      沿半径按公元年份由内向外展开；颜色表示五档评价（绿=正面，红=负面，灰=中性，深灰=未评价）。
      空心点=节点事件，外圈细环=评价存在争议。悬停查看详情。<br>
      未评价（score=null）为灰蓝色点：参与事实频率与图例计数，不参与吉凶评分统计；点击图例可单独筛选/隐藏未评价。
      多年累计过程（如 1044—1057 庆历嘉祐敕增）不取单一年干支，故不出现在圆盘上。<br>
      月干支：已按节气月界统一计算（见悬停详情；交节日或跨节气月者为计算后歧义，日期不足日精度者为未计算）。月干支覆盖是干支计算覆盖率，与日期精度无关。
    </div>
  </header>
  <div class="controls">
    <div class="legend" id="legend"></div>
    <div class="chk">
      <label><input type="checkbox" id="strict"> 扩展探索样本（非近似·非C）</label>
      <label><input type="checkbox" id="onlyA"> 仅 A 级</label>
      <label><input type="checkbox" id="hideNode"> 隐藏节点</label>
      <label><input type="checkbox" id="onlyNode"> 仅看节点</label>
    </div>
    <div class="stat-line" id="stat"></div>
  </div>
  <div class="stage"><svg id="dial" viewBox="0 0 900 900" role="img" aria-label="六十甲子圆盘"></svg></div>
  <div class="notice" style="margin-top:14px">
    <strong>读图：</strong>同一扇区的点 = 同一年干支，相隔 60 年一颗，沿辐条由内向外；外圈刻度与年干支一一对应。
    颜色=五档评价（灰色实心=已评价中性；深灰=未评价）；空心点=节点，细环=评价有争议。悬停查看详情，点击固定提示框；<b>点击扇区</b>可看该干支全部事件并跳转表格筛选；
    <b>滚轮缩放、双击复位</b>。注意：扇区角度与半径均由年份机械决定，排布规律本身不是统计发现。<br>
    <b>三维：</b>方向=评分符号，规模=影响权重；过程=事件级旧底表（154/1003），社会动荡按<a href="research/动荡度量_三维修正_20260616.md" target="_blank" rel="noopener" style="color:inherit">区域-时间口径</a>未登记；证据等级 A/B/C 只表示来源/日期可靠性，不是历史重要性。
  </div>
</div>
<div id="tip"></div>
<script>
const DATA = {data};
</script>
<script>
(function () {
  const W = 900, CX = 450, CY = 450;
  const R_MIN = 112, R_MAX = 352;           // 事件区半径
  const R_TICK0 = 358, R_TICK1 = 366;       // 刻度环
  const R_LABEL = 388;                      // 干支标签
  const Y_MIN = -840, Y_MAX = 2020;         // 年代映射区间
  const COLORS = { "2": "#4fb98c", "1": "#7fa86f", "0": "#8089a0", "-1": "#c2914f", "-2": "#c46156", "?": "#5a6272" };
  const SCORE_NAME = { "2": "重大正面", "1": "一般正面", "0": "中性/难判", "-1": "一般负面", "-2": "重大负面", "?": "未评价" };

  const svg = document.getElementById("dial");
  const NS = "http://www.w3.org/2000/svg";
  function el(tag, attrs, parent) {
    const n = document.createElementNS(NS, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  const rad = (deg) => (deg - 90) * Math.PI / 180;
  const px = (r, deg) => CX + r * Math.cos(rad(deg));
  const py = (r, deg) => CY + r * Math.sin(rad(deg));
  const slotDeg = (i) => i * 6;             // 0 = 顶部, 顺时针

  function yearOf(ev) {
    return ev.gregorian.start.year;
  }
  function radiusOf(ev) {
    const t = Math.max(0, Math.min(1, (yearOf(ev) - Y_MIN) / (Y_MAX - Y_MIN)));
    return R_MIN + t * (R_MAX - R_MIN);
  }
  function jitter(id, span) {
    let h = 0;
    for (let i = 0; i < id.length; i++) h = (h * 31 + id.charCodeAt(i)) >>> 0;
    return ((h % 1000) / 1000 - 0.5) * span;
  }

  // 60 甲子表(需要先建，供导引环选择空隙扇区)
  const stems = "甲乙丙丁戊己庚辛壬癸", branches = "子丑寅卯辰巳午未申酉戌亥";
  const gzList = [];
  for (let i = 0; i < 60; i++) gzList.push(stems[i % 10] + branches[i % 12]);
  function gzIndex(gz) { return gzList.indexOf(gz); }
  const slotCount = new Array(60).fill(0);
  for (const ev of DATA.events) {
    const i = gzIndex(ev.ganzhi.year);
    if (i >= 0) slotCount[i]++;
  }
  let gapSlot = 0;
  for (let i = 0; i < 60; i++) if (slotCount[i] < slotCount[gapSlot]) gapSlot = i;
  const gapDeg = slotDeg(gapSlot) + 3;

  // 背景环
  el("circle", { cx: CX, cy: CY, r: R_MAX + 14, fill: "none", stroke: "#202633", "stroke-width": 1 }, svg);
  el("circle", { cx: CX, cy: CY, r: R_MIN - 10, fill: "none", stroke: "#202633", "stroke-width": 1 }, svg);

  // 年代导引环(标签统一放在事件最少的扇区中线上)
  const GUIDES = [-800, -500, -200, 100, 400, 700, 1000, 1300, 1600, 1900];
  for (const y of GUIDES) {
    const t = (y - Y_MIN) / (Y_MAX - Y_MIN);
    const r = R_MIN + t * (R_MAX - R_MIN);
    el("circle", { cx: CX, cy: CY, r: r, fill: "none", stroke: "#1c212c", "stroke-width": 1 }, svg);
    el("text", {
      x: px(r, gapDeg), y: py(r, gapDeg), class: "guide", "text-anchor": "middle",
      style: "paint-order:stroke;stroke:#0b0d12;stroke-width:3.2px;stroke-linejoin:round"
    }, svg).textContent = (y < 0 ? "前" + (-y) : y + "年");
  }

  // 60 刻度 + 扇区细线 + 标签
  for (let i = 0; i < 60; i++) {
    const deg = slotDeg(i);
    const long = i % 5 === 0;
    el("line", {
      x1: px(R_TICK0, deg), y1: py(R_TICK0, deg),
      x2: px(long ? R_TICK1 : R_TICK1 - 3, deg), y2: py(long ? R_TICK1 : R_TICK1 - 3, deg),
      stroke: i === 0 ? "#c9a86a" : (long ? "#4a5262" : "#333a48"), "stroke-width": i === 0 ? 2 : 1
    }, svg);
    el("line", {
      x1: px(R_MIN - 6, deg), y1: py(R_MIN - 6, deg),
      x2: px(R_MAX + 6, deg), y2: py(R_MAX + 6, deg),
      stroke: "#161b24", "stroke-width": 1
    }, svg);
    const a = slotDeg(i) + 3; // 标签落在两刻度之间
    el("text", {
      x: px(R_LABEL - 6, a), y: py(R_LABEL - 6, a),
      class: "gz-label" + (i % 10 === 0 ? " gold" : ""),
      "text-anchor": "middle", "dominant-baseline": "middle"
    }, svg).textContent = gzList[i];
  }

  // 中心 hub
  el("circle", { cx: CX, cy: CY, r: 78, fill: "#12151c", stroke: "#2a2f3a", "stroke-width": 1 }, svg);
  el("text", { x: CX, y: CY - 10, class: "hub-t", "text-anchor": "middle" }, svg).textContent = "六十甲子";
  el("text", { x: CX, y: CY + 14, class: "hub-s", "text-anchor": "middle" }, svg)
    .textContent = DATA.meta.counts.total + " 条事件 · 年干支定位";
  el("text", { x: CX, y: CY + 30, class: "hub-s", "text-anchor": "middle" }, svg)
    .textContent = "外圈刻度 = 年干支一周";

  // 事件点: 每个事件一个 <g>, 内含(可选)争议环 + 主点
  const tip = document.getElementById("tip");
  // 扇区热区（点击查看该干支全部事件）
  function sectorPath(r1, r2, a1, a2) {
    return "M" + px(r2, a1) + " " + py(r2, a1) +
      "A" + r2 + "," + r2 + " 0 0 1 " + px(r2, a2) + " " + py(r2, a2) +
      "L" + px(r1, a2) + " " + py(r1, a2) +
      "A" + r1 + "," + r1 + " 0 0 0 " + px(r1, a1) + " " + py(r1, a1) + "Z";
  }
  const slotEvents = {};
  const sectorLayer = el("g", { class: "sectors" }, svg);
  for (let i = 0; i < 60; i++) {
    const deg = slotDeg(i) + 3;
    const path = el("path", {
      d: sectorPath(R_MIN - 8, R_MAX + 8, deg - 3.2, deg + 3.2),
      fill: "rgba(201,168,106,0.02)", stroke: "none", class: "sector",
      "data-i": i
    }, sectorLayer);
    path._gz = gzList[i];
  }

  const gEvents = el("g", {}, svg);
  for (const ev of DATA.events) {
    const gz = ev.ganzhi.year;
    if (!gz) continue;
    const i = gzIndex(gz);
    (slotEvents[gz] = slotEvents[gz] || []).push(ev);
    const deg = slotDeg(i) + jitter(ev.id, 2.6);
    const r = radiusOf(ev) + jitter(ev.id + "r", 5);
    const score = ev.evaluation.score == null ? "?" : String(ev.evaluation.score);
    const color = COLORS[score] || "#8089a0";
    const isNode = ev.kind === "node";
    const g = el("g", {
      class: "evg",
      "data-score": score,
      "data-grade": ev.evidence_grade,
      "data-kind": ev.kind,
      "data-gz": gz,
      "data-eligible": ev.stats_eligible ? "1" : "0",
      "data-datekind": ev.date_kind || "exact"
    }, gEvents);
    if (ev.evaluation.contested) {
      el("circle", {
        cx: px(r, deg), cy: py(r, deg), r: isNode ? 4.7 : 5.0,
        fill: "none", stroke: "rgba(233,228,216,.30)", "stroke-width": 1,
        "pointer-events": "none"
      }, g);
    }
    const dot = el("circle", {
      cx: px(r, deg), cy: py(r, deg), r: isNode ? 3.1 : 3.5,
      fill: isNode ? "#0e1014" : color,
      stroke: color, "stroke-width": isNode ? 1.6 : 1,
      class: "ev"
    }, g);
    dot._ev = ev;
  }
  for (const gz of Object.keys(slotEvents)) {
    slotEvents[gz].sort((a, b) => {
      const sa = a.gregorian.start, sb = b.gregorian.start;
      return (sa.year - sb.year) || ((sa.month || 0) - (sb.month || 0)) || ((sa.day || 0) - (sb.day || 0));
    });
  }

  // 提示框
  function showTip(ev, x, y, list) {
    const s = ev.evaluation.score == null ? "?" : String(ev.evaluation.score);
    const sn = SCORE_NAME[s] || "";
    const tags = [];
    if (ev.evidence_grade === "A") tags.push('<span class="pill a">A 级</span>');
    if (ev.kind === "node") tags.push('<span class="pill">节点</span>');
    if (ev.date_kind === "approx") tags.push('<span class="pill">近似日期</span>');
    if (ev.evaluation.contested) tags.push('<span class="pill">评价有争议</span>');
    const arc = ev.historical_arc;
    if (arc) tags.push('<span class="pill a">有历史脉络</span>');
    const y0 = ev.gregorian.start.year;
    const yr = (y0 < 0 ? "前" + (-y0) : y0 + "年");
    let listHtml = "";
    if (list) {
      listHtml = '<div class="t-line" style="margin-top:6px;border-top:1px solid #2a2f3a;padding-top:5px"><b>' +
        ev.ganzhi.year + " 扇区全部 " + list.length + " 条事件：</b></div>" +
        list.map((e2, idx) => {
          const y2 = e2.gregorian.start.year;
          const yy = y2 < 0 ? "前" + (-y2) : y2;
          return '<div class="t-link" data-i="' + idx + '">' + yy + " · " + e2.name +
            (e2.id === ev.id ? "（当前）" : "") + "</div>";
        }).join("") +
        '<div class="t-link" style="color:var(--gold)"><a href="index.html?gz=' +
        encodeURIComponent(ev.ganzhi.year) + '&mode=all&dim=year" target="_blank" style="color:inherit">在表格视图中筛选「' +
        ev.ganzhi.year + '」全部事件 →</a></div>';
    }
    tip.innerHTML = '<div class="t-name">' + ev.name + '</div>' +
      '<div class="t-line"><b>' + ev.ganzhi.year + '年</b>' +
      (ev.ganzhi.month ? ' · 月干支 ' + ev.ganzhi.month : '') +
      ' · ' + yr + ' · ' + ev.gregorian.display + '</div>' +
      '<div class="t-line">' + ev.period + ' · ' + ev.category + ' · ' + (s === "?" ? "未评价（score=null：进事实频率、不进吉凶统计）" : "评分 " + s + " " + sn) + '</div>' +
      (() => {
        const sc = ev.evaluation.score;
        const sign = sc == null ? null : (sc > 0 ? 1 : sc < 0 ? -1 : 0);
        const dir = sign == null ? "未评价" : (sign < 0 ? "负向" : sign > 0 ? "正向" : "中性") +
          (ev.evaluation.contested ? "（争议）" : "");
        const mag = ev.impact_weight == null ? "未评估" : ev.impact_weight + "/5";
        const turb = ev.three ? ev.three.turbulence + "/5" : "未登记";
        return '<div class="t-line"><b>三维</b> ' + dir + ' · 规模 ' + mag + ' · 过程 ' + turb + '</div>' +
          '<div class="t-line" style="color:#7d8698">证据等级 ' + ev.evidence_grade + ' 单列；' +
          (ev.three ? '过程为事件级旧底表，社会动荡未登记' : '过程与社会动荡均未登记') + '</div>';
      })() +
      (ev.historical_arc ? '<div class="t-line" style="margin-top:3px;color:#8d8676">脉络：' + ev.historical_arc.causal_status + '（详见表格视图）</div>' : "") +
      (tags.length ? '<div style="margin-top:4px">' + tags.join("") + '</div>' : "") +
      listHtml +
      '<div class="t-link" style="margin-top:5px;border-top:1px solid #2a2f3a;padding-top:5px">' +
      '<a href="research.html#eventEntry" style="color:inherit">去研究工作台按事件或日期检索 →</a></div>';
    tip.style.display = "block";
    const pad = 14;
    let left = x + pad, top = y + pad;
    const r = tip.getBoundingClientRect();
    if (left + r.width > innerWidth - 8) left = x - r.width - pad;
    if (top + r.height > innerHeight - 8) top = y - r.height - pad;
    tip.style.left = left + "px";
    tip.style.top = top + "px";
    // 列表项：点击切换查看该事件
    if (list) {
      tip.querySelectorAll(".t-link[data-i]").forEach((node) => {
        node.style.cursor = "pointer";
        node.addEventListener("click", (e3) => {
          e3.stopPropagation();
          showTip(list[parseInt(node.getAttribute("data-i"), 10)], x, y, list);
        });
      });
    }
  }
  let pinned = false;
  gEvents.addEventListener("mousemove", (e) => {
    if (pinned) return;
    if (e.target._ev) {
      const ev = e.target._ev;
      showTip(ev, e.clientX, e.clientY, slotEvents[ev.ganzhi.year] || null);
    } else tip.style.display = "none";
  });
  gEvents.addEventListener("mouseleave", () => { if (!pinned) tip.style.display = "none"; });
  gEvents.addEventListener("click", (e) => {
    if (!e.target._ev) return;
    pinned = !pinned;
    if (pinned) {
      const ev = e.target._ev;
      showTip(ev, e.clientX, e.clientY, slotEvents[ev.ganzhi.year] || null);
    } else tip.style.display = "none";
  });

  // 扇区点击：高亮该干支 + 显示全部事件
  let selectedGz = null;
  function selectSector(gz, clientX, clientY) {
    selectedGz = selectedGz === gz ? null : gz;
    for (const g of gEvents.children) {
      g.classList.toggle("sel", !!selectedGz && g.dataset.gz === selectedGz);
    }
    for (const p of sectorLayer.children) {
      p.setAttribute("fill", p._gz === selectedGz ? "rgba(201,168,106,0.10)" : "rgba(201,168,106,0.02)");
    }
    const list = slotEvents[selectedGz] || [];
    if (selectedGz && list.length) {
      pinned = true;
      const first = list[0];
      const rect = svg.getBoundingClientRect();
      showTip(first, clientX != null ? clientX : rect.left + rect.width / 2,
        clientY != null ? clientY : rect.top + rect.height / 2, list);
    } else if (!selectedGz) {
      pinned = false;
      tip.style.display = "none";
    }
  }
  sectorLayer.addEventListener("click", (e) => {
    const t = e.target;
    if (t && t._gz) {
      e.stopPropagation();
      selectSector(t._gz, e.clientX, e.clientY);
    }
  });

  document.addEventListener("click", (e) => {
    if (tip.contains(e.target)) return;
    if (!e.target._ev && !(e.target._gz) && pinned) { pinned = false; tip.style.display = "none"; }
  });

  // 滚轮缩放 / 双击复位
  const VB0 = { x: 0, y: 0, w: 900, h: 900 };
  let vb = { ...VB0 };
  function applyVB() { svg.setAttribute("viewBox", vb.x + " " + vb.y + " " + vb.w + " " + vb.h); }
  svg.addEventListener("wheel", (e) => {
    e.preventDefault();
    const rect = svg.getBoundingClientRect();
    const mx = vb.x + (e.clientX - rect.left) / rect.width * vb.w;
    const my = vb.y + (e.clientY - rect.top) / rect.height * vb.h;
    const k = e.deltaY < 0 ? 0.85 : 1 / 0.85;
    const nw = Math.max(180, Math.min(900, vb.w * k));
    const scale = nw / vb.w;
    vb = { x: mx - (mx - vb.x) * scale, y: my - (my - vb.y) * scale, w: nw, h: nw };
    applyVB();
  }, { passive: false });
  svg.addEventListener("dblclick", () => { vb = { ...VB0 }; applyVB(); });

  // 图例 + 筛选
  const legend = document.getElementById("legend");
  const cats = [
    { s: "2", n: "重大正面 (+2)" }, { s: "1", n: "一般正面 (+1)" },
    { s: "0", n: "中性/难判 (0)" }, { s: "-1", n: "一般负面 (−1)" }, { s: "-2", n: "重大负面 (−2)" },
    { s: "?", n: "未评价 (null)" },
  ];
  const count = {};
  for (const ev of DATA.events) {
    const k = ev.evaluation.score == null ? "?" : String(ev.evaluation.score);
    count[k] = (count[k] || 0) + 1;
  }
  const off = new Set();
  function applyVis() {
    const onlyA = document.getElementById("onlyA").checked;
    const hideNode = document.getElementById("hideNode").checked;
    const strict = document.getElementById("strict").checked;
    const onlyNode = document.getElementById("onlyNode").checked;
    for (const g of gEvents.children) {
      const hide = off.has(g.dataset.score) ||
        (onlyA && g.dataset.grade !== "A") ||
        (hideNode && g.dataset.kind === "node") ||
        (strict && g.dataset.eligible !== "1") ||
        (onlyNode && g.dataset.kind !== "node");
      g.classList.toggle("hidden", hide);
    }
  }
  for (const c of cats) {
    const row = document.createElement("div");
    row.className = "lg";
    row.innerHTML = '<span class="dot" style="background:' + COLORS[c.s] + '"></span>' +
      '<span class="nm">' + c.n + '</span><span class="ct">' + (count[c.s] || 0) + '</span>';
    row.onclick = () => {
      if (off.has(c.s)) off.delete(c.s); else off.add(c.s);
      row.classList.toggle("off", off.has(c.s));
      applyVis();
    };
    legend.appendChild(row);
  }
  document.getElementById("onlyA").onchange = applyVis;
  document.getElementById("hideNode").onchange = applyVis;
  document.getElementById("strict").onchange = applyVis;
  document.getElementById("onlyNode").onchange = applyVis;

  // 统计
  const meta = DATA.meta;
  const strictN = DATA.events.filter((e) => e.stats_eligible).length;
  document.getElementById("stat").innerHTML =
    "共 <b>" + meta.counts.total + " 条</b> · 扩展样本 " + strictN +
    " · 日精度 " + (meta.counts.precision.day || 0) +
    " · 月干支覆盖 " + DATA.events.filter((e) => e.ganzhi.month).length +
    " · A 级 " + (meta.counts.grade.A || 0) + " · 争议标记 " + meta.counts.contested +
    " · 未评价 " + (count["?"] || 0) +
    " · 覆盖年干支 " + new Set(DATA.events.map(e => e.ganzhi.year).filter(Boolean)).size + "/60" +
    " · 数据 v" + meta.version + "（" + meta.generated_at + "）";

  // 深链：dial.html?gz=甲子
  const gzParam = new URLSearchParams(location.search).get("gz");
  if (gzParam && gzIndex(gzParam) >= 0) {
    requestAnimationFrame(() => selectSector(gzParam, null, null));
  }
})();
</script>
</body>
</html>
"""


def main():
    with open(SRC, encoding="utf-8") as f:
        data = json.load(f)

    three_path = os.path.join(ROOT, "research", "three_dim_extended.json")
    three_raw = []
    if os.path.exists(three_path):
        with open(three_path, encoding="utf-8") as f:
            three_raw = json.load(f).get("events", [])
    assert len(three_raw) == 154, "三维底表应为 154 条"
    three_by_id = {r["id"]: r for r in three_raw}
    ev_by_id = {e["id"]: e for e in data["events"]}
    for r in three_raw:
        ev = ev_by_id.get(r["id"])
        assert ev is not None, "三维底表引用未知事件 %s" % r["id"]
        sc = ev["evaluation"]["score"]
        sign = 0 if sc is None else (1 if sc > 0 else (-1 if sc < 0 else 0))
        assert r["sign"] == sign, "三维方向与主库评分不一致: %s" % r["id"]
        assert r["magnitude"] == ev.get("impact_weight"), "三维规模与影响权重不一致: %s" % r["id"]
        assert 1 <= int(r["turbulence"]) <= 5
        assert r["basis"] in ("manual", "evidence", "heuristic")
    data["meta"]["three_dim"] = {
        "registered": len(three_raw),
        "total": len(data["events"]),
        "score_known": sum(1 for e in data["events"] if e["evaluation"]["score"] is not None),
        "impact_known": sum(1 for e in data["events"] if e.get("impact_weight") is not None),
    }

    payload = {
        "meta": data["meta"],
        "events": [
            {
                "id": e["id"],
                "name": e["name"],
                "period": e["period"],
                "category": e["category"],
                "kind": e["kind"],
                "ganzhi": e["ganzhi"],
                "gregorian": {
                    "start": e["gregorian"]["start"],
                    "display": e["gregorian"]["display"],
                },
                "evaluation": {
                    "score": e["evaluation"]["score"],
                    "contested": e["evaluation"]["contested"],
                },
                "historical_arc": e.get("historical_arc"),
                "evidence_grade": e["evidence_grade"],
                "impact_weight": e.get("impact_weight"),
                "three": three_by_id.get(e["id"]),
                "stats_eligible": bool(e.get("stats_eligible")),
                "date_kind": e.get("date_kind", "exact"),
            }
            for e in data["events"]
            if e["ganzhi"].get("year")
        ],
    }

    html = TEMPLATE.replace("{data}", json.dumps(payload, ensure_ascii=False))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    n = len(payload["events"])
    print("写入 %s: %d 个事件点" % (OUT, n))


if __name__ == "__main__":
    main()
