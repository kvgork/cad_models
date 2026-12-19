// Assembly manual viewer (served by tools/serve_docs.py at /manuals/<ASSY>).
// mode '3d': per step the parts already in are grey, each new part flies in along its push arrow in its legend colour
// (data: build/manuals/<ASSY>/manifest.json + pose .glb files from tools/manuals.py). mode 'slides': the README's
// step pictures as a slideshow. A 3D step with pose null (step 0 from a sorting-sheet picture) shows its picture. Everything is loaded from this server; nothing is sent anywhere.
const data = JSON.parse(document.getElementById('manual-data').textContent);
const $ = (id) => document.getElementById(id);
const stage = $('stage'), controls = $('controls'), status = $('status'), loading = $('loading');
const steps = data.steps;
let cur = 0, autoAll = false;

function btn(label, title, fn) {
  const b = document.createElement('button');
  b.textContent = label; b.title = title; b.onclick = fn;
  controls.appendChild(b);
  return b;
}
const sel = document.createElement('select');

function stepName(s, i) {
  return s.title || s.heading || `Step ${i + 1}`;
}

function showText(i) {
  const s = steps[i];
  $('steptitle').textContent = `${i + 1} / ${steps.length}: ${stepName(s, i)}`;
  if (s.heading && s.title && s.heading !== s.title) $('steptitle').textContent += ` (${s.heading})`;
  $('steptext').innerHTML = s.html || '';
  const lg = $('legend');
  lg.innerHTML = '';
  for (const n of (s.new || [])) {
    const d = document.createElement('div');
    const sw = document.createElement('span'); sw.className = 'sw'; sw.style.background = n.colour;
    const t = document.createElement('pre'); t.textContent = n.label;
    d.append(sw, t); lg.appendChild(d);
  }
  if (data.mode === '3d' && !(s.new || []).length) lg.innerHTML = s.pose == null ? '<i>preparation: the picture shows every part</i>' : '<i>no new parts in this step</i>';
  sel.value = String(i);
}

