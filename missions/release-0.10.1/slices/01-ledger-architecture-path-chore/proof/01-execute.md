---
slice: OPR.0.10.1.1
candidate_sha: 14dfb68c03e5cd3361a49186df155c3764b66c15
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: dry updater over 2f7b09c~1..2f7b09c
  flags the five nodes before and none after; each list one shorter; validate
  ok"
---

# Slice 01 builder evidence (not a QA verdict)

Start `2a428f9`. `TMPDIR=<home>/.cache/eta-rxncat-tmp`; framework scripts with `python3`.
No engine ran and no product code changed; the pytest suite was not run (lead notes).

## Dry updater BEFORE the edits (requirement 3)

`python3 .agents/scripts/hypergraph_updater.py --from-diff 2f7b09c~1..2f7b09c --json` — exit 0

```text
{
  "nodes": [
    "eta_rxncat_cli",
    "eta_rxncat_core",
    "eta_rxncat_hw_probe",
    "eta_rxncat_scaffold",
    "eta_rxncat_store"
  ],
  "blast_radius": [
    "eta_rxncat_casestudy",
    "eta_rxncat_cli",
    "eta_rxncat_conformers",
    "eta_rxncat_core",
    "eta_rxncat_energetic_span",
    "eta_rxncat_engines",
    "eta_rxncat_enumerator",
    "eta_rxncat_hw_probe",
    "eta_rxncat_integration",
    "eta_rxncat_mapping",
    "eta_rxncat_optimize",
    "eta_rxncat_reporting",
    "eta_rxncat_review",
    "eta_rxncat_scaffold",
    "eta_rxncat_scheduler",
    "eta_rxncat_selectivity",
    "eta_rxncat_species_runner",
    "eta_rxncat_store",
    "eta_rxncat_thermo",
    "eta_rxncat_topology_audit"
  ],
  "unmapped": [
    "missions/release-0.9.0/PROGRESS.md",
    "missions/release-0.9.0/slices/07-verdict/PROGRESS.md",
    "missions/release-0.9.0/slices/07-verdict/PROOF.md",
    "missions/release-0.9.0/slices/07-verdict/SPEC.md",
    "missions/release-0.9.0/slices/07-verdict/proof/07-qa.md"
  ],
  "code_graph": {
    "status": "unsupported",
    "components": []
  },
  "lore_stale_candidates": [
    "ADR-0089",
    "ADR-0090"
  ]
}
```

## The five ensure-node calls

```text
$ python3 .agents/scripts/hyper_ledger.py ensure-node --id eta_rxncat_cli --files 'src/eta_rxncat/cli.py,src/eta_rxncat/__main__.py,tests/unit/cli/**,pyproject.toml,uv.lock,docs/prd/v0.1.0/DISCREPANCIES.md' --allow-shared
ensure-node eta_rxncat_cli: written
exit: 0
$ python3 .agents/scripts/hyper_ledger.py ensure-node --id eta_rxncat_core --files 'src/eta_rxncat/core/**,tests/unit/core/**,tests/data/**,docs/prd/v0.1.0/DISCREPANCIES.md,src/eta_rxncat/core/run_plan_models.py,src/eta_rxncat/core/__init__.py' --allow-shared
ensure-node eta_rxncat_core: written
exit: 0
$ python3 .agents/scripts/hyper_ledger.py ensure-node --id eta_rxncat_hw_probe --files 'src/eta_rxncat/utils/**,tests/unit/utils/**,tests/gpu/**,docs/prd/v0.1.0/DISCREPANCIES.md' --allow-shared
ensure-node eta_rxncat_hw_probe: written
exit: 0
$ python3 .agents/scripts/hyper_ledger.py ensure-node --id eta_rxncat_scaffold --files 'pyproject.toml,uv.lock,.python-version,.github/**,README.md,AGENTS.md,.gitignore,docs/**,src/eta_rxncat/__init__.py,src/eta_rxncat/py.typed,tests/unit/test_package.py,tests/conftest.py,tests/json_close.py,tools/**,tests/unit/tools/**,media/**,CHANGELOG.md,LICENSE,tests/unit/test_identity.py,tests/unit/test_media.py,tests/unit/test_test_policy.py,docs/prd/PLAN_DISCREPANCIES.md,docs/prd/v0.7.0/ACCEPTANCE_RESULT.json,tests/fixtures/.gitkeep,tests/candidate_outputs/.gitkeep,tools/licence_gate.py,tests/unit/tools/test_licence_gate.py,docs/licence-inventory.md,tools/engine_reachable.py,tests/unit/test_doc_refs.py,lore_hypergraph.yml,tools/quality_record_v071.py,docs/prd/v0.7.1/QUALITY_RESULT.json,docs/prd/v0.7.0/DISCREPANCIES.md,tests/unit/test_references.py,docs/prd/v0.8.0/ACCEPTANCE_RESULT.json,docs/prd/v0.8.0/DISCREPANCIES.md,tests/unit/test_publish_scrub.py' --allow-shared
ensure-node eta_rxncat_scaffold: written
exit: 0
$ python3 .agents/scripts/hyper_ledger.py ensure-node --id eta_rxncat_store --files 'src/eta_rxncat/store/**,tests/unit/store/**,docs/prd/v0.1.0/DISCREPANCIES.md,src/eta_rxncat/store/artifact_store.py' --allow-shared
ensure-node eta_rxncat_store: written
exit: 0
```

