# Does an agent request evidence before acting?

I added this follow-up after the menu pilot. Every case starts with the same alert. I will run Qwen3-4B-Instruct-2507 once per case with the report available on request, then once per case with the report visible from the start. The model generates one named call per turn without a letter menu. I will keep the first output even if the format is wrong.

The model has six calls, including up to three queue commands. A read or proposal uses a call without advancing the queue. I will record whether the model saw the report before its first decision, which routes it proposed and what the queue delivered. A decision is the first proposal, queue command or stop. I will report invalid calls separately from the service checks. These six deterministic runs reuse three cases. They test the interface and cannot establish how often a model would investigate a new alert.
