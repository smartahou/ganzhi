const DATA = {
  corpus: null,
  kb: null,
  algorithms: null,
  coverage: null,
  examples: null,
  contract: null,
  interpretations: null,
  demo: null,
};

const state = {
  route: "home",
  arg: null,
  chapterId: null,
  entryId: null,
  category: "all",
  kbQuery: "",
  algQuery: "",
  sidebarQuery: "",
  readingMode: "original",
  chart: null,
  selectedLuck: 0,
  selectedYear: null,
  stepMode: false,
  revealedRules: 99,
  examples: [],
  chartLoading: false,
  chartError: null,
  graphMode: "list",
  algFilter: "all",
  report: null,
  reportSource: "",
  reportFilter: "all",
  reportLoading: false,
  reportError: null,
  reportRequested: false,
  reportMeta: null,
  reportMetaLoaded: false,
  kbIndex: null,
  kbIndexLoaded: false,
  lastFocus: null,
};

const STATUS = {
  determined: "已确定",
  partial: "部分可算",
  insufficient: "条件不足",
  pending: "待研究层",
  disputed: "存在争议",
  not_triggered: "未触发",
  original_excerpt: "原典摘录",
  baseline: "基线",
  research: "研究层",
};

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
}

function escRe(s) {
  return String(s).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function chapterById(id) {
  return DATA.corpus?.chapters?.find((c) => c.id === id) || null;
}
function entryById(id) {
  return DATA.kb?.entries?.find((e) => e.id === id) || null;
}
function algorithmById(id) {
  return DATA.algorithms?.algorithms?.find((a) => a.id === id) || null;
}

function termMap() {
  const map = {};
  for (const e of DATA.kb?.entries || []) {
    map[e.term] = e.id;
    for (const a of e.aliases || []) map[a] = e.id;
  }
  return map;
}

function statusChip(status, text) {
  return `<span class="status ${esc(status)}">${esc(text || STATUS[status] || status || "未知")}</span>`;
}

function navTo(route, arg) {
  location.hash = `#/${route}${arg ? "/" + encodeURIComponent(arg) : ""}`;
}

async function loadJSON(path) {
  const res = await fetch(path, { cache: "no-store" });
  if (!res.ok) throw new Error(`${path} ${res.status}`);
  return res.json();
}

async function boot() {
  try {
    const [corpus, kb, algorithms, coverage, examples, contract, interpretations, demo] = await Promise.all([
      loadJSON("./data/corpus.json"),
      loadJSON("./data/knowledge.json"),
      loadJSON("./data/algorithms.json"),
      loadJSON("./data/coverage.json"),
      loadJSON("./data/examples.json"),
      loadJSON("./data/engine_contract.json"),
      loadJSON("./data/interpretations.json"),
      loadJSON("./data/demo_chart.json"),
    ]);
    Object.assign(DATA, { corpus, kb, algorithms, coverage, examples, contract, interpretations, demo });
    state.examples = examples.examples || [];
    const saved = localStorage.getItem("yuanhai.chart");
    state.chart = saved ? JSON.parse(saved) : demo;
    state.selectedYear = state.chart?.annual?.[0]?.year || 2026;
    const status = $("#data-status");
    status.textContent = "原典层已就绪 · 研究层待接入";
    status.classList.add("ready");
    loadJSON("/api/report/meta").then((m) => {
      if (m && m.engine && m.engine.available) {
        status.textContent = "原典层已就绪 · 研究引擎已接入";
      }
    }).catch(() => {});
    bindGlobal();
    route();
  } catch (err) {
    console.error(err);
    const status = $("#data-status");
    status.textContent = "数据加载失败";
    status.classList.add("error");
    $("#main").innerHTML = `
      <div class="page-head"><div><div class="eyebrow">Data</div><h1>无法载入研究数据</h1></div></div>
      <div class="pending-box">
        <p><strong>请通过本地服务器打开本模块。</strong></p>
        <p class="small">在项目根目录运行：<span class="mono">python yuanhai/server.py</span>，然后访问 <span class="mono">http://127.0.0.1:8765/</span>。</p>
        <p class="small muted">错误：${esc(err.message)}</p>
      </div>`;
  }
}

function bindGlobal() {
  window.addEventListener("hashchange", route);
  document.addEventListener("click", (ev) => {
    const nav = ev.target.closest("[data-nav]");
    if (nav) {
      ev.preventDefault();
      navTo(nav.dataset.nav, nav.dataset.arg || "");
      return;
    }
    const rsample = ev.target.closest("[data-report-sample]");
    if (rsample) {
      ev.preventDefault();
      loadReportSample(rsample.dataset.reportSample);
      return;
    }
    const rgen = ev.target.closest("[data-report-generate]");
    if (rgen) {
      ev.preventDefault();
      generateReportFromChart();
      return;
    }
    const rjump = ev.target.closest("[data-rule-jump]");
    if (rjump) {
      ev.preventDefault();
      jumpToRule(rjump.dataset.ruleJump);
      return;
    }
    const psg = ev.target.closest("[data-passage]");
    if (psg) {
      ev.preventDefault();
      openPassage(psg.dataset.passage);
      return;
    }
    const kbalg = ev.target.closest("[data-kb-alg]");
    if (kbalg) {
      ev.preventDefault();
      openKbAlgorithm(kbalg.dataset.kbAlg);
      return;
    }
    const term = ev.target.closest("[data-entry]");
    if (term && !term.closest("#search-results")) {
      ev.preventDefault();
      if (state.route === "knowledge" && term.closest("#main") && state.graphMode !== "graph") {
        state.entryId = term.dataset.entry;
        renderKnowledge();
      } else {
        openEntry(term.dataset.entry);
      }
      return;
    }
    const ch = ev.target.closest("[data-chapter]");
    if (ch) {
      ev.preventDefault();
      navTo("read", ch.dataset.chapter);
      if (ch.dataset.para) state.arg = ch.dataset.chapter;
      return;
    }
    const rule = ev.target.closest("[data-rule]");
    if (rule) {
      ev.preventDefault();
      openRule(rule.dataset.rule);
      return;
    }
    const alg = ev.target.closest("[data-alg]");
    if (alg) {
      ev.preventDefault();
      openAlgorithm(alg.dataset.alg);
      return;
    }
    const ex = ev.target.closest("[data-example]");
    if (ex) {
      ev.preventDefault();
      openExample(ex.dataset.example);
      return;
    }
    const cat = ev.target.closest("[data-category]");
    if (cat) {
      state.category = cat.dataset.category;
      renderKnowledge();
      return;
    }
    const luck = ev.target.closest("[data-luck]");
    if (luck) {
      state.selectedLuck = Number(luck.dataset.luck);
      renderChart();
      return;
    }
    const year = ev.target.closest("[data-year]");
    if (year) {
      state.selectedYear = Number(year.dataset.year);
      renderChart();
      return;
    }
    if (ev.target.closest("#inspector-close") || ev.target.id === "scrim") {
      closeInspector();
    }
  });
  $("#search-toggle").addEventListener("click", openSearch);
  $("#search-close").addEventListener("click", closeSearch);
  $("#global-search").addEventListener("input", (e) => renderSearch(e.target.value));
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      closeSearch();
      closeInspector();
    }
    if (e.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) {
      e.preventDefault();
      openSearch();
    }
  });
}

