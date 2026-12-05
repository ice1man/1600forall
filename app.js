'use strict';

/* ================================================================
   1600 for All — SAT practice PWA
   Data: data/questions.json (built by tools/build.py)
   Storage: localStorage only (nothing leaves the device)
   ================================================================ */

const STORE = 'sat1600.v1';
const APP_VERSION = '5';
const REPORT_EMAIL = 'info+sat@icecubelabs.xyz';
const SESSION_KEY = 'sat1600.session';

const DOMAINS = {
  rw: ['Craft and Structure', 'Information and Ideas', 'Standard English Conventions', 'Expression of Ideas'],
  math: ['Algebra', 'Advanced Math', 'Problem-Solving and Data Analysis', 'Geometry and Trigonometry'],
};
const SECTION_NAME = { rw: 'Reading & Writing', math: 'Math' };
const DIFF_NAME = { 1: 'Easy', 2: 'Medium', 3: 'Hard' };
// Approximate per-module domain mix on the digital SAT
const MODULE_MIX = {
  rw: { 'Craft and Structure': 8, 'Information and Ideas': 7, 'Standard English Conventions': 7, 'Expression of Ideas': 5 },
  math: { 'Algebra': 8, 'Advanced Math': 8, 'Problem-Solving and Data Analysis': 3, 'Geometry and Trigonometry': 3 },
};
const MODULE_TIME = { rw: 32 * 60, math: 35 * 60 };

let Q = [];
let byId = {};
let state = loadState();
let session = loadJSON(SESSION_KEY);
let timerHandle = null;
let deferredInstall = null;
const builder = { section: 'rw', domains: [], diffs: [], source: 'all', count: 10 };

const $ = (s, el = document) => el.querySelector(s);
const app = $('#app');
const topRight = $('#topbar-right');

/* ---------------- storage ---------------- */
function loadJSON(key) { try { return JSON.parse(localStorage.getItem(key)); } catch { return null; } }
function loadState() {
  const s = loadJSON(STORE) || {};
  return { h: s.h || {}, b: s.b || [], days: s.days || {} };
}
function save() { localStorage.setItem(STORE, JSON.stringify(state)); }
function saveSession() {
  if (session) localStorage.setItem(SESSION_KEY, JSON.stringify(session));
  else localStorage.removeItem(SESSION_KEY);
}
function today(d = new Date()) {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}
function record(id, ok) {
  const h = state.h[id] || { n: 0, c: 0 };
  h.n += 1; h.c += ok ? 1 : 0; h.last = ok ? 1 : 0; h.t = Date.now();
  state.h[id] = h;
  const d = today();
  state.days[d] = (state.days[d] || 0) + 1;
  save();
}
function isBookmarked(id) { return state.b.includes(id); }
function toggleBookmark(id) {
  state.b = isBookmarked(id) ? state.b.filter(x => x !== id) : [...state.b, id];
  save();
  toast(isBookmarked(id) ? 'Saved — find it under “Saved for later” on the home screen' : 'Removed from Saved for later');
}

/* ---------------- stats ---------------- */
function totals(filter = () => true) {
  let seen = 0, n = 0, c = 0, total = 0, right = 0, wrong = 0;
  for (const q of Q) {
    if (!filter(q)) continue;
    total++;
    const h = state.h[q.id];
    if (h) { seen++; n += h.n; c += h.c; if (h.last) right++; else wrong++; }
  }
  return { seen, total, acc: n ? Math.round((100 * c) / n) : null, right, wrong };
}
function streak() {
  let d = new Date(), count = 0;
  if (!state.days[today(d)]) d.setDate(d.getDate() - 1);
  while (state.days[today(d)]) { count++; d.setDate(d.getDate() - 1); }
  return count;
}
function missedIds() { return Q.filter(q => state.h[q.id] && !state.h[q.id].last).map(q => q.id); }

