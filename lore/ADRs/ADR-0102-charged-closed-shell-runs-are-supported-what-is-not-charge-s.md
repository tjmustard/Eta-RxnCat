## Context

Since v0.7.0 eta has refused every charged or open-shell node. ADR-0050 records the enumeration path's run-time
refusal (`charged_run_not_supported_v070`). Since v0.8.0 `bind_plan` has refused any charged node
(`charged_run_not_supported_v080`, `orchestrator/run_plan.py` `_check_neutral_closed_shell`).

At `ee61631` the engines below already carry charge:
- UMA and eSEN through the fairchem bridge, xtb through `--chrg/--uhf`, PySCF, and CREST;
- the SMILES seed check compares charge and multiplicity;
- stage keys carry both (ADR-0001);
- the barrier composition sums charges.

Resolve's PM-C1 (12-10, worktree `ee61631`) ran a charge −1 S_N2 complex and TS through eta's UMA and GFN2 engines
with no error.

Some paths are not charge-safe:
- **The TS sampler** builds bond orders with charge 0.
- **openconf's perceived-graph builder** never reads the charge (the 12-04 red team built a charge −1 complex
  into a neutral radical).
- **`mace` and `rdkit_ff`** are neutral-only.
- **`graph_key`** has no charge.
- **`ts_sampler._anchor`'s `ConformerInputError`** is caught nowhere on the TS path.

TJ, Q-J1 (12-01/12-04): "A: Neutral case gates (Rec)". Charged closed-shell support lands in core, and open shell
stays refused.

## Decision

1. **Charged closed-shell runs are supported:** charge ≠ 0 at multiplicity 1 binds and runs.
   - `charged_run_not_supported_v080` is no longer raised by `bind_plan`.
   - It stays a listed, readable closed code.
2. **What is not charge-safe is refused at bind,** before any engine call, each with a closed code:
   - **open shell:** `open_shell_run_not_supported_v0105:<node>`;
   - **a level whose engine is neutral-only:** `level_engine_neutral_only:<level>:<engine>:<node>`.
     - The set is `{mace, rdkit_ff}`, a frozen set beside the engine registry.
     - It enters no key and no digest.
   - **a charged TS that would run any TS sampler:** `charged_ts_sampling_not_supported_v0105:<node>`.
     - Seeds-only is allowed.
   - **a charged `perceived_graph` species that is not seeds-only:**
     `charged_graph_sampling_not_supported_v0105:<node>`.
     - Charged SMILES species keep their formal charges through openconf and ETKDG.
   - **a plan with a candidate and any charged node:** `charged_run_not_supported_v070`, now also at bind (red team
     L-1).
     - The fallback's run-time check stays.
   - **two nodes with one `graph_key` and different charges:** `graph_key_charge_conflict:<node>:<node>`.
     - The key's digest is unchanged.
3. **Reports and the review export show charge and multiplicity,** omitted at 0 and 1, so no neutral record moves.
4. **Amendment to ADR-0050's allow-list (red team L-2).** A TS template whose seed fragment has no usable anchor
   (`ConformerInputError` from `_anchor`) gives the outcome `seed:no_anchor`, which falls through to the next
   template.
   - It is the same kind of template fault as `seed:no_embedding`: this template's seed cannot be placed.
   - Every other rule of ADR-0050 holds: engine faults, SCF failures, timeouts and unknown strings still stop.
5. **Neutral plans are unchanged:** every neutral plan's `plan_sha256` and stage key, `graph_key`'s digest, the
   engines and thermochemistry.

## Consequences

- A charged closed-shell reaction runs end to end, seeds-only for TSs and graph species. The proof is v0.10.5's
  S_N2 E2E (Parthiban 2001).
- Open shells, charged sampled TSs, charged graph-species sampling and charged enumeration wait for their own
  releases. Each lifts one refusal.
- A bad seed fragment on one template no longer crashes the plan.

## Status

PROPOSED by resolve at the v0.10.5 compile (2026-12-10). Slice OPR.0.10.5.1 builds it. Relates to ADR-0050
(amends its allow-list) and ADR-0001.
