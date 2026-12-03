from pathlib import Path
from runpy import run_path
import sys

slugify = run_path(str(Path(sys.argv[1]) / "experiments/e001-local-agent-quality-loop/task-repo/slugify.py"))["slugify"]
cases = {
    "  Multiple   Words  ": "multiple-words",
    "Tab\tNewline\nTogether": "tab-newline-together",
    "A\u00a0B": "a-b",
    "Case-Already": "case-already",
    "\n \t": "",
}
for value, expected in cases.items():
    actual = slugify(value)
    assert actual == expected, (value, actual, expected)
print(f"Independent edge cases: {len(cases)} passed")
