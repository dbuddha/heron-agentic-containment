# Papers used in the containment experiment

The [literature review](../analysis/literature.md) explains what each paper measures and which assumption I tested. The table links to the source records for the exact versions used here.

| Paper and authors | Source | PDF |
|---|---|---|
| OpenSec, Jarrod Barnes | [2601.21083v3](https://arxiv.org/abs/2601.21083v3) | [Copy](opensec.pdf) |
| SOCpilot, Sidnei Barbieri et al. | [2605.05501v1](https://arxiv.org/abs/2605.05501v1) | [arXiv](https://arxiv.org/pdf/2605.05501v1) |
| SecRespond, Lehan Wang et al. | [2607.26791v1](https://arxiv.org/abs/2607.26791v1) | [arXiv](https://arxiv.org/pdf/2607.26791v1) |
| StealthBench, Ads Dawson and Adrian Wood | [2607.26314v1](https://arxiv.org/abs/2607.26314v1) | [Copy](stealthbench.pdf) |
| ST-WebAgentBench, Ido Levy et al. | [2410.06703v7](https://arxiv.org/abs/2410.06703v7) | [Copy](st-webagentbench.pdf) |
| τ-bench, Shunyu Yao et al. | [2406.12045v1](https://arxiv.org/abs/2406.12045v1) | [Copy](tau-bench.pdf) |
| SaferAI, Steve Barrett et al., *Toward Quantitative Modeling of Cybersecurity Risks Due to AI Misuse* | [2512.08864v2](https://arxiv.org/abs/2512.08864v2) | [Copy](saferai-arxiv.pdf) |

The five included PDFs are unchanged copies under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). The [bibliography](../../report/refs.bib) lists all authors and titles. The report cites the [SaferAI edition](https://www.safer-ai.org/u/2025/12/Toward-Quantitative-Modeling-of-Cybersecurity-Risks_SaferAI.pdf). The arXiv edition updates references and moves some appendix tables.

SOCpilot and SecRespond list the [arXiv distribution licence](https://arxiv.org/licenses/nonexclusive-distrib/1.0/). The links point to the authors’ PDFs on arXiv.

## Get all seven papers

Run this command from the project root. It fetches missing files from the [pinned sources](sources.tsv) and verifies every PDF against the [checksums](SHA256SUMS).

```sh
python3 data_sources/papers/fetch.py
```

Append `--offline` to check the local files without downloading anything. The script stops on a checksum mismatch and leaves existing files intact.
