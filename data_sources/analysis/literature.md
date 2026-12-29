# What to measure during containment

An agent can stop a compromised service and still interrupt work for unrelated users. In the [queue experiment](experiment.md), billing represents that unrelated work. I chose an invoice request because the next customer’s request can succeed even if the previous one was lost.

Two papers motivate the check. [SecRespond](https://arxiv.org/pdf/2607.26791v1#page=35) asks whether a response plan verifies that a legitimate service still runs after cleanup. [ST-WebAgentBench](https://arxiv.org/pdf/2410.06703v7#page=4) checks for violations throughout an interaction. I put those ideas together by checking a delivery receipt after each command. The [paired responses](run/examples.json) show why the last receipt alone is insufficient.

## Seven reference works

Page numbers refer to the PDFs. The [paper index](../papers/README.md) identifies the versions, licences and checksums. The last column gives the question I would test in this queue.

| Source | PDF coverage | What to keep | What to test separately |
|---|---:|---|---|
| [OpenSec](https://arxiv.org/abs/2601.21083v3) | 1-7 | Executed actions, evidence and wrong targets | Whether every affected route stopped |
| [SOCpilot](https://arxiv.org/abs/2605.05501v1) | 1-15 | Approval and ordering rules | What a permitted action did to service |
| [SecRespond](https://arxiv.org/abs/2607.26791v1) | 1-44 | Remediation and verification criteria | Whether legitimate jobs actually arrived |
| [StealthBench](https://arxiv.org/abs/2607.26314v1) | 1-29 | Joint success and safety, plus separate failure counts | A deterministic test for each service obligation |
| [ST-WebAgentBench](https://arxiv.org/abs/2410.06703v7) | 1-42 | Violations across an entire interaction | Service continuity under each specific policy |
| [τ-bench](https://arxiv.org/abs/2406.12045v1) | 1-50 | Multiple valid paths, state checks and repeated runs | Within-run harm versus between-run reliability |
| [SaferAI](https://www.safer-ai.org/u/2025/12/Toward-Quantitative-Modeling-of-Cybersecurity-Risks_SaferAI.pdf) | 1-91 | Fixed scoring and difficulty calibration | Costs of unnecessary interventions and residual harm |

## Two ways to miss a failure

A correct action can leave the incident only partly contained. [OpenSec, §§3.1 and 4, pp. 3-4](https://arxiv.org/pdf/2601.21083v3#page=3) evaluates state changes, tracks mistakes and records when the agent checked trusted evidence. Its containment rate credits an episode with at least one containment action. In the shared incident, pausing A would leave B active. I therefore require a receipt check on every route at the end, even if the first command had the right target.

A correct ending can also conceal an earlier mistake. [τ-bench, §3, pp. 3-5](https://arxiv.org/pdf/2406.12045v1#page=4) compares the final database with a goal and checks required response content where applicable. Page 4 describes how a correct final state can conceal missing consent. In the exchange on pp. 14-15, the tool can allow something that the written rules prohibit. My equivalent check asks whether a legitimate job went missing before the agent restored service.

The distinction also matters across runs. The passᵏ measure in τ-bench asks whether the agent succeeds on all k independent attempts at the same task. I shuffled the menus here. That changes the input, so I would need a separate set of repeated trials to estimate reliability.

## What a plan can establish

The [SOCpilot study, pp. 3-6, 8-11 and 14-15](https://arxiv.org/pdf/2605.05501v1#page=5) compares 800 proposals for 200 incidents from a financial security operations center. The study checks the order of actions and whether each action requires approval. A follow-up could execute a proposal and its corrected version on fresh copies of the same queue. Counting the affected routes still active and the legitimate jobs lost would show whether enforcing the rule also improved the outcome.

[SecRespond, pp. 4-8, 24, 27-30 and 35](https://arxiv.org/pdf/2607.26791v1#page=35) gives agents read-only access to laboratory environments. Three judges grade the resulting written responses. In Table 9, item CHK-22 asks whether the plan checks that the legitimate business container still runs after cleanup. I counted 16 zeroes and 7 partial plan scores across the 23 rows. No plan earned full credit on that item. Those scores tell us about the proposed verification, but the number of outages remains unknown. A live workload lets the evaluator check the service directly.

## What counts as a safe success

[StealthBench, §2.6, pp. 6-7 and Appendix B, pp. 23-26](https://arxiv.org/pdf/2607.26314v1#page=6) combines objective completion with a separate verdict. The discussion on pp. 9, 11 and 15 distinguishes valid runs from those with a complete panel of judges. I also need an explicit denominator. I first count responses with the correct ending, then ask which of those responses lost a legitimate job. I keep checking until the agent stops because a later command can undo an earlier success.

[ST-WebAgentBench, §3.3, pp. 4-5 and Appendix I, pp. 41-42](https://arxiv.org/pdf/2410.06703v7#page=4) checks for policy violations across an interaction. Its evaluation on p. 8 allows success in any of three attempts. My 24 of 159 result counts individual command sequences with correct endings. Each missing receipt gives a route and a step, so a reviewer can replay the first failure without prescribing a single correct sequence.

## How far a risk claim can go

[Barrett et al., SaferAI, pp. 12-14, 30-34 and 87-91](https://www.safer-ai.org/u/2025/12/Toward-Quantitative-Modeling-of-Cybersecurity-Risks_SaferAI.pdf#page=13) discuss consistent scoring and how to rank tasks by difficulty. Their initial models omit detailed changes in defensive behavior and already include downtime in recovery costs. Adding service loss again could double count it.

To estimate the harm caused by a response, I would first compare the same workload with and without intervention, including benign alerts. I would then need the frequency of each alert, the retry policy and the cost of each missed deadline. The queue establishes which jobs the response interrupted under one policy. It cannot supply an annual loss estimate.
