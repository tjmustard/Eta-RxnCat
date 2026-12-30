# Synthetic old-format files

Every file here is **invented**. None comes from a paper, a supplementary file or any reaction.

`make_synthetic.py` writes them as plain dictionaries in the old layout (ensemble `members[]`,
`merges[]`, `excluded[]`; run record `species[]`, `candidates[].records[]`, `gates[]`, `runs[]`,
`selectivity[]`), with none of the later optional fields, from four-atom toy molecules whose
coordinates and numbers are made up on the spot. The script refuses a dictionary the model would
change when it writes it back. v0.10.7 slice 06 took the geometry of Liu 2013 and Cheong 2004 out of the old
fixtures of v0.6.0 and v0.7.0; these files keep the same checks (an old record still reads, and
re-serialises to the same bytes) on data that holds no published structure.

| File | Stands in for |
| --- | --- |
| `v0.6.0/synthetic_v060_ensemble.json` | the v0.6.0 TS ensemble block |
| `v0.7.0/synthetic_v070_ensemble_and_fallback.json` | the v0.7.0 ensemble and fallback blocks |
| `v0.7.0/synthetic_v070_a.runrecord.json`, `synthetic_v070_b.runrecord.json` | the v0.7.0 run records |
| `v0.9.0/synthetic_v090_run_data.json` | the v0.9.0 review document `run_data.json` (v0.10.7 slice 10): the key names and sections of the toy file it replaces, three invented four-atom species, no section that came later |

Regenerate: `uv run --no-sync python tests/data/old_format/make_synthetic.py [<out directory>]`.
A test (`tests/unit/test_old_numbers.py`) runs it into a temporary directory and compares every file
byte for byte.