/* ---------------- selection ---------------- */
function shuffle(a) {
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
// Unseen first, then previously missed, then oldest-correct.
function prioritize(qs) {
  const rank = q => {
    const h = state.h[q.id];
    if (!h) return [0, Math.random()];
    if (!h.last) return [1, Math.random()];
    return [2, h.t || 0];
  };
  return qs.map(q => [rank(q), q]).sort((a, b) => a[0][0] - b[0][0] || a[0][1] - b[0][1]).map(x => x[1]);
}
function poolFor(opts) {
  return Q.filter(q =>
    (!opts.section || q.section === opts.section) &&
    (!opts.domains || !opts.domains.length || opts.domains.includes(q.domain)) &&
    (!opts.diffs || !opts.diffs.length || opts.diffs.includes(q.difficulty)) &&
    (opts.source !== 'new' || !state.h[q.id]) &&
    (opts.source !== 'missed' || (state.h[q.id] && !state.h[q.id].last)) &&
    (opts.source !== 'bookmarked' || isBookmarked(q.id)));
}
function pick(opts, count) { return prioritize(poolFor(opts)).slice(0, count).map(q => q.id); }
function buildModule(section) {
  const ids = [];
  for (const [domain, n] of Object.entries(MODULE_MIX[section])) {
    ids.push(...pick({ section, domains: [domain] }, n));
  }
  const qs = ids.map(id => byId[id]);
  if (section === 'rw') {
    const order = DOMAINS.rw;
    qs.sort((a, b) => order.indexOf(a.domain) - order.indexOf(b.domain) || a.skill.localeCompare(b.skill));
  } else {
    qs.sort((a, b) => a.difficulty - b.difficulty || Math.random() - 0.5);
  }
  return qs.map(q => q.id);
}

/* ---------------- sessions ---------------- */
function startSession({ title, ids, timed = false, limit = 0 }) {
  if (!ids.length) { toast('No questions match those filters yet.'); return; }
  session = { title, ids, i: 0, ans: {}, struck: {}, flags: [], timed, limit, started: Date.now(), done: false, review: false };
  saveSession();
  go('practice');
}
function currentQ() { return byId[session.ids[session.i]]; }
function elapsed() { return Math.floor(((session.finished || Date.now()) - session.started) / 1000); }
function remaining() { return Math.max(0, session.limit - elapsed()); }
function fmtTime(s) { const m = Math.floor(s / 60); return `${m}:${String(s % 60).padStart(2, '0')}`; }

function finishSession() {
  if (!session.done) {
    for (const id of session.ids) {
      const a = session.ans[id];
      if (hasAns(id) && !a.checked) { a.ok = isCorrect(byId[id], a.v); a.checked = true; record(id, a.ok); }
    }
  }
  session.done = true;
  session.summary = false;
  session.finished = session.finished || Date.now();
  saveSession();
  go('results');
}

/* ---------------- answer checking ---------------- */
function parseNum(s) {
  s = String(s).trim().replace(/[−–]/g, '-').replace(/\s+/g, '');
  if (!s) return null;
  const frac = s.match(/^(-?\d*\.?\d+)\/(-?\d*\.?\d+)$/);
  if (frac) { const d = Number(frac[2]); return d ? Number(frac[1]) / d : null; }
  if (/^-?(\d+\.?\d*|\.\d+)$/.test(s)) return Number(s);
  return null;
}
function isCorrect(q, v) {
  if (q.type === 'mc') return v === q.answer;
  const u = parseNum(v), t = parseNum(q.answer);
  if (u === null || t === null) return false;
  if (Math.abs(u - t) < 1e-9) return true;
  // Non-terminating answers (e.g. 2/3) accept truncated or rounded decimals like .6666 / .6667
  const terminating = Math.abs(t * 10000 - Math.round(t * 10000)) < 1e-6;
  const digits = String(v).replace(/[^0-9.]/g, '').replace(/^0+(?=\.)/, '');
  return !terminating && !String(v).includes('/') && digits.length >= 4 && Math.abs(u - t) < 0.0011;
}
function answerText(q) {
  if (q.type === 'mc') return `${'ABCD'[q.answer]}`;
  const t = parseNum(q.answer);
  let s = q.answer.replace('-', '−');
  if (q.answer.includes('/')) {
    const dec = Math.abs(t * 10000 - Math.round(t * 10000)) < 1e-6 ? String(+t.toFixed(4)) : t.toFixed(4) + '…';
    s += ` (or ${dec.replace('-', '−')})`;
  }
  return s;
}

/* ---------------- rendering helpers ---------------- */
function esc(s) { return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]); }
function toast(msg) {
  const t = $('#toast');
  t.textContent = msg; t.classList.add('show');
  clearTimeout(toast.h); toast.h = setTimeout(() => t.classList.remove('show'), 1800);
}
function go(view) {
  if (location.hash !== '#' + view) location.hash = view; else render();
}
function setTop(html) { topRight.innerHTML = html; }
function stopTimer() { clearInterval(timerHandle); timerHandle = null; }
function plain(html) { const d = document.createElement('div'); d.innerHTML = html.replace(/<br\s*\/?>/g, ' '); d.querySelectorAll('table').forEach(t => t.remove()); return d.textContent; }

function render() {
  stopTimer();
  const view = location.hash.slice(1) || 'home';
  if (!Q.length) return;
  if (view === 'practice' && session && !session.done) return session.summary ? renderSummary() : renderQuestion();
  if (view === 'review' && session && session.done) return renderQuestion();
  if (view === 'results' && session && session.done) return renderResults();
  if (view !== 'home') { history.replaceState(null, '', '#home'); }
  renderHome();
}

