import unittest

from glucose import limits as L
from glucose.alerts import present
from glucose.pipeline import Alert, Pipeline
from glucose.score import FAULTY, score_unannounced
from glucose.sim import simulate
from tests.tagging import support, verifies

GOOD = [110, 112, 109, 111, 113]


class SensorFaultTests(unittest.TestCase):
    @verifies("REQ-008")
    def test_three_missing_readings_raise_a_sensor_fault_and_no_low(self):
        alerts = Pipeline().run(GOOD + [None, None, None] + GOOD)
        self.assertEqual(alerts, [Alert("SENSOR_FAULT", 7)])

    @verifies("REQ-008")
    def test_two_missing_readings_are_bridged_silently(self):
        self.assertEqual(Pipeline().run(GOOD + [None, None] + GOOD), [])

    @verifies("REQ-008")
    def test_a_frozen_run_ends_in_a_sensor_fault(self):
        alerts = Pipeline().run([100, 104] + [95] * 12)
        self.assertEqual([a.kind for a in alerts], ["SENSOR_FAULT"])

    @verifies("REQ-008")
    def test_a_low_and_a_dead_sensor_do_not_sound_alike(self):
        low, fault = present(Alert("LOW", 0)), present(Alert("SENSOR_FAULT", 0))
        self.assertNotEqual(low["tone"], fault["tone"])
        self.assertNotEqual(low["message"], fault["message"])
        self.assertNotEqual(low["priority"], fault["priority"])

    @verifies("REQ-008")
    def test_a_real_low_is_not_reported_as_a_sensor_fault(self):
        for seed in range(100):
            run = simulate(seed, with_low=True, spike_p=0.0)
            kinds = {a.kind for a in Pipeline().run(run.readings)}
            self.assertEqual(kinds, {"LOW"}, f"seed {seed}")

    @verifies("REQ-009")
    def test_unannounced_misses_stay_under_the_limit(self):
        rate = score_unannounced(1000, 2, FAULTY) / 1000
        self.assertLessEqual(rate, L.UNANNOUNCED_MAX, f"unannounced {rate:.2%}")

    @support("fault alert behaviour")
    def test_one_alert_per_outage_not_one_per_sample(self):
        alerts = Pipeline().run(GOOD + [None] * 9 + GOOD)
        self.assertEqual(len(alerts), 1)

    @support("fault alert behaviour")
    def test_a_second_outage_raises_a_second_alert(self):
        alerts = Pipeline().run(GOOD + [None] * 4 + GOOD + [None] * 4 + GOOD)
        self.assertEqual([a.kind for a in alerts], ["SENSOR_FAULT", "SENSOR_FAULT"])


if __name__ == "__main__":
    unittest.main()
