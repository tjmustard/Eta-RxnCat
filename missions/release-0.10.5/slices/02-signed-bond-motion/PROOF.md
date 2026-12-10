# PROOF - OPR.0.10.5.2 G-E, the signed bond-motion TS check, in its own opt-in module (TJ Q-K1 A; per-bond score per TJ's 12-08 rule)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-builder.md - guard CLEAR: suites: extras 5787p/1s exit 0, no-extras 5773p + 11 setup-only failures re-run green (105p); 102 shipped ts_opt keys byte-equal Start vs end; prfo.py sha unchanged; 6/7 mutations caught (M2c equivalent); noise 10x=0.0159 <= 0.02
- proof/02-qa.md - qa PASS: audit PASS ddb7628..9a92f1c: both forks full green (extras 5786p/1s, no-extras 5783p/4s), ruff/format/mypy/scrub 0; 102 shipped ts_opt keys byte-equal (re-run); prfo.py sha unchanged; noise re-derived 10x=0.0159<=0.02; 11/13 mutations caught (M2c equivalent, M7 test gap)

## Residue / caveats

[What is not covered, and where it is tracked]
