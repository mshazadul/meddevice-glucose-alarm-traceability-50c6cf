"""Build the requirements-to-tests trace table, IEC 62304 style."""
import importlib
from dataclasses import dataclass

PASS, FAIL, UNTESTED = "PASS", "FAIL", "UNTESTED"


@dataclass(frozen=True)
class Row:
    req_id: str
    text: str
    design: str
    design_found: bool
    tests: tuple    # short names of the tests that claim this requirement
    result: str     # PASS, FAIL or UNTESTED


def design_exists(dotted):
    module_name, _, attr = dotted.rpartition(".")
    try:
        return hasattr(importlib.import_module(module_name), attr)
    except ImportError:
        return False


def build_rows(requirements, records):
    rows = []
    for req in requirements:
        mine = [r for r in records if req.id in r.requirements and r.outcome != "skip"]
        if not mine:
            result = UNTESTED
        elif any(r.outcome == "fail" for r in mine):
            result = FAIL
        else:
            result = PASS
        names = tuple(sorted(r.test_id.rsplit(".", 1)[-1] for r in mine))
        rows.append(Row(req.id, req.text, req.design, design_exists(req.design), names, result))
    return rows


def render_markdown(rows, records):
    lines = ["| Requirement | Design element | Verified by | Result |",
             "| --- | --- | --- | --- |"]
    for row in rows:
        design = row.design if row.design_found else f"{row.design} (NOT FOUND)"
        tests = "<br>".join(row.tests) or "none"
        lines.append(f"| {row.req_id} | {design} | {tests} | {row.result} |")
    support = sum(1 for r in records if r.support)
    lines.append("")
    lines.append(f"{len(rows)} requirements, {len(records)} tests, {support} support tests "
                 f"that verify no requirement.")
    return "\n".join(lines)


def render_text(rows):
    width = max(len(r.req_id) for r in rows)
    return "\n".join(f"{r.req_id:<{width}}  {r.result:<8}  {len(r.tests)} test(s)  {r.design}"
                     for r in rows)