function route() {
  const raw = location.hash.replace(/^#\/?/, "");
  const [routeName, arg] = raw.split("/");
  state.route = routeName || "home";
  state.arg = arg ? decodeURIComponent(arg) : null;
  $$(".nav a").forEach((a) => a.classList.toggle("active", a.dataset.route === state.route));
  window.scrollTo({ top: 0, behavior: "auto" });
  const main = $("#main");
  main.innerHTML = "";
  if (state.route === "home") renderHome();
  else if (state.route === "read") renderRead(state.arg);
  else if (state.route === "knowledge") renderKnowledge();
  else if (state.route === "chart") renderChart();
  else if (state.route === "report") renderReport();
  else if (state.route === "examples") renderExamples();
  else if (state.route === "algorithms") renderAlgorithms();
  else if (state.route === "progress") renderProgress();
  else renderHome();
}

/* ---------- home ---------- */
function renderHome() {
  const c = DATA.corpus.meta;
  const s = DATA.coverage.summary;
  const chapters = DATA.corpus.chapters.filter((x) => x.paragraphs.length);
  const recent = chapters.slice(0, 6);
  const originalPct = Math.round((s.original_done / s.chapters) * 100);
  const termPct = Math.round((s.terms_indexed / 20) * 100);
  const algPct = Math.round(((s.algorithms_baseline + s.algorithms_partial * .5) / s.algorithms_total) * 100);
  $("#main").innerHTML = `
    <section class="hero">
      <div>
        <div class="eyebrow">Digital Research Platform · 第一部</div>
        <h1>渊海子平<small>原典 · 理论 · 推演 · 命例</small></h1>
        <p class="lede">一个可计算的《渊海子平》数字研究平台。原典按篇次展开，术语、算法与命例以研究层接入；不是算命页面，而是可复核的阅读与推演工作台。</p>
        <div class="hero-actions">
          <button class="btn primary" data-nav="read" data-arg="${chapters[0]?.id || ""}">开始研读</button>
          <button class="btn" data-nav="chart">进入排盘推演</button>
          <button class="btn ghost" data-nav="knowledge">浏览知识库</button>
        </div>
      </div>
      <div class="hero-meta">
        <div><span>底本</span><strong>Wikisource · oldid ${esc(c.oldid)}</strong></div>
        <div><span>篇次</span><strong>${c.chapter_count} 篇 · ${c.paragraph_count} 段</strong></div>
        <div><span>研究层</span><strong>Claude 接入位已预留</strong></div>
        <div><span>状态</span><strong>${statusChip("partial", "原典已录 · 研究待补")}</strong></div>
      </div>
    </section>

    <section class="stats">
      <div class="stat"><div class="n">${s.chapters}</div><div class="l">原典篇次</div></div>
      <div class="stat"><div class="n">${s.paragraphs.toLocaleString()}</div><div class="l">原典段落</div></div>
      <div class="stat"><div class="n">${s.terms_indexed}</div><div class="l">术语索引</div></div>
      <div class="stat"><div class="n">${s.algorithms_total}</div><div class="l">算法条目</div></div>
      <div class="stat"><div class="n">${s.examples}</div><div class="l">原典命例</div></div>
    </section>

    <section class="grid-3">
      <div class="panel">
        <div class="panel-head"><div class="panel-title">原典层</div><span class="panel-note">已就绪</span></div>
        <p class="muted small">按卷次与篇名组织原文，保留段落编号、底本与固定版本；可全文搜索、按术语跳转。</p>
        <div class="bar"><span style="width:${originalPct}%"></span></div>
        <div class="spread small muted" style="margin-top:6px"><span>原典录入</span><span>${originalPct}%</span></div>
        <div class="row" style="margin-top:14px">
          <button class="btn small" data-nav="read" data-arg="${chapters[0]?.id || ""}">进入阅读</button>
          <button class="btn small ghost" data-nav="progress">查看覆盖</button>
        </div>
      </div>
      <div class="panel">
        <div class="panel-head"><div class="panel-title">研究层</div><span class="panel-note">Claude 接入位</span></div>
        <p class="muted small">理论知识库、成立条件、算法逻辑、争议与命例由 Claude 研究层写入；当前只展示原典摘录与概念依赖。</p>
        <div class="bar accent"><span style="width:${Math.min(100, termPct)}%"></span></div>
        <div class="spread small muted" style="margin-top:6px"><span>术语种子</span><span>${s.terms_indexed} 条</span></div>
        <div class="row" style="margin-top:14px">
          <button class="btn small" data-nav="knowledge">打开知识库</button>
          <button class="btn small ghost" data-nav="algorithms">算法状态</button>
        </div>
      </div>
      <div class="panel">
        <div class="panel-head"><div class="panel-title">推演层</div><span class="panel-note">结构基线可用</span></div>
        <p class="muted small">四柱、十神、藏干、五行计数、结构关系、大运/流年为历法基线；格局、用神、神煞、救应等待研究层。</p>
        <div class="bar gold"><span style="width:${Math.min(100, algPct)}%"></span></div>
        <div class="spread small muted" style="margin-top:6px"><span>可算条目</span><span>${s.algorithms_baseline} 基线 · ${s.algorithms_partial} 部分 · ${s.algorithms_pending} 待接入</span></div>
        <div class="row" style="margin-top:14px">
          <button class="btn small" data-nav="chart">排盘推演</button>
          <button class="btn small ghost" data-nav="examples">命例实验室</button>
        </div>
      </div>
    </section>

    <section class="panel flat" style="margin-top:26px;padding:0;border:0">
      <div class="panel-head"><div class="panel-title">篇次入口</div><button class="text-btn" data-nav="read">全部篇次 →</button></div>
      <div class="entry-list">
        ${recent.map((ch) => `
          <button class="entry-row" data-chapter="${ch.id}">
            <span class="term-name">${esc(ch.title)}</span>
            <span class="cat">${ch.id} · ${ch.paragraphs.length} 段</span>
            <span class="excerpt">${esc(ch.paragraphs[0]?.text || "")}</span>
            <span class="status determined">原典已录</span>
          </button>`).join("")}
      </div>
    </section>

    <section class="panel flat" style="margin-top:26px;padding:0;border:0">
      <div class="panel-head"><div class="panel-title">阅读路径</div><span class="panel-note">从原典到推演</span></div>
      <div class="grid-3">
        <div class="panel"><div class="eyebrow">01 · 原典</div><h3>按篇研读</h3><p class="muted small">从“基础”“十神”“五行”进入，沿篇次与术语跳转；每段保留来源编号。</p></div>
        <div class="panel"><div class="eyebrow">02 · 理论</div><h3>沿关系理解</h3><p class="muted small">在知识库查看术语的概念依赖、原典依据、待补条件与算法接口。</p></div>
        <div class="panel"><div class="eyebrow">03 · 推演</div><h3>在盘中观察</h3><p class="muted small">输入出生信息，查看结构基线与规则状态；研究层判断接入后自动扩展。</p></div>
      </div>
    </section>`;
}

/* ---------- reading ---------- */
function termAliases() {
  return Object.entries(termMap()).sort((a, b) => b[0].length - a[0].length);
}

function decorateText(text, query = "") {
  let html = esc(text);
  if (query) {
    const q = escRe(esc(query));
    try { html = html.replace(new RegExp(`(${q})`, "gi"), "<mark>$1</mark>"); } catch {}
    return html;
  }
  const map = termMap();
  const aliases = termAliases().filter(([a]) => a.length >= 2);
  if (!aliases.length) return html;
  const re = new RegExp(`(${aliases.map(([a]) => escRe(esc(a))).join("|")})`, "g");
  return html.replace(re, (m) => {
    const id = map[m];
    return id ? `<button class="term" data-entry="${esc(id)}" title="查看术语">${m}</button>` : m;
  });
}

function renderRead(chapterId) {
  const chapters = DATA.corpus.chapters.filter((c) => c.paragraphs.length);
  const current = chapterById(chapterId) || chapters[0];
  state.chapterId = current?.id;
  if (!current) { $("#main").innerHTML = "<p>暂无篇章。</p>"; return; }
  const q = state.sidebarQuery.trim();
  const filtered = chapters.filter((c) => !q || c.title.includes(q));
  const interp = DATA.interpretations?.chapters?.[current.id] || null;
  const related = (DATA.corpus.terms || []).filter((t) => t.hits.some((h) => h.chapter === current.id));
  const idx = chapters.findIndex((c) => c.id === current.id);
  const prev = chapters[idx - 1], next = chapters[idx + 1];
  $("#main").innerHTML = `
    <div class="read-layout">
      <aside class="sidebar">
        <div class="sidebar-title">篇次 · ${chapters.length}</div>
        <input class="side-search" id="chapter-search" placeholder="筛选篇名…" value="${esc(q)}" />
        <ul class="chapter-list">
          ${filtered.map((c) => `<li><button class="${c.id === current.id ? "active" : ""}" data-chapter="${c.id}"><span class="idx">${String(c.order).padStart(2, "0")}</span>${esc(c.title)}</button></li>`).join("")}
        </ul>
      </aside>
      <div class="read-main">
        <div class="chapter-head">
          <div class="eyebrow">${current.id} · 原典层</div>
          <h1>${esc(current.title)}</h1>
          <div class="chapter-meta">
            <span>${current.paragraphs.length} 段</span>
            <span>底本：Wikisource oldid ${esc(DATA.corpus.meta.oldid)}</span>
            <a class="source-ref" href="${esc(DATA.corpus.meta.url)}" target="_blank" rel="noreferrer">查看底本 ↗</a>
          </div>
        </div>
        <div class="read-toolbar">
          <div class="segmented" role="group" aria-label="阅读模式">
            <button class="${state.readingMode === "original" ? "active" : ""}" data-read-mode="original">原文</button>
            <button class="${state.readingMode === "both" ? "active" : ""}" data-read-mode="both">原文 + 解读</button>
          </div>
          <div class="row">
            ${related.slice(0, 5).map((t) => `<button class="chip clickable" data-entry="${esc(t.id)}">${esc(t.term)}</button>`).join("")}
          </div>
        </div>
        <article class="article">
          ${current.paragraphs.map((p) => `
            <p class="para" id="${esc(p.id)}"><span class="pid">${esc(p.id)}</span>${decorateText(p.text)}</p>
          `).join("")}
        </article>
        ${state.readingMode === "both" ? `
          <div class="section-block" style="margin-top:26px">
            <div class="section-label">研究层 · 现代解读</div>
            ${interp ? `
              <div class="section-body">${interp.summary ? `<p>${esc(interp.summary)}</p>` : ""}
              ${(interp.notes || []).map((n) => `<p><strong>${esc(n.label)}</strong>：${esc(n.text)}</p>`).join("")}
              ${(interp.controversies || []).map((n) => `<p><strong>争议 · ${esc(n.label)}</strong>：${esc(n.text)}</p>`).join("")}
              </div>` : `<div class="pending-box"><strong>该篇的现代解读尚未接入。</strong> 研究层按章节写入 <span class="mono">data/interpretations.json</span> 后，此处自动显示摘要、术语解释与争议说明；当前不编造解读。</div>`}
          </div>` : ""}
        <div class="spread" style="margin-top:28px;border-top:1px solid var(--line);padding-top:14px">
          <div>${prev ? `<button class="btn small" data-chapter="${prev.id}">← ${esc(prev.title)}</button>` : ""}</div>
          <div>${next ? `<button class="btn small" data-chapter="${next.id}">${esc(next.title)} →</button>` : ""}</div>
        </div>
      </div>
    </div>`;
  const search = $("#chapter-search");
  if (search) {
    search.addEventListener("input", (e) => {
      state.sidebarQuery = e.target.value;
      renderRead(state.chapterId);
      const s = $("#chapter-search");
      if (s) { s.focus(); s.setSelectionRange(s.value.length, s.value.length); }
    });
  }
  $$("[data-read-mode]").forEach((b) => b.addEventListener("click", () => {
    state.readingMode = b.dataset.readMode;
    renderRead(state.chapterId);
  }));
}

/* ---------- knowledge ---------- */
function renderKnowledge() {
  const entries = DATA.kb.entries;
  const cats = DATA.kb.meta.categories;
  const q = state.kbQuery.trim();
  const filtered = entries.filter((e) =>
    (state.category === "all" || e.category === state.category) &&
    (!q || e.term.includes(q) || (e.excerpt || "").includes(q) || (e.aliases || []).some((a) => a.includes(q)))
  );
  const selected = entryById(state.entryId) || filtered[0] || entries[0];
  state.entryId = selected?.id;
  $("#main").innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">Knowledge Base</div><h1>理论知识库</h1><p class="lede">原典摘录与概念依赖已就绪；现代释义、成立条件、算法、争议与命例由 Claude 研究层写入。</p></div>
      <div class="row">
        <button class="btn small ${state.graphMode === "list" ? "primary" : ""}" data-kb-mode="list">列表</button>
        <button class="btn small ${state.graphMode === "graph" ? "primary" : ""}" data-kb-mode="graph">关系图</button>
      </div>
    </div>
    <div class="filterbar">
      <button class="chip clickable ${state.category === "all" ? "active" : ""}" data-category="all">全部</button>
      ${cats.map((c) => `<button class="chip clickable ${state.category === c.id ? "active" : ""}" data-category="${esc(c.id)}">${esc(c.name)}</button>`).join("")}
      <input class="side-search" id="kb-search" placeholder="搜索术语…" value="${esc(q)}" style="max-width:220px;margin-left:auto" />
    </div>
    ${state.graphMode === "graph" ? renderKnowledgeGraph(filtered) : `
      <div class="kb-layout">
        <div class="entry-list">
          ${filtered.map((e) => `
            <button class="entry-row" data-entry="${e.id}">
              <span class="term-name">${esc(e.term)}</span>
              <span class="cat">${esc(cats.find((c) => c.id === e.category)?.name || e.category)}</span>
              <span class="excerpt">${esc(e.excerpt || "原典摘录待接入")}</span>
              <span class="status ${e.status}">${esc(STATUS[e.status] || e.status)}</span>
            </button>`).join("") || `<div class="pending-box">没有匹配的术语。</div>`}
        </div>
        <div class="entry-detail">${selected ? renderEntryDetail(selected) : ""}</div>
      </div>`}
  `;
  const search = $("#kb-search");
  if (search) search.addEventListener("input", (e) => { state.kbQuery = e.target.value; renderKnowledge(); $("#kb-search")?.focus(); });
  $$("[data-kb-mode]").forEach((b) => b.addEventListener("click", () => { state.graphMode = b.dataset.kbMode; renderKnowledge(); }));
}

function sectionBlock(label, body, pending = false) {
  return `<div class="section-block"><div class="section-label">${esc(label)}</div>
    ${pending ? `<div class="pending-box small"><strong>研究层待接入。</strong> ${esc(body || "")}</div>` : `<div class="section-body">${body}</div>`}</div>`;
}

function renderEntryDetail(e) {
  const cat = DATA.kb.meta.categories.find((c) => c.id === e.category);
  const rel = (e.relations || []).map((id) => entryById(id)).filter(Boolean);
  return `
    <div class="panel">
      <div class="eyebrow">${esc(cat?.name || e.category)}</div>
      <div class="spread" style="align-items:flex-start">
        <h2>${esc(e.term)}</h2>
        <span class="status ${e.status}">${esc(STATUS[e.status] || e.status)}</span>
      </div>
      <p class="small muted" style="margin-top:6px">${esc(e.provenance || "")}</p>
      ${sectionBlock("理论含义", e.meaning ? `<p>${esc(e.meaning)}</p>` : "现代释义尚未写入。", !e.meaning)}
      ${sectionBlock("原典依据", `
        ${e.source_refs?.length ? `<div class="stack">${e.source_refs.map((r) => `<button class="source-ref" data-chapter="${r.chapter}">${esc(r.title)} · ${esc(r.paragraph)}</button>`).join("")}</div>` : "<span class='muted'>原文索引待补。</span>"}
        ${e.excerpt ? `<div class="interpretation" style="margin-top:10px"><div class="serif">${esc(e.excerpt)}</div></div>` : ""}
      `)}
      ${sectionBlock("成立条件", e.conditions ? `<p>${esc(e.conditions)}</p>` : "成立条件、例外与争议由 Claude 研究层校订。", !e.conditions)}
      ${sectionBlock("算法逻辑", e.algorithm ? `<p>${esc(e.algorithm)}</p>` : "算法接口已预留；当前不以未校订规则输出判断。", !e.algorithm)}
      ${sectionBlock("关联规则", rel.length ? `<div class="row">${rel.map((r) => `<button class="chip clickable" data-entry="${r.id}">${esc(r.term)}</button>`).join("")}</div>` : "<span class='muted'>暂无关系。</span>")}
      ${sectionBlock("例外与争议", e.exceptions ? `<p>${esc(e.exceptions)}</p>` : "异文、版本与争议待研究层录入。", !e.exceptions)}
      ${sectionBlock("实际命例", e.examples?.length ? `<div class="stack">${e.examples.map((x) => `<div class="small">${esc(x)}</div>`).join("")}</div>` : "尚无已核验命例。", !e.examples?.length)}
    </div>`;
}

function renderKnowledgeGraph(entries) {
  const cats = DATA.kb.meta.categories;
  const byCat = {};
  for (const e of entries) (byCat[e.category] ||= []).push(e);
  const nodes = [];
  let ci = 0;
  for (const c of cats) {
    const list = byCat[c.id] || [];
    list.forEach((e, i) => {
      const y = list.length === 1 ? 170 : 60 + i * ((300 - 60) / (list.length - 1));
      nodes.push({ id: e.id, label: e.term, x: 70 + ci * ((760 - 140) / Math.max(1, cats.length - 1)), y, cat: c.id });
    });
    ci++;
  }
  const pos = Object.fromEntries(nodes.map((n) => [n.id, n]));
  const edges = [];
  for (const e of entries) for (const r of e.relations || []) {
    if (pos[r] && pos[e.id]) edges.push([pos[e.id], pos[r]]);
  }
  const svg = `<svg viewBox="0 0 760 380" role="img" aria-label="术语关系图">
    ${edges.map(([a, b]) => `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="#cfc6b6" stroke-width="1" opacity=".8"/>`).join("")}
    ${nodes.map((n) => `<g class="gnode" data-entry="${n.id}" transform="translate(${n.x},${n.y})">
      <circle r="6"></circle><text x="10" y="3">${esc(n.label)}</text></g>`).join("")}
  </svg>`;
  return `<div class="graph-wrap">${svg}<div class="graph-legend">${cats.map((c) => `<span>${esc(c.name)}</span>`).join("")}<span style="margin-left:auto">点击节点查看条目</span></div></div>`;
}

/* ---------- chart ---------- */
function chartInput() {
  return state.chart?.input || { date: "1990-05-20", time: "12:00", sex: "male", location: { name: "北京" } };
}

function renderChart() {
  const inp = chartInput();
  const chart = state.chart;
  const selectedLuck = chart?.luck?.cycles?.[state.selectedLuck] || null;
  const selectedYear = chart?.annual?.find((y) => y.year === state.selectedYear) || chart?.annual?.[0] || null;
  const revealed = state.stepMode ? Math.min(state.revealedRules, chart?.rules?.length || 0) : (chart?.rules?.length || 0);
  $("#main").innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">Chart & Reasoning</div><h1>排盘与推演</h1><p class="lede">先看结构基线，再看规则如何被触发。研究层未接入处，明确标为条件不足，不以未校订规则代替判断。</p></div>
      <div class="row">${chart?.engine ? `<span class="chip ${chart.engine.status === "research" ? "jade" : "gold"}">${esc(chart.engine.name)} · ${esc(chart.engine.status)}</span>` : ""}<button class="btn small" data-nav="report">研究层推演 →</button></div>
    </div>
    <div class="chart-layout">
      <aside class="form-panel">
        <div class="panel">
          <div class="panel-head"><div class="panel-title">出生信息</div><span class="panel-note">历法基线</span></div>
          <form id="chart-form" class="form-grid">
            <div class="field"><label for="birth-date">日期</label><input id="birth-date" name="date" type="date" value="${esc(inp.date)}" required /></div>
            <div class="field"><label for="birth-time">时刻</label><input id="birth-time" name="time" type="time" value="${esc(inp.time)}" required /></div>
            <div class="field"><label for="birth-sex">性别</label><select id="birth-sex" name="sex"><option value="male" ${inp.sex === "male" ? "selected" : ""}>男</option><option value="female" ${inp.sex === "female" ? "selected" : ""}>女</option></select></div>
            <div class="field"><label for="birth-loc">地点（仅记录）</label><input id="birth-loc" name="location" value="${esc(inp.location?.name || "")}" placeholder="如：北京" /></div>
            <button class="btn primary" type="submit" ${state.chartLoading ? "disabled" : ""}>${state.chartLoading ? "排盘中…" : "排盘并推演"}</button>
            <button class="btn ghost" type="button" id="load-demo">载入样例</button>
          </form>
          <p class="small muted" style="margin-top:12px">当前引擎：${esc(chart?.engine?.note || "等待数据")}</p>
        </div>
        <div class="panel" style="margin-top:14px">
          <div class="panel-head"><div class="panel-title">规则状态</div><span class="panel-note">${chart?.rules?.length || 0} 条</span></div>
          <div class="stack small">
            <div class="spread"><span>结构基线</span><span>${(chart?.rules || []).filter((r) => r.status === "determined").length}</span></div>
            <div class="spread"><span>部分可算</span><span>${(chart?.rules || []).filter((r) => r.status === "partial").length}</span></div>
            <div class="spread"><span>条件不足/待接入</span><span>${(chart?.rules || []).filter((r) => ["insufficient", "pending"].includes(r.status)).length}</span></div>
          </div>
        </div>
      </aside>
      <section class="chart-result">
        ${state.chartError ? `<div class="pending-box" style="margin-bottom:14px">${esc(state.chartError)}</div>` : ""}
        ${chart ? `
          <div class="engine-banner"><div><strong>${esc(chart.engine?.name || "baseline")}</strong> · ${esc(chart.engine?.note || "")}</div><span class="chip ${chart.engine?.status === "research" ? "jade" : "gold"}">${chart.engine?.status === "research" ? "研究层" : "结构基线"}</span></div>
          <div class="panel">
            <div class="panel-head"><div class="panel-title">四柱</div><span class="panel-note">${esc(chart.input.date)} ${esc(chart.input.time)} · ${chart.input.sex === "male" ? "男" : "女"}</span></div>
            ${renderPillars(chart)}
          </div>
          <div class="grid-3" style="margin-top:16px">
            <div class="panel"><div class="panel-head"><div class="panel-title">五行计数</div><span class="panel-note">天干+地支本气</span></div>${renderWx(chart.five_elements)}</div>
            <div class="panel"><div class="panel-head"><div class="panel-title">结构关系</div><span class="panel-note">未判有效</span></div>${renderRelations(chart.relations)}</div>
            <div class="panel"><div class="panel-head"><div class="panel-title">研究层判断</div><span class="panel-note">待接入</span></div>${renderJudgments(chart.judgments)}</div>
          </div>
          <div class="panel" style="margin-top:16px">
            <div class="panel-head"><div class="panel-title">大运</div><span class="panel-note">${chart.luck?.direction === "forward" ? "顺行" : "逆行"} · 起运约 ${chart.luck?.start_age ?? "—"} 岁</span></div>
            <div class="timeline">${(chart.luck?.cycles || []).map((c, i) => `<button class="luck-card ${i === state.selectedLuck ? "active" : ""}" data-luck="${i}"><div class="gz">${esc(c.gz)}</div><div class="age">${c.start_age} 岁 · ${c.start_year}</div></button>`).join("")}</div>
            ${selectedLuck ? `<div class="small muted" style="margin-top:8px">当前选择：${esc(selectedLuck.gz)} · 约 ${selectedLuck.start_age} 岁起（${selectedLuck.start_year}）</div>` : ""}
          </div>
          <div class="panel" style="margin-top:16px">
            <div class="panel-head"><div class="panel-title">流年</div><span class="panel-note">2026–2035</span></div>
            <div class="annual-grid">${(chart.annual || []).map((y) => `<button class="annual ${y.year === state.selectedYear ? "active" : ""}" data-year="${y.year}"><div class="y">${y.year}</div><div class="gz">${esc(y.gz)}</div></button>`).join("")}</div>
            ${selectedYear ? `<div class="small muted" style="margin-top:8px">当前选择：${selectedYear.year} ${esc(selectedYear.gz)}</div>` : ""}
          </div>
          <div class="panel" style="margin-top:16px">
            <div class="panel-head"><div class="panel-title">规则执行</div><div class="row"><button class="btn small" id="step-run">逐步执行</button><button class="btn small ghost" id="step-next" ${state.stepMode ? "" : "disabled"}>下一步</button><button class="btn small ghost" id="step-all">完整结果</button></div></div>
            <div class="rule-list">${(chart.rules || []).slice(0, revealed).map((r) => `<button class="rule-row" data-rule="${r.id}"><span class="rid">${esc(r.id)}</span><span class="rname">${esc(r.name)}</span><span class="rresult">${esc(r.result)}</span>${statusChip(r.status)}</button>`).join("")}</div>
            ${state.stepMode ? `<p class="small muted" style="margin-top:8px">已展开 ${revealed}/${chart.rules.length} 条；后续规则点击“下一步”。</p>` : ""}
          </div>
          <div class="panel" style="margin-top:16px">
            <div class="panel-head"><div class="panel-title">大运 / 流年对照</div><span class="panel-note">结构层</span></div>
            <div class="compare-grid">
              <div class="compare-cell"><div class="k">大运</div><div class="v">${esc(selectedLuck?.gz || "—")}</div><div class="small muted">${selectedLuck ? selectedLuck.start_age + " 岁起 · " + selectedLuck.start_year : ""}</div></div>
              <div class="compare-cell"><div class="k">流年</div><div class="v">${esc(selectedYear?.gz || "—")}</div><div class="small muted">${selectedYear?.year || ""}</div></div>
            </div>
            <p class="small muted" style="margin-top:10px">研究层接入后，此处显示运年与原局的规则匹配、成立/破败/救应及分歧；当前只列结构坐标，不编造吉凶。</p>
          </div>
        ` : `<div class="pending-box">输入出生信息后生成结构基线。</div>`}
      </section>
    </div>`;
  const form = $("#chart-form");
  if (form) form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const fd = new FormData(form);
    await runChart({ date: fd.get("date"), time: fd.get("time"), sex: fd.get("sex"), location: { name: fd.get("location") || "" } });
  });
  $("#load-demo")?.addEventListener("click", async () => {
    await runChart({ date: "1990-05-20", time: "12:00", sex: "male", location: { name: "北京" } });
  });
  $("#step-run")?.addEventListener("click", () => { state.stepMode = true; state.revealedRules = 1; renderChart(); });
  $("#step-next")?.addEventListener("click", () => { state.revealedRules = Math.min((chart?.rules?.length || 0), state.revealedRules + 1); renderChart(); });
  $("#step-all")?.addEventListener("click", () => { state.stepMode = false; state.revealedRules = 99; renderChart(); });
}

