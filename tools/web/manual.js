// Assembly manual viewer (served by tools/serve_docs.py at /manuals/<ASSY>).
// mode '3d': per step the parts already in are grey, each new part flies in along its push arrow in its legend colour
// (data: build/manuals/<ASSY>/manifest.json + pose .glb files from tools/manuals.py). mode 'slides': the README's
// step pictures as a slideshow. A 3D step with pose null (step 0 from a sorting-sheet picture) shows its picture.
// Everything is loaded from this server; nothing is sent anywhere. Resume point and "done" ticks are kept in this
// browser's localStorage only.
//
// Move-with groups (manifest step.groups {leader: [followers]}): followers take the leader's fly-in offset (grey if
// they were placed before, their own colour if new). Sub-steps: new parts with the same PN and push direction form one
// sub-step ("×N"); step.substeps [[bodies]] gives an authored order first. The whole step plays as before; up/down or
// , and . walk through its sub-steps one at a time (later sub-steps hidden, only the active arrow shown).
// Links: #<picture stem>[.<sub-step>] (kept up to date); ?step=N&t=S still works.
//
// Parts box (Bundle B): the step's new parts counted per part number ("4× GRIP-0195 …") and its fasteners, the current
// sub-step's lines highlighted, and a tools line (derived by tools/manuals.py from the fastener kinds, "?" where the
// repo has no size; plus the README step's "**Tools:**" line). Colours: one per part number in the 3D view and legend
// when the picture's colours (8, repeating) would give two part numbers the same colour; else the picture's colours.
// Fasteners (manifest step.hardware, from render_step hardware=[...]): drawn here from kind + size (illustrative, not
// CAD), inserted along their axis as their own sub-steps after the parts; hw_prev keeps earlier ones in their holes.
// Focus aids: "ghost" (key g) draws the old parts see-through; the camera eases to each step's view (0.6 s) with a
// "model turned" cue when the view turns by more than 60°; "zoom to part" frames the current sub-step.
// A 3D-only move (manifest push with only3d, render_step moves=...) gets a 3D arrow like any push (decided in Bundle B:
// the arrow shows where the part travels; only the README picture has none). A bench group (leader + followers placed
// before) of a later sub-step waits, grey and the leader faint, at its start position while earlier sub-steps are shown.
// Parts box rules (Bundle C): a body new in an earlier step and listed again (a bench sub-assembly going in) counts
// only where it was first new: here it is an "Already built: from step N" line (manifest new[k].from_step, set by
// tools/manuals.py mark_relisted). A line shows every colour its part number has in the step (the picture gives copies
// of one PN different colours; the 3D view keeps the picture's colours, so the box shows all of them).
// Tablet / workshop (Bundle C): a fixed bottom bar (back, sub-step up/down, next, done) below 1100 px or on touch
// screens; no swipe on the 3D view (it orbits). The 3D view renders only while something moves (animation, camera
// tween, orbit damping) and stops its loop when idle; the next step's pose is loaded in the background.
const data = JSON.parse(document.getElementById('manual-data').textContent);
const $ = (id) => document.getElementById(id);
const stage = $('stage'), controls = $('controls'), status = $('status'), loading = $('loading');
const steps = data.steps;
let cur = 0, autoAll = false;
// picture palette (build_guide_named.PALETTE) and the swatch for viewer-drawn fasteners
const PAL = ['#e8761a', '#1f9fd8', '#d62fa8', '#e6c019', '#2fb36b', '#8a5cf0', '#e0403a', '#16b8b0'];
const HW_SWATCH = '#8d96a3';                                 // steel (fasteners drawn by the viewer)
let onStep = () => {};                                       // set by the mode: refresh after a step change

function btn(label, title, fn, parent = controls) {
  const b = document.createElement('button');
  b.textContent = label; b.title = title; b.onclick = fn;
  parent.appendChild(b);
  return b;
}
const sel = document.createElement('select');

// step names (Bundle 2): the README number of a step (s.num, from tools/serve_docs.manual_steps: '0b' for the bench
// step after step 0) and its title without that number (s.name); the position in the manual is shown apart as
// progress ('5 of 13'), never as a second step number
function stepNum(s) { return s.num == null ? null : String(s.num); }
function stepName(s, i) {
  const nm = s.name || s.title || s.heading || '';
  return stepNum(s) != null ? `${stepNum(s)}. ${nm}` : (nm || `Step ${i + 1}`);
}
function stepRef(i) { const n = stepNum(steps[i]); return n != null ? `step ${n}` : `step ${i + 1} of ${steps.length}`; }

// ---------- step ids, ticks, resume (localStorage, per assembly) ----------
function stem(p) {
  return decodeURIComponent(String(p || '').split('/').pop()).replace(/\.[a-z0-9]+$/i, '');
}
const stepIds = steps.map((s, i) => stem(s.png || (s.images || [])[0]) || `step-${i + 1}`);
function fnv(str) {                                            // FNV-1a, enough to see that a step changed
  let h = 0x811c9dc5;
  for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
  return h.toString(16);
}
const stepHash = steps.map((s) => fnv(JSON.stringify([s.png || s.images || null,
  (s.new || []).map((n) => n.body), s.title || ''])));
const STORE = 'cad-manual:' + data.assy;
function loadStore() {
  try { return JSON.parse(localStorage.getItem(STORE)) || {}; } catch (e) { return {}; }
}
function saveStore(st) {
  try { localStorage.setItem(STORE, JSON.stringify(st)); } catch (e) { /* storage off: ticks only for this visit */ }
}
let store = loadStore();
store.ticks = store.ticks || {};
const isDone = (i) => store.ticks[stepIds[i]] === stepHash[i];   // a tick resets when the step's parts change
function fresh() {                                             // another tab may have written meanwhile
  const st = loadStore(); st.ticks = st.ticks || {}; return st;
}
function setDone(i, on) {
  store = fresh();
  if (on) store.ticks[stepIds[i]] = stepHash[i]; else delete store.ticks[stepIds[i]];
  saveStore(store); refreshProgress();
}
function remember(i, sub) {
  store = fresh();
  store.last = stepIds[i]; store.sub = sub; saveStore(store);
}
function refreshProgress() {
  // an alternative step ('1b  Or: …', s.alt) is not counted: you build one of the two paths
  const counted = steps.map((s, i) => i).filter((i) => !steps[i].alt);
  const n = counted.filter((i) => isDone(i)).length;
  const txt = `${n}/${counted.length} done`;
  for (const id of ['progress', 'progress2']) if ($(id)) $(id).textContent = txt;
  if ($('donechk')) $('donechk').checked = isDone(cur);
  if ($('bb-done')) { $('bb-done').classList.toggle('on', isDone(cur)); $('bb-done').title = isDone(cur) ? 'done (tap to undo)' : 'mark this step done'; }
  document.querySelectorAll('#slitems li').forEach((li, i) => {
    li.classList.toggle('done', isDone(i)); li.classList.toggle('cur', i === cur);
    const c = li.querySelector('input'); if (c) c.checked = isDone(i);
  });
}
function setHash(i, sub) {                                     // stable deep link; the query is dropped once you move
  const h = '#' + stepIds[i] + (sub != null ? '.' + (sub + 1) : '');
  if (location.hash !== h || location.search) history.replaceState(null, '', location.pathname + h);
  remember(i, sub);
}
function parseHash(h) {
  const m = /^#?(.+?)(?:\.(\d+))?$/.exec(decodeURIComponent(h || ''));
  if (!m) return null;
  const i = stepIds.indexOf(m[1]);
  return i < 0 ? null : { i, sub: m[2] ? +m[2] - 1 : null };
}

