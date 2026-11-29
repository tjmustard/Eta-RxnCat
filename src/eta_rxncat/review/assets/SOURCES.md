# Vendored review-bundle assets

`eta-view.js` is eta's own (MIT). `3Dmol-min.js` and `LICENSE-3Dmol.txt` are 3Dmol.js 2.5.5,
and `cytoscape.min.js` is Cytoscape.js 3.35.0 (below), each copied unmodified from its npm
tarball. No Python module imports them. The bundle writer copies the files it lists in
`BUNDLE_ASSETS`.

## 3Dmol.js

| Item | Value |
|---|---|
| Package | `3dmol` 2.5.5 (published 2026-05-22) |
| Tarball | <https://registry.npmjs.org/3dmol/-/3dmol-2.5.5.tgz> |
| Retrieved | 2026-11-26 |
| Tarball integrity (`npm view 3dmol@2.5.5 dist.integrity`) | `sha512-kqNHouGqq3YfW58174tdERvm0XYTmP0tavQKOqIw1ouc2OJ7epkXEFrtEkVXV0clBZT2Ze2xHRC/qxX0u0qCdw==` |
| `3Dmol-min.js` (`package/build/3Dmol-min.js`, 537792 bytes) sha256 | `f7cc78921ae72e7623e89cdd111434f58c2efddd2ffda1cd212644b406fb8016` |
| `LICENSE-3Dmol.txt` (`package/LICENSE`) sha256 | `4c6eaaed856f3f28a3b1a98e74f4a8a71618de7d51ea4155c29f6f793bcef861` |

### Licence inventory

3Dmol.js is BSD-3-Clause (`LICENSE-3Dmol.txt`, which also carries the licence text of the code it
incorporates). Components in the minified file:

| Component | Licence | Notes |
|---|---|---|
| 3Dmol.js | BSD-3-Clause | University of Pittsburgh and contributors |
| GLmol | MIT or LGPL-3.0 (dual) | **eta elects MIT** |
| three.js | MIT | |
| jQuery | MIT | |
| iobuffer | MIT | runtime dependency |
| netcdfjs | MIT | runtime dependency |
| upng-js | MIT | runtime dependency |
| pako | MIT AND Zlib | runtime dependency |

The minified file contains download URLs (RCSB, PubChem); the bundle page's policy
`connect-src 'none'` blocks them.

## Cytoscape.js

| Item | Value |
|---|---|
| Package | `cytoscape` 3.35.0 (published 2026-11-10; GitHub tag v3.35.0, commit `72c580c2ba4b1b4e774bf36f5b9030e327b75e1c`) |
| Tarball | <https://registry.npmjs.org/cytoscape/-/cytoscape-3.35.0.tgz> (1406928 bytes) |
| Retrieved | 2026-11-29 |
| Tarball integrity (`dist.integrity`) | `sha512-sMvBIXiGMnhkCaWz2R06FwF/27MNlS+Tqvi17foO9UhnUg3XGZccKjxsvEqQFAQYMSSZmN5SxYzUYlQ0DOJJ3g==` |
| Tarball shasum (`dist.shasum`) | `2049a927b5f2cf9501e23cadeb27e59d831ea750` |
| `cytoscape.min.js` (`package/dist/cytoscape.min.js`, 442752 bytes) sha256 | `71fa9ebec21a7ca2c40cff6aacc30d1f6464e363662ad4b2c197e1adc770cd94` |
| `LICENSE-cytoscape.txt` (`package/LICENSE`, then the three bundled notices) sha256 | `b69b668107f802d2aca9aed41676c73d964d72d1cc4c9ed8bc41f6cfeff237ce` |

The first part of `LICENSE-cytoscape.txt` is `package/LICENSE` byte for byte (sha256
`eb319c6e6f233607f71e8e2f450391751883cfc0eeb3ca7ef574c13d1d9c2203`, equal to the tag's). No
Cytoscape extension is vendored.

### Licence inventory

Everything in the minified file is MIT. The tarball's `package.json` lists no runtime dependency,
but the minified build bundles three of its development dependencies and does not carry their
notices, so `LICENSE-cytoscape.txt` does. Versions come from the tag's `package-lock.json`.

| Component | Licence | Notes |
|---|---|---|
| Cytoscape.js | MIT | The Cytoscape Consortium |
| heap 0.2.7 | MIT | bundled; notice in `LICENSE-cytoscape.txt` |
| lodash 4.18.1 | MIT | bundled (debounce, get, set, toPath and internals) |
| gl-matrix 3.4.3 | MIT | bundled (mat3, the opt-in WebGL renderer) |
| Thenable promise (R. S. Engelschall) | MIT | in the sources; notice in the file |
| bezier-easing (G. Renaudeau) | MIT | in the sources; notice in the file |
| spring RK4 (adapted from Framer.js, K. Bok) | MIT | in the sources; notice in the file |
| event object (based on jQuery) | MIT | in the sources; comment stripped in the minified file |

### Reviewed sink hits

A scan of `cytoscape.min.js` (2026-11-27, resolve measurement PM5) found 8 hits and **no network
sink** (no `fetch`, `XMLHttpRequest`, `WebSocket`, `EventSource`, `importScripts`, `Worker`,
`createObjectURL`, `eval`, `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`,
`sendBeacon`, `import()` or `postMessage`):

- one `Function("return this")()`, lodash's global-object fallback, reached only when `self` and
  `global` are both missing, which does not happen in a browser;
- one `new Blob`, in the PNG/JPG export (`cy.png({output: "blob"})`), which makes no request and
  which eta does not call;
- one `createElement("style")`, which adds a container rule (`position: relative`). The page's
  `style-src 'unsafe-inline'` allows it;
- five `http(s)://` URLs, all inside licence comments.

At run time, under the bundle's unchanged policy from `file://`, headless Chrome and Playwright
Firefox reported **0** policy violations (PM5, on a test page).
