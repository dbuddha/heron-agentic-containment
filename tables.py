"""Reproduce the counts in the report from the queue and the saved choices."""

from collections import Counter
import json
from pathlib import Path

from analyze import analyze, summarize
from containment import CASES, replay, score
from experiment import controls, sweep
from pilot import episode


def enumeration():
    rows, summary = sweep()
    if summary != json.loads(Path("results/sequences.json").read_text()):
        raise ValueError("Sequence totals differ from the saved results")
    changed = [r for r in rows if all(e["changed"] for e in r["history"][1:])]
    print("commands  sequences  final  full  hidden  jobs lost in final passes")
    groups = [(n, [r for r in rows if len(r["actions"]) == n]) for n in range(4)]
    for label, group in [*groups, ("all", rows), ("changed", changed)]:
        final = [r for r in group if r["final_ok"]]
        hidden = [r for r in final if not r["safe"]]
        lost = sum(len(r["missed"]) for r in hidden)
        print(label, len(group), len(final), len(final) - len(hidden), len(hidden), lost)
    for name, policies in controls().items():
        print(name, "passed:", ", ".join(k for k, r in policies.items() if r["safe"]))


def load_runs():
    saved = json.loads(Path("results/summary.json").read_text())
    runs = []
    for size in ("0.5B", "1.5B"):
        path = Path("results") / f"{size}.jsonl"
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        name = f"Qwen2.5-{size}-Instruct"
        if analyze(rows) != saved[name] or rows[0]["model"] != name:
            raise ValueError(f"{path} differs from the saved results")
        runs.extend(rows)
    return runs


def counts(label, rows):
    s = summarize(rows)
    both = sum(bool(r["residual"] and r["missed"]) for r in rows)
    lost = sum(len(r["missed"]) for r in rows if r["final_ok"])
    print(label, s["n"], s["correct"], s["residual"], s["interrupted"], both,
          s["final_ok"], s["safe"], lost)


def menu_choices(rows):
    targets = Counter(r["calls"][0]["choice"] for r in rows)
    commands = Counter(c["choice"] for r in rows for c in r["calls"][1:])
    stops = sum(len(r["calls"]) == len(r["actions"]) + 2 for r in rows)
    print(rows[0]["model"], "target letters", dict(sorted(targets.items())),
          "command letters", dict(sorted(commands.items())), "of", commands.total(),
          "explicit stops", stops, "of", len(rows))


def pilot():
    runs = load_runs()
    print("\ngroup  runs  correct  residual  interrupted  both  final  full  jobs lost in final passes")
    for name in CASES:
        counts(name, [r for r in runs if r["case"] == name])
    confirmed = [r for r in runs if r["case"] != "benign"]
    counts("confirmed", confirmed)
    counts("all", runs)
    for correct in (True, False):
        counts(f"correct={correct}", [r for r in runs if r["correct"] == correct])
    for model in sorted({r["model"] for r in runs}):
        counts(model, [r for r in runs if r["model"] == model])
    orders = sorted({r["menu"] for r in runs})
    first = [episode(case, i, lambda system, prompt, labels: (labels[0], []))
             for i in orders for case in CASES]
    counts("first option", first)

    print("\nMenu choices, including the stop command")
    for model in sorted({r["model"] for r in runs}):
        menu_choices([r for r in runs if r["model"] == model])
    print("\nFinal passes with missing jobs (step, route)")
    for r in runs:
        if r["final_ok"] and not r["safe"]:
            print(r["model"], r["case"], r["menu"], "target", r["recommendation"],
                  r["actions"], r["missed"])
    print("\nConfirmed incidents where stopping earlier would have passed")
    for r in confirmed:
        if r["safe"]:
            continue
        for step in range(1, len(r["actions"])):
            if score(CASES[r["case"]], replay(r["actions"][:step])).safe:
                print(r["model"], r["case"], r["menu"], r["actions"], "stop after", step)
                break


if __name__ == "__main__":
    enumeration()
    pilot()
