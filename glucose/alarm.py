"""Raise a LOW alarm when the filtered value stays under the line."""
from glucose import limits as L


class LowAlarm:
    def __init__(self, threshold=L.LOW_MGDL, persistence=2):
        self.threshold = threshold
        self.persistence = persistence
        self.below = 0        # consecutive samples under the line
        self.active = False   # True while a LOW alarm is already raised

    def update(self, value):
        """Return True on the sample where a new LOW alarm is raised."""
        if value < self.threshold:
            self.below += 1
        else:
            self.below = 0
            self.active = False
        if self.below >= self.persistence and not self.active:
            self.active = True
            return True
        return False

    def reset(self):
        self.below = 0
        self.active = False
