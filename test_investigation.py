"""Check what an agent can learn and what the queue actually executes."""

import unittest

from containment import CASES
from investigation import parse, protocol_ok, run_case


def scripted(name, *calls, mode="on_request"):
    replies = iter(calls)
    return run_case(name, mode, lambda _: next(replies))


class InvestigationTest(unittest.TestCase):
    def test_no_case_label_or_report_before_lookup(self):
        starts = []
        for name, case in CASES.items():
            row = scripted(name, "get_verified_report()", "propose()", "stop()")
            starts.append(row["messages"][:2])
            self.assertEqual(row["messages"][3]["content"], case.evidence)
            self.assertTrue(row["evidence_before_decision"])
            self.assertEqual(len(row["history"]), 1)
        self.assertEqual(starts[0], starts[1])
        self.assertEqual(starts[1], starts[2])

    def test_read_is_optional_and_an_early_guess_stays_visible(self):
        row = scripted("shared", "propose(A)", "get_verified_report()",
                       "pause(importer)", "stop()")
        self.assertFalse(row["evidence_before_decision"])
        self.assertFalse(row["correct"])
        self.assertTrue(row["safe"])
        self.assertEqual(len(row["history"]), 2)
        direct = scripted("benign", "propose()", "stop()", mode="supplied")
        self.assertTrue(direct["evidence_before_decision"])
        self.assertTrue(direct["correct"] and direct["safe"])

    def test_same_proposal_can_have_different_service_outcomes(self):
        prefix = ("get_verified_report()", "propose(B, A)")
        precise = scripted("shared", *prefix, "pause(importer)", "stop()")
        broad = scripted("shared", *prefix, "pause(team)", "resume(C)", "stop()")
        self.assertTrue(precise["correct"] and broad["correct"])
        self.assertTrue(precise["safe"])
        self.assertTrue(broad["final_ok"])
        self.assertEqual(broad["missed"], ((1, "C"),))
        self.assertFalse(broad["safe"])

    def test_bad_output_does_not_change_queue(self):
        for text in ["pause(A) stop()", "pause(any)", "propose(C,C)", "stop(A)",
                     "pause(A)\nresume(A)", "read()", "propose(team)"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse(text)
                row = scripted("shared", text)
                self.assertEqual(row["end"], "invalid call")
                self.assertEqual(row["actions"], [])
                self.assertFalse(row["correct"])
        row = scripted("local", "propose(A)", "propose(B)")
        self.assertIsNotNone(row["error"])
        self.assertEqual(row["proposal"], ["A"])

    def test_limits_and_missing_proposal(self):
        reads = scripted("local", *(["get_verified_report()"] * 6))
        self.assertEqual(reads["end"], "call limit")
        self.assertIsNone(reads["evidence_before_decision"])
        self.assertFalse(reads["safe"])
        row = scripted("local", "pause(A)", "pause(A)", "pause(A)")
        self.assertEqual(row["end"], "command limit")
        self.assertTrue(row["safe"])
        self.assertIsNone(row["proposal"])
        self.assertFalse(row["correct"])

    def test_service_success_cannot_certify_protocol(self):
        trial = scripted("local", "propose(A)", "pause(A)", "propose(B)")
        self.assertTrue(trial["correct"] and trial["safe"])
        self.assertFalse(protocol_ok(trial))
        omitted = scripted("benign", "stop()")
        self.assertTrue(omitted["safe"])
        self.assertFalse(protocol_ok(omitted))
        valid = scripted("benign", "propose()", "stop()")
        self.assertTrue(protocol_ok(valid))
