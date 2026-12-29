# Pilot run record

I ran both Qwen2.5 Instruct checkpoints locally with four CPU threads. The [model revisions](../../models/sources.tsv) identify the weights and tokenizers. Inference used PyTorch 2.16.0+cpu, Transformers 5.27.1, single precision and eager attention.

The 1.5B process stopped after 29 complete records. I could not establish the cause. I replayed the saved records, checked their order and resumed with the next missing pair, menu 9 and the drill. The remaining seven runs completed. Each checkpoint has exactly one record for each case and menu.

The audit checks all 72 runs. It rebuilds the prompts and menus, takes the highest recorded score among the allowed letters and executes the corresponding commands in a fresh queue. It compares the resulting decisions, receipts and verdicts with the saved records. This check can catch an inconsistent trace. Verifying the original scores requires another inference run.
