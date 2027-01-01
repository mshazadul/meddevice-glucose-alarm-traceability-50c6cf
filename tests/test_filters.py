import unittest

from glucose import limits as L
from glucose.filters import SmoothingFilter
from glucose.measure import ramp_lag, spike_residual
from tests.tagging import verifies


class FilterTests(unittest.TestCase):
    @verifies("REQ-003")
    def test_a_one_sample_spike_shrinks_below_the_limit(self):
        self.assertLess(spike_residual(60.0), L.SPIKE_RESIDUAL_MAX)
        self.assertLess(spike_residual(-60.0), L.SPIKE_RESIDUAL_MAX)

    @verifies("REQ-004")
    def test_delay_on_a_steady_fall_stays_inside_budget(self):
        for slope in (-2.5, -5.0, -7.5):
            with self.subTest(slope=slope):
                self.assertLessEqual(ramp_lag(slope), L.FILTER_LAG_MAX + 1e-9)

    @verifies("REQ-004")
    def test_a_real_fall_is_not_smoothed_away(self):
        f = SmoothingFilter()
        out = [f.update(v) for v in [100] * 10 + [60] * 10]
        self.assertAlmostEqual(out[-1], 60.0)
        self.assertLess(out[12], 100)  # it has started to follow by sample 3


if __name__ == "__main__":
    unittest.main()
