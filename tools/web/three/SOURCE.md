# three.js (vendored)

- Package: `three` 0.187.0 from the npm registry, https://registry.npmjs.org/three/-/three-0.187.0.tgz
- Integrity (sha512, checked on download 2026-12-18): `Qiu7R+Cmh8CstZsY1uJOSWnVlfo7ZtNLV7mF8Jltk3LB3AtDu9cRZlcnRKkAk8Y4z6KKw35z7Y7Urd7jWY8etA==`
- Licence: MIT, see `LICENSE` (copied unchanged from the package).
- Files: `build/three.module.js`, `build/three.core.js`, and from `examples/jsm/`: `loaders/GLTFLoader.js`,
  `controls/OrbitControls.js`, `utils/BufferGeometryUtils.js`, `utils/SkeletonUtils.js` (under `addons/`), unchanged.
- Used by the assembly-manual viewer (`tools/web/manual.js`, served by `tools/serve_docs.py` at `/web/`). Loaded from
  this folder only: no CDN, nothing sent anywhere.