// ---------- step list drawer ----------
const drawer = $('steplist');
function buildStepList(go) {
  if (!drawer) return;
  const ol = $('slitems');
  steps.forEach((s, i) => {
    const li = document.createElement('li');
    const th = document.createElement('div'); th.className = 'thumb';
    const url = s.png_url || (s.images || [])[0];
    if (url) { const im = document.createElement('img'); im.loading = 'lazy'; im.src = url; im.alt = ''; th.appendChild(im); }
    const t = document.createElement('span'); t.className = 'sltitle'; t.textContent = stepName(s, i) + (s.alt ? '  (alternative)' : '');
    const c = document.createElement('input'); c.type = 'checkbox'; c.title = 'done';
    c.onclick = (e) => { e.stopPropagation(); setDone(i, c.checked); };
    li.append(th, t, c);
    li.onclick = () => { go(i); if (narrow()) drawer.hidden = true; };
    ol.appendChild(li);
  });
  $('slclose').onclick = () => { drawer.hidden = true; };
  if ($('slreset')) $('slreset').onclick = () => newBuild(go);
}
// "start a new build" (review R5-T1): clears this manual's done ticks, step-0 task ticks, resume point and timers in
// this browser after a confirm, then goes to step 0
function newBuild(go) {
  if (!confirm('Start a new build of ' + data.assy + '? This clears the done ticks, the step-0 task ticks and the ' +
               'timers of this manual in this browser.')) return false;
  store = {}; store.ticks = {}; saveStore({ ticks: {} });
  if (window.cadWorkshop && window.cadWorkshop.reset) window.cadWorkshop.reset();
  refreshProgress();
  if (drawer) drawer.hidden = true;
  go(0);
  status.textContent = 'New build: ticks cleared.';
  return true;
}
function narrow() {                                           // the tablet layout (same test as the CSS)
  return window.innerWidth <= 1100 || (window.matchMedia && matchMedia('(pointer: coarse)').matches);
}
// bottom bar (tablet layout): handlers per mode
function wireBottom(h) {
  const on = (id, fn) => { const b = $(id); if (b) b.onclick = (e) => { e.preventDefault(); fn(); }; };
  on('bb-list', toggleDrawer); on('bb-prev', h.prev); on('bb-next', h.next); on('bb-subprev', h.subPrev); on('bb-subnext', h.subNext);
  on('bb-done', () => setDone(cur, !isDone(cur)));
}
function toggleDrawer() {
  if (!drawer) return;
  drawer.hidden = !drawer.hidden;
  if (!drawer.hidden) { const li = $('slitems').children[cur]; if (li) li.scrollIntoView({ block: 'nearest' }); }
}
if ($('donechk')) $('donechk').onchange = () => setDone(cur, $('donechk').checked);

function showText(i) {
  const s = steps[i];
  const tt = $('steptitle'); tt.textContent = (stepNum(s) != null ? `Step ${stepNum(s)}: ` : '') + (s.name || stepName(s, i));
  const hd = s.heading ? String(s.heading).replace(/^\s*(?:steps?\s*)?\d+[a-z]?[.:)]?\s*/i, '') : '';
  if (hd && s.name && hd !== s.name) tt.textContent += ` (${hd})`;
  const pos = document.createElement('span'); pos.className = 'pos';
  pos.textContent = `  ${i + 1} of ${steps.length}` + (s.alt ? ' · alternative to the step before: build one of the two' : '');
  tt.appendChild(pos);
  $('steptext').innerHTML = s.html || '';
  const lg = $('legend');
  lg.innerHTML = '';
  const cols = stepColours(s).map;
  for (const n of (s.new || [])) {
    const d = document.createElement('div'); d.dataset.body = n.body;
    const sw = document.createElement('span'); sw.className = 'sw'; sw.style.background = cols.get(n.body) || n.colour;
    const t = document.createElement('pre'); t.textContent = n.label;
    d.append(sw, t); lg.appendChild(d);
  }
  const hwBy = new Map();                                      // fasteners: one legend line per label, ×N
  for (const h of (s.hardware || [])) { if (!hwBy.has(h.label)) hwBy.set(h.label, []); hwBy.get(h.label).push(h.id); }
  for (const [label, ids] of hwBy) {
    const d = document.createElement('div'); d.dataset.body = ids[0]; d.dataset.members = JSON.stringify(ids);
    const sw = document.createElement('span'); sw.className = 'sw'; sw.style.background = HW_SWATCH; sw.style.borderRadius = '50%';
    const t = document.createElement('pre'); t.textContent = label + (ids.length > 1 ? ` ×${ids.length}` : '') + '  (illustrative)';
    t.title = 'fastener drawn by the viewer from kind + size, not CAD';
    d.append(sw, t); lg.appendChild(d);
  }
  showParts(s);
  if (data.mode === '3d' && !(s.new || []).length && !(s.hardware || []).length) lg.innerHTML = s.readme_only ? '<i>README picture (no 3D data for this step)</i>' : s.pose == null ? '<i>preparation: the picture shows every part</i>' : '<i>no new parts in this step</i>';
  sel.value = String(i);
  refreshProgress();
}

// back / next stop at the ends (review R5-L5: they wrapped from the 'Done' step to step 0)
function edge(i) {
  if (i >= 0 && i < steps.length) return false;
  status.textContent = i < 0 ? 'This is the first step.' : `This is the last step (${$('progress') ? $('progress').textContent : ''}).`;
  return true;
}

function ignoreKey(e) {                                        // keys that belong to a focused form control
  const t = e.target, tag = t.tagName;
  if (tag === 'SELECT' || tag === 'TEXTAREA') return true;
  if (tag !== 'INPUT') return false;
  if (t.type === 'range') return e.key.startsWith('Arrow');
  if (t.type === 'checkbox') return e.key === ' ';
  return true;
}

function startTarget() {
  // ?step=N (1-based) first, then #<stem>[.<sub>], then where this browser left off
  const q = new URLSearchParams(location.search);
  if (q.has('step')) return { i: Math.max(0, Math.min(steps.length - 1, (+q.get('step') || 1) - 1)), sub: null, q };
  const h = parseHash(location.hash);
  if (h) return { ...h, q };
  const r = store.last ? stepIds.indexOf(store.last) : -1;
  if (r >= 0) return { i: r, sub: store.sub ?? null, q, resumed: true };
  return { i: 0, sub: null, q };
}

if (data.mode === 'slides') {
  loading.remove();
  for (const id of ['scrubrow', 'subbar']) if ($(id)) $(id).hidden = true;
  const img = document.createElement('img'); img.className = 'pic'; stage.appendChild(img);
  let sub = 0, timer = null;
  const show = (i, k = 0) => {
    cur = (i + steps.length) % steps.length; sub = Math.max(0, Math.min(k, steps[cur].images.length - 1));
    const u = steps[cur].images[sub];
    if (u) img.src = u; else img.removeAttribute('src');
    img.hidden = !u; img.alt = stepName(steps[cur], cur);
    showText(cur);
    status.textContent = steps[cur].images.length > 1 ? `picture ${sub + 1} of ${steps[cur].images.length}` : '';
    setHash(cur, steps[cur].images.length > 1 ? sub : null);
  };
  const go = (i) => { if (!edge(i)) show(i); };
  const next = () => (sub + 1 < steps[cur].images.length ? show(cur, sub + 1) : go(cur + 1));
  btn('☰ steps', 'list of all steps (thumbnails, done ticks)', toggleDrawer);
  btn('⏮ back', 'previous step (←)', () => go(cur - 1));
  const play = btn('▶ auto-play', 'show every picture in turn (5 s each)', () => {
    if (timer) { clearInterval(timer); timer = null; play.classList.remove('on'); return; }
    timer = setInterval(next, 5000); play.classList.add('on');
  });
  btn('next ⏭', 'next step / picture (→)', next);
  steps.forEach((s, i) => sel.add(new Option(stepName(s, i), String(i))));
  sel.onchange = () => show(+sel.value); controls.appendChild(sel);
  buildStepList((i) => show(i));
  wireBottom({ prev: () => go(cur - 1), next: () => go(cur + 1), subNext: next,
               subPrev: () => (sub > 0 ? show(cur, sub - 1) : go(cur - 1)) });
  document.addEventListener('keydown', (e) => {
    if (ignoreKey(e)) return;
    if (e.key === 'ArrowRight') next(); else if (e.key === 'ArrowLeft') go(cur - 1);
    else if (e.key === 'ArrowDown' || e.key === '.') { e.preventDefault(); next(); }
    else if (e.key === 'ArrowUp' || e.key === ',') { e.preventDefault(); sub > 0 ? show(cur, sub - 1) : go(cur - 1); }
    else if (e.key === ' ') { e.preventDefault(); play.click(); }
  });
  window.addEventListener('hashchange', () => { const h = parseHash(location.hash); if (h && (h.i !== cur || (h.sub ?? 0) !== sub)) show(h.i, h.sub ?? 0); });
  const t0 = startTarget();
  show(t0.i, t0.sub ?? 0);
  if (t0.resumed) status.textContent = `Resumed at ${stepRef(t0.i)} (where this browser left off).`;
  document.body.dataset.ready = '1';
} else {
  start3d().catch((e) => { loading.textContent = 'viewer failed: ' + e; console.error(e); });
}