/* ---------------- home ---------------- */
function renderHome() {
  setTop('');
  document.title = '1600 for All · SAT Practice';
  const all = totals();
  const st = streak();
  const missed = missedIds().length;
  const resume = session && !session.done ? `
    <button class="card resume" data-act="resume" style="width:100%;text-align:left">
      <div style="flex:1"><b>Continue “${esc(session.title)}”</b>
      <div class="small muted">Question ${session.i + 1} of ${session.ids.length}${session.timed ? ' · timed' : ''}</div></div>
      <span aria-hidden="true">→</span>
    </button>` : '';

  app.innerHTML = `
    <section class="card hero">
      <div>
        <h1>SAT practice, anywhere.</h1>
        <p>${Q.length} original questions across all 8 digital SAT content domains, with an explanation for every answer.</p>
      </div>
      <div class="stats">
        <div class="stat"><b>${all.seen}</b><span>answered</span></div>
        <div class="stat"><b>${all.acc === null ? '—' : all.acc + '%'}</b><span>accuracy</span></div>
        <div class="stat"><b>${st}</b><span>day streak</span></div>
      </div>
    </section>
    ${resume}

    <h2>Quick start</h2>
    <div class="quick">
      <button class="btn tag-mix full" data-act="quick" data-section="">Mixed set<small>10 questions · both sections</small></button>
      <button class="btn tag-rw" data-act="quick" data-section="rw">Reading &amp; Writing<small>10 questions</small></button>
      <button class="btn tag-math" data-act="quick" data-section="math">Math<small>10 questions</small></button>
      <button class="btn tag-rw" data-act="module" data-section="rw">Timed R&amp;W module<small>27 questions · 32 min</small></button>
      <button class="btn tag-math" data-act="module" data-section="math">Timed Math module<small>22 questions · 35 min</small></button>
      <button class="btn" data-act="missed" ${missed ? '' : 'disabled'}>Review mistakes<small>${missed} to retry</small></button>
      <button class="btn" data-act="bookmarks" ${state.b.length ? '' : 'disabled'}>Saved for later<small>${state.b.length} question${state.b.length === 1 ? '' : 's'}</small></button>
    </div>

    <h2>Build a set</h2>
    <div class="card" id="builder">${builderHTML()}</div>

    <h2>Your progress</h2>
    <div class="card">${progressHTML()}</div>

    ${installHTML()}

    <div class="foot">
      <p><b>About the test.</b> The digital SAT has two sections, each split into two adaptive modules: Reading &amp; Writing
      (54 questions, 64 minutes) and Math (44 questions, 70 minutes; a calculator is allowed throughout). Each section is scored
      200–800 for a total of 400–1600. About a quarter of Math questions are student-produced responses, where you type your answer.</p>
      <p>All questions here are original practice items written in the style of the digital SAT. Passages, researchers and studies
      are written for practice and may be fictional. Not affiliated with or endorsed by College Board. Progress is stored only on this device.</p>
      <p><button class="btn ghost danger" data-act="reset">Reset my progress</button></p>
    </div>`;
}

function builderHTML() {
  const b = builder;
  const chip = (act, val, label, on) => `<button class="chip" data-act="${act}" data-val="${val}" aria-pressed="${on}">${label}</button>`;
  const pool = poolFor(b).length;
  return `
    <div class="field"><span class="label">Section</span><div class="chips">
      ${chip('b-section', 'rw', 'Reading &amp; Writing', b.section === 'rw')}${chip('b-section', 'math', 'Math', b.section === 'math')}
    </div></div>
    <div class="field"><span class="label">Domains <span class="muted small">(none selected = all)</span></span><div class="chips">
      ${DOMAINS[b.section].map(d => chip('b-domain', d, d, b.domains.includes(d))).join('')}
    </div></div>
    <div class="field"><span class="label">Difficulty</span><div class="chips">
      ${[1, 2, 3].map(d => chip('b-diff', d, DIFF_NAME[d], b.diffs.includes(d))).join('')}
    </div></div>
    <div class="field"><span class="label">Questions</span><div class="chips">
      ${[['all', 'Any'], ['new', 'Unseen'], ['missed', 'Missed'], ['bookmarked', 'Saved']].map(([v, l]) => chip('b-source', v, l, b.source === v)).join('')}
    </div></div>
    <div class="field"><span class="label">How many</span><div class="chips">
      ${[5, 10, 20, 40].map(n => chip('b-count', n, n, b.count === n)).join('')}
    </div></div>
    <div class="row"><span class="pool-count">${pool} question${pool === 1 ? '' : 's'} match</span><span class="spacer"></span>
      <button class="btn primary" data-act="b-start" ${pool ? '' : 'disabled'}>Start ${Math.min(pool, b.count) || ''}</button></div>`;
}

function progressHTML() {
  return ['rw', 'math'].map(sec => `
    <div style="margin-bottom:6px"><b>${SECTION_NAME[sec]}</b></div>
    ${DOMAINS[sec].map(d => {
      const t = totals(q => q.domain === d);
      const g = (100 * t.right) / t.total, r = (100 * t.wrong) / t.total;
      return `<div class="domain">
        <div class="domain-head"><span>${d}</span><span>${t.seen}/${t.total} seen${t.acc === null ? '' : ` · ${t.acc}% correct`}</span></div>
        <div class="bar" role="img" aria-label="${t.right} correct, ${t.wrong} missed of ${t.total}"><i class="g" style="width:${g}%"></i><i class="r" style="width:${r}%"></i></div>
        <button data-act="domain" data-domain="${d}" data-section="${sec}">Practice 10 →</button>
      </div>`;
    }).join('')}`).join('<div style="height:14px"></div>');
}

