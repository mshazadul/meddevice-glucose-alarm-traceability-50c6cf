import unittest

from glucose import limits as L
from glucose.deadline import delay_samples, histogram, met_deadline
from glucose.pipeline import Alert, Pipeline
from glucose.sim import simulate
from tests.tagging import support, verifies


class DeadlineTests(unittest.TestCase):
    @verifies("REQ-001")
    def test_without_noise_every_low_meets_the_deadline(self):
        for seed in range(300):
            run = simulate(seed, with_low=True, noise_sd=0.0, spike_p=0.0)
            alerts = Pipeline().run(run.readings)
            self.assertTrue(met_deadline(run, alerts), f"seed {seed}: {delay_samples(run, alerts)}")

    @verifies("REQ-001")
    def test_the_slowest_fall_uses_the_whole_budget_and_no_more(self):
        delays = []
        for seed in range(300):
            run = simulate(seed, with_low=True, noise_sd=0.0, spike_p=0.0)
            delays.append(delay_samples(run, Pipeline().run(run.readings)))
        self.assertEqual(max(delays), L.DEADLINE_SAMPLES)


class DelayMeasureTests(unittest.TestCase):
    class FakeRun:
        crossing = 50

    @support("deadline measurement")
    def test_delay_counts_from_the_true_crossing(self):
        self.assertEqual(delay_samples(self.FakeRun, [Alert("LOW", 53)]), 3)

    @support("deadline measurement")
    def test_no_alarm_is_a_miss_not_a_zero(self):
        self.assertIsNone(delay_samples(self.FakeRun, []))
        self.assertFalse(met_deadline(self.FakeRun, []))

    @support("deadline measurement")
    def test_an_alarm_far_too_early_is_not_credited(self):
        self.assertIsNone(delay_samples(self.FakeRun, [Alert("LOW", 10)]))

    @support("deadline measurement")
    def test_histogram_puts_misses_last(self):
        self.assertEqual(list(histogram([3, 4, 3, None])), [3, 4, None])


if __name__ == "__main__":
    unittest.main()
