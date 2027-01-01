"""Score the whole pipeline over thousands of seeded runs."""
from dataclasses import dataclass

from glucose import limits as L
from glucose.deadline import met_deadline
from glucose.pipeline import Pipeline
from glucose.sim import simulate

# Two agreed benches. Both have noise and spikes; only the second has sensor faults.
CLEAN = dict(noise_sd=3.0, spike_p=0.02)
FAULTY = dict(noise_sd=3.0, spike_p=0.02, dropout_p=0.01, frozen_p=0.005)


@dataclass
class Score:
    runs: int
    missed: int        # real lows with no LOW alarm inside the deadline (CLEAN bench)
    false_alarms: int  # low-free runs that raised a LOW alarm (FAULTY bench)

    @property
    def miss_rate(self):
        return self.missed / self.runs

    @property
    def false_rate(self):
        return self.false_alarms / self.runs


def score_missed(runs=2000, persistence=2, bench=CLEAN, first_seed=0):
    missed = 0
    for seed in range(first_seed, first_seed + runs):
        run = simulate(seed, with_low=True, **bench)
        if not met_deadline(run, Pipeline(persistence).run(run.readings)):
            missed += 1
    return missed


def score_false(runs=2000, persistence=2, bench=FAULTY, first_seed=100000):
    false_alarms = 0
    for seed in range(first_seed, first_seed + runs):
        run = simulate(seed, with_low=False, **bench)
        if any(a.kind == "LOW" for a in Pipeline(persistence).run(run.readings)):
            false_alarms += 1
    return false_alarms


def score_unannounced(runs=2000, persistence=2, bench=FAULTY, first_seed=0):
    """Real lows that missed the deadline while the user was told nothing."""
    unannounced = 0
    for seed in range(first_seed, first_seed + runs):
        run = simulate(seed, with_low=True, **bench)
        pipeline = Pipeline(persistence)
        alerts = pipeline.run(run.readings)
        if met_deadline(run, alerts):
            continue
        window = range(run.crossing, run.crossing + L.DEADLINE_SAMPLES + 1)
        if not any(i in pipeline.fault_indices for i in window):
            unannounced += 1
    return unannounced


def score(runs=2000, persistence=2):
    return Score(runs, score_missed(runs, persistence), score_false(runs, persistence))