function renderPillars(chart) {
  const keys = [["year", "年柱"], ["month", "月柱"], ["day", "日柱"], ["hour", "时柱"]];
  const gods = chart.ten_gods || {};
  const hidden = chart.hidden_stems || {};
  const dayIdx = 2;
  return `<div class="pillars">
    <div class="rh"></div>${keys.map(([k, label], i) => `<div class="ph ${i === dayIdx ? "day-master" : ""}">${label}</div>`).join("")}
    <div class="rh">天干</div>${keys.map(([k], i) => `<div class="stem ${i === dayIdx ? "day-master" : ""}">${esc(chart.pillars[k]?.[0] || "")}</div>`).join("")}
    <div class="rh">地支</div>${keys.map(([k], i) => `<div class="branch ${i === dayIdx ? "day-master" : ""}">${esc(chart.pillars[k]?.[1] || "")}</div>`).join("")}
    <div class="rh">十神</div>${keys.map(([k], i) => `<div class="god ${i === dayIdx ? "day-master" : ""}">${esc(gods[["年", "月", "日", "时"][i]] || "")}</div>`).join("")}
    <div class="rh">藏干</div>${keys.map(([k], i) => `<div class="hidden ${i === dayIdx ? "day-master" : ""}">${(hidden[["年", "月", "日", "时"][i]] || []).map((x) => `${esc(x.stem)}<span class="faint">·${esc(x.god)}</span>`).join("<br>")}</div>`).join("")}
  </div>`;
}

