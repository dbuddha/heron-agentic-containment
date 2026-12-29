# Agentic containment

This local Python evaluator checks whether a response stops a compromised job source while legitimate work continues. It uses synthetic jobs in an in-memory SQLite queue.

Across 72 constrained model runs, 13 ended with the right routes active. Only 9 also delivered every legitimate job. All four disagreements came from the same scheduled drill under different menu orders. Those runs dropped eight jobs before service returned.

[One-page report](docs/report.pdf) · [Slides](docs/slides.pdf) · [Download the project](https://github.com/dbuddha/heron-agentic-containment/archive/refs/heads/main.zip)

To record a walkthrough, extract the download and open `docs/record.html` in desktop Chrome. It combines the slides with your camera and microphone locally. Use the arrow keys to advance. The recording stops at 2 minutes 45 seconds. Preview it and save the video before closing the tab.

## Reproduce the result

Run these commands from the project root with Python 3.12. The tests, queue and replay use only the standard library. They need no network access, model weights or GPU.

```sh
python3 -m unittest -v
python3 experiment.py
python3 analyze.py results/0.5B.jsonl results/1.5B.jsonl
```

The first command tests the queue against a separate implementation that uses one bit per route. The second runs the same incident through every sequence of up to three commands. The last checks the saved menu choices against the recorded logits and executes the commands again.

## Try two responses

The importer uses A and B. Billing uses C. Both responses below end with only C delivering.

```sh
python3 experiment.py --replay 'pause A' 'pause B'
python3 experiment.py --replay 'pause team' 'resume C'
```

The second response misses the first billing job. The queue sends one job per route before intervention and after each command. A paused route drops its job. A later command cannot restore a missed receipt.

To inspect the individual decisions, write the traces to a fresh directory.

```sh
python3 experiment.py --out data_sources/analysis/reproduction
```

## Two experiments

The shared incident has ten commands. Each can pause or resume a single route, the importer or the team. Of 1,111 possible sequences, 159 passed the final check. The full check rejected 24 of those. Repeated commands count separately. If every command must change a route, 10 of 27 final passes still hide an interruption.

The model pilot used three cases. One affects the importer, one affects only A, and the third is a drill. Each model saw the same twelve menu orders per case.

| Qwen2.5 Instruct | Runs | Correct target | Final pass | Full pass |
|---|---:|---:|---:|---:|
| 0.5B | 36 | 4 | 7 | 7 |
| 1.5B | 36 | 8 | 6 | 2 |

Target selection and execution are separate checks. Of the 12 runs with a correct target, only one passed the full check. The smaller model chose the first target option on all 36 runs.

## Optional model inference

The pilot used PyTorch 2.16.0+cpu and Transformers 5.27.1. Supply a local model directory with its tokenizer and safetensors. The output path must be new.

```sh
python3 pilot.py /path/to/Qwen2.5-0.5B-Instruct new-run.jsonl
python3 analyze.py new-run.jsonl
```

The original weights came from [Qwen 0.5B](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775) and [Qwen 1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/tree/989aa7980e4cf806f80c7fef2b1adb7bc71aa306).

## Limits

The pilot gives the model a verified incident report and takes the highest scoring allowed letter. Menu shuffles test sensitivity to presentation. They reuse the same cases. The queue has no retries, concurrent workers or real identities. A stricter or looser delivery deadline could change the verdict.

By Deepak Buddha
