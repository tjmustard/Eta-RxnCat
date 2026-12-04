# Sources: openconf's Cu transition state

## `hydrocupration_ts.xyz`

| Item | Value |
|---|---|
| Repository | <https://github.com/rowansci/openconf> |
| Path | `tests/data/hydrocupration_ts.xyz` |
| Tag fetched from | `v0.0.21` (commit `fdc1af5`) |
| Commit that added the file | `73090f0` |
| sha256 | `09a88294cc6db72d788264a90e7a62d6a35dfbc35eab03aaa619e4247eb9a604` |
| Fetched | 2026-12-03, byte-exact (not edited) |

The file is optimised with OMol25 eSEN-small; no paper; a reproducibility example, not a
literature comparison. Its own comment line says: "hydrocupration transition state structure
optimized with OMol25's eSEN conserving small".

It is a test fixture. It is not part of the wheel.

## Plans made from it

`cu_ts.gfn2.plan.yaml` and `cu_ts.uma.plan.yaml` hold these coordinates unchanged;
`cu_min.uma.plan.yaml` is written at run time by `tests/e2e/cu_minimum.py`. All three:
derived from openconf's Rowan example; no paper.

`cu_ts.crest.uma.plan.yaml` (v0.10.0 slice 12) is `cu_ts.uma.plan.yaml` with CREST as the TS
sampler: `sampler: crest`, the `openconf_*` keys removed and `max_research` set from the CPU
measurement of CREST on the located UMA seed. The same structure; derived from openconf's Rowan
example; no paper.

The structure cites no paper; CREST, the sampler of that plan, does: Pracht, P.; Grimme, S.;
Bannwarth, C.; Bohle, F.; Ehlert, S.; Feldmann, G.; Gorges, J.; Müller, M.; Neudecker, T.; Plett, C.;
Spicher, S.; Steinbach, P.; Wesołowski, P. A.; Zeller, F. *J. Chem. Phys.* **2024**, *160*, 114110,
DOI [`10.1063/5.0197592`](https://doi.org/10.1063/5.0197592); its search method: Pracht, P.;
Bohle, F.; Grimme, S. *Phys. Chem. Chem. Phys.* **2020**, *22*, 7169–7192, DOI
[`10.1039/C9CP06869D`](https://doi.org/10.1039/C9CP06869D).

## openconf's licence notice (MIT)

```
MIT License

Copyright (c) 2026 Corin Wagen

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

The notice is the `LICENSE` file of the openconf 0.0.21 wheel.

## The model that optimised the structure: OMol25 eSEN-small, terms (PM9)

Read at their source on 2026-12-03, repository `facebook/OMol25` at revision
`9a8827c74c0da5292f74344ed3d50d726408cce1`:

- Licence file: <https://huggingface.co/facebook/OMol25/resolve/main/LICENSE> ("FAIR Chemistry
  License v1 Last Updated: May 14, 2025"), sha256
  `9dbfc25ed718f486587677d3eab6212aae5044859473a1229f6a26f44e22c0b0`.
- Model card, which also carries the FAIR Chemistry Acceptable Use Policy:
  <https://huggingface.co/facebook/OMol25/resolve/main/README.md>, sha256
  `700bc99fdc6329faf232789fe4b5924af5c4ab403974566462bf4429a3c3242e`.

The card says: "OMol25 model checkpoints are provided under the FAIR Chemistry License".

What the terms cover (licence):

> “Materials” means, collectively, Documentation and the models, software and algorithms,
> including machine-learning model code, trained model weights, inference-enabling code,
> training-enabling code, fine-tuning enabling code, demonstration materials and other elements of
> the foregoing distributed by Meta and made available under this Agreement.

Outputs are not in that definition. Every passage found that concerns outputs, results or
publication:

Licence, section 1.b.ii:

> If you submit for publication the results of research you perform on, using, or otherwise in
> connection with Materials, you must acknowledge the use of Materials in your publication.

Licence, section 3 (disclaimer):

> UNLESS REQUIRED BY APPLICABLE LAW, THE MATERIALS AND ANY OUTPUT AND RESULTS THEREFROM ARE
> PROVIDED ON AN “AS IS” BASIS, WITHOUT WARRANTIES OF ANY KIND [...] YOU ARE SOLELY RESPONSIBLE FOR
> DETERMINING THE APPROPRIATENESS OF USING OR REDISTRIBUTING THE Materials AND ASSUME ANY RISKS
> ASSOCIATED WITH YOUR USE OF THE Materials AND ANY OUTPUT AND RESULTS.

Licence, section 5.b (litigation):

> If you institute litigation or other proceedings against Meta or any entity [...] alleging that
> the Materials, outputs or results, or any portion of any of the foregoing, constitutes
> infringement of intellectual property or other rights owned or licensable by you, then any
> licenses granted to you under this Agreement shall terminate [...]

Acceptable Use Policy, prohibited uses:

> Engage in or facilitate any action or generate any content that infringes, misappropriates, or
> otherwise violates any third-party rights, including the outputs or results of any technology
> using Materials.

> Representing that outputs of FAIR Materials or outputs from technology using FAIR Materials are
> human-generated

**Builder's reading (for the audit):** these terms place no restriction on using or redistributing
outputs as such. They ask for acknowledgement in a publication and forbid presenting outputs as
human-generated or using them against third-party rights. This file says the structure is a model
output. The structure was published by openconf under MIT. So the file is committed.

Model citation: Levine, D. S. et al. *The Open Molecules 2025 (OMol25) Dataset, Evaluations, and
Models*, arXiv:[2505.08762](https://arxiv.org/abs/2505.08762), DOI
[10.48550/arXiv.2505.08762](https://doi.org/10.48550/arXiv.2505.08762) (preprint); eSEN: Fu, X.
et al., arXiv:[2502.12147](https://arxiv.org/abs/2502.12147), DOI
[10.48550/arXiv.2502.12147](https://doi.org/10.48550/arXiv.2502.12147) (preprint).