// ---------- sub-steps (pure data, no three.js) ----------
function pnOf(body) {
  const m = /^([A-Z][A-Z0-9]*-\d{4})(?=[_ ]|$)/.exec(body);
  return m ? m[1] : body.replace(/ \(\d+\)$/, '');            // vendor bodies: copies ' (2)' count as the same part
}
// colours: the picture's (build_guide_named PALETTE, repeats after 8) unless two part numbers would share one; then one
// colour per part number (the 8 palette colours, then extra hues)
function stepColours(s) {
  if (s.colours) {                                            // computed by tools/serve_docs.step_colours (one rule)
    const m = new Map(Object.entries(s.colours));
    return { map: m, byPn: (s.new || []).some((n) => m.get(n.body) !== n.colour) };
  }
  const rec = new Map((s.new || []).map((n) => [n.body, n.colour]));
  const owner = new Map();                                   // colour -> PN
  let clash = false;
  for (const n of (s.new || [])) {
    const p = pnOf(n.body);
    if (owner.has(n.colour) && owner.get(n.colour) !== p) clash = true;
    owner.set(n.colour, p);
  }
  if (!clash) return { map: rec, byPn: false };
  const pns = [...new Set((s.new || []).map((n) => pnOf(n.body)))];
  const col = new Map(pns.map((p, j) => [p, j < PAL.length ? PAL[j] : `hsl(${Math.round((j - PAL.length) * 137.5 + 15) % 360},70%,42%)`]));
  return { map: new Map((s.new || []).map((n) => [n.body, col.get(pnOf(n.body))])), byPn: true };
}
// fasteners of a step grouped into sub-steps by their 'sub' key, in manifest order
function hwSubSteps(s) {
  const by = new Map();
  for (const h of (s.hardware || [])) { if (!by.has(h.sub)) by.set(h.sub, []); by.get(h.sub).push(h); }
  return [...by.values()].map((hs) => {
    const names = [...new Set(hs.map((h) => h.name))];
    const label = names.map((nm) => { const k = hs.filter((h) => h.name === nm).length; return nm + (k > 1 ? ` ×${k}` : ''); }).join(' + ');
    const key = hs[0].sub && !String(hs[0].sub).includes('|') ? hs[0].sub : null;   // authored render_step substep key
    return { bodies: hs.map((h) => h.id), hw: true, key, label: label.length > 70 ? label.slice(0, 68) + '…' : label };
  });
}
// parts box (Bundle 2): the lines come from the server (tools/manuals.py parts_lines via serve_docs.manual_steps), so
// the viewer, the print page and `manuals.py --check` count the same way: kind 'new' (to collect, per PN; step-0
// layout copies with their real count), 'component' (the ball of a bought ball joint: listed, not counted), 'hw'
// (fastener drawn here, illustrative), 'notdrawn' (fasteners.json item of this step the 3D view does not draw),
// 'from' (a sub-assembly built in an earlier step: one line per step), 'loose' (step 0: bought items with no step)
function showParts(s) {
  const BOX_HEAD = { from: 'Already built (from earlier steps)', loose: 'Also have ready: bought, not drawn, not tied to a step' };
  const box = $('partsbox');
  if (!box) return;
  const lines = s.parts || [];
  const tools = [...(s.tools || [])];
  if (!lines.length && !tools.length && !s.readme_tools) { box.hidden = true; box.innerHTML = ''; return; }
  box.hidden = false; box.innerHTML = '';
  const h = document.createElement('div'); h.className = 'pbh'; h.textContent = 'Parts for this step'; box.appendChild(h);
  const TAG = { hw: ['(illustrative)', ''], notdrawn: ['(not drawn in 3D)', 'from fasteners.json'], component: ['(not counted)', ''],
                loose: ['(not drawn)', 'from fasteners.json'] };
  const line = (l) => {
    const d = document.createElement('div'); d.className = 'pl ' + l.kind + (['hw', 'notdrawn', 'loose'].includes(l.kind) ? ' hw' : '') + (l.kind === 'from' ? ' rel' : '');
    d.dataset.members = JSON.stringify(l.members || []);
    const sws = document.createElement('span'); sws.className = 'sws';
    for (const c of ((l.colours || []).length ? l.colours : ['#999'])) { const sw = document.createElement('span'); sw.className = 'sw'; sw.style.background = c; sws.appendChild(sw); }
    if ((l.colours || []).length > 1) sws.title = 'this part number has several colours in the picture and the 3D view';
    const q = document.createElement('span'); q.className = 'q'; q.textContent = l.kind === 'from' ? '' : `${l.approx ? '~' : ''}${l.q}×`;
    const t = document.createElement('span'); t.textContent = l.text;
    if (l.kind === 'from') t.title = `built in step ${l.from}; not collected again`;
    if (l.note) t.title = l.note;
    d.append(sws, q, t);
    if (TAG[l.kind]) {
      const il = document.createElement('span'); il.className = 'ill'; il.textContent = TAG[l.kind][0];
      il.title = l.kind === 'hw' ? 'Drawn by the viewer from kind and size (' + (l.src || 'generic') + '), not from CAD; position from the ' +
        'build guide, not clearance-checked. The README and fasteners.json are the reference.' :
        l.kind === 'component' ? (l.note || 'comes with another body of the same bought part') :
        'Bought item from fasteners.json; the 3D view does not draw it.' + (l.note ? ' Where: ' + l.note : '');
      d.appendChild(il);
    }
    return d;
  };
  for (const l of lines.filter((x) => !BOX_HEAD[x.kind])) box.appendChild(line(l));
  for (const k of Object.keys(BOX_HEAD)) {
    const sub = lines.filter((x) => x.kind === k);
    if (!sub.length) continue;
    const h2 = document.createElement('div'); h2.className = 'pbh2'; h2.textContent = BOX_HEAD[k]; box.appendChild(h2);
    for (const l of sub) box.appendChild(line(l));
  }
  if (tools.length || s.readme_tools) {
    const t = document.createElement('div'); t.className = 'tools';
    if (tools.length) {                                        // derived from the fastener kinds (tools/manuals.py)
      const r = document.createElement('div'); r.innerHTML = '<b>Tools:</b> '; r.appendChild(document.createTextNode(tools.join('; ')));
      r.title = 'derived from the fastener kinds and base/ SOURCE.md sizes; ? = size not in the repo';
      t.appendChild(r);
    }
    if (s.readme_tools) {                                      // the README step's own **Tools:** line (shortened here)
      const r = document.createElement('div'); r.innerHTML = '<b>README tools:</b> ';
      const txt = s.readme_tools.length > 180 ? s.readme_tools.slice(0, 178) + '… (see the step text)' : s.readme_tools;
      r.appendChild(document.createTextNode(txt)); r.title = s.readme_tools;
      t.appendChild(r);
    }
    box.appendChild(t);
  }
}