## Files lists before and after, with counts (requirement 1)

### eta_rxncat_cli: 7 -> 6

Before:

```text
src/eta_rxncat/cli.py
src/eta_rxncat/__main__.py
tests/unit/cli/**
pyproject.toml
uv.lock
docs/prd/v0.1.0/DISCREPANCIES.md
spec/compiled/architecture.yml
```

After:

```text
src/eta_rxncat/cli.py
src/eta_rxncat/__main__.py
tests/unit/cli/**
pyproject.toml
uv.lock
docs/prd/v0.1.0/DISCREPANCIES.md
```

### eta_rxncat_core: 7 -> 6

Before:

```text
src/eta_rxncat/core/**
tests/unit/core/**
tests/data/**
docs/prd/v0.1.0/DISCREPANCIES.md
spec/compiled/architecture.yml
src/eta_rxncat/core/run_plan_models.py
src/eta_rxncat/core/__init__.py
```

After:

```text
src/eta_rxncat/core/**
tests/unit/core/**
tests/data/**
docs/prd/v0.1.0/DISCREPANCIES.md
src/eta_rxncat/core/run_plan_models.py
src/eta_rxncat/core/__init__.py
```

### eta_rxncat_hw_probe: 5 -> 4

Before:

```text
src/eta_rxncat/utils/**
tests/unit/utils/**
tests/gpu/**
docs/prd/v0.1.0/DISCREPANCIES.md
spec/compiled/architecture.yml
```

After:

```text
src/eta_rxncat/utils/**
tests/unit/utils/**
tests/gpu/**
docs/prd/v0.1.0/DISCREPANCIES.md
```

### eta_rxncat_scaffold: 39 -> 38

Before:

```text
pyproject.toml
uv.lock
.python-version
.github/**
README.md
AGENTS.md
.gitignore
docs/**
src/eta_rxncat/__init__.py
src/eta_rxncat/py.typed
tests/unit/test_package.py
tests/conftest.py
tests/json_close.py
spec/compiled/architecture.yml
tools/**
tests/unit/tools/**
media/**
CHANGELOG.md
LICENSE
tests/unit/test_identity.py
tests/unit/test_media.py
tests/unit/test_test_policy.py
docs/prd/PLAN_DISCREPANCIES.md
docs/prd/v0.7.0/ACCEPTANCE_RESULT.json
tests/fixtures/.gitkeep
tests/candidate_outputs/.gitkeep
tools/licence_gate.py
tests/unit/tools/test_licence_gate.py
docs/licence-inventory.md
tools/engine_reachable.py
tests/unit/test_doc_refs.py
lore_hypergraph.yml
tools/quality_record_v071.py
docs/prd/v0.7.1/QUALITY_RESULT.json
docs/prd/v0.7.0/DISCREPANCIES.md
tests/unit/test_references.py
docs/prd/v0.8.0/ACCEPTANCE_RESULT.json
docs/prd/v0.8.0/DISCREPANCIES.md
tests/unit/test_publish_scrub.py
```

After:

```text
pyproject.toml
uv.lock
.python-version
.github/**
README.md
AGENTS.md
.gitignore
docs/**
src/eta_rxncat/__init__.py
src/eta_rxncat/py.typed
tests/unit/test_package.py
tests/conftest.py
tests/json_close.py
tools/**
tests/unit/tools/**
media/**
CHANGELOG.md
LICENSE
tests/unit/test_identity.py
tests/unit/test_media.py
tests/unit/test_test_policy.py
docs/prd/PLAN_DISCREPANCIES.md
docs/prd/v0.7.0/ACCEPTANCE_RESULT.json
tests/fixtures/.gitkeep
tests/candidate_outputs/.gitkeep
tools/licence_gate.py
tests/unit/tools/test_licence_gate.py
docs/licence-inventory.md
tools/engine_reachable.py
tests/unit/test_doc_refs.py
lore_hypergraph.yml
tools/quality_record_v071.py
docs/prd/v0.7.1/QUALITY_RESULT.json
docs/prd/v0.7.0/DISCREPANCIES.md
tests/unit/test_references.py
docs/prd/v0.8.0/ACCEPTANCE_RESULT.json
docs/prd/v0.8.0/DISCREPANCIES.md
tests/unit/test_publish_scrub.py
```

### eta_rxncat_store: 5 -> 4

Before:

```text
src/eta_rxncat/store/**
tests/unit/store/**
docs/prd/v0.1.0/DISCREPANCIES.md
spec/compiled/architecture.yml
src/eta_rxncat/store/artifact_store.py
```

After:

```text
src/eta_rxncat/store/**
tests/unit/store/**
docs/prd/v0.1.0/DISCREPANCIES.md
src/eta_rxncat/store/artifact_store.py
```

## Whole-ledger comparison (parsed YAML, every node and top-level key)

```text
node ids identical: True (20 -> 20)
eta_rxncat_cli: changed fields ['files']
    files 7 -> 6
    removed: ['spec/compiled/architecture.yml']
    added: []
    equals old minus ledger, same order: True
eta_rxncat_core: changed fields ['files']
    files 7 -> 6
    removed: ['spec/compiled/architecture.yml']
    added: []
    equals old minus ledger, same order: True
eta_rxncat_hw_probe: changed fields ['files']
    files 5 -> 4
    removed: ['spec/compiled/architecture.yml']
    added: []
    equals old minus ledger, same order: True
eta_rxncat_scaffold: changed fields ['files']
    files 39 -> 38
    removed: ['spec/compiled/architecture.yml']
    added: []
    equals old minus ledger, same order: True
eta_rxncat_store: changed fields ['files']
    files 5 -> 4
    removed: ['spec/compiled/architecture.yml']
    added: []
    equals old minus ledger, same order: True
```

## Validate (requirement 2)

`python3 .agents/scripts/hyper_ledger.py validate` — exit 0

```text
validate: ok
```

## Dry updater AFTER the edits (requirement 3)

`python3 .agents/scripts/hypergraph_updater.py --from-diff 2f7b09c~1..2f7b09c --json` — exit 0

```text
{
  "nodes": [],
  "blast_radius": [],
  "unmapped": [
    "missions/release-0.9.0/PROGRESS.md",
    "missions/release-0.9.0/slices/07-verdict/PROGRESS.md",
    "missions/release-0.9.0/slices/07-verdict/PROOF.md",
    "missions/release-0.9.0/slices/07-verdict/SPEC.md",
    "missions/release-0.9.0/slices/07-verdict/proof/07-qa.md",
    "spec/compiled/architecture.yml"
  ],
  "code_graph": {
    "status": "unsupported",
    "components": []
  },
  "lore_stale_candidates": []
}
```

The ledger path now shows in `unmapped`: no node lists it, which is the intent.

## Gates before the commit

- `python3 tools/publish_scrub.py` — exit 0 (0 violations)
- `python3 .agents/scripts/hyper_spec.py lint missions/release-0.10.1/slices/01-ledger-architecture-path-chore` — exit 0
- `python3 .agents/scripts/hyper_spec.py lint --mission missions/release-0.10.1` — exit 0

Note (rebase onto v0.10.0): when this was recorded, v0.10.1's two lore proposals had the ids
v0.10.0 then released for other decisions. They were re-proposed as ADR-0089 and ADR-0090, and
the ids above are the new ones.