function installHTML() {
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  if (standalone) return '';
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const how = ios
    ? 'In Safari, tap the <b>Share</b> button, then <b>Add to Home Screen</b>.'
    : deferredInstall
      ? 'Install it like an app. It works offline, too.'
      : 'In your browser menu, choose <b>Install app</b> or <b>Add to Home screen</b>.';
  return `<h2>Put it on your phone</h2>
    <div class="card install">
      <img src="icons/icon-192.png" alt="">
      <div style="flex:1"><b>Add 1600 for All to your home screen</b><p>${how}</p>
      ${deferredInstall ? '<div style="margin-top:10px"><button class="btn amber" data-act="install">Install app</button></div>' : ''}</div>
    </div>`;
}

/* ---------------- question view ---------------- */
function renderQuestion() {
  stopTimer();
  const q = currentQ();
  const s = session;
  const a = s.ans[q.id] || {};
  const reviewing = s.done;
  const showResult = reviewing || (!s.timed && a.checked);
  const n = s.ids.length;
  document.title = `Q${s.i + 1}/${n} · 1600 for All`;

  if (s.timed && !reviewing) {
    setTop(`<span class="timer" id="timer">${fmtTime(remaining())}</span><button class="icon-btn" data-act="exit">Exit</button>`);
    timerHandle = setInterval(tick, 1000);
  } else {
    setTop(`<button class="icon-btn" data-act="${reviewing ? 'to-results' : 'exit'}">${reviewing ? 'Results' : 'Exit'}</button>`);
  }

  const struck = s.struck[q.id] || [];
  const letters = 'ABCD';
  let body;
  if (q.type === 'mc') {
    body = `<div class="choices" role="radiogroup" aria-label="Answer choices">${q.choices.map((c, i) => {
      let cls = '';
      if (showResult) { if (i === q.answer) cls = 'correct'; else if (i === a.v) cls = 'wrong'; }
      else if (i === a.v) cls = 'selected';
      if (struck.includes(i) && !showResult) cls += ' struck';
      return `<div class="choice-row">
        <button class="choice ${cls}" data-act="choose" data-i="${i}" role="radio" aria-checked="${i === a.v}" ${showResult ? 'disabled' : ''}>
          <span class="letter">${letters[i]}</span><span class="text">${c}</span></button>
        ${showResult ? '' : `<button class="strike" data-act="strike" data-i="${i}" aria-pressed="${struck.includes(i)}" aria-label="Cross out choice ${letters[i]}" title="Cross out">${letters[i]}̶</button>`}
      </div>`;
    }).join('')}</div>`;
  } else {
    const cls = showResult ? (a.ok ? 'correct' : 'wrong') : '';
    body = `<div class="spr">
      <label for="spr" class="small muted">Type your answer. Fractions like 3/4 and decimals like .75 are both fine.</label>
      <input id="spr" class="${cls}" inputmode="text" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="7"
        placeholder="Answer" ${showResult ? 'disabled' : ''}>
    </div>`;
  }

  let feedback = '';
  if (showResult) {
    const answered = a.v !== undefined && a.v !== '';
    const ok = answered && isCorrect(q, a.v);
    const correctLabel = q.type === 'mc' ? 'ABCD'[q.answer] : null;
    const cmp = (cls, label, html) => `<div class="cmp ${cls}"><span class="lbl">${label}</span><span class="val">${html}</span></div>`;
    const mcText = i => `<b>${'ABCD'[i]}</b>&nbsp; ${q.choices[i]}`;
    let compare = '';
    if (!ok) {
      const yours = !answered ? '<i>No answer</i>'
        : q.type === 'mc' ? mcText(a.v) : `<b>${esc(String(a.v))}</b>`;
      const right = q.type === 'mc' ? mcText(q.answer) : `<b>${answerText(q)}</b>`;
      compare = `<div class="compare">${cmp('bad', 'Your answer', yours)}${cmp('good', 'Correct answer', right)}</div>`;
    }
    const head = ok ? 'Correct!' : !answered ? 'Not answered' : 'Not quite';
    const why = ok ? 'Why it’s right' : correctLabel ? `Why ${correctLabel} is correct` : 'How to solve it';
    feedback = `<div class="feedback ${ok ? 'good' : 'bad'}" id="feedback">
      <h3>${head}</h3>
      ${compare}
      <div class="why">${why}</div>
      <div class="expl">${q.explanation}</div>
      ${!ok && !s.done ? '<p class="small muted" style="margin:12px 0 0">Added to <b>Review mistakes</b> so you can try it again later.</p>' : ''}
    </div>`;
  }

  const flagged = s.flags.includes(q.id);
  const pct = ((s.i + (showResult ? 1 : 0)) / n) * 100;
  app.innerHTML = `
    <div class="progress"><i style="width:${pct}%"></i></div>
    <div class="qmeta">
      <span class="pill ${q.section}">${SECTION_NAME[q.section]}</span>
      <span>${q.domain} · ${q.skill}</span>
      <span class="diff" title="${DIFF_NAME[q.difficulty]}">${'●'.repeat(q.difficulty)}${'○'.repeat(3 - q.difficulty)}</span>
      <span class="spacer"></span><span class="qid" title="Question ID">${q.id}</span><span><b>${s.i + 1}</b> / ${n}</span>
    </div>
    <article class="${q.section === 'math' ? 'math-q' : 'rw-q'}">
      ${q.passage ? `<div class="passage card">${q.passage}</div>` : ''}
      <div class="prompt">${wrapTables(q.prompt)}</div>
      ${body}
    </article>
    ${feedback}
    <div class="qtools">
      ${!reviewing ? `<button class="tool" data-act="flag" aria-pressed="${flagged}" title="Come back to this before you finish the set">${flagged ? '⚑ Marked for review' : '⚐ Mark for review'}</button>` : ''}
      <button class="tool" data-act="bookmark" aria-pressed="${isBookmarked(q.id)}" title="Keep this question in your Saved list for another day">${isBookmarked(q.id) ? '★ Saved for later' : '☆ Save for later'}</button>
      ${q.section === 'math' ? '<a class="tool" href="https://www.desmos.com/calculator" target="_blank" rel="noopener">Desmos calculator ↗</a>' : ''}
      <button class="tool" data-act="toggle-nav" aria-pressed="${!!s.showNav}">☷ All questions</button>
      <a class="tool" href="${reportLink(q)}" title="Email us about a mistake in this question">Report a problem</a>
    </div>
    <div id="navwrap" ${s.showNav ? '' : 'hidden'} style="margin-top:14px">${navHTML()}</div>
    <div class="actionbar"><div class="actionbar-inner">${actionsHTML(q, a, showResult)}</div></div>`;

  const input = $('#spr');
  if (input) {
    input.value = a.v || '';
    input.addEventListener('input', () => {
      session.ans[q.id] = { ...(session.ans[q.id] || {}), v: input.value.trim() };
      saveSession();
      const chk = $('[data-act="check"]');
      if (chk) chk.disabled = !input.value.trim();
      updateNav();
    });
    input.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); primaryAction(); } });
  }
  window.scrollTo(0, 0);
}

