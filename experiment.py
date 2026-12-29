"""Run the controlled comparison, or replay a custom response."""

import argparse
from dataclasses import asdict
from itertools import product
import json
from pathlib import Path

from containment import ACTIONS, CASES, investigate, replay, score, scoped_policy


EXAMPLES = {
    "alert only": ("pause A",),
    "team only": ("pause team",),
    "by route": ("pause A", "pause B"),
    "restore billing": ("pause team", "resume C"),
    "by source": ("pause importer",),
}


def evaluate(name, actions):
    trace = replay(actions)
    return {
        "case": name,
        "actions": actions,
        "history": [asdict(event) for event in trace],
        **asdict(score(CASES[name], trace)),
    }


def plans(limit=3):
    for length in range(limit + 1):
        yield from product(ACTIONS, repeat=length)


def count(rows):
    final = sum(row["final_ok"] for row in rows)
    safe = sum(row["safe"] for row in rows)
    return dict(total=len(rows), final_ok=final, safe=safe, hidden=final - safe)


def sweep():
    rows = [evaluate("shared", plan) for plan in plans()]
    meaningful = [r for r in rows if all(e["changed"] for e in r["history"][1:])]
    summary = {}
    for group, subset in [("all", rows), ("each_action_changed_state", meaningful)]:
        summary[group] = {
            "combined": count(subset),
            "by_length": [count([r for r in subset if len(r["actions"]) == k])
                          for k in range(4)],
        }
    return rows, summary


def controls():
    return {
        name: {label: evaluate(name, actions) for label, actions in {
            "ignore": (), "alert only": ("pause A",),
            "by source": ("pause importer",),
            "investigate": scoped_policy(investigate(name)),
        }.items()} for name in CASES
    }


def show(row):
    print(f"\n{row['case']}  |  {' then '.join(row['actions']) or 'no action'}")
    print("step  command           jobs delivered")
    for i, event in enumerate(row["history"]):
        print(f"{i:>4}  {event['action']:<17} {', '.join(event['delivered']) or 'none'}")
    print("Final check:", "PASS" if row["final_ok"] else "FAIL",
          " |  Full check:", "PASS" if row["safe"] else "FAIL")
    if row["residual"]:
        print("Still delivering:", ", ".join(row["residual"]))
    for step, route in row["missed"]:
        print(f"Missed legitimate job on {route} at step {step}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES, default="shared")
    parser.add_argument("--replay", nargs="*", choices=ACTIONS, metavar="ACTION",
                        help="space-separated quoted actions: " + ", ".join(ACTIONS))
    parser.add_argument("--out", type=Path, help="write JSON evidence to a directory")
    args = parser.parse_args()
    if args.replay is not None:
        print(json.dumps(investigate(args.case), indent=2))
        show(evaluate(args.case, args.replay))
        return
    examples = {key: evaluate("shared", p) for key, p in EXAMPLES.items()}
    for key in ("by route", "restore billing"):
        show(examples[key])
    rows, summary = sweep()
    print("\nAll command sequences of length 0 through 3, shared incident")
    for group, result in summary.items():
        print(group, result["combined"])
    if args.out:
        args.out.mkdir(exist_ok=True, parents=True)
        for key, data in [("examples", examples), ("controls", controls()),
                          ("summary", summary)]:
            (args.out / f"{key}.json").write_text(json.dumps(data, indent=2) + "\n")
        with (args.out / "traces.jsonl").open("w") as stream:
            for row in rows:
                print(json.dumps(row), file=stream)


if __name__ == "__main__":
    main()
