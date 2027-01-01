"""Raw readings in, alerts out. A guard decides which readings are real."""
from dataclasses import dataclass

from glucose import limits as L
from glucose.alarm import LowAlarm
from glucose.filters import SmoothingFilter
from glucose.guard import OK, SampleGuard


@dataclass(frozen=True)
class Alert:
    kind: str    # "LOW" or "SENSOR_FAULT"
    index: int   # the sample where it was raised


class Pipeline:
    def __init__(self, persistence=2):
        self.guard = SampleGuard()
        self.filter = SmoothingFilter()
        self.alarm = LowAlarm(persistence=persistence)
        self.bad_run = 0           # consecutive readings the guard refused
        self.fault_active = False
        self.fault_indices = []    # every sample at which a fault was active

    def step(self, index, reading):
        if self.guard.classify(reading) != OK:
            self.bad_run += 1
            if self.bad_run == L.FAULT_AFTER:
                self.fault_active = True
                self.filter.reset()    # do not trust old data once the signal is lost
                self.alarm.reset()
                self.fault_indices.append(index)
                return [Alert("SENSOR_FAULT", index)]
            if self.fault_active:
                self.fault_indices.append(index)
            return []
        self.bad_run = 0
        self.fault_active = False
        smoothed = self.filter.update(float(reading))
        if self.alarm.update(smoothed):
            return [Alert("LOW", index)]
        return []

    def run(self, readings):
        alerts = []
        for i, reading in enumerate(readings):
            alerts.extend(self.step(i, reading))
        return alerts