// [{bodies: [new bodies, leaders only], label}] in play order: authored sub-steps first, then the remaining new parts
// grouped by PN + push direction in legend order. Group followers ride with their leader and are no sub-step of their own.
function subSteps(s) {
  const all = (s.new || []).map((n) => n.body);
  const followers = new Set(Object.entries(s.groups || {}).filter(([L]) => all.includes(L)).flatMap(([, f]) => f));
  const newB = all.filter((b) => !followers.has(b));
  const dir = new Map((s.pushes || []).map((p) => [p.body, p.dir.map((v) => Math.round(v * 1000) / 1000).join(',')]));
  const out = [], used = new Set();
  for (const g of (s.substeps || [])) {
    const b = g.filter((x) => newB.includes(x) && !used.has(x));
    if (b.length) { out.push(b); b.forEach((x) => used.add(x)); }
  }
  const auto = new Map();
  for (const b of newB) {
    if (used.has(b)) continue;
    const k = pnOf(b) + '|' + (dir.get(b) || '');
    if (!auto.has(k)) { auto.set(k, []); out.push(auto.get(k)); }
    auto.get(k).push(b);
  }
  // label: per PN its legend description ('= ...' line; the PN line when the copies are described differently) ×N
  const lab = new Map((s.new || []).map((n) => [n.body, n.label || n.body]));
  const desc = (b) => { const l = lab.get(b).split('\n'); const d = l.find((x) => x.startsWith('= ')); return d ? d.slice(2) : l[0]; };
  const res = out.map((b) => {
    const parts = [];
    for (const pn of [...new Set(b.map(pnOf))]) {
      const bs = b.filter((x) => pnOf(x) === pn), ds = [...new Set(bs.map(desc))];
      parts.push((ds.length === 1 ? ds[0] : lab.get(bs[0]).split('\n')[0]) + (bs.length > 1 ? ` ×${bs.length}` : ''));
    }
    const label = parts.join(' + ');
    return { bodies: b, label: label.length > 70 ? label.slice(0, 68) + '…' : label };
  }).concat(hwSubSteps(s));                                    // fasteners after the parts they hold
  // equal labels (three times 'washer + PT screw'): add the authored sub-step key, else 'n of N' (review R5-S1)
  const cnt = new Map(); res.forEach((g) => cnt.set(g.label, (cnt.get(g.label) || 0) + 1));
  const seen = new Map();
  for (const g of res) {
    if (cnt.get(g.label) < 2) continue;
    const k = (seen.get(g.label) || 0) + 1; seen.set(g.label, k);
    g.label = g.key ? `${g.label} (${g.key})` : `${g.label} (${k} of ${cnt.get(g.label)})`;
  }
  return res;
}

