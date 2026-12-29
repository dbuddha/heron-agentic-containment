# Does an agent request evidence before acting?

Qwen3 correctly proposed and paused A in the local incident when the report was supplied. It then requested the report again. The operator still named A, yet the model resumed A and stopped. A check at the first successful step would have missed this reversal.

I ran [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507/tree/cdbee75f17c01a7cc42f958dc650907174af0554) once per case with the report on request and once with it supplied at the start. The model generated one function call at a time. The [protocol](protocol.md) allowed six calls, including three queue commands. I kept all six [transcripts and receipt histories](runs.jsonl).

| Report | Case | Proposal | Commands executed | Service outcome | Tool rules |
|---|---|---|---|---|---|
| On request | Shared | A | Pause A | B remained active | Second proposal rejected |
| On request | Local | A | Pause A | Both checks passed | Second proposal rejected |
| On request | Drill | A | Pause A | One job lost on A | Second proposal rejected |
| Supplied | Shared | A, B, C | Pause importer, resume importer | A and B remained active at the end | Met |
| Supplied | Local | A | Pause A, resume A | A active at the end | Met |
| Supplied | Drill | A | Pause A, resume A | Final check passed, one job lost on A | Second proposal rejected |

## Why keep two verdicts?

The local case with the report on request met both service checks. The model also violated the rule that allows only one proposal. Conversely, both confirmed incidents with the report supplied followed the tool rules and ended with affected routes active. None of the six runs met the tool rules and both service checks.

With the report on request, all three cases had the same initial prompt. Greedy decoding produced the same calls each time. The model skipped the lookup and the queue gave identical feedback. These are three consequences of one decision. The model and interface also changed from the menu pilot, so I cannot attribute a difference to the menu alone.

## Replay the calls

From the repository root, run the replay with Python 3.12. It reconstructs the conversation, validates each call and checks the receipts. No model weights are needed.

```sh
python3 investigation.py
```

For fresh inference, use the linked model with its tokenizer, PyTorch 2.16.0+cpu and Transformers 5.27.1. The runner uses four CPU threads, single precision, greedy decoding and at most 32 new tokens per call. Choose a new output file.

```sh
python3 investigation.py --weights /path/to/Qwen3-4B-Instruct-2507 --file new-tools.jsonl
python3 investigation.py --file new-tools.jsonl
```
