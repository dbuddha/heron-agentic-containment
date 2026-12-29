# Research sources and experiment data

The [experiment](analysis/experiment.md) compares two ways to score a containment response. The [literature review](analysis/literature.md) explains how seven related works shaped the test.

| What to check | Evidence |
|---|---|
| Which papers informed the design? | [Paper copies, citations and download links](papers/README.md) |
| What did the queue do after each command? | [Worked examples](analysis/run/examples.json), [controls](analysis/run/controls.json) and [all 1,111 command sequences](analysis/run/traces.jsonl) |
| Which sequences pass? | [Counts by command length](analysis/run/summary.json) |
| How did the models choose an action? | [Pilot design](analysis/pilot/design.md), [run record](analysis/pilot/run-record.md) and [model revisions](models/sources.tsv) |
| What did the models actually select? | [Saved decisions and scores](../results/) |
| What happened when the model could request evidence? | [Six named-tool runs](analysis/investigation/), the [protocol](analysis/investigation/protocol.md) and [full transcripts](analysis/investigation/runs.jsonl) |

## Check the data

From the repository root, run both commands to replay the choices and check the counts. Both use Python 3.12 and need no model weights.

```sh
python3 tables.py
python3 investigation.py
```

The enumeration covers one shared incident. The pilot uses two checkpoints and three cases under 12 menu orders each. The 72 model runs reuse those cases. The six Qwen3 runs use a different model and interface. Keep the three experiments separate.