function wrapTables(html) { return html.replace(/<table/g, '<div class="table-wrap"><table').replace(/<\/table>/g, '</table></div>'); }

function actionsHTML(q, a, showResult) {
  const s = session;
  const last = s.i === s.ids.length - 1;
  const back = `<button class="btn narrow" data-act="prev" ${s.i ? '' : 'disabled'} aria-label="Previous question">←</button>`;
  if (s.done) {
    return `${back}
      <button class="btn" data-act="to-results">Results</button>
      <button class="btn primary narrow" data-act="next" ${last ? 'disabled' : ''} aria-label="Next question">→</button>`;
  }
  const finish = `<button class="btn amber" data-act="finish">${s.timed ? 'Finish module' : 'Finish set'}</button>`;
  if (s.timed) {
    return `${back}${last ? finish : '<button class="btn primary" data-act="next">Next →</button>'}`;
  }
  const has = a.v !== undefined && a.v !== '';
  const fwd = last
    ? `<button class="btn narrow" data-act="finish" aria-label="Finish set">Finish</button>`
    : `<button class="btn narrow" data-act="next" aria-label="Skip to next question">Skip →</button>`;
  if (!showResult) {
    return `${back}<button class="btn primary" data-act="check" ${has ? '' : 'disabled'}>Check answer</button>${fwd}`;
  }
  return `${back}${last ? finish : '<button class="btn primary" data-act="next">Next question →</button>'}`;
}

function hasAns(id) { const a = session.ans[id]; return !!a && a.v !== undefined && a.v !== ''; }

function navHTML() {
  const s = session;
  return `<div class="card"><div class="nav-grid">${s.ids.map((id, i) => {
    const a = s.ans[id];
    let cls = '';
    const shown = s.done || (!s.timed && a && a.checked);
    if (shown) cls = hasAns(id) ? (isCorrect(byId[id], a.v) ? 'good' : 'bad') : '';
    else if (hasAns(id)) cls = 'answered';
    if (i === s.i) cls += ' current';
    if (s.flags.includes(id)) cls += ' flagged';
    return `<button class="${cls}" data-act="jump" data-i="${i}" aria-label="Question ${i + 1}">${i + 1}</button>`;
  }).join('')}</div>
  ${!s.done ? `<p class="small muted" style="margin:12px 0 0">${s.ids.filter(hasAns).length} of ${s.ids.length} answered. An orange dot means marked for review. Tap a number to jump to it.</p>` : ''}</div>`;
}
function updateNav() { const w = $('#navwrap'); if (w && !w.hidden) w.innerHTML = navHTML(); }

