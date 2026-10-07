#!/usr/bin/env python3
"""Regression test: get_example_data must only advertise real files.

BUG-W: the tool listed ``test_sequences.txt`` under examples/data/ (which does
not exist -> exists: false) and described sample_sequence.txt as "60 bp"
(it is 59 bp).
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from server import get_example_data  # noqa: E402


def main() -> int:
    failures = []
    data = get_example_data()

    seqs = data.get("examples", {}).get("sequences", {})
    if not seqs:
        failures.append("no 'sequences' entries returned")
    for name, info in seqs.items():
        if not isinstance(info, dict):
            continue
        if info.get("exists") is not True:
            failures.append(f"advertised file does not exist: {name} -> {info.get('path')}")

    sample = seqs.get("sample_sequence.txt")
    if isinstance(sample, dict):
        desc = sample.get("description", "")
        if "60 bp" in desc:
            failures.append(f"sample_sequence described as '60 bp' but is 59 bp: {desc!r}")

    if failures:
        print("FAIL: test_example_data_metadata")
        for item in failures:
            print("  -", item)
        return 1
    print("PASS: test_example_data_metadata")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
