# The history rewrite of 2026-12-14: old shas to new

On 2026-12-14 the unpushed part of the v0.10.6 branch was rewritten, so that no commit holds the Ir
case's structures (Faiges 2021). TJ decided on 2026-12-13 to keep them out of the repository, because
two records give the paper's coordinate file different licences; the case's `SOURCES.md` states both.
None of the rewritten commits had been pushed, and no other branch or tag changed.

Seven files left the history, all under `tests/e2e/data/cases/ir-ps-hydrogenation-faiges2021/`:

- `xyz/L1_R.xyz`, `xyz/L1_S.xyz`, `xyz/L2_R.xyz` and `xyz/L2_S.xyz`
- `graph/ir.graph.yaml`
- `measurements/L1_R/start.xyz` and `measurements/L1_R/saddle.xyz`

Every other file, author and date is the same, and the branch's last commit has the same files before and
after. The case now reads its structures from a directory the user supplies (`ETA_RXNCAT_SI_DIR`); see
`SOURCES.md` and the tutorial's "Obtaining the SI".

## Commits

Commits up to `496291e` kept their shas. These twelve changed:

| Old sha | New sha | Commit |
|---|---|---|
| `869a2113e77fd460d3021c9ea84071cc8546f743` | `c731fe6de3b053e395b90017db1eeac005525c56` | feat(03-ir-case-data-tutorial): ship the Ir case offline |
| `798cb34723d28ab56e133f22ee53d80496377abf` | `df51404828e31eac49a688c4c9ea7ca31b603bfa` | proof(03-ir-case-data-tutorial): builder proof; ledger flagged; executed |
| `2a019df9a98ff200bba54e8ac95caa5f44cfdcbf` | `1bedc0766c15968d14e65eb11030f0ce01b67915` | replan(03-ir-case-data-tutorial): separate what Faiges 2021 reports from what we derived |
| `02e9bb1e19a0e5c2d90b7608f7f9870961865c29` | `cfdec9e583b642ea22ea0cdfc2dee852e3160243` | fix(03-ir-case-data-tutorial): separate reported from derived values |
| `d9ad2ab7541646dcc012122542eca8bafd53cb40` | `16db26f0b17882ced5db7e001754102925d023f8` | proof(03-ir-case-data-tutorial): fix round 1 builder proof; executed |
| `9c651288a10997122f7b7cd4650330c4e48711c1` | `69848b72cf523bc62b9164ed36f391a8fd798bde` | audit(03-ir-case-data-tutorial): PASS after fix round 1; ledger reconciled |
| `eae4f79117e6feac8e6a3fb3113d0683a7cc2065` | `1ad0738c264296927c7bdee7fe4fb791132c9478` | replan(release-0.10.6): plan B; ADR-0110 proposed, slice 06 added, slices 04 and 05 revised |
| `bc846be68cde75af8b9846bac393e10f9d4e99f0` | `b3e2e546ba0c238edf53593fc8b8de79f939ab6f` | replan(release-0.10.6): Ir structures out (slice 07), C-H window from 1.15 A (slice 08, ADR-0111) |
| `8c215523159f6bcc11b8eb08f4af360fa96587a5` | `bcfa810fd71e92e65105478e23ffb40a77c20caf` | replan(07-ir-external-si): scan the repository, not an unpacked copy of the tree |
| `9fc153a4ac2ce5b973e39330ee4272189c63a1dc` | `7bc2f9561ae69e5d9fcc8a45fc2c165b8c1ae50f` | feat(07-ir-external-si): keep the Ir structures out of the repository |
| `40c12a67b65d7a8ed9ef86fb635dfe27d96174df` | `3be9234e06062e2f6f03b3136c030f69c4865868` | proof(07-ir-external-si): builder proof; executed |
| `c3e23553aa4c04d7daae81936ffeb498609873c4` | `a8a74e794f8d47fd70289f2f23d67cb9362c5e75` | audit(07-ir-external-si): PASS; ledger reconciled |

## Commit messages

- **Reworded:** `c731fe6` (was `869a211`). Its first message said that it added the four structures, under one
  licence. It now says that they were removed before the commit was published.
- **Shas updated by git-filter-repo:** `69848b7` (was `9c65128`) now cites `16db26f` for `d9ad2ab`, and
  `a8a74e7` (was `c3e2355`) cites `bcfa810` and `3be9234` for `8c21552` and `40c12a6`.

## Shas inside files

The commit that adds this document changes one line in each of five proofs, the `candidate_sha` header, so
that it names a commit that exists:

| Proof, under `missions/release-0.10.6/slices/` | Old | New |
|---|---|---|
| `03-ir-case-data-tutorial/proof/01-builder.md` | `869a211` | `c731fe6` |
| `03-ir-case-data-tutorial/proof/02-builder.md` | `02e9bb1` | `cfdec9e` |
| `03-ir-case-data-tutorial/proof/03-qa.md` | `d9ad2ab` | `16db26f` |
| `07-ir-external-si/proof/01-builder.md` | `9fc153a` | `7bc2f95` |
| `07-ir-external-si/proof/02-qa.md` | `40c12a6` | `3be9234` |

Every other sha written in a proof body, a PROGRESS file or a SPEC is **historical**. Look it up in the first
table. The rewrite of 2026-12-08 has its own record, `history-rewrite-2026-12-08.md`.
