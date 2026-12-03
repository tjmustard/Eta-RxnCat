# Licence record: openconf

openconf is a core Python dependency from v0.10.0. Python wheels are judged by
`tools/licence_gate.py`; this record adds what the gate cannot see. External, never-shipped
components are listed in [`../licence-inventory.md`](../licence-inventory.md).

| Component | Version | Licence | Runtime closure (installed with it) | Bundled third-party data | How Eta-RxnCat uses it | Provenance |
|---|---|---|---|---|---|---|
| openconf (Rowan; Corin Wagen) | 0.0.21, pinned `==` | MIT (`License-Expression: MIT`) | numpy (2.4.6 with the `mlip-uma` extra, 2.5.5 otherwise); rdkit 2026.9.2 (BSD-3-Clause); Pillow 13.0.0 (MIT-CMU, through rdkit) | CSD-derived torsion statistics as redistributed in RDKit (BSD-3): openconf's `data/torsion_library.json`, "derived from RDKit CrystalFF torsionPreferences_v2.in" | imported by `eta_rxncat.conformers.openconf_sampler`, public names only; not vendored | PyPI wheel `openconf-0.0.21-py3-none-any.whl`, `sha256:9c6bc88417f2eb1a45705b546c5f13d5e6a0f865f64950ddca64b710d499d455` (`uv.lock`); source <https://github.com/rowansci/openconf>, tag `v0.0.21`, commit `fdc1af5` |

Checked with `tools/licence_gate.py --profile base` on a runtime-only environment from the lock:
14 packages, 0 failures; `openconf 0.0.21 ... MIT pass`.

The exit plan (mission L-7): an exact pin and lock hash; an upgrade is its own slice; the fallback
is vendoring the MIT package with its notices and RDKit's.
