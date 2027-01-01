"""Turn 'alarm in time' into a number: samples from the true crossing to the alarm."""
from collections import Counter

from glucose import limits as L

EARLY_OK = 2   # an alarm up to 2 samples before the true crossing still counts


def delay_samples(run, alerts):
    """Samples between the true crossing and the first LOW alarm, or None if it never came."""
    for alert in alerts:
        if alert.kind == "LOW" and alert.index >= run.crossing - EARLY_OK:
            return alert.index - run.crossing
    return None


def met_deadline(run, alerts):
    d = delay_samples(run, alerts)
    return d is not None and d <= L.DEADLINE_SAMPLES


def histogram(delays):
    counts = Counter(delays)
    return {d: counts[d] for d in sorted(counts, key=lambda d: (d is None, d))}
