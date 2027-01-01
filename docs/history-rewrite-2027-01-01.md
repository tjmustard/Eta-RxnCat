# The history rewrite of 2027-01-01: old shas to new

On 2027-01-01 the whole history from `e0ccae0` (2026-11-23) onwards was rewritten, so that no commit on
GitHub holds a structure taken from a paper without a licence that allows it: Liu 2013, Cheong 2004,
Paton 2011, and the CPA structures (Falcone 2021). Every version of those files and
of everything calculated from them left the history, along with `tests/candidate_outputs/` for v0.3.0
to v0.10.x (by path), the proof screenshots and `spec/archive/`. The structures eta now ships are our
own builds (v0.10.7), and their sources are cited in the README and each case's `SOURCES.md`.

main's files are byte-identical before and after (tree `26d0711`). Authors, dates and messages are
kept; commit ids inside messages were updated by the tool. Old releases keep their code but lose the
test data that came from those papers, so their tests fail if checked out. This is the third rewrite;
the earlier two are described in `history-rewrite-2026-12-08.md` and `history-rewrite-2026-12-14.md`.

## Branches and tags

| Ref | Old commit | New commit |
|---|---|---|
| `main` | `f424e1764fbcff59f9b17b9e61f18d6868c188a4` | `88e8a03fcd074d0b3ccd41f87bc2f193b9c14536` |
| `v0.1.0` | `e8b16deb0b5e17dcf4eb42db91c7d37f5cc8307b` | unchanged |
| `v0.2.0` | `6523be189d170a1e43dce134d7f0cdb151cfc1be` | unchanged |
| `v0.3.0` | `18c1d1cf5fb0d3fcb1b32a91d188b22419314e25` | `49a98c8f96293b04a234b7327b334e982b89910f` |
| `v0.4.0` | `03ee45294a9eed7abf023a25c45c3f101b4dfcd0` | `92a7f6da7a5e928f7baaf7b0842ddbe757244e96` |
| `v0.5.0` | `21ece4e35dd0da63692e3e77c1ad80a9ebb566de` | `093be552d74c45864e50b2cc623e8eda547dc40c` |
| `v0.6.0` | `a8b8e71aff30ef0c9fb838b50e229fdf50effcd2` | `c588eb808a2ed1ac6201ae35c6c16b75fa47c002` |
| `v0.7.0` | `bf7b9497b6d76caaabd2d6544d2e3f704d117919` | `ed177ca1e6e9ae4f01c3603fc4b995bd8b37f913` |
| `v0.7.1` | `9bc070cc9d711eb881d1c40441e13d5fd8e963c6` | `5382c2992be638dba6e2b5e8b5bdd538d2e57d54` |
| `v0.8.0` | `68fd553b34fe954f793b303b779811dd965eef58` | `41f3a4b6dfc45964cb58160a5bb379efffdd24c1` |
| `v0.9.0` | `2f7b09ca2109a32b7148553fad4f817af3073fbc` | `8327002f36150f2431cd42fc63e4e115c74ca7d6` |
| `v0.10.0` | `fbf14628d9d3a049d0d15cbceb157fc2ccf5e448` | `79a0fdb4a050ff287670b4533382265c1b4cb22e` |
| `v0.10.1` | `d3df4caf0c14a653ad806a5a3e46150396e657bb` | `1f10ef23fc14f43c63af5baa807a12af14566c2f` |
| `v0.10.2` | `6ae9bc9bbc9d3c1344377c6d0f273d3d120dca6a` | `3568a6061b9028db90d67e679ca28dcc5f255236` |
| `v0.10.3` | `9e9d91cf8b774a969fb233d900db2973fe4a32d5` | `acaa71729e99dcca0b0722684f35cdd91c46dc44` |
| `v0.10.4` | `61b4a7e9b5b8d4d90182c358e108552442760f62` | `d8fe50957147dc535c39ea7af10d79d6a465c32d` |
| `v0.10.5` | `020d9a7f4023efc5d1ad75c4b848032b2f5bd83d` | `b9421a4bf442460344e28677ce2ba440336e803a` |
| `v0.10.6` | `147a9ead3209b78a613e0ee5c1599024d45ea154` | `0cf5e10f914eccabf82adb1daa3a310bd9e25d46` |

## Commits cited in this repository

Every commit that a file on main cites and whose id changed: 974 commits. Where a record cites
an id from before an earlier rewrite, the "Earlier rewrite" column shows that step, and "New sha"
is the final id. Proof `candidate_sha` and `swimlane_sha` header lines were updated to the new ids in
the same commit as this file; every other record keeps the old id as history, and this table
translates it.

