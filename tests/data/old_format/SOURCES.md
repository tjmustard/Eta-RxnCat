# Synthetic old-format files

Every file here is **invented**. None comes from a paper, a supplementary file or any reaction.

`make_synthetic.py` writes them from three- and four-atom toy molecules whose coordinates are made
up on the spot. v0.10.7 slice 06 took the geometry of Liu 2013 and Cheong 2004 out of the old
fixtures of v0.6.0 and v0.7.0; these files keep the same checks (an old record still reads, and
re-serialises to the same bytes) on data that holds no published structure.

| File | Stands in for |
| --- | --- |
| `v0.6.0/synthetic_v060_ensemble.json` | the v0.6.0 TS ensemble block |
| `v0.7.0/synthetic_v070_ensemble_and_fallback.json` | the v0.7.0 ensemble and fallback blocks |
| `v0.7.0/synthetic_v070_a.runrecord.json`, `synthetic_v070_b.runrecord.json` | the v0.7.0 run records |

Regenerate: `uv run --no-sync python tests/data/old_format/make_synthetic.py [<out directory>]`.
A test (`tests/unit/test_old_numbers.py`) runs it into a temporary directory and compares every file
byte for byte.
