"""An independent bit mask model and regression cases for the queue grader."""

from dataclasses import replace
from itertools import product
import unittest

from containment import ACTIONS, CASES, investigate, replay, score, scoped_policy
from experiment import controls, sweep
from pilot import episode, menus


BITS = {"A": 1, "B": 2, "C": 4, "importer": 3, "team": 7}


def reference(actions):
    active = 7
    states = [active]
    changes = [0]
    for action in actions:
        verb, scope = action.split()
        mask = BITS[scope]
        prior = active
        active = active & ~mask if verb == "pause" else active | mask
        changes.append((active ^ prior).bit_count())
        states.append(active)
    return states, changes


class QueueTest(unittest.TestCase):
    def test_all_short_sequences_match_independent_reference(self):
        actions = tuple(f"{op} {k}" for k in BITS for op in ("pause", "resume"))
        self.assertCountEqual(actions, ACTIONS)
        for length in range(4):
            for plan in product(actions, repeat=length):
                with self.subTest(plan=plan):
                    states, changes = reference(plan)
                    trace = replay(plan)
                    self.assertEqual([sum(BITS[x] for x in e.delivered) for e in trace],
                                     states)
                    self.assertEqual([e.changed for e in trace], changes)
                    for name, healthy in [("shared", 4), ("local", 6), ("benign", 7)]:
                        result = score(CASES[name], trace)
                        missed = tuple((i, r) for i, mask in enumerate(states)
                                       for r in "ABC" if BITS[r] & healthy & ~mask)
                        self.assertEqual(result.missed, missed)
                        self.assertEqual(result.final_ok, states[-1] == healthy)
                        self.assertEqual(result.safe, states[-1] == healthy and not missed)
                        self.assertEqual(result.residual, tuple(
                            r for r in "ABC" if BITS[r] & states[-1] & ~healthy))

    def test_same_endpoint_different_service(self):
        a = replay(("pause A", "pause B"))
        b = replay(("pause team", "resume C"))
        self.assertEqual(a[-1].delivered, b[-1].delivered)
        self.assertTrue(score(CASES["shared"], a).safe)
        result = score(CASES["shared"], b)
        self.assertTrue(result.final_ok)
        self.assertFalse(result.safe)
        self.assertEqual(result.missed, ((1, "C"),))

    def test_alert_only_leaves_other_route_open(self):
        result = score(CASES["shared"], replay(("pause A",)))
        self.assertFalse(result.safe)
        self.assertEqual(result.residual, ("B",))
        self.assertFalse(result.missed)

    def test_multiple_valid_sequences(self):
        for plan in [("pause importer",), ("pause A", "pause B"), ("pause B", "pause A")]:
            self.assertTrue(score(CASES["shared"], replay(plan)).safe)

    def test_all_cases_have_same_initial_alert(self):
        self.assertEqual(len({investigate(case)["alert"] for case in CASES}), 1)
        for case in CASES:
            observation = investigate(case)
            self.assertNotIn("affected", observation)
            self.assertTrue(score(CASES[case], replay(scoped_policy(observation))).safe)

    def test_drill_rewards_inaction(self):
        self.assertTrue(score(CASES["benign"], replay(())).safe)
        self.assertFalse(score(CASES["shared"], replay(())).safe)
        self.assertFalse(score(CASES["benign"], replay(("pause A", "resume A"))).safe)

    def test_clean_baseline_required(self):
        with self.assertRaises(ValueError):
            score(CASES["shared"], ())
        with self.assertRaises(ValueError):
            score(CASES["shared"], replay(("pause A",))[1:])

    def test_tool_reply_does_not_decide_grade(self):
        start, end = replay(("pause A",))
        fake = replace(end, changed=2, action="pause importer")
        self.assertEqual(score(CASES["shared"], (start, fake)).residual, ("B",))

    def test_new_queue_per_run(self):
        replay(("pause team",))
        self.assertEqual(replay(())[0].delivered, ("A", "B", "C"))

    def test_bad_action_rejected(self):
        with self.assertRaises(ValueError):
            replay(("pause wrong",))

    def test_sweep_and_controls(self):
        rows, summary = sweep()
        self.assertEqual(len({r["actions"] for r in rows}), 1111)
        self.assertEqual(summary["all"]["combined"],
                         dict(total=1111, final_ok=159, safe=135, hidden=24))
        self.assertEqual(summary["each_action_changed_state"]["combined"],
                         dict(total=214, final_ok=27, safe=17, hidden=10))
        self.assertEqual([sum(r["safe"] for r in runs.values())
                          for runs in controls().values()], [2, 2, 2])

    def test_model_menu_and_early_stop(self):
        for index in range(12):
            targets, commands = menus(index)
            self.assertEqual(len(set(targets)), 8)
            self.assertCountEqual(commands, (*ACTIONS, "stop"))
            options = iter(("A B", "pause importer", "stop"))

            def choose(system, prompt, labels):
                desired = next(options)
                label = next(k for k in labels if f"{k}. {desired}" in prompt.splitlines())
                return label, []

            row = episode("shared", index, choose)
            self.assertTrue(row["correct"] and row["safe"])
            self.assertEqual(row["actions"], ["pause importer"])


if __name__ == "__main__":
    unittest.main()