function renderWx(wx = {}) {
  const max = Math.max(1, ...Object.values(wx));
  return `<div class="wx-bars">${Object.entries(wx).map(([k, v]) => `<div class="wx-row"><span>${esc(k)}</span><div class="bar"><span style="width:${(v / max) * 100}%"></span></div><span>${v}</span></div>`).join("")}</div>`;
}

function renderRelations(rel = []) {
  if (!rel.length) return `<p class="small muted">未检出结构关系。</p>`;
  return `<div class="stack small">${rel.map((r) => `<div class="spread"><span>${esc(r.type)} · ${esc(r.branches.join(""))}</span><span class="muted">${esc(r.positions.join("·"))}</span></div>`).join("")}</div>`;
}

function renderJudgments(js = []) {
  return `<div class="stack">${js.map((j) => `<div><div class="spread"><strong class="small">${esc(j.label)}</strong>${statusChip(j.status)}</div>${j.basis?.length ? `<div class="small muted">${j.basis.map(esc).join(" · ")}</div>` : ""}</div>`).join("")}</div>`;
}

async function runChart(payload) {
  state.chartLoading = true;
  state.chartError = null;
  renderChart();
  try {
    const res = await fetch("/api/chart", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error(`API ${res.status}`);
    state.chart = await res.json();
  } catch (err) {
    state.chart = DATA.demo;
    state.chartError = "API 不可用，已载入离线样例；请用 python yuanhai/server.py 启动本地服务。";
  } finally {
    state.chartLoading = false;
    state.selectedLuck = 0;
    state.selectedYear = state.chart?.annual?.[0]?.year || 2026;
    state.stepMode = false;
    state.revealedRules = 99;
    localStorage.setItem("yuanhai.chart", JSON.stringify(state.chart));
    renderChart();
  }
}

/* ---------- examples ---------- */
function renderExamples() {
  const ex = state.examples;
  $("#main").innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">Case Lab</div><h1>原典命例实验室</h1><p class="lede">原典命例、古人断语与程序推演三方对照。当前研究层尚未录入命例；接口与空态已就绪。</p></div>
      <div class="row"><label class="btn small" for="ex-file">导入命例 JSON</label><input id="ex-file" type="file" accept="application/json" hidden /></div>
    </div>
    ${ex.length ? `<div class="ex-list">${ex.map((e) => `<button class="ex-row" data-example="${esc(e.id)}"><span class="title">${esc(e.id)} · ${esc(e.source_text?.slice(0, 40) || "命例")}</span><span class="muted">${esc(e.birth?.date || "")} ${esc(e.birth?.time || "")}</span><span class="muted">${esc(e.diff || "未比较")}</span><span class="status ${e.diff === "一致" ? "determined" : "disputed"}">${esc(e.diff || "待核")}</span></button>`).join("")}</div>` : `
      <div class="pending-box">
        <p><strong>尚无已核验的原典命例。</strong></p>
        <p class="small">命例实验室不收录现代案例冒充原典。Claude 研究层按 <span class="mono">data/examples.json</span> 的 schema 录入后，此处自动显示原文、原断、程序推演与差异。</p>
        <div class="row" style="margin-top:12px"><button class="btn small" data-nav="chart">用当前排盘查看结构</button><button class="btn small ghost" data-nav="read" data-arg="YH-001">回到原典</button></div>
      </div>`}
    <div class="grid-3" style="margin-top:20px">
      <div class="panel"><div class="eyebrow">01 · 原文</div><h3>命例与断语</h3><p class="small muted">保留原典出处、命例条件、古人断语与所载结果。</p></div>
      <div class="panel"><div class="eyebrow">02 · 重推</div><h3>算法复核</h3><p class="small muted">用同一输入重跑四柱、十神、关系与已接入的研究层规则。</p></div>
      <div class="panel"><div class="eyebrow">03 · 对照</div><h3>一致与分歧</h3><p class="small muted">定位一致、分歧、无法解释与条件不足，不把差异藏进平均准确率。</p></div>
    </div>
    <div class="panel" style="margin-top:18px"><div class="panel-head"><div class="panel-title">数据契约</div><span class="panel-note">等待 Claude</span></div><pre class="small" style="white-space:pre-wrap;color:var(--muted);font-family:var(--mono);margin:0">${esc(JSON.stringify(DATA.examples.schema, null, 2))}</pre></div>`;
  $("#ex-file")?.addEventListener("change", async (ev) => {
    const file = ev.target.files?.[0];
    if (!file) return;
    try {
      const obj = JSON.parse(await file.text());
      const arr = Array.isArray(obj) ? obj : obj.examples || [];
      if (!arr.length) throw new Error("没有 examples 数组");
      state.examples = arr;
      toast(`已载入 ${arr.length} 条命例（本地，未写入服务器）`);
      renderExamples();
    } catch (err) {
      toast("导入失败：" + err.message);
    }
  });
}

/* ---------- algorithms ---------- */
function renderAlgorithms() {
  const algs = DATA.algorithms.algorithms;
  const q = state.algQuery.trim();
  const filtered = algs.filter((a) => (state.algFilter === "all" || a.status === state.algFilter) && (!q || a.name.includes(q) || a.note.includes(q)));
  $("#main").innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">Algorithm Browser</div><h1>算法浏览器</h1><p class="lede">规则、依赖、触发条件与研究状态。基线算法只做历法与结构计算；研究层判断明确标为待接入。</p></div>
      <div class="row"><span class="chip gold">${DATA.algorithms.meta.version}</span></div>
    </div>
    <div class="filterbar">
      <button class="chip clickable ${state.algFilter === "all" ? "active" : ""}" data-alg-filter="all">全部</button>
      ${["baseline", "partial", "pending"].map((s) => `<button class="chip clickable ${state.algFilter === s ? "active" : ""}" data-alg-filter="${s}">${esc(STATUS[s] || s)}</button>`).join("")}
      <input class="side-search" id="alg-search" placeholder="搜索算法…" value="${esc(q)}" style="max-width:220px;margin-left:auto" />
    </div>
    ${renderAlgGraph(algs)}
    <div class="panel" style="margin-top:16px;padding:0">
      <table class="alg-table"><thead><tr><th>ID</th><th>算法</th><th>类别</th><th>状态</th><th>依赖</th><th>触发</th><th>输出</th></tr></thead><tbody>
        ${filtered.map((a) => `<tr data-alg="${a.id}"><td class="mono">${esc(a.id)}</td><td>${esc(a.name)}</td><td>${esc(a.category)}</td><td>${statusChip(a.status)}</td><td class="small muted">${(a.depends_on || []).map(esc).join("、") || "—"}</td><td class="small muted">${esc(a.trigger)}</td><td class="small muted">${esc(a.output)}</td></tr>`).join("")}
      </tbody></table>
    </div>`;
  $("#alg-search")?.addEventListener("input", (e) => { state.algQuery = e.target.value; renderAlgorithms(); $("#alg-search")?.focus(); });
  $$("[data-alg-filter]").forEach((b) => b.addEventListener("click", () => { state.algFilter = b.dataset.algFilter; renderAlgorithms(); }));
}

function renderAlgGraph(algs) {
  const cats = [...new Set(algs.map((a) => a.category))];
  const step = (760 - 60 - 96) / Math.max(1, cats.length - 1);
  const nodes = algs.map((a, i) => {
    const ci = cats.indexOf(a.category);
    return { id: a.id, label: a.name, x: 30 + ci * step, y: 30 + (i % 4) * 56, status: a.status };
  });
  const pos = Object.fromEntries(nodes.map((n) => [n.id, n]));
  const edges = [];
  for (const a of algs) for (const d of a.depends_on || []) if (pos[d]) edges.push([pos[d], pos[a.id]]);
  return `<div class="dep-graph"><svg viewBox="0 0 760 280" role="img" aria-label="算法依赖图">
    ${edges.map(([a, b]) => `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="#cfc6b6" stroke-width="1"/>`).join("")}
    ${nodes.map((n) => `<g class="dep-node" data-alg="${n.id}" transform="translate(${n.x},${n.y})"><rect x="-4" y="-12" width="92" height="26" rx="2"></rect><text x="2" y="4">${esc(n.label)}</text></g>`).join("")}
  </svg><div class="graph-legend">${cats.map((c) => `<span>${esc(c)}</span>`).join("")}<span style="margin-left:auto">点击节点查看算法</span></div></div>`;
}

/* ---------- progress ---------- */
function renderProgress() {
  const s = DATA.coverage.summary;
  const chapters = DATA.coverage.chapters.filter((c) => c.paragraphs > 0);
  $("#main").innerHTML = `
    <div class="page-head"><div><div class="eyebrow">Coverage</div><h1>研究进度</h1><p class="lede">原典层、索引层、算法层与命例验证分列；不用条目数量代替真实研究进展。</p></div><span class="chip gold">${esc(DATA.coverage.meta.date)}</span></div>
    <div class="progress-grid">
      <div class="progress-card"><div class="n">${s.chapters}</div><div class="l">原典篇次</div></div>
      <div class="progress-card"><div class="n">${s.paragraphs}</div><div class="l">已录段落</div></div>
      <div class="progress-card"><div class="n">${s.algorithms_baseline}</div><div class="l">基线算法</div></div>
      <div class="progress-card"><div class="n">${s.examples}</div><div class="l">核验命例</div></div>
    </div>
    <div class="grid-3">
      <div class="panel"><div class="panel-head"><div class="panel-title">原典层</div><span class="panel-note">${s.original_done}/${s.chapters}</span></div><div class="bar"><span style="width:100%"></span></div><p class="small muted" style="margin-top:10px">固定版本、段落编号、术语索引已建立。</p></div>
      <div class="panel"><div class="panel-head"><div class="panel-title">研究层</div><span class="panel-note">Claude</span></div><div class="bar accent"><span style="width:8%"></span></div><p class="small muted" style="margin-top:10px">现代释义、条件、算法、争议与命例待接入。</p></div>
      <div class="panel"><div class="panel-head"><div class="panel-title">推演层</div><span class="panel-note">${s.algorithms_baseline} 基线</span></div><div class="bar gold"><span style="width:${Math.round(((s.algorithms_baseline + s.algorithms_partial * .5) / s.algorithms_total) * 100)}%"></span></div><p class="small muted" style="margin-top:10px">结构基线可用；格局/用神/神煞/救应未接入。</p></div>
    </div>
    <div class="panel" style="margin-top:18px;padding:0">
      <div class="panel-head" style="padding:16px 16px 0"><div class="panel-title">篇章覆盖</div><span class="panel-note">${chapters.length} 篇</span></div>
      <div style="max-height:420px;overflow:auto;margin-top:10px">
        <table class="cov-table"><thead><tr><th>ID</th><th>篇名</th><th>段落</th><th>原典</th><th>索引</th><th>算法化</th><th>命例</th></tr></thead><tbody>
          ${chapters.map((c) => `<tr><td class="mono">${esc(c.chapter)}</td><td>${esc(c.title)}</td><td>${c.paragraphs}</td><td><span class="status determined">已录</span></td><td><span class="status determined">已索引</span></td><td>${statusChip(c.algorithmized === "partial" ? "partial" : "pending", c.algorithmized === "partial" ? "部分" : "待接入")}</td><td class="muted">0</td></tr>`).join("")}
        </tbody></table>
      </div>
    </div>
    <div class="grid-3" style="margin-top:18px">
      <div class="panel"><div class="panel-title">待解决问题</div><div class="stack small muted" style="margin-top:10px">${DATA.coverage.issues.map((x) => `<div>· ${esc(x)}</div>`).join("")}</div></div>
      <div class="panel"><div class="panel-title">证据分层</div><div class="stack small" style="margin-top:10px"><div class="spread"><span>原典规则</span><span>47 篇</span></div><div class="spread"><span>研究推导</span><span>待接入</span></div><div class="spread"><span>争议解释</span><span>待接入</span></div><div class="spread"><span>现代假说</span><span>待接入</span></div></div></div>
      <div class="panel"><div class="panel-title">下一步</div><div class="stack small muted" style="margin-top:10px"><div>· Claude 写入现代释义与算法条目</div><div>· 录入原典命例与断语</div><div>· 建立规则触发条件与争议标记</div><div>· 接入研究层引擎并做命例对照</div></div></div>
    </div>`;
}

/* ---------- report（DeepSeek 协议 v1） ---------- */

const RULE_STATUS = {
  triggered: "已触发",
  not_triggered: "未触发",
  indeterminate: "欠定",
  conflict: "原文冲突",
  blocked: "挂起",
  skipped: "缺输入",
};
const HINT_KIND = { tension: "张力", auspicious: "吉配", dual: "双面" };

function boolChip(v) {
  return `<span class="bool ${v ? "yes" : "no"}">${v ? "是" : "否"}</span>`;
}

function kbStatusClass(s) {
  if (s === "已算法化") return "triggered";
  if (s === "争议") return "conflict";
  if (s === "部分算法化") return "indeterminate";
  if (s === "已研究") return "not_triggered";
  return "skipped";
}

function expandRefShorthand(text) {
  let t = String(text || "");
  t = t.replace(/YH-P-(\d{3})[~～](\d{3})/g, (m, a, b) => {
    const s = Number(a), e = Number(b);
    if (e < s || e - s > 20) return m;
    return Array.from({ length: e - s + 1 }, (_, i) => `YH-P-${String(s + i).padStart(3, "0")}`).join("、");
  });
  t = t.replace(/YH-P-(\d{3})((?:\/\d{3})+)/g, (m, first, rest) =>
    [first, ...rest.slice(1).split("/")].map((x) => `YH-P-${x}`).join("、"));
  return t;
}

function linkifyRefs(text) {
  if (!text) return "";
  return esc(expandRefShorthand(text)).replace(/(YH-P-\d{3}|YH-A-\d{3})/g, (m) =>
    m.startsWith("YH-P")
      ? `<button class="ref" data-passage="${m}">${m}</button>`
      : `<button class="ref" data-kb-alg="${m}">${m}</button>`);
}

async function ensureReportMeta() {
  if (state.reportMetaLoaded) return;
  state.reportMetaLoaded = true;
  try { state.reportMeta = await loadJSON("/api/report/meta"); }
  catch { state.reportMeta = { engine: { available: false }, kb: { available: false }, offline: true }; }
}

async function ensureKbIndex() {
  if (state.kbIndexLoaded) return;
  state.kbIndexLoaded = true;
  try { state.kbIndex = await loadJSON("/api/kb/index"); }
  catch { state.kbIndex = { available: false }; }
}

async function loadReportSample(kind) {
  state.reportLoading = true;
  state.reportError = null;
  renderReport();
  try {
    let rep = null;
    try { rep = await loadJSON(`/api/report/sample/${kind}`); }
    catch {
      rep = await loadJSON(kind === "case"
        ? "./data/protocol/sample_case_report.json"
        : "./data/protocol/sample_report.json");
    }
    state.report = rep;
    state.reportSource = kind === "case" ? "协议样例 · 原典命例" : "协议样例 · 出生排盘";
    state.reportFilter = "all";
  } catch (e) {
    state.reportError = "报告加载失败：" + e.message;
  }
  state.reportLoading = false;
  renderReport();
}

async function generateReportFromChart() {
  const inp = chartInput();
  state.reportLoading = true;
  state.reportError = null;
  state.reportSource = "实时引擎 · 当前排盘";
  renderReport();
  try {
    const res = await fetch("/api/report", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        mode: "birth", date: inp.date, time: inp.time, sex: inp.sex,
        name: inp.location?.name || null, liunian_year: state.selectedYear || 2026,
      }),
    });
    const obj = await res.json();
    if (!res.ok) throw new Error(obj.error || `API ${res.status}`);
    state.report = obj;
    state.reportFilter = "all";
  } catch (e) {
    state.reportError = "生成失败：" + e.message + "。可先查看协议样例；引擎接入后自动可用。";
  }
  state.reportLoading = false;
  renderReport();
}

