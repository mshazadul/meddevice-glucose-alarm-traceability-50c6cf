"""Make a synthetic glucose run: a true curve, then what a flawed sensor reports."""
import math
import random
from dataclasses import dataclass, field

from glucose import limits as L

RUN_SAMPLES = 120  # 10 hours at one sample every 5 minutes


@dataclass
class Run:
    truth: list           # the real glucose, one value per sample
    readings: list        # what the sensor reports; None means a dropout
    crossing: object      # index where truth first falls below the low line, or None
    faults: list = field(default_factory=list)  # (kind, start, length) planted in the readings


def true_curve(rng, with_low):
    """A slow wave plus one meal bump. If with_low, a real fall below the line."""
    base = rng.uniform(105, 145)
    wave = rng.uniform(5, 12)
    phase = rng.uniform(0, 2 * math.pi)
    meal_at = rng.randrange(10, RUN_SAMPLES - 30)
    meal_size = rng.uniform(25, 60)
    truth = []
    for t in range(RUN_SAMPLES):
        v = base + wave * math.sin(phase + t / 14)
        v += meal_size * math.exp(-((t - meal_at - 6) ** 2) / 40)
        truth.append(v)
    if with_low:
        curve = list(truth)
        start = rng.randrange(20, 50)
        slope = -rng.uniform(2.5, 7.5)       # mg/dL per sample
        floor = rng.uniform(48, 60)
        hold = rng.randrange(6, 12)
        t, v = start, curve[start]
        while v > floor and t < RUN_SAMPLES:
            truth[t] = v
            v += slope
            t += 1
        for _ in range(hold):
            if t < RUN_SAMPLES:
                truth[t] = floor
                t += 1
        step = 1
        while t < RUN_SAMPLES and floor + 6 * step < curve[t]:
            truth[t] = floor + 6 * step    # climb back toward the old curve
            t += 1
            step += 1
    return truth


def crossing_index(truth):
    for i, v in enumerate(truth):
        if v < L.LOW_MGDL:
            return i
    return None


def simulate(seed, with_low=False, noise_sd=3.0, spike_p=0.02,
             dropout_p=0.0, frozen_p=0.0):
    rng = random.Random(seed)
    truth = true_curve(rng, with_low)
    readings = []
    for v in truth:
        r = v + rng.gauss(0, noise_sd)
        if rng.random() < spike_p:
            r += rng.choice([-1, 1]) * rng.uniform(40, 70)
        readings.append(min(400, max(40, round(r))))
    faults = []
    t = 0
    while t < RUN_SAMPLES:
        roll = rng.random()
        if roll < dropout_p:
            n = rng.randint(1, 6)
            for i in range(t, min(t + n, RUN_SAMPLES)):
                readings[i] = None
            faults.append(("dropout", t, n))
            t += n
        elif roll < dropout_p + frozen_p and t > 0 and readings[t - 1] is not None:
            n = rng.randint(6, 12)
            stuck = readings[t - 1]
            for i in range(t, min(t + n, RUN_SAMPLES)):
                readings[i] = stuck
            faults.append(("frozen", t, n))
            t += n
        else:
            t += 1
    return Run(truth, readings, crossing_index(truth), faults)
