import unittest

from glucose import limits as L
from glucose.sim import RUN_SAMPLES, simulate
from tests.tagging import support


class SimulatorTests(unittest.TestCase):
    @support("simulator reproducibility")
    def test_same_seed_same_run(self):
        a = simulate(3, with_low=True, dropout_p=0.02, frozen_p=0.01)
        b = simulate(3, with_low=True, dropout_p=0.02, frozen_p=0.01)
        self.assertEqual(a.readings, b.readings)
        self.assertEqual(a.truth, b.truth)

    @support("simulator scenario shape")
    def test_a_low_run_really_crosses_the_line(self):
        for seed in range(200):
            run = simulate(seed, with_low=True)
            self.assertIsNotNone(run.crossing, seed)
            self.assertLess(run.truth[run.crossing], L.LOW_MGDL)

    @support("simulator scenario shape")
    def test_a_low_leaves_room_for_the_deadline_before_the_run_ends(self):
        for seed in range(2000):
            run = simulate(seed, with_low=True)
            self.assertLess(run.crossing + L.DEADLINE_SAMPLES + 2, RUN_SAMPLES, seed)

    @support("simulator scenario shape")
    def test_a_normal_run_never_gets_near_the_line(self):
        for seed in range(200):
            run = simulate(seed, with_low=False)
            self.assertIsNone(run.crossing)
            self.assertGreater(min(run.truth), 85)

    @support("simulator scenario shape")
    def test_dropouts_are_none_and_frozen_runs_repeat(self):
        run = simulate(5, dropout_p=0.05, frozen_p=0.03)
        kinds = {kind for kind, _, _ in run.faults}
        self.assertEqual(kinds, {"dropout", "frozen"})
        for kind, start, length in run.faults:
            window = run.readings[start:start + length]
            if kind == "dropout":
                self.assertTrue(all(r is None for r in window))
            else:
                self.assertEqual(len(set(window)), 1)

    @support("simulator scenario shape")
    def test_run_length(self):
        self.assertEqual(len(simulate(1).readings), RUN_SAMPLES)


if __name__ == "__main__":
    unittest.main()
