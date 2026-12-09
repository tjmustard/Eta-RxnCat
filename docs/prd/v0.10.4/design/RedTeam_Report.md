---
hacf_schema: 1
hacf_type: RedTeam_Report
judged: Draft_PRD.md sha256 cf192ccb712b74f49e6fe8d1da77335a4fe532436243188ed1c8bd473d4a3d17 (rev 0); README.md 60fdea2ecab56a390b3afc2d9aa6fe88929e1773b8b839f988e3d55890cb0554
code_base: c9ac49c (read with git show / git archive; main checkout untouched)
for: spec-resolve (/hyper-resolve) via orch-lead
---

# Red Team Report: eta v0.10.4 (structure identity gate, then conformer ensembles)

Red team, 2026-12-06. Planning only: nothing compiled, committed or run on an engine. Every code fact below was
read at `c9ac49c` (`git show`, or a `git archive c9ac49c` export in scratch). Every number I rely on comes from
my own scripts (§ Offline checks); the architect's scratch was not read. I listed the names of some
`tests/candidate_outputs/` paths once (via `git ls-tree`, filtering too late). I opened none of them and none
of them is evidence here.

## Severity counts

| Critical | High | Medium | Low | Info |
|---|---|---|---|---|
| 0 | 2 | 8 | 5 | 1 |

**Verdict.** Part 1's rule is sound. `same_chemistry` catches every named transfer and none of the false
positives I hunted. The problems are in how the draft is wired, not in the chemistry. Two plan items cannot
be built as written against the tests that pin the shipped cases: RT-01 (Q-I1 = A edits a shipped plan) and
RT-02 (ensemble plans and mirrored rows inside `case.yaml`). Resolve must rule on both before compile. One
new TJ row, Q-I6, asks what ships if an ensemble row fails its gate.

## Findings

| Id | Sev | Title | Lore / ledger ids |
|---|---|---|---|
| RT-01 | High | Q-I1 = A, as drafted, edits NHC's shipped `uma.plan.yaml` and `case.yaml`. Both are pinned. | ADR-0074, ADR-0003; SR-2 |
| RT-02 | High | Ensemble plans and mirrored rows in `case.yaml` break the case tooling and the case pins | ADR-0027, ADR-0049 |
| RT-03 | Medium | TJ's "failed TSs were H transfers" (Ru GFN2 TS_trans/TS_cis) are never named by the gate | ADR-0047, ADR-0050 |
| RT-04 | Medium | Metal openconf failure: the draft says "stays seeds-only", but the code fails the node | ADR-0082 |
| RT-05 | Medium | `breaking_bonds` collides with ADR-0094 item 4 (Pd signed vector) and the stage key | ADR-0094, ADR-0016 |
| RT-06 | Medium | Touch list and reader list are short (lesson f); closed reason regex; run-data schema | ADR-0049, ADR-0085 |
| RT-07 | Medium | The TS heavy–heavy gate goes beyond TJ's X–H words and must be named as such for approval | ADR-0035, ADR-0047, ADR-0074 |
| RT-08 | Medium | The push depends on 2–4 lore approvals that nobody has asked for yet; ADR-0094 layering | ADR-0035/0044/0047/0082/0085/0094 |
| RT-09 | Medium | Side-by-side baseline and what "pass" means for an ensemble row are undefined → **Q-I6** | ADR-0044 |
| RT-10 | Medium | CPA B-1 ion pair: sampled members may lose the proton and starve K2's ensemble | — |
| RT-11 | Low | RSS across many sequential UMA searches is not measured (M-4 is one search) | — |
| RT-12 | Low | NHC frozen set: §3.3 and §4.1 contradict each other on whether the proton site is probed | ADR-0087 |
| RT-13 | Low | §1.2 step 6's "today such an H fails" holds only for the forming-only ignore | ADR-0085 |
| RT-14 | Low | Q-I1: declare the move on both NHC TSs; TS5RR's reference sits on a 0.293 Å nearest-atom margin | ADR-0085 |
| RT-15 | Low | Q-I2 = A fallback: the 0.125 Å threshold was calibrated with H | ADR-0044 |
| RT-16 | Info | The runtime dedup table is built on the seed end graph: Ru TS_cis = 8, not 32/16 | ADR-0092 |

