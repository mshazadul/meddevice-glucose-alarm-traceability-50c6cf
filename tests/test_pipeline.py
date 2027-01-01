import unittest

from glucose import limits as L
from glucose.pipeline import Pipeline
from glucose.sim import simulate
from tests.tagging import verifies


def first_low(alerts):
    return next((a.index for a in alerts if a.kind == "LOW"), None)


class LowAlarmTests(unittest.TestCase):
    @verifies("REQ-001")
    def test_a_clean_low_is_caught_inside_the_deadline(self):
        for seed in range(20):
            run = simulate(seed, with_low=True)
            at = first_low(Pipeline().run(run.readings))
            self.assertIsNotNone(at, f"seed {seed}: never alarmed")
            self.assertLessEqual(at - run.crossing, L.DEADLINE_SAMPLES, f"seed {seed}")


if __name__ == "__main__":
    unittest.main()
