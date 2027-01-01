"""Run the test suite and record, for every test, which requirement it claims and what happened."""
import io
import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class TestRecord:
    test_id: str
    requirements: tuple   # ids from @verifies, empty if none
    support: object       # reason string from @support, or None
    outcome: str          # "pass", "fail" or "skip"


class Recorder(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []
        self._failed = set()

    def _tags(self, test):
        method = getattr(test, test._testMethodName)
        return getattr(method, "requirements", ()), getattr(method, "support", None)

    def _record(self, test, outcome):
        reqs, support = self._tags(test)
        self.records.append(TestRecord(test.id(), reqs, support, outcome))

    def addSuccess(self, test):
        super().addSuccess(test)
        if test.id() not in self._failed:
            self._record(test, "pass")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._failed.add(test.id())
        self._record(test, "fail")

    def addError(self, test, err):
        super().addError(test, err)
        self._failed.add(test.id())
        self._record(test, "fail")

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self._record(test, "skip")

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None and test.id() not in self._failed:
            self._failed.add(test.id())
            self._record(test, "fail")


def run_suite(suite):
    runner = unittest.TextTestRunner(resultclass=Recorder, stream=io.StringIO())
    return runner.run(suite).records


def run_project_tests():
    root = Path(__file__).resolve().parent.parent
    suite = unittest.defaultTestLoader.discover(str(root / "tests"), top_level_dir=str(root))
    return run_suite(suite)
