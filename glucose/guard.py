"""Decide whether a raw reading is a glucose value at all."""
from glucose import limits as L

OK, MISSING, FROZEN = "ok", "missing", "frozen"


class SampleGuard:
    def __init__(self, frozen_run=L.FROZEN_RUN):
        self.frozen_run = frozen_run
        self.last = None
        self.same = 0   # how many identical readings in a row, counting this one

    def classify(self, reading):
        if reading is None:
            self.last, self.same = None, 0
            return MISSING
        self.same = self.same + 1 if reading == self.last else 1
        self.last = reading
        if self.same >= self.frozen_run:
            return FROZEN
        return OK
