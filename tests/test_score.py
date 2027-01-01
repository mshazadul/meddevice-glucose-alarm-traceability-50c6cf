import unittest

from glucose import limits as L
from glucose.score import CLEAN, FAULTY, Score, score_false, score_missed
from tests.tagging import support, verifies

RUNS = 1000


class ScoreTests(unittest.TestCase):
    @verifies("REQ-006")
    def test_missed_lows_stay_under_the_limit_without_faults(self):
        rate = score_missed(RUNS, 2, CLEAN) / RUNS
        self.assertLessEqual(rate, L.MISS_RATE_MAX, f"missed {rate:.2%}")

    @verifies("REQ-007")
    def test_false_alarms_stay_under_the_limit_with_faults(self):
        rate = score_false(RUNS, 2, FAULTY) / RUNS
        self.assertLessEqual(rate, L.FALSE_RATE_MAX, f"false {rate:.2%}")

    @support("scoring arithmetic")
    def test_rates_are_counts_over_runs(self):
        s = Score(runs=200, missed=3, false_alarms=1)
        self.assertEqual((s.miss_rate, s.false_rate), (0.015, 0.005))

    @support("scoring sensitivity")
    def test_a_stricter_rule_trades_misses_for_fewer_false_alarms(self):
        self.assertGreater(score_missed(300, 3, CLEAN), score_missed(300, 2, CLEAN))
        self.assertLessEqual(score_false(300, 3, FAULTY), score_false(300, 2, FAULTY))


if __name__ == "__main__":
    unittest.main()
