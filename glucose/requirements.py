"""The requirements, written as sentences a test can fail."""
import hashlib
from dataclasses import dataclass

from glucose import limits as L


@dataclass(frozen=True)
class Requirement:
    id: str
    text: str
    design: str  # the code that is supposed to satisfy it, as module.name


REQUIREMENTS = [
    Requirement(
        "REQ-001",
        f"The system shall raise a LOW alarm no later than {L.DEADLINE_SAMPLES} samples "
        f"({L.DEADLINE_SAMPLES * L.SAMPLE_MINUTES} minutes) after true glucose first falls "
        f"below {L.LOW_MGDL} mg/dL.",
        "glucose.pipeline.Pipeline",
    ),
    Requirement(
        "REQ-002",
        "The system shall raise 0 LOW alarms during a run of missing sensor readings.",
        "glucose.guard.SampleGuard",
    ),
    Requirement(
        "REQ-003",
        f"The filter shall shrink a one-sample spike of 60 mg/dL to under "
        f"{L.SPIKE_RESIDUAL_MAX} mg/dL in its output.",
        "glucose.filters.SmoothingFilter",
    ),
    Requirement(
        "REQ-004",
        f"The filter shall delay a steady fall by no more than {L.FILTER_LAG_MAX:g} samples.",
        "glucose.filters.SmoothingFilter",
    ),
    Requirement(
        "REQ-005",
        f"The system shall ignore every reading from the {L.FROZEN_RUN}th identical reading "
        f"in a row onward.",
        "glucose.guard.SampleGuard",
    ),
    Requirement(
        "REQ-006",
        f"With no sensor faults, the system shall miss the {L.DEADLINE_SAMPLES}-sample deadline "
        f"on no more than {L.MISS_RATE_MAX:.0%} of 1000 simulated real lows.",
        "glucose.score.score_missed",
    ),
    Requirement(
        "REQ-007",
        f"With sensor faults present, the system shall raise a LOW alarm in no more than "
        f"{L.FALSE_RATE_MAX:.0%} of 1000 simulated runs that never fall below {L.LOW_MGDL} mg/dL.",
        "glucose.score.score_false",
    ),
    Requirement(
        "REQ-008",
        f"The system shall raise a SENSOR_FAULT alert, with a different tone and message from "
        f"LOW, after {L.FAULT_AFTER} consecutive missing or frozen readings.",
        "glucose.pipeline.Pipeline",
    ),
    Requirement(
        "REQ-009",
        f"With sensor faults present, the system shall leave no more than "
        f"{L.UNANNOUNCED_MAX:.0%} of 1000 simulated real lows without either a LOW alarm inside "
        f"the deadline or an active SENSOR_FAULT.",
        "glucose.score.score_unannounced",
    ),
    Requirement(
        "REQ-010",
        "The trace table shall give each requirement exactly 1 result, PASS, FAIL or UNTESTED, "
        "beside its design element and its tests.",
        "glucose.trace.build_rows",
    ),
    Requirement(
        "REQ-011",
        "The build gate shall exit with code 1 when any requirement has 0 passing tests "
        "or any test fails.",
        "glucose.gate.check",
    ),
    Requirement(
        "REQ-012",
        "The build gate shall exit with code 1 when a test names 0 existing requirements "
        "and gives no support reason.",
        "glucose.gate.check",
    ),
    Requirement(
        "REQ-013",
        "The build gate shall exit with code 1 when the wording of any requirement differs "
        "from the last accepted baseline.",
        "glucose.gate.check",
    ),
]


def text_hash(req):
    """A short fingerprint of a requirement's wording."""
    return hashlib.sha256(req.text.encode()).hexdigest()[:12]


def by_id():
    return {r.id: r for r in REQUIREMENTS}
