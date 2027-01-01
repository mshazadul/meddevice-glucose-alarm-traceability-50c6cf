"""The build gate: fail the build when the trace table has a hole."""
import json
import sys
from dataclasses import dataclass
from pathlib import Path

from glucose.collect import run_project_tests
from glucose.requirements import REQUIREMENTS, text_hash
from glucose.trace import FAIL, PASS, build_rows, render_text

BASELINE = Path(__file__).resolve().parent.parent / "baseline.json"


@dataclass(frozen=True)
class Problem:
    code: str
    detail: str

    def __str__(self):
        return f"{self.code}: {self.detail}"


def check(requirements, records, baseline):
    """Return every problem. An empty list means the build may pass."""
    problems = []
    known = {r.id for r in requirements}
    for row in build_rows(requirements, records):
        if row.result == FAIL:
            problems.append(Problem("FAILING", f"{row.req_id} has a failing test"))
        elif row.result != PASS:
            problems.append(Problem("UNTESTED", f"{row.req_id} has no passing test"))
        if not row.design_found:
            problems.append(Problem("NO_DESIGN", f"{row.req_id} points at {row.design}, "
                                                 f"which does not exist"))
    for rec in records:
        name = rec.test_id.rsplit(".", 1)[-1]
        if rec.outcome == "fail" and not rec.requirements:
            problems.append(Problem("FAILING", f"{name} fails"))
        if not (set(rec.requirements) & known) and not rec.support:
            problems.append(Problem("ORPHAN", f"{name} names no existing requirement "
                                              f"and gives no support reason"))
        for req_id in rec.requirements:
            if req_id not in known:
                problems.append(Problem("UNKNOWN_REQ", f"{name} names {req_id}, which does not exist"))
    for req in requirements:
        old = baseline.get(req.id)
        if old is None:
            problems.append(Problem("NOT_ACCEPTED", f"{req.id} is not in the baseline yet"))
        elif old != text_hash(req):
            problems.append(Problem("CHANGED", f"{req.id} wording changed since the baseline; "
                                               f"review its tests, then accept"))
    return problems


def load_baseline(path=BASELINE):
    return json.loads(path.read_text()) if path.exists() else {}


def accept(requirements, path=BASELINE):
    path.write_text(json.dumps({r.id: text_hash(r) for r in requirements}, indent=2) + "\n")


def main(argv):
    if "--accept" in argv:
        accept(REQUIREMENTS)
        print(f"baseline written for {len(REQUIREMENTS)} requirements")
        return 0
    records = run_project_tests()
    print(render_text(build_rows(REQUIREMENTS, records)))
    problems = check(REQUIREMENTS, records, load_baseline())
    for problem in problems:
        print(f"GATE {problem}")
    print("GATE FAILED" if problems else "GATE PASSED")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
