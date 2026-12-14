A seeds-only transition-state ensemble builds no automorphism (relabelling) table, so it can never fail `dedup_capped`: nothing is compared with its seed. Every sampled ensemble builds the table where it did before (after the seed's face checks, before CREST and sampling), so a capped graph still fails `dedup_capped` before any sampling. The cap (`max_automorphisms`, default 100000) is unchanged.

Context: v0.10.2 was planned with no `src/` change except the version. Its NHC heavy run stopped both TS nodes `dedup_capped` (1,990,656 H-included automorphisms against 100,000) after converged, checked seeds. TJ chose the small product fix (Q-H1 B, 2026-12-05) over raising the cap, which would have held about 1.7 GB of permutations on a 386 MiB memory margin.

Why not build lazily at the first comparison: under a sampler, `search_ts_samples` builds its own table on a graph without the forming bonds (at least as many automorphisms) and raises `DedupCappedError`, which the ensemble does not catch there; deferring the ensemble's build would turn today's recorded `dedup_capped` outcome into an uncaught error.

Left for v0.11.0: heavy-atom-only permutations for large non-metal graphs (a sampled ensemble of a 100+-atom TS still needs them), and that latent uncaught raise in the sampler.
