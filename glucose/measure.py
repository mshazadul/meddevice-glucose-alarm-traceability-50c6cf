"""Measure what a filter does, instead of assuming it."""
from glucose.filters import SmoothingFilter


def ramp_lag(slope=-5.0, start=140.0, n=40):
    """Samples of delay the filter adds to a straight ramp, once it has warmed up."""
    f = SmoothingFilter()
    out = [f.update(start + slope * t) for t in range(n)]
    t = n - 1
    return (out[t] - (start + slope * t)) / -slope


def spike_residual(spike=60.0, level=100.0, n=30, at=15):
    """Largest distance from the true level after a one-sample spike goes through."""
    f = SmoothingFilter()
    worst = 0.0
    for t in range(n):
        out = f.update(level + (spike if t == at else 0.0))
        worst = max(worst, abs(out - level))
    return worst
