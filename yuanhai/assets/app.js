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
  present: null,
  presentLoading: false,
  presentError: null,
  presentRequested: false,
  presentInput: {
    mode: "birth", date: "1990-05-20", time: "12:00", sex: "male",
    pillars: ["庚午", "辛巳", "乙酉", "壬午"], dayun_gz: "", year: 2026,
  },
  presentDayunIndex: null,
  learnMode: false,
  presentShowAll: false,
  presentLayer: "all",
  studyMeta: null,
  studyMetaLoaded: false,
  studyFilter: "all",
  studyFilter2: "all",
  studyFilter3: "all",
  studyFilter4: "all",
  studyFilter5: "all",
  studyFilter6: "all",
  studyFilter7: "all",
  studyFilter8: "all",
  studyFilter9: "all",
  studyFilter10: "all",
  studyFilter11: "all",
  studyFilter12: "all",
  studyFilter13: "all",
  studyFilter14: "all",
  studyFilter15: "all",
  graphMode: "list",
  algFilter: "all",
  report: null,
  reportSource: "",
  reportStale: false,
  reportFilter: "all",
  reportLoading: false,
  reportError: null,
  reportRequested: false,
  reportMeta: null,
  reportMetaLoaded: false,
  reportArchive: [],
  reportFocus: null,
  kbIndex: null,
  kbIndexLoaded: false,
  kbMode: "terms",
  compare: null,
  compareMode: "overview",
  compareLoaded: false,
  compareError: null,
  compareChart: "CC-01",
  compareDivFilter: "all",
  stats: null,
  kbCases: null,
  kbCasesLoaded: false,
  kbMap: null,
  kbMapLoaded: false,
  readAnchor: null,
  editions: null,
  editionsLoaded: false,
  caseRevealed: {},
  caseRuns: {},
  caseVerdicts: {},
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

function applyFontScheme(scheme, persist) {
  const qiji = scheme === "qiji";
  if (qiji) document.documentElement.dataset.font = "qiji";
  else delete document.documentElement.dataset.font;
  const btn = $("#font-toggle");
  if (btn) {
    btn.setAttribute("aria-pressed", qiji ? "true" : "false");
    btn.textContent = qiji ? "字体 · 刻本" : "字体 · 宋体";
  }
  if (persist) {
    try { localStorage.setItem("yuanhai.font_scheme", qiji ? "qiji" : "song"); } catch {}
  }
}