function tick() {
  const el = $('#timer');
  const r = remaining();
  if (el) { el.textContent = fmtTime(r); el.classList.toggle('low', r <= 300); }
  if (r <= 0) { stopTimer(); toast("Time's up!"); finishSession(); }
}

function primaryAction() {
  const btn = $('.actionbar .btn.primary:not(:disabled), .actionbar .btn.amber:not(:disabled)');
  if (btn) btn.click();
}

/* ---------------- reporting ---------------- */
function reportLink(q) {
  const a = (session && session.ans[q.id]) || {};
  const letters = 'ABCD';
  const yours = a.v === undefined || a.v === '' ? '(none)' : q.type === 'mc' ? letters[a.v] + ') ' + plain(q.choices[a.v]) : String(a.v);
  const lines = [
    'What is wrong with this question? (describe below)',
    '',
    '',
    '',
    '---- question info (please keep) ----',
    `ID: ${q.id}`,
    `Section: ${SECTION_NAME[q.section]} / ${q.domain} / ${q.skill}`,
    `Difficulty: ${DIFF_NAME[q.difficulty]}`,
  ];
  if (q.passage) lines.push(`Passage: ${clip(plain(q.passage), 300)}`);
  lines.push(`Question: ${clip(plain(q.prompt), 300)}`);
  if (q.type === 'mc') q.choices.forEach((c, i) => lines.push(`${letters[i]}) ${clip(plain(c), 120)}`));
  lines.push(`Listed answer: ${q.type === 'mc' ? letters[q.answer] : q.answer}`);
  lines.push(`My answer: ${yours}`);
  lines.push(`App version: ${APP_VERSION} · ${location.href.split('#')[0]}`);
  const subject = `SAT question report: ${q.id}`;
  return `mailto:${REPORT_EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(lines.join('\n'))}`;
}
function clip(s, n) { s = s.replace(/\s+/g, ' ').trim(); return s.length > n ? s.slice(0, n - 1) + '…' : s; }

/* ---------------- before-you-finish summary ---------------- */
function renderSummary() {
  stopTimer();
  const s = session;
  if (s.timed) {
    setTop(`<span class="timer" id="timer">${fmtTime(remaining())}</span><button class="icon-btn" data-act="exit">Exit</button>`);
    timerHandle = setInterval(tick, 1000);
  } else setTop('<button class="icon-btn" data-act="exit">Exit</button>');
  document.title = 'Before you finish · 1600 for All';
  const unanswered = s.ids.map((id, i) => [id, i]).filter(([id]) => !hasAns(id));
  const flagged = s.ids.map((id, i) => [id, i]).filter(([id]) => s.flags.includes(id));
  const unchecked = s.timed ? [] : s.ids.map((id, i) => [id, i]).filter(([id]) => hasAns(id) && !s.ans[id].checked);
  const list = (items, label, note) => items.length ? `
    <div class="field"><span class="label">${label} <span class="muted small">(${items.length})</span></span>
    ${note ? `<span class="small muted">${note}</span>` : ''}
    <div class="chips">${items.map(([id, i]) => `<button class="chip" data-act="jump" data-i="${i}">Question ${i + 1}</button>`).join('')}</div></div>` : '';
  app.innerHTML = `
    <div class="card">
      <h1 style="font-size:26px;margin-bottom:6px">Before you finish</h1>
      <p class="muted" style="margin:0 0 18px">${s.ids.filter(hasAns).length} of ${s.ids.length} answered. Tap a question to go back to it.</p>
      ${list(flagged, '⚑ Marked for review', '')}
      ${list(unanswered, 'Not answered yet', s.timed ? 'Unanswered questions count as wrong, and there’s no penalty for guessing.' : 'These will show as skipped.')}
      ${list(unchecked, 'Answered but not checked', 'These will be graded when you finish.')}
    </div>
    <h2>All questions</h2>
    ${navHTML()}
    <div class="actionbar"><div class="actionbar-inner">
      <button class="btn" data-act="keep-working">Keep working</button>
      <button class="btn amber" data-act="finish">${s.timed ? 'Submit module' : 'Finish & see results'}</button>
    </div></div>`;
  window.scrollTo(0, 0);
}

