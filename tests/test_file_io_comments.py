#!/usr/bin/env python3
"""Regression test: '#' comment lines must not become sequences.

BUG-S: ``load_sequences_from_file`` only skipped blank lines, so the two
comment lines at the top of ``examples/data/sequences.txt`` were "cleaned" into
pseudo-sequences (``ANANCATCANA``, ``NNCNCNTTATT``), making batch analysis
report 9 sequences for a file the docs say holds 7.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "scripts" / "lib"))

from file_io import load_sequences_from_file  # noqa: E402


def main() -> int:
    failures = []

    # 1) Synthetic file with comments, blank lines and two real sequences.
    tmp = PROJECT_ROOT / "jobs" / "_bug_s_fixture.txt"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(
        "# comment one\n"
        "# comment two (has ATGC letters)\n"
        "\n"
        "ATGCGATCGTAGCTAGCATGC\n"
        "GGCCTTAACCGGAAGGCCTT\n"
    )
    try:
        got = load_sequences_from_file(tmp)
        expected = ["ATGCGATCGTAGCTAGCATGC", "GGCCTTAACCGGAAGGCCTT"]
        if got != expected:
            failures.append(f"synthetic file -> {got!r} (expected {expected!r})")
    finally:
        tmp.unlink(missing_ok=True)

    # 2) The shipped demo file must yield exactly the 7 documented sequences.
    demo = PROJECT_ROOT / "examples" / "data" / "sequences.txt"
    demo_seqs = load_sequences_from_file(demo)
    if len(demo_seqs) != 7:
        failures.append(f"examples/data/sequences.txt -> {len(demo_seqs)} sequences (expected 7)")
    if any(s.startswith(("ANAN", "NNCN")) for s in demo_seqs):
        failures.append(f"comment text leaked into sequences: {demo_seqs!r}")

    if failures:
        print("FAIL: test_file_io_comments")
        for item in failures:
            print("  -", item)
        return 1
    print("PASS: test_file_io_comments")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