| Old sha | New sha | Earlier rewrite | On | Commit |
|---|---|---|---|---|
| `00704cb91218e9e55f812c6c6f7932a30a8c44d5` | `8121c860f54766315f18d388ab6eb198ba92d3df` |  | main | chore(02-core-contracts): flag blast radius, tick tasks, record executed |
| `008c18f9636c9523d97b8bf5805914f42e605a29` | `881f648ba0964148300ed1c8cb40284ed586306d` | 2026-12-08: 5f71c281393d -> 008c18f9636c | main | chore(04-ru-e2e-phase3): close the slice audit (PASS) and reconcile the ledger |
| `01d637bdae100638c311c0a2b51067fd67d2df97` | `0fe373c125086dc8a2d48a7bd485d302335403dd` |  | main | chore(04-cpa-case): record execution, proof, field notes and ledger flags |
| `01ef57c2c2a507d4a309318248a9e7a3127fef22` | `987f0b9691b9b0e4c380f1a75ef01de7150efb6c` |  | main | docs(08-dead-code-and-doc-refs): add builder evidence |
| `0202807c59b48b496bfe1a262b45ae576987b5bc` | `aa4c0c1b6ebf397b263e743161bbca0394aa7840` |  | main | Activation barrier dE, dH and dG dagger at 1 M and 1 atm (slice 06) |
| `021178bf0579b021178a25f432a99da8d2eb69a3` | `f1c4eb4b6503018d9e358e0ddb45929160b57b99` |  | main | audit(release-0.10.7/07): FAIL, no-extras fork fails the re-taken no_embedding snapshots |
| `0220d5182ba17004edc460d549060ec5bccec117` | `394453bc122d49f78f0014128c68bb85a6ed2c4e` |  | main | chore(12-heavy-crest-t5-cu): execute records and proof |
| `024babff767d8ef1f6429faa718374605d550fe8` | `27d9182f55b63d799f72721ce1c9c085962f6af7` | 2026-12-08: 9a65d8b919f4 -> 024babff767d | main | feat(01-node-e): record each node's electronic energy per level |
| `025f3df9b59a36924a89131a06664e2942e35a48` | `22140a6d40a9837bf74549c8254b85a9fa1b17b4` | 2026-12-08: 37c3644d1fd8 -> 025f3df9b59a | main | chore(04-dedup-fallback-chunked-rmsd): executed, ledger marks and field note |
| `02f2a2c204a69ca7c692af64fa610ec478821f2c` | `5e99531d5c84684497fae0a7328b4ff2df0a07fd` |  | main | Test the scheduler: order, gates, fallbacks, lock, keying |
| `030322a154a2b4a4aedfdd718e463b03d474c2bb` | `414b6a45f894b29eb089c1556de5232e783aa101` |  | main | Merge main (README Features subsections) into feature/eta-rxncat-v0.7.1 |
| `035e289ef4a119905148d94caaa63a29d4ed753c` | `e4fbba24d90cb6bdfb9d45864f0d015f3f274c04` |  | main | candidates produced at C1 b872079 |
| `03ad94f8b783f4ae64fc96ed906bf9f40458d7f0` | `18be07872e7df57ee4ac6662ee559ee3580ddca2` |  | main | docs(05-verdict): CHANGELOG says the design documents are kept as written at planning |
| `03bbac5ac6f1a2e6e993243acf0cbc0ce33a4a83` | `1847c224ffb3130224cf0bf30ca000cbefdf37f9` |  | main | Make early-refusal ΔG_r None and add the store run lock |
| `03ee45294a9eed7abf023a25c45c3f101b4dfcd0` | `92a7f6da7a5e928f7baaf7b0842ddbe757244e96` |  | main | docs: record the v0.4.0 release in CHANGELOG, README, register and active context |
| `03ee5214a85dfb3b25a53e5c52dd12c3d409072a` | `a01ce1cbeca692dd4f1e9904aabf6a1117e184ea` |  | main | chore(06-ensemble-e2e-phase3): fix round 1 progress events |
| `0476347e29f069fe95a74eab073005bd3ac21963` | `b64b071b5dffc935c04e62abf0bf2f1c35159b2b` |  | main | chore(07-tutorial-docs-verdict): fix round 1 close-out |
| `05018444e64b9df280b50f98386a17c0c11e175c` | `e7c86b7817620cdce4354bd3d8f340ea2695202a` |  | main | feat(release-0.10.7/06): old results stop holding Liu 2013 and Cheong 2004 geometry |
| `0562f83dbb18b05ae8cea3c753ea5b05f69f7a78` | `9af97a21c1a47268c053ca018b130dd4a4a4be9f` |  | main | chore(12-acceptance-verdict): flag blast radius, host-check proofs, tick tasks, record executed |
| `05934e070b45cbe3b8fa75a0d365909bdd355f68` | `db3c6f5980a8100dec1e51db768e493591b100ca` |  | main | chore(04-metal-species): close the audit with the QA proof and the ledger review |
| `0623997a3b5d7121aac4933aa2d718a8d8fc4610` | `b8c93d4a772d7e21eac331551a125709d842ce0f` |  | main | feat(06-dedup-prefilter): principal-moment pre-filter before the pairing |
| `06239fa696dd791583371aff96c19aac19c07454` | `141268d9df567bea326553f68441b2254cd85454` |  | main | Real gated outcome in acceptance fragments and record verdict (slice 10 C1) |
| `06b06c43f2906739ff5b9708d3946f648794d411` | `e5e3183dd48166d495b44706ade5a140a2db8847` |  | main | lore(ADR-0106): resync content_sha256 after the floor line |
| `06b3d218e0f791696d6a62af3064f42a74a95c64` | `5908a1037c54d84c6d28aa05bd8cb973cc4bae10` |  | main | chore(05-ts-runner): reconcile graph after audit |
| `06fb5cd9c3d6b245e4722344c2c8633d74747219` | `3ded9a670dce8cf256005ba9bf51c386d6fff8c9` |  | main | mission(release-0.10.6): compile batch 1 (mission + slice 01); ADR-0107 PROPOSED |
| `074313db4059fc637b580002ccafc8f5041af028` | `63e0c576271706b125cd56c136d94ed15b5a242d` |  | main | chore(07-selectivity-runner): flag blast radius, tick tasks, record executed |
| `081e5a4570d422d2c27e7b9fc5a1a6ddba7ad134` | `79f3a890a4e4aea1e1b268b4b5bc9a0d3581bfae` |  | main | fix(09-refinement-levels): refuse a late gate level; face on seed graph |
| `087ef9d1019174d147a6bdb7dff9c5962ef009c0` | `29d37d55e43b885ce2ecfc990805c1511978b53d` | 2026-12-08: 1fd26f4318dc -> 087ef9d10191 | main | chore(05-verdict): record the verdict, its proof and the ledger update |
| `08a766032ca1d83976f4b32bc37b23f57193fa96` | `6a2482ccd5e4dd2e9c0758828de0b266c5506bf4` |  | main | chore(05-heavy): record the Tier 5 and Cu TS reruns, proof and ledger flags |
| `097fa2a12e788179e43c31bc828141147632a87a` | `60116438d359cde9e3d8e9763854d9b2b33e7aa0` |  | main | chore(11-acceptance-record): QA proof and audited status |
| `09b5b0a77ffd259d0d960e004be128c7acd7eab2` | `759ccd5c47479eba4951b17fbff4057c65e41032` |  | main | release(05-verdict): version 0.10.6, CHANGELOG, README, tutorials and design export |
| `09c7a0317dcd1f5e65470216563ab4504bac701b` | `ea4f6293a7c8d8b59e5cb4f8a9f105cdd9f3bc31` |  | main | T1 derived values order-free; per-record SMILES (slice 12) |
| `0a37837eec84481ac7f26e11d607fe005685a650` | `40b2f8d69ab7cf49823a56b4e7e9f99509bdf620` |  | main | chore(08-tier4-inputs): reconcile graph after audit |
| `0a40fca575f38aade1464d61b70077ba73cce9de` | `9b650bf1ccd9564082a4b0088b253f3299143885` |  | main | Replan 15 (R67): HF-13 from the relaxed exo start, the DFT plan's two commands, ΔG citation |
| `0a482044ef9d367093f713edf1a3eca2af81cff2` | `be22c5f45d027318e4a902a906b2dcd7cfcba3c0` |  | main | Record fixture sha256s and T1/T2 tier gates in the verdict record (slice 10 C1b) |
| `0afb1352b0ccd8418e516a68028c94da3a89d4b5` | `44b117424e2f238a7eb24babd500ae52f7b4f55a` | 2026-12-08: b2a711c0f186 -> 0afb1352b0cc | main | docs(03-identity-e2e): drop a home path from the audit proof |
| `0afdd9abecf4cda160372b50a71fef704972ff63` | `dc18d53f4695c759fccaa7d1e368c3b0253db483` |  | main | Tier 3 cyclobutenone E2E, Paton N4 on GFN2 and UMA (slice 10 C1) |
| `0b02254f15e57edb6ca11039269b9b7b84db22a7` | `cc96c8b4cfaaa50d928f1077dd614571151a13cf` |  | main | chore(13-ts-topology-seed-only): fix the QA proof's queue id for the publish scrub |
| `0bc2f2062f4a1f8a6c3c6573f3923a76cf9cc66f` | `7c05c0b960e140c8498a327b6d766827eb481a17` |  | main | Replan 1 (R50-R52): infinite ratio in SchedulerRun, binder code placement, duplicate ids |
| `0cda0b9d7a6e1419ab1fe738da3a730332188e41` | `7c88fcac1118b22b157ac30e49a81c6b9423ad0d` |  | main | chore(hacf): record the HACF v0.6.7 kit upgrade |
| `0ce6fbb504e6535039602b91f0335ec6d02c519d` | `a9cd6526aeab7c1da66e5655e5167ac4b12f247d` |  | main | Add v0.7.0 mission spec (release-0.7.0, slices 01-14) and PROPOSED ADRs |
| `0d2a8d31b83277be812cd0e797b08251450cee67` | `e06ada7e2331cf54ed6054a9703a35e672ae2d62` |  | main | chore(hacf): upgrade HACF v0.6.2 -> v0.6.3 (b7dcb44) |
| `0d420d7862a19f0799a8cbad55337024c7548e92` | `3fa46020d586d3ea286e790d62857cf9f6457d06` | 2026-12-08: 1ab475d15451 -> 0d420d7862a1 | main | fix(05-ensemble-plans-records): recorder skips un-run plans' rows, --rederived-from, first-ranked frame test, openconf re-cite |
| `0dcd3fc3b5ee068583eef5ff9d51dc9c1f000f6c` | `c878f9ac16203817e83abac3fe82d758aadd13da` |  | main | R32 gates for the Tier 3 E2E: GFN2 identity core, TS4a report-only (slice 09 C1') |
| `0dd2ff5fceb2c668dc3e703150cb1bc96dac103c` | `e67d80ed3deda59b6f0d246000f9694306f23a75` | 2026-12-08: 952aa0d8222f -> 0dd2ff5fceb2 | main | fix(04-lazy-ts-permutations): build no relabelling table when seeds-only |
| `0e0c5d1f02203170328a1ad496638dbd04660e2f` | `1ab7c90df8890823efe17259d8fbd04278ad431a` |  | main | Accept an infinite selectivity ratio in SchedulerRun (R50) |
| `0e8253f1d83826a3861d31bc2b39359d1fe7b453` | `a59f103658fc1e032569b9f3b57efcc9f0550c8e` |  | main | Add Tier X selectivity chain and review export tests (slice 05) |
| `0ea768b31fd9d81a782e06ca751364d8da92f1ea` | `e60186a1bc08edc2f02ebcbb1d019374804e2967` | 2026-12-08: 99c8bfd313d0 -> 0ea768b31fd9 | main | chore(02-nhc-e2e-phase3): record the halted UMA run |
| `0eb896aa81abe1a9265d852bf5348dd2e46db50f` | `f6d3dd0f07318e5ba7cc8959ab015ff47d2209c9` |  | main | fix(release-0.10.1): record a seeds-only search as sampler_used seeds_only |
| `0fd8789db54eee5550e95427d26d5a5856dabafb` | `bf18b7493ef0f44a53c918046763d9e983a52a2d` |  | main | Add the Tier 4 harness-to-plan converter and parity test |
| `0ffb88b6547e160bdc063b1882de12f49138d70c` | `3fdc7d4dae49177fafefcd21c7d7afc463e93301` |  | main | docs(07-known-issues-runtime): add builder evidence |
| `1082ca068622786a49c1ee2de2d7b3c95ee0a43c` | `9d73278bb5bc4d793ec60072104dd9373cac5622` |  | main | replan(release-0.10.7): slice 13, a deterministic near-tie pick in the TS ensemble |
| `1085b8af8e5edf7c00208ba953334d8e1bd0047a` | `290d50dbade132b8e18b9ae6d1d6bc28ec690e6b` |  | main | geomeTRIC black-box TS cross-check harness and ASE shim (slice 11 C1) |
| `10887c5543e08d3b969987760b9f85022d9152da` | `9cbe51aa5fbef0b6a4705b62861fc79fb0f6d9f5` | 2026-12-08: 4155601cd196 -> 10887c5543e0 | main | fix(08-dedup-pairing): audit round 1, hard-case asserts, bounds, full table |
| `10cde907d9cdae38cdcaacfb9dc409987d6283bf` | `ef1438b9c3f169d31f6a2a36345fbe1772d2e7f4` |  | main | feat(tier5-data): add Tier 5 structures, checker, plans and minimal one-pair cycle |
| `10f791f6bdde15a5558c9739d8c004a8cc451592` | `9763110c68cce2efc2a8fffa97707313c43ac3c1` |  | main | docs(14-tier4): tick tasks and keep each engine command's host check |
| `110275cde0d649c486e3138ef665ce32e76dbbc1` | `cf47669729b488f718f955fd94f1b2609b225839` |  | main | chore(02-graft-contracts): reconcile graph after audit |
| `1128a1fe15567ce8cc40d11e6be994c807dd4ba1` | `e2cf28c417d2c5ff9b5dce4402de192d6efb876d` |  | main | Core-frozen pre-relaxation relax_constrained_core (slice 05) |
| `113d38c8e801b20e133063761e257f17d528f366` | `8cab1e3d74f990962f3e9d4565549418d7ddae45` |  | main | Add the TS ensemble runner (slice 06) |
| `11426e06c501e5c41a8ed8d62587fc445c1faa25` | `e7606878f13e95f4a1603e6ee077148a3f24ec56` |  | main | Add the v0.7.1 quality record from the verdict run (slice 09) |
| `121294531dad55d3b92ac10c64944363acf02bb6` | `15c91290e44d1f5713a6c51abf1332a3fb023754` |  | main | Replan v0.4.0 mission: measured core-freeze bound (R26) |
| `12730703bbc5d0f72a8aba7a835327ad06f4229c` | `3ef3fe2871f22d0672cbaa71aa300a7453b56e1d` |  | main | Add the v0.6.0 acceptance record assembly and reproducibility driver (slice 11) |
| `1297cd387a66362d422be12cbb43b6924cace086` | `26c1f9d97332d36f02f841f6c87dd133623f5795` |  | main | chore(09-refinement-levels): record audit FAIL (iteration 1) |
| `12d4e76be1038f8c9cad572b51dc53bc1ea91e94` | `2d4fa9feb862a7bd5325e7343e5ac74b0b3da0ce` |  | main | feat(11-rundata-network-cli): RunData sections, scheduler export, run |
| `1415942f754256b4418a6e8a3d37125de091744d` | `5c1ba4a131d2c78144c3daa9ab53beb132cc4bd4` |  | main | chore(09-view-components): flag blast radius, record executed |
| `142d634f141280ed9ee882cd9ebd076277c1c068` | `410e845dba6edb490f2bced6fe4addd68c48c623` |  | main | fix(06-dedup-prefilter): floor = M r^2 / 0.061 per pair (fix 1) |
| `143fbb95e32ecbe98b5d80e09b675a27b41022b9` | `2167baaffb0d1e6a6fb96625751c298298e7ccdd` |  | main | chore(12-heavy-crest-t5-cu): close the audit with the QA proof and the ledger |
| `147a9ead3209b78a613e0ee5c1599024d45ea154` | `0cf5e10f914eccabf82adb1daa3a310bd9e25d46` |  | main | docs(release-0.10.6): CHANGELOG names both design documents; mission close with five replan stories |
| `14984b8e805eba8eb68ce770c837559b23ff3336` | `fc7b366a39d295b1d1f08da3f01eeeb2cf2c408c` |  | main | chore(08-bundle-writer): audit PASS, reconcile ledger, close slice |
| `14d2da166d540e09452e54ecc97cf9efb38d15b3` | `fdf5c22870d63187e656ef1c01c60f9d520a5a2c` |  | main | docs(v0.5.0): correct xtb gated_on text to name the R32 identity core |
| `151905d63ebd8032b9a8dfbf7dca9101ff5d5a7d` | `c65df28391e5eb12533bfc625de0db9aa9ecfc8f` |  | main | replan(release-0.10.7/11): compile slice 11, documents and the release record (T-27) |
| `152666f2fb2348c8011113ac419dd3f581025337` | `311cebc92649d790eaf060fbf53c64d25abc0cef` |  | main | Fix the flexible E2E face gate: use the seed's own face (slice 14) |
| `15d19f95515bc4743d283e9ab95b268e1df1248d` | `eaf23c26c3a61ca5e968372ad00b85b9dc074c4c` |  | main | replan(release-0.10.7/10): six Liu-derived unit data files join slice 10 (T-26) |
| `163d1b0491f3d9b11ecc91e55fe7c3fbcd6c2cb4` | `41ff8873d1fbe24714b6d5a8bd141c6ee741935f` | 2026-12-08: 143513e0e829 -> 163d1b0491f3 | main | chore(04-lazy-ts-permutations): close the audit with the QA proof and the ledger review |
| `164102c61a597755ba5b268b86a5655d62e70e4d` | `11ba3059af7b3ba0f08d0f3cf488900dd76e5f1d` |  | main | docs(06-dedup-prefilter): re-measure under the exact floor (fix 2) |
| `16c7c86871c38cf103d136168b6be140dfb6bee3` | `e6da0e99305eb8e12dcf22a387b71d5352a3d8a2` |  | main | docs(readme): TJ's pitch and full planned roadmap (v0.7.1..v1.1.0+) |
| `16db26f0b17882ced5db7e001754102925d023f8` | `d0b0b6ceb2482b3e40919ab1efef87c36f188aa7` | 2026-12-14: d9ad2ab75416 -> 16db26f0b178 | main | proof(03-ir-case-data-tutorial): fix round 1 builder proof; executed |
| `171300080740ee43c374e944dd1d6b26f2978ed2` | `30f3560481f0130c177b504f5eb71486986686e5` |  | main | Key the GPU KS Hessian route on cartesian_basis (0.8.0.4) |
| `174a78397edf3035dbfb3da608b49fb949f48aec` | `71e628e7a46591d5f2c4544c5344e2cf9fbe00b5` |  | main | Promote v0.4.0 M1 fixtures (TJ's Phase 3 review) |
| `17af9781d539dd7af012f87654e2a1e05be4cdf1` | `214fda56952fb1c8427547d8041c6f27c51d29ec` |  | main | M1 acceptance helpers, v0.4.0 driver and record merge (slice 07 C1) |
| `17cfac56559d12d6f10191e628295c20b59734a9` | `384103675fe8d3392c8ca9eb37b2b8c8d8ad9938` |  | main | chore(04-metal-species): record execution, proof and ledger flags |
| `18a65a43642d1999be6dd4d0fb74ec7725c8e786` | `f5bd3c9bc3adff8598e2b5b5cbd0626f0cd37d81` |  | main | missions(release-0.10.5): lore capture lines in the mission-close format |
| `18c1d1cf5fb0d3fcb1b32a91d188b22419314e25` | `49a98c8f96293b04a234b7327b334e982b89910f` |  | main | docs: record the v0.3.0 release in CHANGELOG, README, register and active context |
| `19342a21e7abbcaba1699f5c042487c98855fdc5` | `8d04c6d46168ffeda3c76753db3caea6bf044160` |  | main | Replan 9 (R61): add slice 19, scheduler records for export |
| `19afc5523629b5b392a1aa33be2a7077a99b32a3` | `a917df25f5e3049ad2ba31fc4b673397312bb93a` |  | main | test(14-tier4): HF-13 UMA candidates, 13 commands (v0.8.0) |
| `19fa05fa3d9cd9df5b7d0ebb753f7f30e10e02e3` | `ad77c8ec47011e1b6cca9075907b857c80eb880b` |  | main | chore(12-acceptance-record): tick tasks, record executing, mark blast radius |
| `1a186185d1651d3f7a418463da37059fe52cf7cc` | `354378e1a53c97965c44b1da2ecde91ecb928950` |  | main | Replan v0.5.0 mission: PySCF Cartesian d functions (slice 15, R30) |
| `1abbe178ccbfebe8e726d48d013a34dd1463e6a2` | `956837a34bfb555ad004d123356e9136db7a2234` |  | main | Add the replan-7 v0.7.0 review bundle candidates (slice 18) |
| `1ad0738c264296927c7bdee7fe4fb791132c9478` | `30b9cbbf48b5b44bff660f3a1f55efce06efd4d6` | 2026-12-14: eae4f79117e6 -> 1ad0738c2642 | main | replan(release-0.10.6): plan B; ADR-0110 proposed, slice 06 added, slices 04 and 05 revised |
| `1ad0cc787e350bf0270ea035fd7c42596b346e07` | `62fcdd722dc221864627631b6d19a4ec6cbe27b0` |  | main | feat(19-scheduler-export-records): record review units on SchedulerRun |
| `1af8b0a9fb2daea9b36fefce72ae80bda4c8777d` | `a486af1006c93f550e615d43bfbd0edb14903421` |  | main | audit(release-0.10.7/10): PASS iteration 1 at 4f2c4eb, rest out + guards audited, ledger reconciled for 10 |
| `1af8f0d121339dbfdbbd951f22fa856ecdac071b` | `aa8c4842df118f1f75462c971e1be2bc3635dee5` |  | main | chore(13-acceptance-verdict): reconcile graph after audit |
| `1b172f2602a4b7466e99f942f6356f69b601f4a2` | `af5ccc4a16d60a99d4fc04c7e8a9a863b8fd4d7c` | 2026-12-08: d9ef8d530df5 -> 1b172f2602a4 | main | feat(09-dedup-wiring-regression): the exact pairing at all five dedup sites (ADR-0098) |
| `1bedc0766c15968d14e65eb11030f0ce01b67915` | `389dc498f809ecfd3bb71279b7339df0e6853f58` | 2026-12-14: 2a019df9a98f -> 1bedc0766c15 | main | replan(03-ir-case-data-tutorial): separate what Faiges 2021 reports from what we derived |
| `1bf73acedf987fb27b331192e09eb1b6bb0b785e` | `799f2c9c23ca50aa6b9f23071e861646ae4d9cbe` |  | main | Add per-pathway pruning and the selectivity runner (slice 07) |
| `1c06fc674ae6236a93c191e5c360a8c2892abd77` | `935e0ab943dfc048d9209d13f479e4fbcc71c759` |  | main | test(08-e2e5-tiers): candidates produced at e0ccae0062132bacebbcbad260ac9e8a0e222bf3 |
| `1c83ba5ff1cb41b99dafa8a8f230b3fc52d08634` | `ed8c960b20a089cb6bef76f35621cda1bfadc58d` |  | main | chore(03-summary-reports): record execution, proof and ledger flags |
| `1cb844b96c4ac7535ab5f95ddb5aa2717bf80514` | `2513b69e27df3350bb09c70e96da4d26bce84fff` |  | main | proof(release-0.10.7/09): Cheong 2004 e2e guard proof, ledger update, executed |
| `1cbd0def5f1f85373e3238c1dbda6b5a4fd57736` | `b47afcabcf579273b276d794dab1fb5a7fa44c8d` | 2026-12-08: 7bd04bb1cf61 -> 1cbd0def5f1f | main | chore(04-lazy-ts-permutations): record execution, proof, field note and ledger flags |
| `1ccac99762faf2af43e5ec63cadc7987a48bb07f` | `e5bcb4eb2dcc71cf94aacbb2f9be0839ed3d0a41` |  | main | v0.4.0 reference starter, discrepancy register, PD-008 (slice 01) |
| `1ce11b22abafe1479a0f00688b377034940c09ad` | `7f1a9d0dee2e59ac0586dd4f4e0e46f673e23785` |  | main | Add slice 14's flexible-ensemble entries and run commits to the v0.6.0 record (slice 11) |
| `1ce70494d87ededc5aa5177e8ba2a08f9c8972f3` | `2b85c46d9f28417df15a3257fe085819a429dc2b` |  | main | chore(03-engine-error): flag blast radius, tick tasks, record executed |
| `1d261104e604395c35245785d3584a3acfc77a15` | `a19137c9342e9930fa775d1298b60caf194878ba` |  | main | Add the integration harness, marker split and mock policy (slice 01) |
| `1d76795204edd4bdf312e54e19a7e66f38264f5d` | `fa72e0a9079e75c2495cbfcd2b18eb822b84eb4c` |  | main | test(14-tier4): GFN2 Tier 4 and kill-and-resume candidates (v0.8.0) |
| `1da08b0bc1d201b5bbd89f5713f947897efba5c1` | `2f028166e49bad6162d3d5ea2001a91c9f88cb75` |  | main | chore(08-e2e-diels-alder): reconcile graph after audit |
| `1e07932a750888e1f730de30f5c4cba97dc21ad4` | `0709ff61dbc2c8e27d80597d78d248edeb5bb370` |  | main | chore(03-single-site-enumerator): flag blast radius, tick tasks, record executed |
| `1e22e0669fce4ada4ccfab0dbdb5147aac605b13` | `92cde638ae008821647569d1bef19f2a16752a5a` |  | main | fix(release-0.10.7/07): moved_atom is deterministic across numpy forks, fix round 1 |
| `1e39dac74a3dd03242d2588c881d957aec192826` | `aa8e1f168147cf48abae0e63c3f2ae910384bb73` |  | main | chore(02-core-contracts): record fix executing/executed and audited |
| `1e3d4e954da6343c3e716ec300f82970386784f7` | `1b0da97b378636890d202f1b1a3c556171b511f0` |  | main | test(12-t1-order-free): candidates regenerated at 09c7a0317dcd1f5e65470216563ab4504bac701b |
| `1e9b54ed015f23f1e5c3fb80a9fe07dc57b22dbc` | `12ce9be93e01b711f6033a5c02d24ab98332af94` |  | main | feat(17-verdict): bump to 0.8.0, README, CHANGELOG, DV marks, verdict generator, export fix |
| `1ebfa58ab5d098d6bbac41cdc5daaa88847a6247` | `fe84998e088e6a32f02f85c2080a080e2e7b5cc2` |  | main | resolve(release-0.10.7/14): red-team F1-F7 accepted; observer times the new search, gradient + eigenvalue guards, per-step band log |
| `1ed0bb450fcb0a5da752da7867788806f3949243` | `453ad6440e8edb30b7c33aac4ddf1e328592bce5` |  | main | fix(09-refinement-levels): merge shapes on the seed graph |
| `1f3ad54009042b348e546c71fc926e9d30938d3f` | `b65a43ef4b9be80c86bd78fa955f4a4cc1bac3fc` |  | main | Test the push chain to duplicate_after_push; drop a re-export (slice 16) |
| `1fa1c72f0b7badebeac16dfb4e29d11e7357949c` | `210a94dd87a3bdcd3d23e7e0bbab1c7a1ccdaed3` | 2026-12-08: 6415d644674d -> 1fa1c72f0b7b | main | fix(04-dedup-fallback-chunked-rmsd): refined ensembles keep dedup_atoms; proof paths |
| `1fc9d74b0db9f249b6e6a6fad0b3dfcd2043068d` | `72ee063f4bc3aa313a33fcbe14b9fc3cc07a07fe` |  | main | spec(release-0.10.4): slice 14 ee over ensembles under the absolute orientation check; slice 06 resumes CPA/NHC from cache |
| `20538b50d794472dea09f4ee714153a902cc7235` | `8caa91fd57429759436bc504a5e3747a59c24637` |  | main | spec(release-0.9.0): add slice 12, a terminal forming end has a face and forming bonds are not bonds |
| `2083a35b73fe09024597304b1c66e436f76bf3a2` | `76286bc615baf43521e59e0b42ec3e27c7ac20f5` |  | main | replan(release-0.10.7/14): noise-aware P-RFO accept test on DFT levels, ADR-0114 proposed |
| `20c9f534c439bb3b8a9ad6536b6ef939c37ec71f` | `5432541de4b6b883908fb517e0bbc6065c70e940` | 2026-12-08: 47ee9dd8e427 -> 20c9f534c439 | main | spec(release-0.10.4): slice 13 reads NHC's SI from outside the repo; slice 06 amended for NHC (i), Q-I3-R B and the memory ruling |
| `215e8c7ebe51285cfa9f3d33c343e57ed756af5e` | `9949e42b9a4d80b7551cd53f56caa614ee9f5d0e` |  | main | chore(hacf): record the HACF v0.6.8 kit upgrade |
| `21a9ead39eead522ed26f1bb03efef04dab8998f` | `9f741da415bbba948d723c9d415622c4e8f80f68` |  | main | Take the CPA structures out of the repository |
| `21ece4e35dd0da63692e3e77c1ad80a9ebb566de` | `093be552d74c45864e50b2cc623e8eda547dc40c` |  | main | docs: record the v0.5.0 release in CHANGELOG, register and active context |
| `225cfbda6f976261542287419a78abbfaccecff9` | `5deb1aca2c378d03d0d5e2ede277e8c5e3f4974b` |  | main | chore(07-known-issues-runtime): flag blast radius, record executed |
| `22a59a7c8ea5f539a7286b7cf4894e50eb924e4e` | `ad3c7a50e272af588d84d9514b736bc201673d1a` |  | main | chore(06-m1-fixture): reconcile graph after audit |
| `22f7ef495efda4b97341b440ddb6552bca17c9a5` | `4249aa327d79f90fd69cc803bff742c17f0daea4` |  | main | chore(06-frame-capture): flag blast radius, record executed |
| `2317c42f36ec523f04bc8d2c73b35cf6dc60c022` | `13b05e023c131c621bae1ee7382dab8b5f5e1d41` | 2026-12-08: b8880adc4eb1 -> 2317c42f36ec | main | test(03-identity-e2e): candidates of the identity re-runs (not promoted) |
| `233273a2cd77f5a7a0d2936b2f2a5b73699268a5` | `12b4d743f4750f5756b0c65b8617cdb22a94f476` |  | main | docs(03-ensemble-sample-keys): add builder evidence |
| `2365953a12de9f4bd06cff418e519ca7bb8f0972` | `1525f3c4643cd2ae4985ecae389d6dc3b6c940ae` |  | main | Expose per-sample stage keys on TSEnsembleRun (slice 03) |
| `238e65c76910b610c7ea900b8032a4c232be535d` | `c3a4e3235b815f2ae5eb26e854e226de942b3ebb` |  | main | Graft contracts GraftSpec, GraftResult, CloseContact, JunctionVolume (slice 02) |
| `23a0ac0f2a377696523b08b709732976c15acbda` | `947458e7930325c12899da8d4d2d195586c82d78` |  | main | chore(10-t4-relaxed-exo-start): record slice built, ledger flags and note |
| `243b619387da79baddd11dd378ddfacd3bf65409` | `e24db89f9938679d49dc0f5d8a7081488a9bd534` |  | main | Add the v0.7.0 fallback E2E candidates and run records (slice 12) |
| `245e31360babe862e2c5990dfe4ce32ea31f5792` | `01cdc1b118f0643726d9488cc575515e6bed7159` |  | main | chore(14-tier4-resume-hf13-e2e): record execution and ledger flags |
| `24668b35e8c1074a185121d7bca9ce3995bd9866` | `7234c45cd4174eda5eedad0c4344c7bb8f48e082` |  | main | Add the v0.7.0 fallback E2E units and gates (v0.7.0 slice 12) |
| `24f447b75f574fcfe91d2bb757b6a1d79e277fba` | `e443398aa7d17ea7e0761e8602d7b81cbe8ec822` |  | main | audit(release-0.10.7/14): PASS at 9eba113; QA proof, audited |
| `2568ad12a493379c12320880fb97aa18be996984` | `a697c39cdc3e5cbd2f68c5d697461b8f08b18b33` | 2026-12-08: 63bfb3044159 -> 2568ad12a493 | main | spec(release-0.10.4): amend RT-13 for a forming H (lead ruling 1) |
| `25fc5ced84a6d2ac627b9e01c43a53c46706859f` | `71acda84bb12466cbd090bfb55028a2d017a4615` |  | main | chore(11-crest-wiring): close the audit with the QA proof and the ledger for slices 10 and 11 |
| `272b1b46df0c15f02665aaa8c008ed39641a87aa` | `0d2476867765307ff248f13327c40f380893654e` |  | main | Add v0.5.0 mission spec (release-0.5.0, slices 01-13) and PROPOSED ADRs |
| `27e33988a1a03124b5d7a885d2c9910a66f1a03f` | `39cd13d2cf3e63d49e058473261f791cda99ebe8` |  | main | audit(release-0.10.7/08): FAIL iteration 1, proof section 6 does not point v080_dft at slice 14's runs |
| `27fa7bef993c4e561d61669c5438d3c91ff3faae` | `8780d32d54fda27dbeecc38546ca6de14c7da68b` |  | main | Replan 4 (R29, R30): add slice 14, an alkyl-series flexible-ensemble E2E |
| `28d4b25b9b16ea083f3e831417c7f49e31051729` | `0283df8b4da51ab9b4feb3cca4a5abf632fffa03` |  | main | proof(release-0.10.7/07): progress for fix round 2 |
| `28dad56e8fd0d58b7b826a64d75606f78b07d6cb` | `b5dda342516700ab28704f818ddd5a7167ceeb23` |  | main | PySCF cartesian_basis option, keyed only when True (slice 15) |
| `28df5802ff2e5683740c0a0b0c933138d4c06db5` | `41d06bf859eba2613dd2aab6ddd17816d3e5a049` | 2026-12-08: dc4fc4bced50 -> 28df5802ff2e | main | spec(release-0.10.4): compile the dedup redesign: ADR-0098 PROPOSED, slices 08-09, slice 06 re-pointed |
| `291b666bdda3fe3c890f6acb0baf758e572f02fa` | `a2d2812de837a4b6baeb5e9d158c9be9c1eaacf5` |  | main | docs(references): use print years for M06-2X and 3Dmol.js (lead ruling) |
| `2a69c40181a723cf24d04e7f29dd302524a3cb10` | `b2aaf699f15b56c72079cb176ad7476fab16df7d` |  | main | Add RunPlan candidate fields and the untested scheduler (WIP) |
| `2ad7c5133f55f9c22da31e4778abb950cefc46c4` | `3e838aff7aa7d42328de139e5da99e182ba131bb` |  | main | chore(01-openconf): close the audit with the QA proof and the ledger review |
| `2b02cd3cc5c20205d951e133221b0a52baa16e58` | `3ba9279b1787f11d5aac38ae9c92620aa9d11d53` |  | main | chore(19-scheduler-export-records): audit PASS, QA proof, ledger review and close-out |
| `2b0d5044a27f0bac616da99fee18a842fae991e9` | `ba7888a9d9e5703ef8597fbb1d36b66b8a12c440` |  | main | Add the Tier 4 mapped endo/exo E2E with TJ's pruning check (slice 10) |
| `2b635b73902c024dd41e4ed9577eb08cb2987524` | `88bda06e19dbcb5e7bf93421ef58f0d5aa4a5f67` |  | main | chore(05-five-tier-harness): record execution, proof and ledger flags |
| `2b6d1fb7e9d917f14db72fe554afc6f279a143f6` | `71a56dc41eb42149421b2360d3fbd624fe16d14c` |  | main | chore(07-tutorial-docs-verdict): execute close-out, ledger flags and field notes |
| `2b830030de1f18ae6a70492836c6594671075d70` | `859999e316df948c26dda8471e9cd655eb2bc62d` |  | main | audit(release-0.10.7/07): PASS iteration 4, ledger reconciled, slice audited |
| `2ba0d40f8c8a5e0f7b1f49f8599f0202f6a8cea3` | `a853009bd9818bd04d6207ee0cd15f852ace6895` |  | main | Promote v0.10.7 structures and runs (TJ's Phase 3) |
| `2ba314849b7b9ed3350dc90befda5360d65877f0` | `2af91ce1be63b7f08ae4f1545dda7d0018c7a990` |  | main | Replan 3 (R28): add slice 13, a wall-time guard on ensemble pre-relax |
| `2bd8e914686a3f4d6028f649a64e467461ba1dad` | `e9bfa21a11911fcff32a75fb261e05f7e9d36ade` |  | main | chore(16-review-dispositions): record fix round 1 executed |
| `2c1dc9f0819c0222b5d602432aa068864f3bfeb9` | `0d1ebef59b689734e85b4510a743e35c6d918dd0` |  | main | candidates produced at C1' 0dcd3fc (slice 09) |
| `2c2ae1219c0502fcb8403dc03c07724589a3df0d` | `2b1d5d8792a7507c8aee0bda85cc94dd2bd2f1bf` |  | main | chore(09-e2e-unmapped): QA proof and audited status |
| `2c2f9cf5b0a2696e57d30694fbd9dfa5416b0970` | `ba8840c891f4dfe8a433934e5dcdbabeebfe476e` |  | main | proof(04-mirror-on-pairing): replay 0 of 362 changed; ledger; executed |
| `2cd6f711ecdd0a70259ede22db4c58db5e25d2f8` | `1231a183746950f5064d994f8017b4cba911eeac` | 2026-12-08: b60ec0a17597 -> 2cd6f711ecdd | main | lore(ADR-0098): approve exact graph-consistent conformer dedup |
| `2cde18f21e2251f9877a9a7b125245b5db18220d` | `fcc96dd1279d65f0a01a45c35c46e06e764190ba` | 2026-12-08: f84ef707eb45 -> 2cde18f21e22 | main | spec(release-0.10.4): compile the identity-gate and conformer-ensemble mission and seven slices |
| `2d2284f5abe0f31fd0648d3e7133fa274f035bad` | `ce03bfd454b988a84fffb3786efe800e507b5d60` |  | main | spec(release-0.9.0): add slice 08, a forming-distance window per element pair |
| `2d4e405d3ead6b2586c542759511fb7d55eb0bf6` | `d2c19eee31b7abaebd3e86a4eabb2612cbde5997` |  | main | spec(release-0.10.6): slice 10, the Paton 2011 structures leave the current version |
| `2dbc3ec1a9efcedf0d93d033e93d5226f2eb0765` | `a0808597f78322675b09cf85d8c3dae49939b973` |  | main | Verdict gates on suite, vectors, commands and skips; R28 roadmap text (slice 08 C1) |
| `2dced28c427fae05ecd20b4b3dd7e45043330525` | `2621db8a87af39419784aed0096f4f473ab66a2e` |  | main | candidates(release-0.10.7/05): the 15 runs on our structures, for TJ's page |
| `2dd4ad2dd804cf132c8aa445587c1c28d866a878` | `00eb29c20038fc43918e51569bfe64f4e773bc28` |  | main | chore(02-run-plan-contracts): record audit FAIL (iteration 1) |
| `2e525884cf9638fa533b1684386a1438beb68cd4` | `c10a0b5d21b43ee45a98de1af23897cde58f13f1` |  | main | chore(09-verdict): flag blast radius, record executed |
| `2e555b5f8f8d4dff0c8c0a4b5cfd034ed7dc7e81` | `4690db2ae7dce7a2a10449d13c0a01c6465dc152` |  | main | fix(17-verdict): skip SchedulerRun records in the graph-file scan |
| `2eb9cbe2ba1dbaabbca26ea9ae9b37c7a66b1e55` | `f01cba6a44314f9b7fe73a9500d0481e48cc29ba` |  | main | chore(20-projection-worker-dirs): audit PASS, ledger review and close-out |
| `2f046eef81f28e161181aafb7f7bb61d3c8ba607` | `3f6e47f903e4b0be0efa8086be39b6c5c36063c8` |  | main | feat(10-crest-provisioning-options-cache): CREST options, runner and cache |
| `2f2ba15e0a89d7908c9363f7f58758b178bd4534` | `1dc6ce73de65ae651856d340fe576f53d67f015b` |  | main | docs(09-verdict): fix round 1 evidence, record executed |
| `2f7b09ca2109a32b7148553fad4f817af3073fbc` | `8327002f36150f2431cd42fc63e4e115c74ca7d6` |  | main | chore(07-verdict): close the audit with the QA proof and the ledger review |
| `2f9248d60faa128bdef78876b3c04f2efadb8331` | `a2aa319ab462dbe4d29a3f3676ce961824ff2a4c` |  | main | chore(06-frame-capture): audit PASS, reconcile ledger, close slice |
| `2fb0d21a14110e195c183bed1ffcb15a0ea97098` | `3340e8931dd9a5a9fe46de09bff7fa5af3f2c19f` |  | main | chore(10-e2e-mapped-pruning): flag blast radius, tick tasks, record executed |
| `2fcc8be0fb206519d9e1674f8c7284fbaa286a74` | `533f9ffaf5457546cb85a45fa2c2354bef39b4dd` |  | main | audit(08-dead-code-and-doc-refs): PASS, reconcile ledger, close slice |
| `303bfaadd9cd30a658cba03cd2cf611184d93e50` | `07e532aeea660c50404a8832bd065d411c7f33be` |  | main | Replan 13 (R65): pruning code from the gap, coded optimizer errors and the run budget |
| `3048a81a5445fd91941df663add63452734f6534` | `b9eb1e714e92dffde31ed2e1b116c4a21296a9de` |  | main | spec(release-0.10.0): add slice 09, the H-C forming window and the Cu UMA reruns (replan 5) |
| `30d2fec940147c2aa1db787adf3236a06249ea69` | `2258d835cc2a1d377ed77694ff6817ce65c86327` |  | main | test(03-sn2-case-run): S_N2 E2E candidates (UMA + GFN2), Phase 3 pending |
| `318a4c7537a08e16ed57ed044afd69446a25deff` | `9e2ed23c57fb3172d740d6b6bf525f0922f38239` |  | main | chore(02-openconf): record execution, proof and ledger flags |
| `31b483f29f54926868d47ee82423baf6fc550d8d` | `eb9d9371c72654dc5a5f86e940c963bcdcb789c0` |  | main | Add v0.7.0 enumeration contracts and frame fields to core |
| `31b9738b99c788d072cd579dc98247293a82977b` | `ccf8c588753f77d2b3341f11433db1c6f1bb6146` |  | main | Replan 1 (R26): slice 04 makes thermo package exports lazy |
| `3209a555df713162818c2b9ff19fe6b01e86f6fb` | `51b45d89721ae2972bdf6385d6b04ca7d5a105b2` |  | main | feat(15-ensemble-single-negative-mode): an ensemble re-search follows the start's single negative mode |
| `3264955aef7af813f27d804e4d283390dfa17048` | `b8895e4181641c0aef323dfac378223d012e63a3` |  | main | docs(06-known-issues-tooling): add builder evidence |
| `33b92128bc0e0b2a56842aa43809448d6b0f3028` | `e91300c573123be1dcfc82fe3357ec45e1d4568f` |  | main | chore(13-review-bundle-and-record): flag blast radius, add execute proof |
| `33e1cd72c6d8b3b66bdb9ed261f7cb775c49b7a6` | `26e73b9ba33aadb8ae79a5f36bcfdd24cc4527f2` |  | main | spec(release-0.9.0): add slice 10, Tier 4 runs TS1b_x from the relaxed exo graft |
| `347d8aab0482311b47e3609c0a77c76af6e7bf08` | `21e9e48c7ec7e76b175b0b67da036631f8375b28` | 2026-12-08: 0e501786961d -> 347d8aab0482 | main | chore(02-metal-case-contracts): record the build, its proof and the ledger update |
| `34c244618d9f175eae8b74200fd524610dd1437c` | `48ecbc87385f1341ac30497e5e9d3b70bc7c44a7` |  | main | chore(20-projection-worker-dirs): record execution, proof and ledger flags |
| `34de2b4bc912c02d115a2ebef3d8d047281d24b9` | `bd67335e9fa238c6f99a66a6f67f8ef0838547af` |  | main | Upgrade HACF to v0.6.5 (pinned a215447) |
| `34e854a050ad8362d9beb1d0a3067307cbeb8589` | `9694a26958ebb58aa0997f2eee7f77d36f9a158d` |  | main | fix(16-ci-green): test-only CI fixes (fetch-depth 0, sha256 asset pins, 1e-9 A graft coordinates) |
| `35175bbf97b02877852ba16fe7a7d1dafef035aa` | `e9ba5a40c1c3ff545a49c01b18615808992a8e23` |  | main | chore(16-review-bundle-phase3): record audit PASS, ledger review and lore gate |
| `358f32681ce5e3d8b9d11be1fe5b6a917a4308c5` | `9eee3af6049acd29f2d397dc39071a8a34d3bb4c` | 2026-12-08: 5a1437f2ce05 -> 358f32681ce5 | main | chore(01-identity-gate): audit PASS, proof and ledger review |
| `35b95c1d69a4772523df4542af0754b224dc39b5` | `c5bb2144880dec467476745bd2c2dddc60b79469` |  | main | docs(04-tier-x-ts-seams): add builder evidence |
| `35e7b100daf3d01311df437a7cf31d30c6d4f852` | `00fdebff9268529d4329c1e6253b381402fc8396` |  | main | fix(12-heavy-crest-t5-cu): five_tier.py: no dG-dagger without reactants |
| `3654edad3135028ef27f9f1fe4736b317e0de58c` | `27f043e68f51e1d5c04dec3eda70b330c882e179` |  | main | Add the v0.7.0 E2E inputs and offline checks (v0.7.0 slice 10) |
| `36b034517e61a6ce122feb85c6d638edb98cbeca` | `5b837fad0ef4ee4e1090463b0f76b20794dee08c` |  | main | audit(14-ee-over-ensembles): PASS iteration 1, ledger reconciled, slice audited |
| `36b0c15153ca6194a0568ee2946ab5d8fa7b65dc` | `37f327c67d99fa4478e4ecf4dc11a4a32000b311` | 2026-12-08: 020c4ff061f3 -> 36b0c15153ca | main | docs(05-verdict): place the metal bond rule at v0.10.5 |
| `36cae5bf1cd2b95d8e60e36d9a8cd078bd873d5a` | `cda7b080e0125c1bcc67cde99e31f126bc7aacb5` |  | main | chore(09-refinement-levels): flag the ledger and record execute proof |
| `370e6ff88acb754922b0b2101de689bc97e382d2` | `4ec741e10903a0d8ec62f3e132c683903e333426` |  | main | audit(release-0.10.7/06): PASS, ledger reconciled, slice audited |
| `3743578be7e6ce011fb7c37afaf6ca01111e1c58` | `770f290562bde59b73828f864915abf7fa3b9a98` |  | main | chore(13-review-bundle-and-record): fix round record, proof, executed |
| `3891f06d764f2e8467aab0537281edf3aeac653a` | `bfc20bf8b99214ffeb389826d1264b974088af42` |  | main | feat(05-heavy): accept H relabels at the fallback pre-relax; sample Cu TS |
| `38a1f3fc026ed74dc13d73b85e6990b6ff4ab596` | `876707dd7b2241bed2fbc2bd5c04a0db24b1bd7a` |  | main | chore(08-bundle-writer): rename the M10 proof to .txt |
| `38ac4613439005fa2fc9c95638df6907c0131305` | `ac1c87c11e666fdffa1b7114bf1e65ba12e902db` |  | main | chore(release-0.10.1): re-derive v0.10.1's ledger structure on the v0.10.0 ledger |
| `38df7926e3278fc7fd39afa800d257691605b33a` | `d5c1391c231fa8109794aea7b4a23b82c110a797` |  | main | chore(12-acceptance-record): reconcile graph after audit |
| `38e32d961d9bdc33083c408f417a0c8418b39fb2` | `8d904b4a7403a45eb6707181bc5a3f04145c5dbb` |  | main | docs(release): generate the v0.9.0 verdict block from the verdict runs |
| `397501dce52e2ba3a8c5ab2fedea1cd6f4de1928` | `5c1cb85f51661ee7fcef72b53a795e7694e10eca` |  | main | v0.5.0: acceptance verdict pass, version 0.5.0, README from the record (slice 13 C2) |
| `39ebe104238b82897d1e3f9918b8a921b6e444a2` | `ffd3bcf1c1acebee1528640e987fa033f0ea1ee4` |  | main | spec(16-ci-green): compile slice 16, test-only CI fix (TJ option A) |
| `3a2d8cefb0ca3b8ccb7e3cd6b173dbadccf1d984` | `dc5b6949faabee74be5a315bf2440c3c2bf784b8` |  | main | feat(12-network-view): network view, static tables and state order |
| `3a6ca1fa6ac48b44acd08ade53ae76e885d5f8a4` | `763a588aca3a3f2357500ca6b10d32202628cba8` | 2026-12-08: d66fced0e774 -> 3a6ca1fa6ac4 | main | audit(08-dedup-pairing): PASS iteration 2, ledger reconciled, slice audited |
| `3a94d01af5fcc8a813fd2cb1921176a6a95c619f` | `693a479d9b29779594c265493f13a928488002ad` |  | main | audit(16-ci-green): PASS iteration 1, ledger reconciled, slice audited |
| `3af1e954da3315db3dbcc3a81ed5a772f8be71a9` | `7d672f22860e7f8c9b29548e24e3c89e1a1e1811` |  | main | Add the v0.7.0 enumeration E2E units and scoring (v0.7.0 slice 11) |
| `3b02e91d1d0d7944266eae2ebf6ae0c2e93ee644` | `5fadf32791606fda871758adcba914e2949a604f` | 2026-12-08: c556fc785e3b -> 3b02e91d1d0d | main | feat(01-identity-gate): add the structure identity rule and wire it at every comparison |
| `3b21b10d0bb306ba1860d8376dec8a3db83773c0` | `b4c60d3c0bbe8056e7a009f7567f484a98110c4c` |  | main | Add the energetic span analyzer and its published examples (0.8.0.3) |
| `3b3f9313c2db7cf50c595f1d5ffd9246b9f4459a` | `8663ed2698f250588faaba689162126fbe0b381d` |  | main | chore(04-bundle-views): record audit PASS, ledger review and lore gate |
| `3b6d17b86c6bd28e4f8a0b86473d3cd801368cc6` | `b87a836c6c1c8294c420f08ab0ae015a6667c984` |  | main | spec(release-0.10.2): compile the NHC case-study mission and three slices |
| `3be9234e06062e2f6f03b3136c030f69c4865868` | `0bc85c5a057ac21cf70486332a7033053f0e9870` | 2026-12-14: 40c12a67b65d -> 3be9234e0606 | main | proof(07-ir-external-si): builder proof; executed |
| `3c402f8ca5dc63971989feecc232b296da8452f7` | `46e60a6fd8ee9c7febad78f228d1098cb5754548` | 2026-12-08: 78700caaa269 -> 3c402f8ca5dc | main | lore: record TJ's ADR-0096 approval (CANON) |
| `3c84c8246086944089840658b600a51d4888e541` | `610e6e0d1cb48086e692523b706820a1c2b1e39f` |  | main | fix(release-0.10.7/06): withdrawn originals refused, old-layout synthetic files, samplers check restored |
| `3c8d3a9d29781efbf1081be1bda8de90c465d014` | `9d2225765d9d843f2f20ff88c93379df88f65ff3` | 2026-12-08: 3a1c69d2a005 -> 3c8d3a9d2978 | main | chore(02-metal-case-contracts): audit PASS, proof and ledger review |
| `3cd081ce615efb4d1583958373c1f0d650db3230` | `c646ac8a7ede1e2139476955095be022189b9ac1` |  | main | fix(release-0.10.7/09): audit iteration 1, the by-hand t5.uma tests take the recorded NO_O13 outcome |
| `3ce96e9d40733a0721e9b85668f748e891d8c765` | `cdd77db6d8b4dab5e525a889057ae891d6d0c490` |  | main | chore(09-e2e-tetrazine): reconcile graph after audit |
| `3cf3860530e85b2317edc59966a7defde5b62f17` | `903b745f4d9b0e98602be46b1bca174cb868b636` | 2026-12-08: 962782d9fbc7 -> 3cf3860530e8 | main | chore(01-node-e): record the build, its proof and the ledger update |
| `3d7b613d6a51bae6548a17684fbe1e395abdbee3` | `8e3901539b4a3cfb2ce6cb771fe49d781df744d5` |  | main | audit(02-dedup-exact-bound): PASS; ledger reconciled |
| `3d7d7df1b0d58a6fcb3a428e019db7787eea102a` | `11d1fd8d2e92cf1d8aaccc74b7e51e8787a1338d` |  | main | Replan 3 (R31): slice 04 frozen-atom composition, union multiset, site order |
| `3da42840ee17d6fc6392bf767d36b2e21a82c63b` | `c4cdfde0972ee8bee9ccc3ac6c4b10de5e281db9` |  | main | audit(04-tier-x-ts-seams): PASS, reconcile ledger, close slice |
| `3da9a1a8a7211d7ebb4f6fb6eac81ac21029b91b` | `e13b594e6ad6e0d3341577d41e9c68e294083e61` |  | main | chore(03-align): reconcile graph after audit |
| `3db44db0779918ca557ca2fbe44c247ff27aef4b` | `a57ce5ea4b7ff61de36e3f30ce20a54fe10a709c` |  | main | chore(11-enumeration-e2e): audit PASS, reconcile ledger, close slice |
| `3db8caccf9cc5dbc999ca24bb3c87910f521e7a3` | `7a7b7546eac9fae7c525964eeb24dfda02054c30` |  | main | replan(release-0.10.7): slice 07 takes one src fix, a deterministic moved_atom in pairing.py |
| `3dfa2d16b92c5f94ea70cd15c8e28ac3080442cc` | `2f1fa87e0e92b88b890fbf2ee0463ddcee98b416` |  | main | proof(release-0.10.7/07): conformers/ tie-site sweep, fix round 2 |
| `3e0cda30d7538535c51dd3257be05a7ebc3ae491` | `ee54def285cf13f42f6a06a286d13e6e193b26d6` |  | main | feat(release-0.10.7/11): documents and the v0.10.7 release record |
| `3e1e1088c940b0488936ad707ccc4445093bd1a4` | `a0f8e6469d282485e1e31cee8f7d7ada5c06b327` |  | main | chore(17-rerun-units): flag blast radius, record executed |
| `3eb5e3e36132f793e988f8cc7d2a4f282fd6f792` | `96728096cc06796c3c466a33e01afc4c673c4e33` |  | main | Add Tier X TS seam tests on CPU GFN2 (slice 04) |
| `3ef00988dbfa6fe7e56f9abf6f7d947d87ea6520` | `0f335714bd57a06e4d4b487d7974b8853621b843` |  | main | test(release-0.10.7/07): unit and integration tests read our structures, not the 23 old files |
| `3f158736a6500869bbddf44a2602413f7797defb` | `f139e9f8ef9d8e194ea52dcf43a24d62be5ec6df` |  | main | feat(topology-audit): add covalent topology audit, digest-neutral plan fields and audit records |
| `3f1f97aaf1d3a54e09f86f32265a3417986758de` | `aabf840a696e4d8bd865e4c9984dc54a294d85be` |  | main | feat(12-network-view): vendor pinned Cytoscape.js 3.35.0; slice blocked |
| `3f421f20c9411beebae585d65542a65229658748` | `d14099cb0bd664833e0d11d01fa12ea4f4b37340` |  | main | chore(09-e2e-unmapped): reconcile graph after audit |
| `3fc90b988e5ee7ea448623161313b58b521a2000` | `946eb5181d653bffa0fadfc5bcbb880015d050b2` |  | main | Merge origin/main into feature/eta-rxncat-v0.8.0 (resume after TJ's hold) |
| `402822ccc51a1e0d73789b407806028652435795` | `6a3b3c0591a244b7b461e0c5825b07ea0cc8ca3f` |  | main | spec(release-0.9.0): fold the lead's D1-D5 rulings into slices 05-06 |
| `40933cfdbca3971ad0503051cedbcfd750ba745d` | `f3290e523eac248841d82fcc482f7cfcf3702382` |  | main | cross_check fragment produced at C1'' d885c5e (slice 11) |
| `40ac927e4a5535de30f4b12f88b286555e3a1f5d` | `66c102eaf771723cfc646a6aca4f163b67eab33a` |  | main | Promote v0.10.5 S_N2 case fixtures (TJ's Phase 3) |
| `41c3c593551d6351ef29f7cd3c55ca009b86cac0` | `3c24d54ebaa511a561ac9948b688129203d7d545` |  | main | chore(release-0.8.0): record TJ's Q-PM4H answer in the mission |
| `41dcf4ad9ec4c547308e1b1c3e02d31ae92eeb62` | `30c97c4cfd4a9eaee4fb1bd8bdad402a42c0a3bd` |  | main | feat(09-hc-window): Cu minimum plan and v0.10.0 acceptance record with the located UMA Cu TS |
| `422ee6b4dbf4ef42b71a70812416f2ce8e0e80ad` | `e6b8208d3673da4da5bf60370c4555c9c4935e6f` |  | main | docs(release-0.7.0): R33 counts 13 promoted fixtures, not 14 |
| `4266891e186cbaa89b53e54188d1b719c096821f` | `9d26f329593c36e4db2079ffa1ab1262c4f6de96` |  | main | chore(07-tier3-inputs): reconcile graph after audit |
| `428f0fb7408d7bc19fbc938c6ec637d39ce667e8` | `f0d1139d328628ae0f431c58e30ce7d771f96635` |  | main | Add the v0.6.0 flexible-ensemble E2E: an alkyl series on TS1a_n (slice 14) |
| `43a1f85ec68089a5666e26b379bf4b2d5230735d` | `df5ca4f352fe335bae680f5ef8f4be036c0a7cb2` |  | main | feat(21-refine-chain): refine from the latest changed geometry |
| `43d4f26a8e88781adc10492eeed368faf5b61e6c` | `567f47de71f5c2470a46e1ab2ccf7872ca705bdf` | 2026-12-08: 16f80c449dea -> 43d4f26a8e88 | main | test(04-ru-e2e-phase3): add the v0.10.3 case candidate outputs |
| `43de81b8ce8842ee8d70d3c05a9491281e8696ae` | `313504c0ee4fdb79c6258f1f30aae24d0f2bc31d` |  | main | Add the v0.7.0 review-bundle harness and record writer (slice 13) |
| `4403afa7d2d8a6b019c707ad7e2d6af2ff286140` | `a2081a2982f5a69d51ab1612a0794e51650c7118` |  | main | Acceptance driver, fragments and record merge for v0.3.0 (slice 09) |
| `442bd21d0948d5bc1d5517f948ef32e280e6ee09` | `c63f6541e1b10d38b6cb39cbc12a3ef147b11342` | 2026-12-08: 9849639f470d -> 442bd21d0948 | main | chore(01-node-e): record the halt on fresh-run pins the SPEC omits |
| `449e1683f8d21b7b5d9d82f8dd8cfd6599de451b` | `ed7300da82e49bad3076c34be0fd1338028ef85c` | 2026-12-08: 6dc1c21f434b -> 449e1683f8d2 | main | audit(10-dedup-frame-evidence): PASS iteration 1, ledger reconciled, slice audited |
| `44d5feaa3c23faf34253a393ab45c01190637003` | `7bca22b79ccab9ca9d46927d3722b579c884b972` |  | main | fix(10-paton-structures-out): README says the old tags still hold the Paton structures |
| `4543f4927cda43a6f77ddacd367fbabbebd97bee` | `fdc3a8f1c662745c9bb96a73afd3eb802036df9a` |  | main | spec(04-searches): one implementation of the result rules |
| `45447bf20af3f44061523635dd45cf47906f023a` | `0ba61de5f3dc3ea786d5ef76e2ae8d156d789b41` |  | main | spec(release-0.10.0): replan slices 03-07 for Q-P4, Q-C8 and the slice 01 audit |
| `45587fd8069d67372e5f5f4f6784170e80fe4c5b` | `99f5a0acb194a58d53f2c84bca12b5d0b87608be` |  | main | docs(06-five-tier-e2e-phase3): regenerate the record with real sources, add the host-check summary |
| `4565e24e4162168d640c3ecfec8a4795b5742bda` | `fd47c5e7dc0655c9c591a6c08b6deee640a8c310` |  | main | chore(02-ts-contracts): reconcile graph after audit |
| `4570da0622d3b94e6d6f2d9bac1ebeb8316a16bf` | `81f82cf3b889c74ff9d2dcf14b04f0cc1e3da2d1` |  | main | Promote v0.10.1 CPA case fixtures (TJ's Phase 3) |
| `45b642128cd0387ab8be478315c4248c9474ec15` | `d50126f38b47f81aa145180d32773fdf14fae5c9` |  | main | proof(release-0.10.7/06): old results, proof and close-out; slice 05's proof corrected in words |
| `45c52d47fd3bc6843f701a78246cc710cff2517b` | `29f3279e59c84b1b50d6c1df0f778cdeb12eb0da` |  | main | Add the rerun v0.7.0 candidates (slice 17) |
| `45c60c2378aa37e46c52576b2c1355fcff63015a` | `fc3e686661e03d52ef579f2f34c3d0da251070a4` |  | main | TS contracts: prfo optimizer name, ts_opt stage kind, ts_models (slice 02) |
| `45dc3965fbea04e0e4853a525e384148baa59133` | `522d008e24e70dc2ec6f8089319a8cb91026846d` |  | main | chore(15-seed-geometry-checks): flag blast radius, record executed |
| `45ddb4140149c880ee37c6fcedffe5e272d4474e` | `bbbd3cebcd0d24ac4dd4ea24dd296d1620411b55` |  | main | audit(release-0.10.7/09): list proof/02-qa.md in the slice PROOF.md artifact index |
| `45ffa045efecf526d3f590152fe216f7811a5b92` | `22ffc4228aaf4d42a92f7d9feaa4e544e2bd9ca5` |  | main | chore(04-multi-site-product): audit PASS, reconcile ledger, close slice |
| `461204fcf074fadab13c4c31deb10d440299233b` | `c069cb501fa78c76a916d115ba5a04b6e4efbf60` |  | main | fix(e2e9): start Tier 4's pruned TS1b_x from the engine-relaxed exo graft |
| `473e4c57772f976d4d0a50df51804c23839247df` | `78c26db99835ab80c05ebbf5960c7c5ec829eeec` |  | main | audit(15-ensemble-single-negative-mode): PASS iteration 1, ledger reconciled, slice audited |
| `4754cddb92a10f561cdd5dfba74d7ccdf567fb37` | `3609eacbbcd52b36af6f41728211ebd1b76bdb61` |  | main | lore: record TJ's ADR-0066/0067 approvals and the v0.9.0 proposals |
| `475894b239001bea8c9b52e49168fae82918ddc6` | `ff80b23423be6fdd855724463974f057816d2ccd` |  | main | chore(10-e2e-inputs): audit PASS, reconcile ledger, close slice |
| `4880eb8d1dd941cbedebf31136d8c0e658c557bc` | `af09661e0eed7d1df14680f30ba4ca5e2c3f0d2b` |  | main | test(e2e): v0.10.0 Tiers 3-4 candidates re-judged for the TS topology rule |
| `4923bf7aa793c5d0d2d14bb02720ed8e633cca9d` | `4fde7d4713f69e79bb53b01bc29b2f83d7979ddf` | 2026-12-08: c0efdb434d35 -> 4923bf7aa793 | main | fix(09-dedup-wiring-regression): inventory re-derives recorded merges, site-2 decision test, species records (fix round 1) |
| `493f40cd01785fb85164e27a6423fb916b825f3c` | `13ca65c04d9130b63d57345117aeb1325d9fc515` |  | main | Replan 7 (R35): seed geometry checks, review dispositions, reruns, re-review |
| `496291e6366f79a42ea00fd02da3bc9232c0ec95` | `6c4b140c0fec1c69ad771a22a16e96d8075db725` |  | main | mission(release-0.10.6): compile slices 03 to 05 under Q-L6; L1_R closed |
| `4971c220566b083490bf623f34999fe186b05c13` | `d8056f6ed639d5de33bfcebed4bebd1e83832e02` | 2026-12-08: 03fd6acfecb4 -> 4971c220566b | main | docs(release-0.10.2): release files, CHANGELOG, Roadmap and export |
| `49a3037d8cf609ff492f93bc57a106cb18828d57` | `12099eab34f0ad550b2e52661d9fb45e77cf01c8` |  | main | spec(release-0.10.0): add slice 13, TJ's rule for the TS topology row (replan 7) |
| `49cb1b373e0ab7559ea6be54faa3c385bd902109` | `b355296e8fae3d981b810c9c3c74acf591959081` |  | main | chore(13-hf13-pre-relax-guard): reconcile graph after audit |
| `49ee1100983ab85106fdffe2d800c508ba3091db` | `3b2a6767187fbe8fae02faadcf6500e842ed7cfb` |  | main | Show a disposition and TS identity on every review row (slice 16) |
| `4a2917beecfff2dd5a23779178cbcd9e15975020` | `f39c5839ae440e49ce87bc4453567ca5afb2b9e7` |  | main | chore(07-tutorial-docs-verdict): record audit FAIL (iteration 1) |
| `4a4294009e2630af8c56fb40f2fc7c62f06880a8` | `d757e76ef371a1a323eeed3644bfc55098273d45` |  | main | feat(12-heavy-crest-t5-cu): CREST rows in the v0.10.0 acceptance record |
| `4bb70fa2e28b48baaf0a7fac18a6415448a83a27` | `1b7ede965ef045e5809c0093194004d5cb3cc59c` | 2026-12-08: 1e8d9ece9b40 -> 4bb70fa2e28b | main | chore: install HACF v0.6.10 |
| `4bd2cf0eb133a3f4e11624863c6f148f1f0c2560` | `47b1eac13c6a8efb79ebfcc4252a30fa74aa83c3` |  | main | Re-derive the v0.7.0 acceptance record from the reruns (slice 18) |
| `4c0818eaab418541cf4ec029508f44299b6026f0` | `7fb0672a5e8178205b63d7fbf87d58eee2bdc88e` | 2026-12-08: 99a26f805909 -> 4c0818eaab41 | main | spec(release-0.10.4): slice 06 re-derives the deferred identity comparisons; ADR-0097 records on the sampled level |
| `4c4dfdfd91cd55884953ebcdc7a0d8ea92894a32` | `c82d02d2c2a8c3dccbfebf422592b4753fc46270` |  | main | chore(03-prfo): reconcile graph after audit |
| `4ce1061490e0fefcd841de7d6eb0dfd4a2fe25bc` | `00454f3724085f30e51f489ba4443bb4b850561a` |  | main | chore(15-dft-ts-refinement-e2e): record execution, proof and ledger flags |
| `4d5804266c7fba0539d35d8a286848fa99bb5d23` | `54eb1a91aaa8bf579a6f2a7e75efdc30a1d4f085` |  | main | Replan 1 (R42-R47): R36 gate to slice 04, policy scanner gaps, ADR-0053, DV-10, README |
| `4da8b0ed581506f45973e3deec21ae387dd2362c` | `dcf10f63590abb1a2da6cdc13337454b005aa387` | 2026-12-08: c9ac49c901a6 -> 4da8b0ed5815 | main | chore(05-verdict): close the slice audit (PASS) and reconcile the ledger |
| `4f0db02802b42a5bf54f7791c1d59e404836178a` | `3e7870db205964d026f58f07c460488f63469f40` |  | main | chore(05-geometric-worker): record executed with evidence |
| `4f24c1c30316351c73105ce5b46fdbf74a3f6cdc` | `5ecdb76af0767e45dc8dec70082e41bf5828ca84` |  | main | Cite every v0.7.1 claim by test and record key (slice 09 fix 1) |
| `4f2c4eb3b7599ae022a38e0a530222f4238c0357` | `b86886a151fb548ef7a6a51becf52ad143bec2fd` |  | main | proof(release-0.10.7/10): the rest of the four papers' structures leave, guards proof, ledger update, executed |
| `4f44319c14c46eb74426a66725a0575d37e1633d` | `87e4893707d9cd7c9a174bd559f4a370a691b32f` | 2026-12-08: 3499742069fc -> 4f44319c14c4 | main | audit(09-dedup-wiring-regression): PASS iteration 2, ledger reconciled, slice audited |
| `4f679ad1c7d4f83aaed8f8fa123761938844d4ed` | `bdcbde6b2be8b08746058dc4325b38ac823910a4` |  | main | Replan 10 (R62): add slice 20, a projection without wall times and a stale worker dir sweep |
| `4fcc4c7cae8dca66f9c6afab9644785ada0a170b` | `6f6f515fbd61388a2df0555c5532f522f005a2db` |  | main | spec(release-0.9.0): compile the v0.9.0 mission and seven slices |
| `510e9d01f0de152be52018bb309be56fb8ec50e6` | `19af1face551eba4b7b5f4a9b13c76c7640bbe86` |  | main | v0.7.0 reference starter, DV register, README wording and graph split (slice 01) |
| `51383217760c502d499cbcb893d7910749cc0375` | `83331bf66cca99f677493a134b5d3f4d81621955` |  | main | chore(03-engine-error): reconcile graph after audit |
| `51bbcc8b51cbdb5f30d15b64d7c4e55cc6d2fcf5` | `7e87eaeef54b608b70913050ccdfc8849f104d22` |  | main | chore(11-acceptance-record): flag blast radius, tick tasks, record executed |
| `51cac1eca591c28de44be550cb12fe9359fe7c87` | `a34dba98af49557fd5b4a266028d4eedf299d2db` |  | main | fix(06-dedup-prefilter): exact small-moment floor, ~1,042 W (fix 2) |
| `529e666c12312fc7a80b0f0fcf76296030463dc2` | `7bc23d03dd0bd1e3e1e143d7f10457a0c1f9083b` |  | main | spec(05-plans-runs-page): a wiring row that newly fails goes to the lead, then the page |
| `529f9a54928767cac8ea6d33a604491c347f484e` | `f6a6f277262c074cc15d12aca1d16b49004f7dfa` |  | main | ledger(02-cpa-external-si): mark the slice's blast radius |
| `530e21c5dc7f1dc231e3c203e1f410cb4497f09f` | `f83d5d7bcc5a889ed35476f01e2898845eda1199` |  | main | chore(07-run-data-contract): flag blast radius, record executed |
| `53b10e755cd8d7546f19ba41e9380781d737d300` | `899ea451ab2ec39cd0147b7ba51ba0b72464fdf6` |  | main | chore(16-review-dispositions): flag blast radius, record executed |
| `53c3de79e58badd0f2bf8ba7f0d28bbed07e22fb` | `e80cde3d1b4ab511625a1d43fdeb42cd1c1fe70d` |  | main | chore(08-scheduler): record partial execute proof and block |
| `53fe15321c082c76f0356e921e6c19b937b34fc6` | `1be301af76978d584585ad25044c4f12dafb67a9` |  | main | Record v0.5.0 Phase 3: TJ promotion ccacac5 and regression bounds (R33) |
| `5487d36d66f71b23752a7981b07557f774c8af55` | `5777822ffa968bdf4b62ab9731ee1e727b52cc97` |  | main | chore(04-tier-x-ts-seams): flag blast radius, record executed |
| `54e7e66603d0cd94c3a4fe5863ef8ff493fcb1b9` | `02af3faf1189fef4dc7a60e894f30ebb77dd3766` |  | main | Check seed geometries for clashes and unintended bonds (slice 15) |
| `54f7ea98aada9b6b5a25d2c3b127b1822b0bfbcb` | `8221dd1a996126d9fd2ac93729f17b4ca6bb1ae7` |  | main | chore(06-ts-ensemble): flag blast radius, tick tasks, record executed |
| `55976a199da41f230bc6502dbb3917bfafabd958` | `d2e0dccbb29be445718e7db912a408f02981c8bd` |  | main | chore(12-network-view): record execution, proof and ledger flags |
| `55bcb4da8f1dd61ab61086347567b714cbed0943` | `b7311ee73e0dedecb029d8d592dd99a83e17646d` | 2026-12-08: fc4a936f5495 -> 55bcb4da8f1d | main | test(02-nhc-e2e-phase3): add the v0.10.2 case candidate outputs |
| `56b6d55f4df4d0c3e221f8939f14e0ddff779103` | `4973b22fbf9ee9761bde0884fc8fee0f0592fe26` | 2026-12-08: 34f9e7a9e1f7 -> 56b6d55f4df4 | main | chore(05-ensemble-plans-records): untrack tests/test_hacf_readme.py staged by mistake |
| `5717c04915b7e3d02d449d632b1a7fe263913ea6` | `56655d3e29630cb53aa8557e7c1dac3b928ce42e` |  | main | Replan v0.5.0 mission: Bofill update guard (slice 14, R29) |
| `571d9119b0d0647662e368883e0ffdfd25f029bd` | `047878923959fef37df8e56974b294525f77eb24` |  | main | fix(review): join conformers to mode rows by frequency key |
| `576052db288c37d18514c7cc9e8510cad938b3dc` | `60a791e32b93788dc6e6efea4709ea9f8bb75464` | 2026-12-08: a714f2e5be17 -> 576052db288c | main | chore(05-ensemble-plans-records): audit PASS, proof and ledger review |
| `57cb4291046dea9d877c7655b4fe9b8e0bce62a8` | `61cc8af5892cc9a3d13ba8ea821d158ea155afb8` | 2026-12-08: 5d14f4b8654f -> 57cb4291046d | main | feat(10-dedup-frame-evidence): frame hard cases, computed ends, D = 0.781 A page |
| `57ee1a66081477b037ff59f3e4a1bee224ee050d` | `e6f680cd535f80a3314842dd7d352c9a3e6dc4f3` |  | main | Split the geomeTRIC cross-check per recipe and case (slice 11 C1') |
| `58775f1ae4711385995b8ae3b0c3795d15b1864a` | `cafe1dcb19fc875a07fef448f87c8e26b95fe65f` |  | main | test(release-0.10.7/05): the CREST mechanism inputs of our own N_Anti_12 TS |
| `58b5886c9b10e389f7088dc704352552561d6a65` | `0cc604d10d3a24c63510cba7337af6699c855521` |  | main | chore(01-starter): reconcile graph after audit |
| `58cda4623c6ebcd222920dd68bd507c61749f75c` | `ed9a7952023ae1616475c3cba9b6c5c7999af454` |  | main | proof(03-sn2-case-run): index proof/02-guard.md in PROOF.md |
| `58e0113a98baae299f78d5d9d3ef01c3069c86ca` | `f1eac70cf3ba66fd9517e7880219916cefe94643` |  | main | chore(11-geometric-crosscheck): reconcile graph after audit |
| `591cfb1efc21d204c6d2fb8a2cea871d908ffbd6` | `ac1e081732f5443da3d29a0200f70482d1e3a4b1` |  | main | audit(13-nhc-si-outside-repo): PASS iteration 1, ledger reconciled, slice audited |
| `593583ef320fc856c8a184225e7f6b00d9680a41` | `5e9e7d1c4d56d430bc91792055e89b54ab24616a` |  | main | Add run-data JSON v1 and its exporter (v0.7.0 slice 07) |
| `59f26b8efc37bf724267008e4b2af3bb95c2d3c9` | `b5ae91f9888892a967a8fd817f14268a0293fed5` |  | main | fix(02-cpa-external-si): refuse the old CPA graph under any name |
| `5a1f4a05f70f1a2810130c512601a609d413192d` | `4c3a09005bcf48f0175ee1632e4ca98e6e1360ab` |  | main | release(07-verdict): v0.10.4 verdict, version, CHANGELOG, roadmap, tutorials |
| `5ad0646cd24b98fc77fe4d8afc2469705f5bfd91` | `37adf5b3fd7091d90cc75e5ebadbd9e0ce9c9ec8` |  | main | chore(21-refine-chain): record execution, proof and ledger flags |
| `5ae6998a07ec10b53315e9db205820e9d55ae851` | `b24d7053c222f1f59370e134850850546fde6ad7` |  | main | audit(release-0.10.7/09): PASS iteration 2 at ea1810a, Cheong e2e audited, ledger reconciled for 09 |
| `5af5105c2406f79c7075beda067a14f195abb675` | `5193b896a653aabf53d6f6a2112b349dcaa229a8` |  | main | chore(18-rereview-bundle): flag blast radius, record executed |
| `5b2764e09a4f2aaa3d850146571255e7a1395533` | `31df12e73ffa49c7dcc2de4921fa00ed0faaa7fd` |  | main | Replan 5 (R57): stall-aware readers in slices 11, 13, 14 and 16 |
| `5b6bf1a770469f84fa3f64817592f557e41ba71e` | `59c9231c29a91103b36cf1df2f152849221e5823` |  | main | Add the v0.7.0 review bundle of the real runs (slice 13) |
| `5c43045fdce3b46d0c55f292916b940d16b5a5ed` | `cb10438fec26bc3a5c56f7183539b5ed8a2215aa` |  | main | docs(09-verdict): add fix round 2 evidence, record executed |
| `5c86f920e95276a009acb6d4b08a085fc5419277` | `ba8cf275b8a17502da51810058a9f7c27d6450c9` | 2026-12-08: 048cffbf2c7f -> 5c86f920e952 | main | Promote v0.10.2 NHC case fixtures (TJ's Phase 3) |
| `5d3070d37a822da905c13684f41589c2a59afdc7` | `5c85d2e0b24dd7a52e2cafc6980085e43f7b3a47` | 2026-12-08: 8fc2e07bb5e7 -> 5d3070d37a82 | main | feat(12-refined-crest-export): a refined CREST ensemble exports without its block |
| `5d50a66d6133bfe68dce7314934d20b8b15cdf2f` | `9a1476dc636533952562adfa67605a96dc0642db` |  | main | chore(11-fork-proof-pins): record slice built, ledger flags and note |
| `5dd8b205433083bbc83d741cf6f6eab79a7060bb` | `061ae91eb86bad1dd8de1912ca4aa4c7fc8a2043` |  | main | feat(release-0.10.7/08): Liu 2013 e2e plans, fixtures and tests run on our own structures |
| `5e09deb2e0935090ed581e89c39e92e3868e3f51` | `de91e8526c8a0b6ffae177b458dafc61a37091ee` |  | main | chore(06-known-issues-tooling): flag blast radius, record executed |
| `5e7cc797d173142da84694bd58a856d0db26acfa` | `d1c5f2765991858f87c52e130ea85bab3efa39bd` |  | main | chore(08-bundle-writer): flag blast radius, record executed |
| `5f190871c2d3773be6729cc368466cf97c7a350a` | `83005ea17b850cb7fbd009cb2c07af4b124d05dd` |  | main | audit(release-0.10.7/03): PASS, ledger reconciled, slice audited |
| `5f2f6ed1bb62ee2d9ab415bf64aa4824c40a90fe` | `e65e32978ddd112d3c7c4d04691081795387af92` |  | main | Add the v0.6.0 Tier 4 mapped candidates for TJ's Phase 3 review (slice 10) |
| `5fa3836ab2b9b972b6212d68c264fdbd9016d82c` | `a77969adc03cf40a3d01e7dd25117888ce5738ad` |  | main | chore(02-core-contracts): flag blast radius, tick tasks, record executed |
| `5febd729bb751e9950cceaeca0b4f78954184354` | `b3d780b7e812e42eeb763a450607762438df85e7` |  | main | Clean-room Cartesian P-RFO TS search, PRFOOptimizer (slice 03) |
| `601bffcca9d1af5ae5771cef71dbf22b671df3d0` | `eddfdb63c36d3363cd3debbc68961add45bff0b8` |  | main | chore(12-terminal-face-forming-bonds): audit pass, ledger reconciled, slice closed |
| `612ae146b46715e19d5c6c3c3b7a2c9ffc8d04db` | `2dfac13762feb9ae308b84582fb58befe2755ba8` |  | main | test(e2e): add the v0.9.0 review builder and acceptance record generator |
| `61b4a7e9b5b8d4d90182c358e108552442760f62` | `d8fe50957147dc535c39ea7af10d79d6a465c32d` |  | main | audit(07-verdict): PASS iteration 1, ledger reconciled, slice audited |
| `639798a9e340b5f27ce397832215e35fa6c8fc85` | `a8751fd6001ea4d53e1705cc6c29acf4a2abbdca` |  | main | Check L1_R in the shipped Ir plan at 0.40 |
| `63fa00110fad73b0da7f7e17f235bec46ef3e3c0` | `b6f760b79f6935cf60d2aa04f311bfef87a45c6e` |  | main | Record the v0.10.6 Ir and S_N2 acceptance results |
| `642b4e462848d048bb47bda07cf913c9c25630a7` | `668e06748dbca7482bbfc68a6d8733d07aa2a761` |  | main | WIP progress(release-0.10.7/14): slice held for a host reboot after v080_dft runs r1 and r2 |
| `646ae6e5defd5c216c8cd9158aa0f23fce2f504a` | `9bb1bc34270eb8ebf3d59fa1813adb2dd52a0206` |  | main | chore(09-refinement-levels): flag the ledger and record fix-round proof |
| `65117b8a69c832dca8d73a66497da2a5f55ed180` | `e96db0962d82be553f1200044351adfecc0360b4` |  | main | docs(release-0.10.7/04): the records of our own searches |
| `65477efa92dc79fb37d3a729bed28ec4f7a6f0c4` | `c8b8c93b30deddd663687d4eeb05f5ab75dc787a` |  | main | Add the multi-site product to the enumerator (v0.7.0 slice 04) |
| `657eda95c771fb9aaad0ce9e95fc69d4aa4a7bb5` | `aca1df3dfc1802e2458d6f3c00b260e31003082a` |  | main | fix(release-0.10.7/08): audit iteration 1, proof section 6 points v080_dft at slice 14's runs |
| `65e58ea6fba6adba0e56c7ea0dacb4b3793f5a13` | `933c3449cdd0897601a0d52f18ab06cc4dc1757a` |  | main | test(15-dft-ts-refinement-e2e): run the TS1a_n DFT refinement E2E |
| `662d3b112d143d71f40009771391b53469116739` | `54dfcdb7b86cb85c695db675743d52bddb95b823` |  | main | replan(03-sn2-case-run): GFN2 ts face_undetermined at the cutoff is a recorded finding |
| `6688523623b85745a7897ad6925cfd2cc04c1ebf` | `4f61855edbaaebdcdb3cc09b46786f53a5f14364` |  | main | feat(11-crest-wiring): wire sampler crest into the TS ensemble |
| `66a81825d62601ff217abbe8c89d8ce06e7c8501` | `f7e21d1a504659419340c5985a25a80c578c0407` |  | main | chore(08-scheduler): record resume proof and second block |
| `66cb995ee871ec64b3e377621413695f14b5acb5` | `7d8178ccf48e763300ac51cd5f7e1ca804b86d9d` | 2026-12-08: 046bebed7a71 -> 66cb995ee871 | main | spec(release-0.10.4): ADR-0098 preprint DOI fixed; Q-D6 measurements recorded |
| `673a521b0150d78c10fbeb365788328edb766612` | `23646c331dce9701a9b432a7358a1af75e41c54d` |  | main | chore(12-t1-order-free): reconcile graph after audit |
| `6746876709b8c9199abb70bc1a85333166df9fa8` | `97176407b4ea9be145158e0773828e5bc2de69e5` |  | main | docs(01-starter-graph-references): cite density fitting, RDKit radii and SCF stability |
| `6760cc66c425e652bc309efb9a69f68cfac3fd99` | `1e825c8557481a287c93888a1ab9b0bccae5dc06` |  | main | Test that an old cached graft timeout row still stops the node |
| `676949f3f381df31a1b8a16b4e2914dc5fea6dda` | `3a58cbd259f22bee36deb925cfbab71767d3df9f` |  | main | feat(release-0.10.7/10): the rest of the four papers' structures leave the tree |
| `67a69bb13d3b04f77f3b0453bb9453396b766cf0` | `c9fe1570c9054f904381747bc5a7d3c23e72b1b7` |  | main | test(15-dft-ts-refinement-e2e): add the TS1a_n DFT candidates |
| `67d7273a57b0c95950079da3a4055046b1d6c5ba` | `6207bd70a081b1cd3a6be8af61e1cffc444b207c` | 2026-12-08: 45ba0b210a98 -> 67d7273a57b0 | main | test(02-nhc-e2e-phase3): add the v0.10.2 case acceptance record |
| `6817e8248050ba0706905af971a764c01e11e9ad` | `87be9cd49103f69350094d78e3e5e6c3468d9412` |  | main | chore(12-terminal-face-forming-bonds): tick plan task 6, work done and audit confirmed |
| `68302301a68c1eb68cb34fff4e3e7e90dca4f5e3` | `02ac526f55fa2a744427648cd3e8910ba0ba69c8` |  | main | Promote v0.10.4 ensemble fixtures (TJ's Phase 3) |
| `68a22c4735ddb114736dcb759d3621ed0b1e8682` | `60ca122d91b33fad68fdab8dd4c225a2c108a046` |  | main | lore(ADR-0099): approve external-SI reading for non-redistributable cases |
| `68d20ea28dfa7c5a6fb4ec19f8d27392a450981a` | `584b1bab0a23ffb35ac77c6890e17d1a606e8a29` |  | main | chore(10-crest-provisioning-options-cache): execute records, proof and ledger flags |
| `68ef9ef28bc2e28fd3821e3e47f51454beaf247a` | `74ed319ba43b8548dff5fb14d42e0f69a1c8eabd` |  | main | proof(05-verdict): addendum for the CHANGELOG sentence |
| `68fd553b34fe954f793b303b779811dd965eef58` | `41f3a4b6dfc45964cb58160a5bb379efffdd24c1` |  | main | chore(17-verdict): record audit PASS, ledger review and lore gate |
| `690243102ae0ca9c1459b5b5d5e8716c3ed82793` | `149c8f2e0c67509ba128dd180171e52d82c76bdd` |  | main | proof(06-dedup-prefilter): builder proof; ledger flagged; executed |
| `698117673e4493af656713762c889b114c4930b2` | `b0c2fdd6648740a8a67c2d91be460fb0ffaee456` |  | main | chore(05-ts-seed-fallback): audit PASS, reconcile ledger, close slice |
| `69848b72cf523bc62b9164ed36f391a8fd798bde` | `5138c72392be83f38fc936d8c1efaea6d7b788ce` | 2026-12-14: 9c651288a109 -> 69848b72cf52 | main | audit(03-ir-case-data-tutorial): PASS after fix round 1; ledger reconciled |
| `69ab910c07cb2a3f53e3c10c5fcd07fdc013cab3` | `c053357773575a3f3af70a03f22b8748062ed742` |  | main | audit(07-known-issues-runtime): PASS, reconcile ledger, close slice |
| `69f13ab75d8efa9e62d864a194f4fdb4a95e6fab` | `c54c38a683bcfa48b2814721ef18fe851e9f7134` |  | main | test(10-resume-incremental): prove resume at every kill and reuse |
| `6a817a89ef498a4e05bd7406e9b610f4bcd8daa2` | `11ce2c72f40f3bfdab757f34947d8884bce6601f` |  | main | docs: record the rewrite of the unpushed v0.10.6 history |
| `6aa6f7e3605e64a0371590d3fc6756f8679aed18` | `95da8d6f15b87294d954002792ac1a2d24c88de3` |  | main | docs(09-verdict): add builder evidence |
| `6ae9bc9bbc9d3c1344377c6d0f273d3d120dca6a` | `3568a6061b9028db90d67e679ca28dcc5f255236` | 2026-12-08: cbd067127cff -> 6ae9bc9bbc9d | main | docs(v0.10.2): close the discrepancy rows the verdict audit satisfied |
| `6af83229459f6f558e5fa2644f635d40b9f0b9b0` | `d4a93b5e20319162ef2fbe7847ba70376b90da9d` |  | main | test(conformers): guard the seed-graph face in refine and the sampler's entry from the ensemble |
| `6b97e0112aea66c698ffe3c256f0458edc4c5c9a` | `a034b5f539fa660210655e664afa279c527282ac` |  | main | chore(07-selectivity-runner): QA proof and audited status |
| `6b9c6ec24e1e74e1e5bcd7973d1eeb824e55a157` | `4d3e6acf8dce7b1261f24c4b3afcafd295e3d73f` |  | main | chore(02-tier5-data-cycle): record execution, proof and ledger flags |
| `6bb6f961f99175fd5f7e420a01ccfebc24815ca8` | `ef16434cb3dd83f4a0b96179f73e8b8a40ce3231` |  | main | chore(08-pair-forming-window): record audit PASS, ledger review and lore gate |
| `6d252c07a54097860d3a5c69fa8dd3b68a1981a3` | `2da802d1b0aa68114bec59c7db25ab073b32f245` |  | main | chore(13-hf13-pre-relax-guard): flag blast radius, tick tasks, record executed |
| `6d51b37192b0b5dd7c27f44a332da6cd300d52e2` | `e5c28943b00c964a8d55d165cddf765a3e6085c9` |  | main | fix(03-sn2-case-run): dump_stability COUNTS for the v0.10.5 promotion |
| `6d6c452369bb57cd537566bfac1e75e46227a172` | `8711fd3edb6ea3ba007685eba595aedd44dd203f` |  | main | Add the run-plan binder and loader (slice 07, tasks 1-3) |
| `6d78f69b8bc5b2e714f64b144fd053da74561c4c` | `6fe11d16e20ac0287092690290fc4042f3c00a03` |  | main | feat(04-mirror-on-pairing): mirror check on the pairing; PairingError caught |
| `6daa0793394c2d1ab7bdbbc4a7dd38818eae00a8` | `cc7dab7dc38e20fd7456ba6a0210e659c0de4730` |  | main | chore(09-refinement-levels): record fix round 2 proof |
| `6dc37a2a2280569a067edb2d4ad69c71efb3aeeb` | `0419d46c6fc8a8081ff0a0a14e8173c4ce8d5ee8` | 2026-12-08: 434bc9e98792 -> 6dc37a2a2280 | main | audit(09-dedup-wiring-regression): FAIL iteration 1, record audit_failed |
| `6e0a453574a80e3243b901e2ef93219586743a30` | `31b86c4d24ded46c60685d8992e74fe16671d587` |  | main | feat(20-projection-worker-dirs): projection, dir sweep, CLI codes |
| `6e111ce6dec7e60d402abd0167720fca3aebb48f` | `bdf20f9bb31e56170d4c0597743e9224bef67742` |  | main | feat(13-nhc-si-outside-repo): NHC reads its SI from outside the repo; CREST launches without preexec_fn |
| `6ea68e4cde23136419aa6b884a12ba1a49656778` | `dbb214185957ec6625e0287cac7f970e7aae2e63` |  | main | Replan 11 (R63): exporter runs per node and level, with unique species ids |
| `6f24610a88dedc95919b9ec7dfe029fd4d294fdb` | `5e84d1357e92f907827a2273c57457690d148a07` |  | main | test(16-review-bundle-phase3): add the v0.8.0 bundle harness, record and Phase 3 body |
| `6f43afccd1a11f5f6ac70b62bf8a10928424efcf` | `69c2cd809abf932d5c57ec05e406b3fa49ad551e` | 2026-12-08: 0069d69d20a8 -> 6f43afccd1a1 | main | test(01-identity-gate): pin the SI reference, last_frame_identity, metal-contact starts and the seed-graph face |
| `6fa31c4ff1c7547dd4c3d8d243f92e344d988dc1` | `4348b6afe41a67e7439cd31e905fe5a136ce9502` |  | main | fix(release-0.10.7/13): audit iteration 1, test copies onto pick, lowest_is_seed_bool tests, proof |
| `6fce509969369a1bf008868ab299f870539608e2` | `2011af05a03a0f324519203a3d89d5ce614081e5` |  | main | Promote v0.6.0 Tier 4 fixtures (TJ's Phase 3 review) |
| `703b2dd0924474fd3ac95a001e746b1e5d267c1d` | `dfbdd47d2c813f6e2355ffc997e019ad44f9c7ef` |  | main | Promote v0.10.0 E2E fixtures (TJ's Phase 3) |
| `7109551342c4aa6b279b57876de28c84fdfe768d` | `fa58792552fbf8e7c3c671cc90877299d94fd984` |  | main | audit(06-dedup-prefilter): PASS; ledger reconciled; slice audited |
| `7177259f7fe3feab061d660a78592f98c7814f43` | `6d65631b959267bc1597032f6224b0663fe09136` |  | main | Replan v0.3.0 mission: slice 10 records the real test outcome |
| `717a9ceb9d033352f8a2c95f0f424bb912dd8f29` | `d482405bc9230fd0027b52797593af4c3eb7ed17` |  | main | chore(05-ts-sampler): reconcile graph after audit |
| `71ae3733122a42ac8dc44702a730e891f03c450c` | `6981c7491532059300290e22ac8258caeae3ebcc` |  | main | Add the review view components and the M12 smoke (v0.7.0 slice 09) |
| `72e435cc735dd6b3a1cbb4915c77f22678481c1c` | `136385e6a567369f3c7697fdad1f7774f6255c84` | 2026-12-08: 9ee8dafbd7df -> 72e435cc735d | main | chore(05-ensemble-plans-records): ledger marks and executed progress |
| `745466293fed97104e17bf41b45df35d35b29728` | `e4180fbd1b69bcb9ec472e19f0c5ca2c0e9b645c` |  | main | test(release-0.10.7/04): TS3a candidate structure |
| `7456add0813888437cc9c2249987a7d397938d97` | `0976e124f027b4c4ca09dbea04a4e5a9352402b4` |  | main | lore: TJ approves ADR-0077, 0078, 0083, 0086, 0089, 0090, 0093 and 0107 to 0109 |
| `745c90596fab8254ff3c0539cef34fefbada7ffb` | `e5c8d6efc5390955dafcbfeb81582c73c3ad0c24` |  | main | test(14-tier4): v0.8.0 Tier 4, kill-resume and HF-13 E2E harness |
| `74cafbf79bc2fc4938a8970704dbd0af36b9adf9` | `83763853f9e243da8b52d836eef3a8ca3e4e7008` | 2026-12-08: e301f7d83040 -> 74cafbf79bc2 | main | chore(01-nhc-case-data-tutorial): close the audit with the QA proof and the ledger review |
| `74e9d51c16149324ac6aae713e08d1fdd0745f5c` | `5cd8e08ff9bb97c924ce49de81d469da504d9a99` |  | main | chore(14-bofill-guard): reconcile graph after audit |
| `74fcac774e082b074c763bb1d0ce25e0ba8ce908` | `ed4188ad63d7e0c7387e740ed0ce80c1d04a2577` |  | main | chore(04-hessian-route-cartesian): record executed with evidence |
| `74fccb77967dc4c043580c374a6353f8d5451a6c` | `be11536e1e1dda71f79394d467d745d94c53ca75` |  | main | chore(01-starter): flag blast radius, tick tasks, record executed |
| `760d1e8af5fd1addfa9aadfe999acc841fbbd394` | `d10a0b3820cea83802f0a55753bbf8cde01a4ca0` |  | main | spec(release-0.10.7): mission compiled with slices 01 and 02; 03 to 12 held |
| `7670ce59a0262e4044bcbf771d20373b77e36b18` | `52f1aa4be53d29578fe0e9d09f1418222966f21f` | 2026-12-08: cc38982d4101 -> 7670ce59a026 | main | data(02-nhc-e2e-phase3): record the confirmation of the NHC values |
| `7670fdd35baf9ab2d98cb59807fd803d9c5fb7f9` | `17930c6869b819fd641924971bef4dbc8d87ce44` |  | main | chore(02-run-plan-contracts): record executed (fix round 1) |
| `768bc68accf90ef30855f5e0976f49f887af2d5f` | `d36516518bc2b18598a6d5587cc5f1b5e2fbb2ba` | 2026-12-08: 52eafdb22f46 -> 768bc68accf9 | main | spec(release-0.10.3): compile the Ru case-study mission and five slices |
| `76e3d24fdbece4141233c687d1ad96bdaeb2fe8a` | `06a2171c2c5ec6e530be62806ebeffe9eef848ff` |  | main | proof(05-pairing-hard-cases-cx3-import-ban): replay 0 changed; ledger |
| `771b5a051590dfa6eeeda5e1c77a9dd087b4db85` | `aaa9baa11c5cac8b2306a439f2256972f0dfa491` |  | main | audit(09-verdict): FAIL iteration 2, record audit_failed |
| `7772e887a42a7eee709e44d1773490a26eef1bc9` | `7e6da3bb1c55095947b9cf4a8196867584b853bc` |  | main | test(16-review-bundle-phase3): add the v0.8.0 review bundle candidates |
| `77e6d51f45095330d06b034309063037a127a12c` | `c835b5199cd440c381d907571581cd162c27bfd0` |  | main | test(e2e): v0.9.0 five-tier candidate outputs and review bundle |
| `780b3188d531bc8d1e491bac2f6b6e21835d7848` | `b521b79a501fb29916325382426c5b9d45ce575a` |  | main | chore(14-flexible-ensemble-e2e): flag blast radius, tick tasks, record executed |
| `782b32617e7e9fba58d4e37bd1719b094440f6cd` | `83caef45c833be94bb469a7030f98f89af2d0c29` |  | main | chore(04-bundle-views): record execution, proof and ledger flags |
| `788c33d26993d0cb5fc26de63b728f752de73b71` | `8893ed8991c99083eab28c28f013e6983b600f02` |  | main | proof(10-paton-structures-out): builder proof; executed |
| `793647f20dc33b5a6b7818d19b9ac69d363a6838` | `56ded64b565f4a9351d5125ca1da3a57b5b09480` |  | main | spec(release-0.10.0): Cu TS plans sample with transition_metal (replan 4) |
| `79b66a5d393af5187dc0908e96ac0a11ecf23de0` | `dce84bb344f8bcaf474875529063d2dd40098cdf` |  | main | docs(18-rereview-bundle): save M12 evidence and resume notes |
| `79c02becd8b78b469135f4c7611d3645d5490d63` | `5cf87b83d6243d404853ee64d5249156c70da70d` |  | main | Replan 6 (R58): Tier 4 parity gaps in slice 07 (reference, starts, P1b_x) |
| `7a743ef45e523f2113e7752ad10ff76ea18fe122` | `5f58ad112d14103e78cd3b607304cbc85eadd22c` |  | main | chore(09-hc-window): execute records, proof and ledger flags |
| `7ac55981414e2c89ef04f88b534feca00a7530d9` | `d470a2daaf09d29f87c6c17c4b5c74e7abb727bd` |  | main | Promote v0.9.0 E2E fixtures (TJ's Phase 3) |
| `7b15de55dfaa86661d36fce34ab31744c55f37e1` | `a3beb681d0b024a7fca9adbb97786f1aa25b3bd0` |  | main | audit(06-known-issues-tooling): PASS, reconcile ledger, close slice |
| `7b6553799682f0cf6b512385a52cb0986a2602f0` | `57d9f5486a6a771d8b13e2df89596358e8ffe9a6` |  | main | docs(readme): pitch as intro plus one bullet per released version (TJ) |
| `7b8c100bed3143c06b77abc1757cbd3fa6dd9e85` | `660618048ba36a00cec49f3025051f325a04d3de` |  | main | test(release-0.10.6): the Paton 2011 structures leave the current version |
| `7bc2f9561ae69e5d9fcc8a45fc2c165b8c1ae50f` | `5edabd61248bd199331014ca6c51c436f61b6035` | 2026-12-14: 9fc153a4ac2c -> 7bc2f9561ae6 | main | feat(07-ir-external-si): keep the Ir structures out of the repository |
| `7ca591885b4edda6fc39e5c0a5e26b2ad3357221` | `a79c783a9e4200ef44948b50ef6c508741f0ae45` |  | main | Add pathway label, typed pruning rule and selectivity models (slice 02) |
| `7ce93fcc118c172b94457842d7e5171d2bd186f3` | `af7b34ee38c7a304f6358ec0b13a46a9efc2a53a` |  | main | Add the pure selectivity scorer and lazy thermo/orchestrator exports (slice 04) |
| `7d13fb5f8f844f74f49663ede5669b0a2f698f3e` | `b9a8f0b069d9cbcb9617f7e131a2e7333ef327a1` |  | main | Replan 7 (R59): key engines without constructing them (slice 08) |
| `7d309084c7fb7c189912ee8161f160ea3d4fe8a9` | `441ced28c61abb3dc480a0d187a0de8796c6eb5f` |  | main | docs(14-acceptance-verdict): add builder evidence |
| `7d8d02f478ab04f6966939f1f71902b3392d173a` | `957417e9552669872c82ec402948f92e3f547ce0` |  | main | audit(05-pairing-hard-cases-cx3-import-ban): PASS; ledger reconciled; slice audited |
| `7db078f26ecb13e87617190444ad4e16eafcdf19` | `88e4e61010518d81a6fab65a23315964e7319e4e` |  | main | chore(11-acceptance-record): reconcile graph after audit |
| `7dc46156fee0d74fc575984d1f8909416060bebe` | `fcec0efd975c6805f91f46154951a48c8f890bdf` |  | main | spec(release-0.10.6): slice 09, the tests allow 1e-9 A on the graft's alignment RMSD |
| `7e0ad0725ba61936ee8c91798e34c48a341a1d9c` | `9e8742ac34440ee423612d18cd7e9c653cd0f9a3` |  | main | Bound the ensemble pre-relaxation by a wall-time budget (slice 13) |
| `7e3f68f74022e1bc2b562b688e18de3fe7a2b70e` | `b1986be6f4af049d369bf394d770de5eec070bf4` | 2026-12-08: 40d6eab2318d -> 7e3f68f74022 | main | spec(release-0.10.4): slice 08 DOI to /v8; slice 09 MAX_TREE_NODES docstring task |
| `7e90c2a24c2e917b7188dd0318260faf51583ac7` | `6aca52d81d6e8dd5a69735d590a82329ce8cd99e` |  | main | chore(03-frozen-atoms): close the audit with the QA proof |
| `7ee27d29084f691095ef4e72c6b81f782c9cd03e` | `c79376be21f3a18a2da4482073a9aae06e66db9c` |  | main | docs(release-0.10.7/04): the stored O_Anti_10 saddle, judged on the CPU |
| `808522efffd00082a36e2272267805838e4e1e10` | `aa15790d96aa7bf47c46091d03e2d6a0610b0c8c` |  | main | spec(release-0.10.0): compile the openconf mission and its seven slices |
| `808e50c8a7f5dce53a894ee4bfe5d3aca0d4c3c1` | `57d1de9671f1f953a5cc10721bdd57d82fa83066` |  | main | chore(03-engine-error): QA proof and audited status |
| `809be0c5f81d5fc12f98d75636225f6102930ba6` | `dcacacb766b8a988de8dc1dc97b1b0ff00e13bd2` |  | main | chore(01-integration-harness): flag blast radius, record executed |
| `80b512a9714a30793a4275b316088eba614e02e0` | `c7fa611732bbc69ee74e76888a864fa361d0ecb2` | 2026-12-08: 0c246e7a69e6 -> 80b512a9714a | main | feat(04-dedup-fallback-chunked-rmsd): heavy-atom dedup fallback and chunked min_rmsds |
| `80c418af0db6f3b97a33252f182f6c2653eb9647` | `9f1088104fdba2b3660682ef7ed3e894d93ce24a` |  | main | chore(02-core-contracts): record audit_failed (iteration 1) |
| `816c355f33517ec3c544b817fd45b7f72718af7e` | `4032beefa3129ad2b348bd7cf1df0eb4acf2d8d0` |  | main | audit(01-candidates-out): PASS; ledger reconciled |
| `81a0c4e119a17f8a477b2a81c1a0b33f77350164` | `68ad820640502b33bf249be9c11a970b2d4ac528` |  | main | redteam(release-0.10.7/13): near-tie TS pick and ADR-0113, no blocker, F1-F4 Medium, F5-F8 Low |
| `8210071eaf86d76a4fc66bed15ca80f8cd5cfb0b` | `93fd0ec0e8c75323f38bd8666db5bc2b8fed8966` |  | main | chore(13-review-bundle-and-record): audit PASS, reconcile ledger, close slice |
| `822f4066b4dc072afdba399c04225fdbc6c76acd` | `32a8bff1f547dcca85c35ca23ad779c2df548b44` |  | main | proof(02-cpa-external-si): fix round 1 proof; executed |
| `83617c05042c53097056fda4333adf6100eefd68` | `c56de5320e79dcfef5ac6c0620c5da27fbd86f8c` |  | main | docs(07-tutorial-docs-verdict): v0.10.0 tutorial, citations, docs and version |
| `8399642a659d96138a4d17e4e3d7ec10404458c6` | `1e7f6cad4e213324a2da839ff247db81b57faa32` |  | main | chore: install HACF v0.6.15 |
| `83b2168da335aca375e21af227356c9409eeb7d2` | `ebac1d387e311073f9e4c1e19663c92040d3adaf` |  | main | Tier 3 Diels-Alder E2E, TS1a_n and TS1b_n on GFN2 and UMA (slice 08 C1) |
| `83e1fb7288f030cd26c1267e876b6dda5f6e832d` | `d379ce24b01ad29a04959fb08e3e7739d2e66715` |  | main | chore(12-heavy-crest-t5-cu): execute field notes |
| `845b841636f40f9e1daaffa03f4e675453583561` | `118b92560100e81d86c6bcd8fe15e2ab0c711048` |  | main | chore(03-ensemble-sample-keys): flag blast radius, record executed |
| `84b1c2ffccb263eaafaa6c6f9f4c368261bf3633` | `9275d060934e1067ab7fd0094958fdd6363cbc39` |  | main | Replan v0.5.0 mission: GFN2 TS4a report-only, GFN2 identity core gated (R32) |
| `850d499e23b9adb0b89a43f4a13092230833a6c5` | `79e4b6bf06b73ac60cbd3b7e254e9f0d650eaa8f` |  | main | Record TJ's v0.3.0 Phase 3 promotion in the mission |
| `8558bc58720945d1183c7042e7a68b39c7c32876` | `eef21f669dbc495f29daa78528cbcd78bf171ac0` |  | main | Horn quaternion superposition and the mapping node (slice 03) |
| `858412736b7cfa28b9e71faff141e2443a3b9496` | `8e5a66b02bccbb92569fbd4089fe8cd18330b1d3` |  | main | proof(06-dedup-prefilter): fix-2 builder proof; ledger flagged; executed |
| `8707bedf491e4ca92141123b43b6baf693af27db` | `bcfc88e58679cf3911bf5d6a943d368c53e98d9f` |  | main | Add v0.7.1 slices 06-09 and PROPOSED ADR-0054..0065 |
| `87531646167cf9bb8cd1225df06a53a3b5064733` | `98ed22059d6ef90e581cbfbb98e6afaa6e3ff5c0` |  | main | docs(readme): plain Features heading, one subsection per version v0.1.0-v0.7.0 (TJ) |
| `8758926c784ef7c67ac36aa1a04705972dec6863` | `b56fe5a071af6fb9b2fa27b350ed1faf6a4763f2` |  | main | Replan 3 outcome (R55): Keep; B3LYP Cartesian-d max \|dH\| 3.13e-5 |
| `875d564090ac0c40b842a4d334bafe074479c329` | `2220c1858d14b29049e74a214fb83b465ab1d4a8` |  | main | audit(release-0.10.7/07): FAIL iteration 2, proof site list misses the conformers sort |
| `8786e26445d56e880dac9689a38085c859c9f33c` | `74e810d030b49bcd20526c0ca8f809bd877452de` |  | main | fix(07-tutorial-docs-verdict): carry the gates to 0.10.0 |
| `879e37f0f56ab0ad73a5bc924b941fd59b2f55d2` | `03e197a88135194d2748bc037d1cf60accbf3f3b` |  | main | proof(06-dedup-prefilter): fix-1 builder proof; ledger flagged; executed |
| `87edf82b092dd9cef625664a37d57072abddd3ce` | `ccdb04afeeaa1074cc35590e61c5d8b74351fea7` |  | main | audit(release-0.10.7/08): PASS iteration 2 at 657eda9, Liu e2e audited, ledger reconciled for 08, 13 and 14 |
| `887b022c5729b2fb6753543a40de7bd2edc05627` | `0ae872332cd140701fe04e2ac9c8b8a4e7d479d3` |  | main | chore(18-cartesian-d-second-functional): flag the ledger and record execute proof |
| `88863d7b936b3b6541418a4a5bba49052ba697cc` | `b1ead9755089516085dcd5bc6b39afe94940b8e2` |  | main | proof(release-0.10.7/07): ledger and progress for fix round 1 |
| `8929967bbbad40883077a10611012a420b054e5a` | `6028fa9d86b0e440bde254a592042d1ba0cd042d` |  | main | TS validator, sigma from a bond graph, TS thermochemistry (slice 04) |
| `89c7d38de6192ee675cebadb5afe7fa26100e5c4` | `d3ea35c669182c81dc267dc5730fea6c0bed4739` |  | main | Keep the lower-index TS member when G differs by under 1e-5 Eh (slice 13) |
| `89e922caea31fb0ade58e1191f42187690338542` | `a0f5fff651d44680b20d105942d16ec52023c768` |  | main | proof(release-0.10.7/13): correct the src-identity sentence of the fix-round section |
| `8a0e629586cfdcb6a86034bbe2c6b0f6a7a25a56` | `49c8ea376718a59deba56252c8493939defe2ae7` | 2026-12-08: 8ddb82cef2bc -> 8a0e629586cf | main | chore(01-node-e): audit PASS, proof and ledger review |
| `8b0388aef167f25de173ce58e3b56929f5b8e080` | `353d8a0dec47dd9b8559d317818d7b896def2238` |  | main | feat(01-charged-closed-shell): charged closed-shell plans bind; unsafe paths refused at bind |
| `8c5aa8dbd351cc6138cff242a75335f953e77a0b` | `53c916a62adeb1fdf4be7dd7f5168ea6e7080875` |  | main | test(06-case-e2e-phase3): add the v0.10.1 case candidate outputs |
| `8d23d338f5650de09d0d168594718991c3b46c26` | `f6d02e0bb6631fade9005cd279fadbd616e54c22` |  | main | feat(01-face-breaking-partner): a declared breaking partner is not a face reference |
| `8d4c10013bb4162bc2dc0c7574ea7af1c5a8cb08` | `2be409a09ece445cbc0bcb08a8a225c6ffbbc102` |  | main | chore(13-acceptance-verdict): tick tasks, record executing, mark blast radius |
| `8d7d1776fd4d92e14a594a0405b7cf3a725cae47` | `163e1acadc3abb94b181ce2e1d36bf627acb3318` | 2026-12-08: 55cb08afcad5 -> 8d7d1776fd4d | main | release(05-verdict): v0.10.3 release files, roadmap, design export |
| `8d921ada3858e593c201704c7cae02e9af544ead` | `4b57a8a2d3ade6a95e5e2cbd9c74544b9f3b4f89` |  | main | docs(05-tier-x-selectivity-review): add builder evidence |
| `8db40007cc4e2cb61c6867b18ad230a377749787` | `3c4e67ae8cd8797d89d64b82ca236b4fece69fde` |  | main | chore(08-dead-code-and-doc-refs): flag blast radius, record executed |
| `8db667d324d6bbad4e1e9f1b5cde9b6801d22b53` | `2993637a8eb5639875da943bbd0ef2eb82ff5fd0` |  | main | chore(09-e2e-unmapped): flag blast radius, tick tasks, record executed |
| `8dc2f4c1d0b63bcaf1877f5e30582fa822816d65` | `f22050572221b92bde06f9cd1b967b73790dff9b` |  | main | spec(release-0.10.0): add slice 08, H-relabel identity, for Q-C10 B |
| `8e2aa4c20ca135dd2f88c3002a5c9f33ddf322fd` | `a060f6b5216f77ba491cd0b9e933c454d8601554` |  | main | feat(09-hc-window): forming H-C window 1.2-1.9 A and gate diagnosis step |
| `8e2e82c144624f10005910f3f084e9e54a6d8f30` | `d37ad103ef32ea9efc4e4cc87a31d23905a4ba9f` | 2026-12-08: 7d89485cadb9 -> 8e2e82c14462 | main | spec(release-0.10.4): test-only oracle comparison for the dedup redesign (slices 08, 06) |
| `8e764790823ece65bf080fd2c9714ae40960d9dd` | `469b2b4918a5e0f8caf2745cba6e2f1c3667f110` |  | main | Add RunPlan and scheduler contracts to core |
| `8eb39c684bb4bad4b23b188ca67f665a6856dab7` | `2fb233e05d0e46c12a8d93dd76711688f95f0969` |  | main | feat(06-heavy-t1-t4): v0.10.0 acceptance rows for Tiers 1-4, tier deltas and the s-cis row |
| `8f0824656f7a828231814230cf9c064d19183521` | `fe1c12753a6941670b9ec3d5aa3e4a3118aae038` |  | main | Replan 12 (R64): refinements chain from the latest changed geometry (TJ A) |
| `8fb5f8a0c9cc9f9c8ce9c2a6dc0621e83639188d` | `a4b9acb6cf07d548b29c7b19e400110eeedcac52` |  | main | chore(13-ts-topology-seed-only): close the audit with the QA proof and the ledger review |
| `8ff112570be300f57b77944b5bc57999775afbea` | `e09747110b3fb5a48602aacf00e9232e7b78b563` |  | main | chore(10-crest-provisioning-options-cache): close the audit with the QA proof |
| `90060a8ad8464de6bb413611bba793f083df46a1` | `b441db89c235532a69c2c28919751c71efc4fee4` |  | main | v0.3.0 acceptance record and README claims derived from it (slice 09) |
| `901d89b37cca81fa6705a170a6c1323c784222d4` | `1c6505412d61a62dc919a7f9f5d0be3e1bacaf2e` |  | main | Remove the unopened candidate files and the proof screenshots |
| `90a288d547d555bfc15ff237655a77ad62bcbef6` | `c84a58e84cbac951d87c9ed4e1bd6cb4ee6fca19` |  | main | docs(release-0.10.7/04): TS3a found on the first try |
| `9142cd3caba384728bc2c9e26528c404d1a7965e` | `ae19ee8f59e21770690d74424d3cd05e4741b838` |  | main | chore(11-rundata-network-cli): flag the ledger and record execute proof |
| `919f65e0ed79ef72a2054070cf72453c80f64714` | `bc43c9b83c01f05999185e99c9d91298b844b5e5` |  | main | replan(release-0.10.7): slice 06 drops the 11 relabelling examples and corrects slice 05's proof |
| `91aaac748ac0d157a37b877b911c3773169548a9` | `c6f42abd953f5697c50bb4aa6c059723744a2d86` |  | main | Key engines without constructing them (R59) |
| `91b70c3079c878fbb4a47814b42fd412a031029a` | `35e712b75f3c232e2a805cc08b654a6864752d81` |  | main | chore(06-ts-ensemble): QA proof and audited status |
| `91fdb2351d76b12bbca3eea913816891d0a52736` | `55314d0d90047a15a339f44b8f630a57a628d1b5` |  | main | Add the v0.6.0 flexible-ensemble candidates for TJ's Phase 3 review (slice 14) |
| `92206aec929c111783b5b538e412f7ecbcb8b46b` | `7e38318eb00442847f23e2d4993c58956262a476` |  | main | audit(01-face-breaking-partner): PASS; ledger reconciled |
| `92ec3ff08c2b6af97e9b7ca8bc6167a2f77f8dc6` | `07ff1ea73b8811cf24762c62df149c8853a88aea` |  | main | proof(09-graft-rmsd-tolerance): builder proof; executed |
| `93f7b088cb82c385eb1197db8824764ea1637f8b` | `03bd55ece1f950f607e8ff99a81113a86a5cf363` |  | main | perf(06-dedup-prefilter): per-axis squared distances in the pairing |
| `9481f04996aed243affbc91f79c99a670ac619f0` | `437e3b9c46e98bd1b5ec789813b2722835e0d9c7` |  | main | chore(04-scorer): QA proof and audited status |
| `952321f83cbedc9e304e55c09ec654a15983950c` | `a5225bfc1a9fa73304180836a8d816a745fe6ba5` |  | main | replan(03-sn2-case-run): record TJ's Phase 3 promotion; add the count task |
| `953493a9d72dca1bf2d449423b1bbb00d5f50505` | `e64f018705099fd4f7c5c560362308931e4fa931` |  | main | chore(07-run-data-contract): tick the last task box |
| `955fb2ceadce4afe5c4d3c2803540586bddf3229` | `37c3f549229829c70b9588485b45dd92a1de67eb` |  | main | Record TJ's v0.4.0 Phase 3 promotion in the mission (R28) |
| `959ecff5c1fc285fbf1d13f29d5d350751c12712` | `a7d338f0110a1c976e54b9f990fd1a441dacabc5` | 2026-12-08: b74bffbc8142 -> 959ecff5c1fc | main | chore: install HACF v0.6.11 |
| `960d63af25489fefcff32243da252ba41fc50056` | `3be9702cb427a60f5b6db66d5607b5a78f2a3f3e` |  | main | chore(03-single-site-enumerator): audit PASS, reconcile ledger, close slice |
| `9641d31ab7771393e2184d3dd0a0f80c43bc0330` | `e1c52587e36c74e2b41c1033b738e5885d0a75b8` |  | main | replan(release-0.10.7): slice 05 follows slice 04's results and TJ's decisions |
| `9702c28c8a1fb79397964c976f4c43400d6daf40` | `b510b42a2f5da12ea938d6042b6b9649f92206e8` |  | main | chore(15-dft-ts-refinement-e2e): record the audit PASS and reconcile the ledger |
| `971e3c54878e3edf079e0c3dd81e813f8902b915` | `37d6f83568ff4f286a1d0bbcb5e86fffa0117a71` |  | main | audit(09-graft-rmsd-tolerance): PASS; ledger reconciled |
| `972f5049ec577cd2e5db3ffd253011d913553f99` | `4c14bba571672c240c582f08c442aeab294a58b6` |  | main | Run geomeTRIC in a watched child process (0.8.0.5) |
| `977de4c87b0a77d667f874ec613cb07410880b0b` | `faa913c7952ef6d1ff86a795326f65b51d8a24e3` |  | main | docs(changelog): correct the T1 known issue and the Part A item list |
| `9900f941f7b099a2ab9be2f76fe252afcdede4a2` | `f9272c5e08f76b58d59a740ff9b398138c39e74a` |  | main | chore(12-terminal-face-forming-bonds): record fix round 1, slice rebuilt |
| `991d4f8547b2c75cf5f0c79b7d056fc8a518dd2e` | `38905d949bb2251c140328f1ac03f56f72de6d50` | 2026-12-08: 885a5fa889d6 -> 991d4f8547b2 | main | docs(release-0.10.2): add the v0.10.2 verdict |
| `99fb138c462f7ab6753b2b1b78380aee32cfbe14` | `07bc6eca2608f45d77724e18d702c3dda9daf312` |  | main | proof(release-0.10.7/07): proof, ledger, progress and notes for the unit switch |
| `9a92f1c9da3b23bd465ae9c74f31841b7b8e3429` | `c3b5d79f84f567395fc2cb269750b9a9cc388dc0` |  | main | feat(02-signed-bond-motion): G-E signed bond-motion TS check, opt-in |
| `9aebfb21c8ab2c6dce8761c311104929777d6cf1` | `34dc000fb3b161086da07034367ba614d2d83a4c` |  | main | spec(release-0.9.0): list the selectivity species gap in slice 07's known issues |
| `9af416ef916796647265963a675c48bf25437590` | `873af32a8de1e3121497130c2d08a9d4148eeadf` |  | main | Replan 2 (R30): slice 03 GraftRecord charge-sum field, readings, frozen atoms |
| `9b3101ef39567aafcf8d7f35ca2f6753dd119bcd` | `beb01a3104279ac157f35517181f5aedfc3d35c4` |  | main | Replan 6 (R34): slice 13 bundles four stores, gates M10 and fresh output |
| `9bafa8f4e03a11862220a7c61da081e5ec05781b` | `6addb9fef76aaa573d425d51262bad068d22b2f9` |  | main | Tier 3 inputs: transcriptions, provenance, TS fixtures, R9 (slice 07) |
| `9bc070cc9d711eb881d1c40441e13d5fd8e963c6` | `5382c2992be638dba6e2b5e8b5bdd538d2e57d54` |  | main | audit(09-verdict): PASS iteration 3, reconcile ledger, close slice |
| `9c1c95822cabbeb8d3e2cf0b045a6550ea54db7b` | `c46a5408535a8f6affac637ce9375fde9107f9a9` |  | main | v0.4.0: acceptance verdict pass, version 0.4.0, README from the record (slice 08 C2) |
| `9c29724ef335eed581cb3a225cfd6dd65423241a` | `739b8bad3b6df43a654c4911796875b4bc6560c3` |  | main | chore(13-ts-topology-seed-only): execute records, proof and ledger flags |
| `9c41ba1c0438d87352b72c6d61e1f4dc4e69e865` | `1ed43bbc4f25340ac001ada7a25c82e636501462` |  | main | chore(14-flexible-ensemble-e2e): reconcile graph after audit |
| `9c77af7a8fb2cf093358401338ace335ca3343a3` | `0a3738862db3df20953f304dd3695ad67f0cec50` |  | main | chore(01-starter-graph-references): flag blast radius, record executed |
| `9ca53f27fbae8fcf326f1dd873dbe365927c2774` | `a1ad3f7b856afcfbeea3bcd2d7d9f973e2524f84` |  | main | chore(02-tier5-data-cycle): record audit PASS, ledger review and lore gate |
| `9d0d83af8c757a25c44b1c332326c18483176b79` | `2c1bfe3c6139371d510f78238100f1a362e7d92e` |  | main | test(release-0.10.7/04): the other-methyl remedy for dimethyltetrazine |
| `9d14d1d31f692b5fe737bd32d77237191b74f546` | `2fcda866f8fea8a19dead2be5fe711589c1e3d8d` |  | main | test(e2e): v0.10.0 acceptance record for Tier 5, proline_N and the Cu TS |
| `9d324df888ff54785e9ad58f4a8548f3465f5534` | `cfce04bc2417c8f2a9e2ae1381ccac2f4c410bb9` |  | main | proof(release-0.10.7/04): builder evidence to the stop, ledger, notes |
| `9d32e1268e56493991324796aa49c4153edebd43` | `4404f907dfdd8aab8f89a92f658f5327814af6fa` |  | main | feat(02-dedup-exact-bound): an exact RMSD bound replaces the moments pre-filter |
| `9d432ff621df3b8ecb9e9b0f1175c2b58f512942` | `d009043af953a61173296bfffaa179e206b914ea` |  | main | chore(01-starter): tick task 5 |
| `9d49c9ffa86a6b856222d5a4244e2e6dbc49e471` | `490f473b0844dd48e6204b40ce725126b56e07a5` |  | main | chore(05-ts-sampler): QA proof and audited status |
| `9d77a1469b0c8197e46618d58d4a953a28eff46d` | `6ea6f2fd5235658c744fb64514968b7bb61020fb` |  | main | spec(release-0.10.4): slice 15 ensemble re-search follows the single negative mode (TJ C); ADR-0101; slice 06 CPA rerun |
| `9d8ad6ac781b22805ed4ae27b34b23689b29deec` | `b037ae84811de69a6ae233750fbc28c6e3ae8bb6` |  | main | proof(06-l1r-gated): builder proof; executed |
| `9e1dcad6d3dc2f2cdbc4556a8092ee9f06470a3a` | `3abbaee83f95a59ee8037cce37d7577922fafb91` |  | main | feat(09-refinement-levels): single point, re-optimisation and TS refinement |
| `9e32f96576022028619b3c00e1562cd01b331c24` | `f5a9964e4690de88e2a0bbb31c3b97ea8537ee9f` |  | main | recipe(release-0.10.7/03): the start recipe and seeds.py, before any start |
| `9e9d91cf8b774a969fb233d900db2973fe4a32d5` | `acaa71729e99dcca0b0722684f35cdd91c46dc44` | 2026-12-08: b438fcdede35 -> 9e9d91cf8b77 | main | lore: record TJ's ADR-0094 approval (CANON) |
| `9eba113741c2f6e73f844ac96962bdffc65dfd8c` | `8a808dfe97e96b9da8aa187110867e28b8f17a6f` |  | main | proof(release-0.10.7/14): five v080_dft runs, mutations, suites and pin list; executed |
| `9f1388ccb69c1e53e17e3b30358b606add827e96` | `494521415ac2a3d31ee4aa1761d21c43d872a9ca` | 2026-12-08: 0180d799694c -> 9f1388ccb69c | main | chore(03-verdict): record execution, proof, field notes and ledger flags |
| `9f81293e9e1965961187c5ad1faa07da5327c8e1` | `8667b032b76188fafe86775d8e294a9eb11a975c` |  | main | chore(17-verdict): add the generated verdict to the v0.8.0 acceptance record |
| `9fa73a5801be347bc41b5e69135b1f9537184f3d` | `e446e7595a9be29d18285aa7e7871199428d387c` |  | main | chore(13-e2e-plans): record execution, proof and ledger flags |
| `9fdba68c676cddbb8216dce424effafa9407b50c` | `432e200e50d2a4e4857e1ff11fda81a9cd486d9f` |  | main | Promote v0.7.0 E2E fixtures (TJ's Phase 3 review) |
| `a0287b8735316db8e8568ec3882d5ad073350627` | `e564d691301277a72a97a7d0f2b72c5060708299` |  | main | Cache an EngineRuntimeError as failed_reason engine_error (slice 03) |
| `a0632739b5c0dc848176b1d12c3da60aef7d1b54` | `af96abc1f7d07f6b2323c4779859825a9819050a` |  | main | Record the B3LYP Cartesian-d GPU Hessian row (keep) |
| `a095838b1584d95443f04ed809ad1e8a5ab4313e` | `d39fee5fd04dcde1a84b0ac456ddc03358d4db1d` | 2026-12-08: 50af48a3eadd -> a095838b1584 | main | lore: scope ADR-0096 to TS graphs and place the automorphism count in slice 05 |
| `a123c2a18d197ad8ed3710c6511a90b728f881c5` | `a2abdfa7b6ebe93cff3135cb1b0f0cf1ca389f67` |  | main | spec(release-0.9.0): replan Tier 5 for TJ's report-only proline decision |
| `a1e9b02ba9c48b81bca222e1a732186e2ead1261` | `43b31eedb841ea047e84d20bc558a605b1326faa` |  | main | feat(reporting): add summary reports and the eta-rxncat summary command |
| `a2338cb51cee91ffd486269fa89a57cac3f8fa01` | `db0ed114615dc7d245db1284cbfe911316efec5f` |  | main | v0.5.0 pre-promotion acceptance record and README claims (slice 12 C2) |
| `a32fcdd1eb5a3035b52fed9a8886e0ee9d7d310d` | `efd40ff3e73914687ea40976b6065afde2d2e754` |  | main | docs(08-e2e-diels-alder): correct a withdrawn audit note in the QA proof |
| `a38ce5fc504b945ed9504e00dcfdd94331212264` | `6439a78158123e726cda862e4ef070d5271a204e` |  | main | chore(10-t4-relaxed-exo-start): audit pass, ledger reconciled, slice closed |
| `a39b50d90cd07944f6719d266e6dd5e6c83dbec0` | `4b34e23defcab2c6e602f9185179f6a942bbeb60` |  | main | proof(release-0.10.7/04): slice closed after TJ's answers |
| `a46a45c418a3de4d8288eb0781aacd2a50209555` | `187326a35d7e98e4b20c58bb0763ca4fa939728a` |  | main | proof(release-0.10.7/05): the candidate file count is 309 |
| `a471b4e7f7e186ad3bf0ffec73e295872cde520b` | `3fedcaa051707073b3bb424dafce5e2e88c6501b` |  | main | test(e2e9): require the no-extras suite in the v0.9.0 verdict block |
| `a47e3fd68e85d57d07e8c64515b9545506cd33c3` | `8dace6216fe4f6572c6c08274d60f9ceaf869620` | 2026-12-08: 16ca0dc37bad -> a47e3fd68e85 | main | feat(03-ru-case-data-tutorial): add the Ru metathesis case, its PM record and tutorial |
| `a56e1d9fd0f8dae8c4d17f6ef0074b213abb1c33` | `89343da3eb76691d9e2591681ea629d15364c6af` |  | main | Add v0.6.0 mission spec (release-0.6.0, slices 01-12) and PROPOSED ADRs |
| `a594a826b4465ef5bbe5af5d0cb1a2fc412a8709` | `1d84d3552c130bda605c9ac8ae62e4c858508ce3` |  | main | lore(ADR-0105): limit note before approval (CX3 on a chain stays refused) |
| `a5b958ba83ba4c2b7b500efbe49c0c1ef82bb38d` | `35cc03d8d47bc7a494f47497ecc8e52f72a46d51` |  | main | chore(12-acceptance-verdict): reconcile graph after audit |
| `a5c542b2b054753b8adaaa2b101cd8252b878c9a` | `6325b73340d1e58aae0b35969a7d15bac3ac7fac` |  | main | chore(03-energetic-span): record executed with evidence |
| `a60f3855f2c3eec3d0c727709aacf982ecc07994` | `10f840877ce78c4db972d59e813b506249380457` |  | main | chore(05-five-tier-harness): record audit PASS, ledger review and lore gate |
| `a66b605c102a8b914ddf17dab8f1420820869ea0` | `eb7c5c6066641a192a460bff20aea3cd7f1ebcc6` | 2026-12-08: 21edc42e5d13 -> a66b605c102a | main | feat(01-nhc-case-data-tutorial): add the NHC case data, tools and tutorial |
| `a6d239acc1926de7ff7cf27d3a5b21d13ad826de` | `3961a137bad7fb3c033662f45681f5ca9d6a0590` |  | main | spec(release-0.10.0): add slices 10-12, CREST as an opt-in TS sampler, and widen 07 (replan 6) |
| `a6ee71e5aaa147480f0ea12e27ad1c31469162c6` | `4069cf5890732fd9c6b4b6c670c2f6a345d38f7d` |  | main | Correct the v0.4.0 slice seat rules on rig scope audit |
| `a717c15767e0a02632647f62bdeab025e9b82546` | `f9a228a0b3127c5993b67cb601fa45416ff23dca` |  | main | chore(09-ts-no-embedding-outcome): record slice built, ledger flags and note |
| `a7c3a3abe9e114409a535b6e9a9b3680d4c48d3a` | `d612b608a03f4426e0cc8dcf83ad1a17976031b3` | 2026-12-08: 050465186484 -> a7c3a3abe9e1 | main | data(04-ru-e2e-phase3): record the confirmation of the Ru values |
| `a7ce74823dc97a4df87abcfcc951bc6fc7d3d251` | `040c49eb5dba27f8e39d7205811c291bd64825e0` |  | main | chore(01-starter-graph-split): flag blast radius, tick tasks, record executed |
| `a8132943b77a1957e7594de03b03697e3f255309` | `b7277274236a6a56946a4099a1692324270f782a` |  | main | docs(release-0.10.7/04): O_13 is dropped by TJ's decision |
| `a8513add8c1c4ec75de292a0a4c946238e4e9a30` | `3df4a43ddd6822aaaf5302989278ab535d53ea05` | 2026-12-08: 0b472df7a454 -> a8513add8c1c | main | audit(11-dedup-rotor-rule): PASS iteration 1, ledger reconciled, slice audited |
| `a8a74e794f8d47fd70289f2f23d67cb9362c5e75` | `c00aeb7e64e2a6283f07125aadd3fe0ffa6ee0a3` | 2026-12-14: c3e23553aa4c -> a8a74e794f8d | main | audit(07-ir-external-si): PASS; ledger reconciled |
| `a8b8e71aff30ef0c9fb838b50e229fdf50effcd2` | `c588eb808a2ed1ac6201ae35c6c16b75fa47c002` |  | main | docs: restore the README v0.6.0 derived line to the record's wording |
| `a8de6d323b07ee4867f334f89108cac75a6ebe09` | `53c9c3713605af6e895d5e756d0ce7b62e3a3d14` |  | main | test(14-tier4): kill mid geomeTRIC job and name the interrupted task |
| `a9c4bed53c5d723d555058eae1159b14858b780c` | `8956e9237dbc35bbfce0633714fd36eab49690ba` |  | main | chore(01-starter): reconcile graph after audit |
| `a9f91c442ddd4de5ddb48f0366e58a71c4b11852` | `06c7e2239b2d401c5a4e934c1d8839c02cfa5570` |  | main | chore(10-resume-incremental): audit PASS (iteration 1) and reconcile the ledger |
| `aa77a6ba21fde19dc9dfa04fe3283897c512ade9` | `419c721600050bb3d2111a3073f50f43b0130a1c` |  | main | proof(02-dedup-exact-bound): replay report and builder proof; ledger flagged; executed |
| `ab349b3ee6567ff1a2502a1a628c8d97a1edfde3` | `e6bc7e6c10461f02bf51b6f700d64b10f64abe59` |  | main | candidates produced at C1 83b2168 (slice 08) |
| `ab99e8c88074bcdb70e300fb42fc69130daf8aea` | `67e18de32f3baa0e5f73fb03c915b34203a60966` |  | main | chore(11-rundata-network-cli): record second execute block |
| `ac9cfebec49f2165e739bd2bfa788703369d7282` | `894aa7f15a4d7e1e62ada59112ba620903a1ca9d` |  | main | test(release-0.10.6): the tests allow 1e-9 A on the graft's alignment RMSD |
| `aca6b6265730375d62ffdc2a3426291005df36dd` | `e3658c429192a6aad6c69375d99ee5dfe733945b` |  | main | docs(02-run-plan-contracts): add builder evidence |
| `acb7e7cf0db9ff7ce66e0aee0b739693e4e55200` | `933bd3274602ca87a172a34b147d9a4b1d70183e` |  | main | Set version 0.7.1 and add the quality record script (slice 09) |
| `ad633106feac53cef66e6efe588e6d7ee4fad5ae` | `1f851aa6fdd0cae1b2b3b8868bece2445105893e` |  | main | v0.3.0: acceptance verdict pass, version 0.3.0, README from the record (slice 10 C2) |
| `ad7b2792af60fc4cf291a52625d5d36e9f08a1f6` | `dcc07a0153db8d24e6cb03f7652b7c27310ce78e` |  | main | candidates produced at C1 0afdd9a (slice 10) |
| `ad9dc38de760fb4378425c219023b20db7037ac2` | `453028dadcd5d44cc6bb439528183df5aba6399d` |  | main | docs(01-starter-graph-references): add builder evidence |
| `af02175b766201d401a09d14ee9993a2a83f9dc8` | `e44fd635b7a7a97b265cc27ef94721e9d424e784` |  | main | test(e2e): v0.10.0 Tier 5 and Cu TS candidate outputs |
| `af4f21334cd211860fe0622530004a923dbcdaf9` | `e3683d5f29ccfd2f5bb19a5eb752b8daf35a3af0` | 2026-12-08: ee3ad5ef6022 -> af4f21334cd2 | main | chore(03-identity-e2e): Ru acceptance record, rulings, proof and ledger flag |
| `afd7e0fb05eea59358fec4f4490e03808db81081` | `7c47d17dab7f7c19cb4bf1fb936bb94fa22ae067` |  | main | lore: approve ADR-0112 (structures whose source doesn't allow sharing) |
| `b07b8bf3fc63350d3cb1199f1e4ead6c3d0bfa21` | `4390f475b9c343d65519174daca12aeed0b17f60` |  | main | chore(02-run-plan-contracts): record audit PASS (iteration 2) |
| `b08c1f84b74cc3160db67338e11f8a29e992c075` | `ae242beeba754e1eb1d6d3efcbf326ec07947947` |  | main | docs(01-integration-harness): add builder evidence |
| `b08e08c9c6dc7d3daaff14c948c1a4cc060414ad` | `a17f4dfa15f495e03789cc24b66c96f39d2f7870` |  | main | chore(07-plan-binder): audit PASS, QA proof, ledger review and close-out |
| `b1674e7edb12a95fb40a65f889313934272a7a50` | `3521b925182b0c2de27ef785e489cb31306f3ff1` |  | main | test(06-ensemble-e2e-phase3): ensemble E2E candidates, dedup before/after, Phase 3 body |
| `b1f59459d8ec3fd19bd333afc5dcc13140ff5fac` | `8c2cd67037d91d83949b3728be6f205391c09bca` |  | main | chore(16-review-bundle-phase3): record execution, proof and ledger flags |
| `b2046cae7540aa3f1c3c62880a656490dfecfbe7` | `216a2348d6044739720b99ba5c3054be5b0b8c3d` |  | main | Regression against TJ's promoted fixtures with R33 bounds; verdict merge (slice 13 C1) |
| `b2f8fb0fa262f2751ad3813aca4bedc4f041a6db` | `9546f8923fb8892ce4e868b24372578f23ce2278` |  | main | proof(01-candidates-out): builder proof; executed |
| `b32223af0a1bdecadb7c61f528cf58fbbf9c7449` | `9690ba1ca11bdda9151772cc5842eb91ef86265c` |  | main | fix(e2e9): a row scoped to one engine is not computable on the other |
| `b38ada16efd92e71600e2eae9e2bf7605f1e4f6f` | `73a82346291a6f765a8616cdf9ebbb87c40360d7` |  | main | chore(11-enumeration-e2e): flag blast radius, record executed |
| `b3e2e546ba0c238edf53593fc8b8de79f939ab6f` | `2609c282e56ea2a532c1aed9e7a63ebcacb033fc` | 2026-12-14: bc846be68cde -> b3e2e546ba0c | main | replan(release-0.10.6): Ir structures out (slice 07), C-H window from 1.15 A (slice 08, ADR-0111) |
| `b42f3f8ad51bf47a26dc6069e9399f70df6e4345` | `1d82ae3faae78c69d5aec7eed2ad266711cf3b04` |  | main | chore(02-openconf): close the audit with the QA proof and the ledger review |
| `b4ce82d8ca746f5f9c552dc9a97dff409ad98c74` | `a1581455fb1e1fd65639cc38765fb03e6bbf9a9a` | 2026-12-08: 2a52d3c6d58c -> b4ce82d8ca74 | main | Promote v0.10.3 Ru case fixtures (TJ's Phase 3) |
| `b4e7a906b250a4e2e69af01fc9594068dee0b3c3` | `868eb963b1278ccb5e55ada6914bbed3289b8faa` |  | main | Add stale-reference scan and dead-code helper (slice 08) |
| `b51250bf087132fe0ed0d96934a5762ff4731d58` | `00b2956b417cd91bbf9e709d0cd81e5bb1b60989` |  | main | chore(05-constrained-relax): reconcile graph after audit |
| `b56e3864c0e841f765006c0f1b8281f497f0c47a` | `896e1be76419689663640803dec92d12328548f3` |  | main | feat(conformers): freeze a computed atom set and make openconf the TS default |
| `b58fe4e631580b4ea776630f6770a3c4ef5da90b` | `bc5fb82a2dfb3659b820c922c339c9eff05ea708` | 2026-12-08: 85d17d448ae2 -> b58fe4e63158 | main | spec(release-0.10.2): amend slice 03 with the decisions after replan 1 (R22) |
| `b5a86efe98567f1000853456717b11e8b816d310` | `ce2f6003f1cb2c1285393fadba54b7243f9894db` |  | main | Record v0.6.0 Phase 3: TJ promotion 6fce509 and regression bounds (R31) |
| `b61badab9862686640c78bc64e1b55321c0832d0` | `2742c222da6e7c4d9d15680301f77452d0be06c2` |  | main | audit(02-signed-bond-motion): PASS; ledger reconciled; slice audited |
| `b65e6597e81dad3dbd1f4511dc7f73d9c0f008d7` | `cec413c06663f84ecfdba9e0533fdcff7708a347` |  | main | chore(02-core-contracts): audit PASS, reconcile ledger, close slice |
| `b6667fdb42a7a96343eacba7a24cfb65489b36fe` | `580c01ed7bca52935fe66f239bccbb1ba30bb9e6` |  | main | test(release-0.10.7/04): a try with no verdict is recorded with its reason |
| `b67214b3044b8b4e0b9068b59ddfb9baccbb864f` | `4d535836808f57e32b12cc7b9828739d9b3b6d9f` |  | main | Add the v0.6.0 acceptance verdict against TJ's promoted fixtures (slice 12) |
| `b7cc8e8c6963f508ac06e81c605c664a43f00436` | `fd38011e4818d9e85f9d70c789747ad64381707e` |  | main | chore(10-e2e-cyclobutenone): reconcile graph after audit |
| `b80199854acde4f272e9492606106d96aba8f7cc` | `5f06158cffcc4171df63e805e4128cab5657d3f8` |  | main | audit(release-0.10.7/09): FAIL iteration 1, proof does not name every TS_dma_O test change or map test_acceptance_record_v0100 |
| `b84b0c09fd3bcd8422e1bae0fea798cfda667c3e` | `7c85355f5a8050e70f91ab07f81c78c657d6d74b` |  | main | chore(04-ts-validator): reconcile graph after audit |
| `b862a1546e62cf2ff3e3db04ff845a1e80a18f56` | `b41e1fa303845e3a6308e77e90c881a419d19071` |  | main | Promote v0.10.6 Ir numbers and the S_N2 GFN2 output (TJ's Phase 3) |
| `b872079d35aef37db9d0639b9ae033bed001c5e0` | `868e58fc5ba5e3ddd25eb93186448367f304ead6` |  | main | Fixture M1: data, stated-rule map, tier-D checks, E2E relax (slice 06 C1) |
| `b874417583e0f5f1d05cfb6f8e92afb3c6782be5` | `4c787a5b22b9a3fda69e8d596502b339c66cd3c3` |  | main | chore(06-cure-adoption): audit PASS, QA proof, ledger reconciled |
| `b875e314d1e04ce1dbcf676e2d2572eb36bc2c39` | `bbbd50c8b5e27f5d43d60248d2b392a9d2e8472c` |  | main | chore(03-frozen-atoms): record execution, proof and ledger flags |
| `b89c0adf929df604b8989ea1cfeb646e8a7c9913` | `f4af9e6953172ae054badbf31dd9f56f03b2492d` |  | main | Add the offline review bundle writer and CLI (v0.7.0 slice 08) |
| `b964b1e30e42f58c7387d5d67e58b0e38908490e` | `54a1eeb2f2dca4216978dfe528ec9a34351e2cc8` |  | main | chore(07-plan-binder): record partial execute proof, block and ledger flags |
| `b9d0f3d4a348f0ca5ac8011264f646dc97ec40f6` | `e2becfc15c12396a8018c6d16a479a998b866e0a` |  | main | Fix tooling and test-text known issues (slice 06) |
| `b9dffc7f2ddd6cff96482cdd378dfe1318b637d5` | `1473ef3b695daff4fc7d3c47109ad0de9f30f654` | 2026-12-08: 340559713425 -> b9dffc7f2ddd | main | feat(02-metal-case-contracts): add the metal case contracts and per-TS identity threshold |
| `ba659c61014f0c45bc789c402424a0bd4dcbc5c7` | `3023ef334bd3585e827361358397ce1ae8c0b097` |  | main | docs(07-verdict): list Wang 2020 in README References |
| `baef0b39d0cf2eea7f1857d8d9f73f081c7598ea` | `844fb34e3f52f49f7e3ec3cbad28f4fe276a961f` |  | main | Add v0.4.0 mission spec (release-0.4.0, slices 01-08) and PROPOSED ADRs |
| `bb5ee3bbfc3a0ef4f825d1824e4cd00ed98db3a8` | `2ab6df2b2091acb245d276622794a6903dcc1c3f` |  | main | chore(18-cartesian-d-second-functional): audit PASS, QA proof, ledger review and close-out |
| `bb7b55e95eb8bb7246b86b5b3aba400c3e143a46` | `7bddca58ba0baf0f6209bd51431345776100520e` |  | main | docs(07-tutorial-docs-verdict): cite the CREST papers in the CREST E2E |
| `bbc6368bc6b4c1f13a2389eefede88b1a62e1189` | `011d7c055e35d067f26e93d0cfaee3db1cde0fc8` |  | main | docs(release-0.10.1): add the post-rebase checks and CPA reruns to the verdict |
| `bc243eb0e30bf1b354a51db3b9486b953ab3fcce` | `ee9d41b72ca074d9a98dede20e20de9e1ec865c5` |  | main | chore(05-ts-sampler): flag blast radius, tick tasks, record executed |
| `bc7e8da640344d9c4e59c40464997381eb033993` | `4a3f09bae11175d3cdcab36127add63052843831` |  | main | Fix runtime known issues: store inf, MACE env, ratio inf (slice 07) |
| `bca8ef6e1fe6d84c269fbfce0d0b3137774247d4` | `33edfe501dc00931e5abdd12560c794b18aca4dd` |  | main | Make the geomeTRIC worker the default and retire the deadline |
| `bcb003c99e169f90c99e37b3921ed4490a8626bd` | `f325f26ce6257032858533b7496349e1c47f678b` |  | main | test(release-0.10.7/04): the searches script, its judge and its tests |
| `bcd388b3f3c6030986935980603d581c1f292767` | `74188569ed725e1fada8e15a7042748b9d534826` |  | main | chore(11-crest-wiring): execute records, proof and ledger flags |
| `bcdad1d7b73144d05d41cecaab50010517e8df94` | `a5350944f1e13b2fcea96b7855b7383517d9b2c3` |  | main | Remove the first v0.7.0 review bundle candidate (slice 13 fix) |
| `bcfa810fd71e92e65105478e23ffb40a77c20caf` | `6cc535b42580fd7aab52ae66f3bda9eb3e6e807d` | 2026-12-14: 8c215523159f -> bcfa810fd71e | main | replan(07-ir-external-si): scan the repository, not an unpacked copy of the tree |
| `bd5ffe8cff47211b8de84ae0b10887ad07dd0f23` | `0de563f26ff52eee7c5ab6eeb5b5b2ceb2674d77` |  | main | chore(03-energetic-span): add the missing proof frontmatter |
| `bda293d8e63bbf20b069ec79a834e4400df35dc2` | `9ea32a3360acff59804fad711572f82760738ae4` |  | main | docs(07-verdict): release 0.10.1 files, audit doc fixes and design export |
| `bde25ae0b23a79f005c444a8b20dfa39c3938d5f` | `382e538bfb8c5ab6cd7adda84610fdc05417a7c9` |  | main | chore(16-review-bundle-phase3): record audit FAIL (iteration 1) |
| `be4f3661c245e4ba44ccb37578776ca6ef776fc6` | `5f20dc6fab63e42ea909149c149825a537078fd8` |  | main | chore(09-view-components): audit PASS, reconcile ledger, close slice |
| `bec7fa54c1916f35df7b1789f3273cf30ec1c667` | `37552a37f5c247c1d969ce84e577480a3b372590` |  | main | fix(release-0.10.7/11): the kept r_ fragment rows in the v0.7.0 inputs table carry their sha256 |
| `bedb246fb26b11677a7cd2083cfe5e5b1f2a8e49` | `9fd74e6b23828c54db381abda93e59cca05ef5b5` |  | main | Replan 1 (R29): slice 01 ruff gate path, src-only edge rule, PD section |
| `bf04adfa0c8c625d45dd139959dde1448888e16b` | `7184fbaa11a88aa3d28499f48fa246c12d09d402` |  | main | chore(06-ts-ensemble): reconcile graph after audit |
| `bf287aae0b102dddad2c719bf421b6682697e281` | `bbd3fd0c70fffba64ffc05fa7b1f576fcc65c1e3` |  | main | audit(03-ensemble-sample-keys): PASS, reconcile ledger, close slice |
| `bf6e35974238f1df53e1a03f5feff714b2facd57` | `d22a5b7b6dbb937cf728d72783ae69d6c0b45bfa` |  | main | chore(08-h-relabel): record execution, proof and ledger flags |
| `bf7b9497b6d76caaabd2d6544d2e3f704d117919` | `ed177ca1e6e9ae4f01c3603fc4b995bd8b37f913` |  | main | docs(release-0.7.0): settle the HF-13 stall note, add TJ's re-review words |
| `c00bc0994dcc53ba34e77ee24186e4c18ff00811` | `9362aa4b577fdb174f7c984546b0966bbea343aa` |  | main | chore(04-bundle-views): record fix round 1 execution, proof and ledger flags |
| `c013046bda3e3a1a6fa887483ef12887efaf3d91` | `1e38136010a497deb0445beced795e2f55681bfd` |  | main | Replan v0.3.0 mission: order-free T1 derived values (slice 12) |
| `c099318e584eaa8b42de62ca74f48567f7f54768` | `a3bf9d0e934254de0f702a87c04bf37179382058` |  | main | feat(review): add topology, conformer and mode-table views to the bundle |
| `c0a8de1d23c36d5ec9b4a6648942d08fa6e61f15` | `7554116123442ced751de925d6ae4149cfec3224` |  | main | chore(15-seed-geometry-checks): audit PASS, reconcile ledger, close slice |
| `c0e2243c8ce077d8294ccd761c8881a4dd1789c6` | `0de297a0cf458ec6c9c56ff6e35a6d496d3bc36a` |  | main | test(release-0.10.7/05): render the 17 plans with our structures, the proton check |
| `c0e38d755b6367d4395ec666cac47f2609be906d` | `fd7bfcf937e7678e16a60a13f9f7ee58cc9987c2` | 2026-12-08: c0f26421bc07 -> c0e38d755b63 | main | spec(release-0.10.4): slice 11 for ADR-0098's free-rotor rule (TJ b'); slices 09, 06, 07 |
| `c1c9ccfc75b21deb862e707ce7b7eeccbc3286d5` | `93d199160ee907dad33987d7455d3005d6011eff` |  | main | feat(03-sn2-case-run): charged S_N2 E2E case gated on Parthiban 2001 |
| `c2544a58f70b02d2f18d7d4b3562267af1f8ad3f` | `83beef6c4289df59cf328961ed996f5f394c3dec` |  | main | docs(06-five-tier-e2e-phase3): five-tier E2E record, doc, Phase 3 body and proof |
| `c30047c555219845e01b608886f31cd0af9f89f5` | `1b4ab45fd3a5640acbde3814680913bf5543b324` |  | main | chore(09-ts-no-embedding-outcome): audit pass, ledger reconciled, slice closed |
| `c3506e685e3dadc134b417b6a239682d7aeb0bce` | `99a4f9098d940896bd4fe5d685bf76fb0e6f6a55` |  | main | chore(hacf): upgrade HACF v0.6.1 -> v0.6.2 (5028b9f) |
| `c38ec4cadb200955ca6b8a79c0761a346fc23c24` | `34a32f8c412aeeec219ef83a74f37873e7af1049` |  | main | chore(01-starter-topology-audit): record execution, proof and ledger flags |
| `c3b77887dc2674de9623dc15e453a89d0b46731e` | `3405c726d2713437f21192c44e42528f187a8ed2` |  | main | chore(08-tier4-inputs): flag blast radius, tick tasks, record executed |
| `c3f548ac26b1703b77342cf8371a735ae1d937ad` | `0dd415d017ccedde1d6156db8a8e0973a3d9338e` |  | main | Add the Tier O offline seam tests (slice 02) |
| `c3fd23d59705d2f6af759f0a697a38f43ab110ff` | `1f251ab86b3cc1028ef8758305641d85aa17c8f9` |  | main | replan(release-0.10.6): L1_R starts from a rule-made geometry; slices 06, 04 and 05 recompiled |
| `c49451a4750908993946122bcc6c9ce37238b558` | `d2660465ffa359e455b607e7ac1836a8d49326dc` |  | main | audit(release-0.10.7/13): PASS iteration 2 at 89e922c, near-tie pick audited |
| `c4f67e33cce9129d41bfca7ed57980989024bee5` | `edc8f9d37f5ecf5e6ae58a9a7056019015758118` |  | main | v0.6.0: acceptance verdict pass, version 0.6.0, README from the record (slice 12 C2) |
| `c5207cf95334f034f8a374055d3cb9eec739a695` | `f782ff0a9583d8e84757c1bb1c7d9bb450e50348` |  | main | fix(release-0.10.7/11): the SOURCES.md input tests pin the new rows |
| `c55d17e249dccf45fd632ecaebbf494d047a2a42` | `a8c057d7ea8e52439632c235bccb3ffec7b4e6e8` |  | main | Bofill zero-residual guard and lost-mode recovery test (slice 14) |
| `c5b93722fa1ee27d1bf4497022c920df8f9da0e8` | `5823562ef3ea9ca5b0f685cdce0934808c688ffe` |  | main | chore(10-e2e-inputs): flag blast radius, record executed |
| `c5e62720c1ac62d2f5e251a7c84b12b4ab98d5bf` | `ca20a4d376556115cadd0b3fed5f5158b46485b2` |  | main | chore(10-acceptance-verdict): progress executed and tasks ticked |
| `c6089069b8042b5194f6c01be6a6fa051efef539` | `98a331ba534a92ca21afd3d18a2336d80373d726` |  | main | chore(07-selectivity-runner): reconcile graph after audit |
| `c6bde6f9497d676535176c7beaccb4515060f2a8` | `29dffe32bfd155c5bbadf052ef02a33034cccac1` |  | main | chore(04-scorer): flag blast radius, tick tasks, record executed |
| `c7158253cace19614a2becd47985d55d5259128b` | `04c303360427adc8db413f920c123f0f121a8317` |  | main | chore(05-ts-seed-fallback): flag blast radius, tick tasks, record executed |
| `c731fe6de3b053e395b90017db1eeac005525c56` | `e1855621be038f2215f560a14f2273874be10851` | 2026-12-14: 869a2113e77f -> c731fe6de3b0 | main | feat(03-ir-case-data-tutorial): ship the Ir case offline |
| `c78a2602614f4ad02f5cffe78091366e6785e73a` | `10a291496aa354fa7497409256e132833a678921` |  | main | chore(07-plan-binder): record execute proof, progress and ledger flags |
| `c7bb09789ea4e9c5a3e1f922599bcbcb9e9825d5` | `faa6f936f0acb5e321643bdc34573839f11aa921` |  | main | docs(18-rereview-bundle): add builder evidence |
| `c7ea70490ff24dc24a49b0bf15865fca657758ef` | `4646ff2731f4ae730639f54cdee8e4e1f1ffc71c` |  | main | docs(07-verdict): ADR-0103 and ADR-0106 read CANON inside the touches |
| `c83c94a2a1226d12d6f3c6873c9d7f9a87091258` | `8bc371512c0896be5246f51ae5e2be55079e1175` |  | main | chore(06-ensemble-e2e-phase3): fix round 1, proof addendum and body 6.3 |
| `c846569819d5b2c2226bf9e8ff457998c04af4a9` | `e27b0bc8a3100bf84758aefbc31adf31136cf8fc` |  | main | docs(13-ts-topology-seed-only): v0.10.0 acceptance record regenerated, slice executed |
| `c85fae76b622683a7be803c2dcd60ba201a4ea08` | `0a11dd80f031af3dc62fab119c746ad9abcda780` | 2026-12-08: 9cb76da3a577 -> c85fae76b622 | main | audit(12-refined-crest-export): PASS iteration 1, ledger reconciled, slice audited |
| `c8d24eec767f393c3c3641be643ce206a96d6424` | `09c4079f527fa6a2e33c3a56387db83b89117fe3` |  | main | chore(06-heavy-t1-t4): close the audit with the QA proof |
| `c9c78c8258dfc78d7453c62ee7b6270d7b098f10` | `df165d9d32d9bbb1b69edc17a6c62f7338ee54d8` |  | main | chore(12-fallback-e2e): flag blast radius, record executed |
| `ca40e5173b92089195295c66cbf21378d6bd06d5` | `d892d79bfc57a4c3a0f65a82179ed866ccdffad6` |  | main | chore: install HACF v0.6.16 |
| `ca6e17b7b3be7a2eb7968cb05675b0e19f03a16b` | `c0f5ce03a4c96eba43b9ba07c8e1c09ac7a893f9` |  | main | test(14-tier4): UMA Tier 4 candidates (v0.8.0) |
| `ca983a87bb1813e7ca0e506edc2013cdc93676dc` | `6521d8aa255d50857db9c9eff544904328011d39` |  | main | chore(13-hf13-pre-relax-guard): QA proof and audited status |
| `cab31434f9789c8d1e9375224441871ad0d4ff0c` | `c120b538423ab445fa580cd4ba448cf7aec3aeb3` |  | main | docs(02-run-plan-contracts): add fix round 1 evidence |
| `cb3c6ea578cdc7d3f57b1509e1f9e42250418fb2` | `136f7b860debf69ff34499edec53d7ec74289ddb` |  | main | proof(release-0.10.7/11): documents and the v0.10.7 release record, ledger update, executed |
| `cb8ac0339e72eac34790effdaf4515608868b119` | `16c21465abe30457a6efce952ff6a0e008894455` |  | main | proof(release-0.10.7/07): progress for fix round 2 |
| `cba62c84e6bf55abf160a4977b7b41608ac09e6d` | `06c5a52960a96a977e2eb6b0817608c9c56c7cd8` |  | main | lore(ADR-0102..0105): approve charge scope, G-E, mirror pairing and CX3 rotor |
| `cbb9429b8bfde7e552d1f7bf6d61a6757dd390df` | `e4d704ab368e14ad3a9c00b984e3f18ed0c7f574` |  | main | chore(release): bump to 0.9.0 with CHANGELOG, README and design export |
| `cc00d5756a496464f7926fc5de145e0e2795129c` | `5d48beaf9884488ad56e1086b93cbb57dfc3132d` |  | main | docs(references): confirm citations from Crossref/DOI records (TJ choice A) |
| `cc107cc64a74ed4fb5aaa8a4fbd6a1faf64720ef` | `58876be755e23727543c104be15e55be23fb582c` |  | main | docs(release-0.10.7/04): O_Anti_10's recovered saddle counts |
| `cc76688c3c52e7ca68edcb991dd9ae275d35b1d2` | `44a50071ced497a092ce43fb006843590e7bcd07` |  | main | test(release-0.10.7/04): candidate structures from our own searches |
| `cc8438fcc084992cba83d983e2421cd64ada5ae8` | `f1eeb5d2934404f3ff7dd177ec8e331d47a7b9f2` |  | main | Add the Tier 4 unmapped endo/exo E2E and its helpers (slice 09) |
| `ccacac542c1478c2fe6740a2a414d5e5de21a0d6` | `55ff4b88a83b262eae4555b0529106f69c2a38a3` |  | main | Promote v0.5.0 Tier 3 fixtures (TJ's Phase 3 review) |
| `ccbe2a436349c92449de279bf74283a3e791e96e` | `fe6bab71758447bd7ea2f87ab4d1a48f33e21431` |  | main | spec(release-0.10.4): slice 14 near-flat rule at TJ's eps = 0.5 A^3; ADR-0100 and slice 06 \|V\| table |
| `ccedb8afd80b394ca385cd71132ac9dfc6362035` | `e0a2c54ffed81087802c8779d416388a188f8141` |  | main | test(release-0.10.7/04): O_Anti_10 candidate structure |
| `ccf7eb85a1dbbf150b69d4626f79b20ea51e8af8` | `454e6bf85b344ed0a9df0b39240f60d9456f0fc5` |  | main | chore(06-ensemble-e2e-phase3): progress events, slice executed |
| `cd2a91ede15c43b902d92c75e996b2285f83d787` | `57e2dccf726f82ca0c91fd63cc3b75ad4459dff8` |  | main | Approve the eta lore through the CANON gate (TJ) |
| `cd39656dc9d5dfb9ae7cb20e4f914877672ef66a` | `4d61a9df53f78c16ae34507c63c66d31d39cf0fd` |  | main | Key signed ddG-dagger as "<b>_vs_<a>" in the selectivity models (slice 02 fix) |
| `cd6bd4612335c30e8befe967a9f7af3a3d66890e` | `8e645b203896bdc55b066da216988512ea828a49` | 2026-12-08: 48762ceba206 -> cd6bd4612335 | main | test(04-ru-e2e-phase3): add the v0.10.3 case acceptance record |
| `cd830532ca8929516103fcc1839cbd84d1b8d5f0` | `ecbba546e3a5826800350820aeeaa9ca427659c9` |  | main | chore(05-tier-x-selectivity-review): flag blast radius, record executed |
| `cddf9009d1524b9ff6b12a7f2db7e42469937d85` | `2f3c0578dc7ecf2f1289da89f96314c276334f66` |  | main | Replan 5 (R33): slice 06 keeps P-RFO keys, adds accepted_bool, frame sink |
| `cdf9d7291c2b9a8bce07e491633a49afeb9a340f` | `5e8e8d5a80c57759b3be42839b50624a346faf69` |  | main | fix(orchestrator): record a no-embedding TS or species as an outcome |
| `ce0b5a74dc20397bd639ab2fb06c7d7fe7b59c79` | `f2615345dbd566d5594e2c460c2b56834e1a0794` | 2026-12-08: 3003a9932cb5 -> ce0b5a74dc20 | main | chore(04-dedup-fallback-chunked-rmsd): audit PASS, proof and ledger review |
| `ce8738a3f8083c3599da5b94d6dc87331de7b5a0` | `3ca35e4a8e9c2ea1e8eaaadd014b0f13a679a6df` |  | main | feat(conformers): add the openconf 0.0.21 adapter and metal builder |
| `cefb0093550b3697e2767272a6836943d9b3ae88` | `8f399667c3758891cf1a7743ef5c15f6413deb94` | 2026-12-08: a02f73362665 -> cefb0093550b | main | feat(08-dedup-pairing): exact graph-consistent pairing, fail-safe guard, measured D/B/B_H and oracle evidence |
| `cf1f5c9b594ecf9f0d031974873bae50810847c1` | `24a77e4d861fc18f46b59bc235c801a94696273d` |  | main | test(release-0.10.7/05): environment records without home paths |
| `cf2adc3581ded1fd96d12abcd411c524dfb4b390` | `49b5d726b59f18670f2dd6abebd54ee8ee1a98ef` |  | main | feat(release-0.10.7/09): Cheong 2004 Tier 5 plans, fixtures and tests run on our own structures |
| `cf6e3775a07e7074049f1050e67a1a15b73db93a` | `d058199b26c2fe7c1fabb09d92f2aeb8f147581d` |  | main | fix(16-review-bundle-phase3): test the cycle check, move the body, add sources |
| `cfacbb90ce05f2fde220bbb36719ea71989d66fa` | `8bde3b8c773e23dded388c1834572d87bde6a41b` |  | main | test(e2e): v0.10.0 Cu TS (UMA, located) and Cu minimum candidate outputs |
| `cfdec9e583b642ea22ea0cdfc2dee852e3160243` | `0294cc2d82153b7943147a6b88ffcfa7d45fdfb7` | 2026-12-14: 02e9bb1e19a0 -> cfdec9e583b6 | main | fix(03-ir-case-data-tutorial): separate reported from derived values |
| `d0b355891d65273210bb88c7a45afe279c6baa16` | `768fc74ad997a3a25372202dc9746fd78dda326e` |  | main | chore(16-ci-green): flag the blast radius, record executed, builder proof |
| `d0dd57da8239328f2b7b66f49057d9395c79fd8e` | `3661970f22385eb661572c025a215b9965f36785` |  | main | chore(16-review-dispositions): record audit FAIL, iteration 1 |
| `d0fbb1351a945f7a9ca72ffcae5ae88be6477494` | `4700d39e8f71c2a95c1d045a59d5e88c8d15b6e4` |  | main | audit(release-0.10.7/04): PASS, ledger reconciled, slice audited |
| `d14af1298d105b040b172e1471f4a386fa3f754f` | `1990c3eb1bd9167818fa2cdacf58b6bb6927db82` |  | main | Merge the released v0.8.0 into feature/eta-rxncat-v0.9.0 (stacked versions) |
| `d1596ad16d412359be46800b2d6b07899aaabbfd` | `551c3569a6efea39438bb629e8f0789d1d4b77e1` |  | main | Record the v0.7.0 verdict, document the release and bump to 0.7.0 |
| `d17e834596d9841a46b19e92531529bc1abe77a6` | `12fa44ccf3c0d9153f6577c941ea50270b5cf34c` |  | main | feat(13-ts-topology-seed-only): TS topology row over existing audits, seed-only TSs reported |
| `d1bcc1342a69dee5c036ed9cdcbf495f0a3305d8` | `d47b151551aa08091f9409afaccb8ed6171c3fb3` |  | main | chore(04-multi-site-product): flag blast radius, tick tasks, record executed |
| `d1ca908619439cbe61d3187999dd3b5f1511082c` | `bb7800ac6022ab9a746587169b0bdf3d356926d9` | 2026-12-08: 06d1671964b3 -> d1ca90861943 | main | spec(release-0.10.4): v0.10.5 roadmap lines from the Eta-SymRMSD triage (slices 07, 06) |
| `d1f03c85096a0db91100b029bb479593b591e96f` | `e5ad31a4cf251702c5f1d17eeb0050937e2de4b6` |  | main | feat(04-metal-species): add metal graph species, capped sigma, Cu plans and tier delta |
| `d214ee7e17c3bf279d79eca07e0076763fe0f5e0` | `394ef970aa42f9a21ff35d46d58217dab41e7fd7` |  | main | release(07-verdict): v0.10.5 verdict, version, CHANGELOG, roadmap, export |
| `d24ffb57e9b9da11a77e80007809581470919a29` | `2ce0b5a3b3f3eb30b0b1c7d341e6b674f1fadcde` | 2026-12-08: 7cd34ec371f8 -> d24ffb57e9b9 | main | spec(release-0.10.4): amend slices 05 and 06 for the identity acceptance records |
| `d29c610e106d78c750a91d254ff7af2f2fd5941c` | `26929c1135a2c963ffd2602b3a54ccdacabd81c0` |  | main | v0.5.0 reference starter, discrepancy register, PD-009 (slice 01) |
| `d39d526d881eae2eeeb6543e10f2eeecaa5492d1` | `9e33f50e12829f75a0a32ca0089c42c853f17248` |  | main | proof(02-cpa-external-si): builder proof; executed |
| `d3ced808f409081ecea526247fdb9324ddd4c0a4` | `150cd46c001ca3e64f94a98c07d790601c920ceb` |  | main | lore: TJ approves ADR-0100 and ADR-0101 (CANON) |
| `d3d9b5e71f41b9724a4b9abef064dc59f6c635d6` | `394cc6fc6e697a00b8cfc96ff389ddae1d369324` |  | main | v0.4.0 pre-promotion acceptance record and README claims (slice 07 C2) |
| `d3df4caf0c14a653ad806a5a3e46150396e657bb` | `1f10ef23fc14f43c63af5baa807a12af14566c2f` |  | main | docs(v0.10.1): set the release date and record TJ's review of the rebased reruns |
| `d454184527fcd8f07d261ea4ce0e6a6709534644` | `3eb045825d8c18dd39265b75c4242114de7bb954` |  | main | proof(release-0.10.7/06): fix round 1 proof and progress |
| `d45755099431aa8b324d8f3ae4b1d279474fe00c` | `0006dbb059c91a98cd5fce1299dec8c6f1b78611` |  | main | proof(08-ch-window): builder proof; executed |
| `d459d60eeddb2836b5199e54bc36f53411f5e49b` | `0571655cb5df453da391e2437c4455115c08034e` |  | main | lore(ADR-0106): approve the principal-moment pre-filter with its exact floor |
| `d4b0d22d634ed586aa3c237a1464ec3f0dc9f77e` | `1b3f13c2d9f503cdc1ba1ca3889e8cc57366e9ed` | 2026-12-08: 62bc3edad427 -> d4b0d22d634e | main | chore(03-ru-case-data-tutorial): record the build, its proof and the ledger update |
| `d51b7cc21a97738941656ab51bb451aa6d11b773` | `37fc9839937ba1ac908f1c7d85ec0c9ec1897e8a` |  | main | chore(04-scorer): reconcile graph after audit |
| `d535e131fb7ab98fb55ed3702abae5a0336d703d` | `690b4703455144c197e86305756ca8b6a9b5f7d6` |  | main | test(release-0.10.7/05): the O_Anti_10 try-2 link file, the CREST block driver |
| `d55480518e5c963c22eabef284c54e739c865ea3` | `038a9285da67eab6b6208f70ac2073dfd3121a13` |  | main | spec(release-0.9.0): add slice 11, the suite passes in both uv.lock numpy forks |
| `d5684534c585648c7618bb26e24740b899a309c5` | `746db42cec4996a67e9ded4c74fc69f9bfca7892` |  | main | Judge a P-RFO step inside the DFT energy noise by its gradient (slice 14, ADR-0114) |
| `d5f0b9b57c57eaca4bda336f6aaf7a4dbca4e5fc` | `de166534c7dfbfa707206b414af07c6c8fb3c680` |  | main | feat(conformers): make openconf the minima default and record the sampler |
| `d700abb49f63984ccc53c194f01dfc654df1863f` | `82b3d843fc979ef668f974585038135ef2d4846e` |  | main | chore(08-scheduler): flag the ledger and record execute proof |
| `d7235062c1f68295a0ec7c50bb558d8de66140b2` | `9ba1820005dac9c92a337ff11cb1b8d9ce5fdcb2` |  | main | spec(release-0.10.0): route slice 08's audit findings into slice 05 step 0 |
| `d7a4e86a4351bf12d5984c1b383ac47d27e8cca6` | `6b7d8dff1aa93a8863e5ceb0b1593777c658cf35` |  | main | chore(13-review-bundle-and-record): acceptance record, record executed |
| `d818e4ccdaa5945c69d8e0312d5908fc9602096b` | `5bdbf243cbfb4e6c6d6fafe98634a4f3eeb001eb` |  | main | docs(references): cite preprints by arXiv id and Minnesota DB by URL (TJ) |
| `d87a9bd8995e29b77bb5cb0ad517a7d916975ed4` | `0b6d49665cc39023c974e89d6e0f434e1b9fa075` |  | main | feat(12-heavy-crest-t5-cu): CREST plan twins and R31 diagnostic |
| `d883d6aabd10d7f5cefd1b04a6b8c94849c1c1ef` | `576ebd6679e81dd32ac69011cd7d1052452e0742` |  | main | test(pins): set eta_version aside in the start-sha record comparison |
| `d885c5e987a3c615efc1fdaf569af82bf5f6c1e8` | `156882bb2b18527b90c0c0364f68e26b11d91124` |  | main | Write cross-check XYZ starts in fixed-point (slice 11 C1'') |
| `d8a6d40adc9bac86018694c25df9fbdbd5275262` | `12dce8bcf127363867c1215ad59901541a9e8976` |  | main | chore(11-rundata-network-cli): record execute block |
| `d8d7f0f598d2672506d2c01c5186abc4fc68318c` | `cd5b160f55c568e983120978096bdab84b3469d5` | 2026-12-08: 900640bb8f5b -> d8d7f0f598d2 | main | chore(03-identity-e2e): record the build, its proof and the halt |
| `d94b9c9943a3731e1c07a91f55454b46b17a7ee5` | `a30481054ed08d072ccfae6ce5c0eb1a10d1338c` |  | main | Upgrade HACF to v0.6.6 (pinned 561f6b1) |
| `d9a1b2b9d58f17ffeced863de3787078c3b19df3` | `b7d6ee09924db8aa5613218d3689c334438eb4c0` |  | main | proof(release-0.10.7/07): widened tie-site sweep with running minimums, fix round 3 |
| `da096bd465536563db772d39b6727dae7ef82836` | `9b4dad86b92cdc1e7cab0a3b05d7a1f0a20f31ec` |  | main | test(e2e): v0.10.0 CREST candidates on UMA (Tier 5, Cu TS, loose pucker) |
| `da123d3aca6535a5e5a5f7ace729e3cd7fbf5d8b` | `7b585e75d3f6987d0d7c62e4022067bb5c48c510` |  | main | chore(07-run-data-contract): audit PASS, reconcile ledger, close slice |
| `da315b1fb15b50e9dda1709cd3a6fbe47c02d35d` | `2419fa035ef71ad706ad03c49fa88af31d4b9fdf` |  | main | proof(01-face-breaking-partner): builder proof; ledger flagged; executed |
| `dade9ea89b596aa03b8b1d30a11d7005c1cfb85d` | `159a92db7030b5672fc865168e8e912fa8172ce2` |  | main | feat(ts): forming-distance window per element pair for TS identity |
| `dbad8013affbc0ae6a4076b72d4d9e31625830d3` | `6eedad53d5bac48878f517e6048c511345fdd2d7` |  | main | feat(identity): accept TS structures that only relabel hydrogens |
| `dc3e40e906649bac42af452caf9a47610b8efb2d` | `92e17c7e3bd2d9d2689b4f5347cd22226cc572f0` |  | main | Promote v0.8.0 E2E fixtures (TJ's Phase 3) |
| `dc58189d72d0f714c34a55bbeb979844f5dbec33` | `0893e45ef6f5709d9368ad7b5bdee8e8e1cd88bf` |  | main | Log v0.8.0 starter, make ledger room, add README References |
| `dc99fd94bbb6b278540623345b731f9ce3f298c7` | `7302e4b7deee614850a991bb302271a3dc1dd681` |  | main | chore(12-network-view): audit PASS, ledger review and close-out |
| `dce11f8a3dd310c13e94dcd525621b3cf290f5c1` | `645cc7629ff5c97d5c22dc00a118b7c0b7e71b8a` | 2026-12-08: 946cc866a8eb -> dce11f8a3dd3 | main | test(02-nhc-e2e-phase3): pin the confirmed NHC case state |
| `dd0c34902027bcca2f64833b24c1ecd123925601` | `cb02a325cd7bb61d3bb7fe05f70d96d1f1c7ae90` |  | main | chore: install HACF v0.6.14 |
| `dd8bb6c303a9df401e32960e6c780d94d7c402e7` | `bfe0120cf543fde5df83c4583df58d3f5a2dfe4e` |  | main | feat(13-e2e-plans): v0.8.0 E2E plans and tests/e2e carry-forwards |
| `dd99d1c62a5bfa51e6cd711ff0b017f6facffd35` | `581112aa8013e29839060ab352eb68d2755afa83` |  | main | Add the v0.7.0 enumeration E2E candidates and run records (slice 11) |
| `dda0f08e23ce76b5f34c3cd007290633ffc15da0` | `6a83fe7b5ac8cfde30525e720edb88d542b99cc3` |  | main | chore(09-refinement-levels): audit PASS (iteration 3) and reconcile the ledger |
| `ddb7628c5b3f9bb30dbe1025725d974eee96684f` | `b7f5ca356a9b9cd9d1ce4ff26b8434afa60b24d4` |  | main | audit(01-charged-closed-shell): PASS; ledger reconciled; slice audited |
| `dddfb56028880245e1af05290b84d29c2fa8bb86` | `03aeaf6eb59037fecc9af50f1abaeb19a591dccd` |  | main | audit(09-verdict): FAIL iteration 1, record audit_failed |
| `de2b3955327d4ea853beb1d53a5886f01ef0cab4` | `0861b778c2371b9734fb34f87c4cd89700ef2cfe` |  | main | chore(02-core-contracts): reconcile graph after audit |
| `de87b0375083374fc979701a1a45eddc67e007f9` | `15d68528bdfb009c1f548e29fd86b7e2905954f4` | 2026-12-08: 498d97d27299 -> de87b0375083 | main | chore(02-nhc-e2e-phase3): record the rerun, proof, field notes and ledger flags |
| `defd982d33cfbf86c7e596edee465da164f7445c` | `d57be17f3e28c2a5848d70f72a02d1c0025d8941` |  | main | Record no rows for a clashing sample in the v0.7.0 E2E records (slice 17) |
| `df2185855d3d27491fcc29cc70c93a85aa74cda5` | `81eea7fb8240f6ab4200bddf65695a74523be60e` |  | main | test(release-0.10.7/03): the rebuild test also checks the frame |
| `df4025bc8253f9601c862dadb8f511529f832e37` | `0ae11b8279d67b5e3c297cbc6f652ec1d6c331fd` |  | main | spec(release-0.9.0): fix the contract gaps a sweep of slices 05-07 found |
| `df4e67459a384b354a9ab99ee76909ca0a20a383` | `be7896b302a5400d8b99262a75f965f2c2d7290f` |  | main | chore(02-tier-o-seams): flag blast radius, record executed |
| `df51404828e31eac49a688c4c9ea7ca31b603bfa` | `088c8fe48e31ce60b50b9fe5a92eb330a7c3e3b1` | 2026-12-14: 798cb34723d2 -> df51404828e3 | main | proof(03-ir-case-data-tutorial): builder proof; ledger flagged; executed |
| `df5b160c44e8e8e5cb308fd58ff96dcaa6192c7d` | `c687dc992416c27a41a1d703c82702ca48114a0b` |  | main | Add the v0.6.0 Tier 4 unmapped candidates for TJ's Phase 3 review (slice 09) |
| `df67381f081d776d1ab3f26d6f9ea4ebcf449590` | `753c1adeb5b49ad565cdb622e78527c00eb38f6e` | 2026-12-08: 3090844982f0 -> df67381f081d | main | feat(02-plan-fields-case-roles): plan fields, plan-bonds check, NHC gate plan, case roles |
| `df676cce294259ecebcbf8d5ecf35591e40db716` | `5e29fd269af1b3df3f071c3444a2a3cc8ba7db0d` |  | main | docs(14-tier4-resume-hf13-e2e): execute proof |
| `df79c72033abbb01d51d9840ffb0c8b3360507c3` | `635d59342e10d63a36968bd647cbf53b97a3db43` |  | main | proof(release-0.10.7/03): builder evidence, ledger, progress executed |
| `e010dfdea45871bf5ddc20e2f7e70fb626cf75d5` | `df6685a9340c532ac3904802734aeee4c637672e` |  | main | chore(08-tier4-inputs): QA proof and audited status |
| `e089ec06167ef38f5b8efcd467536e94e2563e66` | `5ed7af3208c0f8534cb849a1194e2138eb617f90` |  | main | mission(release-0.10.5): compile batch 2 (slices 06-07); archive spec/active |
| `e0a4988994beb906ff878e595e9796ce82114abb` | `3ee10b33370fa56827f00df477b9708bfe575bb4` |  | main | Add the rebuilt v0.7.0 review bundle of the real runs (slice 13) |
| `e0ccae0062132bacebbcbad260ac9e8a0e222bf3` | `6749baf866932a11005be7ee2dc8082400daa334` |  | main | TJ 5-tier Tiers 1 and 2: XYZ, inputs and E2E tests (slice 08) |
| `e1970222796739a3101c780eb259e3f76c0c74cf` | `571a80be4c0c83ccf26e06004ab64680460bac42` |  | main | Replan 2 (R27): slice 04 may let SelectivityResult.ratio be +inf |
| `e1f0433237fb3dce517316751486600738199387` | `bcbad190525a65323288cfd18def6b90c57c77dd` | 2026-12-08: 276f764acb04 -> e1f0433237fb | main | test(release-0.10.2): count the promoted NHC records in the dump pins |
| `e1f0b330d3230c9a4b12848cd592ae5a95688dd6` | `1c2bc19a73ad8541aac5bbd60e6246e33c10468a` |  | main | replan(release-0.10.7/11): answer the scoped red team, all 13 findings (T-28) |
| `e2446e4075e205983a347d4a7552b3b33611718e` | `3e1d62e7c61c0a994becbbf2a4f266ab25effd94` |  | main | redteam(release-0.10.7/14): F1 High (v080_dft observer blind to the new search), F2-F3 Medium, F4-F7 Low |
| `e28e6f27e3c2479dd571459bab31f26ce1fd0041` | `5005b777c1cec7f351a95fdfc4b9124eb112eecb` |  | main | audit(03-sn2-case-run): PASS; ledger reconciled; slice audited |
| `e2c07620645f36bda9ac56d2fe7cdd5712a08c86` | `80df6e008a8bb9fa1116974a1c4ac42074e1b067` |  | main | test(release-0.10.7/08): re-take six seed ts_opt keys in the v0.6.0 t4 fixtures |
| `e3104b2232f6a8097597bb1299183669a6c30fe7` | `9eb0c500d6eb68ccbd7f76db98051ea1e92fdb2b` |  | main | Replan 14 (R66): cycle state order in RunData; Cytoscape only with a network |
| `e3177d964c90ae7040d4d14f6885358cb3e71023` | `7b8df315b94d3416d68ac344335278c211295ad8` |  | main | spec(release-0.9.0): replan slice 03 ranking to one energy key |
| `e351aa1df32ada9430222efe490c41ab9c491813` | `e1b9ce11f240590d7c89869908aec1b95d83b36b` |  | main | docs(12-heavy-crest-t5-cu): add the CREST rows to the v0.10.0 record |
| `e3883f7ea96acc7ae628fd0c19cb094de67f3b01` | `19f4afc10909e64fcd171e847125c139aad27e93` |  | main | test(e2e): five-tier harness, tier plans and offline proof |
| `e3b06053cb5310c64642382ea455eb2405d06689` | `08016760ae6146365f84d7ccfda118d7ed58974a` |  | main | v0.6.0 reference starter, discrepancy register, PD-010 (slice 01) |
| `e3f7bc74519056fe054ea7814c3381a963ab8dc7` | `e7a8c9fe7bf51e541b53e9ba01f611e0d786be25` |  | main | chore(21-refine-chain): record the audit PASS and reconcile the ledger |
| `e43705d36546bdcc80e975416f7e6e07bcf45173` | `2b33fc3e7f46ec727c1b7bf988ec75c83177179f` |  | main | spec(release-0.9.0): replan slice 04 to record conformer data at the source |
| `e45480ffd1cb6e2e35723263d2c89d22a4f01c66` | `f534e551e5d9f154dfc61104680dd4cacb43ab0c` |  | main | chore(01-starter): QA proof and audited status |
| `e48d5dc5e71f9946be98c5f9ca12a8639d77c5d6` | `05bc95bcf3e8369fd9823977bbf68981beb80de9` |  | main | chore(12-terminal-face-forming-bonds): record slice built, ledger flags and note |
| `e4bb1726d678eceac30099ee71be95823c32e5ee` | `057b565ed0bf129cbfc70b30dc5970704fd5eac7` |  | main | Add the single-site library enumerator (v0.7.0 slice 03) |
| `e50b534cf4d0376e4374176412b216d69993b616` | `5e61a185873d1690c17d525ee08246d5440ab331` |  | main | test(e2e): v0.10.0 Tiers 1-4 candidate outputs on GFN2 and UMA |
| `e641ba1853f80f026887f314605490658d7b55c5` | `b63c2eb8b3bff306de28c0c617069f13c9918af1` |  | main | Add the v0.7.0 verdict rule and rerun comparison (slice 14) |
| `e66d946050ef23fbb082beaaf206afe51e5fa29d` | `1520ca7452106fcb7c2113474a350de6f309fa17` |  | main | chore(05-ts-seed-fallback): rename the M13 table so mission lint passes |
| `e6e0bcae5acf1f60a1752a2c7bd2275cbd1b54c6` | `9a2e0b2d5d2f8c20f4357622b9f2911c27dae01c` |  | main | Replan v0.5.0 mission: R9 energy check on grids_level 4 (R31) |
| `e765d17ab5fd2f369bf9b72cee0f4bbf86a7e950` | `411eab51933322d28aed7f42e393f736b2ce8c8f` |  | main | audit(release-0.10.7/05): PASS, ledger reconciled, slice audited |
| `e79475dc72fc88dd0404434ac34d4414039d7a70` | `c89b0d70904b9bde8c88322521709e033b9b9ab1` |  | main | chore(01-starter-topology-audit): record audit PASS and QA proof |
| `e798c92b8040224d76f2099059d88c517d1b3645` | `9e20b34e2e1863813cedae69522ae7c1078a844f` |  | main | Remove the first v0.7.0 candidates before the reruns (slice 17) |
| `e7d6bcb63390835b764a8d3c0fdb7d030160cca6` | `c32ac217535f8417bc7cd5a35a5a3635d8bc5f3c` |  | main | fix(e2e): name the real scheduler-run files as the record's stall sources |
| `e826c6938e2c4516d6200a20aeea93e92f48f415` | `ac216cfb046f009f087bbb062b736f8d8ab95205` |  | main | chore(07-verdict): record execution, proof, field notes and ledger flags |
| `e857b71b3b565e88492e27272566107725f2e051` | `e23c103c1976570f668e91a394169706173f2621` |  | main | audit(04-mirror-on-pairing): PASS; ledger reconciled; slice audited |
| `e86705a10ca4e70fb0cd5dc27364afed52ee8ac6` | `f53e9476670936db1dc0b028cf95fb397e1fde62` |  | main | fix(06-dedup-prefilter): hold pairings alive in undo_prefilter; doc |
| `e88c347f30c3b14a008e6ffeceb5e1430651b498` | `c20f8aea5d1243565afa3028c5930f9245bea5a9` |  | main | chore(02-run-plan-contracts): flag blast radius, record executed |
| `e90905600dc5977722ec5a39926870ce59975224` | `d76f7e669fe57d5a9c5ac8601267cd05fdd5e799` |  | main | chore(01-openconf): record execution, proof and ledger flags |
| `e938a15ce3c73de717b0a2f1734597a54e3af930` | `e12ba6f2cc4558089c6a87a143e4d31d68317d26` |  | main | test(pins): make the float-output pins pass in both uv.lock numpy forks |
| `e946532a46ddc12b0c9b07480e37abeb1abc41cb` | `a486d4950a787e6f253fddf4f6d7ede356334556` |  | main | spec(release-0.9.0): join conformers to frequency rows by key, not order |
| `e98f5c6705af50a0953b490dd259f9142f5a56c0` | `d633e2606f375e4189b9ff5c0db6f2bf2b5804ab` |  | main | audit(05-tier-x-selectivity-review): PASS, reconcile ledger, close slice |
| `e9e5e56e3f844eaf0acd6e6fce432b928ca9c76d` | `f7c3fdff7f1a3ea5c7c014f740405a95fbfd0697` | 2026-12-08: 9af4cc0b7ae7 -> e9e5e56e3f84 | main | chore(04-dedup-fallback-chunked-rmsd): ledger marks after the refine fix |
| `ea1810afa959ac34a45bc32b09bf538e1c2202e8` | `0148a3f8d0ed6bc48082ed160fc2a134f7494516` |  | main | fix(release-0.10.7/09): audit iteration 1, proof names every TS_dma_O test change and maps test_acceptance_record_v0100 |
| `ea1c64a6d3b1b052c8781d4c205955f0b55db0c7` | `cf0816f6cfbe490e010b622c3773d11b8020553e` |  | main | Add the v0.10.6 Ir and S_N2 candidates for Phase 3 |
| `ea524d84b46d32a32543669dce75d529b5c5a547` | `9e35152154d1923a15736b5d102d9d86d94c69f0` |  | main | Capture optimizer frames; run geomeTRIC in a temp cwd (v0.7.0 slice 06) |
| `ea52603d39605c9b267e00133b4422335d4bdf16` | `832c381d64529ed3ece1db60b5f99c139ab65ae3` |  | main | TS runner: search, frequency, validate, TS thermo, cached (slice 05) |
| `ea76693a519af61dc0b039ad984fc50c9ab67e17` | `14ce70a1702cda06f1986c9bd4c850c2523e023e` |  | main | Derive the review root page's decimation statement from its strides (slice 13) |
| `eaf9caac5b2dfd8391c258ecf5714591bb8acbb0` | `55dd80e716fc074b967dce1e7f745ffbbad2ed6c` |  | main | Add TS seed fallback and ensemble guards (v0.7.0 slice 05) |
| `eb703d9523946258183438c145c316df9e39cd8d` | `15d67fd284b2c56e18ae14e9aaee54adaba3b15f` | 2026-12-08: e01135b043c2 -> eb703d952394 | main | feat(11-dedup-rotor-rule): free-rotor H leave the pairing (ADR-0098 d8) |
| `eba8809728f08b98018e8880eb34771a02480084` | `de35d1aef57729233ba58ec0727f4e721f815e18` |  | main | proof(release-0.10.7/08): guard proof and ledger update for the Liu 2013 e2e slice |
| `ebed62f9f9eca1392a4f745822806cf00f57de99` | `33984dacc918d3edfca4870d6493e52175b287f6` |  | main | chore(08-pair-forming-window): record execution, proof and ledger flags |
| `ecd819fbb19b1d11267888170ac1db30aae2558a` | `3c3c41d3c10b85d4dd531e454cbe25a3e6bd865c` |  | main | Start the forming C-H window at 1.15 A |
| `ed1c295febc678b12e1e9e78cf3141b617c2eb44` | `3ddc65b256519672f106574b847c8491c2b88f57` |  | main | Replan 8 (R60): RunPlan.candidate and selectivity_kind; five scheduler readings |
| `ed3718bb9fc6204acfeca6f47662fe7a55a8e7f9` | `604cd1766c3a9e1447d682fa6bbf599d83e2a358` |  | main | feat(05-pairing-hard-cases-cx3-import-ban): CX3 rotors, hard cases, ban |
| `ed79e6f4289cddd608e844608bab7ed554997c9c` | `317abd962a1894ef7ebfbb502f9072afe68f7ab1` |  | main | chore(09-refinement-levels): record audit FAIL (iteration 2) |
| `ede82b92d9cd6d22ebd8c23654d0383577612e74` | `519ac51bf87875c264c635c8b3150e1daa50adb1` |  | main | lore: approve ADR-0114 (noise-aware P-RFO accept test on pyscf_gpu_cpu TS) |
| `edf26df923de5865fdbd24d6d9c8385a040555b7` | `f413a375122c0bcf4c244a16c0635d606e695bd9` | 2026-12-08: 99b4a06df552 -> edf26df923de | main | spec(release-0.10.4): slice 12 for the review export of refined CREST ensembles; slice 06 resumes Ru by re-export |
| `ee282876ec711f4c28eaafd2e6f0a38d18e85a11` | `ba1897064ddaeb00125fd8058942a2da77566f70` | 2026-12-08: 7e599e772f2a -> ee282876ec71 | main | lore(ADR-0097): approve the CREST pre-optimisation window |
| `ee61631b42949291499e3896a01edb4c21aeeba9` | `8e084219296927241e7a7d64b30bba65bc2d3d72` |  | main | mission(release-0.10.4): lore capture lines in the form the mission-close lint reads |
| `eeb3a41a29eaff8e6c01bfeb405442003070e48d` | `7c42f42c8613520b8912473ce514b1430ae39087` |  | main | proof(release-0.10.7/08): record the t3in run, tick the SPEC, progress executed |
| `ef38b0f064cdd02369becf136ff841359c977e4b` | `3d03d4e6945050f89b5a6ad838182139fc88ec30` | 2026-12-08: 1f9694d7e602 -> ef38b0f064cd | main | docs(02-metal-case-contracts): keep review output out of the changelog entry |
| `ef6a88c034e8873788db23243a18325e2c363b92` | `7b34880c925a7c5b6243e7effc05dee15cdc7276` |  | main | Promote v0.3.0 fixtures (TJ's Phase 3 review) |
| `ef9225e1dfb4a45c0b39e3f22fcc6a2450d8eb3e` | `47ea9b751ac399b9a6dd25f6f614866e7f7e1265` |  | main | Re-promote v0.7.0 E2E fixtures (TJ's Phase 3 re-review) |
| `efc0a5400e79b7ab846702c66740a85bb967526b` | `5c023540427e72c65590ca7412d932985e66330d` |  | main | chore(08-scheduler): audit PASS, QA proof, ledger review and close-out |
| `f00fb7b4f46fa8eb33feed66374a8c9fec169a90` | `c452fad88f4683d6e173ddea87b07442949b8f6e` |  | main | chore(06-cure-adoption): record execute proof, progress and ledger flags |
| `f0310a861c8eeb2607ad47b2ed37dff172613e76` | `b081be64595641bab794e4449dd633accbdd729b` |  | main | chore(19-scheduler-export-records): flag the ledger and record execute proof |
| `f0cd95896f15ca890eadaa92baaf5fa30146db87` | `c693f2ec078c9b86c35412ac087dee7efac20ad0` | 2026-12-08: 45625b158c33 -> f0cd95896f15 | main | chore(02-plan-fields-case-roles): audit PASS, proof and ledger review |
| `f1fc45451766383233d65d57fcda819c08da2a14` | `809fef90e37e955a238b71ff22f3206ce76e1eef` |  | main | feat(14-ee-over-ensembles): ee over TS ensembles under the absolute orientation check |
| `f2523fec8a5e209e15d2d6c6d9b8c63cf8f6ddec` | `f9ab50000e2b8a5c450493e769edef36798c898a` |  | main | docs(17-rerun-units): add builder evidence |
| `f2fed4f72e98b596312d44ae912d0848db138852` | `6336f7a20b06858fccd5669f94049cef05044606` |  | main | chore(06-five-tier-e2e-phase3): flag the ledger after the five-tier generators |
| `f33113346054b4d37f716792d18782132f599b7d` | `53f7ea5c594645610cce145518e3d21cd859798d` |  | main | chore(14-acceptance-verdict): flag blast radius, record executed |
| `f33d46c432855f24d43517777164b8d75e7426e6` | `e7ca13c63d875f84d8364c63fb0d66e61d8242df` |  | main | v0.6.0 pre-promotion acceptance record and README claims (slice 11 C2) |
| `f537701824c1ea51e7e1f1e86b0c9e259a1aa256` | `2b06867a5307cf1c55b088e2b1efd6a40d857dc6` | 2026-12-08: eca6b7b61005 -> f537701824c1 | main | feat(05-ensemble-plans-records): CREST ensemble options, coverage and window records, ensemble plans |
| `f58a8bf5bdf7d66209c45a1ef3b700d6f85c2d06` | `5b815fc83200a2571c15652a0e12907cb564a429` |  | main | Add the core-frozen TS conformer sampler and the face descriptor (slice 05) |
| `f5acf03e2210ed0d5ebdff045dfc21172c6e47b2` | `8bc0fc92affe525155a70d7fcbfe1e3fea73864a` |  | main | chore(06-heavy-t1-t4): execute records, proof with the Phase 3 row and ledger flags |
| `f6084eb0cef2c15a8602a011e20349a8d8c614c5` | `abfa5788bf50c447f7d81025ccd2d6fe1b15a77d` | 2026-12-08: 32bfc93d2d91 -> f6084eb0cef2 | main | chore(01-nhc-case-data-tutorial): record execution, proof, field notes and ledger flags |
| `f655706c5848b4f4aefe7ad03b6e5482b73406d5` | `fc3f57a8cafa74d95068050ff435ab1b3c64dc7d` | 2026-12-08: 3a2d7450d5c6 -> f655706c5848 | main | spec(release-0.10.4): add the failed-TS last-frame export to slice 05 |
| `f6e10762322f9a0277f8ba0b4279e07c1ad5de6e` | `bbc314e050eba76f028b70bb0aba48c505c9470f` | 2026-12-08: 005e843b4907 -> f6e10762322f | main | chore(02-nhc-e2e-phase3): record fix iteration 2, the K4 label |
| `f7818965b716f1e5f75e2071261d9bca124e3315` | `0fdbdd3ca6c97d209c5016311827f3b01ee4112f` |  | main | chore(17-verdict): record execution, proof and ledger flags |
| `f7a1cd6f33f4e77cadbcbc0fc820301d94a4b827` | `2bb66f5caec1698a7206ea10811fae78ba9aad10` |  | main | proof(05-verdict): builder proof; executed |
| `f800e4a022a651d2619004d7d997407fb12322e2` | `f3ab03f55bef29aa8f44b914755e8b70826abac2` |  | main | docs(release-0.10.1): bring the records and dump pins onto the v0.10.0 base |
| `f8fcd9b7865ac800ad8742f0194763425fed8503` | `a818825016aebb4e3c9f86f8346af65dac3ce42b` |  | main | chore(16-review-dispositions): audit PASS, reconcile ledger, close slice |
| `f90311438ce12e9f164a9347394c7974ab3264c4` | `57bdc51f6a7bbe742e07701919c150ad2b39526b` | 2026-12-08: c77616625a49 -> f90311438ce1 | main | spec(release-0.10.2): add slice 04, a seeds-only TS ensemble builds no relabelling table (replan 1) |
| `f9178f27cceec43e23afeb91a1e7e6bf1f85e434` | `b9a694cacd679f0561f897e50728edbe170d8cf3` | 2026-12-08: 0290c2697169 -> f9178f27ccee | main | test(04-dedup-fallback-chunked-rmsd): pin the trailing one-pair chunk join; proof wording |
| `f9255fb48484f491d50715dfeba437d7f8a1f975` | `316108ed82b5fa7cfd1ec966583d4af01a19ad79` |  | main | Land the Tier 4 inputs: exo structures, provisional YAMLs, input tests (slice 08) |
| `f92e52fdb31e8e9232ddc13938c3eac515aafbb0` | `93f4f807f4a74eed9929b4475ea751af8a06c8e0` |  | main | progress(release-0.10.7/14): back to executing after the ADR-0114 approval |
| `f985e344cb095010d8dd281263716687ae8231c7` | `098686d5e023199e88a9a6d9c691e72db2e22f1e` | 2026-12-08: 256e25ca952a -> f985e344cb09 | main | chore(03-identity-e2e): audit PASS, proof and ledger review |
| `f9862dc2861c6e15ea94a1c1d32f297812d00ff5` | `89928e768efc117c7ad1b0573f250ea741930b51` |  | main | replan(release-0.10.7): slices 07 and 08 own the three kept inputs; 08 records TJ's tetrazine answer |
| `f9897c607d3cfa89249bba30bbcc3b477587609c` | `a6d8e807576cbc81f2fde7f5d5cbd5e288d4fe08` |  | main | chore(10-e2e-mapped-pruning): reconcile graph after audit |
| `f99967eab17a8cf242c5463dca6849295085332f` | `86315797d69a19e8c36252d4c064d65218a40afd` |  | main | ledger(release-0.10.7/13): ensure-node and updater run for slice 13, proof addendum |
| `fa440b4b6fb86e349b26b14bf8fd27cfa6ee92aa` | `af684beaf02c9075a0112bebeb8440834c80b6a7` |  | main | chore(09-hc-window): close the audit with the QA proof and the ledger review |
| `fa7cc02057eb1c4d0922c3d8e02f87e55de4aef5` | `4616ef0e809ce3e09ffb2f173910b2caa2c547fa` |  | main | docs(02-tier-o-seams): add builder evidence |
| `fb0357c6ce043b92491a4880dbf46fee92f2da54` | `8968448b60cc93b6acc72524d6553facac88a4f6` |  | main | chore(10-resume-incremental): flag the ledger and record execute proof |
| `fb3225355123248a502ba38fc499e6305fb435e4` | `5d3ee36e40685e80507719446fa3d30f0f4221dc` |  | main | Retarget the v0.7.0 review harness and add the G15 gates (slice 18) |
| `fb60b35fc0239a094beccca3cc01cbea74f6c51c` | `5cc0d51e39725f22fd05c66d42645a5f8782e49c` |  | main | proof(04-e2e-phase3): builder proof; executed |
| `fb74dd07c91d25a15941f0e6abf77ee0d8632ac6` | `2c772a4edc27945bb912c6258b8cef85aca29abd` |  | main | chore(13-review-bundle-and-record): record audit FAIL, iteration 2 |
| `fbe00d54adea3cfd642bc98cb187fc82035f81f0` | `433a8ace203bcc24fab0b046ec8858861dac82be` |  | main | docs(references): cite RDKit by Zenodo DOI and preprints by arXiv id (TJ) |
| `fbf14628d9d3a049d0d15cbceb157fc2ccf5e448` | `79a0fdb4a050ff287670b4533382265c1b4cb22e` |  | main | chore(07-tutorial-docs-verdict): close the audit with the QA proof and the ledger |
| `fc1965db2b1d843af81f00e1a51ae707a3333051` | `210a9c685ed5409cea87f04cc967ea3548b72ef6` |  | main | v0.5.0 acceptance record module, driver and reproducibility runs (slice 12 C1) |
| `fc2d2208761a0b0574bed432f0b333b5dc5dea13` | `78c8ad413dd9a6c47553b4515a1150f90b9403d1` |  | main | audit(release-0.10.7/07): FAIL iteration 3, proof site list misses the running minimums in pairing.py |
| `fc420d50e60315be16efe9cb7bc083e7e8c1bcf6` | `780108ddcc8644ce97e5136eb424365586515cc8` |  | main | chore(07-verdict): record execution, proof and ledger flags |
| `fc4f38e7a04b4df974b1343f0beb95fa81ddbd90` | `0933f2ffaecc39a57c271de3c822a9b3072b3ddc` |  | main | Tier 3 tetrazine E2E, TS3a and TS4a on GFN2 and UMA (slice 09 C1) |
| `fcc49ad892963db51c820e0916d6eaeb9ec1208f` | `11f02e29d4f2a4241e0a8b635a83061e7bc6d4da` |  | main | Cite the HF-13 guard tests in the v0.7.1 known issue (slice 09 fix 2) |
| `fd0e22cb6a5408783403607172e0af2b0a706b51` | `d81839998511038673d2b08d79cf867da53c9224` |  | main | chore(08-h-relabel): close the audit with the QA proof and the ledger review |
| `fdd2ccfe475ca60b5cc24fb886a94df9bb583325` | `e31fdbb3ebf59a04ec534862b6af9111e9035bcb` |  | main | fix(07-tutorial-docs-verdict): cite the CREST papers in the CREST E2E docs |
| `fdfc0a6a5d5b586ae1e033cb829a2d49233788d8` | `f5e84272d3c831c7f7b658eaa5fcfdc13dfe6ff3` | 2026-12-08: b70445bc8e35 -> fdfc0a6a5d5b | main | chore(04-ru-e2e-phase3): record the build, its proof and the ledger update |
| `fe3a456f1fccb4b9e2e2c46b2d674536879f48a6` | `d0632fa23c03a84ab36ebc781ecd13dc118bd70e` |  | main | chore(04-hessian-route-cartesian): record audit PASS (iteration 1) |
| `fef40a8a9425df7cda5d791fdfe72311c5136337` | `4ccd723e3a4b08e306af60d400d5899e7f345fa2` |  | main | Ordered graft surgery and report helpers (slice 04) |
| `00de077d45bb8a3923c16a34cbe6ae282cb8085a` | `478fec6d9c7014540b67d72759e2e2c1a332192e` |  | local refs | hacf candidate OPR.0.10.4.14 |
| `017c37ffb53f7d6d76ebe5fd7566044296f9680f` | `446de928445807e87a40b0991c1816a25d16f70d` |  | local refs | hacf candidate OPR.0.7.1.5 |
| `021218eafd5f4bcd8c5cb0df929562456d1d07e7` | `a6478f76b3aabdac45f58d207de940ec24b68268` |  | local refs | hacf candidate OPR.0.5.0.1 |
| `02539408db2a440a713d512db6d1a49629922dc3` | `5a415239f6645e1bdffe1a86d3f43987ad77302a` |  | local refs | hacf candidate OPR.0.8.0.12 |
| `02d42f52f5fc6fc1049bc8f165f15ce94c84d638` | `804b5b9092b164baffdd33aea474a9b9500df221` |  | local refs | hacf candidate OPR.0.8.0.16 |
| `0540a02eedae3e208121121604c482e6b740264e` | `d4f45f7a00d7fbf7740f634b80d91b1d6828055e` |  | local refs | hacf candidate OPR.0.7.0.7 |
| `081222376fe0bb35b91dedc80cc230058eb86ca2` | `e6f70bff7bce7156e3c7b23003285b8c53d94ef1` |  | local refs | hacf candidate OPR.0.7.0.13 |
| `0afce043b69ea45d799b359879fe7fd1492c29fa` | `e5bec83f52c5fe5b9a2e177ce4444af3c21d5e0e` |  | local refs | hacf candidate OPR.0.7.0.14 |
| `0df95234849230cf044ab836634e3d82a03347eb` | `7674be3a3e376b7536e8e5a7c9102e06e22e3939` |  | local refs | hacf candidate OPR.0.7.1.6 |
| `0e6eb2dbbadc2d1abbb85466c6ae78e9bb7e3800` | `9dfbff1363db25f60a20ce85c2e11d6c83ba0002` |  | local refs | hacf candidate OPR.0.3.0.10 |
| `14dfb68c03e5cd3361a49186df155c3764b66c15` | `4c54024c5f4f95630247877e04640ebeba6d1417` |  | local refs | hacf candidate OPR.0.10.1.1 |
| `2034c2c1d13f1c23e0709b92ac14b4a3730546aa` | `63710e3b574eb355f8aeb2bc35f4215e8a3afb48` |  | local refs | hacf candidate OPR.0.9.0.12 |
| `2060327e7f3d9a88bd5385d064931f91427f3371` | `8b776c7e008bfb0c09abc3ab6280a8ef0b65a21b` |  | local refs | hacf candidate OPR.0.7.1.1 |
| `23bf598ad5a7f854d5071fcd4b6aac2fd5a66a69` | `305aa995722510da03d1b76425d9150f50dde3e3` |  | local refs | hacf candidate OPR.0.8.0.4 |
| `24b00200ba10afc27059f20db201897be78f885b` | `26e7fb90082a48439a29d91d3c00dc77da0cf4ae` |  | local refs | hacf candidate OPR.0.8.0.20 |
| `2545ba86a54dc3658f5df43374564b2152f5b846` | `784d9d1c3c8ee4c6edcc9b7e4abdc687df31fcf8` |  | local refs | docs(07-verdict): release 0.10.1 files, audit doc fixes and design export |
| `26b938b375b493547babaa8bf3c8d39911aba23a` | `78d0d6a319b32b3e985b12fc7c905f54bd362169` |  | local refs | hacf candidate OPR.0.5.0.7 |
| `2a428f99436e3bd25797933ae2c985ec6586deb4` | `9cf6625117ca85ab8641a49ee21d26a1f744709b` |  | local refs | lore: propose the v0.10.1 literature-value and case-study decisions |
| `2b61ec642fa039c73f19401599b767d7d80f5eb4` | `737356f9c6ff219d67e1d7cb7e844a9eb8a4f793` | 2026-12-08: 12ad504875c3 -> 2b61ec642fa0 | local refs | hacf candidate OPR.0.10.3.5 |
| `2e82d102838238888f3776de8f38bb7722654544` | `d6539790b57fb0f92902e10af9ead32c62d60902` |  | local refs | feat(05-tutorial-case-page): add the CPA tutorial, case E2E and case page |
| `332c143ce8da0a3698e64dbd589646a5ac5ddff7` | `d1a269f7c551dc4132180097cff34228c50cd485` |  | local refs | hacf candidate OPR.0.5.0.14 |
| `351c41182c4c65dd6e1ae066942598c160b876f9` | `a682262168c213a86c93f2307968a5b2fc660be7` |  | local refs | chore(06-case-e2e-phase3): record execution, proof, field notes and ledger flags |
| `35bb804b5077da2cd7e5b1f4c1ae765132fd4edf` | `8a1e1192c1c1abb83979f3dd7796bba82e6ed416` |  | local refs | hacf candidate OPR.0.10.4.7 |
| `363df6f36c83987856bf806f90cffc83d8adbe50` | `dd49ded24de438d42fb9b5fc661721c6cd77a0c1` |  | local refs | hacf candidate OPR.0.9.0.5 |
| `37c1919c9fa9a35b76dad557c3a297f344529a14` | `88ca37e12b8c3258bafdc909530981ef88914052` |  | local refs | hacf candidate OPR.0.8.0.1 |
| `3a4911e543291c2e74891922c11afb0fa86c4418` | `404cf574812d2261b0723598cf436082fd359ba8` |  | local refs | hacf candidate OPR.0.10.5.2 |
| `3a67d2fd3115a6a99bc50a95610d5af8c97d48ba` | `d2f773a3812e8c7a2eda08aa72324de8971bb373` |  | local refs | hacf candidate OPR.0.10.5.7 |
| `3e06fbdcf6ddaaf57bdb067c26c5de3bc5a48b64` | `483b492f481e01af70113b20c9c378718d0500d0` |  | local refs | hacf candidate OPR.0.4.0.3 |
| `3e88d1beb96ce35e9a4b13f6009f578216fb6600` | `f15df09532b69726aa1be15980c68038228d54d0` |  | local refs | chore(03-seeds-window): close the audit with the QA proof and the ledger review |
| `3f5b39c6032f985e1bb7d01ca7b1190621d5693f` | `f5d6168c04cf589b17c1c7c8aa425672a7c2bf84` |  | local refs | chore(02-casestudy): close the audit with the QA proof and the ledger review |
| `3fb3c98dd21d86572739ba6b975cd8ad62c4914d` | `ad4e2a84b3bf7449c456a8cf3fba633019340a9b` |  | local refs | hacf candidate OPR.0.8.0.14 |
| `41e004875487b4a9a1c88fca54073ac3fcd9eb26` | `c9c25bdb15b312e0ab72d7632856318b1742dbeb` | 2026-12-08: 0c363ee42768 -> 41e004875487 | local refs | hacf candidate OPR.0.10.4.4 |
| `45a6df7599d0f08d30ab56912575d7969aa31de8` | `a2cdadaa1e24e9cf84e6020cab05eaf1c76a1687` |  | local refs | spec(06-case-e2e-phase3): apply TJ's early-row confirmations before the heavy run |
| `45cdda18af5da2cf12c423033925866fa6ce942e` | `af3b40a30eca02c5c01a390b97bb5f4cf4d00c98` |  | local refs | hacf candidate OPR.0.7.0.17 |
| `484c70573f4f2ddb58dfb1b67989010fe027c393` | `b674f0ddad7d4f139f9803de938eec9efdaf98a3` |  | local refs | hacf candidate OPR.0.5.0.6 |
| `497d965fe70e31d34e62d9d0cc6884b281cc2a81` | `909f3a1e9cfd7990d5db3e811688203f53a987e0` |  | local refs | hacf candidate OPR.0.4.0.5 |
| `4a246f197a0ea31bbe061a816760142f5d555139` | `f243470980f770d40c4680c91d13cc8cdc935029` |  | local refs | hacf candidate OPR.0.8.0.19 |
| `4c6e150e4a8f49b1da35f98cf9d681a4525465ff` | `9ce232e31d8a379f550063e202c08f0c4656a570` |  | local refs | hacf candidate OPR.0.5.0.2 |
| `5092806097875a7002081922010edfc3524b6627` | `c38936cb9db576fda30aef93f46ce4690e456079` |  | local refs | Promote v0.10.1 CPA case fixtures (TJ's Phase 3) |
| `565ea1bcf86bb92aae837b9c109697a88cf9d230` | `683f7d3b1a4ea3f967c82692524fa8da8a339958` | 2026-12-08: d7d3a79e4e1f -> 565ea1bcf86b | local refs | hacf candidate OPR.0.10.4.8 |
| `5aeb3a7e0dd401ab0d5c6b76cb75bb02f5fcef45` | `fe31845d3ff7de5c1dff240294015ae6102ffb31` |  | local refs | feat(03-seeds-window): add seeds-only search and a per-TS forming window |
| `5b826b5470ca5e88e6b115688ab35879ec8c4b78` | `1834f40b3c86c628c3b711bf9464f2e91e74ce0e` | 2026-12-08: 5e38347e75da -> 5b826b5470ca | local refs | hacf candidate OPR.0.10.4.10 |
| `5d8528f6ff9af5529fffebe75371f15f8cf4f291` | `44b500e0780d95cea2bebdd663dbec187fd4a8f5` |  | local refs | hacf candidate OPR.0.7.0.12 |
| `619860ab95bcce355dd4558005406377936cc8f6` | `8c63d1d9a8da27c46df383b3a46c13a67290626a` |  | local refs | hacf candidate OPR.0.7.1.4 |
| `63723c57c5ea8df5522b4bcede31b05dd51c07ef` | `81289c15964fd7305caefd42c2943f7e377e9f91` |  | local refs | chore(04-cpa-case): close the audit with the QA proof |
| `66afb9ca9f413e52fbc9021646ddf09ff552c163` | `5834c8eebee9f8633b8c0f1ac8259a4a3f6dd1ad` |  | local refs | data(06-case-e2e-phase3): record the confirmation of the CPA literature values |
| `671a747a9e1c55c57489dca95015b12193b8edb1` | `6b0df4f1d3c08b7e5a09f0f4c37f42c112388c51` |  | local refs | chore(02-casestudy): record execution, proof and ledger flags |
| `6a90c574f44d2bcb4dca0035717d24b4515c1073` | `93aa6d1343a8b2e0cc5cf353ae20c92c7a30abf4` |  | local refs | hacf candidate OPR.0.4.0.2 |
| `6cd79ecfa40f078d4efcb5fe4ad140d14ca4e8ff` | `2d8f072ab3c2ae92290ae98f05dd436be19343e2` |  | local refs | feat(04-cpa-case): add the CPA 2-aza-Cope case data, plans and PM record |
| `6d08df1a89aea76e23f755144695e36d7b90c6b0` | `16395eb4517981bfb54b7532b316ecfcfe386439` |  | local refs | hacf candidate OPR.0.7.0.18 |
| `6f86e7358b3084eec219b774d7f02991472e936e` | `3a60ece5427f7c56cead4003218413688a93e412` |  | local refs | hacf candidate OPR.0.9.0.7 |
| `6fad0addfd206dd86bb93cc58f4b1c5e8309e7b7` | `5f79da1750139621822e57ef3c10a84ba740fb60` |  | local refs | spec(release-0.10.1): compile the v0.10.1 mission and seven slices |
| `6fe965d17779bf5af1724d59866745c6a7cf152b` | `adbf6926894a3905dac8e82cf3f6e2711e8b1d19` |  | local refs | docs(06-case-e2e-phase3): add the v0.10.1 acceptance record of the CPA case |
| `729a5c15a376ffec1d3d8ad0d780b4953e6b277b` | `09076b608082375eef09926f29067a11726a2c97` |  | local refs | hacf candidate OPR.0.8.0.7 |
| `76b09e2958011544c72fa87248ae2804ea07419e` | `5e9d1404239ae5bc47e0723d7cc966c7ae0cee52` |  | local refs | hacf candidate OPR.0.7.1.9 |
| `76bbe6f1ed10be47697b06af6de571603807c08d` | `9da106ca9aa6c4bf396e1973e780e9f0ad12d161` |  | local refs | hacf candidate OPR.0.7.0.16 |
| `778bc9f589944fa2f72f687287e0762b4f23963a` | `8fc79cbf5421b002d4c8aef1625892bb45f82b55` |  | local refs | hacf candidate OPR.0.4.0.7 |
| `7898f277bebbb0fddb0088e986d8a3348bcf25d3` | `4f80e0cd10f19500256c804fb4c1231d1e883b9f` |  | local refs | hacf candidate OPR.0.7.0.9 |
| `7a316c402fbe4c3937ba49b79f89a003f022e19f` | `12116016b6146ae3e4a43205c350eeef9389e574` |  | local refs | chore(01-ledger): close the audit with the QA proof and the ledger review |
| `7b55c8db9ba4911acd984727b2330a68e6062ddc` | `a6361fa24bef4ce342f9dadfc9aef886959200ba` |  | local refs | chore(04-cpa-case): record execution, proof, field notes and ledger flags |
| `7bc168af40b30b9698205ad1de33c2260872686b` | `d37d045414024575f19742ff5a1c81e69247db49` |  | local refs | hacf candidate OPR.0.8.0.15 |
| `7be83c05b1fe0961b21bef28644f7b0228a8b746` | `b6502d74e66a7972872d44405d410fcac52a3773` |  | local refs | hacf candidate OPR.0.5.0.4 |
| `7e11cc310eb46d5c521dd474e432ea3286c2e926` | `f1882a5849de52cd15bd9243179823c9db688752` |  | local refs | hacf candidate OPR.0.7.0.6 |
| `802dafea501188fbcb0ebfebb74c3681f1466640` | `d00f68b3713de38f3781bfb6db7f39d283885175` |  | local refs | hacf candidate OPR.0.9.0.4 |
| `80d0796116d72ca4dcbe9145e58ac5f6ce5edbe6` | `f84f51a6f13ec2b3221d6beebd1e7a7a4a17a4af` |  | local refs | hacf candidate OPR.0.10.4.6 |
| `81509ad0fc6e0f1fee2a02df6fa1b9e54a59b22a` | `1d7955940d204d99642d55034c1e59057f2a4b4a` |  | local refs | hacf candidate OPR.0.8.0.11 |
| `850888acbad733f4d3fd096fe760aea757db68a6` | `c63a663808639c380126140a90c8d362dace43bd` |  | local refs | hacf candidate OPR.0.10.4.15 |
| `862fa286ed2afb6068365d19092eec5b4f54642b` | `01988c3833300237105632306f090332c4214f47` |  | local refs | hacf candidate OPR.0.8.0.9 |
| `86d711670d83c2f31cce883656c2a17bee8621d5` | `f32178fd7855abcebd214e972a2ab5992d800a43` |  | local refs | hacf candidate OPR.0.9.0.11 |
| `879594506d71171fc71073eed42e54b9a322034e` | `4deaceafa0e9aad9a4d3f5181e48a3bc1304f3ca` |  | local refs | hacf candidate OPR.0.8.0.2 |
| `87c02c85234538436ed1644f7cc9c01be25e2437` | `16f7c61b207c258a10056657fdd5574908b62f56` |  | local refs | feat(02-casestudy): add the case-study harness, its CLI and the policy |
| `88ed4d7ea159a99b8c70381f667ccba3db787dd0` | `ea58207f18b380e1fa954a076e54aa30e2ba93e7` |  | local refs | hacf candidate OPR.0.7.0.3 |
| `89d343e0e07e9548b49b493cae97df8ea0e8b17b` | `92a146ac6c7040469c4cb0383eb17feb35bd4090` |  | local refs | chore(01-ledger): drop the ledger file from five nodes' files |
| `8ad7883ff6b73180c91f5535d23ce317a498c4f2` | `151c74c8a204f138e83ab41d9fffe49230c44329` |  | local refs | test(06-case-e2e-phase3): add the v0.10.1 case candidate outputs |
| `928fd524789f4348cc6ef730fe79f670a5d85d20` | `6aa97709c8ebcc9173451ffae217a9dad70cf96f` |  | local refs | hacf candidate OPR.0.4.0.8 |
| `9ce26c6c3cf9c5dbd41eaf478a2dda513e454646` | `7ca32d38e0c54a5351688420c4e784736be57688` |  | local refs | hacf candidate OPR.0.7.0.11 |
| `9d4602f6b397e8bf401be9da4e9a1e278c829851` | `1fac8fcfcba481586a717aea4cf3b87f6887cf69` |  | local refs | hacf candidate OPR.0.10.0.7 |
| `9f99d5652c45ce8b8ff6a5834ac466fa5e65280a` | `2fab0aa8849712ff480428416625b395b80b1078` |  | local refs | chore(02-casestudy): record the contract block before execution |
| `9fa3b45c0a1550bace8486d2fc80d9c27623482f` | `a008c5c2ddfc0f22d7b3bb8c47bbb623d3f96eb6` |  | local refs | chore(01-ledger): record execution, proof and ledger flags |
| `a35ef2c904ce683cc2def242ca06c7a3a8c1a11c` | `23f482592f78541c0c3fcf1be9ecd96e0be9b819` |  | local refs | hacf candidate OPR.0.10.0.5 |
| `a3d2ae3b1350751256b5b96dbe42358137b5a748` | `78a30523c3e8688bce6e0536ea6c3a9b2f3768eb` | 2026-12-08: 9665dcb8ad3b -> a3d2ae3b1350 | local refs | hacf candidate OPR.0.10.4.11 |
| `a65357b571b09be0373d5775ab9b57b490078672` | `ac40ce504d6ab352e44cdcffc383f6aa49e99e2a` |  | local refs | hacf candidate OPR.0.8.0.17 |
| `a78690b7c616c5bf892b21a89bd1df681d55e910` | `b96c0338093c6a60a27a93fe85832cc43ea67d4b` |  | local refs | hacf candidate OPR.0.10.1.3 |
| `a87741607ca81c6e96388337e0b80ef9b548c154` | `8313614f2bc2728bbe346e3a3ae7650b945ecb1f` |  | local refs | hacf candidate OPR.0.7.0.2 |
| `ab1771ba77abf808d5f002013f09d7ba2c785a50` | `140508b0aa2acadb47a172fed080e29d1e6400f7` | 2026-12-08: 8f1f017a3e5f -> ab1771ba77ab | local refs | hacf candidate OPR.0.10.2.3 |
| `ab823860de7945dc6a5175c90797037c0fc7e0e0` | `ea46d00d6d6c15462a5bcccb2ef88a0cf6ce3649` |  | local refs | hacf candidate OPR.0.7.0.10 |
| `ad46e6e68ea4c5cab638f1af9daabd6051ad88a1` | `5dd2b66e85c1f22c5083f002e77601bbf8ffaa08` |  | local refs | chore(07-verdict): record execution, proof, field notes and ledger flags |
| `ad84b2f1d03889d0118d9a8a392e75f8fe800483` | `373a2ed571beb9dea7a760443e66d2b19a43c5dc` |  | local refs | hacf candidate OPR.0.8.0.10 |
| `b1fe0f7fa57b1698f386be7bf87eb1ba2e076492` | `ce39330268457678dc2ef8217f39bac7f31bfce2` |  | local refs | spec(release-0.10.1): amend the case contracts so slice 02 can build (A1) |
| `b2b0e070491a6f17fc909e39a4938bd4d05df28a` | `1e5c5602be88da16db7beefa7b8585b352ae2d98` |  | local refs | hacf candidate OPR.0.7.1.8 |
| `b50e86715e616dfb1954e6f4e53a4430392aaff9` | `94b6701239408c26941d3ecedc01cdc6a27381d0` |  | local refs | hacf candidate OPR.0.5.0.15 |
| `b5d491cc80fef28e2dc36b0edab72ec39dc7fef9` | `5d1be21b93d55c9de1e6ea13becc063ca117be51` |  | local refs | hacf candidate OPR.0.7.1.2 |
| `b8e7b197d6323e464c8d52fa67b007de0d9799eb` | `0ed521b62681251fb2d70dbea278844598c818ed` |  | local refs | hacf candidate OPR.0.7.0.5 |
| `bad362cd1f8d2eaee2e31337c2e57b3ee48746ec` | `57db6d71f06e42c0923f1ef2512be220913fa3f5` |  | local refs | feat(06-case-e2e-phase3): add the fail-closed case acceptance recorder |
| `bba20b6c71b39a4bbd528da186e04e6d14d651e8` | `939db52ef3bc1d0948372ac65594f47053ba8df2` |  | local refs | hacf candidate OPR.0.10.5.3 |
| `bf029bb52dabae161b74e7c1a8a33043dd48bb1d` | `e98a752d76fe45c233a9f66b83457a493f16492e` |  | local refs | spec(05-tutorial-case-page): make the review export honour the per-TS forming window |
| `c426e0cfd2c40ee7a5d11a83170d89b5c2d3df5d` | `74c35e5432b3a7fd985294c7214f6181b9c07df8` |  | local refs | hacf candidate OPR.0.8.0.8 |
| `c485ddba9a68513aea9449f1c61dfc562a9202ef` | `1b2beab9c6fa1df6a008ae432b87b708d980ebe8` |  | local refs | hacf candidate OPR.0.7.0.8 |
| `c63e8e31c077bb8270984bf2796ba6f6e78b0bd2` | `a3a7aaebac0624588f52b2f653371695fb8cf128` |  | local refs | docs(release-0.10.1): record the PM2b measurements for slice 04 |
| `c81ebad4cccff9430d8debbfb1456e2a64616404` | `3273316e5e1c33705e7b3e2bb7875b70bcafbc18` |  | local refs | chore(05-tutorial-case-page): close the audit with the QA proof and ledger review |
| `c8c8165316c9087c9e6d7fbebeb6d594b7f2ebd6` | `60036b77461ffadb61284d58a5fe1bc80d03b078` |  | local refs | hacf candidate OPR.0.5.0.5 |
| `ca92a5468bc3a68c5b51fa17846b51271a324016` | `498b62bd8f310f2d7a7c2b97434f42988444398d` | 2026-12-08: a020444558de -> ca92a5468bc3 | local refs | hacf candidate OPR.0.10.4.5 |
| `d1745f578f5c96f21566cdebd57431d000cd0bf0` | `f1d35638d36fc0cd9923ebd00d2e2e85131af5c2` |  | local refs | hacf candidate OPR.0.8.0.5 |
| `d1d777f635dd03bc009e25cfde9f4be979eb9304` | `34cc109d07df8ffc583869ef0c9193c875af3361` |  | local refs | chore(03-seeds-window): record execution, proof and ledger flags |
| `d2465d657673459396943a81f5f2b0ee8effb8e3` | `5f94741db7e739f46db9efb213f5e074006702d8` |  | local refs | hacf candidate OPR.0.3.0.8 |
| `d49e024b90299bc1e70030529e794fb8362448c6` | `f3379211d797efc71c3a07544e8af195b91bfaf8` |  | local refs | hacf candidate OPR.0.3.0.12 |
| `d7cc14dd6fa683ca23e2d259eb7b80fc33f3a962` | `1c8264945bbf29e245018292bc50896b3a7ae9df` |  | local refs | chore(05-tutorial-case-page): record execution, proof, field notes and ledger flags |
| `d9c5e2af14850b27c9c861c3c84a8a7813b1fdb6` | `fb554a854cabc1877346fd252a41e96953f90480` |  | local refs | hacf candidate OPR.0.7.1.7 |
| `d9f3d9e29e7fc7ef55fce394eee83a7d32d51298` | `b0030d8e4d20c2fd6fe51038005e5bd7b31b240e` |  | local refs | hacf candidate OPR.0.4.0.1 |
| `dc1b324aaefd97809eabd61ad75c0d766de9e253` | `027899cf498a7310f05b8fc24443b365c3fa55fd` |  | local refs | docs(07-verdict): add the v0.10.1 verdict |
| `de45c71f6b147161614afd31d505112d853044f5` | `307735de84047544b66c1c49e64023f91e3d3cfd` |  | local refs | hacf candidate OPR.0.5.0.3 |
| `e26b90d5a582c2010a570d8ba1d4a580568e1337` | `6a967813cea8b850f7f4f54002b578d6d8d04628` |  | local refs | hacf candidate OPR.0.7.1.3 |
| `e2d0cdcc7fc1fc16cc452392375c6b9321e01bd2` | `0f23219d00d682b7840d2b1282c9887e6d049559` |  | local refs | hacf candidate OPR.0.7.0.1 |
| `e63c4a30b311d0727737f12b463a0bc1db8af4c5` | `a7689051c34713603d047ed07bd4fdb8af22137c` |  | local refs | hacf candidate OPR.0.3.0.9 |
| `e70c8e97ff3c65c041ead8548de3cfceb4f7fb18` | `f16b2b4bffcb1ce27defddf316a5fdab793b500c` |  | local refs | hacf candidate OPR.0.8.0.3 |
| `e9148669397351cf07e263ea1b6a5851f2ad3e5e` | `1bb963055f34ae5709ba99d2127b9f8c6066ef5c` |  | local refs | hacf candidate OPR.0.7.0.4 |
| `eb7c0bf099ab7fecb2db6668ae2d12f1cc31b6d1` | `30c3584541a5aa659c040bb4ccb366b1a0202b6d` |  | local refs | hacf candidate OPR.0.4.0.6 |
| `edfb9dd840a16bcb6c63876197d6a47616f8148b` | `1ec01b710903a2782009b41161aa81f1938b713c` |  | local refs | hacf candidate OPR.0.7.0.15 |
| `ef14f8dcdbe9c0695ee169d87da7bf8726a48443` | `7d7ac44078d4607fb3b75dbb7bd306c40f1e34ed` |  | local refs | hacf candidate OPR.0.4.0.4 |
| `f35df3c7721615b91a733ea32f6ed5672926771e` | `9cdd7d50e44166fc75a26d40b140584ea6c81be4` |  | local refs | docs(07-verdict): list Wang 2020 in README References |
| `f4249e4fbf7ad97de0e4c6750b8802df216a669a` | `443bf9b3f4377993db4cc05fe20320ace3014e77` |  | local refs | hacf candidate OPR.0.10.5.1 |
| `f46f29f8741e37e243d6a1715a5327015743ccb8` | `36cd986943301f15662fbd25c37ce8d986ec37ea` |  | local refs | hacf candidate OPR.0.8.0.21 |
| `f5d87a22a570a2ee76dff660c666119ad79854f0` | `7c2da3534d6b26db921c1db26f2543f0db3b46a7` |  | local refs | hacf candidate OPR.0.8.0.6 |
| `f639a6258f24f48544aa2ce2e22cc9ac52b70502` | `a300090e0e067d0698e331b7445d9c16a1689c6a` |  | local refs | hacf candidate OPR.0.10.4.13 |
| `fc22015c7f1968c62b32860e9d6a9b58e15e979c` | `e606930e6af3e3b8a749ce5d2841ce13ee268cb8` |  | local refs | hacf candidate OPR.0.8.0.18 |
| `fd5559f402834b9dc1691e08d77d28349b2adbea` | `b7895747ad4d0df4b77fd2fc8843d8ca4eb1023c` |  | local refs | hacf candidate OPR.0.8.0.13 |
