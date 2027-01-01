"""Smooth a noisy stream: a median to drop spikes, then a moving average."""
from collections import deque
from statistics import median


class SmoothingFilter:
    def __init__(self, median_window=3, mean_window=3):
        self.recent = deque(maxlen=median_window)
        self.medians = deque(maxlen=mean_window)

    def update(self, reading):
        self.recent.append(reading)
        self.medians.append(median(self.recent))
        return sum(self.medians) / len(self.medians)

    def reset(self):
        self.recent.clear()
        self.medians.clear()