/* ---------------- results ---------------- */
function renderResults() {
  setTop('');
  document.title = 'Results · 1600 for All';
  const s = session;
  let right = 0, answered = 0;
  const byDomain = {};
  for (const id of s.ids) {
    const q = byId[id], a = s.ans[id];
    const has = a && a.v !== undefined && a.v !== '';
    const ok = has && isCorrect(q, a.v);
    if (has) answered++;
    if (ok) right++;
    const d = (byDomain[q.domain] ||= { n: 0, c: 0 });
    d.n++; if (ok) d.c++;
  }
  const n = s.ids.length;
  const pct = Math.round((100 * right) / n);
  const msg = pct >= 90 ? 'Outstanding work.' : pct >= 70 ? 'Solid — review the misses below.' : pct >= 50 ? 'Good practice. The explanations are where the points are.' : 'Every miss is a lesson. Review them below.';
  app.innerHTML = `
    <div class="card score">
      <div class="muted small">${esc(s.title)}</div>
      <div class="big">${right}/${n}</div>
      <p><b>${pct}% correct</b> · ${fmtTime(elapsed())}${s.timed && answered < n ? ` · ${n - answered} unanswered` : ''}</p>
      <p class="muted">${msg}</p>
    </div>
    <h2>By domain</h2>
    <div class="card">${Object.entries(byDomain).map(([d, v]) => `
      <div class="domain"><div class="domain-head"><span>${d}</span><span>${v.c}/${v.n}</span></div>
      <div class="bar"><i class="g" style="width:${(100 * v.c) / v.n}%"></i><i class="r" style="width:${(100 * (v.n - v.c)) / v.n}%"></i></div></div>`).join('')}
    </div>
    <h2>Review</h2>
    ${s.ids.map((id, i) => {
      const q = byId[id], a = s.ans[id];
      const has = a && a.v !== undefined && a.v !== '';
      const cls = !has ? 'skip' : isCorrect(q, a.v) ? 'good' : 'bad';
      return `<button class="review-item" data-act="review" data-i="${i}"><span class="dot ${cls}"></span>
        <span class="small muted">${i + 1}</span><span class="txt">${esc(plain(q.prompt).slice(0, 140))}</span><span aria-hidden="true">›</span></button>`;
    }).join('')}
    <div class="actionbar"><div class="actionbar-inner">
      <button class="btn" data-act="home">Home</button>
      <button class="btn primary" data-act="again">New set like this</button>
    </div></div>`;
  window.scrollTo(0, 0);
}

/* ---------------- events ---------------- */
app.addEventListener('click', e => {
  const el = e.target.closest('[data-act]');
  if (!el) return;
  handle(el.dataset.act, el);
});
topRight.addEventListener('click', e => {
  const el = e.target.closest('[data-act]');
  if (el) handle(el.dataset.act, el);
});
document.querySelector('.brand').addEventListener('click', () => {
  if (session && !session.done && (location.hash === '#practice')) { handle('exit'); return; }
  go('home');
});