---

### RT-01 (High) — Q-I1 = A edits shipped bytes the draft promises to keep

- **Evidence.**
  - Checklist 2's re-run table: "NHC plan gains `allowed_h_moves`; a new plan sha". §1.4 and R5 put the key
    on `TSTemplateBinding` and in case.yaml.
  - `tests/unit/test_dump_stability.py` (c9ac49c) pins `cases/nhc-michael-wang2020/plans/uma.plan.yaml` →
    `c3690d133d25f577` (`PLAN_SHA256_V0102`), the digest the promoted v0.10.2 runs recorded.
  - `tests/unit/casestudy/test_case_dump_pins.py` pins the NHC `load_case` dump → `c104a6da…`. A non-empty
    `allowed_h_moves` in case.yaml moves it.
  - §6 says "Never change a shipped fixture or a shipped plan's bytes". SR-2 says "A pin that moves is a stop,
    not a re-pin". As drafted, slice 01 or 02 stops on the draft's own rule.
- **What-if.** If the shipped plan is edited and re-pinned, `acceptance_record_case.py` computes the plan's
  digest from the case's plan file (`plan_digest(load_plan(...))`, line 260), and that no longer equals the
  digest in v0.10.2's committed records. The shipped NHC result then no longer ties to a plan in the tree.
