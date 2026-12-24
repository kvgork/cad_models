// Workshop helpers for README, manual and print pages (served by tools/serve_docs.py; loaded on pages whose <body> has
// data-store="cad-manual:<key>"). Plain script, no modules, nothing sent anywhere; ticks live in this browser only.
//
// - Task lists: README "- [ ]" items (the step-0 checklists) are rendered by serve_docs.render as
//   <input type="checkbox" class="task" data-task="<hash>">; a tick is stored in localStorage[<store>].tasks[<hash>]
//   (same key as the manual's done ticks, cad-manual:<ASSY>; the hash is of the item text, its heading and its repeat
//   count there). Checkboxes that appear later (the 3D viewer swaps the step text) are synced by a MutationObserver.
// - Cure timers: serve_docs.callouts puts <button class="timer" data-sec=N data-what=...> after "wait N min"-style
//   cure times. A click starts a countdown in a tray at the top right (bottom right on a tablet); at zero it beeps
//   (WebAudio, no sound files) and flashes until dismissed. Timers keep running when the step changes and are stored
//   (end time) in localStorage[<store>].timers, so a reload brings them back; one that ran out meanwhile shows
//   'finished while away'. A second click on the same button shows the running timer instead of starting another.
//   Seconds-long test dwells get a button too ('hang the weight for 60 s'). A sleeping tablet cannot beep.
// - Touch screens: a one-time hint to set the screen timeout longer (the page cannot keep the screen awake: the Wake
//   Lock API needs https or localhost, and the LAN docs server is plain http).
(function () {
  'use strict';
  const STORE = document.body.dataset.store;
  if (!STORE) return;
  const HINT_KEY = 'cad-manual:hint-screen-timeout';

  function load() {
    try { const j = JSON.parse(localStorage.getItem(STORE)) || {}; j.tasks = j.tasks || {}; return j; } catch (e) { return { tasks: {} }; }
  }
  function save(j) {
    try { localStorage.setItem(STORE, JSON.stringify(j)); } catch (e) { /* storage off: ticks only for this visit */ }
  }

  // ---------- task lists ----------
  function sync(root) {
    const t = load().tasks;
    (root || document).querySelectorAll('input.task').forEach((c) => {
      c.checked = !!t[c.dataset.task];
      const li = c.closest('li'); if (li) li.classList.toggle('ticked', c.checked);
    });
  }
  document.addEventListener('change', (e) => {
    const c = e.target;
    if (!c.classList || !c.classList.contains('task')) return;
    const j = load();                                           // fresh: the manual page writes the same key
    if (c.checked) j.tasks[c.dataset.task] = 1; else delete j.tasks[c.dataset.task];
    save(j);
    const li = c.closest('li'); if (li) li.classList.toggle('ticked', c.checked);
  });
  new MutationObserver((ms) => {
    if (ms.some((m) => [...m.addedNodes].some((n) => n.nodeType === 1 && (n.matches('input.task') || n.querySelector('input.task'))))) sync();
  }).observe(document.body, { childList: true, subtree: true });
  sync();

  // ---------- cure timers ----------
  let audio = null;
  function beep(times = 3) {
    try {
      audio = audio || new (window.AudioContext || window.webkitAudioContext)();
      if (audio.state === 'suspended') audio.resume();
      const t0 = audio.currentTime + 0.05;
      for (let i = 0; i < times; i++) {
        const o = audio.createOscillator(), g = audio.createGain();
        o.type = 'square'; o.frequency.value = 880;
        g.gain.setValueAtTime(0.0001, t0 + i * 0.45);
        g.gain.exponentialRampToValueAtTime(0.25, t0 + i * 0.45 + 0.02);
        g.gain.exponentialRampToValueAtTime(0.0001, t0 + i * 0.45 + 0.3);
        o.connect(g).connect(audio.destination);
        o.start(t0 + i * 0.45); o.stop(t0 + i * 0.45 + 0.32);
      }
      api.beeps++;
    } catch (e) { /* no audio: the flash still shows */ }
  }
  // timers persist in localStorage[STORE].timers ([{id, end, sec, what}], end = epoch ms) so a reload or a tab the
  // tablet threw away brings them back; one that ran out meanwhile shows 'finished while away'. A sleeping tablet runs
  // no script: it cannot beep then (the tray says so).
  const timers = [];
  let tray = null, tick = 0;
  const fmt = (s) => { s = Math.max(0, Math.ceil(s)); const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60;
    return (h ? h + ':' + String(m).padStart(2, '0') : m) + ':' + String(x).padStart(2, '0'); };
  function saveTimers() {
    const j = load();                                           // fresh: the manual page writes the same key
    j.timers = timers.map((t) => ({ id: t.id, end: t.end, sec: t.sec, what: t.what }));
    if (!j.timers.length) delete j.timers;
    save(j);
  }
  function ensureTray() {
    if (tray) return;
    tray = document.createElement('div'); tray.id = 'timers'; document.body.appendChild(tray);
    const n = document.createElement('div'); n.className = 'note';
    n.textContent = 'A sleeping tablet or a closed page does not beep; the timer comes back when you open this page again.' +
      (navigator.wakeLock ? ' The screen stays on while a timer runs.' : ' Keep the screen on yourself (this address cannot).');
    tray.appendChild(n);
  }
  function dropTray() {
    if (tray && !timers.length) { tray.remove(); tray = null; }
    wake();
  }
  // keep the screen on while a timer runs: Wake Lock exists only on https / localhost (not on the plain-http LAN
  // address), so elsewhere the tray note is all there is (review R5-CT1)
  let lock = null;
  async function wake() {
    const want = timers.some((t) => !t.done) && !document.hidden;
    try {
      if (want && !lock && navigator.wakeLock) { lock = await navigator.wakeLock.request('screen'); lock.addEventListener('release', () => { lock = null; }); }
      else if (!want && lock) { await lock.release(); lock = null; }
    } catch (e) { lock = null; }
    if (tray) tray.dataset.wake = lock ? 'on' : 'off';
  }
  function start(sec, what, end = null) {
    const id = (what || '') + '|' + sec;
    const old = timers.find((t) => t.id === id && !t.done);
    if (old && end == null) {                                   // second click on the same button: show the running one
      old.el.classList.remove('pulse'); void old.el.offsetWidth; old.el.classList.add('pulse');
      return old;
    }
    ensureTray();
    // the click is a user gesture: create / resume the audio context now so the beep at the end may play
    if (end == null) try { audio = audio || new (window.AudioContext || window.webkitAudioContext)(); if (audio.state === 'suspended') audio.resume(); } catch (e) { /* none */ }
    const el = document.createElement('div'); el.className = 'tm';
    const left = document.createElement('span'); left.className = 'left';
    const w = document.createElement('span'); w.className = 'what'; w.textContent = what || '';
    const x = document.createElement('button'); x.textContent = '✕'; x.title = 'stop / dismiss';
    el.append(left, w, x); tray.appendChild(el);
    const t = { id, end: end != null ? end : Date.now() + sec * 1000, sec, what, el, left, w, done: false };
    x.onclick = () => { el.remove(); timers.splice(timers.indexOf(t), 1); saveTimers(); dropTray(); };
    timers.push(t);
    if (end == null) saveTimers();
    update(); wake();
    if (!tick) tick = setInterval(update, 250);
    return t;
  }
  function update() {
    const now = Date.now();
    for (const t of timers) {
      const s = (t.end - now) / 1000;
      t.left.textContent = t.done ? 'done' : fmt(s);
      if (!t.done && s <= 0) {
        // ran out while this page was not running (reload, sleeping tablet, hidden tab): say so, beep only if seen
        const away = now - t.end > 3000 || document.hidden;
        t.done = true; t.el.classList.add('done'); t.left.textContent = 'done';
        t.el.querySelector('button').textContent = 'OK';
        if (away) {
          const a = document.createElement('span'); a.className = 'away';
          const ago = Math.round((now - t.end) / 60000);
          a.textContent = 'finished while away' + (ago >= 1 ? ` (${ago} min ago)` : '');
          t.w.appendChild(a); t.away = true;
        }
        if (!document.hidden) beep(3);
      }
    }
    if (!timers.some((t) => !t.done) && tick) { clearInterval(tick); tick = 0; wake(); }
  }
  document.addEventListener('visibilitychange', () => { if (!document.hidden) update(); wake(); });
  document.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button.timer');
    if (!b) return;
    e.preventDefault();
    start(+b.dataset.sec, b.dataset.what);
  });
  // 'start a new build' (manual page): untick every task and drop the timers (the manual clears the stored ticks)
  function reset() {
    for (const t of [...timers]) t.el.remove();
    timers.length = 0; dropTray();
    const j = load(); j.tasks = {}; delete j.timers; save(j);
    sync();
  }

  // ---------- one-time hint on touch screens ----------
  const touch = (window.matchMedia && matchMedia('(pointer: coarse)').matches) || navigator.maxTouchPoints > 0;
  let seen = false;
  try { seen = !!localStorage.getItem(HINT_KEY); } catch (e) { seen = true; }
  if (touch && !seen) {
    const h = document.createElement('div'); h.id = 'hint';
    const s = document.createElement('span');
    s.textContent = 'Tip: set this tablet\'s screen timeout longer (10 min or more) while you build: this page cannot keep the screen awake.';
    const ok = document.createElement('button'); ok.textContent = 'OK';
    ok.onclick = () => { h.hidden = true; try { localStorage.setItem(HINT_KEY, '1'); } catch (e) { /* none */ } };
    h.append(s, ok); document.body.appendChild(h);
  }

  const api = { timers, start, beep, sync, reset, beeps: 0, touch };
  window.cadWorkshop = api;                                    // for checks
  for (const t of (load().timers || [])) start(t.sec, t.what, t.end);     // restore after a reload
})();
