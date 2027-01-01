import unittest

from glucose.guard import FROZEN, MISSING, OK, SampleGuard
from glucose.pipeline import Pipeline
from glucose.sim import simulate
from tests.tagging import verifies


def lows(alerts):
    return [a for a in alerts if a.kind == "LOW"]


class GuardTests(unittest.TestCase):
    @verifies("REQ-002")
    def test_a_long_dropout_raises_no_low_alarm(self):
        readings = [110, 112, 109, 111] + [None] * 8 + [110, 108, 111]
        self.assertEqual(lows(Pipeline().run(readings)), [])

    @verifies("REQ-002")
    def test_simulated_dropouts_never_raise_a_low(self):
        for seed in range(300):
            run = simulate(seed, dropout_p=0.04, spike_p=0.0)
            self.assertEqual(lows(Pipeline().run(run.readings)), [], f"seed {seed}")

    @verifies("REQ-005")
    def test_the_sixth_identical_reading_is_frozen(self):
        guard = SampleGuard()
        statuses = [guard.classify(r) for r in [90, 88, 88, 88, 88, 88, 88, 88, 91]]
        self.assertEqual(statuses, [OK, OK, OK, OK, OK, OK, FROZEN, FROZEN, OK])

    @verifies("REQ-005")
    def test_ordinary_noise_is_not_called_frozen(self):
        flagged = 0
        for seed in range(300):
            run = simulate(seed, with_low=seed % 2 == 0)
            guard = SampleGuard()
            flagged += sum(guard.classify(r) == FROZEN for r in run.readings)
        self.assertEqual(flagged, 0)

    @verifies("REQ-005")
    def test_frozen_readings_never_reach_the_filter(self):
        pipeline = Pipeline()
        seen = []
        real_update = pipeline.filter.update
        pipeline.filter.update = lambda v: (seen.append(v), real_update(v))[1]
        pipeline.run([88] * 10 + [91])
        self.assertEqual(seen, [88.0] * 5 + [91.0])


class MissingStatusTests(unittest.TestCase):
    @verifies("REQ-002")
    def test_none_is_missing(self):
        self.assertEqual(SampleGuard().classify(None), MISSING)


if __name__ == "__main__":
    unittest.main()