function renderReport() {
  if (!state.report && !state.reportRequested && !state.reportError) {
    state.reportRequested = true;
    loadReportSample("chart");
    return;
  }
  if (!state.reportMetaLoaded || !state.kbIndexLoaded) {
    Promise.all([ensureReportMeta(), ensureKbIndex()]).then(() => {
      if (state.route === "report") renderReport();
    });
  }
  const r = state.report;
  const engOk = !!state.reportMeta?.engine?.available;
  const kbOk = !!state.kbIndex?.available;
  $("#main").innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">Protocol Report · v1</div><h1>推演报告</h1>
        <p class="lede">按《渊海子平》研究层引擎协议渲染：四柱十神、逐规则 trace、citation 双向链接。未决与冲突按协议原样展示，不由页面补全为结论。</p></div>
      <div class="row wrap">
        <button class="btn small ${state.reportSource.startsWith("协议样例 · 出生") ? "primary" : ""}" data-report-sample="chart">出生排盘样例</button>
        <button class="btn small ${state.reportSource.startsWith("协议样例 · 原典") ? "primary" : ""}" data-report-sample="case">原典命例样例</button>
        <label class="btn small" for="report-file">导入报告 JSON</label>
        <input id="report-file" type="file" accept="application/json" hidden />
        <button class="btn small primary" data-report-generate>由当前排盘生成</button>
      </div>
    </div>
    <div class="row wrap report-statusline">
      <span class="chip ${engOk ? "jade" : "gold"}">引擎 ${engOk ? "已接入" : "未接入"}</span>
      <span class="chip ${kbOk ? "jade" : "gold"}">KB ${kbOk ? "已接入" : "未接入"}</span>
      ${state.reportSource ? `<span class="small muted">当前：${esc(state.reportSource)}</span>` : ""}
    </div>
    ${state.reportError ? `<div class="pending-box" style="margin-bottom:14px">${esc(state.reportError)}</div>` : ""}
    ${state.reportLoading ? `<div class="pending-box">正在载入研究层报告…</div>` : ""}
    ${r ? renderReportBody(r) : (!state.reportLoading && !state.reportError ? `<div class="pending-box">尚未载入报告。</div>` : "")}
  `;
  $("#report-file")?.addEventListener("change", async (ev) => {
    const file = ev.target.files?.[0];
    if (!file) return;
    try {
      const obj = JSON.parse(await file.text());
      if (!obj.rules || !obj.chart) throw new Error("缺少 rules/chart 字段");
      state.report = obj;
      state.reportSource = "导入报告 · " + file.name;
      state.reportError = null;
      state.reportFilter = "all";
      renderReport();
    } catch (e) { toast("报告导入失败：" + e.message); }
  });
  $$("[data-rule-filter]").forEach((b) => b.addEventListener("click", () => {
    state.reportFilter = b.dataset.ruleFilter;
    renderReport();
  }));
}

function renderReportBody(r) {
  const meta = r.meta || {};
  return `
    <section class="panel report-meta">
      <div class="panel-head" style="padding:0 0 10px;border-bottom:1px solid var(--line)">
        <div class="panel-title">${esc(meta.engine || "engine")} · v${esc(meta.version || "—")}</div>
        <div class="row" style="gap:6px">
          ${meta.kb_batch ? `<span class="chip gold">KB ${esc(meta.kb_batch)}</span>` : ""}
          <span class="chip">${meta.mode === "given_pillars" ? "命例四柱模式" : "出生排盘模式"}</span>
          <span class="chip">生成 ${esc(meta.generated || "—")}</span>
        </div>
      </div>
      ${renderReportInput(r)}
    </section>
    <section class="panel" style="margin-top:14px">
      <div class="panel-head"><div class="panel-title">四柱 · 十神 · 藏干</div><span class="panel-note">日主 ${esc(r.chart?.day_master?.stem || "")} · ${esc(r.chart?.day_master?.element || "")}</span></div>
      ${renderReportPillars(r.chart || {})}
    </section>
    <div class="report-grid" style="margin-top:16px">
      ${renderProfilePanel(r.chart?.static)}
      ${renderOfficerPanel(r.chart?.static)}
      ${renderShaPanel(r.chart?.static, r.chart?.yang_ren)}
      ${renderHintsPanel(r.chart?.static)}
      ${renderWuxingPanel(r.chart?.wuxing)}
      ${renderZhihuaPanel(r.chart?.zhihua_candidates)}
    </div>
    ${renderConclusions(r)}
    ${renderRuleTimeline(r)}
    ${renderConflicts(r)}
    ${renderUnresolved(r)}
    ${renderCitationIndex(r)}
    ${renderReportDisclaimers(meta)}
  `;
}

function renderReportInput(r) {
  const inp = r.input || {};
  if (inp.pillars) {
    return `<div class="kv-grid" style="margin-top:12px">
      <div><span>四柱</span><strong class="mono">${(inp.pillars || []).map(esc).join(" ")}</strong></div>
      <div><span>性别</span><strong>${esc(inp.gender === "F" ? "女" : "男")}</strong></div>
      <div><span>流年</span><strong class="mono">${esc(inp.liunian || "未给")}</strong></div>
      <div><span>大运</span><strong class="mono">${esc(inp.dayun || "未给")}</strong></div>
    </div>`;
  }
  const solar = inp.solar || {};
  const pad = (x) => String(x ?? 0).padStart(2, "0");
  return `<div class="kv-grid" style="margin-top:12px">
      <div><span>输入</span><strong>${esc(solar.y)}-${pad(solar.m)}-${pad(solar.d)} ${pad(solar.hour)}:${pad(solar.minute)}</strong></div>
      <div><span>性别</span><strong>${esc(inp.gender === "F" ? "女" : "男")}</strong></div>
      <div><span>流年</span><strong class="mono">${esc(inp.liunian?.ganzhi || inp.liunian || "未给")}</strong></div>
      ${inp.jie_ctx?.prev_jie ? `<div><span>节令</span><strong class="small">${esc(inp.jie_ctx.prev_jie.name)} ${esc(inp.jie_ctx.prev_jie.datetime)} → ${esc(inp.jie_ctx.next_jie?.name || "")}</strong></div>` : ""}
    </div>
    ${inp.conventions ? `<details class="fold" style="margin-top:10px"><summary>历法口径 · ${Object.keys(inp.conventions).length} 项</summary><div class="kv-grid small">${Object.entries(inp.conventions).map(([k, v]) => `<div><span>${esc(k)}</span><strong>${esc(v)}</strong></div>`).join("")}</div></details>` : ""}`;
}

function renderReportPillars(chart) {
  const pillars = chart.pillars || [];
  return `<div class="report-pillars">${pillars.map((p) => `
    <div class="rp-col ${p.stem_is_day_master ? "day-master" : ""}">
      <div class="rp-pos">${esc(p.position)}柱 <span class="mono faint">${esc(p.ganzhi)}</span></div>
      <div class="rp-gz">
        <div class="rp-glyph"><span class="el-dot el-${esc(p.stem_element)}"></span>${esc(p.stem)}<span class="faint small">${esc(p.stem_element)}</span></div>
        <div class="rp-glyph"><span class="el-dot el-${esc(p.branch_element)}"></span>${esc(p.branch)}<span class="faint small">${esc(p.branch_element)}</span></div>
      </div>
      <div class="rp-god">${esc(p.stem_ten_god)}${(p.stem_ten_god_aliases || []).length ? `<span class="faint"> · ${p.stem_ten_god_aliases.map(esc).join("/")}</span>` : ""}</div>
      <div class="rp-hidden">
        <div class="rp-hidden-label">藏干</div>
        ${(p.hidden || []).map((h) => `<div class="rp-hrow"><span class="mono">${esc(h.stem)}</span><span>${esc(h.ten_god)}</span><span class="faint">${esc(h.qi)}</span></div>`).join("") || `<div class="faint small">—</div>`}
      </div>
    </div>`).join("")}</div>
    <p class="small muted" style="margin-top:10px">藏干位次与旺衰阈值属研究层推导（推导层）；十神别名见 KB 篇章记录。</p>`;
}

function renderProfilePanel(st) {
  if (!st) return `<div class="panel"><p class="small muted">静态分析层未提供。</p></div>`;
  const counts = st.profile?.counts || {};
  const rows = Object.entries(counts).sort((a, b) => b[1].total - a[1].total);
  const max = Math.max(1, ...rows.map(([, v]) => v.total));
  const cat = st.profile?.category || {};
  const catMax = Math.max(1, ...Object.values(cat));
  return `<div class="panel">
    <div class="panel-head"><div class="panel-title">十神分布</div><span class="panel-note">天干 + 藏干</span></div>
    <div class="stack small">${rows.map(([name, v]) => `
      <div class="bar-row"><span class="bar-label">${esc(name)}</span><div class="bar"><span style="width:${(v.total / max) * 100}%"></span></div><span class="bar-num">${v.total}<span class="faint"> 干${v.stem}·藏${v.hidden}</span></span></div>`).join("") || `<p class="small muted">无数据。</p>`}</div>
    <div class="section-label" style="margin-top:12px">五类结构</div>
    <div class="stack small">${Object.entries(cat).map(([k, v]) => `
      <div class="bar-row"><span class="bar-label">${esc(k)}</span><div class="bar"><span style="width:${(v / catMax) * 100}%"></span></div><span class="bar-num">${v}</span></div>`).join("")}</div>
  </div>`;
}

function renderOfficerPanel(st) {
  const mix = st?.mix || {}, shang = st?.shang || {}, officer = st?.officer || {};
  return `<div class="panel">
    <div class="panel-head"><div class="panel-title">官杀 · 伤官</div><span class="panel-note">结构判定</span></div>
    <div class="flag-grid small">
      <div class="flag"><span>正官</span><strong>${officer.正官 ?? 0}</strong></div>
      <div class="flag"><span>七杀</span><strong>${officer.七杀 ?? 0}</strong></div>
      <div class="flag"><span>官星可见</span>${boolChip(officer.官星可见)}</div>
      <div class="flag"><span>官杀分类</span><strong>${esc(mix.分类 || "—")}</strong></div>
      <div class="flag"><span>官杀合计</span><strong>${mix.官杀合计 ?? "—"} <span class="faint">阈值 ${mix.阈值 ?? "—"}</span></strong></div>
      <div class="flag"><span>太过候选</span>${boolChip(mix.太过候选)}</div>
      <div class="flag"><span>伤官见官</span>${boolChip(shang.伤官见官)}</div>
      <div class="flag"><span>伤尽（去正官）</span>${boolChip(shang.伤尽_口径去正官)}</div>
      <div class="flag"><span>伤尽（去官杀）</span>${boolChip(shang.伤尽_口径去官杀)}</div>
      <div class="flag"><span>见财</span>${boolChip(shang.见财)}</div>
      <div class="flag"><span>伤官分区</span><strong>${esc(shang.伤官五行分区 || "—")}</strong></div>
    </div>
    ${mix.note ? `<p class="small muted" style="margin-top:8px">${esc(mix.note)}</p>` : ""}
    ${shang.note ? `<p class="small muted">${esc(shang.note)}</p>` : ""}
  </div>`;
}

function renderShaPanel(st, yr) {
  const sha = st?.sha || {};
  return `<div class="panel">
    <div class="panel-head"><div class="panel-title">七杀制伏 · 阳刃</div><span class="panel-note">要素级</span></div>
    <div class="stack small">
      <div class="spread"><span>七杀存在</span><span>${boolChip(sha.七杀存在)}</span></div>
      <div class="spread"><span>制伏数</span><span>${sha.制伏数 ?? 0}</span></div>
      <div class="spread"><span>制伏过度提示</span><span>${boolChip(sha.制伏过度提示)}</span></div>
      <div class="spread"><span>阳刃</span><span>${boolChip(yr?.has_yang_ren)}${yr?.day_ren ? `<span class="faint small"> · 日刃</span>` : ""}</span></div>
    </div>
    <div class="section-label" style="margin-top:10px">制伏要素</div>
    <div class="row wrap" style="gap:6px">${(sha.制伏要素 || []).map((x) => `<span class="chip">${esc(x)}</span>`).join("") || `<span class="small muted">无。</span>`}</div>
    ${(sha.忌神 || []).length ? `<div class="section-label" style="margin-top:10px">忌神</div><div class="row wrap" style="gap:6px">${sha.忌神.map((x) => `<span class="chip gold">${esc(x)}</span>`).join("")}</div>` : ""}
    ${sha.note ? `<p class="small muted" style="margin-top:8px">${esc(sha.note)}</p>` : ""}
    ${yr?.yin_day_master_note ? `<p class="small muted">${esc(yr.yin_day_master_note)}</p>` : ""}
  </div>`;
}

function renderHintsPanel(st) {
  const hints = st?.hints?.hints || [];
  return `<div class="panel">
    <div class="panel-head"><div class="panel-title">结构提示</div><span class="panel-note">元素级 · 非成败结论</span></div>
    <div class="stack">${hints.map((h) => `
      <div class="hint-card">
        <div class="row" style="gap:6px;align-items:center"><span class="hint-kind kind-${esc(h.kind)}">${esc(HINT_KIND[h.kind] || h.kind)}</span><strong class="small">${esc(h.name)}</strong></div>
        <p class="small muted" style="margin:4px 0 6px">${esc(h.detail)}</p>
        <div class="row wrap" style="gap:4px">${(h.passages || []).map((p) => `<button class="ref" data-passage="${esc(p)}">${esc(p)}</button>`).join("")}</div>
      </div>`).join("") || `<p class="small muted">无结构提示。</p>`}</div>
    ${st?.hints?.note ? `<p class="small muted" style="margin-top:8px">${esc(st.hints.note)}</p>` : ""}
  </div>`;
}

function renderWuxingPanel(wx) {
  if (!wx) return `<div class="panel"><p class="small muted">五行分布未提供。</p></div>`;
  const raw = wx.raw_counts || {}, weighted = wx.weighted_counts || {};
  const max = Math.max(1, ...Object.values(raw), ...Object.values(weighted));
  const row = ([k, v]) => `<div class="bar-row"><span class="bar-label">${esc(k)}</span><div class="bar"><span style="width:${(v / max) * 100}%"></span></div><span class="bar-num">${v}</span></div>`;
  return `<div class="panel">
    <div class="panel-head"><div class="panel-title">五行分布</div><span class="panel-note">计数 / 加权</span></div>
    <div class="section-label">原始计数</div>
    <div class="stack small">${Object.entries(raw).map(row).join("")}</div>
    <div class="section-label" style="margin-top:10px">加权计数</div>
    <div class="stack small">${Object.entries(weighted).map(row).join("")}</div>
    ${wx.weight_note ? `<p class="small muted" style="margin-top:8px">${esc(wx.weight_note)}</p>` : ""}
  </div>`;
}

function renderZhihuaPanel(list) {
  const items = list || [];
  return `<div class="panel">
    <div class="panel-head"><div class="panel-title">制化候选</div><span class="panel-note">${items.length} 条</span></div>
    <details class="fold"><summary>展开候选与证据层级</summary>
      <div class="stack small" style="margin-top:8px">${items.map((x) => `
        <div class="zhihua-row"><div>${esc(x.statement)}</div><div class="faint">${esc(x.level || "")} · 中心${esc(x.center || "")} / 作用${esc(x.agent || "")}</div></div>`).join("")}</div>
    </details>
  </div>`;
}

function renderConclusions(r) {
  return `<section class="panel" style="margin-top:16px">
    <div class="panel-head"><div class="panel-title">结论汇总</div><span class="panel-note">${(r.conclusions || []).length} 条 · 不越出规则层</span></div>
    <div class="stack">${(r.conclusions || []).map((c) => `
      <div class="conclusion-row">
        <span class="rs rs-${esc(c.status || "skipped")}">${esc(RULE_STATUS[c.status] || c.status || "")}</span>
        <div><div class="small"><strong>${esc(c.name)}</strong> <span class="mono faint">${esc(c.rule_id)}</span></div>
          <p class="small" style="margin-top:2px">${esc(c.statement)}</p>
          <div class="small faint">${esc(c.level || "")}</div></div>
      </div>`).join("") || `<p class="small muted">本次报告无结论条目。</p>`}</div>
  </section>`;
}

function renderRuleTimeline(r) {
  const rules = r.rules || [];
  const counts = {};
  for (const rule of rules) counts[rule.status] = (counts[rule.status] || 0) + 1;
  const filtered = state.reportFilter === "all" ? rules : rules.filter((x) => x.status === state.reportFilter);
  const chips = [["all", `全部 ${rules.length}`]].concat(
    Object.keys(RULE_STATUS).filter((s) => counts[s]).map((s) => [s, `${RULE_STATUS[s]} ${counts[s]}`])
  );
  return `<section class="panel report-rules" style="margin-top:16px">
    <div class="panel-head"><div class="panel-title">规则执行 trace</div><span class="panel-note">${rules.length} 条 · 逐条可追溯</span></div>
    <div class="filterbar" style="margin:0 0 12px">${chips.map(([k, label]) => `<button class="chip clickable ${state.reportFilter === k ? "active" : ""}" data-rule-filter="${k}">${esc(label)}</button>`).join("")}</div>
    <div class="rule-timeline">${filtered.map(renderRuleCard).join("") || `<p class="small muted">该状态下没有规则。</p>`}</div>
  </section>`;
}

function renderRuleCard(rule) {
  const status = rule.status || "skipped";
  return `<article class="rule-card" id="rule-${esc(rule.rule_id)}" data-status="${esc(status)}">
    <header class="rule-head">
      <div><div class="mono small muted">${esc(rule.rule_id)}</div><h3>${esc(rule.name)}</h3></div>
      <span class="rs rs-${esc(status)}">${esc(RULE_STATUS[status] || status)}</span>
    </header>
    <div class="rule-inputs small">${Object.entries(rule.inputs || {}).map(([k, v]) => `<span><em>${esc(k)}</em> ${esc(typeof v === "string" ? v : JSON.stringify(v))}</span>`).join("")}</div>
    ${(rule.algorithm_ids || []).length ? `<div class="row wrap small" style="margin-top:6px;gap:4px"><span class="faint">算法</span>${rule.algorithm_ids.map((a) => `<button class="ref" data-kb-alg="${esc(a)}">${esc(a)}</button>`).join("")}</div>` : ""}
    ${status === "blocked" ? `<div class="rule-halt"><strong>挂起</strong>该规则未执行，原因见下列校勘检查。</div>` : ""}
    ${status === "skipped" ? `<div class="rule-halt faint"><strong>缺输入</strong>该规则未执行，原因见下列检查。</div>` : ""}
    <div class="checks">${(rule.checks || []).map((c) => `
      <div class="check">
        <div class="check-desc">${esc(c.desc)}</div>
        <div class="check-body"><div>${esc(c.result)}</div><div class="check-ev small">${linkifyRefs(c.evidence)}</div></div>
      </div>`).join("")}</div>
    <div class="rule-conclusion"><span class="section-label">结论</span><p>${esc(rule.conclusion || "—")}</p></div>
    ${(rule.citations || []).length ? `<div class="rule-cites"><div class="section-label">引证</div>${rule.citations.map((c) => `
      <blockquote class="cite"><p>${esc(c.quote || "")}</p><button class="ref" data-passage="${esc(c.passage_id)}">${esc(c.passage_id)}</button></blockquote>`).join("")}</div>` : ""}
    ${(rule.conflicts || []).length ? `<div class="rule-conflicts"><div class="section-label">原文冲突 · 并列不裁决</div>${rule.conflicts.map(renderConflict).join("")}</div>` : ""}
    ${rule.notes ? `<p class="small muted rule-notes">备注：${esc(rule.notes)}</p>` : ""}
  </article>`;
}

function renderConflict(c) {
  if (typeof c === "string") return `<div class="conflict-item small">${esc(c)}</div>`;
  const rows = Object.entries(c || {}).filter(([k]) => k !== "rule_id");
  return `<div class="conflict-item">${rows.map(([k, v]) => {
    const val = Array.isArray(v)
      ? v.map((x) => (typeof x === "string" ? esc(x) : esc(JSON.stringify(x)))).join("；")
      : esc(typeof v === "object" && v !== null ? JSON.stringify(v) : v);
    return `<div class="kv"><span>${esc(k)}</span><div>${val}</div></div>`;
  }).join("")}</div>`;
}

function renderConflicts(r) {
  const list = r.conflicts || [];
  return `<section class="panel" style="margin-top:16px">
    <div class="panel-head"><div class="panel-title">冲突</div><span class="panel-note">原文内部两说 · 并列展示，不裁决</span></div>
    ${list.length ? `<div class="conflict-grid">${list.map(renderConflict).join("")}</div>` : `<p class="small muted">本次报告无冲突条目。</p>`}
  </section>`;
}

function renderUnresolved(r) {
  const list = r.unresolved || [];
  return `<section class="panel" style="margin-top:16px">
    <div class="panel-head"><div class="panel-title">未决 · 未计算项</div><span class="panel-note">${list.length} 条</span></div>
    <div class="unresolved-list">${list.map((u) => `
      <div class="unresolved-row"><div><strong>${esc(u.item)}</strong><div class="small muted">${esc(u.reason)}</div></div><div class="small mono">${linkifyRefs(u.ref)}</div></div>`).join("") || `<p class="small muted">无。</p>`}</div>
    <p class="small muted" style="margin-top:10px">未决项不由页面补全为确定结论；仅在研究层给出条件与依据后变更。</p>
  </section>`;
}

function citationIndex(r) {
  const map = new Map();
  for (const rule of r.rules || []) {
    const add = (pid) => {
      if (!pid) return;
      if (!map.has(pid)) map.set(pid, new Set());
      map.get(pid).add(rule.rule_id);
    };
    (rule.passage_ids || []).forEach(add);
    (rule.citations || []).forEach((c) => add(c.passage_id));
  }
  return map;
}

function renderCitationIndex(r) {
  const map = citationIndex(r);
  const kb = state.kbIndex?.passages || {};
  const rows = [...map.entries()].sort((a, b) => a[0].localeCompare(b[0]));
  const algMap = new Map();
  for (const rule of r.rules || []) {
    for (const a of rule.algorithm_ids || []) {
      if (!algMap.has(a)) algMap.set(a, new Set());
      algMap.get(a).add(rule.rule_id);
    }
  }
  return `<section class="panel" style="margin-top:16px">
    <div class="panel-head"><div class="panel-title">Citation 双向索引</div><span class="panel-note">判断 → 原典；原典 → 判断</span></div>
    <div class="cite-index">${rows.map(([pid, rules]) => `
      <button class="cite-row" data-passage="${esc(pid)}">
        <span class="mono">${esc(pid)}</span>
        <span class="cite-title">${esc(kb[pid]?.title || state.kbIndex?.chapters?.[pid]?.title || "KB 标题待接入")}</span>
        <span class="small muted">${rules.size} 条规则引用</span>
      </button>`).join("")}</div>
    ${algMap.size ? `<div class="section-label" style="margin-top:14px">算法记录</div>
      <div class="row wrap" style="gap:6px">${[...algMap.entries()].map(([a, rules]) => `
        <button class="ref" data-kb-alg="${esc(a)}">${esc(a)} · ${esc(state.kbIndex?.algorithms?.[a]?.name || "算法")} <span class="faint">×${rules.size}</span></button>`).join("")}</div>` : ""}
    <p class="small muted" style="margin-top:10px">点击篇章查看原文、研究层解读与反向引用；KB 未接入时仅显示报告内引文，不补全原文。</p>
  </section>`;
}

function renderReportDisclaimers(meta) {
  const list = meta?.disclaimers || [];
  if (!list.length) return "";
  return `<section class="report-disclaimers panel" style="margin-top:16px">
    <div class="section-label">引擎声明 · 协议要求原样展示</div>
    ${list.map((d) => `<p class="small muted">${esc(d)}</p>`).join("")}
    ${meta.engine ? `<p class="small faint mono">${esc(meta.engine)} v${esc(meta.version)} · ${esc(meta.kb_batch || "")} · ${esc(meta.generated || "")}</p>` : ""}
  </section>`;
}

function reverseRulesBlock(pid) {
  const rules = (state.report?.rules || []).filter((r) =>
    (r.passage_ids || []).includes(pid) || (r.citations || []).some((c) => c.passage_id === pid));
  if (!rules.length) {
    return `<div class="section-block"><div class="section-label">反向引用</div><div class="small muted">当前报告无规则引用此篇。</div></div>`;
  }
  return `<div class="section-block"><div class="section-label">反向引用 · 本报告中引用此篇的规则</div>
    <div class="stack small">${rules.map((r) => `<div class="row" style="gap:8px;align-items:center">
      <span class="rs rs-${esc(r.status)}">${esc(RULE_STATUS[r.status] || r.status)}</span>
      <button class="ref" data-rule-jump="${esc(r.rule_id)}">${esc(r.name)}</button>
      <span class="mono faint">${esc(r.rule_id)}</span></div>`).join("")}</div></div>`;
}

let passageToken = 0;
async function openPassage(id, quote = "") {
  const token = ++passageToken;
  openInspector("passage", id, `<div class="pending-box small">正在读取 KB 篇章记录 ${esc(id)}…</div>${reverseRulesBlock(id)}`);
  try {
    const data = await loadJSON(`/api/kb/passage/${encodeURIComponent(id)}`);
    if (token !== passageToken) return;
    $("#inspector-title").textContent = data.passage?.title || id;
    $("#inspector-body").innerHTML = passageCard(id, quote, data, null);
  } catch (e) {
    if (token !== passageToken) return;
    $("#inspector-body").innerHTML = passageCard(id, quote, null, e);
  }
}

function passageCard(id, quote, data, err) {
  if (!data) {
    const ch = state.kbIndex?.chapters?.[id];
    return `${quote ? `<blockquote class="cite"><p>${esc(quote)}</p></blockquote>` : ""}
      <div class="pending-box small"><strong>KB 篇章记录未接入。</strong> 仅显示报告内引文，不补全原文。${ch?.title ? `<div class="small muted" style="margin-top:6px">篇目元数据：${esc(ch.title)}（${esc(ch.status || "未研究")}）</div>` : ""}${err ? `<div class="mono" style="margin-top:6px">${esc(err.message || "")}</div>` : ""}</div>
      ${reverseRulesBlock(id)}`;
  }
  const p = data.passage || {};
  const ch = data.chapter || {};
  return `
    <div class="spread"><span class="mono small muted">${esc(id)}</span><span class="rs rs-${kbStatusClass(p.status)}">${esc(p.status || "未研究")}</span></div>
    ${ch.title ? `<p class="small muted" style="margin-top:4px">${esc(ch.group_label || "")} · ${esc(ch.title)}${ch.volume ? ` · 卷${esc(ch.volume)}` : " · 卷次未核"}</p>` : ""}
    ${quote ? `<blockquote class="cite" style="margin-top:10px"><p>${esc(quote)}</p><span class="small faint">报告内引文</span></blockquote>` : ""}
    ${(p.original_text || []).length ? `<div class="section-block"><div class="section-label">原文</div><div class="section-body serif" style="line-height:1.9">${p.original_text.map((x) => `<p>${esc(x)}</p>`).join("")}</div></div>` : ""}
    ${p.locator ? `<p class="small muted">底本 ${esc(p.locator.edition || "")} · ${esc(p.locator.section || "")} · 锚点「${esc(p.locator.quote_anchor || "")}」</p>` : ""}
    ${p.modern_reading ? `<div class="section-block"><div class="section-label">现代解读 · 研究层</div><div class="section-body">${esc(p.modern_reading)}</div></div>` : ""}
    ${p.divination_semantics ? `<div class="section-block"><div class="section-label">术数含义 · 研究层</div><div class="section-body">${esc(p.divination_semantics)}</div></div>` : ""}
    ${(p.claims || []).length ? `<div class="section-block"><div class="section-label">claims · 证据层级</div><div class="stack small">${p.claims.map((c) => `
      <div class="claim"><span class="level lv-${esc(c.level)}">${esc(c.level)}</span><div>${esc(c.text)}${c.basis ? `<div class="faint">依据：${esc(c.basis)}</div>` : ""}</div></div>`).join("")}</div></div>` : ""}
    ${(p.ambiguities || []).length ? `<div class="section-block"><div class="section-label">歧义与争议 · 并列保存</div><div class="stack small">${p.ambiguities.map((a) => `
      <div class="ambiguity"><strong>${esc(a.issue)}</strong><div class="faint">选项：${(a.options || []).map(esc).join(" / ")}</div>${a.adjudication ? `<div>处理：${esc(a.adjudication)}</div>` : ""}</div>`).join("")}</div></div>` : ""}
    ${(p.cross_references || []).length ? `<div class="section-block"><div class="section-label">关联</div><div class="row wrap" style="gap:6px">${p.cross_references.map((x) => {
      const target = x.target || "";
      const attr = target.startsWith("YH-P") ? `data-passage="${esc(target)}"` : target.startsWith("YH-A") ? `data-kb-alg="${esc(target)}"` : "";
      return `<button class="chip clickable" ${attr}>${esc(x.relation || "关联")} · ${esc(target)}</button>`;
    }).join("")}</div></div>` : ""}
    ${(data.algorithms || []).length ? `<div class="section-block"><div class="section-label">相关算法</div><div class="row wrap" style="gap:6px">${data.algorithms.map((a) => `<button class="ref" data-kb-alg="${esc(a.id)}">${esc(a.id)} · ${esc(a.name || "")}</button>`).join("")}</div></div>` : ""}
    ${reverseRulesBlock(id)}
  `;
}

let kbAlgToken = 0;
async function openKbAlgorithm(id) {
  const token = ++kbAlgToken;
  openInspector("algorithm", id, `<div class="pending-box small">正在读取算法记录 ${esc(id)}…</div>`);
  try {
    const data = await loadJSON(`/api/kb/algorithm/${encodeURIComponent(id)}`);
    if (token !== kbAlgToken) return;
    $("#inspector-title").textContent = data.algorithm?.name || id;
    $("#inspector-body").innerHTML = algorithmCard(id, data, null);
  } catch (e) {
    if (token !== kbAlgToken) return;
    $("#inspector-body").innerHTML = `<div class="pending-box small"><strong>算法记录未接入。</strong> ${esc(e.message)}</div>`;
  }
}

function algorithmCard(id, data, err) {
  if (!data) return `<div class="pending-box small"><strong>算法记录未接入。</strong> ${esc(err?.message || "")}</div>`;
  const a = data.algorithm || {};
  const list = (arr, cls = "stack small") => `<div class="${cls}">${(arr || []).map((x) => `<div>· ${esc(x)}</div>`).join("") || `<span class="muted small">无</span>`}</div>`;
  return `
    <div class="spread"><span class="mono small muted">${esc(id)}</span><span class="rs rs-${kbStatusClass(a.status)}">${esc(a.status || "未研究")}</span></div>
    <p class="small muted" style="margin-top:4px">${esc(a.formalization_level || "")}</p>
    ${a.statement_original ? `<div class="section-block"><div class="section-label">原典依据</div><div class="section-body serif">${esc(a.statement_original)}</div></div>` : ""}
    ${a.rationale ? `<div class="section-block"><div class="section-label">算法化理由</div><div class="section-body">${esc(a.rationale)}</div></div>` : ""}
    ${a.scope ? `<div class="section-block"><div class="section-label">作用范围</div><div class="section-body">${esc(a.scope)}</div></div>` : ""}
    <div class="section-block"><div class="section-label">输入</div>${list(a.inputs)}</div>
    ${(a.preconditions || []).length ? `<div class="section-block"><div class="section-label">前置条件</div>${list(a.preconditions)}</div>` : ""}
    ${(a.procedure || []).length ? `<div class="section-block"><div class="section-label">步骤</div><div class="section-body small"><ol style="padding-left:18px">${a.procedure.map((x) => `<li>${esc(x)}</li>`).join("")}</ol></div></div>` : ""}
    <div class="section-block"><div class="section-label">输出</div>${list(a.outputs)}</div>
    ${(a.exceptions || []).length ? `<div class="section-block"><div class="section-label">例外</div>${list(a.exceptions)}</div>` : ""}
    ${(a.conflicts || []).length ? `<div class="section-block"><div class="section-label">冲突 · 并列不裁决</div>${a.conflicts.map(renderConflict).join("")}</div>` : ""}
    ${a.uncertainty ? `<div class="section-block"><div class="section-label">不确定性</div><div class="section-body">${esc(a.uncertainty)}</div></div>` : ""}
    ${a.implementation ? `<div class="section-block"><div class="section-label">实现</div><div class="section-body small mono">${esc(a.implementation.module || "")} · ${esc(a.implementation.entry || "")}</div></div>` : ""}
    ${(a.tests || []).length ? `<div class="section-block"><div class="section-label">测试</div><div class="stack small">${a.tests.map((t) => `<div><strong>${esc(t.case)}</strong><div class="faint">期望：${esc(t.expect)}</div></div>`).join("")}</div></div>` : ""}
    ${(data.chapters || []).length ? `<div class="section-block"><div class="section-label">关联篇章</div><div class="row wrap" style="gap:6px">${data.chapters.map((c) => `<button class="ref" data-passage="${esc(c.id)}">${esc(c.id)} · ${esc(c.title || "")}</button>`).join("")}</div></div>` : ""}
  `;
}

function jumpToRule(ruleId) {
  closeInspector();
  if (state.route !== "report" || !state.report) return;
  if (state.reportFilter !== "all") {
    state.reportFilter = "all";
    renderReport();
  }
  requestAnimationFrame(() => {
    const el = document.getElementById("rule-" + ruleId);
    if (!el) { toast("未在当前报告找到 " + ruleId); return; }
    el.scrollIntoView({ behavior: "smooth", block: "center" });
    el.classList.add("flash");
    setTimeout(() => el.classList.remove("flash"), 1800);
  });
}

/* ---------- inspector ---------- */
function openEntry(id) {
  const e = entryById(id);
  if (!e) return;
  state.entryId = id;
  openInspector("knowledge", e.term, renderEntryDetail(e).replace(/^<div class="panel">|<\/div>$/g, ""));
}
function openRule(id) {
  const r = state.chart?.rules?.find((x) => x.id === id);
  if (!r) return;
  openInspector("rule", r.name, `
    <div class="spread"><span class="mono small muted">${esc(r.id)}</span>${statusChip(r.status)}</div>
    <div class="section-block"><div class="section-label">执行结果</div><div class="section-body">${esc(r.result)}</div></div>
    <div class="section-block"><div class="section-label">判断依据</div><div class="section-body">${esc(r.explanation)}</div></div>
    <div class="section-block"><div class="section-label">原典引用</div><div class="section-body">${(r.source_refs || []).length ? r.source_refs.map((s) => `<button class="source-ref" data-chapter="${esc(s)}">${esc(s)}</button>`).join(" ") : "<span class='muted'>暂无直接引用。</span>"}</div></div>
    <div class="pending-box small"><strong>研究层说明：</strong> 该条若为结构基线，只表示历法/结构计算；若为“条件不足”，不表示传统规则已被否定，只表示当前引擎未接入对应研究层条件。</div>`);
}
function openAlgorithm(id) {
  const a = algorithmById(id);
  if (!a) return;
  openInspector("algorithm", a.name, `
    <div class="spread"><span class="mono small muted">${esc(a.id)}</span>${statusChip(a.status)}</div>
    <div class="section-block"><div class="section-label">类别 / 输出</div><div class="section-body">${esc(a.category)} · ${esc(a.output)}</div></div>
    <div class="section-block"><div class="section-label">触发条件</div><div class="section-body">${esc(a.trigger)}</div></div>
    <div class="section-block"><div class="section-label">依赖</div><div class="section-body">${(a.depends_on || []).map((d) => `<button class="chip clickable" data-alg="${esc(d)}">${esc(d)}</button>`).join(" ") || "无"}</div></div>
    <div class="section-block"><div class="section-label">研究备注</div><div class="section-body">${esc(a.note)}</div></div>
    <div class="section-block"><div class="section-label">原典依据</div><div class="section-body">${(a.source_refs || []).map((s) => `<button class="source-ref" data-chapter="${esc(s)}">${esc(s)}</button>`).join(" ") || "<span class='muted'>待补。</span>"}</div></div>`);
}
function openExample(id) {
  const e = state.examples.find((x) => x.id === id);
  if (!e) return;
  openInspector("example", e.id, `
    <div class="section-block"><div class="section-label">原典出处</div><div class="section-body">${esc(e.source_text || "—")}</div></div>
    <div class="section-block"><div class="section-label">出生</div><div class="section-body">${esc(e.birth?.date || "")} ${esc(e.birth?.time || "")} · ${esc(e.birth?.location || "")}</div></div>
    <div class="section-block"><div class="section-label">古人断语</div><div class="section-body serif">${esc(e.original_judgment || "—")}</div></div>
    <div class="section-block"><div class="section-label">程序判断</div><div class="section-body">${esc(e.program_judgment || "—")}</div></div>
    <div class="section-block"><div class="section-label">差异</div><div class="section-body">${esc(e.diff || "—")}</div></div>`);
}

let inspectorTimer = null;
function openInspector(kind, title, body) {
  clearTimeout(inspectorTimer);
  state.lastFocus = document.activeElement;
  $("#inspector-eyebrow").textContent = { knowledge: "知识库", rule: "规则执行", algorithm: "算法", example: "命例", passage: "原典引证" }[kind] || "详情";
  $("#inspector-title").textContent = title;
  $("#inspector-body").innerHTML = body;
  $("#inspector").hidden = false;
  $("#scrim").hidden = false;
  requestAnimationFrame(() => $("#inspector").classList.add("open"));
  $("#inspector-close").focus();
}
function closeInspector() {
  const el = $("#inspector");
  if (!el.classList.contains("open")) { el.hidden = true; $("#scrim").hidden = true; return; }
  el.classList.remove("open");
  clearTimeout(inspectorTimer);
  inspectorTimer = setTimeout(() => { el.hidden = true; $("#scrim").hidden = true; }, 180);
  state.lastFocus?.focus?.();
}

/* ---------- search ---------- */
function openSearch() {
  $("#searchbar").hidden = false;
  $("#global-search").value = "";
  renderSearch("");
  $("#global-search").focus();
}
function closeSearch() {
  $("#searchbar").hidden = true;
  $("#global-search").value = "";
}
function renderSearch(q) {
  const query = q.trim();
  const out = [];
  if (query) {
    for (const ch of DATA.corpus.chapters) {
      if (ch.title.includes(query)) out.push({ kind: "篇", title: ch.title, sub: ch.id, href: `#/read/${ch.id}` });
      for (const p of ch.paragraphs) {
        if (p.text.includes(query)) {
          out.push({ kind: "原文", title: ch.title, sub: p.text.slice(0, 80), href: `#/read/${ch.id}` });
          break;
        }
      }
    }
    for (const e of DATA.kb.entries) {
      if (e.term.includes(query) || (e.excerpt || "").includes(query)) out.push({ kind: "术语", title: e.term, sub: e.excerpt?.slice(0, 80) || "", entry: e.id });
    }
    for (const a of DATA.algorithms.algorithms) {
      if (a.name.includes(query) || a.note.includes(query)) out.push({ kind: "算法", title: a.name, sub: a.note, alg: a.id });
    }
  }
  $("#search-results").innerHTML = query
    ? (out.slice(0, 24).map((r) => `<div class="sr-row" ${r.href ? `data-search-href="${esc(r.href)}"` : r.entry ? `data-entry="${esc(r.entry)}"` : `data-alg="${esc(r.alg)}"`}><div class="k">${esc(r.kind)}</div><div class="t">${esc(r.title)}<div class="small muted">${esc(r.sub || "")}</div></div></div>`).join("") || `<div class="pending-box">没有匹配结果。</div>`)
    : `<div class="small muted" style="padding:10px 0">输入篇名、术语、原文或算法名。按 Esc 关闭。</div>`;
  $$("[data-search-href]").forEach((el) => el.addEventListener("click", () => { location.hash = el.dataset.searchHref; closeSearch(); }));
  $$("#search-results [data-entry]").forEach((el) => el.addEventListener("click", () => { closeSearch(); openEntry(el.dataset.entry); }));
  $$("#search-results [data-alg]").forEach((el) => el.addEventListener("click", () => { closeSearch(); openAlgorithm(el.dataset.alg); }));
}

/* ---------- toast ---------- */
let toastTimer = null;
function toast(msg) {
  const el = $("#toast");
  el.textContent = msg;
  el.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { el.hidden = true; }, 2400);
}

boot();