if (data.mode === 'slides') {
  loading.remove();
  const img = document.createElement('img'); img.className = 'pic'; stage.appendChild(img);
  let sub = 0, timer = null;
  const show = (i, k = 0) => {
    cur = (i + steps.length) % steps.length; sub = k;
    img.src = steps[cur].images[sub]; img.alt = stepName(steps[cur], cur);
    showText(cur);
    status.textContent = steps[cur].images.length > 1 ? `picture ${sub + 1} of ${steps[cur].images.length}` : '';
  };
  const next = () => (sub + 1 < steps[cur].images.length ? show(cur, sub + 1) : show(cur + 1));
  btn('⏮ back', 'previous step', () => show(cur - 1));
  const play = btn('▶ auto-play', 'show every picture in turn (5 s each)', () => {
    if (timer) { clearInterval(timer); timer = null; play.classList.remove('on'); return; }
    timer = setInterval(next, 5000); play.classList.add('on');
  });
  btn('next ⏭', 'next step / picture', next);
  steps.forEach((s, i) => sel.add(new Option(`${i + 1}. ${stepName(s, i)}`, String(i))));
  sel.onchange = () => show(+sel.value); controls.appendChild(sel);
  document.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') next(); else if (e.key === 'ArrowLeft') show(cur - 1);
  });
  show(0);
} else {
  start3d().catch((e) => { loading.textContent = 'viewer failed: ' + e; console.error(e); });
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

  async function pose(k) {
    if (poses.has(k)) return poses.get(k);
    const p = data.poses[k];
    loading.style.display = 'flex';
    loading.textContent = `loading the 3D model (${(p.bytes / 1e6).toFixed(1)} MB)…`;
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
    loading.style.display = 'none';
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

  // animation state of the current step
  let anim = null, playing = true, holdUntil = 0;
  const DUR = 1.1;                                           // s per part

  function aimCamera(c) {
    const [x, y, z] = c.target, d = c.distance, yaw = c.yaw, pit = c.pitch;
    orbit.target.set(x, y, z);
    // SolidCraft snapshot camera: yaw 0 looks from -Y, 90 from -X, 180 from +Y; pitch > 0 from above
    camera.position.set(x - d * Math.sin(yaw) * Math.cos(pit), y - d * Math.cos(yaw) * Math.cos(pit), z + d * Math.sin(pit));
    camera.near = Math.max(0.5, d / 200); camera.far = d * 50; camera.updateProjectionMatrix();
    orbit.update();
  }

  async function show(i, autoplay = true) {
    cur = (i + steps.length) % steps.length;
    const s = steps[cur];
    showText(cur);
    pic.src = s.png_url;
    if (s.pose === null || s.pose === undefined) {
      // picture-only step (step 0 of a folder whose prep picture is the sorting sheet): the README picture, no 3D
      pic.hidden = false; pic.dataset.forced = '1'; picBtn.classList.add('on');
      loading.style.display = 'none';
      arrows.clear();
      anim = { parts: [], t: 0, total: 0.3, stagger: 0 };
      status.textContent = 'Preparation step: picture only (no 3D data for this step).';
      playing = autoplay; if (!playing) anim.t = anim.total; holdUntil = 0;
      playBtn.textContent = playing ? '⏸ pause' : '▶ play';
      return;
    }
    if (pic.dataset.forced) { pic.hidden = true; delete pic.dataset.forced; picBtn.classList.remove('on'); }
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
    const parts = [];
    s.new.forEach((n, k) => {
      const o = v.bodies.get(n.body);
      if (!o) return;
      const p = push.get(n.body);
      let off = null;
      if (p) {
        // travel along -dir (world) -> the body's parent frame
        const w = new THREE.Vector3(...p.dir).normalize().multiplyScalar(-p.travel);
        const inv = new THREE.Matrix3().setFromMatrix4(o.parent.matrixWorld).invert();
        off = w.applyMatrix3(inv);
      }
      parts.push({ o, colour: n.colour, off });
    });
    for (const p of s.pushes) if (p.tail) arrows.add(makeArrow(p.tail, p.dir, s.new.find((n) => n.body === p.body)?.colour || '#888'));
    const stagger = parts.length > 1 ? Math.min(0.7, 4.0 / parts.length) : 0;
    anim = { parts, t: 0, total: (parts.length ? (parts.length - 1) * stagger + DUR : 0.3), stagger };
    aimCamera(s.camera);
    const miss = (s.missing || []).length;
    status.textContent = (miss ? `${miss} part(s) of this step are not in the 3D data. ` : '') +
      'Drag to turn, right-drag to pan, wheel to zoom.';
    playing = autoplay;
    if (!playing) anim.t = anim.total;                      // stepping by hand while paused: show the end state
    holdUntil = 0;
    applyAnim();
    playBtn.textContent = playing ? '⏸ pause' : '▶ play';
  }

  const ease = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
  function applyAnim() {
    if (!anim) return;
    anim.parts.forEach((p, k) => {
      const u = ease((anim.t - k * anim.stagger) / DUR);
      p.o.visible = true;
      p.o.position.copy(p.o.userData.home);
      if (p.off) {
        p.o.position.addScaledVector(p.off, 1 - u);
        setMat(p.o, p.colour, Math.min(1, 0.25 + 3 * u));
      } else {
        setMat(p.o, p.colour, Math.max(0.02, u));          // no push direction: fades in where it sits
      }
    });
  }

  btn('⏮ back', 'previous step (←)', () => show(cur - 1, playing || autoAll));
  const playBtn = btn('⏸ pause', 'play / pause (space)', () => {
    if (!anim) return;
    if (!playing && anim.t >= anim.total) anim.t = 0;
    playing = !playing; playBtn.textContent = playing ? '⏸ pause' : '▶ play';
  });
  btn('⟲ replay', 'replay this step', () => { if (anim) { anim.t = 0; playing = true; playBtn.textContent = '⏸ pause'; } });
  btn('next ⏭', 'next step (→)', () => show(cur + 1, true));
  const allBtn = btn('▶▶ auto-play all', 'play every step in turn', () => {
    autoAll = !autoAll; allBtn.classList.toggle('on', autoAll);
    if (autoAll) show(cur, true);
  });
  const picBtn = btn('picture', 'show the README picture of this step instead of the 3D view', () => {
    pic.hidden = !pic.hidden; picBtn.classList.toggle('on', !pic.hidden);
  });
  btn('reset view', 'back to the step camera', () => { if (steps[cur].camera) aimCamera(steps[cur].camera); });
  steps.forEach((s, i) => sel.add(new Option(`${i + 1}. ${stepName(s, i)}`, String(i))));
  sel.onchange = () => show(+sel.value, true); controls.appendChild(sel);
  document.addEventListener('keydown', (e) => {
    if (e.target.tagName === 'SELECT') return;
    if (e.key === 'ArrowRight') show(cur + 1, true);
    else if (e.key === 'ArrowLeft') show(cur - 1, true);
    else if (e.key === ' ') { e.preventDefault(); playBtn.click(); }
  });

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
  }
  new ResizeObserver(resize).observe(stage);
  resize();

  let last = performance.now();
  let frames = 0;
  renderer.setAnimationLoop(() => {
    frames++;
    document.body.dataset.frames = frames;                 // for headless checks
    if (anim) document.body.dataset.t = anim.t.toFixed(2);
    const now0 = performance.now();
    const dt = Math.min(0.25, (now0 - last) / 1000);
    last = now0;
    if (anim && playing && anim.t < anim.total) {
      anim.t = Math.min(anim.total, anim.t + dt);
      applyAnim();
    } else if (anim && playing && autoAll) {
      const now = performance.now();
      if (!holdUntil) holdUntil = now + 2500;               // hold the finished step, then go on
      else if (now > holdUntil) { holdUntil = 0; if (cur + 1 < steps.length) show(cur + 1, true); else { autoAll = false; allBtn.classList.remove('on'); } }
    }
    orbit.update();
    renderer.render(scene, camera);
    renderInset();
  });
  window.manualViewer = { show, get step() { return cur; }, get anim() { return anim; }, poses };   // for checks
  // ?step=N (1-based) &t=S: open at that step, paused S seconds into its animation (links and checks)
  const q = new URLSearchParams(location.search);
  const s0 = Math.max(0, Math.min(steps.length - 1, (+q.get('step') || 1) - 1));
  await show(s0, !q.has('t'));
  if (q.has('t')) { anim.t = Math.min(anim.total, +q.get('t')); applyAnim(); }
  if (q.has('auto')) allBtn.click();                       // ?auto: start 'auto-play all'
  document.body.dataset.ready = '1';
}