- **Resolution.** Never edit the shipped NHC plan. Put `allowed_h_moves` only in **new** plan files: the NHC
  gate re-run plan for slice 02 (a copy of `uma.plan.yaml` plus the key, pinned as `PLAN_SHA256_V0104`) and
  the NHC ensemble plan. For case.yaml, either:
  - pre-rule the NHC `CASE_DUMP_SHA256` re-pin, with the old value kept in a docstring (a lead ruling, written
    into the slice SPEC so the builder doesn't stop on SR-2); or
  - keep `allowed_h_moves` plan-only, with `plan_bonds_differ` not comparing it.

  The second is my recommendation: it touches no pinned case bytes.

### RT-02 (High) — Ensemble plans and mirrored rows cannot live in case.yaml as drafted

- **Evidence (c9ac49c).**
  - `casestudy/models.py:385-391`: `CasePlan.engine: Literal["uma","gfn2"]`, `role:
    Literal["tutorial","harness"]`.
  - `tests/e2e/acceptance_record_case.py:261-268`: exactly one `tutorial` plan; `raise RecordError("two plans
    of the case use the engine uma")` when a second UMA plan exists. It then requires every plan's rows to
    equal the tutorial's (`rows differ from the tutorial's`).
  - `tests/e2e/test_case_studies.py:71-73`: the tutorial's comparison must hold every row with **each gated
    row passing**. A mirrored K1e row whose plan the tutorial does not run is `missing`, so the E2E goes red.
    An honestly failing K1e also goes red.
  - `test_case_dump_pins.py`: adding rows or plans moves `CASE_DUMP_SHA256` for **every** extended case (Ru,
    CPA, and NHC under Q-I2 = A). SR-2 treats that as a stop.
  - Draft Checklist 5 ("mirrored comparison rows … the shipped rows and their plans are byte-equal") and slice
    04's touches list none of these files except `casestudy/models.py`.
- **What-if.** Slice 04 lands the data. The next full suite fails three ways: the case pins, the tutorial E2E
  (if run) and the acceptance record. The builder can't proceed without a replan (the v0.10.3 "4th
  outside-touches file" pattern).
- **Resolution (resolve picks one before compile).**
  - **(a)** Extend `CasePlan.role` with `ensemble`. `acceptance_record_case.py` and `test_case_studies.py`
    skip ensemble plans and their rows in the tutorial assertion, and the ensemble rows get their own
    acceptance block. Add `casestudy/{models,compare,check}.py`, `tests/e2e/{acceptance_record_case,
    test_case_studies}.py` and `test_case_dump_pins.py` to the touches, with the case re-pins pre-ruled.
  - **(b)** A separate ensemble manifest per case (its own pin, its own acceptance).

  Either way, Q-I6 settles whether an ensemble row's fail is red (B) or reported (A/C).

### RT-03 (Medium) — The GFN2 TS drifts TJ named are not named by the gate

- **Evidence.**
  - Ru GFN2 fixture `ts_review.json`: TS_cis `seed:ts_search_failed:mode_lost` and TS_trans
    `seed:ts_search_failed:max_steps`.
  - `ts_ensemble.py:695-696` returns `seed:<failed_reason>` before any identity check, and §1.2 adds the check
    only after a successful search.
  - No geometry of either failed search is committed: the v0.10.3 bundle `run_data.json` holds 3 trajectories,
    all UMA, and `gfn2/ts_review/` holds only `ts_review.json`. So Checklist 2's "9/9" does not cover them,
    and slice 02's expected outcome for the Ru GFN2 plan names only int4atrans.
- **What-if.** TJ's 21:15Z complaint is "Many of the failed TSs were do to a hydrogen transfer". After v0.10.4
  the page still says `mode_lost` / `max_steps`, with nothing about the H.
- **Resolution.**
  - Record, without gating (the TS already failed), the identity verdict of a failed search's **last frame**:
    `last_frame_identity: {reason, h_moved}`, omitted when empty. Show it on the page.
  - Slice 02 lists the expected outcome for both Ru GFN2 TSs. The record names the moved H if one moved; if
    none moved, say so plainly.
  - This touches the `seed_result.record is None` branch of `ts_ensemble.py` and `review/run_data.py`.

### RT-04 (Medium) — "Openconf fails on a metal → minimum stays seeds-only" is not what the code does

- **Evidence.**
  - `conformers/generate.py:282,393` raise `OpenconfFailedError`, and `errors.py:50-62` makes it an
    `EnsembleEmptyError`: "the node fails".
  - `ts_sampler.py:615` and `ts_ensemble.py:810` do the same for a metal TS.
  - ADR-0082 (PROPOSED): "clear failure for metal inputs". Draft §6: "Never silently fall back from a failed
    metal sampler". Yet §3.2 (Ru row) and §7 ("seeds-only for that species, labelled") describe a fallback.
- **Resolution.** Make it a **plan-time** decision, not a runtime one. M-2 decides each species' sampler
  before compile. If openconf fails on int4atrans at M-2, the Ru ensemble plan keeps int4atrans
  `seeds_only_bool: true`, and SOURCES and the tutorial say why. A failure at run time stays a node failure
  and is stop-and-report. No src change, no ADR-0082 amendment.

### RT-05 (Medium) — `breaking_bonds` semantics, ADR-0094 item 4, and the cache key

- **Evidence.**
  - ADR-0094 item 4 (PROPOSED, the node v0.10.3's push waits on) already defines "an additive
    `breaking_bonds` on the TS template" for Pd. Under it, P-RFO's first-step mode pick and the overlap use the
    signed reaction vector.
  - The draft gives the same field identity-exemption-only semantics now.
  - Forming bonds are part of the ts_search stage key: `orchestrator/ts.py:325`
    `options["opt.forming_bonds"]`; ADR-0016.
  - Per the lead ruling, new plans must agree with case.yaml, so the CPA ensemble plan **must** declare
    `[[0, 1]]`.
- **What-if.** In v0.10.7 the field starts steering P-RFO and the overlap. CPA's v0.10.4 ensemble plan then
  changes behaviour with no plan edit. If `breaking_bonds` is unkeyed, cached v0.10.4 TS rows are reused under
  the new semantics.
- **Resolution.** Write it into the identity ADR: in v0.10.4, `breaking_bonds` is read only by the identity
  exemption, and is neither keyed nor read by P-RFO or the overlap. v0.10.7's signed-vector use must be a
  separate opt-in field, or must key the stage, with its own re-pin plan. Add `orchestrator/ts.py` (the
  `TSSeedSpec` the pairs travel in, line 72) to the touches.

### RT-06 (Medium) — Touches and readers missing (lesson f), counted at c9ac49c

- **Evidence.** These files read the touched names but are absent from the draft's reader list. Some appear in
  its blast-radius list, but none appears with a requirement.

  | Name | Reader files absent from the draft's list |
  |---|---|
  | `forming_bonds` (16 src files) | `orchestrator/ts.py` (6), `conformers/ts_sampler.py` (15), `optimize/prfo.py` (6), `thermo/ts.py` (10), `core/ts_models.py` (8) |
  | `bond_changed` / `connectivity_changed` | `core/selectivity_models.py:39-44` (closed regex `_EXCLUSION_REASON`: it has no `identity_changed:…`, so a new code fails model validation); `conformers/ts_sampler.py:134` (`CrestStartRefusal = Literal["bond_changed","clash"]`); `core/enumeration_models.py` (`SeedCheckDetail`); `review/bundle.py:453`; `review/schema/run_data.v1.schema.json` (ADR-0049 CANON contract) |
  | Tests asserting `connectivity_changed` | 10 files, e.g. `tests/unit/orchestrator/{test_ts_ensemble,test_h_relabel,test_ts_topology_record,test_terminal_face_ensemble,test_ts_fallback_seed_checks}.py` |

- **Resolution.**
  - Add these to slice 01's touches.
  - Keep `connectivity_changed` and `bond_changed:*` valid in the regex and the schema, so committed records
    still validate and re-dump byte-equal. Add `identity_changed:(h_count_differs|h_not_single_parent|
    protected_h_moved|heavy_bonds_differ)` and `seed:identity_changed:…` as new codes. Don't rename the old
    ones.
  - Additive run-data fields need the schema file updated in the same slice.

### RT-07 (Medium) — The TS heavy-bond gate is wider than TJ's ask

- **Evidence.** §1.2 step 4 fails `heavy_bonds_differ` for **any** TS, seed versus SI included. TJ's words
  (21:15Z, Q-S1) are about hydrogen transfers. ADR-0035 kept connectivity report-only because TS bonds sit
  near the perceiver's cutoff. Exempting the declared forming and breaking pairs fixes that for declared
  bonds, but not for an undeclared secondary contact that crosses Rcov + 0.45 Å.
- **Measured.** On the shipped outputs there are 0 heavy differences (the draft's 26/30, all 4 fails being
  X–H). My run found the same: no heavy-pair issue, and no H with a second heavy candidate inside its cutoff
  within 0.6 Å, except NHC TS5RR's H86 (RT-14).
- **Resolution.** Name it in the identity ADR as a separate, explicit clause: "a TS's non-metal heavy bonds
  are gated against the SI graph", with this evidence. TJ then approves it knowingly. If resolve prefers the
  narrower reading, TS heavy changes are recorded, like minima under `report`. Either way the approval page
  must show it.

### RT-08 (Medium) — Approvals the v0.10.4 push will wait on that nobody has asked for

- **Evidence.**
  - §5 Proposed lore lists 1–4, two of them conditional, and the Risk row says to "batch them with the Phase
    3 page". No TJ row exists for them.
  - The identity ADR amends CANON ADR-0035 and ADR-0047. **ADR-0094 (PROPOSED) amends the same two nodes**,
    and §1.6 doesn't list ADR-0094.
  - The identity ADR also amends PROPOSED ADR-0074 and ADR-0085.
  - Q-I3 asks TJ to read ADR-0094 item 2 before he has approved ADR-0094. The advisor already flagged a wording
    fix ("Pd in v0.10.6" → v0.10.7) that TJ may make at approval.
  - RT-04, if not resolved my way, adds an ADR-0082 amendment nobody planned.
- **What-if.** The release is built and audited, then waits on 3–4 `/hyper-lore-approve` sessions that TJ is
  seeing for the first time at the end.
- **Resolution.**
  - The mission lists the exact nodes the push waits on, at compile.
  - Open the identity ADR's approval row when slice 01's audit passes, and the dedup ADR's when slice 03's
    passes. They then run in parallel with the heavy slices, and the "one TJ batch" rule still holds for
    Phase 3.
  - The identity ADR cites ADR-0094 as a sibling amendment, and states Q-I3's answer in its own text.
  - If TJ edits ADR-0094 at approval, Q-I3 is re-read before compile.

### RT-09 (Medium) — Side-by-side: which single-conformer value, and what a fail means → Q-I6

- **Evidence.**
  - Checklist 5: "slice 02's re-run regenerates their values under the gate". The page compares "the
    single-conformer value" with the ensemble value, without saying whether that is the **shipped promoted**
    value or the slice 02 re-run.
  - UMA re-runs reproduce only to tolerance, and NHC's re-run is a different plan (RT-01).
  - Checklist 5's "pass means" and the §7 risk row ("a finding, not a failure of the release") don't say what
    the tests and the release do with a failing ensemble row (RT-02).
- **Resolution.**
  - The baseline is the shipped, promoted value TJ approved. The slice 02 re-run is a third column, with its
    drift from the shipped value; a drift beyond tolerance is stop-and-report, as the draft already says.
  - Whether a failing ensemble row blocks the release is TJ's: **Q-I6** (`<queue-item>`;
    Recommended A, ship the measurement with the verdict shown).
  - All windows stay copied exactly (that part is right), and each changed fixture joins the one Phase 3 batch
    (slices 02 and 05; right).

### RT-10 (Medium) — CPA B-1: the ion pair's proton under sampling

- **Measured (rt_polarh.out).**
  - CPA **A-1**: H13 on O31 (1.020 Å), with N7 at 1.676 Å (the neutral acid–imine complex).
  - CPA **B-1**: H13 on N7 (1.078 Å), with O31 at **1.540 Å**, the shortest X–H···Y contact in all 11 SI
    structures.
  - The TSs: H13 on N7 (1.03 Å), with O31 at 1.86 Å, and H13, N7 and O31 all frozen and active.
- **What-if.** UMA has no solvation. Sampled B-1 poses that weaken the N7–H13···O31 contact can return the
  proton to O31. The gate then rightly excludes them (`h_count_differs`), but K2 (B-1 − A-1, 1.18 under its
  upper edge) is left with a seed-dominated ensemble that looks converged. M-2 runs openconf only, so it
  can't measure this.
- **Resolution.**
  - Per-node coverage records count identity exclusions by reason (Q-I5 already does).
  - The page flags any gated row whose ensemble kept ≤ 1 member, or lost more than half its searched members
    to identity.
  - Slice 05's stop-and-report list gains "a gated node with ≤ 1 kept member".

### RT-11 (Low) — Memory across sequential searches

- **Evidence.** NHC's seeds-only UMA peak is 6798 MiB, against a 7168 reservation. The ensemble runs ≥ 22
  UMA searches per process for Ru, but M-4 measures **one** search. The CPA reservation is "from time.txt or
  M-5", but M-5 is an offline dedup timing.
- **Resolution.** M-4 runs 3 sequential searches in one process and records RSS after each; a rise is
  stop-and-report. The CPA reservation comes from the v0.10.1 `time.txt` peak or an M-4 sibling, not from M-5.

### RT-12 (Low) — NHC proton site: frozen or probed?

- **Evidence.** §3.3: the frozen set `[3, 69, 71, 85, 86]` "holds H86 at the seed's position, so members
  inherit the seed's protonation". §4.1 says the ensemble "also probes" where the proton sits. The starts
  can't probe it; only the P-RFO search can move it.
- **Resolution.** Fix §4.1's sentence. The ensemble probes rotors outside the core, not the proton site.

### RT-13 (Low) — Step 6 wording

- **Evidence.** In my toy check, with a declared X–H pair whose forming and breaking pairs are both ignored,
  `same_chemistry` already returns `exact`: the H has no partner in either graph. It returns
  `h_not_single_parent` only when only forming pairs are ignored, which is today's TS code.
- **Resolution.** Step 6 becomes "with both pairs exempt, the H has no partner in either graph; the rule must
  then still check that it lies within the cutoff of at least one of the two declared partners". Otherwise an
  H that flew off passes as `exact`. Add that as a unit test.

### RT-14 (Low) — Q-I1 details

- **Measured.**
  - In the SI, TS5RR's H86 is on O69 (1.089 Å), with N85 at 1.382 Å: a 0.293 Å nearest-atom margin, the only
    such near-tie in the 11 SI structures.
  - TS5SS's SI H86 is on N85 (1.033 Å), with O69 at 1.839 Å.
- **Resolution.** Q-I1 = A declares `[86, 69, 85]` on **both** TSs. The record states that the TS5RR
  reference itself sits on a 0.29 Å margin, which is good evidence for A. Under B or C the verdict hangs on
  that margin.

### RT-15 (Low) — Q-I2 = A threshold basis

- **Evidence.** ADR-0044 calibrates the 0.125 Å merge "with H". A heavy-only RMSD is smaller for the same
  pair, so the fallback merges more. NHC's O1–H6 enol OH lies outside the core, with no acceptor within
  3.39 Å, so its rotamers merge. Each merge loses at most RT ln 2 = 0.41 kcal/mol of Boltzmann weight and is
  flagged when |ΔG| > 0.05 (ADR-0044).
- **Resolution.** The ADR-0044 amendment states the basis change and keeps the flag. The fallback is needed
  only in `permutations_and_atoms` and the sampler table: the minima's SMILES path (`_graph`) stays under the
  cap. My counts: CPA A-1 32,768, B-1 32,768 (SMILES; 65,536 perceived), NHC M4 41,472, R2 48.

### RT-16 (Info) — Runtime dedup graph

The TS table is built on `perceive_bonds(seed_final)` (`ts_ensemble.py:711,723-727`), not on the SI graph.
For Ru TS_cis at UMA, the three recorded Ru contacts cut the heavy-only count to **8** (SI: 32). This is
harmless, but slice 05 should record the counts on the graph actually used.

## Judgement of the open TJ rows (not re-asked)

| Row | Recommended | Sound? |
|---|---|---|
| Q-I1 | A, `allowed_h_moves` | **Yes**, with RT-01: new plans only, both TSs (RT-14). Ru's N75–H79 → Ru0 still fails, because a metal acceptor and a non-active H are both excluded (verified: `h_count_differs`). |
| Q-I2 | A, Ru + CPA + NHC with the heavy-only fallback | **Yes.** My counts equal the draft's (CPA ≤ 65,536; NHC TS 1,990,656 → 192; Ru 32). Raising the cap for NHC instead would need a 2M × 104 table (~1.7 GB) and 2M Kabsch fits per comparison. Add RT-15's basis note. |
| Q-I3 | A, window members at gated levels | **Yes**, it keeps ADR-0094's purpose. Two caveats: it reads an unapproved node (RT-08), and the window is known only after every search, so "stop" means the run completes and the rows are withheld and reported. Say so. |
| Q-I4 | A, keep shipped verdicts, add the ensemble value | **Yes.** |
| Q-I5 | A, record and show, never gate | **Yes**; add RT-10's starvation flag. |

## What the gate gets right (checked, no finding)

- **The H moves TJ named.**
  - Ru GFN2 int4atrans: the fixture audit has Ru0–H79 at 1.485 Å and N75–H79 at 2.318 Å. My toy run gives
    `h_count_differs`.
  - NHC TS5RR under UMA: `h_count_differs`, which matches the draft.
- **An H moving between two atoms of the same element is caught.** `same_chemistry` compares the multiset of
  parent **indices**, not elements (`topology_audit.py`: `sorted(now.values()) != sorted(then.values())`).
  O0→O1 gives `h_count_differs`. A two-H swap is `h_relabel`, which is chemically identical, so that is right.
- **Metal hydride kept on the metal:** `exact`.
- **Agostic or near-metal H:** no H is perceived on Ru in any Ru SI structure or output. The closest is H79 in
  int4atrans at 2.215 Å, nearest N75 at 1.055 Å, a margin of 1.16 Å.
- **Proton on a declared active atom:** a transfer hits `h_count_differs` before `protected_h_moved`. Correct.
- **Gate before sampling.** The slice order 01 → 02 → 03 → 04 → 05 is safe. Every sampled member passes the
  identity rule before face, dedup or Boltzmann G, both in-run and in the offline re-check (§3.7). The CREST
  start check moves to the SI graph (`ts_ensemble.py:787` today uses `seed_bonds`).

## Section analyses (hyper-redteam format)

### §1–2 Goals and confidence
- **Clarifying questions:** Is the confidence of 8/10 for part 1 still right once RT-01, RT-02 and RT-06
  are counted? I'd say 7/10 until the touches are re-derived.
- **What-if:** A slice-01 pin moves and the builder stops (RT-01 and RT-02 make this certain as drafted).
- **Improvement:** Resolve re-counts the pins and readers at the compile sha (lesson e/f) and writes the
  pre-ruled re-pins into the slice SPECs.

### Checklist 1: identity gate
- **Clarifying questions:**
  - What is the named reason for a failed search's last frame (RT-03)?
  - Is the TS heavy-bond gate intended (RT-07)?
- **What-if:**
  - An undeclared secondary heavy contact crosses the cutoff on a future TS and fails it.
  - A flown-off declared H passes as `exact` (RT-13).
- **Improvement:** RT-03, RT-06, RT-07 and RT-13.

### Checklist 2: re-check
- **Clarifying questions:** None.
- **What-if:** Slice 02's Ru GFN2 TSs show a different failure from the shipped one. That is stop-and-report,
  and should be listed.
- **Improvement:** List the expected verdict for every node of every re-run plan, including both Ru GFN2 TSs
  (RT-03).

### Checklist 3: ensembles
- **Clarifying questions:** Who decides seeds-only for a species after M-2 (RT-04)?
- **What-if:**
  - B-1 starvation (RT-10).
  - RSS creep (RT-11).
  - CREST GFN-FF on Ru moves H79 toward Ru. The start check drops it, and the drop counts are recorded.
- **Improvement:** RT-04, RT-10, RT-11 and RT-15.

### Checklist 4: owed answers
- **Clarifying questions:** None.
- **What-if:** None.
- **Improvement:** RT-12's wording.

### Checklist 5: side by side
- **Clarifying questions:** Which baseline? What ships on a fail? (Q-I6)
- **What-if:** Ensemble rows in case.yaml turn the tutorial E2E red (RT-02).
- **Improvement:** RT-02 and RT-09.

### Checklists 6–7: cost and measurements
- **Clarifying questions:** None.
- **What-if:** Nothing beyond RT-11.
- **Improvement:**
  - The walls match the fixtures: Ru UMA junit 767.8 s; Ru GFN2 `walls.json` 2294.2 s.
  - The Ru estimate (2 × 11 × (~8.3 min P-RFO + Hessian + pre-relax) ≈ 3.8 h) is consistent with "~4 GPU h".
  - M-4 becomes 3 searches (RT-11).

### Slices, blast radius and lore
- **Clarifying questions:** None.
- **What-if:** RT-08's late approvals.
- **Improvement:**
  - Touches from RT-02, RT-05 and RT-06.
  - Approval rows opened at each slice's audit PASS (RT-08).
  - Blast radius: the ledger was not consulted for impact, per the brief's "planning only". Resolve runs
    `hyper_ledger.py impact` at compile.

## Offline checks (scratch `<home>/.cache/eta-rxncat-tmp/v0104-redteam/`; no engine, no host job)

| Command (cwd = scratch) | Output | Exit |
|---|---|---|
| `git archive c9ac49c src tests/e2e/data/cases tests/fixtures/v0.10.{1,2,3} \| tar -x -C c9ac49c` (run in the main checkout, read only) | export | 0 |
| `<home>/PROJECTS/eta-rxncat/.venv/bin/python -I rt_checks.py` (H perception margins; Ru metal–H; automorphisms on SI, SMILES and seed-end graphs; `same_chemistry` toys) | `rt_checks.out` | 0 |
| `<home>/PROJECTS/eta-rxncat/.venv/bin/python -I rt_polarh.py` (polar H, acceptors, core membership) | `rt_polarh.out` | 0 |
| `python3 .agents/scripts/hyper_lore.py list --json` (main checkout, read only) | `lore.json` | 0 |

The scripts import eta from the export, not from the checkout. Their sha256 values are in the hand-back.
