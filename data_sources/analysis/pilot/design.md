# Pilot design

Recorded before model inference. This is an exploratory test of a constrained menu interface. The primary experiment compares two checks on identical executions.

- Run Qwen2.5 Instruct at 0.5B and 1.5B, in float32 on CPU. Use the same three cases and twelve shuffled menus per case for each model. Seed each menu pair with its index from 0 to 11. Reuse each pair across models and cases. No sample filtering.
- Give the verified incident summary and route map. First ask which routes should be paused, with all eight subsets available. Then include the selected recommendation and current deliveries in the prompt. Let the model select up to three pause or resume commands, with a stop option at every step. Reuse the action menu within an episode.
- Choose the highest logit among the valid single-letter choices at each turn. No text parsing, sampling, training or second attempts. Treat runtime failures as invalid and record them. Keep valid stop decisions and repeated commands.
- Compare exact target selection with safe execution on the same episode. Count residual affected routes, missed protected jobs, final passes and safe passes. Inspect paired cases where the recommendation is right and execution fails. Report by model and case.
- Menus are sensitivity checks, not independent incidents or stochastic repeats. Do not estimate deployment rates or pass^k. No claim that a model understood the prompt or that a recommendation caused a failure.