async function boot() {
  let savedFont = "song";
  try { savedFont = localStorage.getItem("yuanhai.font_scheme") || "song"; } catch {}
  applyFontScheme(savedFont, false);
  $("#font-toggle")?.addEventListener("click", () => {
    const next = document.documentElement.dataset.font === "qiji" ? "song" : "qiji";
    applyFontScheme(next, true);
    toast(next === "qiji" ? "已切换为古籍刻本字体（Qiji）" : "已切换为标准宋体");
  });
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
    try { state.stats = await loadJSON("/api/stats"); } catch { state.stats = null; }
    try { state.reportArchive = JSON.parse(localStorage.getItem("yuanhai.report_archive") || "[]"); }
    catch { state.reportArchive = []; }
    try { state.caseVerdicts = JSON.parse(localStorage.getItem("yuanhai.case_verdicts") || "{}"); }
    catch { state.caseVerdicts = {}; }
    const saved = localStorage.getItem("yuanhai.chart");
    state.chart = saved ? JSON.parse(saved) : demo;
    state.selectedYear = state.chart?.annual?.[0]?.year || 2026;
    const status = $("#data-status");
    status.textContent = "原典层已就绪 · 研究层载入中";
    status.classList.add("ready");
    loadJSON("/api/report/meta").then((m) => {
      if (m && m.engine && m.engine.available) {
        status.textContent = "原典层已就绪 · 研究引擎已接入";
      } else {
        status.textContent = "原典层已就绪 · 研究层未接入";
      }
    }).catch(() => { status.textContent = "原典层已就绪 · 研究层未接入"; });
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
    const editionsBtn = ev.target.closest("[data-editions]");
    if (editionsBtn) {
      ev.preventDefault();
      openEditions(editionsBtn.dataset.editions);
      return;
    }
    const anchor = ev.target.closest("[data-read-anchor]");
    if (anchor) {
      ev.preventDefault();
      const parts = anchor.dataset.readAnchor.split(":");
      const chapter = parts[0], para = parts[1];
      closeInspector();
      if (state.route === "read" && state.chapterId === chapter) {
        const target = document.getElementById(para);
        if (target) {
          target.scrollIntoView({ behavior: "smooth", block: "center" });
          target.classList.add("flash");
          setTimeout(() => target.classList.remove("flash"), 1800);
        }
      } else {
        state.readAnchor = para || null;
        navTo("read", chapter);
      }
      return;
    }
    const cmpRetry = ev.target.closest("[data-compare-retry]");
    if (cmpRetry) {
      ev.preventDefault();
      state.compareLoaded = false;
      state.compareError = null;
      state.compare = null;
      loadCompare();
      return;
    }
    const kbCase = ev.target.closest("[data-case]");
    if (kbCase) {
      ev.preventDefault();
      openKbCase(kbCase.dataset.case);
      return;
    }
    const caseRun = ev.target.closest("[data-case-run]");
    if (caseRun) {
      ev.preventDefault();
      runKbCase(caseRun.dataset.caseRun);
      return;
    }
    const caseReveal = ev.target.closest("[data-case-reveal]");
    if (caseReveal) {
      ev.preventDefault();
      state.caseRevealed[caseReveal.dataset.caseReveal] = true;
      const c = (state.kbCases || []).find((x) => x.id === caseReveal.dataset.caseReveal);
      if (c) renderCaseInspector(c);
      return;
    }
    const caseHide = ev.target.closest("[data-case-hide]");
    if (caseHide) {
      ev.preventDefault();
      state.caseRevealed[caseHide.dataset.caseHide] = false;
      const c = (state.kbCases || []).find((x) => x.id === caseHide.dataset.caseHide);
      if (c) renderCaseInspector(c);
      return;
    }
    const verdictSave = ev.target.closest("[data-case-verdict-save]");
    if (verdictSave) {
      ev.preventDefault();
      saveCaseVerdict(verdictSave.dataset.caseVerdictSave);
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
    const pdayun = ev.target.closest("[data-present-dayun]");
    if (pdayun) {
      ev.preventDefault();
      state.presentDayunIndex = Number(pdayun.dataset.presentDayun);
      runPresent(buildPresentPayload());
      return;
    }
    const toReport = ev.target.closest("[data-present-to-report]");
    if (toReport) {
      ev.preventDefault();
      if (state.present?.report) {
        state.report = state.present.report;
        state.reportSource = "我的八字 · 原典呈现";
        state.reportStale = false;
        state.reportError = null;
        state.reportFilter = "all";
        state.reportRequested = true;
        navTo("report");
      }
      return;
    }
    const learnToggle = ev.target.closest("[data-learn-toggle]");
    if (learnToggle) {
      ev.preventDefault();
      state.learnMode = !state.learnMode;
      if (state.route === "chart") renderChart();
      return;
    }
    const player = ev.target.closest("[data-present-layer]");
    if (player) {
      ev.preventDefault();
      state.presentLayer = player.dataset.presentLayer;
      if (state.route === "chart") renderChart();
      return;
    }
    const sfilter = ev.target.closest("[data-study-filter]");
    if (sfilter) {
      ev.preventDefault();
      state.studyFilter = sfilter.dataset.studyFilter;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter2 = ev.target.closest("[data-study-filter2]");
    if (sfilter2) {
      ev.preventDefault();
      state.studyFilter2 = sfilter2.dataset.studyFilter2;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter3 = ev.target.closest("[data-study-filter3]");
    if (sfilter3) {
      ev.preventDefault();
      state.studyFilter3 = sfilter3.dataset.studyFilter3;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter4 = ev.target.closest("[data-study-filter4]");
    if (sfilter4) {
      ev.preventDefault();
      state.studyFilter4 = sfilter4.dataset.studyFilter4;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter5 = ev.target.closest("[data-study-filter5]");
    if (sfilter5) {
      ev.preventDefault();
      state.studyFilter5 = sfilter5.dataset.studyFilter5;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter6 = ev.target.closest("[data-study-filter6]");
    if (sfilter6) {
      ev.preventDefault();
      state.studyFilter6 = sfilter6.dataset.studyFilter6;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter7 = ev.target.closest("[data-study-filter7]");
    if (sfilter7) {
      ev.preventDefault();
      state.studyFilter7 = sfilter7.dataset.studyFilter7;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter8 = ev.target.closest("[data-study-filter8]");
    if (sfilter8) {
      ev.preventDefault();
      state.studyFilter8 = sfilter8.dataset.studyFilter8;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter9 = ev.target.closest("[data-study-filter9]");
    if (sfilter9) {
      ev.preventDefault();
      state.studyFilter9 = sfilter9.dataset.studyFilter9;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter10 = ev.target.closest("[data-study-filter10]");
    if (sfilter10) {
      ev.preventDefault();
      state.studyFilter10 = sfilter10.dataset.studyFilter10;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter11 = ev.target.closest("[data-study-filter11]");
    if (sfilter11) {
      ev.preventDefault();
      state.studyFilter11 = sfilter11.dataset.studyFilter11;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter12 = ev.target.closest("[data-study-filter12]");
    if (sfilter12) {
      ev.preventDefault();
      state.studyFilter12 = sfilter12.dataset.studyFilter12;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter13 = ev.target.closest("[data-study-filter13]");
    if (sfilter13) {
      ev.preventDefault();
      state.studyFilter13 = sfilter13.dataset.studyFilter13;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter14 = ev.target.closest("[data-study-filter14]");
    if (sfilter14) {
      ev.preventDefault();
      state.studyFilter14 = sfilter14.dataset.studyFilter14;
      if (state.route === "study") renderStudy();
      return;
    }
    const sfilter15 = ev.target.closest("[data-study-filter15]");
    if (sfilter15) {
      ev.preventDefault();
      state.studyFilter15 = sfilter15.dataset.studyFilter15;
      if (state.route === "study") renderStudy();
      return;
    }
    const scrollTo = ev.target.closest("[data-scroll-to]");
    if (scrollTo) {
      ev.preventDefault();
      const target = document.getElementById(scrollTo.dataset.scrollTo);
      if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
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
  closeInspector();
  $$(".nav a").forEach((a) => a.classList.toggle("active", a.dataset.route === state.route));
  window.scrollTo({ top: 0, behavior: "auto" });
  const main = $("#main");
  main.innerHTML = "";
  if (state.route === "home") renderHome();
  else if (state.route === "read") renderRead(state.arg);
  else if (state.route === "knowledge") renderKnowledge();
  else if (state.route === "chart") renderChart();
  else if (state.route === "study") renderStudy();
  else if (state.route === "report") renderReport();
  else if (state.route === "compare") renderCompare();
  else if (state.route === "examples") renderExamples();
  else if (state.route === "algorithms") renderAlgorithms();
  else if (state.route === "progress") renderProgress();
  else renderHome();
}

/* ---------- home ---------- */
function dataHealthIssues(st = state.stats) {
  const research = st?.research || {};
  const issues = [];
  if (research.integrity?.degraded) {
    issues.push(`KB ${research.integrity.errors.length} 个文件未载入（${research.integrity.errors.join("、")}）`);
  }
  if (research.coverage && research.coverage.consistent === false) {
    issues.push(`coverage 声明 ${research.coverage.declared_studied ?? "—"} 已研究 / ${research.coverage.declared_passages ?? "—"} 记录 / ${research.coverage.declared_algorithms ?? "—"} 算法 / ${research.coverage.declared_cases ?? "—"} 命例，实际 ${research.coverage.actual_studied ?? "—"} / ${research.coverage.actual_passages ?? "—"} / ${research.coverage.actual_algorithms ?? "—"} / ${research.coverage.actual_cases ?? "—"}`);
  }
  if (st?.workspace?.dirty) {
    issues.push(`当前工作区 ${st.workspace.branch || ""} ${st.workspace.commit || ""} 有 ${st.workspace.changed?.length || 0} 个未提交改动；报告为开发态`);
  }
  return issues;
}

function renderDataHealth(st = state.stats) {
  const issues = dataHealthIssues(st);
  if (!issues.length) return "";
  return `<div class="pending-box small" style="margin-top:12px"><strong>研究数据处于开发态。</strong> ${issues.map(esc).join("；")}。页面以实际解析数据为准，不补全缺失项。</div>`;
}

function renderHome() {
  const c = DATA.corpus.meta;
  const s = DATA.coverage.summary;
  const chapters = DATA.corpus.chapters.filter((x) => x.paragraphs.length);
  const recent = chapters.slice(0, 6);
  const st = state.stats || {};
  const reading = st.reading || {
    chapters: c.chapter_count, chapters_with_text: s.original_done,
    paragraphs: c.paragraph_count, terms: s.terms_indexed,
  };
  const research = st.research || { chapters: 0, by_status: {}, passages: 0, algorithms: 0, cases: 0 };
  const researched = research.studied ?? Object.entries(research.by_status || {})
    .filter(([k]) => ["已算法化", "部分算法化", "已研究"].includes(k))
    .reduce((n, [, v]) => n + v, 0);
  const eng = st.engine || {};
  const originalPct = Math.round((reading.chapters_with_text / Math.max(1, reading.chapters)) * 100);
  const researchPct = Math.round((researched / Math.max(1, research.chapters)) * 100);
  const statusText = Object.entries(research.by_status || {})
    .filter(([k]) => k !== "未研究").map(([k, v]) => `${k}${v}`).join(" / ");
  $("#main").innerHTML = `
    <section class="hero">
      <div>
        <div class="eyebrow">Digital Research Platform · 第一部</div>
        <h1>渊海子平<small>原典 · 理论 · 推演 · 命例</small></h1>
        <p class="lede">一个可计算的《渊海子平》数字研究平台。原典按篇次展开，术语、算法与命例以研究层接入；不是算命页面，而是可复核的阅读与推演工作台。</p>
        <div class="hero-actions">
          <button class="btn primary" data-nav="chart">输入八字 · 看原典呈现</button>
          <button class="btn" data-nav="read" data-arg="${chapters[0]?.id || ""}">开始研读</button>
          <button class="btn ghost" data-nav="study">进入研习</button>
        </div>
      </div>
      <div class="hero-meta">
        <div><span>底本</span><strong>Wikisource · oldid ${esc(c.oldid)}</strong></div>
        <div><span>阅读层</span><strong>${reading.chapters} 篇 · ${reading.paragraphs.toLocaleString()} 段</strong></div>
        <div><span>研究层</span><strong>${research.chapters ? `${researched}/${research.chapters} 条已研究` : "未接入"}</strong></div>
        <div><span>引擎</span><strong>${eng.available ? `${esc(eng.version || "0.1.0")} · ${eng.rules} 条规则` : "未接入"}</strong></div>
      </div>
    </section>
    ${renderDataHealth(st)}

    <section class="stats">
      <div class="stat"><div class="n">${reading.chapters}</div><div class="l">阅读篇次</div></div>
      <div class="stat"><div class="n">${Number(reading.paragraphs).toLocaleString()}</div><div class="l">转录段落</div></div>
      <div class="stat"><div class="n">${reading.terms}</div><div class="l">术语索引</div></div>
      <div class="stat"><div class="n">${researched}<span class="faint" style="font-size:14px">/${research.chapters || "—"}</span></div><div class="l">已研究条目</div></div>
      <div class="stat"><div class="n">${research.algorithms || "—"}</div><div class="l">研究层算法</div></div>
    </section>

    <section class="grid-3">
      <div class="panel">
        <div class="panel-head"><div class="panel-title">原典层</div><span class="panel-note">固定底本</span></div>
        <p class="muted small">按卷次与篇名组织原文，保留段落编号、底本与固定版本；可全文搜索、按术语跳转。</p>
        <div class="bar"><span style="width:${originalPct}%"></span></div>
        <div class="spread small muted" style="margin-top:6px"><span>有正文篇次</span><span>${reading.chapters_with_text}/${reading.chapters}</span></div>
        <div class="row" style="margin-top:14px">
          <button class="btn small" data-nav="read" data-arg="${chapters[0]?.id || ""}">进入阅读</button>
          <button class="btn small ghost" data-nav="progress">查看覆盖</button>
        </div>
      </div>
      <div class="panel">
        <div class="panel-head"><div class="panel-title">研究层</div><span class="panel-note">Claude KB</span></div>
        <p class="muted small">原典篇章记录、研究层算法与命例按状态分层；未研究、争议与未决不补全为确定结论。</p>
        <div class="bar accent"><span style="width:${researchPct}%"></span></div>
        <div class="spread small muted" style="margin-top:6px"><span>${statusText || "研究条目未接入"}</span><span>${researchPct}%</span></div>
        <div class="row" style="margin-top:14px">
          <button class="btn small" data-nav="knowledge">打开知识库</button>
          <button class="btn small ghost" data-nav="algorithms">算法状态</button>
        </div>
      </div>
      <div class="panel">
        <div class="panel-head"><div class="panel-title">推演层</div><span class="panel-note">${eng.available ? "研究引擎" : "结构基线"}</span></div>
        <p class="muted small">${eng.available ? `引擎 ${esc(eng.version || "")} 输出逐规则 trace；格局、旺衰与岁运按实际研究进度显示。` : "四柱、十神、藏干、五行计数为历法基线；研究层引擎尚未接入。"}</p>
        <div class="bar gold"><span style="width:${eng.available ? 100 : 40}%"></span></div>
        <div class="spread small muted" style="margin-top:6px"><span>已实现规则</span><span>${eng.available ? `${eng.rules} 条` : "结构基线"}</span></div>
        <div class="row" style="margin-top:14px">
          <button class="btn small" data-nav="chart">我的八字</button>
          <button class="btn small ghost" data-nav="compare">对照研究</button>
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
        <div class="panel"><div class="eyebrow">02 · 理论</div><h3>沿关系理解</h3><p class="muted small">在知识库查看术语依赖、原典研究记录、算法记录，以及 claims、歧义与相互引用。</p></div>
        <div class="panel"><div class="eyebrow">03 · 推演</div><h3>在盘中观察</h3><p class="muted small">输入出生信息查看结构基线；研究层逐规则 trace、引证与未决在推演报告中并列。</p></div>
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
  if (!state.kbMapLoaded) {
    ensureKbMap().then(() => { if (state.route === "read") renderRead(state.chapterId); });
  }
  const mapped = state.kbMap?.chapters?.[current.id] || [];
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
            <button class="text-btn" data-editions="${esc(current.id)}">底本与校勘</button>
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
        ${mapped.length ? `<section class="panel reading-research" style="margin-top:26px">
          <div class="panel-head"><div class="panel-title">研究层对应</div><span class="panel-note">${mapped.length} 条 · 原文精确匹配</span></div>
          <div class="stack small">${mapped.map((pid) => {
            const m = state.kbMap.passages[pid];
            return `<div class="row wrap" style="gap:8px;align-items:center;padding:5px 0;border-bottom:1px dashed var(--line)">
              <button class="ref" data-passage="${esc(pid)}">${esc(pid)}</button>
              <strong class="small">${esc(m.title || "")}</strong>
              <span class="rs rs-${kbStatusClass(m.status)}">${esc(m.status || "")}</span>
              <button class="text-btn" style="margin-left:auto" data-read-anchor="${esc(m.chapter)}:${esc(m.paragraph)}">定位 ${esc(m.paragraph)}</button>
            </div>`;
          }).join("")}</div>
          <p class="small muted" style="margin-top:8px">按原文去标点后 40 字窗口精确匹配；未匹配不代表该篇无研究。点击篇章 ID 查看原文、claims 与关联算法。</p>
        </section>` : ""}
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
  if (state.readAnchor) {
    const target = document.getElementById(state.readAnchor);
    state.readAnchor = null;
    if (target) {
      target.scrollIntoView({ behavior: "smooth", block: "center" });
      target.classList.add("flash");
      setTimeout(() => target.classList.remove("flash"), 1800);
    }
  }
}

/* ---------- knowledge ---------- */
function renderKnowledge() {
  if (!state.kbIndexLoaded) {
    ensureKbIndex().then(() => { if (state.route === "knowledge") renderKnowledge(); });
  }
  const entries = DATA.kb.entries;
  const cats = DATA.kb.meta.categories;
  const q = state.kbQuery.trim();
  const mode = state.kbMode || "terms";
  const filtered = entries.filter((e) =>
    (state.category === "all" || e.category === state.category) &&
    (!q || e.term.includes(q) || (e.excerpt || "").includes(q) || (e.aliases || []).some((a) => a.includes(q)))
  );
  const selected = entryById(state.entryId) || filtered[0] || entries[0];
  state.entryId = selected?.id;
  const records = Object.entries(state.kbIndex?.passages || {}).map(([id, p]) => ({ id, ...p }))
    .filter((p) => !q || p.id.includes(q) || (p.title || "").includes(q) || (p.status || "").includes(q))
    .sort((a, b) => a.id.localeCompare(b.id));
  const kbAlgs = Object.entries(state.kbIndex?.algorithms || {}).map(([id, a]) => ({ id, ...a }))
    .filter((a) => !q || a.id.includes(q) || (a.name || "").includes(q) || (a.status || "").includes(q))
    .sort((a, b) => a.id.localeCompare(b.id));
  const counts = {
    terms: entries.length,
    records: Object.keys(state.kbIndex?.passages || {}).length,
    algorithms: Object.keys(state.kbIndex?.algorithms || {}).length,
  };
  $("#main").innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">Knowledge Base</div><h1>理论知识库</h1><p class="lede">术语索引、原典研究记录与研究层算法分栏。详情在右侧展开，原文、条件、争议与引证按研究层实际状态显示。</p></div>
      ${mode === "terms" ? `<div class="row">
        <button class="btn small ${state.graphMode === "list" ? "primary" : ""}" data-kb-mode="list">列表</button>
        <button class="btn small ${state.graphMode === "graph" ? "primary" : ""}" data-kb-mode="graph">关系图</button>
      </div>` : `<span class="chip ${state.kbIndexLoaded ? "jade" : "gold"}">KB ${state.kbIndexLoaded ? "已接入" : "载入中"}</span>`}
    </div>
    ${renderDataHealth()}
    <div class="segmented" style="margin-bottom:12px">
      <button class="${mode === "terms" ? "active" : ""}" data-kb-view="terms">术语索引 ${counts.terms}</button>
      <button class="${mode === "records" ? "active" : ""}" data-kb-view="records">原典研究记录 ${counts.records}</button>
      <button class="${mode === "algorithms" ? "active" : ""}" data-kb-view="algorithms">研究层算法 ${counts.algorithms}</button>
    </div>
    ${mode === "terms" ? `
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
        </div>`}` : `
      <div class="filterbar">
        <input class="side-search" id="kb-search" placeholder="搜索 ${mode === "records" ? "篇名 / ID / 状态" : "算法名 / ID / 状态"}…" value="${esc(q)}" style="max-width:320px" />
        <span class="small muted" style="margin-left:auto">${mode === "records" ? "点击条目查看原文、研究层解读与反向引用" : "点击条目查看算法依据、步骤、冲突与测试"}</span>
      </div>
      <div class="kb-layout">
        <div class="entry-list">
          ${mode === "records" ? records.map((p) => `
            <button class="entry-row" data-passage="${esc(p.id)}">
              <span class="term-name">${esc(p.title || "未命名篇章")}</span>
              <span class="cat mono">${esc(p.id)}</span>
              <span class="excerpt">${esc(p.status || "未研究")}</span>
              <span class="rs rs-${kbStatusClass(p.status)}">${esc(p.status || "未研究")}</span>
            </button>`).join("") || `<div class="pending-box">${state.kbIndexLoaded ? "没有匹配的研究记录。" : "正在载入 KB 研究记录…"}</div>`
          : kbAlgs.map((a) => `
            <button class="entry-row" data-kb-alg="${esc(a.id)}">
              <span class="term-name">${esc(a.name || "未命名算法")}</span>
              <span class="cat mono">${esc(a.id)}</span>
              <span class="excerpt">${esc(a.formalization_level || a.status || "")}</span>
              <span class="rs rs-${kbStatusClass(a.status)}">${esc(a.status || "未研究")}</span>
            </button>`).join("") || `<div class="pending-box">${state.kbIndexLoaded ? "没有匹配的研究层算法。" : "正在载入 KB 算法记录…"}</div>`}
        </div>
        <div class="entry-detail">
          <div class="panel"><div class="eyebrow">Research Layer</div><h2>${mode === "records" ? "原典研究记录" : "研究层算法"}</h2>
            <p class="small muted">${mode === "records" ? "来自 Claude KB 的篇章记录；原文、claims、歧义与关联算法在右侧详情中查看。未研究的篇章不会生成解读。" : "来自 Claude KB 的算法记录；原典依据、形式化等级、步骤、例外、冲突与测试在右侧详情中查看。"}</p>
            <div class="kv-grid" style="margin-top:12px">
              <div><span>条目</span><strong>${mode === "records" ? records.length : kbAlgs.length}</strong></div>
              <div><span>状态口径</span><strong class="small">已算法化 / 部分算法化 / 已研究 / 争议 / 未研究</strong></div>
              <div><span>证据来源</span><strong class="small">Claude KB · 只读接入</strong></div>
            </div>
          </div>
        </div>
      </div>`}
  `;
  const search = $("#kb-search");
  if (search) search.addEventListener("input", (e) => { state.kbQuery = e.target.value; renderKnowledge(); $("#kb-search")?.focus(); });
  $$("[data-kb-mode]").forEach((b) => b.addEventListener("click", () => { state.graphMode = b.dataset.kbMode; renderKnowledge(); }));
  $$("[data-kb-view]").forEach((b) => b.addEventListener("click", () => { state.kbMode = b.dataset.kbView; renderKnowledge(); }));
}

function sectionBlock(label, body, pending = false) {
  return `<div class="section-block"><div class="section-label">${esc(label)}</div>
    ${pending ? `<div class="pending-box small"><strong>研究层待接入。</strong> ${esc(body || "")}</div>` : `<div class="section-body">${body}</div>`}</div>`;
}

function renderEntryDetail(e) {
  const cat = DATA.kb.meta.categories.find((c) => c.id === e.category);
  const rel = (e.relations || []).map((id) => entryById(id)).filter(Boolean);
  const refChapters = [...new Set((e.source_refs || []).map((r) => r.chapter))];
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
        ${e.source_refs?.length ? `<div class="small muted" style="margin-bottom:6px">跨 ${refChapters.length} 篇：${refChapters.map(esc).join(" / ")}</div><div class="stack">${e.source_refs.map((r) => `<button class="source-ref" data-read-anchor="${esc(r.chapter)}:${esc(r.paragraph)}">${esc(r.title)} · ${esc(r.paragraph)}</button>`).join("")}</div>` : "<span class='muted'>原文索引待补。</span>"}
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
/* ---------- chart / 我的八字 · 原典呈现 ---------- */
const PRESENT_STATUS = {
  triggered: "触发", indeterminate: "欠定", not_triggered: "未触发",
  not_applicable: "不适用", blocked: "挂起", skipped: "缺输入", conflict: "原文冲突",
};

function presentInput() {
  return state.presentInput;
}

function yearGanzhi(year) {
  const GAN = "甲乙丙丁戊己庚辛壬癸", ZHI = "子丑寅卯辰巳午未申酉戌亥";
  const idx = ((Number(year) - 4) % 60 + 60) % 60;
  return GAN[idx % 10] + ZHI[idx % 12];
}

function buildPresentPayload() {
  const inp = presentInput();
  const year = Number(inp.year) || 2026;
  if (inp.mode === "pillars") {
    const payload = {
      mode: "pillars",
      pillars: inp.pillars.map((x) => String(x || "").trim()),
      gender: inp.sex === "female" ? "F" : "M",
      liunian_ganzhi: yearGanzhi(year),
    };
    if (inp.dayun_gz) payload.dayun_ganzhi = inp.dayun_gz.trim();
    return payload;
  }
  const payload = { mode: "birth", date: inp.date, time: inp.time, sex: inp.sex, liunian_year: year };
  if (state.presentDayunIndex !== null) payload.dayun_index = state.presentDayunIndex;
  return payload;
}

function readAnchorFor(pid) {
  const loc = state.kbMap?.passages?.[pid];
  if (loc) return `${loc.chapter}:${loc.paragraph}`;
  const m = /^(YH-\d{3})-P\d{3}$/.exec(pid || "");
  if (m) return `${m[1]}:${pid}`;
  return null;
}

async function runPresent(payload) {
  state.presentLoading = true;
  state.presentError = null;
  if (state.route === "chart") renderChart();
  try {
    const res = await fetch("/api/present", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || `API ${res.status}`);
    state.present = data;
    state.presentLayer = "all";
  } catch (err) {
    state.presentError = "原典呈现失败：" + (err.message || err);
  } finally {
    state.presentLoading = false;
    if (state.route === "chart") renderChart();
  }
}

function renderWuxingBars(wx) {
  if (!wx?.raw_counts) return "";
  const raw = wx.raw_counts, weighted = wx.weighted_counts || {};
  const max = Math.max(1, ...Object.values(raw), ...Object.values(weighted));
  return `<div class="section-label">五行分布（计数 / 加权）</div><div class="stack small">${Object.keys(raw).map((k) =>
    `<div class="bar-row"><span class="bar-label">${esc(k)}</span><div class="bar"><span style="width:${(raw[k] / max) * 100}%"></span></div><span class="bar-num">${raw[k]}<span class="faint"> / ${weighted[k] ?? "—"}</span></span></div>`).join("")}</div>`;
}

function renderPresentFinding(f, learn) {
  const st = f.status || "skipped";
  const anchor = readAnchorFor(f.passage_id);
  const checks = f.checks || [];
  const showChecks = checks.length && (learn || st === "triggered" || st === "indeterminate");
  const verdict = f.verdict && f.verdict !== "—"
    ? `<span class="chip ${String(f.verdict).includes("凶") ? "gold" : (String(f.verdict).includes("吉") || f.verdict === "旺") ? "jade" : "plain"}">${esc(f.verdict)}</span>` : "";
  return `<article class="finding f-${esc(st)}">
    <div class="finding-head">
      <span class="rs rs-${esc(st)}">${esc(PRESENT_STATUS[st] || st)}</span>
      <h4>${esc(f.title || f.id)}</h4>
      ${verdict}
      <span class="finding-source">${esc(f.source || "")}</span>
      ${f.rule_id && f.rule_id !== f.id ? `<span class="mono faint small">${esc(f.rule_id)}</span>` : ""}
    </div>
    <p class="finding-stmt">${esc(f.statement || "")}</p>
    ${f.quote ? `<blockquote class="cite finding-quote">
        <p>${esc(f.quote)}</p>
        <div class="row wrap small" style="gap:6px;margin-top:4px">
          ${f.passage_id ? (state.kbMap?.passages?.[f.passage_id] ? `<button class="ref" data-passage="${esc(f.passage_id)}">${esc(f.passage_id)}</button>` : `<span class="mono faint">${esc(f.passage_id)}</span>`) : ""}
          ${anchor ? `<button class="ref" data-read-anchor="${esc(anchor)}">原典 · ${esc(f.chapter_title || f.chapter_id || "")}</button>` : ""}
          <span class="faint">${esc(f.level || "")}</span>
        </div>
      </blockquote>` : `<div class="small faint">${esc(f.level || "")}${f.chapter_title ? " · " + esc(f.chapter_title) : ""}</div>`}
    ${showChecks ? `<div class="finding-checks small">${checks.map((c) =>
      `<div class="check-row"><span class="muted">${esc(c.desc || "检查")}</span><span>${esc(c.result || "")}</span></div>`).join("")}</div>` : ""}
    ${learn ? `<p class="learn-tip small">研习：先读原文，再逐项核对判定依据；条件不满足时按「未触发 / 不适用 / 欠定」原样呈现，不强行解释为吉凶。</p>` : ""}
  </article>`;
}

function renderPresentLayer(layer, findings, learn) {
  const active = findings.filter((f) => learn || ["triggered", "indeterminate", "blocked", "conflict"].includes(f.status));
  const quiet = findings.filter((f) => !active.includes(f));
  const counts = { triggered: 0, indeterminate: 0, not_triggered: 0, not_applicable: 0, blocked: 0, skipped: 0, conflict: 0 };
  findings.forEach((f) => { counts[f.status] = (counts[f.status] || 0) + 1; });
  const quietN = counts.not_triggered + counts.not_applicable + counts.blocked + counts.skipped;
  const summary = [counts.triggered ? `触发 ${counts.triggered}` : "", counts.indeterminate ? `欠定 ${counts.indeterminate}` : "", quietN ? `未触发/不适用 ${quietN}` : ""].filter(Boolean).join(" · ");
  return `<section class="present-layer" id="layer-${esc(layer.id)}">
    <div class="layer-head">
      <div>
        <div class="row" style="gap:8px;align-items:baseline">
          <h3 class="serif">${esc(layer.name)}</h3>
          <span class="chip ${layer.state.includes("实验") ? "gold" : layer.state === "已算法化" ? "jade" : "plain"}">${esc(layer.state)}</span>
        </div>
        <p class="small muted" style="margin:4px 0 0">${esc(layer.note || "")}</p>
      </div>
      <span class="small muted layer-count">${summary || "无输出"}</span>
    </div>
    <div class="findings">${active.map((f) => renderPresentFinding(f, learn)).join("") || `<p class="small muted">该层当前无触发条文。</p>`}</div>
    ${quiet.length ? `<details class="fold quiet-findings" ${learn ? "open" : ""}><summary>已检查未触发 / 不适用 · ${quiet.length} 条</summary>
      <div class="findings" style="margin-top:8px">${quiet.map((f) => renderPresentFinding(f, learn)).join("")}</div>
    </details>` : ""}
  </section>`;
}

function renderPresentCoverage(pres) {
  const cov = pres.coverage;
  const b = cov.book, c = cov.chart;
  const xm = b.xiji_map || {};
  const seg = (n) => Math.round(1000 * n / Math.max(1, b.paragraphs)) / 10;
  return `<section class="panel present-coverage" style="margin-top:18px">
    <div class="panel-head"><div class="panel-title">本书涵盖信息</div><span class="panel-note">原典 47 篇 ${b.paragraphs} 段 · 已逐段审计</span></div>
    <div class="cov-stats">
      <div class="cov-stat"><div class="n">${c.triggered}</div><div class="l">本盘触发条文</div></div>
      <div class="cov-stat"><div class="n">${c.chapters_touched}</div><div class="l">涉及原典篇章</div></div>
      <div class="cov-stat"><div class="n">${c.passages_quoted}</div><div class="l">引用段落</div></div>
      <div class="cov-stat"><div class="n">${c.layers_with_findings}<span class="faint" style="font-size:14px">/${pres.layers.length}</span></div><div class="l">覆盖层</div></div>
      <div class="cov-stat"><div class="n">${b.modeled_paragraphs}<span class="faint" style="font-size:14px">/${b.paragraphs}</span></div><div class="l">全书已建模段落（${b.modeled_ratio}%）</div></div>
    </div>
    <div class="section-label" style="margin-top:14px">全书段落覆盖</div>
    <div class="cov-bar" role="img" aria-label="全书段落覆盖">
      <span class="seg seg-modeled" style="width:${seg(b.modeled_paragraphs)}%"></span>
      <span class="seg seg-builtin" style="width:${seg(b.builtin_paragraphs)}%"></span>
      <span class="seg seg-pending" style="width:${seg(b.pending_paragraphs)}%"></span>
    </div>
    <div class="cov-legend small">
      <span><i class="dot seg-modeled"></i>已建模锚点 ${b.modeled_paragraphs} 段（${b.modeled_ratio}%）</span>
      <span><i class="dot seg-builtin"></i>定义·藏干·排盘内置 ${b.builtin_paragraphs} 段（${seg(b.builtin_paragraphs)}%）</span>
      <span><i class="dot seg-pending"></i>待建模 ${b.pending_paragraphs} 段（${seg(b.pending_paragraphs)}%）</span>
    </div>
    <div class="present-cov-grid">
      <div>
        <div class="section-label">本盘各层覆盖</div>
        <div class="stack small">${cov.layers.map((l) => {
          const pct = l.total ? Math.round(100 * l.triggered / l.total) : 0;
          return `<div class="layer-cov"><div class="spread"><span>${esc(l.name)}</span><span class="faint">触发 ${l.triggered} · 欠定 ${l.indeterminate} · 其他 ${l.not_triggered + l.not_applicable}</span></div>
            <div class="bar"><span style="width:${pct}%"></span></div></div>`;
        }).join("")}</div>
      </div>
      <div>
        <div class="section-label">待建模体裁（按段数）</div>
        <div class="stack small">${(b.top_pending || []).slice(0, 6).map((x) =>
          `<div class="spread"><span>${esc(x.bucket)}</span><span class="faint">${x.paragraphs} 段</span></div>`).join("")}</div>
        ${xm.总数 ? `<div class="section-label" style="margin-top:12px">喜忌篇 ${xm.总数} 句候选映射</div>
        <div class="row wrap small" style="gap:6px">${Object.entries(xm.覆盖状态统计 || {}).map(([k, v]) =>
          `<span class="chip ${k === "已覆盖" ? "jade" : k === "R28 新规则" ? "blue" : k === "待建模" || k === "非断语" ? "plain" : "gold"}">${esc(k)} ${v}</span>`).join("")}</div>
        <button class="text-btn small" style="margin-top:8px" data-nav="study">进入研习 · 逐句查看 →</button>` : ""}
      </div>
    </div>
    ${(cov.chapters_touched || []).length ? `<div class="section-label" style="margin-top:14px">此盘触及的原典篇章</div>
      <div class="row wrap small" style="gap:6px">${cov.chapters_touched.map((ch) => {
        const pid = ch.passages?.[0] || "";
        if (state.kbMap?.passages?.[pid]) return `<button class="chip clickable" data-passage="${esc(pid)}" title="${esc(ch.id)}">${esc(ch.title || ch.id)} · ${ch.findings}</button>`;
        const anchor = readAnchorFor(pid);
        return anchor ? `<button class="chip clickable" data-read-anchor="${esc(anchor)}" title="${esc(ch.id)}">${esc(ch.title || ch.id)} · ${ch.findings}</button>` : `<span class="chip plain">${esc(ch.title || ch.id)} · ${ch.findings}</span>`;
      }).join("")}</div>` : ""}
    <p class="small muted" style="margin-top:10px">${esc(b.note)} ${esc(cov.unmodeled_note)}</p>
  </section>`;
}

function renderPresent() {
  const out = state.present;
  const pres = out.presentation, rep = out.report;
  const learn = state.learnMode;
  const findings = pres.findings || [];
  const filter = state.presentLayer || "all";
  const shownLayers = pres.layers.filter((l) => filter === "all" || l.id === filter);
  const steps = rep?.dayun?.steps || [];
  const curIdx = steps.findIndex((s) => s.ganzhi === pres.dayun_gz);
  const luckFindings = findings.filter((f) => f.layer === "luck" && f.source === "实验层 R17");
  const hasXiong = luckFindings.some((f) => f.verdict === "凶候选");
  const hasJi = luckFindings.some((f) => f.verdict === "吉候选");
  const luckDir = hasXiong && hasJi ? "吉凶并见" : hasXiong ? "凶候选" : hasJi ? "吉候选" : "中性";
  const inp = presentInput();
  return `
  <section class="panel present-hero">
    <div class="spread wrap" style="gap:12px;align-items:flex-start">
      <div>
        <div class="eyebrow">My Chart · Original Presentation</div>
        <h2 class="serif" style="font-size:22px;margin:0 0 4px">${pres.pillars.map(esc).join(" ")} <span class="faint" style="font-size:14px;font-family:var(--sans)">· ${pres.gender === "F" ? "女命" : "男命"}</span></h2>
        <div class="small muted">${inp.mode === "pillars" ? "四柱输入" : `${esc(inp.date)} ${esc(inp.time)}`} · 大运 ${esc(pres.dayun_gz || "—")} · 流年 ${esc(pres.year_gz || "—")}</div>
      </div>
      <div class="row wrap" style="gap:8px">
        <button class="btn small ${learn ? "primary" : ""}" data-learn-toggle>${learn ? "研习模式 · 开" : "研习模式"}</button>
        <button class="btn small" data-present-to-report>完整推演报告 →</button>
      </div>
    </div>
    <div style="margin-top:14px">${renderReportPillars(rep.chart || {})}</div>
    <div class="present-hero-grid">
      <div>${renderWuxingBars(rep.chart?.wuxing)}</div>
      <div>
        <div class="section-label">大运（点击切换岁运呈现）</div>
        <div class="dayun-strip">${steps.map((s, i) => `<button class="dayun-step ${i === curIdx ? "current" : ""}" data-present-dayun="${i}">
          <div class="gz">${esc(s.ganzhi)}</div><div class="age">${Number(s.start_age).toFixed(0)}–${Number(s.end_age).toFixed(0)} 岁</div></button>`).join("") || `<span class="small muted">四柱模式未排大运，可在左侧填写大运干支。</span>`}</div>
      </div>
      <div>
        <div class="section-label">岁运方向（实验层 R17）</div>
        <div class="row wrap" style="gap:6px">
          <span class="chip ${luckDir.includes("凶") ? "gold" : luckDir.includes("吉") ? "jade" : "plain"}">${esc(luckDir)}</span>
          <span class="small muted">大运 ${esc(pres.dayun_gz || "—")} · 流年 ${esc(pres.year_gz || "—")}</span>
        </div>
        <p class="small muted" style="margin-top:6px">方向为实验推演器候选，不替代严格引擎；切换大运或上方流年可重算。</p>
      </div>
    </div>
  </section>
  <div class="row wrap present-toolbar" style="margin-top:16px">
    <button class="chip clickable ${filter === "all" ? "active" : ""}" data-present-layer="all">全部层</button>
    ${pres.layers.map((l) => {
      const n = findings.filter((f) => f.layer === l.id && f.status === "triggered").length;
      return `<button class="chip clickable ${filter === l.id ? "active" : ""}" data-present-layer="${esc(l.id)}">${esc(l.name)}${n ? ` · ${n}` : ""}</button>`;
    }).join("")}
    <span class="small muted" style="margin-left:auto">${learn ? "研习模式：展开全部检查项" : "默认展示触发 / 欠定条文，其余折叠"}</span>
  </div>
  <div class="present-layers" style="margin-top:12px">
    ${shownLayers.map((l) => renderPresentLayer(l, findings.filter((f) => f.layer === l.id), learn)).join("")}
  </div>
  ${renderPresentCoverage(pres)}
  `;
}

function renderChart() {
  const inp = presentInput();
  if (!state.present && !state.presentRequested && !state.presentError) {
    state.presentRequested = true;
    runPresent(buildPresentPayload());
    return;
  }
  if (!state.kbMapLoaded) ensureKbMap().then(() => { if (state.route === "chart") renderChart(); });
  if (!state.studyMetaLoaded) ensureStudyMeta().then(() => { if (state.route === "chart") renderChart(); });
  const yearOptions = Array.from({ length: 21 }, (_, i) => 2020 + i);
  $("#main").innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">My Chart · Original Presentation</div><h1>我的八字 · 原典呈现</h1>
        <p class="lede">输入出生信息或四柱，看《渊海子平》已算法化的条文如何呈现此盘：严格引擎与实验层分列，逐条回链原典；未建模处只计覆盖、不生成吉凶。</p></div>
      <div class="row">${state.stats?.engine?.available ? `<span class="chip jade">研究引擎已接入</span>` : ""}<button class="btn small ghost" data-nav="study">研习 →</button></div>
    </div>
    <div class="chart-layout">
      <aside class="form-panel">
        <div class="panel">
          <div class="panel-head"><div class="panel-title">排盘输入</div><span class="panel-note">${inp.mode === "pillars" ? "四柱模式" : "出生时间"}</span></div>
          <div class="segmented" role="group" aria-label="输入方式" style="margin-bottom:12px">
            <button class="${inp.mode === "birth" ? "active" : ""}" data-present-mode="birth">出生时间</button>
            <button class="${inp.mode === "pillars" ? "active" : ""}" data-present-mode="pillars">四柱</button>
          </div>
          <form id="present-form" class="form-grid">
            ${inp.mode === "birth" ? `
              <div class="field"><label for="present-date">日期</label><input id="present-date" name="date" type="date" value="${esc(inp.date)}" required /></div>
              <div class="field"><label for="present-time">时刻</label><input id="present-time" name="time" type="time" value="${esc(inp.time)}" required /></div>
              <div class="field"><label for="present-sex">性别</label><select id="present-sex" name="sex"><option value="male" ${inp.sex === "male" ? "selected" : ""}>男</option><option value="female" ${inp.sex === "female" ? "selected" : ""}>女</option></select></div>
            ` : `
              <div class="field"><label>四柱（年 月 日 时）</label>
                <div class="pillar-inputs">${["年", "月", "日", "时"].map((lbl, i) => `<input name="pillar${i}" maxlength="2" placeholder="${lbl}" value="${esc(inp.pillars[i] || "")}" aria-label="${lbl}柱" />`).join("")}</div>
              </div>
              <div class="field"><label for="present-sex">性别</label><select id="present-sex" name="sex"><option value="male" ${inp.sex === "male" ? "selected" : ""}>男</option><option value="female" ${inp.sex === "female" ? "selected" : ""}>女</option></select></div>
              <div class="field"><label for="present-dayun">大运干支（可选）</label><input id="present-dayun" name="dayun_gz" maxlength="2" placeholder="如 壬午" value="${esc(inp.dayun_gz || "")}" /></div>
            `}
            <div class="field"><label for="present-year">流年</label><select id="present-year" name="year">${yearOptions.map((y) => `<option value="${y}" ${Number(inp.year) === y ? "selected" : ""}>${y} ${yearGanzhi(y)}</option>`).join("")}</select></div>
            <button class="btn primary" type="submit" ${state.presentLoading ? "disabled" : ""}>${state.presentLoading ? "呈现中…" : "原典呈现"}</button>
            <button class="btn ghost" type="button" id="present-demo">载入样例</button>
          </form>
          <p class="small muted" style="margin-top:10px">呈现范围：严格引擎规则 + R25 神煞格 / R15 旺衰 / R28 喜忌篇 / R29 十神论 / R30 格论层 / R31 专题语义层 / R32 六亲层 / R33 科甲歌层 / R34 杂论口诀层 / R35 群兴论层 / R36 爱憎赋层 / R37 妖祥赋层 / R38 玄机赋层 / R39 挈要捷驰玄妙诀层 / R40 珞琭子消息赋层 / R41 人鑑论层 / R42 论命细法层 / R17 岁运实验层。实验层结果不冒充严格引擎结论。</p>
        </div>
        <div class="panel" style="margin-top:14px">
          <div class="panel-head"><div class="panel-title">覆盖说明</div><span class="panel-note">如实标注</span></div>
          <div class="stack small muted">
            <div class="spread"><span>原典底本</span><span>47 篇 · 2436 段</span></div>
            <div class="spread"><span>逐段审计处置</span><span>100%</span></div>
            <div class="spread"><span>已建模断语锚点</span><span>${state.studyMeta?.book?.modeled_paragraphs ?? "—"} 段</span></div>
            <div class="spread"><span>喜忌篇候选映射</span><span>99 句</span></div>
            <div class="spread"><span>专题语义层映射</span><span>139 段</span></div>
            <div class="spread"><span>六亲层映射</span><span>73 段</span></div>
            <div class="spread"><span>科甲歌层映射</span><span>113 段</span></div>
            <div class="spread"><span>杂论口诀层映射</span><span>85 段</span></div>
            <div class="spread"><span>群兴论层映射</span><span>85 段</span></div>
            <div class="spread"><span>爱憎赋层映射</span><span>102 段</span></div>
            <div class="spread"><span>妖祥赋层映射</span><span>96 段</span></div>
            <div class="spread"><span>玄机赋层映射</span><span>85 段</span></div>
            <div class="spread"><span>挈要捷驰玄妙诀层映射</span><span>81 段</span></div>
            <div class="spread"><span>珞琭子消息赋层映射</span><span>72 段</span></div>
            <div class="spread"><span>人鑑论层映射</span><span>58 段</span></div>
            <div class="spread"><span>论命细法层映射</span><span>59 段</span></div>
            <div class="spread"><span>未建模层</span><span>只计覆盖</span></div>
          </div>
          <button class="text-btn small" style="margin-top:10px" data-nav="study">查看逐句映射与规则清单 →</button>
        </div>
      </aside>
      <section class="chart-result">
        ${state.presentError ? `<div class="pending-box" style="margin-bottom:14px">${esc(state.presentError)}</div>` : ""}
        ${state.presentLoading && !state.present ? `<div class="pending-box">正在生成原典呈现…</div>` : ""}
        ${state.present ? renderPresent() : (!state.presentLoading ? `<div class="pending-box">输入出生信息或四柱后生成原典呈现。</div>` : "")}
      </section>
    </div>`;
  const form = $("#present-form");
  if (form) form.addEventListener("submit", (ev) => {
    ev.preventDefault();
    const fd = new FormData(form);
    if (inp.mode === "pillars") {
      const pillars = [0, 1, 2, 3].map((i) => String(fd.get("pillar" + i) || "").trim());
      if (!pillars.every((p) => /^[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]$/.test(p))) { toast("请按「干+支」输入四柱，如 庚午"); return; }
      state.presentInput = { ...inp, pillars, sex: fd.get("sex"), dayun_gz: String(fd.get("dayun_gz") || "").trim(), year: Number(fd.get("year")) || 2026 };
      state.presentDayunIndex = null;
    } else {
      state.presentInput = { ...inp, date: fd.get("date"), time: fd.get("time"), sex: fd.get("sex"), year: Number(fd.get("year")) || 2026 };
    }
    runPresent(buildPresentPayload());
  });
  $$("[data-present-mode]").forEach((b) => b.addEventListener("click", () => {
    state.presentInput = { ...inp, mode: b.dataset.presentMode };
    renderChart();
  }));
  $("#present-year")?.addEventListener("change", (ev) => {
    state.presentInput = { ...inp, year: Number(ev.target.value) || 2026 };
    runPresent(buildPresentPayload());
  });
  $("#present-demo")?.addEventListener("click", () => {
    state.presentInput = { ...inp, mode: "birth", date: "1990-05-20", time: "12:00", sex: "male", year: 2026 };
    state.presentDayunIndex = null;
    runPresent(buildPresentPayload());
  });
}

/* ---------- study / 研习 ---------- */
async function ensureStudyMeta() {
  if (state.studyMetaLoaded) return;
  state.studyMetaLoaded = true;
  try { state.studyMeta = await loadJSON("/api/study/meta"); }
  catch { state.studyMeta = { available: false }; }
}

function renderStudy() {
  if (!state.studyMetaLoaded) {
    ensureStudyMeta().then(() => { if (state.route === "study") renderStudy(); });
  }
  if (!state.kbMapLoaded) ensureKbMap().then(() => { if (state.route === "study") renderStudy(); });
  const meta = state.studyMeta;
  const book = meta?.book || {};
  const xm = meta?.xiji?.map || {};
  const rows = xm["逐条"] || [];
  const filter = state.studyFilter || "all";
  const filters = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R28 新规则", "待建模", "非断语"];
  const shown = filter === "all" ? rows : rows.filter((r) => r["覆盖状态"] === filter);
  const sm = meta?.shishen?.map || {};
  const rows2 = sm["逐条"] || [];
  const filter2 = state.studyFilter2 || "all";
  const filters2 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R29 新规则", "待建模", "非断语"];
  const shown2 = filter2 === "all" ? rows2 : rows2.filter((r) => r["覆盖状态"] === filter2);
  const gm = meta?.geju?.map || {};
  const rows3 = gm["逐条"] || [];
  const filter3 = state.studyFilter3 || "all";
  const filters3 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R30 新规则", "待建模", "非断语"];
  const shown3 = filter3 === "all" ? rows3 : rows3.filter((r) => r["覆盖状态"] === filter3);
  const nm = meta?.nvming?.map || {};
  const rows4 = nm["逐条"] || [];
  const filter4 = state.studyFilter4 || "all";
  const filters4 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R31 新规则", "待建模", "非断语"];
  const shown4 = filter4 === "all" ? rows4 : rows4.filter((r) => r["覆盖状态"] === filter4);
  const lm = meta?.liuqin?.map || {};
  const rows5 = lm["逐条"] || [];
  const filter5 = state.studyFilter5 || "all";
  const filters5 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R32 新规则", "待建模", "非断语"];
  const shown5 = filter5 === "all" ? rows5 : rows5.filter((r) => r["覆盖状态"] === filter5);
  const km = meta?.kejia?.map || {};
  const rows6 = km["逐条"] || [];
  const filter6 = state.studyFilter6 || "all";
  const filters6 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R33 新规则", "待建模", "非断语"];
  const shown6 = filter6 === "all" ? rows6 : rows6.filter((r) => r["覆盖状态"] === filter6);
  const zm = meta?.zalun?.map || {};
  const rows7 = zm["逐条"] || [];
  const filter7 = state.studyFilter7 || "all";
  const filters7 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R34 新规则", "待建模", "非断语"];
  const shown7 = filter7 === "all" ? rows7 : rows7.filter((r) => r["覆盖状态"] === filter7);
  const qm = meta?.qunxing?.map || {};
  const rows8 = qm["逐条"] || [];
  const filter8 = state.studyFilter8 || "all";
  const filters8 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R35 新规则", "待建模", "非断语"];
  const shown8 = filter8 === "all" ? rows8 : rows8.filter((r) => r["覆盖状态"] === filter8);
  const am = meta?.aizeng?.map || {};
  const rows9 = am["逐条"] || [];
  const filter9 = state.studyFilter9 || "all";
  const filters9 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R36 新规则", "待建模", "非断语"];
  const shown9 = filter9 === "all" ? rows9 : rows9.filter((r) => r["覆盖状态"] === filter9);
  const ym = meta?.yaoxiang?.map || {};
  const rows10 = ym["逐条"] || [];
  const filter10 = state.studyFilter10 || "all";
  const filters10 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R37 新规则", "待建模", "非断语"];
  const shown10 = filter10 === "all" ? rows10 : rows10.filter((r) => r["覆盖状态"] === filter10);
  const xjm = meta?.xuanji?.map || {};
  const rows11 = xjm["逐条"] || [];
  const filter11 = state.studyFilter11 || "all";
  const filters11 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R38 新规则", "待建模", "非断语"];
  const shown11 = filter11 === "all" ? rows11 : rows11.filter((r) => r["覆盖状态"] === filter11);
  const qym = meta?.qieyao?.map || {};
  const rows12 = qym["逐条"] || [];
  const filter12 = state.studyFilter12 || "all";
  const filters12 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R39 新规则", "待建模", "非断语"];
  const shown12 = filter12 === "all" ? rows12 : rows12.filter((r) => r["覆盖状态"] === filter12);
  const llm = meta?.luolu?.map || {};
  const rows13 = llm["逐条"] || [];
  const filter13 = state.studyFilter13 || "all";
  const filters13 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R40 新规则", "待建模", "非断语"];
  const shown13 = filter13 === "all" ? rows13 : rows13.filter((r) => r["覆盖状态"] === filter13);
  const rjm = meta?.renjian?.map || {};
  const rows14 = rjm["逐条"] || [];
  const filter14 = state.studyFilter14 || "all";
  const filters14 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R41 新规则", "待建模", "非断语"];
  const shown14 = filter14 === "all" ? rows14 : rows14.filter((r) => r["覆盖状态"] === filter14);
  const xmm = meta?.ximing?.map || {};
  const rows15 = xmm["逐条"] || [];
  const filter15 = state.studyFilter15 || "all";
  const filters15 = ["all", "已覆盖", "实验覆盖", "部分覆盖", "R42 新规则", "待建模", "非断语"];
  const shown15 = filter15 === "all" ? rows15 : rows15.filter((r) => r["覆盖状态"] === filter15);
  const statusClass = (s) => s === "已覆盖" ? "jade" : (s === "R28 新规则" || s === "R29 新规则" || s === "R30 新规则" || s === "R31 新规则" || s === "R32 新规则" || s === "R33 新规则" || s === "R34 新规则" || s === "R35 新规则" || s === "R36 新规则" || s === "R37 新规则" || s === "R38 新规则" || s === "R39 新规则" || s === "R40 新规则" || s === "R41 新规则" || s === "R42 新规则") ? "blue" : s === "实验覆盖" ? "gold" : "plain";
  $("#main").innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">Study · 研习</div><h1>研习 · 从原典到命盘</h1>
        <p class="lede">给子平爱好者的一条学习路径：先读原典，再用自己的八字逐层核对；每一句断语标明它目前被算法化到什么程度。</p></div>
      <div class="row"><button class="btn small primary" data-nav="chart">输入我的八字</button><button class="btn small ghost" data-nav="read">回到原典</button></div>
    </div>
    <div class="grid-3">
      <div class="panel"><div class="eyebrow">01 · 读原典</div><h3>按篇研读</h3><p class="small muted">47 篇 2436 段固定底本；点击任意段落编号可查看研究层记录、引证与异文。右上角「字体」可切换古籍刻本字形（Qiji），更适合慢读原文。</p><button class="btn small ghost" data-nav="read">进入典籍研读</button></div>
      <div class="panel"><div class="eyebrow">02 · 看命盘</div><h3>输入八字</h3><p class="small muted">用「我的八字」输入出生时间或四柱，查看已算法化条文如何呈现此盘，以及本书覆盖了多少信息。</p><button class="btn small ghost" data-nav="chart">打开我的八字</button></div>
      <div class="panel"><div class="eyebrow">03 · 逐层核对</div><h3>原文 ↔ 谓词</h3><p class="small muted">下方列出二十一层研习地图、严格引擎规则清单，以及喜忌篇 99 句、十神论 136 段、格论层 61 段、专题语义层 139 段、六亲层 73 段、科甲歌 113 段、杂论口诀 85 段、群兴论 85 段、爱憎赋 102 段、妖祥赋 96 段、玄机赋 85 段、挈要捷驰玄妙诀 81 段、珞琭子消息赋 72 段、人鑑论 58 段、论命细法 59 段的逐条分类与覆盖状态。</p><div class="row wrap" style="gap:6px"><button class="text-btn small" data-scroll-to="study-xiji">喜忌篇 ↓</button><button class="text-btn small" data-scroll-to="study-shishen">十神论 ↓</button><button class="text-btn small" data-scroll-to="study-geju">格论层 ↓</button><button class="text-btn small" data-scroll-to="study-nvming">专题语义层 ↓</button><button class="text-btn small" data-scroll-to="study-liuqin">六亲层 ↓</button><button class="text-btn small" data-scroll-to="study-kejia">科甲歌 ↓</button><button class="text-btn small" data-scroll-to="study-zalun">杂论口诀 ↓</button><button class="text-btn small" data-scroll-to="study-qunxing">群兴论 ↓</button><button class="text-btn small" data-scroll-to="study-aizeng">爱憎赋 ↓</button><button class="text-btn small" data-scroll-to="study-yaoxiang">妖祥赋 ↓</button><button class="text-btn small" data-scroll-to="study-xuanji">玄机赋 ↓</button><button class="text-btn small" data-scroll-to="study-qieyao">挈要诀 ↓</button><button class="text-btn small" data-scroll-to="study-luolu">珞琭子赋 ↓</button><button class="text-btn small" data-scroll-to="study-renjian">人鑑论 ↓</button><button class="text-btn small" data-scroll-to="study-ximing">论命细法 ↓</button></div></div>
    </div>
    <section class="panel" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">二十一层研习地图</div><span class="panel-note">严格引擎与实验层分列</span></div>
      <div class="study-layers">${(book.layers || []).map((l, i) => `<div class="study-layer">
        <div class="row" style="gap:8px;align-items:baseline"><span class="mono faint small">0${i + 1}</span><strong class="serif">${esc(l.name)}</strong><span class="chip ${l.state.includes("实验") ? "gold" : l.state === "已算法化" ? "jade" : "plain"}">${esc(l.state)}</span></div>
        <p class="small muted" style="margin:6px 0 0">${esc(l.note)}</p></div>`).join("")}</div>
    </section>
    <section class="panel" id="study-xiji" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">喜忌篇 99 句 · 逐条映射</div><span class="panel-note">${esc(xm["总数"] || 0)} 条 · 分类与覆盖状态为研究者读法</span></div>
      ${xm["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(xm["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(xm["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters.map((f) => `<button class="chip clickable ${filter === f ? "active" : ""}" data-study-filter="${esc(f)}">${f === "all" ? `全部 ${rows.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原句（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原句"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(xm["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-shishen" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">十神论 136 段 · 逐条映射</div><span class="panel-note">${esc(sm["总数"] || 0)} 条 · 伤官说 / 论食神 / 正官论 / 论七杀</span></div>
      ${sm["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(sm["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(sm["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters2.map((f) => `<button class="chip clickable ${filter2 === f ? "active" : ""}" data-study-filter2="${esc(f)}">${f === "all" ? `全部 ${rows2.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown2.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(sm["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-geju" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">格论层 61 段 · 逐条映射</div><span class="panel-note">${esc(gm["总数"] || 0)} 条 · 身弱论 / 弃命从杀论 / 神趣八法 / 格局生死引用</span></div>
      ${gm["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(gm["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(gm["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters3.map((f) => `<button class="chip clickable ${filter3 === f ? "active" : ""}" data-study-filter3="${esc(f)}">${f === "all" ? `全部 ${rows3.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown3.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(gm["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-nvming" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">专题语义层 139 段 · 逐条映射</div><span class="panel-note">${esc(nm["总数"] || 0)} 条 · 女命 / 小儿 / 关煞</span></div>
      ${nm["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(nm["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(nm["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters4.map((f) => `<button class="chip clickable ${filter4 === f ? "active" : ""}" data-study-filter4="${esc(f)}">${f === "all" ? `全部 ${rows4.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown4.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(nm["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-liuqin" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">六亲层 73 段 · 逐条映射</div><span class="panel-note">${esc(lm["总数"] || 0)} 条 · 六亲总篇 论父 / 母 / 兄弟 / 妻妾 / 子息 / 小儿</span></div>
      ${lm["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(lm["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(lm["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters5.map((f) => `<button class="chip clickable ${filter5 === f ? "active" : ""}" data-study-filter5="${esc(f)}">${f === "all" ? `全部 ${rows5.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown5.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(lm["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-kejia" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">科甲歌层 113 段 · 逐条映射</div><span class="panel-note">${esc(km["总数"] || 0)} 条 · 子平百章论科甲歌 / 四言独步</span></div>
      ${km["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(km["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(km["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters6.map((f) => `<button class="chip clickable ${filter6 === f ? "active" : ""}" data-study-filter6="${esc(f)}">${f === "all" ? `全部 ${rows6.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown6.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(km["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-zalun" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">杂论口诀层 85 段 · 逐条映射</div><span class="panel-note">${esc(zm["总数"] || 0)} 条 · 论说层 伤官 / 财官 / 刑冲合</span></div>
      ${zm["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(zm["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(zm["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters7.map((f) => `<button class="chip clickable ${filter7 === f ? "active" : ""}" data-study-filter7="${esc(f)}">${f === "all" ? `全部 ${rows7.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown7.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(zm["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-qunxing" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">群兴论层 85 段 · 逐条映射</div><span class="panel-note">${esc(qm["总数"] || 0)} 条 · 群兴论 / 宝法第一第二 / 寸金搜髓论</span></div>
      ${qm["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(qm["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(qm["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters8.map((f) => `<button class="chip clickable ${filter8 === f ? "active" : ""}" data-study-filter8="${esc(f)}">${f === "all" ? `全部 ${rows8.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown8.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(qm["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-aizeng" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">爱憎赋层 102 段 · 逐条映射</div><span class="panel-note">${esc(am["总数"] || 0)} 条 · 赋歌层 富贫贵贱 / 性情 / 岁运</span></div>
      ${am["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(am["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(am["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters9.map((f) => `<button class="chip clickable ${filter9 === f ? "active" : ""}" data-study-filter9="${esc(f)}">${f === "all" ? `全部 ${rows9.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown9.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(am["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-yaoxiang" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">妖祥赋层 96 段 · 逐条映射</div><span class="panel-note">${esc(ym["总数"] || 0)} 条 · 妖祥赋 / 络绎赋</span></div>
      ${ym["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(ym["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(ym["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters10.map((f) => `<button class="chip clickable ${filter10 === f ? "active" : ""}" data-study-filter10="${esc(f)}">${f === "all" ? `全部 ${rows10.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown10.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(ym["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-xuanji" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">玄机赋层 85 段 · 逐条映射</div><span class="panel-note">${esc(xjm["总数"] || 0)} 条 · 赋歌层 格局 / 财官 / 身旺弱</span></div>
      ${xjm["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(xjm["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(xjm["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters11.map((f) => `<button class="chip clickable ${filter11 === f ? "active" : ""}" data-study-filter11="${esc(f)}">${f === "all" ? `全部 ${rows11.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown11.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(xjm["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-qieyao" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">挈要捷驰玄妙诀层 81 段 · 逐条映射</div><span class="panel-note">${esc(qym["总数"] || 0)} 条 · 赋歌层 财官 / 印刃 / 从化</span></div>
      ${qym["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(qym["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(qym["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters12.map((f) => `<button class="chip clickable ${filter12 === f ? "active" : ""}" data-study-filter12="${esc(f)}">${f === "all" ? `全部 ${rows12.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown12.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(qym["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-luolu" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">珞琭子消息赋层 72 段 · 逐条映射</div><span class="panel-note">${esc(llm["总数"] || 0)} 条 · 赋歌层 金木水火 / 冠带 / 禄位</span></div>
      ${llm["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(llm["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(llm["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters13.map((f) => `<button class="chip clickable ${filter13 === f ? "active" : ""}" data-study-filter13="${esc(f)}">${f === "all" ? `全部 ${rows13.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown13.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(llm["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-renjian" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">人鑑论层 58 段 · 逐条映射</div><span class="panel-note">${esc(rjm["总数"] || 0)} 条 · 论说层 鬼生 / 杀印 / 妻宫 / 岁月</span></div>
      ${rjm["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(rjm["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(rjm["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters14.map((f) => `<button class="chip clickable ${filter14 === f ? "active" : ""}" data-study-filter14="${esc(f)}">${f === "all" ? `全部 ${rows14.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown14.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(rjm["限制"] || "")}</p>
    </section>
    <section class="panel" id="study-ximing" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">论命细法层 59 段 · 逐条映射</div><span class="panel-note">${esc(xmm["总数"] || 0)} 条 · 论说层 妻财 / 六亲 / 女命 / 岁运</span></div>
      ${xmm["总数"] ? `<div class="row wrap small" style="gap:6px;margin-bottom:10px">${Object.entries(xmm["覆盖状态统计"] || {}).map(([k, v]) =>
        `<span class="chip ${statusClass(k)}">${esc(k)} ${v}</span>`).join("")}<span class="faint" style="margin-left:8px">分类：${Object.entries(xmm["分类统计"] || {}).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</span></div>` : ""}
      <div class="filterbar" style="margin:0 0 10px">${filters15.map((f) => `<button class="chip clickable ${filter15 === f ? "active" : ""}" data-study-filter15="${esc(f)}">${f === "all" ? `全部 ${rows15.length}` : esc(f)}</button>`).join("")}</div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>原文（点击定位原典）</th><th>分类</th><th>覆盖状态</th><th>映射</th><th>说明</th></tr></thead><tbody>
        ${shown15.map((r) => {
          const anchor = readAnchorFor(r["段落id"]);
          return `<tr><td><button class="text-btn study-quote" data-read-anchor="${esc(anchor || "")}" title="${esc(r["段落id"])}">${esc(r["原文"])}</button><div class="mono faint small">${esc(r["段落id"])}</div></td>
            <td class="small">${esc(r["分类"])}</td>
            <td><span class="chip ${statusClass(r["覆盖状态"])}">${esc(r["覆盖状态"])}</span></td>
            <td class="mono small">${esc(r["映射"] || "—")}</td>
            <td class="small muted">${esc(r["说明"])}</td></tr>`;
        }).join("") || `<tr><td colspan="5" class="muted">该筛选下没有条目。</td></tr>`}
      </tbody></table></div>
      <p class="small muted" style="margin-top:8px">${esc(xmm["限制"] || "")}</p>
    </section>
    <section class="panel" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">严格引擎规则清单</div><span class="panel-note">${(meta?.rules || []).length} 条 · 点击算法/篇章查看</span></div>
      <div class="study-table-wrap"><table class="cov-table study-table"><thead><tr><th>规则</th><th>名称</th><th>算法</th><th>依据篇章</th></tr></thead><tbody>
        ${(meta?.rules || []).map((r) => `<tr><td class="mono small">${esc(r.rule_id)}</td><td>${esc(r.name)}</td>
          <td class="mono small">${(r.algorithm_ids || []).map((a) => `<button class="ref" data-kb-alg="${esc(a)}">${esc(a)}</button>`).join(" ") || "—"}</td>
          <td class="small">${(r.passage_ids || []).map((p) => `<button class="ref" data-passage="${esc(p)}">${esc(p)}</button>`).join(" ") || "—"}</td></tr>`).join("") || `<tr><td colspan="4" class="muted">引擎未接入。</td></tr>`}
      </tbody></table></div>
    </section>
    <section class="panel" style="margin-top:18px">
      <div class="panel-head"><div class="panel-title">全书覆盖概况</div><span class="panel-note">原典 ${book.paragraphs || "—"} 段 · 已处置 ${book.disposed || "—"} 段</span></div>
      <div class="cov-stats">
        <div class="cov-stat"><div class="n">${book.modeled_paragraphs ?? "—"}</div><div class="l">已建模断语锚点</div></div>
        <div class="cov-stat"><div class="n">${book.builtin_paragraphs ?? "—"}</div><div class="l">定义/藏干/排盘内置</div></div>
        <div class="cov-stat"><div class="n">${book.pending_paragraphs ?? "—"}</div><div class="l">待建模段落</div></div>
        <div class="cov-stat"><div class="n">${book.modeled_ratio ?? "—"}%</div><div class="l">已建模占比</div></div>
      </div>
      <div class="row wrap small" style="gap:6px;margin-top:10px">${(book.top_pending || []).slice(0, 8).map((x) => `<span class="chip plain">${esc(x.bucket)} ${x.paragraphs}</span>`).join("")}</div>
    </section>`;
}

/* ---------- examples ---------- */
function renderExamples() {
  if (!state.kbCasesLoaded) {
    state.kbCasesLoaded = true;
    loadJSON("/api/kb/cases").then((d) => {
      state.kbCases = d.cases || [];
      if (state.route === "examples") renderExamples();
    }).catch(() => {
      state.kbCases = [];
      if (state.route === "examples") renderExamples();
    });
  }
  const ex = state.examples;
  const cases = state.kbCases || [];
  const rows = cases.length + ex.length;
  $("#main").innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">Case Lab</div><h1>原典命例实验室</h1><p class="lede">原典命例、古人断语与程序推演并列。原断与程序要素不做自动等价，差异由研究者判断；缺失输入不补全。</p></div>
      <div class="row"><label class="btn small" for="ex-file">导入命例 JSON</label><input id="ex-file" type="file" accept="application/json" hidden /></div>
    </div>
    <div class="row wrap" style="margin-bottom:12px">
      <span class="chip jade">KB 原典命例 ${cases.length}</span>
      <span class="chip">本地导入 ${ex.length}</span>
      <span class="small muted">点击命例查看原文、原断、推理要素与程序重推</span>
    </div>
    ${rows ? `<div class="ex-list">
      ${cases.map((c) => `<button class="ex-row" data-case="${esc(c.id)}">
        <span class="title">${esc(c.id)} · ${esc(c.name || "原典命例")}</span>
        <span class="mono small muted">${(c.pillars || []).map(esc).join(" ")}</span>
        <span class="small muted">${esc(c.source_passage || "")}</span>
        <span class="rs rs-not_triggered">原典</span>
      </button>`).join("")}
      ${ex.map((e) => `<button class="ex-row" data-example="${esc(e.id)}">
        <span class="title">${esc(e.id)} · ${esc(e.source_text?.slice(0, 40) || "命例")}</span>
        <span class="muted">${esc(e.birth?.date || "")} ${esc(e.birth?.time || "")}</span>
        <span class="muted">${esc(e.diff || "未比较")}</span>
        <span class="status ${e.diff === "一致" ? "determined" : "disputed"}">${esc(e.diff || "待核")}</span>
      </button>`).join("")}
    </div>` : `
      <div class="pending-box">
        <p><strong>尚无可用命例。</strong></p>
        <p class="small">Claude KB 命例未接入，且本地未导入。命例实验室不收录现代案例冒充原典。</p>
        <div class="row" style="margin-top:12px"><button class="btn small" data-nav="chart">用当前排盘查看结构</button><button class="btn small ghost" data-nav="read" data-arg="YH-001">回到原典</button></div>
      </div>`}
    <div class="grid-3" style="margin-top:20px">
      <div class="panel"><div class="eyebrow">01 · 原文</div><h3>命例与断语</h3><p class="small muted">保留原典出处、命例条件、古人断语与所载结果；缺失条件显式标出。</p></div>
      <div class="panel"><div class="eyebrow">02 · 重推</div><h3>算法复核</h3><p class="small muted">用同一四柱重跑引擎，展示规则状态、结论与未决，不补写原典未载条件。</p></div>
      <div class="panel"><div class="eyebrow">03 · 对照</div><h3>一致与分歧</h3><p class="small muted">原断要素与程序规则并列；无法自动裁决的部分保留为未决。</p></div>
    </div>
    <details class="fold panel" style="margin-top:18px"><summary>导入数据契约</summary><pre class="small" style="white-space:pre-wrap;color:var(--muted);font-family:var(--mono);margin:8px 0 0">${esc(JSON.stringify(DATA.examples.schema, null, 2))}</pre></details>`;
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

function openKbCase(id) {
  const c = (state.kbCases || []).find((x) => x.id === id);
  if (!c) return;
  state.caseCurrent = id;
  if (state.caseRevealed[id] === undefined) state.caseRevealed[id] = false;
  renderCaseInspector(c);
}

const CASE_VERDICT_TAGS = ["基础结构吻合", "推理路径吻合", "最终断语吻合", "未能自主推导", "与原断冲突"];

function renderCaseInspector(c) {
  const revealed = !!state.caseRevealed[c.id];
  const run = state.caseRuns[c.id];
  const verdict = state.caseVerdicts[c.id] || { tags: [], note: "" };
  const ctx = c.given_context || {};
  openInspector("example", c.name || c.id, `
    <div class="spread"><span class="mono small muted">${esc(c.id)}</span><span class="rs rs-not_triggered">原典命例</span></div>
    <div class="report-pillars" style="margin-top:10px;grid-template-columns:repeat(4,minmax(0,1fr))">
      ${(c.pillars || []).map((gz, i) => `<div class="rp-col" style="padding:10px 12px"><div class="rp-pos">${["年", "月", "日", "时"][i]}柱</div><div class="rp-gz" style="font-size:26px;margin:6px 0 0"><div class="rp-glyph">${esc(gz)}</div></div></div>`).join("")}
    </div>
    <div class="section-block"><div class="section-label">原典出处</div>${c.source_passage ? `<button class="ref" data-passage="${esc(c.source_passage)}">${esc(c.source_passage)}</button>` : `<span class="muted small">未标</span>`}</div>
    ${(c.missing || []).length ? `<div class="section-block"><div class="section-label">缺失输入 · 不补全</div><div class="row wrap" style="gap:6px">${c.missing.map((m) => `<span class="chip gold">${esc(m)}</span>`).join("")}</div></div>` : ""}
    ${Object.keys(ctx).length ? `<div class="section-block"><div class="section-label">所载条件</div><div class="kv-grid small">${Object.entries(ctx).map(([k, v]) => `<div><span>${esc(k)}</span><strong>${esc(v)}</strong></div>`).join("")}</div></div>` : ""}
    ${revealed ? `
      <div class="section-block"><div class="section-label">古人断语 · 已揭晓</div><blockquote class="cite"><p>${esc(c.stated_judgment || "")}</p></blockquote></div>
      ${(c.reasoning_elements || []).length ? `<div class="section-block"><div class="section-label">原断推理要素</div><div class="stack small">${c.reasoning_elements.map((x) => `<div>· ${esc(x)}</div>`).join("")}</div></div>` : ""}
      ${c.engine_scope ? `<div class="section-block"><div class="section-label">研究层可复现范围</div><div class="section-body small">${esc(c.engine_scope)}</div></div>` : ""}
      ${c.note ? `<p class="small muted">${esc(c.note)}</p>` : ""}
      <div class="section-block" id="case-verdict">
        <div class="section-label">人工对照裁决 · 不自动判定</div>
        <p class="small muted" style="margin:4px 0 8px">结构识别成功不等于完整命例复现。请分别标记，并保留未确定为未确定。</p>
        <div class="verdict-grid">${CASE_VERDICT_TAGS.map((t) => `<label><input type="checkbox" value="${esc(t)}" ${(verdict.tags || []).includes(t) ? "checked" : ""}/> ${esc(t)}</label>`).join("")}</div>
        <textarea id="case-verdict-note" placeholder="裁决依据 / 分歧说明（本地保存）" style="width:100%;min-height:64px;margin-top:8px">${esc(verdict.note || "")}</textarea>
        <div class="row" style="margin-top:8px;gap:10px;align-items:center">
          <button class="btn small" data-case-verdict-save="${esc(c.id)}">保存本地裁决</button>
          ${verdict.saved_at ? `<span class="small faint">已保存 ${esc(verdict.saved_at)}</span>` : ""}
        </div>
      </div>` : `
      <div class="section-block"><div class="section-label">原断 · 已隐藏</div>
        <div class="pending-box small"><strong>先推演，后揭晓。</strong> 原典判断与推理要素在程序重推前不显示。
          <div class="row" style="margin-top:8px"><button class="btn small" data-case-reveal="${esc(c.id)}">直接揭晓原断</button></div>
        </div>
      </div>`}
    <p class="small muted" style="margin-top:8px">隐藏原断是研究交互，不等同严格盲测；正式留出实验需冻结引擎版本并独立管理答案。</p>
    ${run ? renderCaseRun(run) : `<div id="case-run-box"></div>`}
    <div class="row wrap" style="margin-top:14px">
      <button class="btn small primary" data-case-run="${esc(c.id)}">${run ? "重新推演" : "用引擎重推此盘"}</button>
      ${revealed ? `<button class="btn small ghost" data-case-hide="${esc(c.id)}">隐藏原断</button>` : (run ? `<button class="btn small" data-case-reveal="${esc(c.id)}">揭晓原断</button>` : "")}
      <button class="btn small ghost" data-nav="compare">查看对照研究</button>
    </div>
  `);
}

function renderCaseRun(run) {
  return `<div class="section-block" id="case-run-box">
    <div class="section-label">程序重推 · ${esc(run.engine || "engine")} ${esc(run.version || "")}</div>
    <div class="row wrap" style="gap:6px;margin-bottom:8px">${Object.entries(run.counts || {}).map(([k, v]) => `<span class="rs rs-${esc(k)}">${esc(RULE_STATUS[k] || k)} ${v}</span>`).join("")}</div>
    <div class="stack small">${(run.conclusions || []).map((x) => `<div><span class="rs rs-${esc(x.status)}">${esc(RULE_STATUS[x.status] || x.status)}</span> ${esc(x.name)}：${esc(x.statement)}</div>`).join("") || `<div class="muted">本次无结论条目。</div>`}</div>
    ${(run.unresolved || []).length ? `<div class="small muted" style="margin-top:6px">未决 ${run.unresolved.length} 项：${run.unresolved.map((u) => esc(u.item)).join("、")}</div>` : ""}
    <p class="small muted" style="margin-top:6px">只复现引擎已算法化的推理要素，不复现古人结论；是否吻合由下方人工裁决记录。</p>
    ${run.chain?.chain?.length ? `<details class="fold" style="margin-top:8px"><summary>完整推演链 · ${run.chain.chain.length} 步 · 与报告同源</summary>${renderChainSteps(run.chain)}</details>` : ""}
  </div>`;
}

async function runKbCase(id) {
  const c = (state.kbCases || []).find((x) => x.id === id);
  if (!c) return;
  const box = $("#case-run-box");
  if (box) box.innerHTML = `<div class="pending-box small">正在调用研究层引擎重推 ${esc(id)}…</div>`;
  try {
    const ctx = c.given_context || {};
    const res = await fetch("/api/report", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        mode: "pillars", pillars: c.pillars, gender: "M", name: c.name,
        dayun_ganzhi: ctx.dayun || null, liunian_ganzhi: ctx.liunian || null,
      }),
    });
    const rep = await res.json();
    if (!res.ok) throw new Error(rep.error || `API ${res.status}`);
    const counts = {};
    for (const r of rep.rules || []) counts[r.status] = (counts[r.status] || 0) + 1;
    const now = new Date();
    state.caseRuns[id] = {
      engine: rep.meta?.engine, version: rep.meta?.version, counts,
      conclusions: rep.conclusions || [], unresolved: rep.unresolved || [],
      chain: rep.chain || null,
      at: `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")} ${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`,
    };
    renderCaseInspector(c);
    toast("引擎重推完成");
  } catch (e) {
    if (box) box.innerHTML = `<div class="pending-box small">重推失败：${esc(e.message)}</div>`;
  }
}

function saveCaseVerdict(id) {
  const tags = [...document.querySelectorAll('#case-verdict input[type="checkbox"]:checked')].map((x) => x.value);
  const note = $("#case-verdict-note")?.value || "";
  const now = new Date();
  state.caseVerdicts[id] = {
    tags, note,
    saved_at: `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")} ${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`,
  };
  try { localStorage.setItem("yuanhai.case_verdicts", JSON.stringify(state.caseVerdicts)); } catch {}
  const c = (state.kbCases || []).find((x) => x.id === id);
  if (c) renderCaseInspector(c);
  toast("裁决已保存（本地）");
}

/* ---------- algorithms ---------- */
function renderAlgorithms() {
  const algs = DATA.algorithms.algorithms;
  const q = state.algQuery.trim();
  const filtered = algs.filter((a) => (state.algFilter === "all" || a.status === state.algFilter) && (!q || a.name.includes(q) || a.note.includes(q)));
  $("#main").innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">Algorithm Browser</div><h1>算法浏览器</h1><p class="lede">基线算法与研究层算法分列。基线只做历法与结构计算；研究层算法展示原典依据、形式化等级、步骤、冲突与测试，实际运行结果以推演报告为准。</p></div>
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
    </div>
    ${renderResearchAlgorithms()}`;
  $("#alg-search")?.addEventListener("input", (e) => { state.algQuery = e.target.value; renderAlgorithms(); $("#alg-search")?.focus(); });
  $$("[data-alg-filter]").forEach((b) => b.addEventListener("click", () => { state.algFilter = b.dataset.algFilter; renderAlgorithms(); }));
}

function renderResearchAlgorithms() {
  if (!state.kbIndexLoaded) {
    ensureKbIndex().then(() => { if (state.route === "algorithms") renderAlgorithms(); });
  }
  const algs = Object.entries(state.kbIndex?.algorithms || {}).map(([id, a]) => ({ id, ...a }))
    .sort((a, b) => a.id.localeCompare(b.id));
  return `<div class="panel" style="margin-top:16px;padding:0">
    <div class="panel-head" style="padding:16px 16px 0"><div class="panel-title">研究层算法 · Claude KB</div><span class="panel-note">${algs.length} 条 · 点击查看依据与步骤</span></div>
    <div style="overflow:auto;margin-top:10px"><table class="alg-table"><thead><tr><th>ID</th><th>算法</th><th>状态</th><th>形式化</th></tr></thead><tbody>
      ${algs.map((a) => `<tr data-kb-alg="${esc(a.id)}" style="cursor:pointer"><td class="mono">${esc(a.id)}</td><td>${esc(a.name || "")}</td><td><span class="rs rs-${kbStatusClass(a.status)}">${esc(a.status || "")}</span></td><td class="small muted">${esc(a.formalization_level || "—")}</td></tr>`).join("") || `<tr><td colspan="4" class="muted">研究层算法未接入。</td></tr>`}
    </tbody></table></div>
    <p class="small muted" style="padding:0 16px 14px">研究层算法与研究记录中的 claims/ambiguities 相互引用；此处只读展示，不替代基线算法状态。</p>
  </div>`;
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
  if (!state.kbIndexLoaded) {
    ensureKbIndex().then(() => { if (state.route === "progress") renderProgress(); });
  }
  const s = DATA.coverage.summary;
  const st = state.stats || {};
  const reading = st.reading || {
    chapters: s.chapters, chapters_with_text: s.original_done,
    paragraphs: s.paragraphs, terms: s.terms_indexed,
  };
  const research = st.research || { chapters: 0, by_status: {}, passages: 0, algorithms: 0, cases: 0 };
  const byStatus = research.by_status || {};
  const researched = research.studied ?? Object.entries(byStatus)
    .filter(([k]) => ["已算法化", "部分算法化", "已研究"].includes(k))
    .reduce((n, [, v]) => n + v, 0);
  const openIssues = [
    `${byStatus["未研究"] || 0} 条研究条目未研究`,
    `${byStatus["争议"] || 0} 条存在原文争议`,
    ...dataHealthIssues(st),
    "格局、旺衰、岁运的显示范围以引擎当前实际规则为准",
    "外部算法未纳入统一对照运行器",
    st.workspace ? `工作区：${st.workspace.branch || "—"} ${st.workspace.commit || "—"}${st.workspace.dirty ? "（有未提交改动）" : ""}` : "尚未取得工作区状态",
  ];
  const researchPct = Math.round((researched / Math.max(1, research.chapters)) * 100);
  const audit = st.engine?.audit || {};
  const holdout = st.holdout || {};
  const chapters = DATA.coverage.chapters.filter((c) => c.paragraphs > 0);
  const kbChapters = Object.entries(state.kbIndex?.chapters || {})
    .filter(([, c]) => c.status !== "未研究")
    .sort((a, b) => {
      const order = { "已算法化": 0, "部分算法化": 1, "已研究": 2, "争议": 3, "暂不可算法化": 4, "未算法化": 5 };
      return (order[a[1].status] ?? 9) - (order[b[1].status] ?? 9) || a[0].localeCompare(b[0]);
    });
  $("#main").innerHTML = `
    <div class="page-head"><div><div class="eyebrow">Coverage</div><h1>研究进度</h1><p class="lede">阅读层与研究层分列，所有数量来自当前数据；不用条目数量代替真实研究进展。</p></div><span class="chip gold">${esc(DATA.coverage.meta.date)}</span></div>
    ${renderDataHealth(st)}
    <div class="progress-grid">
      <div class="progress-card"><div class="n">${reading.chapters}</div><div class="l">阅读篇次</div></div>
      <div class="progress-card"><div class="n">${Number(reading.paragraphs).toLocaleString()}</div><div class="l">转录段落</div></div>
      <div class="progress-card"><div class="n">${researched}<span class="faint" style="font-size:15px">/${research.chapters || "—"}</span></div><div class="l">研究条目已研究</div></div>
      <div class="progress-card"><div class="n">${research.algorithms || "—"}</div><div class="l">研究层算法</div></div>
    </div>
    <div class="grid-3">
      <div class="panel"><div class="panel-head"><div class="panel-title">阅读层</div><span class="panel-note">${reading.chapters_with_text}/${reading.chapters}</span></div><div class="bar"><span style="width:${Math.round((reading.chapters_with_text / Math.max(1, reading.chapters)) * 100)}%"></span></div><p class="small muted" style="margin-top:10px">固定底本 oldid、段落编号与术语索引已建立；阅读层不随研究进度改写。</p></div>
      <div class="panel"><div class="panel-head"><div class="panel-title">研究层</div><span class="panel-note">Claude KB</span></div><div class="bar accent"><span style="width:${researchPct}%"></span></div><p class="small muted" style="margin-top:10px">${Object.entries(byStatus).map(([k, v]) => `${esc(k)} ${v}`).join(" · ") || "研究条目未接入"}；共 ${research.passages || 0} 条篇章记录、${research.cases || 0} 个命例。</p></div>
      <div class="panel"><div class="panel-head"><div class="panel-title">推演层</div><span class="panel-note">${st.engine?.available ? `引擎 ${esc(st.engine.version || "")}` : "未接入"}</span></div><div class="bar gold"><span style="width:${st.engine?.available ? 100 : 0}%"></span></div><p class="small muted" style="margin-top:10px">${st.engine?.available ? `当前 ${st.engine.rules} 条规则可运行；命名格局/十二长生/岁运引动已接入，欠定与未接线项按实际状态显示。` : "研究层引擎未接入。"}</p></div>
    </div>
    <div class="panel" style="margin-top:18px;padding:0">
      <div class="panel-head" style="padding:16px 16px 0"><div class="panel-title">研究层覆盖</div><span class="panel-note">${researched}/${research.chapters} 条 · 点击查看原文与引证</span></div>
      <div style="max-height:360px;overflow:auto;margin-top:10px">
        <table class="cov-table"><thead><tr><th>ID</th><th>篇名</th><th>状态</th><th>关联算法</th></tr></thead><tbody>
          ${kbChapters.map(([id, c]) => `<tr data-passage="${esc(id)}" style="cursor:pointer"><td class="mono">${esc(id)}</td><td>${esc(c.title || "")}</td><td><span class="rs rs-${kbStatusClass(c.status)}">${esc(c.status || "未研究")}</span></td><td class="mono small faint">${esc((c.algorithm_ids || []).join(" / ") || "—")}</td></tr>`).join("") || `<tr><td colspan="4" class="muted">研究层未接入或尚无已研究条目。</td></tr>`}
        </tbody></table>
      </div>
    </div>
    <div class="panel" style="margin-top:18px;padding:0">
      <div class="panel-head" style="padding:16px 16px 0"><div class="panel-title">引擎—KB 对账</div><span class="panel-note">${audit.available ? (audit.ok ? "一致" : `${(audit.unwired || []).length} 项声明未接线`) : "未接入"}</span></div>
      ${audit.available ? `<div class="section-body small" style="padding:12px 16px 16px">
        <p class="muted" style="margin:0 0 8px">运行时 trace 引用 ${(audit.runtime_algorithms || []).length} 个算法规格。KB 标为“已算法化/部分算法化”但引擎未引用者：</p>
        <div class="stack small">${(audit.unwired || []).map((a) => `<div class="row" style="gap:8px;align-items:center;flex-wrap:wrap"><button class="ref" data-kb-alg="${esc(a.id)}">${esc(a.id)}</button><span>${esc(a.name || "")}</span><span class="rs rs-indeterminate">${esc(a.status || "")}</span><span class="faint">${(a.chapter_ids || []).map(esc).join("、")}</span></div>`).join("") || `<div class="muted">无：所有声明算法均可在 trace 中找到。</div>`}</div>
        ${(audit.undeclared || []).length ? `<p class="small" style="margin:8px 0 0;color:var(--gold)">引擎引用但 KB 无记录：${audit.undeclared.map((a) => esc(a.id)).join("、")}</p>` : ""}
        ${(audit.unknown_passages || []).length ? `<p class="small" style="margin:8px 0 0;color:var(--gold)">引擎引文不在 KB：${audit.unknown_passages.map(esc).join("、")}</p>` : ""}
        <p class="small muted" style="margin:8px 0 0">${esc(audit.note || "")}</p>
      </div>` : `<p class="small muted" style="padding:0 16px 16px">引擎或 KB 未接入。</p>`}
    </div>
    <div class="panel" style="margin-top:18px;padding:0">
      <div class="panel-head" style="padding:16px 16px 0"><div class="panel-title">阅读层转录覆盖</div><span class="panel-note">${chapters.length} 篇有正文</span></div>
      <div style="max-height:360px;overflow:auto;margin-top:10px">
        <table class="cov-table"><thead><tr><th>ID</th><th>篇名</th><th>段落</th><th>原典</th><th>索引</th></tr></thead><tbody>
          ${chapters.map((c) => `<tr><td class="mono">${esc(c.chapter)}</td><td>${esc(c.title)}</td><td>${c.paragraphs}</td><td><span class="status determined">已录</span></td><td><span class="status determined">已索引</span></td></tr>`).join("")}
        </tbody></table>
      </div>
    </div>
    <div class="grid-3" style="margin-top:18px">
      <div class="panel"><div class="panel-title">待解决问题</div><div class="stack small muted" style="margin-top:10px">${openIssues.map((x) => `<div>· ${esc(x)}</div>`).join("")}</div></div>
      <div class="panel"><div class="panel-title">证据分层</div><div class="stack small" style="margin-top:10px"><div class="spread"><span>原典转录</span><span>${reading.chapters} 篇</span></div><div class="spread"><span>研究条目</span><span>${researched} 条</span></div><div class="spread"><span>争议解释</span><span>${byStatus["争议"] || 0} 条</span></div><div class="spread"><span>未研究</span><span>${byStatus["未研究"] || 0} 条</span></div></div></div>
      <div class="panel"><div class="panel-title">命例留出检验</div>
        ${holdout.available ? `<div class="stack small" style="margin-top:10px">
          <p class="muted" style="margin:0 0 6px">${esc(holdout.title || "")}</p>
          <div class="spread"><span>轮次 / 状态</span><span>${esc(holdout.round || "—")} · ${holdout.status === "frozen" ? "预测已冻结" : "待冻结"}</span></div>
          <div class="spread"><span>命例</span><span>${(holdout.cases || []).length} 例 <span class="faint">新 ${(holdout.cases || []).filter((c) => c.role === "新样本").length} / 回归 ${(holdout.cases || []).filter((c) => c.role === "回归").length}</span></span></div>
          <div class="spread"><span>冻结时间</span><span class="mono">${esc(holdout.frozen_at || "—")}</span></div>
          <div class="spread"><span>引擎</span><span>${esc(holdout.engine?.version || "—")} · ${holdout.engine?.rules || "—"} 规则</span></div>
          <div class="spread"><span>原断封存</span><span class="mono">${esc((holdout.answers_sha256 || "—").slice(0, 12))}</span></div>
          ${holdout.evaluation_summary?.structure ? `<div class="small"><span class="faint">评估（聚合）</span><br>结构 部分${holdout.evaluation_summary.structure["部分"] ?? "—"} / 冲突${holdout.evaluation_summary.structure["冲突"] ?? "—"}；路径 部分${holdout.evaluation_summary.path["部分"] ?? "—"} / 冲突${holdout.evaluation_summary.path["冲突"] ?? "—"}；最终 未尝试${holdout.evaluation_summary.final["未尝试"] ?? "—"}</div>` : ""}
          <p class="muted" style="margin:6px 0 0">${esc(holdout.answer_policy || "原断保存在共享仓库之外；页面只显示输入与冻结指纹，不显示答案。")}</p>
          <details class="fold" style="margin-top:4px"><summary>留出命例输入 · ${(holdout.cases || []).length} 例</summary><div class="stack small" style="margin-top:6px">${(holdout.cases || []).map((c) => `<div><span class="mono">${esc((c.pillars || []).join(" "))}</span> <span class="faint">${esc(c.role || "")} · ${esc(c.id || "")}</span></div>`).join("")}</div></details>
        </div>` : `<p class="small muted" style="margin-top:10px">尚未建立留出检验。</p>`}
      </div>
    </div>`;
  $$("#main tr[data-passage]").forEach((tr) => tr.addEventListener("click", () => openPassage(tr.dataset.passage)));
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
  if (s === "暂不可算法化") return "blocked";
  if (s === "未算法化") return "skipped";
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

async function ensureKbMap() {
  if (state.kbMapLoaded) return;
  state.kbMapLoaded = true;
  try { state.kbMap = await loadJSON("/api/kb/map"); }
  catch { state.kbMap = { available: false }; }
}

async function ensureEditions() {
  if (state.editionsLoaded) return;
  state.editionsLoaded = true;
  try { state.editions = await loadJSON("/api/kb/editions"); }
  catch { state.editions = { available: false }; }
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
    const cur = state.stats?.engine?.rules;
    const stale = !!(cur && rep?.rules?.length && rep.rules.length !== cur);
    state.reportStale = stale;
    state.reportSource = (kind === "case" ? "协议样例 · 原典命例" : "协议样例 · 出生排盘") +
      (stale ? ` · 样例 ${rep.rules.length} 条 / 引擎 ${cur} 条` : "");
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
  state.reportSource = "当前引擎 · 生成中";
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
    state.reportStale = false;
    state.reportSource = "实时引擎 · 当前排盘";
    state.reportFilter = "all";
    archiveReport(obj, state.reportSource, true);
  } catch (e) {
    state.reportError = "生成失败：" + e.message + "。可先查看协议样例；引擎接入后自动可用。";
  }
  state.reportLoading = false;
  renderReport();
}

function renderReport() {
  if (!state.report && !state.reportRequested && !state.reportError) {
    state.reportRequested = true;
    // 引擎已接入时默认用当前排盘实跑，避免把过期的协议样例当成当前引擎输出。
    if (state.stats?.engine?.available) generateReportFromChart();
    else loadReportSample("chart");
    return;
  }
  if (!state.reportMetaLoaded || !state.kbIndexLoaded) {
    Promise.all([ensureReportMeta(), ensureKbIndex()]).then(() => {
      if (state.route === "report") renderReport();
    });
  }
  if (!state.kbMapLoaded) {
    ensureKbMap().then(() => { if (state.route === "report") renderReport(); });
  }
  const r = state.report;
  const engOk = !!state.reportMeta?.engine?.available;
  const kbOk = !!state.kbIndex?.available;
  $("#main").innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">Protocol Report · v1.1</div><h1>推演报告</h1>
        <p class="lede">按《渊海子平》研究层引擎协议渲染：四柱十神、大运结构、逐规则 trace 与 citation 双向链接。未决与冲突按协议原样展示，不由页面补全为结论。</p></div>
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
    ${state.reportStale ? `<div class="pending-box small" style="margin-bottom:14px"><strong>协议样例落后于当前引擎。</strong> 样例只用于协议字段演示；实际判断请用“由当前排盘生成”的实跑报告。</div>` : ""}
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
      state.reportStale = false;
      state.reportSource = "导入报告 · " + file.name;
      state.reportError = null;
      state.reportFilter = "all";
      archiveReport(obj, state.reportSource, true);
      renderReport();
    } catch (e) { toast("报告导入失败：" + e.message); }
  });
  $$("[data-rule-filter]").forEach((b) => b.addEventListener("click", () => {
    state.reportFilter = b.dataset.ruleFilter;
    renderReport();
  }));
  $$("[data-report-year]").forEach((b) => b.addEventListener("click", () => runYearCompare()));
  $$("[data-report-save]").forEach((b) => b.addEventListener("click", () => {
    if (!state.report) return;
    archiveReport(state.report, state.reportSource || "手动存档");
    renderReport();
  }));
  $$("[data-report-archive]").forEach((b) => b.addEventListener("click", () => {
    const item = (state.reportArchive || []).find((x) => x.id === b.dataset.reportArchive);
    if (!item || !item.report) return;
    state.report = item.report;
    state.reportStale = false;
    state.reportSource = `本地档案 · ${item.saved_at}`;
    state.reportError = null;
    state.reportFilter = "all";
    renderReport();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }));
}

async function runYearCompare() {
  const rep = state.report;
  const box = $("#year-result");
  const year = Number($("#report-year")?.value);
  if (!rep?.input?.solar || !year) return;
  if (box) box.innerHTML = `<div class="pending-box small">正在重算 ${year} 年…</div>`;
  const s = rep.input.solar;
  const pad = (x) => String(x ?? 0).padStart(2, "0");
  try {
    const res = await fetch("/api/report", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        mode: "birth",
        date: `${s.y}-${pad(s.m)}-${pad(s.d)}`,
        time: `${pad(s.hour)}:${pad(s.minute)}`,
        sex: rep.input.gender === "F" ? "female" : "male",
        name: rep.input.name || null,
        liunian_year: year,
      }),
    });
    const out = await res.json();
    if (!res.ok) throw new Error(out.error || `API ${res.status}`);
    const base = rep.rules || [], next = out.rules || [];
    const baseMap = Object.fromEntries(base.map((x) => [x.rule_id, x]));
    const diffs = next.filter((x) => {
      const b = baseMap[x.rule_id];
      return !b || b.status !== x.status || b.conclusion !== x.conclusion;
    });
    const baseYear = rep.input.liunian?.year || "当前";
    const baseGz = rep.input.liunian?.ganzhi || "";
    const nextGz = out.input?.liunian?.ganzhi || "";
    if (box) box.innerHTML = `
      <div class="panel" style="margin-top:12px">
        <div class="panel-head"><div class="panel-title">${esc(baseYear)} ${esc(baseGz)} → ${year} ${esc(nextGz)}</div><span class="panel-note">${diffs.length} 条规则变化 · 实跑</span></div>
        ${diffs.length ? `<div class="compare-table-wrap"><table class="compare-table"><thead><tr><th>规则</th><th>${esc(baseYear)}</th><th>${esc(String(year))}</th></tr></thead><tbody>
          ${diffs.map((x) => {
            const b = baseMap[x.rule_id];
            return `<tr><td><div class="small"><strong>${esc(x.name)}</strong></div><div class="mono faint">${esc(x.rule_id)}</div></td>
              <td>${b ? `<span class="rs rs-${esc(b.status)}">${esc(RULE_STATUS[b.status] || b.status)}</span><div class="small muted" style="margin-top:4px">${esc(b.conclusion || "")}</div>` : `<span class="faint">未出现</span>`}</td>
              <td><span class="rs rs-${esc(x.status)}">${esc(RULE_STATUS[x.status] || x.status)}</span><div class="small" style="margin-top:4px">${esc(x.conclusion || "")}</div></td></tr>`;
          }).join("")}
        </tbody></table></div>` : `<p class="small muted">该流年与当前报告在规则状态与结论上没有差异。</p>`}
        <div class="section-label" style="margin-top:12px">该年触发结论</div>
        <div class="stack small">${(out.conclusions || []).filter((c) => c.status === "triggered").map((c) => `<div>· ${esc(c.name)}：${esc(c.statement)}</div>`).join("") || `<div class="muted">无。</div>`}</div>
        <p class="small muted" style="margin-top:10px">只重算引擎已实现的规则；格局、旺衰等未实现层不会因换年产生结论。</p>
      </div>`;
  } catch (e) {
    if (box) box.innerHTML = `<div class="pending-box small">流年重算失败：${esc(e.message)}</div>`;
  }
}

function hashText(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return (h >>> 0).toString(16).padStart(8, "0");
}

function reportFingerprint(rep) {
  const meta = rep.meta || {};
  const rules = (rep.rules || []).map((x) => [x.rule_id, x.status, x.conclusion]);
  return {
    id: hashText(JSON.stringify({ input: rep.input, engine: meta.engine, version: meta.version, kb: meta.kb_batch, rules })),
    rules_hash: hashText(JSON.stringify(rules)),
  };
}

function archiveReport(rep, source, silent = false) {
  if (!rep) return null;
  const fp = reportFingerprint(rep);
  const list = state.reportArchive || [];
  if (list.some((x) => x.id === fp.id)) {
    if (!silent) toast("该报告已在档案中");
    return fp;
  }
  const now = new Date();
  const pad = (x) => String(x).padStart(2, "0");
  const item = {
    id: fp.id,
    rules_hash: fp.rules_hash,
    saved_at: `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())} ${pad(now.getHours())}:${pad(now.getMinutes())}`,
    source,
    engine: rep.meta?.engine,
    version: rep.meta?.version,
    kb_batch: rep.meta?.kb_batch,
    generated: rep.meta?.generated,
    rules: (rep.rules || []).length,
    input: rep.input,
    report: rep,
  };
  state.reportArchive = [item, ...list].slice(0, 10);
  try { localStorage.setItem("yuanhai.report_archive", JSON.stringify(state.reportArchive)); } catch {}
  if (!silent) toast("报告已存入档案");
  return fp;
}

function renderReportArchiveSection() {
  const list = state.reportArchive || [];
  return `<section class="panel report-archive" style="margin-top:16px">
    <div class="panel-head"><div class="panel-title">报告档案</div><span class="panel-note">${list.length} 条 · 保留最近 10 份</span></div>
    ${list.length ? `<div class="compare-table-wrap"><table class="compare-table"><thead><tr><th>存档时间</th><th>来源</th><th>引擎</th><th>KB 批次</th><th>规则</th><th>报告指纹</th><th></th></tr></thead><tbody>
      ${list.map((x) => `<tr><td class="small">${esc(x.saved_at)}</td><td class="small">${esc(x.source || "")}</td><td class="small mono">${esc(x.engine || "")} ${esc(x.version || "")}</td><td class="small">${esc(x.kb_batch || "—")}</td><td class="small">${x.rules}</td><td class="mono small">${esc(x.id)}</td><td><button class="ref" data-report-archive="${esc(x.id)}">打开</button></td></tr>`).join("")}
    </tbody></table></div>` : `<p class="small muted">尚无存档。生成或导入报告会自动存档，也可在报告头部手动存入。</p>`}
    <p class="small muted" style="margin-top:8px">档案保存报告全文与规则版本指纹；重新打开的是生成时的结果，不随引擎更新重算。</p>
  </section>`;
}

const STAGE_DEFS = [
  { name: "排盘", ids: [] },
  { name: "十神", ids: ["R-SS-01"] },
  { name: "神煞", ids: ["R-SZ-01"] },
  { name: "月令提纲", ids: ["R-YL-01"] },
  { name: "月令司权", ids: ["R-AD-01"] },
  { name: "会合", ids: ["R-HJ-01"] },
  { name: "岁运", ids: ["R-DY-01", "R-TS-01", "R-ZT-01"] },
  { name: "用神/制化", ids: ["R-YS-01"] },
  { name: "从格/专旺", ids: ["R-CG-01"] },
  { name: "化气", ids: ["R-HG-01"] },
  { name: "命名格局", ids: ["R-TG-01"] },
  { name: "格局生死/岁运", ids: ["R-GJ-01"], note: "含十二长生死绝与岁运引动；引动映射为推导" },
  { name: "六亲", ids: ["R-LQ-01"] },
  { name: "疾病/性情", ids: ["R-BN-01"] },
  { name: "女命取象", ids: ["R-NV-01"], when: (r) => r.input?.gender === "F" },
  { name: "旺衰", ids: null, note: "尚无独立旺衰规则；R-BN-01 仅提供启发式倾向，专旺由 R-CG-01 判定" },
];

function combinedStatus(ids, ruleMap) {
  const present = ids.map((id) => ruleMap[id]).filter(Boolean);
  if (!present.length) return null;
  const rank = ["conflict", "blocked", "indeterminate", "triggered", "not_triggered", "skipped"];
  for (const s of rank) if (present.some((r) => r.status === s)) return s;
  return present[0].status;
}

function renderReportStages(r) {
  const ruleMap = Object.fromEntries((r.rules || []).map((x) => [x.rule_id, x]));
  return `<section class="panel stage-panel" style="margin-top:14px">
    <div class="panel-head"><div class="panel-title">推演层状态</div><span class="panel-note">按本报告规则实际状态，不补写未实现层</span></div>
    <div class="stage-strip">${STAGE_DEFS.filter((s) => !s.when || s.when(r)).map((s) => {
      if (!s.ids) return `<div class="stage off" title="${esc(s.note || "")}"><span class="stage-name">${esc(s.name)}</span><span class="stage-state">未实现</span></div>`;
      if (!s.ids.length) return `<div class="stage on"><span class="stage-name">${esc(s.name)}</span><span class="stage-state">已计算</span></div>`;
      const st = combinedStatus(s.ids, ruleMap);
      if (!st) return `<div class="stage off"><span class="stage-name">${esc(s.name)}</span><span class="stage-state">未输出</span></div>`;
      return `<button class="stage st-${esc(st)}" data-rule-jump="${esc(s.ids[0])}" title="${esc(s.ids.join(" / "))}"><span class="stage-name">${esc(s.name)}</span><span class="stage-state">${esc(RULE_STATUS[st] || st)}</span></button>`;
    }).join("")}</div>
  </section>`;
}

function renderDayunPanel(dayun) {
  const steps = dayun?.steps || [];
  if (!steps.length) return "";
  const start = dayun.start || {};
  const cur = dayun.current_step;
  return `<section class="panel" style="margin-top:16px">
    <div class="panel-head"><div class="panel-title">大运结构</div><span class="panel-note">${start.direction === 1 ? "顺行" : "逆行"} · 起运 ${esc(start.start_age_desc || "—")}</span></div>
    <div class="dayun-strip">${steps.map((s) => `<div class="dayun-step ${cur && cur.index === s.index ? "current" : ""}" title="${esc((s.jie_mu || []).join("；"))}">
      <div class="gz">${esc(s.ganzhi)}</div>
      <div class="age">${Number(s.start_age).toFixed(1)}–${Number(s.end_age).toFixed(1)} 岁</div>
      ${(s.jie_mu || []).length ? `<div class="jie">接木</div>` : ""}
    </div>`).join("")}</div>
    <div class="kv-grid small" style="margin-top:10px">
      <div><span>方向口径</span><strong>${esc(start.direction_rule || "—")}</strong></div>
      <div><span>起运折除</span><strong>${esc(start.method_note || "—")}</strong></div>
      <div><span>锚点</span><strong>${esc(start.anchor || "—")} · ${esc(start.days ?? "—")} 日</strong></div>
    </div>
    ${steps.some((s) => (s.jie_mu || []).length) ? `<p class="small muted" style="margin-top:8px">接木提示：${steps.filter((s) => (s.jie_mu || []).length).map((s) => `${esc(s.ganzhi)}（${esc(s.jie_mu.join("；"))}）`).join(" · ")}</p>` : ""}
  </section>`;
}

function renderChangshengPanel(cs) {
  if (!cs?.available || !(cs.items || []).length) return "";
  return `<section class="panel" style="margin-top:14px">
    <div class="panel-head"><div class="panel-title">十二长生 · 日主在岁运支</div><span class="panel-note">YH-A-032 · 通行阳顺阴逆</span></div>
    <div class="stack small">${cs.items.map((x) => `<div class="spread"><span>${esc(x.源)} ${esc(x.ganzhi)} · ${esc(x.支)}</span><strong>${esc(x.stage)}</strong></div>`).join("")}</div>
    <p class="small muted" style="margin-top:8px">${esc(cs.note || "")}</p>
  </section>`;
}

function renderRuleRelationGraph(r) {
  const rules = r.rules || [];
  if (rules.length < 2) return "";
  const causalFields = ["effects", "depends_on", "interactions", "relations", "feedback", "supersedes"];
  const causalCount = rules.reduce((total, rule) => total + causalFields.reduce((n, key) =>
    n + (Array.isArray(rule[key]) ? rule[key].length : 0), 0), 0);
  const n = rules.length, cx = 380, cy = 175, R = 122;
  const nodes = rules.map((rule, i) => {
    const a = -Math.PI / 2 + i * 2 * Math.PI / n;
    return { rule, x: cx + R * Math.cos(a), y: cy + R * Math.sin(a) };
  });
  const edges = [];
  for (let i = 0; i < nodes.length; i++) {
    for (let j = i + 1; j < nodes.length; j++) {
      const a = rules[i], b = rules[j];
      const sharedAlg = (a.algorithm_ids || []).filter((x) => (b.algorithm_ids || []).includes(x));
      const sharedPas = (a.passage_ids || []).filter((x) => (b.passage_ids || []).includes(x));
      const weight = sharedAlg.length * 2 + sharedPas.length;
      if (weight > 0) edges.push({ a: nodes[i], b: nodes[j], weight, sharedAlg, sharedPas });
    }
  }
  const statusName = { triggered: "已触发", not_triggered: "未触发", indeterminate: "欠定", conflict: "冲突", blocked: "挂起", skipped: "缺输入" };
  return `<section class="panel" style="margin-top:16px">
    <div class="panel-head"><div class="panel-title">规则关联</div><span class="panel-note">${edges.length} 条共享依据连线 · 非因果</span></div>
    <div class="rule-graph"><svg viewBox="0 0 760 350" role="img" aria-label="规则共享依据关系图">
      ${edges.map((e) => `<line x1="${e.a.x.toFixed(1)}" y1="${e.a.y.toFixed(1)}" x2="${e.b.x.toFixed(1)}" y2="${e.b.y.toFixed(1)}" stroke="#b9ae9c" stroke-width="1" opacity="${Math.min(0.75, 0.18 + e.weight * 0.1)}"><title>共享算法 ${e.sharedAlg.length} / 篇章 ${e.sharedPas.length}</title></line>`).join("")}
      ${nodes.map(({ rule, x, y }) => `<g class="rr-node rr-${esc(rule.status)}" data-rule-jump="${esc(rule.rule_id)}" transform="translate(${x.toFixed(1)},${y.toFixed(1)})">
        <circle r="17"></circle>
        <text class="rr-id" y="3.5" text-anchor="middle">${esc(rule.rule_id.replace("R-", ""))}</text>
        <text class="rr-label" y="32" text-anchor="middle">${esc((rule.name || "").slice(0, 10))}</text>
        <title>${esc(rule.name)} · ${esc(statusName[rule.status] || rule.status)}</title></g>`).join("")}
    </svg></div>
    <p class="small muted" style="margin-top:6px">连线表示两条规则共享算法 ID 或篇章引证，仅用于发现依据重叠，不代表因果影响。引擎显式因果/反馈字段：${causalCount} 条；未提供时不以共享依据推断因果。</p>
  </section>`;
}

function chainLayer(index) {
  if (index <= 4) return { key: "struct", label: "结构识别" };
  if (index <= 7) return { key: "action", label: "实际作用/格局裁决" };
  if (index <= 9) return { key: "position", label: "位置/六亲" };
  return { key: "luck", label: "岁运引动" };
}

function chainValue(v) {
  if (Array.isArray(v)) {
    return v.map((x) => (typeof x === "object" && x !== null ? JSON.stringify(x) : String(x))).join("；");
  }
  if (typeof v === "object" && v !== null) return JSON.stringify(v);
  return String(v ?? "");
}

function renderChainFinding(finding) {
  if (!finding) return `<p class="small muted">—</p>`;
  if (typeof finding !== "object") return `<p class="small">${esc(finding)}</p>`;
  return Object.entries(finding).map(([k, v]) => {
    if (Array.isArray(v) || (typeof v === "object" && v !== null)) {
      return `<details class="fold"><summary>${esc(k)}</summary><pre class="small mono" style="white-space:pre-wrap;margin:6px 0 0">${esc(JSON.stringify(v, null, 1))}</pre></details>`;
    }
    return `<div class="chain-finding"><span>${esc(k)}</span><div>${esc(chainValue(v))}</div></div>`;
  }).join("");
}

function renderChainBasis(basis) {
  return (basis || []).map((b) => {
    const loc = state.kbMap?.passages?.[b.passage_id];
    return `<blockquote class="cite small"><p>${esc(b.quote || "")}</p><button class="ref" data-passage="${esc(b.passage_id)}">${esc(b.passage_id)}</button>${loc ? `<button class="ref" style="margin-left:6px" data-read-anchor="${esc(loc.chapter)}:${esc(loc.paragraph)}">原文</button>` : ""}</blockquote>`;
  }).join("");
}

function renderChainSteps(chain) {
  const steps = chain?.chain || [];
  return `<div class="chain-steps">${steps.map((s, i) => {
    const layer = chainLayer(i);
    return `<details class="chain-step" ${i < 2 ? "open" : ""}>
      <summary><span class="chain-index">S${i + 1}</span><span class="chain-name">${esc(s.step)}</span><span class="chain-layer ${esc(layer.key)}">${esc(layer.label)}</span><span class="chain-certainty">${esc(s.certainty || "—")}</span></summary>
      <div class="chain-body">
        <p class="small muted" style="margin:0 0 6px">${esc(s.question || "")}</p>
        ${renderChainFinding(s.finding)}
        ${(s.basis || []).length ? `<div class="section-label" style="margin-top:8px">原典依据</div>${renderChainBasis(s.basis)}` : ""}
        <div class="kv-grid small" style="margin-top:8px">
          ${s.conditions ? `<div><span>条件</span><strong>${esc(chainValue(s.conditions))}</strong></div>` : ""}
          ${s.exceptions ? `<div><span>例外</span><strong>${esc(chainValue(s.exceptions))}</strong></div>` : ""}
          ${s.luck_effect ? `<div><span>岁运影响</span><strong>${esc(chainValue(s.luck_effect))}</strong></div>` : ""}
        </div>
        ${(s.alternatives || []).length ? `<div class="chain-alt"><div class="section-label">竞争读法 · 并列不裁决</div>${s.alternatives.map((a) => `<div class="small">· ${esc(chainValue(a))}</div>`).join("")}</div>` : ""}
      </div>
    </details>`;
  }).join("")}</div>`;
}

function renderChain(chain, report = null) {
  if (!chain) return "";
  if (chain.available === false) {
    return `<section class="panel" style="margin-top:16px"><div class="panel-head"><div class="panel-title">完整推演链</div><span class="panel-note">未接入</span></div><div class="pending-box small">${esc(chain.reason || "tuiyan 模块未返回结果")}</div></section>`;
  }
  const steps = chain.chain || [];
  if (!steps.length) return "";
  const cert = chain.certainty_summary || {};
  const r4Missing = (report?.rules || []).filter((x) =>
    ["R-HG-01", "R-CG-01"].includes(x.rule_id) && x.status === "triggered" &&
    !steps.some((s) => (x.rule_id === "R-HG-01" ? s.step.includes("化气") : s.step.includes("从格") || s.step.includes("专旺"))));
  return `<section class="panel" style="margin-top:16px">
    <div class="panel-head"><div class="panel-title">完整推演链 · ${steps.length} 步</div><span class="panel-note">tuiyan.build_chain · 确定性原样显示</span></div>
    <div class="chain-legend">
      ${["struct", "action", "position", "luck"].map((k) => `<span class="chain-layer ${k}">${({ struct: "结构识别", action: "实际作用/格局裁决", position: "位置/六亲", luck: "岁运引动（非最终断语）" })[k]}</span>`).join("")}
      <span class="small muted" style="margin-left:auto">分层仅作阅读导航，不改变链序与结论</span>
    </div>
    <div class="row wrap" style="gap:6px;margin:8px 0">${Object.entries(cert).map(([k, v]) => `<span class="chip">${esc(k)} ${v}</span>`).join("")}</div>
    <p class="small muted" style="margin:0 0 6px">确定性标记沿用引擎原文：原文＝底本明示；括号内为欠定/并列/推导说明；竞争读法单独列出，不裁决。</p>
    ${renderChainSteps(chain)}
    ${r4Missing.length ? `<p class="small" style="margin:8px 0 0;color:var(--gold)">推演链未含 ${r4Missing.map((x) => esc(x.rule_id)).join("、")} 的 R4 步骤（tuiyan 尚未并入）；对应结论见下方规则 trace，不在此处补写。</p>` : ""}
    ${chain.narrative ? `<details class="fold" style="margin-top:8px"><summary>文字摘要</summary><pre class="small" style="white-space:pre-wrap;margin:8px 0 0;font-family:var(--mono)">${esc(chain.narrative)}</pre></details>` : ""}
    <p class="small muted" style="margin-top:8px">链完整不等于判断能力完整：结构识别、实际作用、格局裁决与岁运应期分别标注；本链不输出最终吉凶断语，未定处并列，不强行裁决。${chain.disclaimer ? " " + esc(chain.disclaimer) : ""}</p>
  </section>`;
}

function renderReportBody(r) {
  const meta = r.meta || {};
  const fp = reportFingerprint(r);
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
      ${r.input?.solar ? `<div class="year-compare">
        <span class="section-label" style="margin:0">流年对照</span>
        <select id="report-year" class="side-search" style="max-width:110px">${Array.from({ length: 13 }, (_, i) => (r.input.liunian?.year || 2026) - 2 + i).map((y) => `<option value="${y}" ${y === (r.input.liunian?.year || 2026) ? "selected" : ""}>${y}</option>`).join("")}</select>
        <button class="btn small" data-report-year>重算该年</button>
        <span class="small muted">同盘换流年，比较规则状态与结论；未实现层不生成结果</span>
      </div>
      <div id="year-result"></div>` : ""}
      <div class="row wrap small mono faint" style="margin-top:10px;gap:14px">
        <span>报告指纹 ${esc(fp.id)}</span>
        <span>规则集 ${esc(fp.rules_hash)}</span>
        <button class="text-btn" data-report-save>存入档案</button>
      </div>
      ${renderPlatformLock(r.platform)}
    </section>
    ${renderReportStages(r)}
    ${renderChain(r.chain, r)}
    ${(r.platform_notes || []).length ? `<section class="panel" style="margin-top:14px">
      <div class="panel-head"><div class="panel-title">平台注 · 并列不改判</div><span class="panel-note">${r.platform_notes.length} 条</span></div>
      <div class="stack small">${r.platform_notes.map((n) => `<div><strong>${esc(n.item)}</strong>：${esc(n.note)}</div>`).join("")}</div>
    </section>` : ""}
    <section class="panel" style="margin-top:14px">
      <div class="panel-head"><div class="panel-title">四柱 · 十神 · 藏干</div><span class="panel-note">日主 ${esc(r.chart?.day_master?.stem || "")} · ${esc(r.chart?.day_master?.element || "")}</span></div>
      ${renderReportPillars(r.chart || {})}
    </section>
    ${renderDayunPanel(r.dayun)}
    ${renderChangshengPanel(r.platform_changsheng)}
    <div class="report-grid" style="margin-top:16px">
      ${renderProfilePanel(r.chart?.static)}
      ${renderOfficerPanel(r.chart?.static)}
      ${renderShaPanel(r.chart?.static, r.chart?.yang_ren)}
      ${renderHintsPanel(r.chart?.static)}
      ${renderWuxingPanel(r.chart?.wuxing)}
      ${renderZhihuaPanel(r.chart?.zhihua_candidates)}
    </div>
    ${renderConclusions(r)}
    ${renderRuleRelationGraph(r)}
    ${renderRuleTimeline(r)}
    ${renderConflicts(r)}
    ${renderUnresolved(r)}
    ${renderCitationIndex(r)}
    ${renderReportArchiveSection()}
    ${renderReportDisclaimers(meta)}
  `;
}

function renderPlatformLock(lock) {
  if (!lock) return "";
  const kb = lock.kb || {};
  const ws = lock.workspace;
  return `<details class="fold" style="margin-top:10px">
    <summary>版本锁定 · 引擎 ${esc(lock.engine?.rules ?? "—")} 规则 · KB ${esc(kb.passages ?? "—")} 记录 · 协议 ${esc(lock.protocol?.version || "—")}</summary>
    <div class="kv-grid small" style="margin-top:8px">
      <div><span>引擎</span><strong>${esc(lock.engine?.version || "—")} · ${esc(lock.engine?.source || "—")}</strong></div>
      <div><span>KB 来源</span><strong>${esc(kb.source || "—")} · ${esc(kb.chapters ?? "—")} 篇 / ${esc(kb.passages ?? "—")} 记录 / ${esc(kb.algorithms ?? "—")} 算法</strong></div>
      <div><span>chapters sha</span><strong class="mono">${esc(kb.chapters_sha256 || "—")}</strong></div>
      <div><span>coverage sha</span><strong class="mono">${esc(kb.coverage_sha256 || "—")}</strong></div>
      <div><span>协议样例 sha</span><strong class="mono">${esc(lock.protocol?.sample_sha256 || "—")}</strong></div>
      <div><span>工作区</span><strong>${ws ? `${esc(ws.branch || "—")} ${esc(ws.commit || "—")}` : "—"}</strong></div>
    </div>
    ${kb.integrity?.degraded ? `<p class="small muted" style="margin:6px 0 0">数据完整性：${(kb.integrity.errors || []).map(esc).join("、")} 未载入；本报告仅使用已解析数据。</p>` : ""}
    <p class="small muted" style="margin:6px 0 0">报告指纹基于输入、引擎版本与规则状态；以上 SHA 用于定位生成时的 KB 与协议版本。</p>
  </details>`;
}

function renderReportInput(r) {
  const inp = r.input || {};
  const pcal = r.platform_calendar;
  const pcalLine = pcal?.available
    ? `<div class="section-block"><div class="section-label">月令节气位置 · 平台历法</div>
        <div class="kv-grid small">
          <div><span>本月节</span><strong>${esc(pcal.month_jie?.name)} ${esc(pcal.month_jie?.datetime)}</strong></div>
          <div><span>本月中气</span><strong>${esc(pcal.month_mid?.name)} ${esc(pcal.month_mid?.datetime)}</strong></div>
          <div><span>中气前后</span><strong>${pcal.after_mid ? "中气之后" : "中气之前"} <span class="faint">${pcal.offset_days >= 0 ? "+" : ""}${esc(pcal.offset_days)} 日</span></strong></div>
        </div>
        <p class="small muted" style="margin:6px 0 0">${esc(pcal.note || "")}</p>
      </div>`
    : (pcal ? `<p class="small muted" style="margin-top:8px">月令节气位置：${esc(pcal.reason || "未提供出生时刻")}。</p>` : "");
  if (inp.pillars) {
    return `<div class="kv-grid" style="margin-top:12px">
      <div><span>四柱</span><strong class="mono">${(inp.pillars || []).map(esc).join(" ")}</strong></div>
      <div><span>性别</span><strong>${esc(inp.gender === "F" ? "女" : "男")}</strong></div>
      <div><span>流年</span><strong class="mono">${esc(inp.liunian || "未给")}</strong></div>
      <div><span>大运</span><strong class="mono">${esc(inp.dayun || "未给")}</strong></div>
    </div>
    <p class="small muted" style="margin-top:8px">四柱模式不含出生时刻，无法独立判节气深浅；月令只按本气当令呈现。</p>`;
  }
  const solar = inp.solar || {};
  const pad = (x) => String(x ?? 0).padStart(2, "0");
  return `<div class="kv-grid" style="margin-top:12px">
      <div><span>输入</span><strong>${esc(solar.y)}-${pad(solar.m)}-${pad(solar.d)} ${pad(solar.hour)}:${pad(solar.minute)}</strong></div>
      <div><span>性别</span><strong>${esc(inp.gender === "F" ? "女" : "男")}</strong></div>
      <div><span>流年</span><strong class="mono">${esc(inp.liunian?.ganzhi || inp.liunian || "未给")}</strong></div>
      ${inp.jie_ctx?.prev_jie ? `<div><span>节令</span><strong class="small">${esc(inp.jie_ctx.prev_jie.name)} ${esc(inp.jie_ctx.prev_jie.datetime)} → ${esc(inp.jie_ctx.next_jie?.name || "")}</strong></div>` : ""}
    </div>
    ${pcalLine}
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
    ${(rule.algorithm_ids || []).length ? `<div class="row wrap small" style="margin-top:6px;gap:4px"><span class="faint">算法</span>${rule.algorithm_ids.map((a) => {
      const known = state.kbIndex?.algorithms?.[a];
      return `<button class="ref" data-kb-alg="${esc(a)}" title="${known ? esc(known.name || "") : "算法记录未载入（KB 开发中）"}">${esc(a)}${known ? "" : " · 未载入"}</button>`;
    }).join("")}</div>` : ""}
    ${(rule.passage_ids || []).length ? `<details class="fold" style="margin-top:6px"><summary>依据篇章 · ${rule.passage_ids.length}</summary><div class="row wrap small" style="gap:4px;margin-top:6px">${rule.passage_ids.map((p) => {
      const loc = state.kbMap?.passages?.[p];
      return `<button class="ref" data-passage="${esc(p)}">${esc(p)}</button>${loc ? `<button class="ref" data-read-anchor="${esc(loc.chapter)}:${esc(loc.paragraph)}" title="定位 ${esc(loc.paragraph)}">定位</button>` : ""}`;
    }).join("")}</div></details>` : ""}
    ${status === "blocked" ? `<div class="rule-halt"><strong>挂起</strong>该规则未执行，原因见下列校勘检查。</div>` : ""}
    ${status === "skipped" ? `<div class="rule-halt faint"><strong>缺输入</strong>该规则未执行，原因见下列检查。</div>` : ""}
    <div class="checks">${(rule.checks || []).map((c) => `
      <div class="check">
        <div class="check-desc">${esc(c.desc)}</div>
        <div class="check-body"><div>${esc(c.result)}</div><div class="check-ev small">${linkifyRefs(c.evidence)}</div></div>
      </div>`).join("")}</div>
    <div class="rule-conclusion"><span class="section-label">结论</span><p>${esc(rule.conclusion || "—")}</p></div>
    ${(rule.citations || []).length ? `<div class="rule-cites"><div class="section-label">引证</div>${rule.citations.map((c) => {
      const loc = state.kbMap?.passages?.[c.passage_id];
      return `<blockquote class="cite"><p>${esc(c.quote || "")}</p><button class="ref" data-passage="${esc(c.passage_id)}">${esc(c.passage_id)}</button>${loc ? `<button class="ref" style="margin-left:8px" data-read-anchor="${esc(loc.chapter)}:${esc(loc.paragraph)}">原文</button>` : ""}</blockquote>`;
    }).join("")}</div>` : ""}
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
    <div class="unresolved-list">${list.map((u) => {
      const notes = (r.platform_notes || []).filter((n) => String(u.item || "").includes(n.item));
      return `<div class="unresolved-row"><div><strong>${esc(u.item)}</strong><div class="small muted">${esc(u.reason)}</div>${notes.map((n) => `<div class="small" style="margin-top:4px;color:var(--gold)">平台注：${esc(n.note)}</div>`).join("")}</div><div class="small mono">${linkifyRefs(u.ref)}</div></div>`;
    }).join("") || `<p class="small muted">无。</p>`}</div>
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

async function openEditions(chapterId) {
  openInspector("edition", "底本与校勘", `<div class="pending-box small">正在读取底本清单…</div>`);
  await ensureEditions();
  await ensureKbIndex();
  const data = state.editions || {};
  const m = data.manifest || {};
  const editions = m.editions || [];
  const base = editions.find((x) => x.role === "底本") || editions[0];
  const others = editions.filter((x) => x !== base);
  const pids = state.kbMap?.chapters?.[chapterId] || [];
  const issues = (m.divergence_known || []).filter((x) =>
    pids.some((p) => String(x.locator || "").startsWith(p)));
  const algIds = [...new Set(pids.flatMap((p) => state.kbMap?.passages?.[p]?.algorithm_ids || []))].sort();
  const algRows = algIds.map((id) => ({ id, ...(state.kbIndex?.algorithms?.[id] || {}) }));
  const passageEditions = data.passage_editions || [];
  const body = !data.available ? `<div class="pending-box small"><strong>底本与校勘数据未接入。</strong> 仅显示当前转录文本，不补写版本信息。</div>` : `
    <p class="small muted">当前阅读篇 ${esc(chapterId)}。以下为 Claude 校勘登记；未取得正文的对校本只标状态，不生成异文。</p>
    ${base ? `<div class="section-block"><div class="section-label">底本 ${esc(base.id)}</div>
      <div class="section-body small"><strong>${esc(base.title)}</strong> · ${esc(base.source)} · oldid ${esc(base.oldid)} · ${esc(base.rev_timestamp)} · ${esc(base.license)}</div>
      ${(base.quality_flags || []).length ? `<div class="section-label" style="margin-top:10px">质量标记</div><div class="stack small">${base.quality_flags.map((x) => `<div>· ${esc(x)}</div>`).join("")}</div>` : ""}
      ${(base.known_gaps || []).length ? `<details class="fold" style="margin-top:8px"><summary>已知缺篇/缺口 · ${base.known_gaps.length}</summary><div class="stack small" style="margin-top:6px">${base.known_gaps.map((x) => `<div>· ${esc(x)}</div>`).join("")}</div></details>` : ""}
    </div>` : ""}
    ${others.length ? `<div class="section-block"><div class="section-label">对校本候选</div><div class="compare-table-wrap"><table class="compare-table"><thead><tr><th>ID</th><th>版本</th><th>状态</th></tr></thead><tbody>${others.map((e) => `<tr><td class="mono small">${esc(e.id)}</td><td class="small">${esc(e.title)}<div class="faint">${esc(e.source || "")} ${esc(e.ident || e.chapters || "")}</div></td><td class="small">${esc(e.status || "")}</td></tr>`).join("")}</tbody></table></div></div>` : ""}
    ${passageEditions.length ? `<div class="section-block"><div class="section-label">篇章所属底本</div><div class="stack small">${passageEditions.map((e) => `<div class="row" style="gap:8px;align-items:center;flex-wrap:wrap"><span class="mono">${esc(e.id)}</span><span>${esc((e.books || []).join(" / ") || "—")}</span><span class="faint">${esc((e.volumes || []).join(" / "))}</span><span class="chip">${e.count} 条</span><span class="small faint">${e.registered ? "MANIFEST 已登记" : "按 passage locator 汇总"}</span>${e.id !== "A" ? (e.passages || []).map((p) => `<button class="ref" data-passage="${esc(p.id)}">${esc(p.id)}</button>`).join("") : ""}</div>`).join("")}</div><p class="small muted" style="margin:6px 0 0">底本 M 的原文位于 KB passage；阅读层 A 无对应段落时，以 passage 卡与 locator 锚点定位。</p></div>` : ""}
    ${passageEditions.some((e) => e.id === "M") ? `<div class="section-block"><div class="section-label">明本补篇</div><div class="section-body small">明万历本《刻京台增补渊海子平大全》卷一提供「结成局」、六合、六冲、三刑、六害与支中所藏明文；卷三/卷五补入月令中气、化气、内/外十八格、大运与格局生死；底本 A 缺此节，已由 YH-A-025/028/029 等分项算法化。</div><div class="row wrap" style="gap:6px;margin-top:6px">${passageEditions.filter((e) => e.id === "M").flatMap((e) => e.passages || []).map((p) => `<button class="ref" data-passage="${esc(p.id)}">${esc(p.id)}</button>`).join("")}</div></div>` : ""}
    <div class="section-block"><div class="section-label">本篇已知异文/争议</div>
      ${issues.length ? `<div class="stack small">${issues.map((x) => `<div class="ambiguity"><strong>${esc(x.locator)}</strong><div>${esc(x.issue)}</div>${pids.filter((p) => String(x.locator).startsWith(p)).map((p) => `<button class="ref" data-passage="${esc(p)}">${esc(p)}</button>`).join(" ")}</div>`).join("")}</div>` : `<div class="small muted">本篇未登记具体异文。底本 A 的缺篇与讹字风险见上方质量标记。</div>`}
    </div>
    <div class="section-block"><div class="section-label">算法受影响范围</div>
      ${algRows.length ? `<div class="stack small">${algRows.map((a) => `<div class="row" style="gap:8px;align-items:center"><button class="ref" data-kb-alg="${esc(a.id)}">${esc(a.id)}</button><span>${esc(a.name || "")}</span><span class="rs rs-${kbStatusClass(a.status)}">${esc(a.status || "未研究")}</span></div>`).join("")}</div>` : `<div class="small muted">本篇未关联研究层算法。</div>`}
      <p class="small muted" style="margin:6px 0 0">仅列原典研究层已登记的关联算法；实际触发状态以推演报告为准。</p>
    </div>
    ${m.collation_plan ? `<div class="section-block"><div class="section-label">校勘计划</div><div class="stack small">${Object.entries(m.collation_plan).map(([k, v]) => `<div><span class="faint">${esc(k)}</span> ${esc(v)}</div>`).join("")}</div></div>` : ""}
    <p class="small muted">异文正文尚未取得，暂不能做逐字对照与高亮；待 B3 影印本或点校本接入后扩展。</p>
  `;
  $("#inspector-body").innerHTML = body;
}

function reverseRulesBlock(pid) {
  if (!state.report?.rules?.length) {
    return `<div class="section-block"><div class="section-label">反向引用</div><div class="small muted">尚未载入推演报告；生成报告后显示引用此篇的规则。</div></div>`;
  }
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
  const loc = state.kbMap?.passages?.[id];
  const readLink = loc ? `<div class="section-block"><div class="section-label">阅读层定位</div><button class="btn small" data-read-anchor="${esc(loc.chapter)}:${esc(loc.paragraph)}">${esc(loc.chapter)} · ${esc(loc.paragraph)}</button></div>` : "";
  const relatedTerms = (DATA.kb?.entries || []).filter((e) =>
    (e.source_refs || []).some((r) => loc && (r.paragraph === loc.paragraph || r.chapter === loc.chapter)));
  if (!data) {
    const ch = state.kbIndex?.chapters?.[id];
    return `${quote ? `<blockquote class="cite"><p>${esc(quote)}</p></blockquote>` : ""}
      <div class="pending-box small"><strong>KB 篇章记录未接入。</strong> 仅显示报告内引文，不补全原文。${ch?.title ? `<div class="small muted" style="margin-top:6px">篇目元数据：${esc(ch.title)}（${esc(ch.status || "未研究")}）</div>` : ""}${err ? `<div class="mono" style="margin-top:6px">${esc(err.message || "")}</div>` : ""}</div>
      ${reverseRulesBlock(id)}
      ${readLink}`;
  }
  const p = data.passage || {};
  const ch = data.chapter || {};
  const readChapter = loc ? DATA.corpus?.chapters?.find((c) => c.id === loc.chapter) : null;
  const chapterLine = readChapter
    ? `阅读层 ${loc.chapter} · ${readChapter.title}`
    : (ch.title ? `${ch.group_label || ""} · ${ch.title}` : "");
  const researchLine = ch.title && readChapter && ch.title !== readChapter.title
    ? `研究层章节归属：${ch.title}${ch.status ? `（${ch.status}）` : ""} · 与阅读层篇题不一致，以原文锚定为准` : "";
  return `
    <div class="spread"><span class="mono small muted">${esc(id)}</span><span class="rs rs-${kbStatusClass(p.status)}">${esc(p.status || "未研究")}</span></div>
    ${p.title ? `<p class="small" style="margin-top:4px">${esc(p.title)}</p>` : ""}
    ${chapterLine ? `<p class="small muted" style="margin-top:2px">${esc(chapterLine)}${ch.volume ? ` · 卷${esc(ch.volume)}` : ""}</p>` : ""}
    ${researchLine ? `<p class="small muted" style="margin-top:2px">${esc(researchLine)}</p>` : ""}
    ${quote ? `<blockquote class="cite" style="margin-top:10px"><p>${esc(quote)}</p><span class="small faint">报告内引文</span></blockquote>` : ""}
    ${(p.original_text || []).length ? `<div class="section-block"><div class="section-label">原文</div><div class="section-body serif" style="line-height:1.9">${p.original_text.map((x) => `<p>${esc(x)}</p>`).join("")}</div></div>` : ""}
    ${p.locator ? `<p class="small muted">底本 ${esc(p.locator.edition || "")} · ${esc(p.locator.section || "")} · 锚点「${esc(p.locator.quote_anchor || "")}」</p>` : ""}
    ${!loc ? `<div class="section-block"><div class="section-label">阅读层定位</div><div class="small muted">${p.locator?.edition && p.locator.edition !== "A" ? `本条来自底本 ${esc(p.locator.edition)}${p.locator.book ? `（${esc(p.locator.book)}${p.locator.volume ? " · " + esc(p.locator.volume) : ""}）` : ""}；当前阅读层为 A 本转录，无对应段落，定位以 KB passage 与 locator 锚点为准。` : "未匹配到阅读层段落；暂以 KB passage 与 locator 锚点为准。"}</div></div>` : ""}
    ${p.modern_reading ? `<div class="section-block"><div class="section-label">现代解读 · 研究层</div><div class="section-body">${esc(p.modern_reading)}</div></div>` : ""}
    ${p.divination_semantics ? `<div class="section-block"><div class="section-label">术数含义 · 研究层</div><div class="section-body">${esc(p.divination_semantics)}</div></div>` : ""}
    ${(p.claims || []).length ? `<div class="section-block"><div class="section-label">claims · 证据层级</div><div class="stack small">${p.claims.map((c) => `
      <div class="claim"><span class="level lv-${esc(c.level)}">${esc(c.level)}</span><div>${esc(c.text)}${c.basis ? `<div class="faint">依据：${esc(c.basis)}</div>` : ""}</div></div>`).join("")}</div></div>` : ""}
    ${(p.ambiguities || []).length ? `<div class="section-block"><div class="section-label">歧义与争议 · 并列保存</div><div class="stack small">${p.ambiguities.map((a) => {
      const opts = Array.isArray(a.options) ? a.options : (a.options ? [a.options] : []);
      return `<div class="ambiguity"><strong>${esc(a.issue)}</strong><div class="faint">选项：${opts.map(esc).join(" / ") || "—"}</div>${a.adjudication ? `<div>处理：${esc(a.adjudication)}</div>` : ""}</div>`;
    }).join("")}</div></div>` : ""}
    ${(p.cross_references || []).length ? `<div class="section-block"><div class="section-label">关联</div><div class="row wrap" style="gap:6px">${p.cross_references.map((x) => {
      const target = x.target || "";
      const attr = target.startsWith("YH-P") ? `data-passage="${esc(target)}"` : target.startsWith("YH-A") ? `data-kb-alg="${esc(target)}"` : "";
      return `<button class="chip clickable" ${attr}>${esc(x.relation || "关联")} · ${esc(target)}</button>`;
    }).join("")}</div></div>` : ""}
    ${(p.algorithm_ids || []).length ? `<div class="section-block"><div class="section-label">相关算法</div><div class="row wrap" style="gap:6px">${p.algorithm_ids.map((id) => {
      const a = (data.algorithms || []).find((x) => x.id === id);
      return `<button class="ref" data-kb-alg="${esc(id)}" title="${a ? esc(a.name || "") : "算法记录未载入（KB 开发中）"}">${esc(id)}${a ? ` · ${esc(a.name || "")}` : " · 未载入"}</button>`;
    }).join("")}</div></div>` : ""}
    ${relatedTerms.length ? `<div class="section-block"><div class="section-label">相关术语</div><div class="row wrap" style="gap:6px">${relatedTerms.map((e) => `<button class="chip clickable" data-entry="${esc(e.id)}">${esc(e.term)}</button>`).join("")}</div><p class="small muted" style="margin:6px 0 0">按术语 source_refs 与本篇阅读层定位匹配，仅作跨层入口。</p></div>` : ""}
    ${readLink}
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

/* ---------- compare（外部项目与算法对照） ---------- */

const EVIDENCE_LABEL = {
  actual_run: "实跑",
  actual_experience: "实测页面",
  source_analysis: "源码分析",
  documentation: "文档自述",
  actual_data: "本站数据",
  pending: "待接入",
};
const COMPARE_STATUS = {
  open: "未决",
  pending: "待接入",
  settled: "已解释",
  context_dependent: "条件依赖",
};
const DIFF_KIND = {
  calendar: "历法口径",
  theory: "命理算法",
  text: "文本/底本",
  metric: "统计口径",
  terminology: "术语命名",
  implementation: "工程实现",
};
const LEVEL_CLASS = { "强": "strong", "中": "mid", "弱": "weak", "不适用": "na" };

function kindChip(kind) {
  if (!kind) return "";
  return `<span class="diff-kind dk-${esc(kind)}">${esc(DIFF_KIND[kind] || kind)}</span>`;
}

function evidenceChip(code) {
  const codes = Array.isArray(code) ? [...new Set(code)] : [code];
  return codes.map((c) => `<span class="ev ev-${esc(c || "pending")}">${esc(EVIDENCE_LABEL[c] || c || "未标")}</span>`).join("");
}

function compareStatusChip(status) {
  return `<span class="cmp-status st-${esc(status || "open")}">${esc(COMPARE_STATUS[status] || status || "未决")}</span>`;
}

async function loadCompare() {
  if (state.compareLoaded) return;
  state.compareLoaded = true;
  try {
    try { state.compare = await loadJSON("/api/compare"); }
    catch { state.compare = await loadJSON("./data/comparisons.json"); }
  } catch (e) {
    state.compareError = "对照数据加载失败：" + e.message;
  }
  if (state.route === "compare") renderCompare();
}

function renderCompare() {
  if (!state.compare && !state.compareError) {
    loadCompare();
    $("#main").innerHTML = `<div class="pending-box">正在载入对照研究数据…</div>`;
    return;
  }
  const c = state.compare || { meta: {}, projects: [], dimensions: [], matrix: {}, texts: [], algorithms: [], charts: [], versions: {}, unresolved: [] };
  const meta = c.meta || {};
  const claude = meta.claude_comparison || {};
  const modes = [["overview", "总览"], ["texts", "原文与理论"], ["algorithms", "算法表达"], ["charts", "同一命盘"], ["versions", "版本与未决"]];
  $("#main").innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">Comparative Study</div><h1>对照研究</h1>
        <p class="lede">同一原文、同一理论、同一命盘在不同研究体系中的表达。展示条件、依据与分歧位置，不裁决谁对谁错；未运行的算法不伪造结果。</p></div>
      <div class="row wrap">
        <span class="chip ${claude.present ? "jade" : "gold"}">Claude 对照 ${claude.present ? `${claude.externals || 0} 档案 / ${claude.divergences || 0} 分歧` : "待接入"}</span>
        <span class="chip">${esc(meta.generated || "—")}</span>
      </div>
    </div>
    <div class="segmented" role="group" aria-label="对照视图" style="margin-bottom:16px">
      ${modes.map(([k, label]) => `<button class="${state.compareMode === k ? "active" : ""}" data-compare-mode="${k}">${label}</button>`).join("")}
    </div>
    ${state.compareError ? `<div class="pending-box" style="margin-bottom:14px">${esc(state.compareError)} <button class="btn small" data-compare-retry style="margin-left:10px">重试</button></div>` : ""}
    ${renderCompareBody(c)}
    ${!claude.present ? `<div class="pending-box small" style="margin-top:16px">Claude 对照数据尚未接入。读取 <span class="mono">yuanhai/comparison/externals.json</span> 与 <span class="mono">divergences.json</span>；只读合并，不改前端。</div>` : ""}
    <p class="small muted" style="margin-top:18px">${esc(meta.note || "")}</p>
  `;
  $$("[data-compare-mode]").forEach((b) => b.addEventListener("click", () => {
    state.compareMode = b.dataset.compareMode;
    renderCompare();
  }));
  $$("[data-compare-chart]").forEach((b) => b.addEventListener("click", () => {
    state.compareChart = b.dataset.compareChart;
    renderCompare();
  }));
  $$("[data-div-filter]").forEach((b) => b.addEventListener("click", () => {
    state.compareDivFilter = b.dataset.divFilter;
    renderCompare();
  }));
}

function renderCompareBody(c) {
  if (state.compareMode === "texts") return renderCompareTexts(c);
  if (state.compareMode === "algorithms") return renderCompareAlgorithms(c);
  if (state.compareMode === "charts") return renderCompareCharts(c);
  if (state.compareMode === "versions") return renderCompareVersions(c);
  return renderCompareOverview(c);
}

function renderCompareOverview(c) {
  const st = state.stats || {};
  const reading = st.reading, research = st.research;
  const researched = research ? (research.studied ??
    Object.entries(research.by_status || {})
      .filter(([k]) => ["已算法化", "部分算法化", "已研究"].includes(k))
      .reduce((n, [, v]) => n + v, 0)) : null;
  const projects = (c.projects || []).map((p) => {
    if (p.id !== "yuanhai" || !reading || !research) return p;
    return { ...p, scale: `阅读层 ${reading.chapters} 篇 / ${reading.paragraphs} 段；研究层 ${research.chapters} 条目 / ${researched} 已研究；${research.algorithms} 算法 / ${research.cases} 命例` };
  });
  const dims = c.dimensions || [];
  const matrix = c.matrix || {};
  const external = projects.filter((p) => p.id !== "yuanhai");
  return `
    <section class="panel">
      <div class="panel-head"><div class="panel-title">项目档案</div><span class="panel-note">${projects.length} 个项目 · 证据分层</span></div>
      <div class="compare-table-wrap"><table class="compare-table">
        <thead><tr><th>项目</th><th>形态</th><th>规模</th><th>证据</th><th>入口</th></tr></thead>
        <tbody>${projects.map((p) => `<tr>
          <td><strong>${esc(p.name)}</strong><div class="small faint">${esc(p.stack)}</div></td>
          <td class="small">${esc(p.type)}</td>
          <td class="small">${esc(p.scale)}</td>
          <td>${evidenceChip(p.evidence)}</td>
          <td class="small">${p.site && p.site.startsWith("http") ? `<a class="source-ref" href="${esc(p.site)}" target="_blank" rel="noreferrer">站点 ↗</a>` : ""}${p.repo && p.repo.startsWith("http") ? `<a class="source-ref" href="${esc(p.repo)}" target="_blank" rel="noreferrer">仓库 ↗</a>` : ""}</td>
        </tr>`).join("")}</tbody>
      </table></div>
    </section>
    <section class="panel" style="margin-top:16px">
      <div class="panel-head"><div class="panel-title">能力矩阵</div><span class="panel-note">按本平台关注的研究维度</span></div>
      <div class="compare-table-wrap"><table class="compare-table matrix-table">
        <thead><tr><th>项目</th>${dims.map((d) => `<th title="${esc(d.desc)}">${esc(d.name)}</th>`).join("")}</tr></thead>
        <tbody>${projects.map((p) => `<tr>
          <td class="small"><strong>${esc(p.name.split(" · ")[0])}</strong></td>
          ${dims.map((d) => {
            const cell = matrix[p.id]?.[d.id];
            if (!cell) return `<td class="faint">—</td>`;
            return `<td><span class="mx-level mx-${LEVEL_CLASS[cell.level] || "mid"}">${esc(cell.level)}</span><div class="mx-note">${esc(cell.note)}</div></td>`;
          }).join("")}
        </tr>`).join("")}</tbody>
      </table></div>
    </section>
    <section class="panel" style="margin-top:16px">
      <div class="panel-head"><div class="panel-title">吸收与取舍</div><span class="panel-note">逐项判断，不整体模仿</span></div>
      <div class="compare-table-wrap"><table class="compare-table">
        <thead><tr><th>项目</th><th>可吸收</th><th>不采用/不合本平台</th></tr></thead>
        <tbody>${external.map((p) => `<tr>
          <td><strong>${esc(p.name)}</strong></td>
          <td class="small">${(p.adopt || []).map((x) => `<div>· ${esc(x)}</div>`).join("") || `<span class="faint">—</span>`}</td>
          <td class="small muted">${(p.not_adopt || []).map((x) => `<div>· ${esc(x)}</div>`).join("") || `<span class="faint">—</span>`}</td>
        </tr>`).join("")}</tbody>
      </table></div>
    </section>
    ${renderClaudeExternals(c)}
    ${renderEvidenceLegend(c)}
  `;
}

function renderClaudeExternals(c) {
  const cl = c.claude || {};
  const ext = cl.externals || [];
  if (!ext.length) return "";
  return `<section class="panel" style="margin-top:16px">
    <div class="panel-head"><div class="panel-title">Claude 外部研究档案</div><span class="panel-note">${ext.length} 项 · ${esc(cl.updated || "")} · 只读</span></div>
    <div class="compare-table-wrap"><table class="compare-table">
      <thead><tr><th>项目</th><th>版本 / 证据</th><th>取得材料与限制</th><th>与我方印证 / 分歧</th></tr></thead>
      <tbody>${ext.map((x) => `<tr>
        <td><strong>${esc(x.name)}</strong><div class="small faint">${x.url ? `<a class="source-ref" href="${esc(x.url)}" target="_blank" rel="noreferrer">仓库/来源 ↗</a>` : ""}</div></td>
        <td class="small">${esc(x.version || "—")}<div class="small muted" style="margin-top:4px">${esc(x.evidence_level || "")}</div></td>
        <td class="small">${(x.obtained || []).slice(0, 2).map((o) => `<div>· ${esc(o)}</div>`).join("")}${(x.inaccessible || []).length ? `<div class="faint" style="margin-top:4px">未取得：${x.inaccessible.slice(0, 2).map(esc).join("；")}</div>` : ""}</td>
        <td class="small">${(x.alignment_with_yuanhai || []).slice(0, 2).map((o) => `<div>· ${esc(o)}</div>`).join("") || `<span class="faint">—</span>`}</td>
      </tr>`).join("")}</tbody>
    </table></div>
    <p class="small muted" style="margin-top:8px">Claude 档案记录材料取得范围与证据等级；本平台的实际运行/页面体验结果见上方项目档案，两者不互相替代。</p>
  </section>`;
}

function renderEvidenceLegend(c) {
  const levels = c.meta?.evidence_levels || {};
  const artifacts = c.meta?.artifacts || {};
  return `<details class="fold panel" style="margin-top:16px">
    <summary>证据分层与运行记录 · ${Object.keys(levels).length} 类</summary>
    <div class="evidence-legend">${Object.entries(levels).map(([k, v]) => `<div>${evidenceChip(k)} <span class="small muted">${esc(v)}</span></div>`).join("")}</div>
    ${Object.keys(artifacts).length ? `<div class="section-label" style="margin-top:12px">外部运行记录</div><div class="stack small mono faint">${Object.entries(artifacts).map(([k, v]) => `<div>${esc(k)} @ ${esc(v.commit || "—")} · ${esc(v.run || v.read || "")}</div>`).join("")}</div>` : ""}
  </details>`;
}

function renderCompareTexts(c) {
  const items = c.texts || [];
  return `<div class="stack-lg">${items.map((t) => `
    <article class="compare-item panel">
      <header class="compare-item-head">
        <div><div class="eyebrow">${esc(t.id)}</div><h2>${esc(t.topic)}</h2><p class="small muted">${esc(t.source || "")}</p></div>
        <div class="row" style="gap:6px">${kindChip(t.kind)}${compareStatusChip(t.status)}</div>
      </header>
      <div class="position-grid">${(t.positions || []).map((p) => `
        <div class="position">
          <div class="row" style="gap:6px;align-items:center"><strong class="small">${esc(p.label || p.project)}</strong>${evidenceChip(p.evidence)}</div>
          <p class="small" style="margin:6px 0">${esc(p.claim)}</p>
          ${p.ref ? `<button class="ref" data-passage="${esc(p.ref)}">${esc(p.ref)}</button>` : ""}
        </div>`).join("")}</div>
      <div class="reason-block"><span class="section-label">为什么不同</span><p class="small">${esc(t.why)}</p></div>
      <div class="reason-block decision"><span class="section-label">本平台处理</span><p class="small">${esc(t.our_decision)}</p></div>
    </article>`).join("") || `<div class="pending-box">尚未接入原文对照条目。</div>`}</div>`;
}

function renderCompareAlgorithms(c) {
  const items = c.algorithms || [];
  return `<div class="stack-lg">${items.map((a) => `
    <article class="compare-item panel">
      <header class="compare-item-head">
        <div><div class="eyebrow">${esc(a.id)}</div><h2>${esc(a.topic)}</h2>
          <p class="small muted">同一输入：${esc(a.same_input || "—")}</p></div>
        <div class="row" style="gap:6px">${kindChip(a.kind)}${compareStatusChip(a.status)}</div>
      </header>
      <div class="position-grid">${(a.positions || []).map((p) => `
        <div class="position">
          <div class="row" style="gap:6px;align-items:center"><strong class="small">${esc(p.label || p.project)}</strong>${evidenceChip(p.evidence)}</div>
          ${p.value ? `<div class="mono small" style="margin:6px 0;color:var(--accent)">${esc(p.value)}</div>` : ""}
          <p class="small" style="margin:6px 0">${esc(p.claim)}</p>
        </div>`).join("")}</div>
      ${(a.conditions || []).length ? `<div class="reason-block"><span class="section-label">条件差异</span><div class="stack small">${a.conditions.map((x) => `<div>· ${esc(x)}</div>`).join("")}</div></div>` : ""}
      <div class="reason-block"><span class="section-label">为什么不同</span><p class="small">${esc(a.why)}</p></div>
      <div class="reason-block decision"><span class="section-label">本平台处理</span><p class="small">${esc(a.our_decision)}</p></div>
    </article>`).join("") || `<div class="pending-box">尚未接入算法对照条目。</div>`}</div>
    ${renderClaudeDivergences(c)}`;
}

function divCategory(s) {
  const t = s || "";
  if (t.startsWith("双方皆可")) return "双方皆可";
  if (t.startsWith("我方修正")) return "我方修正";
  if (t.includes("他方可疑")) return "他方可疑";
  if (t.startsWith("暂无法确定")) return "暂无法确定";
  if (t.includes("后世对照")) return "后世对照不入规则";
  return "其他";
}

function adjudicationChip(s) {
  const cat = divCategory(s);
  const cls = { "双方皆可": "adj-ok", "我方修正": "adj-fix", "他方可疑": "adj-doubt", "暂无法确定": "adj-unknown", "后世对照不入规则": "adj-later" }[cat] || "adj-unknown";
  return `<span class="adj ${cls}" title="${esc(s)}">${esc(s)}</span>`;
}

function renderClaudeDivergences(c) {
  const cl = c.claude || {};
  const list = cl.divergences || [];
  if (!list.length) return "";
  const counts = {};
  for (const d of list) counts[divCategory(d.adjudication)] = (counts[divCategory(d.adjudication)] || 0) + 1;
  const cats = ["all", ...Object.keys(counts)];
  const filtered = state.compareDivFilter === "all" ? list : list.filter((d) => divCategory(d.adjudication) === state.compareDivFilter);
  return `<section class="panel" style="margin-top:18px">
    <div class="panel-head"><div class="panel-title">Claude 理论分歧记录</div><span class="panel-note">${list.length} 条 · ${esc(cl.updated || "")} · 只读</span></div>
    <div class="filterbar" style="margin-top:0">${cats.map((k) => `<button class="chip clickable ${state.compareDivFilter === k ? "active" : ""}" data-div-filter="${esc(k)}">${k === "all" ? `全部 ${list.length}` : `${esc(k)} ${counts[k]}`}</button>`).join("")}</div>
    <div class="stack-lg" style="margin-top:12px">${filtered.map(renderClaudeDivergence).join("") || `<p class="small muted">该类别下没有记录。</p>`}</div>
  </section>`;
}

function renderClaudeDivergence(d) {
  return `<article class="compare-item panel">
    <header class="compare-item-head">
      <div><div class="eyebrow">${esc(d.id)}</div><h2>${esc(d.topic)}</h2>
        <div class="row wrap small" style="gap:4px 10px;margin-top:4px">${(d.related || []).map((r) => /YH-|C-YH-/.test(r) ? linkifyRefs(r) : `<span class="mono faint">${esc(r)}</span>`).join(" ")}</div></div>
      <div class="row" style="gap:6px;flex-wrap:wrap">${d.source_tier ? `<span class="chip">${esc(d.source_tier)}</span>` : ""}${adjudicationChip(d.adjudication)}</div>
    </header>
    <div class="position-grid">
      <div class="position"><div class="row" style="gap:6px;align-items:center"><strong class="small">我方</strong><span class="ev ev-actual_data">规则库</span></div>
        <p class="small" style="margin:6px 0">${esc(d.mine?.claim || "")}</p>
        <div class="small">${(d.mine?.citations || []).map((x) => linkifyRefs(x)).join("<br>")}</div></div>
      <div class="position"><div class="row" style="gap:6px;align-items:center"><strong class="small">对方</strong><span class="ev ev-source_analysis">对照库</span></div>
        <p class="small" style="margin:6px 0">${esc(d.theirs?.claim || "")}</p>
        <div class="small faint">${esc(d.theirs?.source || "")}</div></div>
    </div>
    <div class="compare-grid-2" style="margin-top:12px">
      <div class="reason-block" style="border-top:0;margin-top:0;padding-top:0"><span class="section-label">同一输入</span><p class="small">${esc(d.same_input || "—")}</p></div>
      <div class="reason-block" style="border-top:0;margin-top:0;padding-top:0"><span class="section-label">不同输出</span><p class="small">${esc(d.different_output || "—")}</p></div>
    </div>
    <div class="reason-block"><span class="section-label">原因</span><p class="small">${esc(d.cause || "")}</p></div>
    <div class="reason-block decision"><span class="section-label">裁决与影响</span><p class="small">${esc(d.adjudication || "")}</p><p class="small muted">${esc(d.impact || "")}</p></div>
  </article>`;
}

function renderCompareCharts(c) {
  const charts = c.charts || [];
  const chart = charts.find((x) => x.id === state.compareChart) || charts[0];
  if (!chart) return `<div class="pending-box">尚未接入命盘对照。</div>`;
  const engines = chart.engines || [];
  const fieldKeys = [];
  for (const e of engines) for (const k of Object.keys(e.fields || {})) if (!fieldKeys.includes(k)) fieldKeys.push(k);
  return `
    <div class="row wrap" style="margin-bottom:12px">${charts.map((x) => `<button class="chip clickable ${x.id === chart.id ? "active" : ""}" data-compare-chart="${esc(x.id)}">${esc(x.id)} · ${esc(x.input.date)} ${esc(x.input.time)}</button>`).join("")}</div>
    <section class="panel">
      <div class="panel-head"><div class="panel-title">${esc(chart.id)} · ${esc(chart.input.date)} ${esc(chart.input.time)} ${esc(chart.input.sex)}</div><span class="panel-note">${esc(chart.note || "")}</span></div>
      <div class="compare-table-wrap"><table class="compare-table chart-table">
        <thead><tr><th>字段</th>${engines.map((e) => `<th><div>${esc(e.label)}</div><div style="margin-top:4px">${evidenceChip(e.evidence)}</div></th>`).join("")}</tr></thead>
        <tbody>
          <tr><td class="small muted">四柱</td>${engines.map((e) => `<td class="mono">${(e.pillars || []).map(esc).join(" ")}</td>`).join("")}</tr>
          ${fieldKeys.map((k) => `<tr><td class="small muted">${esc(k)}</td>${engines.map((e) => `<td class="small">${esc(e.fields?.[k] ?? "—")}</td>`).join("")}</tr>`).join("")}
        </tbody>
      </table></div>
    </section>
    <div class="compare-grid-2" style="margin-top:16px">
      <section class="panel"><div class="panel-head"><div class="panel-title">一致项</div><span class="panel-note">${(chart.agreements || []).length} 条</span></div>
        <div class="stack small">${(chart.agreements || []).map((x) => `<div>· ${esc(x)}</div>`).join("") || `<span class="muted">无。</span>`}</div></section>
      <section class="panel"><div class="panel-head"><div class="panel-title">未决</div><span class="panel-note">${(chart.unresolved || []).length} 条</span></div>
        <div class="stack small">${(chart.unresolved || []).map((x) => `<div>· ${esc(x)}</div>`).join("") || `<span class="muted">无。</span>`}</div></section>
    </div>
    <section class="panel" style="margin-top:16px">
      <div class="panel-head"><div class="panel-title">分歧定位</div><span class="panel-note">展示条件与依据，不裁决</span></div>
      <div class="stack">${(chart.divergences || []).map((d) => `
        <div class="divergence">
          <div class="row" style="gap:8px;align-items:center"><strong class="small">${esc(d.field)}</strong>${kindChip(d.kind)}${compareStatusChip(d.status)}</div>
          <div class="div-values">${Object.entries(d.values || {}).map(([k, v]) => `<span><em>${esc(k)}</em>${esc(v)}</span>`).join("")}</div>
          <p class="small" style="margin:6px 0 0"><span class="faint">原因：</span>${esc(d.cause)}</p>
          ${d.condition ? `<p class="small faint" style="margin:2px 0 0">条件：${esc(d.condition)}</p>` : ""}
        </div>`).join("")}</div>
    </section>`;
}

function renderCompareVersions(c) {
  const v = c.versions || {};
  const cur = v.current || {};
  const st = state.stats || {};
  const research = st.research || {};
  const researched = research.studied ?? Object.entries(research.by_status || {})
    .filter(([k]) => ["已算法化", "部分算法化", "已研究"].includes(k))
    .reduce((n, [, val]) => n + val, 0);
  const ws = st.workspace || null;
  const rows = [
    ["引擎", "yuanhai（main 同目录）"],
    ["版本", st.engine?.version || cur.version || "—"],
    ["KB 批次", st.engine?.kb_batch || cur.kb_batch || "—"],
    ["协议", st.protocol?.version ? `DeepSeek 接口协议 ${st.protocol.version}` : (cur.protocol || "—")],
    ["数据来源", ws ? `本地 main · ${ws.branch || "—"} ${ws.commit || "—"}${ws.dirty ? " · 开发态" : ""}` : "本地 main"],
    ["工作区", ws?.dirty ? "有未提交改动" : "已提交/干净"],
    ["规则", st.engine?.rules ?? cur.rules ?? "—"],
    ["研究层算法", research.algorithms ?? cur.algorithms ?? "—"],
    ["原典命例", research.cases ?? cur.cases ?? "—"],
    ["研究条目", research.chapters ? `${researched}/${research.chapters}` : (cur.researched && cur.research_chapters ? `${cur.researched}/${cur.research_chapters}` : "—")],
  ];
  return `
    <section class="panel">
      <div class="panel-head"><div class="panel-title">当前版本指纹</div><span class="panel-note">数字取自当前数据源与引擎</span></div>
      <div class="kv-grid" style="margin-top:8px">
        ${rows.map(([k, val]) => `<div><span>${esc(k)}</span><strong>${esc(val)}</strong></div>`).join("")}
      </div>
      ${research.integrity?.degraded ? `<p class="small" style="margin:8px 0 0">KB 完整性：${(research.integrity.errors || []).map(esc).join("、")} 未载入；以上计数仅按已解析数据。</p>` : ""}
      ${research.coverage && research.coverage.consistent === false ? `<p class="small" style="margin:6px 0 0">覆盖口径滞后：coverage 声明 ${esc(research.coverage.declared_studied ?? "—")} 已研究 / ${esc(research.coverage.declared_passages ?? "—")} 记录 / ${esc(research.coverage.declared_algorithms ?? "—")} 算法，实际 ${esc(research.studied ?? "—")} / ${esc(research.passages ?? "—")} / ${esc(research.algorithms ?? "—")}；页面以实际数据为准。</p>` : ""}
    </section>
    <section class="panel" style="margin-top:16px">
      <div class="panel-head"><div class="panel-title">版本快照与算法变化</div><span class="panel-note">${(v.snapshots || []).length} 快照 · ${(v.changes || []).length} 变化</span></div>
      ${(v.snapshots || []).length || (v.changes || []).length ? `
        <div class="compare-table-wrap"><table class="compare-table"><thead><tr><th>版本</th><th>算法/规则</th><th>变化</th><th>证据</th></tr></thead><tbody>
          ${(v.changes || []).map((x) => `<tr><td class="mono small">${esc(x.version || "—")}</td><td class="small">${esc(x.algorithm || x.rule || "—")}</td><td class="small">${esc(x.change || "—")}</td><td>${evidenceChip(x.evidence || "pending")}</td></tr>`).join("")}
        </tbody></table></div>` : `<div class="pending-box"><strong>尚无版本化变更记录。</strong> ${esc(v.note || "")}</div>`}
    </section>
    <section class="panel" style="margin-top:16px">
      <div class="panel-head"><div class="panel-title">对照研究未决清单</div><span class="panel-note">${(c.unresolved || []).length} 条</span></div>
      <div class="stack small">${(c.unresolved || []).map((x) => `<div class="unresolved-line">· ${esc(x)}</div>`).join("") || `<span class="muted">无。</span>`}</div>
    </section>
    ${renderEvidenceLegend(c)}`;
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
  $("#inspector-eyebrow").textContent = { knowledge: "知识库", rule: "规则执行", algorithm: "算法", example: "命例", passage: "原典引证", edition: "底本与校勘" }[kind] || "详情";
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