function handle(act, el) {
  const s = session;
  switch (act) {
    case 'quick': {
      const sec = el.dataset.section || null;
      return startSession({ title: sec ? `${SECTION_NAME[sec]} · quick set` : 'Mixed quick set', ids: shuffle(pick({ section: sec }, 10)) });
    }
    case 'module': {
      const sec = el.dataset.section;
      return startSession({ title: `Timed ${SECTION_NAME[sec]} module`, ids: buildModule(sec), timed: true, limit: MODULE_TIME[sec] });
    }
    case 'missed': return startSession({ title: 'Review mistakes', ids: shuffle(missedIds()).slice(0, 20) });
    case 'bookmarks': return startSession({ title: 'Saved for later', ids: shuffle([...state.b].filter(id => byId[id])).slice(0, 40) });
    case 'domain': return startSession({ title: el.dataset.domain, ids: shuffle(pick({ section: el.dataset.section, domains: [el.dataset.domain] }, 10)) });
    case 'resume': return go('practice');
    case 'reset':
      if (confirm('Erase all progress, bookmarks and streaks on this device?')) {
        state = { h: {}, b: [], days: {} }; save(); session = null; saveSession(); renderHome(); toast('Progress reset');
      }
      return;
    case 'install':
      if (deferredInstall) { deferredInstall.prompt(); deferredInstall.userChoice.finally(() => { deferredInstall = null; renderHome(); }); }
      return;

    // builder
    case 'b-section': builder.section = el.dataset.val; builder.domains = []; break;
    case 'b-domain': { const d = el.dataset.val; builder.domains = builder.domains.includes(d) ? builder.domains.filter(x => x !== d) : [...builder.domains, d]; break; }
    case 'b-diff': { const d = +el.dataset.val; builder.diffs = builder.diffs.includes(d) ? builder.diffs.filter(x => x !== d) : [...builder.diffs, d]; break; }
    case 'b-source': builder.source = el.dataset.val; break;
    case 'b-count': builder.count = +el.dataset.val; break;
    case 'b-start': {
      const parts = [SECTION_NAME[builder.section]];
      if (builder.domains.length === 1) parts.push(builder.domains[0]);
      return startSession({ title: parts.join(' · '), ids: shuffle(pick(builder, builder.count)) });
    }

    // question
    case 'choose': {
      const q = currentQ(); const i = +el.dataset.i;
      s.ans[q.id] = { ...(s.ans[q.id] || {}), v: i };
      saveSession(); return renderQuestion();
    }
    case 'strike': {
      const q = currentQ(); const i = +el.dataset.i;
      const st = s.struck[q.id] || [];
      s.struck[q.id] = st.includes(i) ? st.filter(x => x !== i) : [...st, i];
      if (s.struck[q.id].includes(i) && s.ans[q.id] && s.ans[q.id].v === i) delete s.ans[q.id].v;
      saveSession(); return renderQuestion();
    }
    case 'check': {
      const q = currentQ(); const a = s.ans[q.id];
      if (!a || a.v === undefined || a.v === '') return;
      if (q.type === 'spr' && parseNum(a.v) === null) { toast('Enter a number, fraction, or decimal.'); return; }
      a.checked = true; a.ok = isCorrect(q, a.v);
      record(q.id, a.ok);
      saveSession(); renderQuestion();
      $('#feedback')?.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
      return;
    }
    case 'next': if (s.i < s.ids.length - 1) { s.i++; s.summary = false; saveSession(); renderQuestion(); } return;
    case 'prev': if (s.i > 0) { s.i--; saveSession(); renderQuestion(); } return;
    case 'jump': s.i = +el.dataset.i; s.summary = false; saveSession(); return go(s.done ? 'review' : 'practice');
    case 'toggle-nav': s.showNav = !s.showNav; saveSession(); return renderQuestion();
    case 'flag': { const id = currentQ().id; s.flags = s.flags.includes(id) ? s.flags.filter(x => x !== id) : [...s.flags, id]; saveSession(); return renderQuestion(); }
    case 'bookmark': toggleBookmark(currentQ().id); return renderQuestion();
    case 'finish': {
      const open = s.ids.filter(id => !hasAns(id) || s.flags.includes(id) || (!s.timed && !s.ans[id].checked));
      if (open.length && !s.summary) { s.summary = true; saveSession(); return renderSummary(); }
      return finishSession();
    }
    case 'keep-working': {
      const next = s.ids.findIndex(id => !hasAns(id) || s.flags.includes(id));
      if (next >= 0) s.i = next;
      s.summary = false; saveSession(); return renderQuestion();
    }
    case 'exit':
      if (s && s.timed && !s.done) {
        if (!confirm('Leave this timed module? The clock keeps running; you can resume from the home screen.')) return;
      }
      return go('home');
    case 'review': s.i = +el.dataset.i; s.showNav = false; saveSession(); return go('review');
    case 'to-results': return go('results');
    case 'home': return go('home');
    case 'again': {
      const sections = [...new Set(s.ids.map(id => byId[id].section))];
      const domains = [...new Set(s.ids.map(id => byId[id].domain))];
      if (s.timed) return handle('module', { dataset: { section: sections[0] } });
      return startSession({ title: s.title, ids: shuffle(pick({ section: sections.length === 1 ? sections[0] : null, domains: domains.length <= 2 ? domains : [] }, s.ids.length)) });
    }
  }
  // builder re-render
  if (act.startsWith('b-')) $('#builder').innerHTML = builderHTML();
}

document.addEventListener('keydown', e => {
  if (!session || !['#practice', '#review'].includes(location.hash)) return;
  if (e.target.tagName === 'INPUT' || e.metaKey || e.ctrlKey || e.altKey) return;
  const q = currentQ();
  const k = e.key.toLowerCase();
  const idx = 'abcd'.indexOf(k) >= 0 ? 'abcd'.indexOf(k) : '1234'.indexOf(k);
  if (q.type === 'mc' && idx >= 0 && k.length === 1) {
    const btn = $(`.choice[data-i="${idx}"]:not(:disabled)`);
    if (btn) btn.click();
  } else if (k === 'enter') { e.preventDefault(); primaryAction(); }
  else if (k === 'arrowright') handle('next');
  else if (k === 'arrowleft') handle('prev');
});

window.addEventListener('hashchange', render);
window.addEventListener('beforeinstallprompt', e => {
  e.preventDefault(); deferredInstall = e;
  if ((location.hash.slice(1) || 'home') === 'home') renderHome();
});
window.addEventListener('appinstalled', () => { deferredInstall = null; toast('Installed! Find it on your home screen.'); });

/* ---------------- boot ---------------- */
async function boot() {
  try {
    const res = await fetch('data/questions.json');
    const data = await res.json();
    Q = data.questions;
    byId = Object.fromEntries(Q.map(q => [q.id, q]));
    // drop a saved session that references questions no longer in the bank
    if (session && !session.ids.every(id => byId[id])) { session = null; saveSession(); }
    render();
  } catch (err) {
    app.innerHTML = `<div class="card"><b>Couldn't load questions.</b><p class="muted">Check your connection and reload. Once loaded, the app works offline.</p></div>`;
    console.error(err);
  }
}
boot();

if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
}
