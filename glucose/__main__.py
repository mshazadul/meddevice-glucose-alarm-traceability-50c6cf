"""python3 -m glucose  ->  print the trace table and write trace_table.md"""
from pathlib import Path

from glucose.collect import run_project_tests
from glucose.requirements import REQUIREMENTS
from glucose.trace import build_rows, render_markdown, render_text

records = run_project_tests()
rows = build_rows(REQUIREMENTS, records)
print(render_text(rows))
Path("trace_table.md").write_text(render_markdown(rows, records) + "\n")
print("wrote trace_table.md")
