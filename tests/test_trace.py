import unittest

from glucose.collect import TestRecord, run_suite
from glucose.requirements import Requirement
from glucose.trace import FAIL, PASS, UNTESTED, build_rows, design_exists, render_markdown
from tests.tagging import support, verifies

REQS = [
    Requirement("REQ-A", "The thing shall do 1 thing.", "glucose.alarm.LowAlarm"),
    Requirement("REQ-B", "The thing shall do 2 things.", "glucose.alarm.LowAlarm"),
    Requirement("REQ-C", "The thing shall do 3 things.", "glucose.alarm.LowAlarm"),
]


def rec(name, reqs, outcome="pass", support_reason=None):
    return TestRecord(f"tests.x.{name}", tuple(reqs), support_reason, outcome)


class TraceTableTests(unittest.TestCase):
    @verifies("REQ-010")
    def test_each_requirement_gets_pass_fail_or_untested(self):
        records = [rec("a1", ["REQ-A"]), rec("b1", ["REQ-B"], "fail")]
        results = {r.req_id: r.result for r in build_rows(REQS, records)}
        self.assertEqual(results, {"REQ-A": PASS, "REQ-B": FAIL, "REQ-C": UNTESTED})

    @verifies("REQ-010")
    def test_one_failing_test_fails_the_requirement(self):
        records = [rec("a1", ["REQ-A"]), rec("a2", ["REQ-A"], "fail")]
        self.assertEqual(build_rows(REQS[:1], records)[0].result, FAIL)

    @verifies("REQ-010")
    def test_a_skipped_test_does_not_count_as_verification(self):
        records = [rec("a1", ["REQ-A"], "skip")]
        self.assertEqual(build_rows(REQS[:1], records)[0].result, UNTESTED)

    @verifies("REQ-010")
    def test_the_table_names_the_design_element_and_the_tests(self):
        rows = build_rows(REQS[:1], [rec("a1", ["REQ-A"])])
        text = render_markdown(rows, [rec("a1", ["REQ-A"])])
        self.assertIn("| REQ-A | glucose.alarm.LowAlarm | a1 | PASS |", text)

    @support("trace table tooling")
    def test_a_design_element_that_does_not_exist_is_reported(self):
        self.assertTrue(design_exists("glucose.alarm.LowAlarm"))
        self.assertFalse(design_exists("glucose.alarm.NoSuchThing"))
        self.assertFalse(design_exists("glucose.nosuchmodule.Thing"))

    @support("trace table tooling")
    def test_the_collector_reads_tags_and_outcomes(self):
        class Fixture(unittest.TestCase):
            @verifies("REQ-A")
            def test_ok(self):
                pass

            @verifies("REQ-B")
            def test_bad(self):
                self.fail("on purpose")

            def test_untagged(self):
                pass

        suite = unittest.defaultTestLoader.loadTestsFromTestCase(Fixture)
        got = {r.test_id.rsplit(".", 1)[-1]: (r.requirements, r.outcome) for r in run_suite(suite)}
        self.assertEqual(got, {"test_ok": (("REQ-A",), "pass"),
                               "test_bad": (("REQ-B",), "fail"),
                               "test_untagged": ((), "pass")})


if __name__ == "__main__":
    unittest.main()
