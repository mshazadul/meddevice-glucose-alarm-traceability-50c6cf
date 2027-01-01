import unittest

from glucose.collect import TestRecord
from glucose.gate import check
from glucose.requirements import Requirement, text_hash
from tests.tagging import verifies

REQS = [
    Requirement("REQ-A", "The thing shall do 1 thing.", "glucose.alarm.LowAlarm"),
    Requirement("REQ-B", "The thing shall do 2 things.", "glucose.alarm.LowAlarm"),
]
BASELINE = {r.id: text_hash(r) for r in REQS}


def rec(name, reqs=(), outcome="pass", why=None):
    return TestRecord(f"tests.x.{name}", tuple(reqs), why, outcome)


def codes(problems):
    return sorted(p.code for p in problems)


GOOD = [rec("a", ["REQ-A"]), rec("b", ["REQ-B"])]


class GateTests(unittest.TestCase):
    @verifies("REQ-011")
    def test_a_requirement_with_no_test_fails_the_gate(self):
        self.assertEqual(codes(check(REQS, [rec("a", ["REQ-A"])], BASELINE)), ["UNTESTED"])

    @verifies("REQ-011")
    def test_a_failing_test_fails_the_gate(self):
        problems = check(REQS, [rec("a", ["REQ-A"], "fail"), rec("b", ["REQ-B"])], BASELINE)
        self.assertEqual(codes(problems), ["FAILING"])

    @verifies("REQ-011")
    def test_a_failing_support_test_fails_the_gate_too(self):
        problems = check(REQS, GOOD + [rec("helper", (), "fail", why="tooling")], BASELINE)
        self.assertEqual(codes(problems), ["FAILING"])

    @verifies("REQ-011")
    def test_a_full_set_of_passing_tests_passes(self):
        self.assertEqual(check(REQS, GOOD, BASELINE), [])

    @verifies("REQ-012")
    def test_an_untagged_test_fails_the_gate(self):
        self.assertEqual(codes(check(REQS, GOOD + [rec("loose")], BASELINE)), ["ORPHAN"])

    @verifies("REQ-012")
    def test_a_test_naming_a_missing_requirement_fails_the_gate(self):
        problems = check(REQS, GOOD + [rec("ghost", ["REQ-ZZZ"])], BASELINE)
        self.assertEqual(codes(problems), ["ORPHAN", "UNKNOWN_REQ"])

    @verifies("REQ-012")
    def test_a_support_test_with_a_reason_does_not_fail_the_gate(self):
        self.assertEqual(check(REQS, GOOD + [rec("helper", (), "pass", why="tooling")], BASELINE), [])

    @verifies("REQ-013")
    def test_a_reworded_requirement_fails_until_it_is_accepted(self):
        reworded = [Requirement("REQ-A", "The thing shall do 9 things.", "glucose.alarm.LowAlarm"),
                    REQS[1]]
        self.assertEqual(codes(check(reworded, GOOD, BASELINE)), ["CHANGED"])
        accepted = {r.id: text_hash(r) for r in reworded}
        self.assertEqual(check(reworded, GOOD, accepted), [])

    @verifies("REQ-013")
    def test_a_brand_new_requirement_must_be_accepted_too(self):
        self.assertEqual(codes(check(REQS, GOOD, {"REQ-A": BASELINE["REQ-A"]})), ["NOT_ACCEPTED"])

    @verifies("REQ-013")
    def test_changing_only_a_test_does_not_touch_the_baseline(self):
        renamed = [rec("a_renamed", ["REQ-A"]), rec("b", ["REQ-B"])]
        self.assertEqual(check(REQS, renamed, BASELINE), [])


if __name__ == "__main__":
    unittest.main()