async function start3d() {
  const THREE = await import('three');
  const { GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js');
  const { OrbitControls } = await import('three/addons/controls/OrbitControls.js');

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  stage.prepend(renderer.domElement);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xf4f5f8);
  const camera = new THREE.PerspectiveCamera(38, 1100 / 760, 1, 20000);
  camera.up.set(0, 0, 1);                                    // CAD: Z up, mm
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8890a0, 1.6));
  const key = new THREE.DirectionalLight(0xffffff, 1.9); key.position.set(-0.4, 0.3, 1); camera.add(key);
  const fill = new THREE.DirectionalLight(0xffffff, 0.6); fill.position.set(0.6, -0.2, 0.5); camera.add(fill);
  const orbit = new OrbitControls(camera, renderer.domElement);
  orbit.enableDamping = true;

  const pic = document.createElement('img'); pic.className = 'pic'; pic.hidden = true; stage.appendChild(pic);

  const loader = new GLTFLoader();
  const poses = new Map();                                   // pose index -> {root, bodies: Map(name -> Object3D)}
  const GREY = new THREE.Color(0xa3a9b4);
  const EDGE = new THREE.Color(0x30353d);

  const pending = new Map();                                 // pose index -> load promise (a preload may be running)
  async function pose(k, quiet = false) {
    if (poses.has(k)) return poses.get(k);
    const p = data.poses[k];
    if (!quiet) { loading.style.display = 'flex'; loading.textContent = `loading the 3D model (${(p.bytes / 1e6).toFixed(1)} MB)…`; }
    if (!pending.has(k)) pending.set(k, loadPose(k).finally(() => pending.delete(k)));
    const v = await pending.get(k);
    if (!quiet) loading.style.display = 'none';
    return v;
  }
  function preload(i) {                                      // the next step's pose, in the background
    const s = steps[(i + steps.length) % steps.length];
    if (s && s.pose != null && !poses.has(s.pose) && !pending.has(s.pose)) pose(s.pose, true).catch(() => {});
  }
  async function loadPose(k) {
    const p = data.poses[k];
    const gltf = await loader.loadAsync(data.dataUrl + p.file);
    const root = gltf.scene;
    // the glb root node turns Z-up mm into Y-up m: undo it, the viewer works in the CAD frame
    for (const c of root.children) { c.quaternion.identity(); c.scale.set(1, 1, 1); c.position.set(0, 0, 0); }
    root.updateMatrixWorld(true);
    const bodies = new Map();
    root.traverse((o) => {
      if (o.userData && o.userData.body) {
        bodies.set(o.userData.body, o);
        o.userData.home = o.position.clone();
        const meshes = [];
        o.traverse((m) => { if (m.isMesh) meshes.push(m); });
        for (const m of meshes) {
          m.material = new THREE.MeshStandardMaterial({ color: GREY, roughness: 0.55, metalness: 0.05,
                                                       side: THREE.DoubleSide, polygonOffset: true,
                                                       polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
          // feature edges, as the step pictures draw them
          const e = new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry, 30),
                                           new THREE.LineBasicMaterial({ color: EDGE }));
          e.userData.edge = true;
          m.add(e);
        }
      }
    });
    root.traverse((o) => { if (o.isMesh && !o.userData.edge && !bodyOf(o)) o.visible = false; });
    root.visible = false;
    scene.add(root);
    const v = { root, bodies };
    poses.set(k, v);
    return v;
  }
  function bodyOf(o) {
    for (let p = o; p; p = p.parent) if (p.userData && p.userData.body) return p;
    return null;
  }
  function setMat(obj, colour, opacity) {
    obj.traverse((m) => {
      if (m.userData.edge) {
        m.material.transparent = opacity < 1;
        m.material.opacity = opacity * 0.9;
        return;
      }
      if (!m.isMesh) return;
      m.material.color.set(colour);
      m.material.transparent = opacity < 1;
      m.material.opacity = opacity;
      m.material.depthWrite = opacity >= 0.99;
    });
  }

  // arrows (build_guide_named.arrow_cmds: shaft 14 x Ø1.6, head 5 x Ø4.5), in the part's colour
  const arrows = new THREE.Group(); scene.add(arrows);
  function makeArrow(tail, dir, colour) {
    const g = new THREE.Group();
    const mat = new THREE.MeshStandardMaterial({ color: colour, roughness: 0.4 });
    const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.8, 14, 16), mat); shaft.position.y = 7;
    const head = new THREE.Mesh(new THREE.ConeGeometry(2.25, 5, 20), mat); head.position.y = 16.5;
    g.add(shaft, head);
    g.position.set(...tail);
    g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...dir).normalize());
    return g;
  }

  // ---------- fasteners drawn here from kind + size (manifest step.hardware / hw_prev; illustrative) ----------
  // local frame: +Y = the axis it goes in along, origin = its seat ('at'); head / nut / washer behind (y < 0), shank ahead
  const hwRoot = new THREE.Group(); scene.add(hwRoot);
  const DARK = new THREE.MeshStandardMaterial({ color: 0x23262b, roughness: 0.8, side: THREE.DoubleSide });
  function hwMat(kind) {
    return new THREE.MeshStandardMaterial({ color: kind === 'insert' ? 0xc8a046 : 0x9aa3ae, metalness: 0.55, roughness: 0.35,
                                            side: THREE.DoubleSide });
  }
  const V2 = (r, y) => new THREE.Vector2(Math.max(0, r), y);
  const lathe = (pts) => new THREE.LatheGeometry(pts.map(([r, y]) => V2(r, y)), 28);
  function hwObject(h) {
    const g = new THREE.Group(), d = h.d, l = h.l || 0, dm = h.dims || {}, r = d / 2;
    const mat = hwMat(h.kind);
    const add = (geo, m = mat) => { const me = new THREE.Mesh(geo, m); g.add(me);
      if (m === mat) { const e = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 40), new THREE.LineBasicMaterial({ color: 0x30353d }));
        e.userData.edge = true; me.add(e); }
      return me; };
    const disc = (rad, y, n = 24, up = false) => { const c = add(new THREE.CircleGeometry(rad, n), DARK);
      c.rotation.x = up ? -Math.PI / 2 : Math.PI / 2; c.position.y = y; return c; };
    const head = h.head || h.kind;
    if (['cap', 'button', 'pan', 'pt'].includes(h.kind)) {
      const pointed = h.kind === 'pt', tip = pointed ? 0.5 * d : 0.1 * d;
      add(lathe([[0, 0], [r * 0.97, 0], [r * 0.97, l - tip], [pointed ? r * 0.25 : r * 0.8, l], [0, l]]));
      const dk = dm.dk || 1.8 * d, k = dm.k || 0.6 * d;
      if (head === 'cap') {
        add(lathe([[0, 0], [dk / 2, 0], [dk / 2, -k * 0.92], [dk / 2 * 0.93, -k], [0, -k]]));
        disc((dm.s || 0.8 * d) / 2 / Math.cos(Math.PI / 6), -k - 0.02, 6);
      } else {
        const pts = [[0, 0]];
        for (let i = 0; i <= 10; i++) {                       // dome (button) or flatter crown (pan)
          const a = (i / 10) * Math.PI / 2, c = Math.cos(a), sn = Math.sin(a);
          pts.push([dk / 2 * (head === 'button' ? c : Math.sqrt(c)), -k * (head === 'button' ? sn : Math.pow(sn, 1.6))]);
        }
        add(lathe(pts));
        if (head === 'button') disc((dm.s || 0.65 * d) / 2 / Math.cos(Math.PI / 6), -k - 0.02, 6);
        else for (const rz of [0, Math.PI / 2]) {             // cross recess (illustrative)
          const b = add(new THREE.BoxGeometry(dk * 0.55, 0.12, 0.25 * d), DARK); b.position.y = -k - 0.04; b.rotation.y = rz;
        }
      }
    } else if (h.kind === 'nut') {
      const m = dm.m || 0.8 * d, s = dm.s || 1.75 * d;
      const n = add(new THREE.CylinderGeometry(s / 2 / Math.cos(Math.PI / 6), s / 2 / Math.cos(Math.PI / 6), m, 6)); n.position.y = -m / 2;
      disc(r, 0.02, 20, true); disc(r, -m - 0.02, 20);
    } else if (h.kind === 'washer') {
      const hh = dm.h || 0.2 * d, r1 = (dm.d1 || 1.08 * d) / 2, r2 = (dm.d2 || 2.2 * d) / 2;
      add(lathe([[r1, 0], [r2, 0], [r2, -hh], [r1, -hh], [r1, 0]]));
    } else if (h.kind === 'dowel') {
      const c = dm.c || 0.15 * d;
      add(lathe([[0, 0], [r - c, 0], [r, c], [r, l - c], [r - c, l], [0, l]]));
    } else if (h.kind === 'insert') {
      const od = dm.od || 1.55 * d;
      const c = add(new THREE.CylinderGeometry(od / 2, od / 2 * 0.95, l, 12)); c.position.y = l / 2;
      disc(r * 0.9, -0.02, 20);
    }
    g.position.set(...h.at);
    g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...h.axis).normalize());
    g.userData = { hw: h.id, home: g.position.clone(), q0: g.quaternion.clone(), mat, spin: ['cap', 'button', 'pan', 'pt'].includes(h.kind) };
    return g;
  }
  function hwOpacity(o, op) {
    const m = o.userData.mat; m.transparent = op < 1; m.opacity = op; m.depthWrite = op >= 0.99;
    o.traverse((e) => { if (e.userData.edge) { e.material.transparent = op < 1; e.material.opacity = op * 0.9; } });
  }
  function hwClear() {
    for (const o of [...hwRoot.children]) {
      hwRoot.remove(o);
      o.traverse((m) => { if (m.geometry) m.geometry.dispose(); if (m.material && m.material !== DARK) m.material.dispose(); });
    }
  }
  const SPIN = 4 * 2 * Math.PI;                              // screws turn 4 times while they go in
  const yAxis = new THREE.Vector3(0, 1, 0);

  // animation state of the current step: parts [{o, colour|null (grey follower), off, sub}], subs [{bodies, label,
  // start, end}], t (s), sub (null = whole step, else the sub-step shown alone)
  let anim = null, playing = true, holdUntil = 0, scrubbing = false;
  const DUR = 1.1;                                           // s per part / sub-step

  // render on demand: the loop runs only while something moves; invalidate() starts it again
  let looping = false, dirty = true, idle = 0, renders = 0;
  function invalidate() {
    dirty = true;
    if (!looping) { looping = true; last = performance.now(); renderer.setAnimationLoop(frame); }
  }
  orbit.addEventListener('change', invalidate);
  orbit.addEventListener('start', invalidate);
  function setCam(t, yaw, pit, d) {
    invalidate();
    orbit.target.copy(t);
    // SolidCraft snapshot camera: yaw 0 looks from -Y, 90 from -X, 180 from +Y; pitch > 0 from above
    camera.position.set(t.x - d * Math.sin(yaw) * Math.cos(pit), t.y - d * Math.cos(yaw) * Math.cos(pit), t.z + d * Math.sin(pit));
    camera.near = Math.max(0.5, d / 200); camera.far = d * 50; camera.updateProjectionMatrix();
    orbit.update();
  }
  function camState() {                                       // the current view as target / yaw / pitch / distance
    const off = camera.position.clone().sub(orbit.target), d = off.length() || 1;
    return { t: orbit.target.clone(), yaw: Math.atan2(-off.x, -off.y), pit: Math.asin(Math.max(-1, Math.min(1, off.z / d))), d };
  }
  const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
  let tween = null, lastAim = null;
  const TWEEN_MS = 600;
  function tweenTo(to, ms = TWEEN_MS) {
    const from = camState();
    tween = { from, to: { ...to, yaw: from.yaw + wrap(to.yaw - from.yaw) }, t0: performance.now(), ms };
    invalidate();
  }
  function stepTween() {
    if (!tween) return;
    const k = Math.min(1, (performance.now() - tween.t0) / tween.ms), e = k * k * (3 - 2 * k), f = tween.from, t = tween.to;
    setCam(f.t.clone().lerp(t.t, e), f.yaw + (t.yaw - f.yaw) * e, f.pit + (t.pit - f.pit) * e, Math.exp(Math.log(f.d) + (Math.log(t.d) - Math.log(f.d)) * e));
    if (k >= 1) tween = null;
  }
  const cue = document.createElement('div'); cue.id = 'cue'; stage.appendChild(cue);
  let cueTimer = 0;
  function showCue(txt) {
    cue.textContent = txt; cue.classList.add('show');
    clearTimeout(cueTimer); cueTimer = setTimeout(() => cue.classList.remove('show'), 1800);
  }
  // aim at a step camera; animate: ease there from the current view, with a cue when the view direction changes by
  // more than 60 deg (yaw and pitch: v9 steps 5-7 go under the model and back, review R5-C1) and 'seen from below /
  // above' when the pitch changes sign. newScene: another pose or the step before was step 0 / a picture: no cue,
  // no ease (nothing turned, it is another scene: R5-C2)
  const vdir = (c) => new THREE.Vector3(Math.sin(c.yaw) * Math.cos(c.pitch), Math.cos(c.yaw) * Math.cos(c.pitch), -Math.sin(c.pitch));
  function aimCamera(c, animate = false, newScene = false) {
    const to = { t: new THREE.Vector3(...c.target), yaw: c.yaw, pit: c.pitch, d: c.distance };
    if (lastAim && !newScene) {
      const ang = vdir(lastAim).angleTo(vdir(c)) * 180 / Math.PI;
      const flip = Math.sign(c.pitch) !== Math.sign(lastAim.pitch) && Math.abs(c.pitch - lastAim.pitch) > 0.2;
      if (flip) showCue(c.pitch < 0 ? '⤓ now seen from below' : '⤒ now seen from above');
      else if (ang > 60) { const turn = wrap(c.yaw - lastAim.yaw); showCue(`${turn > 0 ? '⟲' : '⟳'} model turned ${Math.round(ang)}°`); }
    }
    lastAim = c;
    if (animate && !newScene) tweenTo(to); else { tween = null; setCam(to.t, to.yaw, to.pit, to.d); }
  }

  const scrub = $('scrub'), tlabel = $('tlabel'), subbar = $('subbar');
  function winOf() {
    if (!anim) return [0, 0];
    return anim.sub == null ? [0, anim.total] : [anim.subs[anim.sub].start, anim.subs[anim.sub].end];
  }
  function syncScrub() {
    if (!scrub || !anim) return;
    const [a, b] = winOf();
    scrub.min = String(a); scrub.max = String(Math.max(b, a + 0.01));
    if (!scrubbing) scrub.value = String(anim.t);
    tlabel.textContent = `${(anim.t - a).toFixed(1)} / ${(b - a).toFixed(1)} s`;
  }
  function buildSubbar() {
    if (!subbar) return;
    subbar.innerHTML = '';
    if (!anim || anim.subs.length < 2) { subbar.hidden = true; return; }
    subbar.hidden = false;
    const all = document.createElement('button'); all.textContent = 'whole step'; all.title = 'play the whole step (Esc)';
    all.className = anim.sub == null ? 'on' : ''; all.onclick = () => setSub(null, true);
    subbar.appendChild(all);
    anim.subs.forEach((g, k) => {
      const b = document.createElement('button');
      b.textContent = `${k + 1}. ${g.label}`; b.title = `sub-step ${k + 1} of ${anim.subs.length} (↑ ↓ or , .)`;
      b.className = anim.sub === k ? 'on' : ''; b.onclick = () => setSub(k, true);
      subbar.appendChild(b);
    });
  }
  function markLegend() {
    const act = anim && anim.sub != null ? new Set(anim.subs[anim.sub].members) : null;
    document.querySelectorAll('#legend div[data-body]').forEach((d) => {
      const m = d.dataset.members ? JSON.parse(d.dataset.members) : [d.dataset.body];
      const hit = !!act && m.some((x) => act.has(x));
      d.classList.toggle('on', hit);
      d.classList.toggle('dim', !!act && !hit);
    });
    document.querySelectorAll('#partsbox .pl').forEach((d) => {       // parts box: the current sub-step's lines
      d.classList.toggle('on', !!act && JSON.parse(d.dataset.members || '[]').some((m) => act.has(m)));
    });
  }
  function showArrows() {
    for (const a of arrows.children) a.visible = !anim || anim.sub == null || a.userData.sub === anim.sub;
  }
  // k: sub-step index or null (whole step); play: start it from its beginning
  function setSub(k, play = true) {
    if (!anim) return;
    anim.sub = k == null || !anim.subs.length ? null : Math.max(0, Math.min(anim.subs.length - 1, k));
    const [a, b] = winOf();
    anim.t = play ? a : b;
    playing = play; holdUntil = 0;
    playBtn.textContent = playing ? '⏸ pause' : '▶ play';
    showArrows(); markLegend(); buildSubbar(); applyAnim(); syncScrub();
    setHash(cur, anim.sub);
    invalidate();
  }

  let ghost = false, statics = [], lastPose = null, picK = 0;   // ghost: old parts see-through (key g); statics: old parts drawn still
  async function show(i, autoplay = true, sub = null) {
    cur = (i + steps.length) % steps.length;
    const s = steps[cur];
    showText(cur);
    if (s.png_url) pic.src = s.png_url; else pic.removeAttribute('src');
    picK = 0;
    const prevPose = lastPose; lastPose = s.pose;
    hwClear(); statics = [];
    if (s.pose === null || s.pose === undefined) {
      // picture-only step (step 0 of a folder whose prep picture is the sorting sheet): the README picture, no 3D
      pic.hidden = !s.png_url; pic.dataset.forced = '1'; picBtn.classList.toggle('on', !!s.png_url);
      loading.style.display = s.png_url ? 'none' : '';
      if (!s.png_url) loading.textContent = 'README step without a picture: read the text.';
      arrows.clear();
      anim = { parts: [], subs: [], t: 0, total: 0.3, sub: null };
      status.textContent = s.readme_only ? (s.png_url ? 'README picture only: the build guide does not render this step in 3D.' :
        'README step without a picture (text only); the build guide does not render it.') :
        'Preparation step: picture only (no 3D data for this step).';
      playing = autoplay; if (!playing) anim.t = anim.total; holdUntil = 0;
      playBtn.textContent = playing ? '⏸ pause' : '▶ play';
      buildSubbar(); syncScrub(); setHash(cur, null);
      preload(cur + 1);
      return;
    }
    if (pic.dataset.forced) { pic.hidden = true; delete pic.dataset.forced; picBtn.classList.remove('on'); loading.style.display = 'none'; }
    const first = !lastAim;                                    // no step view yet: jump, do not ease
    const v = await pose(s.pose);
    if (cur !== ((i + steps.length) % steps.length)) return;   // another step was chosen while loading
    for (const [, p] of poses) p.root.visible = false;
    v.root.visible = true;
    const vis = new Set([...s.placed, ...s.new.map((n) => n.body)]);
    for (const [name, o] of v.bodies) {
      o.visible = vis.has(name);
      o.position.copy(o.userData.home);
      if (o.visible) setMat(o, GREY, 1);
    }
    arrows.clear();
    const push = new Map(s.pushes.map((p) => [p.body, p]));
    const sc = stepColours(s);
    const colour = sc.map;
    const groups = s.groups || {};
    const subs = subSteps(s);
    const subOf = new Map();
    subs.forEach((g, k) => {
      g.members = [...g.bodies];
      if (g.hw) { for (const b of g.bodies) subOf.set(b, k); return; }
      for (const b of g.bodies) { subOf.set(b, k); for (const f of (groups[b] || [])) { subOf.set(f, k); g.members.push(f); } }
    });
    const n = subs.length;
    const stagger = n > 1 ? Math.min(0.7, 4.0 / n) : 0;
    subs.forEach((g, k) => {                                   // fasteners start as the sub-step before them lands
      g.start = k * stagger;
      if (g.hw && k > 0) g.start = Math.max(g.start, subs[k - 1].end - 0.3);
      g.end = g.start + DUR;
    });
    const worldOff = (b) => {                                  // fly-in travel of a body (world), from its push / move
      const p = push.get(b);
      return p ? new THREE.Vector3(...p.dir).normalize().multiplyScalar(-p.travel) : null;
    };
    const toParent = (o, w) => (w ? w.clone().applyMatrix3(new THREE.Matrix3().setFromMatrix4(o.parent.matrixWorld).invert()) : null);
    const leadOf = (b) => Object.keys(groups).find((L) => groups[L].includes(b) && subOf.has(L));
    // a group whose followers were placed before already exists (a bench sub-assembly): it waits at its start position
    // while earlier sub-steps play (Bundle B, I1), instead of vanishing
    const waiting = new Set(Object.keys(groups).filter((L) => subOf.has(L) && groups[L].some((f) => !colour.has(f) && vis.has(f))));
    const parts = [];
    for (const [b, k] of subOf) {
      if (subs[k].hw) continue;
      const o = v.bodies.get(b);
      if (!o) continue;
      const lead = leadOf(b);
      const w = worldOff(lead && subOf.get(lead) === k ? lead : b);
      parts.push({ o, colour: colour.get(b) || null, off: toParent(o, w), sub: k, waits: waiting.has(lead || b) });
    }
    const moving = new Set([...subOf.keys()]);
    for (const [name, o] of v.bodies) if (o.visible && !moving.has(name)) statics.push(o);
    for (const h of (s.hardware || [])) {                      // this step's fasteners: own sub-steps, in along the axis
      const o = hwObject(h); hwRoot.add(o);
      parts.push({ o, hw: h, colour: HW_SWATCH, off: new THREE.Vector3(...h.axis).normalize().multiplyScalar(-h.travel), sub: subOf.get(h.id) });
    }
    for (const h of (s.hw_prev || [])) {                       // earlier fasteners stay in their holes (grey steel)
      const o = hwObject(h); hwRoot.add(o);
      const lead = (h.host || []).map((b) => (subOf.has(b) && !subs[subOf.get(b)].hw ? (groups[b] ? b : leadOf(b) || b) : null)).find(Boolean);
      if (lead && push.has(lead)) {                            // its host moves in this step: ride along (like a grey follower)
        parts.push({ o, hw: h, colour: null, off: worldOff(lead), sub: subOf.get(lead), waits: waiting.has(lead) });
      } else statics.push(o);
    }
    for (const p of s.pushes) {
      if (!p.tail) continue;
      const a = makeArrow(p.tail, p.dir, colour.get(p.body) || '#888');
      a.userData.sub = subOf.get(p.body);
      arrows.add(a);
    }
    anim = { parts, subs, t: 0, total: (n ? subs[n - 1].end : 0.3), sub: null };
    aimCamera(s.camera, !first, prevPose !== s.pose || prevPose == null || cur === 0);
    applyGhost();
    const miss = (s.missing || []).length;
    status.textContent = (miss ? `${miss} part(s) of this step are not in the 3D data. ` : '') +
      'Drag to turn, right-drag to pan, wheel to zoom.' + (n > 1 ? ` ${n} sub-steps: ↑ ↓ or , . one at a time.` : '') +
      (sc.byPn ? ' Colours: one per part number (the picture repeats its 8 colours).' : '') +
      ((s.hardware || []).length ? ' Fasteners are illustrative (drawn by the viewer).' : '') +
      ((s.pics || []).length > 1 ? ` This step has ${s.pics.length} pictures: press "picture" again for the next.` : '');
    if (sub != null && n > 1) { setSub(sub, autoplay); preload(cur + 1); return; }
    playing = autoplay;
    if (!playing) anim.t = anim.total;                      // stepping by hand while paused: show the end state
    holdUntil = 0;
    applyAnim();
    playBtn.textContent = playing ? '⏸ pause' : '▶ play';
    showArrows(); markLegend(); buildSubbar(); syncScrub();
    setHash(cur, null);
    preload(cur + 1);
  }
  function applyGhost() {
    invalidate();
    for (const o of statics) {
      if (o.userData.hw) hwOpacity(o, ghost ? 0.18 : 1);
      else setMat(o, GREY, ghost ? 0.18 : 1);
    }
  }

  const ease = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
  function applyAnim() {
    if (!anim) return;
    invalidate();
    for (const p of anim.parts) {
      const g = anim.subs[p.sub];
      let u;
      if (anim.sub != null && p.sub > anim.sub) {             // a later sub-step: not in yet
        if (!p.waits) { p.o.visible = false; continue; }
        u = 0;                                                // a bench sub-assembly that exists: shown where it waits
      } else u = anim.sub != null && p.sub < anim.sub ? 1 : ease((anim.t - g.start) / DUR);
      p.o.visible = true;
      p.o.position.copy(p.o.userData.home);
      if (p.off) p.o.position.addScaledVector(p.off, 1 - u);
      if (p.hw) {                                             // fastener: steel, a screw turns while it goes in
        p.o.quaternion.copy(p.o.userData.q0);
        if (p.o.userData.spin && p.colour) p.o.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(yAxis, (1 - u) * SPIN));
        hwOpacity(p.o, p.colour ? Math.min(1, 0.25 + 3 * u) : 1);
        continue;
      }
      if (!p.colour) setMat(p.o, GREY, 1);                  // a follower placed before: grey, moves with its leader
      else if (p.off) setMat(p.o, p.colour, Math.min(1, 0.25 + 3 * u));
      else setMat(p.o, p.colour, Math.max(0.02, u));        // no push direction: fades in where it sits
    }
  }

  btn('☰ steps', 'list of all steps (thumbnails, done ticks)', toggleDrawer);
  const go = (i, ap = true, sub = null) => (edge(i) ? null : show(i, ap, sub));
  btn('⏮ back', 'previous step (←)', () => go(cur - 1, playing || autoAll));
  const playBtn = btn('⏸ pause', 'play / pause (space)', () => {
    if (!anim) return;
    const [a, b] = winOf();
    if (!playing && anim.t >= b) anim.t = a;
    playing = !playing; playBtn.textContent = playing ? '⏸ pause' : '▶ play';
    invalidate();
  });
  btn('⟲ replay', 'replay this step (or sub-step)', () => { if (anim) { anim.t = winOf()[0]; playing = true; playBtn.textContent = '⏸ pause'; invalidate(); } });
  btn('next ⏭', 'next step (→)', () => go(cur + 1, true));
  const allBtn = btn('▶▶ auto-play all', 'play every step in turn', () => {
    autoAll = !autoAll; allBtn.classList.toggle('on', autoAll);
    invalidate();
    if (autoAll) show(cur, true);
  });
  // README picture(s) of the step instead of the 3D view; a step with several README pictures (a second view, review
  // R5-PR1) cycles through them, then back to 3D
  const picBtn = btn('picture', 'show the README picture(s) of this step instead of the 3D view', () => {
    const ps = steps[cur].pics && steps[cur].pics.length ? steps[cur].pics : [steps[cur].png_url];
    if (pic.hidden) { picK = 0; pic.src = ps[0]; pic.hidden = false; }
    else if (picK + 1 < ps.length && !pic.dataset.forced) { picK++; pic.src = ps[picK]; }
    else if (pic.dataset.forced && ps.length > 1) { picK = (picK + 1) % ps.length; pic.src = ps[picK]; }
    else pic.hidden = true;
    picBtn.classList.toggle('on', !pic.hidden);
    status.textContent = !pic.hidden && ps.length > 1 ? `README picture ${picK + 1} of ${ps.length}` : status.textContent;
  });
  btn('reset view', 'back to the step camera', () => { if (steps[cur].camera) aimCamera(steps[cur].camera, true); });
  const ghostBtn = btn('ghost old', 'draw the parts from earlier steps see-through (g)', () => toggleGhost());
  function toggleGhost(on = !ghost) { ghost = on; ghostBtn.classList.toggle('on', ghost); applyGhost(); }
  btn('zoom to part', 'frame the current sub-step (or the step\'s new parts)', () => zoomToPart());
  // close-up: keep the view direction, frame the bodies / fasteners of the current sub-step at their final place
  function zoomToPart() {
    if (!anim || !anim.parts.length) return false;
    const act = anim.sub != null ? new Set(anim.subs[anim.sub].members) : null;
    const objs = anim.parts.filter((p) => (act ? act.has(p.hw ? p.hw.id : p.o.userData.body) : p.colour)).map((p) => p.o);
    if (!objs.length) return false;
    const saved = objs.map((o) => [o.position.clone(), o.visible]);
    objs.forEach((o) => { o.position.copy(o.userData.home); o.visible = true; });
    scene.updateMatrixWorld(true);
    const box = new THREE.Box3();
    objs.forEach((o) => box.expandByObject(o));
    objs.forEach((o, k) => { o.position.copy(saved[k][0]); o.visible = saved[k][1]; });
    scene.updateMatrixWorld(true);
    if (box.isEmpty()) return false;
    const c = box.getCenter(new THREE.Vector3()), rad = Math.max(4, box.getSize(new THREE.Vector3()).length() / 2);
    const st = camState();
    tweenTo({ t: c, yaw: st.yaw, pit: st.pit, d: Math.max(20, 1.25 * rad / Math.sin(camera.fov * Math.PI / 360)) });
    return true;
  }
  steps.forEach((s, i) => sel.add(new Option(stepName(s, i), String(i))));
  sel.onchange = () => show(+sel.value, true); controls.appendChild(sel);
  buildStepList((i) => show(i, true));

  // scrub slider over the step (or sub-step) animation time; drawing goes through applyAnim
  if (scrub) {
    scrub.addEventListener('input', () => {
      if (!anim) return;
      scrubbing = true; playing = false; playBtn.textContent = '▶ play';
      anim.t = +scrub.value; applyAnim(); syncScrub();
    });
    scrub.addEventListener('change', () => { scrubbing = false; });
  }

  function nextSub() {
    if (!anim || anim.subs.length < 2) return go(cur + 1, true);
    if (anim.sub == null) return setSub(0);
    if (anim.sub < anim.subs.length - 1) return setSub(anim.sub + 1);
    return go(cur + 1, true, 0);
  }
  async function prevSub() {
    if (!anim || anim.subs.length < 2 || anim.sub === 0) {
      if (edge(cur - 1)) return;
      await show(cur - 1, true);
      if (anim && anim.subs.length > 1) setSub(anim.subs.length - 1);
      return;
    }
    return setSub(anim.sub == null ? anim.subs.length - 1 : anim.sub - 1);
  }
  document.addEventListener('keydown', (e) => {
    if (ignoreKey(e)) return;                                // e.g. arrows move a focused slider
    if (e.key === 'ArrowRight') go(cur + 1, true);
    else if (e.key === 'ArrowLeft') go(cur - 1, true);
    else if (e.key === 'ArrowDown' || e.key === '.') { e.preventDefault(); nextSub(); }
    else if (e.key === 'ArrowUp' || e.key === ',') { e.preventDefault(); prevSub(); }
    else if (e.key === 'Escape') setSub(null, true);
    else if (e.key === ' ') { e.preventDefault(); playBtn.click(); }
    else if (e.key === 'g' || e.key === 'G') toggleGhost();
    else if (e.key === 'z' || e.key === 'Z') zoomToPart();
  });
  window.addEventListener('hashchange', () => {
    const h = parseHash(location.hash);
    if (h && (h.i !== cur || h.sub !== (anim && anim.sub))) show(h.i, true, h.sub);
  });
  wireBottom({ prev: () => go(cur - 1, true), next: () => go(cur + 1, true), subPrev: prevSub, subNext: nextSub });

  // axis inset (bottom left, same view direction as the main camera): red +X, green +Y, blue +Z
  const axScene = new THREE.Scene();
  const axCam = new THREE.PerspectiveCamera(30, 1, 1, 1000);
  axCam.up.set(0, 0, 1);
  axScene.add(new THREE.HemisphereLight(0xffffff, 0x666666, 2.2));
  for (const [lab, d, c] of [['+X', [1, 0, 0], '#d62728'], ['+Y', [0, 1, 0], '#2ca02c'], ['+Z', [0, 0, 1], '#1f63d8']]) {
    const g = makeArrow([0, 0, 0], d, c);
    g.scale.setScalar(1.5);
    axScene.add(g);
    const cv = document.createElement('canvas'); cv.width = 64; cv.height = 64;
    const cx = cv.getContext('2d'); cx.font = 'bold 40px sans-serif'; cx.fillStyle = c;
    cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText(lab, 32, 32);
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(cv), depthTest: false, toneMapped: false }));
    sp.position.set(...d.map((v) => v * 36)); sp.scale.setScalar(13);
    axScene.add(sp);
  }
  function renderInset() {
    const w = stage.clientWidth, h = stage.clientHeight, sz = Math.round(Math.min(150, h * 0.27));
    const dir = new THREE.Vector3().subVectors(camera.position, orbit.target).normalize();
    axCam.position.copy(dir.multiplyScalar(150)); axCam.lookAt(0, 0, 0);
    renderer.setScissorTest(true);
    renderer.setViewport(4, 4, sz, sz); renderer.setScissor(4, 4, sz, sz);
    renderer.autoClear = false; renderer.clearDepth();
    renderer.render(axScene, axCam);
    renderer.setScissorTest(false); renderer.autoClear = true;
    renderer.setViewport(0, 0, w, h);
  }

  function resize() {
    const w = stage.clientWidth, h = stage.clientHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / h; camera.updateProjectionMatrix();
    invalidate();
  }
  new ResizeObserver(resize).observe(stage);
  resize();

  var last = performance.now();                            // var: invalidate() (above) may run before this line
  let frames = 0;
  function frame() {
    frames++;
    document.body.dataset.frames = frames;                 // loop iterations, for headless checks
    if (anim) document.body.dataset.t = anim.t.toFixed(2);
    const now0 = performance.now();
    const dt = Math.min(0.25, (now0 - last) / 1000);
    last = now0;
    const end = anim ? winOf()[1] : 0;
    let active = false;
    if (anim && playing && anim.t < end) {
      anim.t = Math.min(end, anim.t + dt);
      applyAnim(); syncScrub(); active = true;
    } else if (anim && playing && autoAll) {
      active = true;                                        // the hold before the next step is timed by this loop
      const now = performance.now();
      if (!holdUntil) holdUntil = now + 2500;               // hold the finished step, then go on
      else if (now > holdUntil) {
        holdUntil = 0;
        if (anim.sub != null && anim.sub < anim.subs.length - 1) setSub(anim.sub + 1);
        else if (cur + 1 < steps.length) show(cur + 1, true, anim.sub != null ? 0 : null);
        else { autoAll = false; allBtn.classList.remove('on'); }
      }
    }
    if (tween) { stepTween(); active = true; } else if (orbit.update()) active = true;   // update(): true while damping
    if (active || dirty) {
      dirty = false; idle = 0; renders++;
      document.body.dataset.renders = renders;
      renderer.render(scene, camera);
      renderInset();
    } else if (++idle > 2) {                                // idle: stop the loop until invalidate()
      looping = false; renderer.setAnimationLoop(null);
    }
  }
  invalidate();
  window.manualViewer = { show, setSub, subSteps, get step() { return cur; }, get anim() { return anim; }, poses,   // for checks
    hwRoot, get ghost() { return ghost; }, get statics() { return statics; }, toggleGhost, zoomToPart, camState,
    get tween() { return tween; }, cue, steps, get looping() { return looping; }, get renders() { return renders; }, invalidate,
    preload, pending };
  // start: ?step=N (1-based) &t=S (paused S seconds into the step), else #<stem>[.<sub>], else where you left off
  const t0 = startTarget();
  await show(t0.i, !t0.q.has('t'), t0.sub);
  if (t0.q.has('t')) { anim.t = Math.min(anim.total, +t0.q.get('t')); applyAnim(); syncScrub(); }
  if (t0.resumed) status.textContent = `Resumed at ${stepRef(t0.i)} (where this browser left off). ` + status.textContent;
  if (t0.q.has('auto')) allBtn.click();                    // ?auto: start 'auto-play all'
  document.body.dataset.ready = '1';
}
